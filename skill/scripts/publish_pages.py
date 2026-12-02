#!/usr/bin/env python3
"""Publica um site estático em um repositório público do GitHub e ativa o GitHub Pages.

Pré-requisitos (um dos dois):
  1) GitHub CLI autenticado:  gh auth login --web
  2) Token com escopo repo:    variável GITHUB_TOKEN no ambiente ou no .env do Hermes

Uso:
  python publish_pages.py --site "C:/projetos/meu-site/site" --repo meu-site
  python publish_pages.py --site ./site --repo meu-site --owner meu-usuario
  python publish_pages.py --site ./site --repo meu-site --dry-run

O script:
  - valida o site e cria .nojekyll;
  - inicializa o git e faz commit;
  - cria o repositório público (se não existir) e faz push;
  - ativa/atualiza o GitHub Pages (branch main, pasta /);
  - espera o build e confirma HTTP 200;
  - grava publish.json ao lado da pasta do site.

Nunca imprime o token. Código 0 = publicado/verificado; 1 = erro.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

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


def push_with_token(git: str, site: Path, owner: str, repo: str, branch: str, token: str, dry: bool) -> None:
    url = f"https://github.com/{owner}/{repo}.git"
    remote = run([git, "remote", "get-url", "origin"], cwd=site, check=False)
    if remote.returncode != 0:
        if dry:
            print(f"[dry] git remote add origin {url}")
        else:
            run([git, "remote", "add", "origin", url], cwd=site)
    elif not dry:
        run([git, "remote", "set-url", "origin", url], cwd=site)
    if dry:
        print(f"[dry] git push -u origin {branch}")
        return
    # Passa o token por header, sem gravar na URL nem no config.
    run([git, "-c", f"http.extraheader=AUTHORIZATION: bearer {token}", "push", "-u", "origin", branch], cwd=site)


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


# ------------------------------------------------------------------ principal
def main() -> int:
    ap = argparse.ArgumentParser(description="Publica um site no GitHub Pages")
    ap.add_argument("--site", required=True, help="pasta que contém index.html")
    ap.add_argument("--repo", default="", help="nome do repositório (padrão: nome da pasta do site)")
    ap.add_argument("--owner", default=os.environ.get("GITHUB_OWNER", ""), help="usuário/organização")
    ap.add_argument("--branch", default="main")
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
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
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

    if args.dry_run:
        ensure_git(git, site, branch, message, True)
        print("[dry] criaria/atualizaria o repositório e ativaria o Pages")
        return 0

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
            proc = run([gh, "repo", "create", f"{owner}/{repo}", visibility, "--source", str(site),
                        "--remote", "origin", "--push"], check=False)
            if proc.returncode != 0:
                # Pode ter criado o repo mas falhado no push; tenta o push manual.
                push_with_token(git, site, owner, repo, branch, token or "", False) if token else run(
                    [git, "push", "-u", "origin", branch], cwd=site, check=False)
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
            push_with_token(git, site, owner, repo, branch, token or "", False) if token else run(
                [git, "push", "-u", "origin", branch], cwd=site, check=False)
        else:
            assert token
            push_with_token(git, site, owner, repo, branch, token, False)

    # Ativa o Pages
    pages = enable_pages(gh, token, owner, repo, branch)
    pages_url = pages.get("html_url") or f"https://{owner}.github.io/{repo}/"
    repo_url = f"https://github.com/{owner}/{repo}"

    verified = False
    if not args.no_wait:
        print("Aguardando o GitHub Pages publicar...")
        deadline = time.time() + 240
        while time.time() < deadline:
            info = get_pages(gh, token, owner, repo) or {}
            if info.get("status") == "built":
                break
            time.sleep(8)
        verified, status = verify_url(pages_url, timeout=120)
        print(f"Verificação HTTP: {'200 OK' if verified else f'falhou ({status})'}")

    result = {
        "repo": f"{owner}/{repo}",
        "repo_url": repo_url,
        "pages_url": pages_url,
        "branch": branch,
        "status": "published" if verified else ("published_unverified" if not args.no_wait else "published_no_wait"),
        "verified_http_200": verified,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "site_dir": str(site),
    }
    out = site.parent / "publish.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if (verified or args.no_wait) else 1


if __name__ == "__main__":
    raise SystemExit(main())
