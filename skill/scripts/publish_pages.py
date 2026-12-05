#!/usr/bin/env python3
"""Publica um site estático em um repositório público do GitHub e ativa o GitHub Pages.

Pré-requisitos (um dos dois):
  1) GitHub CLI autenticado:  gh auth login --web
  2) Token com escopo repo:    variável GITHUB_TOKEN no ambiente ou no .env do Hermes

Uso:
  python publish_pages.py --site "C:/projetos/meu-site/site" --repo meu-site
  python publish_pages.py --site ./site --repo meu-site --owner meu-usuario
  python publish_pages.py --site ./site --repo meu-site --base-url https://exemplo.com/
  python publish_pages.py --site ./site --repo meu-site --dry-run

O script:
  - valida o site e cria .nojekyll;
  - injeta canonical/og:url absolutos e substitui {{SITE_URL}}/{{REPO_URL}};
  - gera robots.txt e sitemap.xml com a URL final;
  - inicializa o git e faz commit;
  - cria o repositório público (se não existir) e faz push;
  - ativa/atualiza o GitHub Pages (branch main, pasta /);
  - espera o build do commit enviado e confirma HTTP 200 em home, robots e sitemap;
  - grava publish.json ao lado da pasta do site.

Nunca imprime o token. Código 0 = publicado/verificado; 1 = erro.
"""
import argparse
import base64
import html
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urljoin
from xml.sax.saxutils import escape as xml_escape

API = "https://api.github.com"
UA = "hermes-web-agency/1.0"


# ------------------------------------------------------------------ descoberta
def find_tool(name: str, patterns: list[str]) -> str | None:
    found = shutil.which(name)
    if found:
        return found
    local = os.environ.get("LOCALAPPDATA")
    if local:
        base = Path(local) / "hermes" / "tools"
        for pattern in patterns:
            hits = sorted(base.glob(pattern))
            for hit in reversed(hits):
                if hit.is_file():
                    return str(hit)
    return None


def find_git() -> str | None:
    return find_tool("git", ["git-*/bin/git.exe", "git-*/cmd/git.exe", "**/git.exe"])


def find_gh() -> str | None:
    return find_tool("gh", ["gh/bin/gh.exe", "gh_*/bin/gh.exe", "**/gh.exe"])


def gh_token(gh: str | None) -> str | None:
    """Lê o token do gh autenticado sem imprimi-lo."""
    if not gh:
        return None
    proc = run([gh, "auth", "token"], check=False)
    if proc.returncode != 0:
        return None
    token = proc.stdout.strip()
    return token or None


# ------------------------------------------------------------------ execução
def run(cmd: list[str], cwd: Path | None = None, check: bool = True, env: dict | None = None,
        stdin: str | None = None) -> subprocess.CompletedProcess:
    proc = subprocess.run(
        cmd, cwd=str(cwd) if cwd else None, text=True, encoding="utf-8", errors="replace",
        capture_output=True, env=env, input=stdin,
    )
    if check and proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip()
        raise RuntimeError(f"comando falhou ({proc.returncode}): {' '.join(cmd[:3])}...\n{detail[-1200:]}")
    return proc


def api_request(method: str, path: str, token: str, payload: dict | None = None) -> tuple[int, dict | list | None]:
    url = path if path.startswith("http") else API + path
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2026-03-10")
    req.add_header("User-Agent", UA)
    if data:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read().decode("utf-8", "replace")
            return resp.status, (json.loads(body) if body else None)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")
        try:
            parsed = json.loads(body)
        except ValueError:
            parsed = {"message": body[:500]}
        return exc.code, parsed


# ------------------------------------------------------------------ git
def ensure_git(git: str, site: Path, branch: str, message: str, dry: bool) -> None:
    if not (site / ".git").exists():
        if dry:
            print(f"[dry] git init -b {branch} em {site}")
        else:
            run([git, "init", "-b", branch], cwd=site)
    # identidade local (não mexe na global)
    for key, value in (("user.name", "Hermes Web Agency"), ("user.email", "hermes-web-agency@users.noreply.github.com")):
        probe = run([git, "config", "--get", key], cwd=site, check=False)
        if probe.returncode != 0 or not probe.stdout.strip():
            if not dry:
                run([git, "config", key, value], cwd=site)
    if not dry:
        run([git, "add", "-A"], cwd=site)
        diff = run([git, "diff", "--cached", "--quiet"], cwd=site, check=False)
        if diff.returncode != 0:
            run([git, "commit", "-m", message], cwd=site)
        run([git, "branch", "-M", branch], cwd=site, check=False)
    else:
        print(f"[dry] git add -A && git commit -m '{message}'")


def ensure_remote(git: str, site: Path, owner: str, repo: str, dry: bool) -> None:
    url = f"https://github.com/{owner}/{repo}.git"
    remote = run([git, "remote", "get-url", "origin"], cwd=site, check=False)
    if remote.returncode != 0:
        if dry:
            print(f"[dry] git remote add origin {url}")
        else:
            run([git, "remote", "add", "origin", url], cwd=site)
    elif remote.stdout.strip() != url:
        if dry:
            print(f"[dry] git remote set-url origin {url}")
        else:
            run([git, "remote", "set-url", "origin", url], cwd=site)


def push_with_token(git: str, site: Path, owner: str, repo: str, branch: str, token: str, dry: bool) -> None:
    ensure_remote(git, site, owner, repo, dry)
    if dry:
        print(f"[dry] git push -u origin {branch}")
        return
    # Passa o token por variável de ambiente do git, sem gravar na URL, no config ou na linha de comando.
    auth = base64.b64encode(f"x-access-token:{token}".encode()).decode()
    env = os.environ.copy()
    env["GIT_CONFIG_COUNT"] = "1"
    env["GIT_CONFIG_KEY_0"] = "http.extraheader"
    env["GIT_CONFIG_VALUE_0"] = f"AUTHORIZATION: basic {auth}"
    run([git, "push", "-u", "origin", branch], cwd=site, env=env)


# ------------------------------------------------------------------ páginas
def enable_pages(gh: str | None, token: str | None, owner: str, repo: str, branch: str) -> dict:
    payload = {"source": {"branch": branch, "path": "/"}}
    if gh:
        proc = run([gh, "api", "-X", "POST", f"repos/{owner}/{repo}/pages", "--input", "-"],
                   check=False, stdin=json.dumps(payload))
        if proc.returncode != 0:
            # 409 = já existe; atualiza a fonte
            proc = run([gh, "api", "-X", "PUT", f"repos/{owner}/{repo}/pages", "--input", "-"],
                       check=False, stdin=json.dumps(payload))
        if proc.returncode != 0:
            raise RuntimeError(f"não foi possível ativar o Pages:\n{(proc.stderr or proc.stdout)[-1200:]}")
        info = run([gh, "api", f"repos/{owner}/{repo}/pages"], check=True)
        return json.loads(info.stdout or "{}")

    assert token
    status, body = api_request("POST", f"/repos/{owner}/{repo}/pages", token, payload)
    if status == 409:
        status, body = api_request("PUT", f"/repos/{owner}/{repo}/pages", token, payload)
    if status not in {201, 204, 200}:
        raise RuntimeError(f"não foi possível ativar o Pages (HTTP {status}): {body}")
    status, body = api_request("GET", f"/repos/{owner}/{repo}/pages", token)
    if status != 200:
        raise RuntimeError(f"Pages ativado, mas a leitura falhou (HTTP {status}): {body}")
    return body or {}


def get_pages(gh: str | None, token: str | None, owner: str, repo: str) -> dict | None:
    if gh:
        proc = run([gh, "api", f"repos/{owner}/{repo}/pages"], check=False)
        if proc.returncode == 0:
            try:
                return json.loads(proc.stdout)
            except ValueError:
                return None
        return None
    assert token
    status, body = api_request("GET", f"/repos/{owner}/{repo}/pages", token)
    return body if status == 200 else None


def get_latest_build(gh: str | None, token: str | None, owner: str, repo: str) -> dict | None:
    """Retorna o build mais recente do Pages (commit e status)."""
    if gh:
        proc = run([gh, "api", f"repos/{owner}/{repo}/pages/builds/latest"], check=False)
        if proc.returncode == 0:
            try:
                return json.loads(proc.stdout)
            except ValueError:
                return None
        return None
    assert token
    status, body = api_request("GET", f"/repos/{owner}/{repo}/pages/builds/latest", token)
    return body if status == 200 else None


def verify_url(url: str, timeout: int = 180) -> tuple[bool, int | None]:
    deadline = time.time() + timeout
    last = None
    while time.time() < deadline:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Cache-Control": "no-cache"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                last = resp.status
                if resp.status == 200:
                    return True, last
        except urllib.error.HTTPError as exc:
            last = exc.code
        except (urllib.error.URLError, TimeoutError, OSError):
            last = None
        time.sleep(6)
    return False, last


# ------------------------------------------------------------------ SEO
def pages_base_url(owner: str, repo: str) -> str:
    """URL canônica do projeto no GitHub Pages."""
    if repo.lower() == f"{owner.lower()}.github.io":
        return f"https://{owner}.github.io/"
    return f"https://{owner}.github.io/{repo}/"


def page_url(base_url: str, html_file: Path, site: Path) -> str:
    rel = html_file.relative_to(site).as_posix()
    if rel == "index.html":
        return base_url
    if rel.endswith("/index.html"):
        return base_url + rel[: -len("index.html")]
    return base_url + rel


def _set_attr(tag_html: str, attr: str, value: str) -> str:
    pattern = re.compile(rf'(\b{re.escape(attr)}\s*=\s*)(["\']).*?\2', re.I | re.S)
    if pattern.search(tag_html):
        return pattern.sub(lambda m: f"{m.group(1)}{m.group(2)}{value}{m.group(2)}", tag_html, count=1)
    return tag_html[:-1] + f' {attr}="{value}">'


def _meta_content(tag_html: str) -> str:
    match = re.search(r'\bcontent\s*=\s*(["\'])(.*?)\1', tag_html, re.I | re.S)
    return match.group(2) if match else ""


def inject_seo(site: Path, base_url: str, repo_url: str) -> dict:
    """Injeta canonical/og:url absolutos, corrige og:image e gera robots/sitemap.

    Também substitui {{SITE_URL}} e {{REPO_URL}} em arquivos de texto.
    """
    base_url = base_url.rstrip("/") + "/"
    html_files = sorted(p for p in site.rglob("*.html"))
    indexable = [p for p in html_files if p.name.lower() != "404.html"]
    changed = []

    for path in html_files:
        text = path.read_text(encoding="utf-8", errors="replace")
        original = text
        url = page_url(base_url, path, site)
        is_error = path.name.lower() == "404.html"

        if not is_error:
            canonical_tag = re.search(r"<link\b[^>]*\brel=[\"']canonical[\"'][^>]*>", text, re.I | re.S)
            canonical_html = f'<link rel="canonical" href="{html.escape(url, quote=True)}">'
            if canonical_tag:
                text = text[: canonical_tag.start()] + _set_attr(canonical_tag.group(0), "href", url) + text[canonical_tag.end():]
            else:
                text = text.replace("</head>", f"    {canonical_html}\n  </head>", 1)

            og_tag = re.search(r"<meta\b[^>]*\bproperty=[\"']og:url[\"'][^>]*>", text, re.I | re.S)
            og_html = f'<meta property="og:url" content="{html.escape(url, quote=True)}">'
            if og_tag:
                text = text[: og_tag.start()] + _set_attr(og_tag.group(0), "content", url) + text[og_tag.end():]
            else:
                text = text.replace("</head>", f"    {og_html}\n  </head>", 1)

            image_tag = re.search(r"<meta\b[^>]*\bproperty=[\"']og:image[\"'][^>]*>", text, re.I | re.S)
            if image_tag:
                image = _meta_content(image_tag.group(0)).strip()
                if image and not image.startswith(("http://", "https://")):
                    absolute = urljoin(url, image)
                    text = text[: image_tag.start()] + _set_attr(image_tag.group(0), "content", absolute) + text[image_tag.end():]

        text = text.replace("{{SITE_URL}}", base_url).replace("{{REPO_URL}}", repo_url)
        if text != original:
            path.write_text(text, encoding="utf-8", newline="\n")
            changed.append(str(path.relative_to(site)))

    # Placeholders em README e outros textos
    for pattern in ("*.md", "*.txt", "*.json", "*.xml", "*.css", "*.js"):
        for path in site.rglob(pattern):
            if path.suffix.lower() == ".html":
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            if "{{SITE_URL}}" not in text and "{{REPO_URL}}" not in text:
                continue
            text = text.replace("{{SITE_URL}}", base_url).replace("{{REPO_URL}}", repo_url)
            path.write_text(text, encoding="utf-8", newline="\n")
            changed.append(str(path.relative_to(site)))

    # robots.txt
    robots = (
        "User-agent: *\n"
        "Allow: /\n"
        "\n"
        f"Sitemap: {base_url}sitemap.xml\n"
    )
    (site / "robots.txt").write_text(robots, encoding="utf-8", newline="\n")

    # sitemap.xml
    today = date.today().isoformat()
    entries = []
    for path in indexable:
        loc = page_url(base_url, path, site)
        entries.append(
            "  <url>\n"
            f"    <loc>{xml_escape(loc)}</loc>\n"
            f"    <lastmod>{today}</lastmod>\n"
            "  </url>"
        )
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(entries)
        + "\n</urlset>\n"
    )
    (site / "sitemap.xml").write_text(sitemap, encoding="utf-8", newline="\n")

    return {
        "base_url": base_url,
        "pages": len(indexable),
        "urls": [page_url(base_url, p, site) for p in indexable],
        "changed": changed,
        "robots": f"{base_url}robots.txt",
        "sitemap": f"{base_url}sitemap.xml",
    }


# ------------------------------------------------------------------ principal
def main() -> int:
    ap = argparse.ArgumentParser(description="Publica um site no GitHub Pages")
    ap.add_argument("--site", required=True, help="pasta que contém index.html")
    ap.add_argument("--repo", default="", help="nome do repositório (padrão: nome da pasta do site)")
    ap.add_argument("--owner", default=os.environ.get("GITHUB_OWNER", ""), help="usuário/organização")
    ap.add_argument("--branch", default="main")
    ap.add_argument("--base-url", default="", help="URL final do site (padrão: https://<owner>.github.io/<repo>/)")
    ap.add_argument("--message", default="", help="mensagem do commit")
    ap.add_argument("--private", action="store_true", help="cria repositório privado (Pages exige público no free)")
    ap.add_argument("--dry-run", action="store_true", help="mostra o plano sem alterar nada")
    ap.add_argument("--no-wait", action="store_true", help="não espera o build/verificação")
    args = ap.parse_args()

    site = Path(args.site).expanduser().resolve()
    if not (site / "index.html").is_file():
        print(f"ERRO: index.html não encontrado em {site}", file=sys.stderr)
        return 1

    repo = args.repo.strip() or site.parent.name
    if not re.match(r"^[A-Za-z0-9._-]{1,100}$", repo):
        print(f"ERRO: nome de repositório inválido: {repo}", file=sys.stderr)
        return 1
    branch = args.branch.strip() or "main"
    message = args.message.strip() or f"site: publica {repo} ({datetime.now(timezone.utc):%Y-%m-%d %H:%M UTC})"

    git = find_git()
    gh = find_gh()
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or gh_token(gh)
    if not git:
        print("ERRO: git não encontrado. O Hermes traz um em %LOCALAPPDATA%\\hermes\\tools\\git-*\\bin\\git.exe.", file=sys.stderr)
        return 1
    if not gh and not token:
        print("ERRO: autenticação ausente. Rode `gh auth login --web` (instale com install_gh.py) "
              "ou defina GITHUB_TOKEN.", file=sys.stderr)
        return 1

    # .nojekyll e .gitignore
    nojekyll = site / ".nojekyll"
    if not args.dry_run and not nojekyll.exists():
        nojekyll.write_text("", encoding="utf-8")
    gitignore = site / ".gitignore"
    if not args.dry_run and not gitignore.exists():
        gitignore.write_text("node_modules/\n.DS_Store\nThumbs.db\nscreenshots/\n", encoding="utf-8")

    # Dono
    owner = args.owner.strip()
    if not owner:
        if gh:
            proc = run([gh, "api", "user", "-q", ".login"], check=False)
            if proc.returncode == 0:
                owner = proc.stdout.strip()
        elif token:
            status, body = api_request("GET", "/user", token)
            if status == 200 and isinstance(body, dict):
                owner = body.get("login", "")
    if not owner:
        print("ERRO: não consegui descobrir o usuário. Passe --owner ou autentique o gh.", file=sys.stderr)
        return 1

    print(f"Site:   {site}")
    print(f"Repo:   {owner}/{repo} ({'privado' if args.private else 'público'})")
    print(f"Branch: {branch}")
    print(f"Git:    {git}")
    print(f"gh:     {gh or 'não encontrado (usando GITHUB_TOKEN)'}")

    base_url = args.base_url.strip() or pages_base_url(owner, repo)
    base_url = base_url.rstrip("/") + "/"
    repo_url = f"https://github.com/{owner}/{repo}"

    if args.dry_run:
        print(f"[dry] canonical/og:url: {base_url}")
        print(f"[dry] geraria robots.txt e sitemap.xml em {site}")
        ensure_git(git, site, branch, message, True)
        print("[dry] criaria/atualizaria o repositório e ativaria o Pages")
        return 0

    seo = inject_seo(site, base_url, repo_url)
    print(f"SEO:    {seo['pages']} páginas indexáveis · canonical {base_url}")
    print(f"        robots: {seo['robots']}")
    print(f"        sitemap: {seo['sitemap']}")
    if seo["changed"]:
        print(f"        arquivos atualizados: {len(seo['changed'])}")

    ensure_git(git, site, branch, message, False)

    # Cria o repositório se necessário
    exists = False
    if gh:
        proc = run([gh, "repo", "view", f"{owner}/{repo}", "--json", "name"], check=False)
        exists = proc.returncode == 0
    elif token:
        status, _ = api_request("GET", f"/repos/{owner}/{repo}", token)
        exists = status == 200

    if not exists:
        if gh:
            visibility = "--private" if args.private else "--public"
            # Cria o repositório vazio, sem --source/--remote: o site já pode ter um origin
            # configurado, e `gh repo create --source ... --remote origin` falharia nesse caso.
            proc = run([gh, "repo", "create", f"{owner}/{repo}", visibility,
                        "--description", "Site publicado pela Hermes Web Agency"], check=False)
            if proc.returncode != 0:
                # Pode ter sido criado por outra execução; confere antes de desistir.
                probe = run([gh, "repo", "view", f"{owner}/{repo}", "--json", "name"], check=False)
                if probe.returncode != 0:
                    raise RuntimeError(
                        "não foi possível criar o repositório:\n"
                        f"{(proc.stderr or proc.stdout)[-1200:]}"
                    )
            ensure_remote(git, site, owner, repo, False)
            if token:
                push_with_token(git, site, owner, repo, branch, token, False)
            else:
                run([git, "push", "-u", "origin", branch], cwd=site, check=True)
        else:
            assert token
            status, body = api_request("POST", "/user/repos", token, {
                "name": repo, "private": args.private, "auto_init": False,
                "description": "Site publicado pela Hermes Web Agency",
            })
            if status not in {201, 200}:
                print(f"ERRO ao criar repositório (HTTP {status}): {body}", file=sys.stderr)
                return 1
            push_with_token(git, site, owner, repo, branch, token, False)
    else:
        if gh:
            run([gh, "repo", "edit", f"{owner}/{repo}", "--visibility", "private" if args.private else "public"],
                check=False)
        ensure_remote(git, site, owner, repo, False)
        if token:
            push_with_token(git, site, owner, repo, branch, token, False)
        else:
            run([git, "push", "-u", "origin", branch], cwd=site, check=True)

    # Ativa o Pages
    pages = enable_pages(gh, token, owner, repo, branch)
    api_url = pages.get("html_url") or base_url
    pages_url = base_url if args.base_url.strip() else api_url
    pages_url = pages_url.rstrip("/") + "/"
    head = run([git, "rev-parse", "HEAD"], cwd=site, check=False).stdout.strip()

    verified = False
    build_ok = True
    build: dict = {}
    robots_ok = sitemap_ok = False
    http_status = {"home": None, "robots": None, "sitemap": None}
    if not args.no_wait:
        print("Aguardando o GitHub Pages publicar...")
        deadline = time.time() + 300
        while time.time() < deadline:
            build = get_latest_build(gh, token, owner, repo) or {}
            commit = build.get("commit") or ""
            print(f"  build: {build.get('status') or '?'} {commit[:7] or '?'}")
            if build.get("status") == "built" and (not head or commit.startswith(head[:7])):
                break
            time.sleep(10)
        build_ok = bool(
            build.get("status") == "built"
            and (not head or (build.get("commit") or "").startswith(head[:7]))
        )
        if not build_ok:
            print(
                f"ERRO: o Pages não publicou o commit {head[:7]} "
                f"(último build: {(build.get('commit') or '?')[:7]} / {build.get('status') or '?'}). "
                "Não vou validar o site antigo.",
                file=sys.stderr,
            )
        if build_ok:
            verified, http_status["home"] = verify_url(pages_url, timeout=120)
            print(f"Verificação HTTP: {'200 OK' if verified else f'falhou ({http_status['home']})'}")
            if verified:
                robots_url = urljoin(pages_url, "robots.txt")
                sitemap_url = urljoin(pages_url, "sitemap.xml")
                robots_ok, http_status["robots"] = verify_url(robots_url, timeout=60)
                sitemap_ok, http_status["sitemap"] = verify_url(sitemap_url, timeout=60)
                print(f"robots.txt: {'200 OK' if robots_ok else f'falhou ({http_status['robots']})'}")
                print(f"sitemap.xml: {'200 OK' if sitemap_ok else f'falhou ({http_status['sitemap']})'}")

    result = {
        "repo": f"{owner}/{repo}",
        "repo_url": repo_url,
        "pages_url": pages_url,
        "branch": branch,
        "commit": head,
        "build": {
            "commit": build.get("commit"),
            "status": build.get("status"),
            "ok": build_ok,
        },
        "seo": {
            "base_url": base_url,
            "pages_indexable": seo["pages"],
            "urls": seo["urls"],
            "robots": seo["robots"],
            "sitemap": seo["sitemap"],
        },
        "status": "published" if verified else (
            "published_no_wait" if args.no_wait
            else ("publish_failed" if not build_ok else "published_unverified")
        ),
        "verified_http_200": verified,
        "verified": {
            "home": verified,
            "robots": robots_ok,
            "sitemap": sitemap_ok,
            "commit": build_ok,
            "status": http_status,
        },
        "created_at": datetime.now(timezone.utc).isoformat(),
        "site_dir": str(site),
    }
    out = site.parent / "publish.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if (verified or args.no_wait) else 1


if __name__ == "__main__":
    raise SystemExit(main())
