#!/usr/bin/env python3
"""Audita um site estático: HTML, acessibilidade básica, links, SEO, imagens e prontidão para o GitHub Pages.

Uso:
  python audit_site.py "C:/caminho/do/site"
  python audit_site.py "C:/caminho/do/site" --json

Saída: relatório legível + JSON. Código 0 = sem erros; 1 = erros (P0); 2 = uso inválido.
Não instala nada e não acessa a internet.
"""
import argparse
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

HTML_EXT = {".html", ".htm"}
IMG_EXT = {".jpg", ".jpeg", ".png", ".webp", ".avif", ".gif", ".svg"}
LARGE_IMAGE = 400 * 1024  # 400 KB


class AuditParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.html_lang = ""
        self.title = ""
        self.in_title = False
        self.metas = []
        self.headings = []
        self.images = []
        self.links = []
        self.scripts = []
        self.stylesheets = []
        self.forms = []
        self.buttons = []
        self.ids = []
        self.inline_styles = 0
        self.has_skip_link = False
        self._current_form = None
        self._label_for = []
        self._inputs = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.html_lang = (a.get("lang") or "").strip()
        elif tag == "title":
            self.in_title = True
        elif tag == "meta":
            self.metas.append(a)
        elif tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self.headings.append(tag)
        elif tag == "img":
            self.images.append(a)
        elif tag == "a":
            self.links.append(a)
            href = (a.get("href") or "").strip()
            if href.startswith("#conteudo") or href in {"#main", "#content", "#conteúdo"}:
                self.has_skip_link = True
        elif tag == "script":
            self.scripts.append(a)
        elif tag == "link":
            rel = (a.get("rel") or "").lower()
            if "stylesheet" in rel:
                self.stylesheets.append(a)
        elif tag == "form":
            self._current_form = a
            self._inputs = []
        elif tag in {"input", "select", "textarea"}:
            if self._current_form is not None:
                self._inputs.append(a)
        elif tag == "label":
            if a.get("for"):
                self._label_for.append(a["for"])
        elif tag == "button":
            self.buttons.append(a)
        if a.get("id"):
            self.ids.append(a["id"])
        if a.get("style"):
            self.inline_styles += 1

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        elif tag == "form" and self._current_form is not None:
            self.forms.append((self._current_form, self._inputs, list(self._label_for)))
            self._current_form = None
            self._inputs = []
            self._label_for = []

    def handle_data(self, data):
        if self.in_title:
            self.title += data


def local_target(base: Path, value: str):
    """Resolve um href/src local; retorna None para externo/âncora/vazio."""
    value = (value or "").strip()
    if not value or value.startswith(("#", "mailto:", "tel:", "javascript:", "data:")):
        return None
    parsed = urlparse(value)
    if parsed.scheme or parsed.netloc:
        return None
    path = parsed.path
    if not path:
        return None
    candidate = (base / path.lstrip("/")).resolve()
    return candidate


def audit(site: Path):
    errors, warnings, info = [], [], []

    if not site.is_dir():
        return {"ok": False, "errors": [f"pasta não encontrada: {site}"], "warnings": [], "info": []}

    html_files = sorted(p for p in site.rglob("*") if p.suffix.lower() in HTML_EXT)
    if not html_files:
        errors.append("nenhum arquivo HTML encontrado")
        return {"ok": False, "errors": errors, "warnings": warnings, "info": info}

    if not (site / ".nojekyll").exists():
        warnings.append("falta .nojekyll na raiz publicada (necessário se houver pastas com _)")

    css_text = ""
    for css in site.rglob("*.css"):
        try:
            css_text += css.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            pass
    if "prefers-reduced-motion" not in css_text:
        warnings.append("CSS não trata prefers-reduced-motion")

    total_h1 = 0
    for html in html_files:
        rel = html.relative_to(site)
        try:
            text = html.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            errors.append(f"{rel}: não foi possível ler ({exc})")
            continue
        parser = AuditParser()
        try:
            parser.feed(text)
        except Exception as exc:  # parser tolerante
            warnings.append(f"{rel}: HTML com problema de parsing ({exc})")

        if not parser.html_lang:
            errors.append(f"{rel}: <html> sem lang")
        elif not parser.html_lang.lower().startswith("pt"):
            warnings.append(f"{rel}: lang='{parser.html_lang}' (esperado pt-BR)")

        if not parser.title.strip():
            errors.append(f"{rel}: <title> vazio ou ausente")
        elif len(parser.title.strip()) > 70:
            warnings.append(f"{rel}: <title> com {len(parser.title.strip())} caracteres (ideal 50–60)")

        metas = {m.get("name", "").lower(): m.get("content", "") for m in parser.metas if m.get("name")}
        props = {m.get("property", "").lower(): m.get("content", "") for m in parser.metas if m.get("property")}
        if not any(m.get("name", "").lower() == "viewport" for m in parser.metas):
            errors.append(f"{rel}: falta meta viewport")
        if not metas.get("description"):
            warnings.append(f"{rel}: falta meta description")
        elif not (100 <= len(metas["description"]) <= 180):
            warnings.append(f"{rel}: meta description com {len(metas['description'])} caracteres (ideal 140–160)")
        if not props.get("og:title"):
            warnings.append(f"{rel}: falta og:title")
        if not props.get("og:description"):
            warnings.append(f"{rel}: falta og:description")
        if not props.get("og:image"):
            warnings.append(f"{rel}: falta og:image")

        h1_count = parser.headings.count("h1")
        total_h1 += h1_count
        if h1_count == 0:
            errors.append(f"{rel}: nenhum <h1>")
        elif h1_count > 1:
            errors.append(f"{rel}: {h1_count} <h1> (deve haver 1)")

        # Ordem de headings (sem pular níveis)
        prev = 0
        for h in parser.headings:
            level = int(h[1])
            if prev and level > prev + 1:
                warnings.append(f"{rel}: heading salta de h{prev} para h{level}")
            prev = level

        # IDs duplicados
        seen = set()
        for i in parser.ids:
            if i in seen:
                errors.append(f"{rel}: id duplicado '{i}'")
            seen.add(i)

        # Imagens
        for img in parser.images:
            src = (img.get("src") or "").strip()
            alt = img.get("alt")
            if not src:
                errors.append(f"{rel}: <img> sem src")
                continue
            if alt is None:
                errors.append(f"{rel}: imagem '{src}' sem atributo alt")
            if not img.get("width") and not img.get("height") and not img.get("srcset"):
                warnings.append(f"{rel}: imagem '{src}' sem width/height (risco de CLS)")
            target = local_target(html.parent, src)
            if target and not target.exists():
                errors.append(f"{rel}: imagem não encontrada: {src}")
            elif target and target.exists() and target.suffix.lower() in IMG_EXT:
                size = target.stat().st_size
                if size > LARGE_IMAGE:
                    warnings.append(f"{rel}: imagem grande ({size // 1024} KB): {src}")
            if src.startswith("http://"):
                warnings.append(f"{rel}: imagem em http:// (use https)")

        # Links
        for link in parser.links:
            href = (link.get("href") or "").strip()
            if not href:
                errors.append(f"{rel}: <a> sem href")
                continue
            if href == "#":
                warnings.append(f"{rel}: link href='#' sem ação")
            target = local_target(html.parent, href)
            if target and not target.exists():
                errors.append(f"{rel}: link interno não encontrado: {href}")
            if href.startswith("http://"):
                warnings.append(f"{rel}: link http:// (use https): {href}")
            if link.get("target") == "_blank" and "noopener" not in (link.get("rel") or ""):
                warnings.append(f"{rel}: target=_blank sem rel=noopener: {href}")

        # Scripts e CSS locais
        for script in parser.scripts:
            src = (script.get("src") or "").strip()
            if src:
                target = local_target(html.parent, src)
                if target and not target.exists():
                    errors.append(f"{rel}: script não encontrado: {src}")
        for css in parser.stylesheets:
            href = (css.get("href") or "").strip()
            if href:
                target = local_target(html.parent, href)
                if target and not target.exists():
                    errors.append(f"{rel}: CSS não encontrado: {href}")

        # Formulários
        for form, inputs, labels in parser.forms:
            action = (form.get("action") or "").strip()
            if action in {"", "#"}:
                warnings.append(f"{rel}: formulário sem action real (não envia nada)")
            for inp in inputs:
                itype = (inp.get("type") or "text").lower()
                if itype in {"hidden", "submit", "button", "reset", "image"}:
                    continue
                iid = inp.get("id")
                name = inp.get("name") or iid
                if not iid and not name:
                    warnings.append(f"{rel}: campo de formulário sem id/name")
                if iid and iid not in labels:
                    warnings.append(f"{rel}: campo '{iid}' sem <label for>")
                if not inp.get("autocomplete") and itype in {"email", "tel", "name", "password"}:
                    warnings.append(f"{rel}: campo '{iid or name}' sem autocomplete")

        for btn in parser.buttons:
            if not btn.get("type"):
                warnings.append(f"{rel}: <button> sem type")
            if not (btn.get("aria-label") or btn.get("title")):
                # nome acessível pode vir do texto; não é possível saber aqui sem árvore
                pass

        if parser.inline_styles > 8:
            warnings.append(f"{rel}: {parser.inline_styles} estilos inline (prefira CSS externo)")

        if not parser.has_skip_link and html == html_files[0]:
            info.append(f"{rel}: sem skip link para o conteúdo")

        # Recursos de terceiros
        external = [s.get("src") for s in parser.scripts if (s.get("src") or "").startswith("http")]
        if len(external) > 3:
            warnings.append(f"{rel}: {len(external)} scripts externos (cada um é uma dependência)")

    if total_h1 == 0:
        errors.append("nenhum <h1> em nenhuma página")

    # Arquivos essenciais
    if not (site / "index.html").exists():
        errors.append("falta index.html na raiz")
    if not (site / "robots.txt").exists():
        info.append("sem robots.txt (opcional)")
    if not (site / "sitemap.xml").exists():
        info.append("sem sitemap.xml (opcional para site de uma página)")

    # Arquivos muito grandes
    for p in site.rglob("*"):
        if p.is_file() and p.stat().st_size > 2 * 1024 * 1024:
            warnings.append(f"arquivo grande (>2 MB): {p.relative_to(site)}")

    return {"ok": not errors, "errors": errors, "warnings": warnings, "info": info, "pages": len(html_files)}


def main() -> int:
    ap = argparse.ArgumentParser(description="Audita um site estático antes de publicar")
    ap.add_argument("site", help="pasta do site")
    ap.add_argument("--json", action="store_true", help="mostra só o JSON")
    args = ap.parse_args()

    site = Path(args.site).expanduser().resolve()
    result = audit(site)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"\nAuditoria: {site}")
        print(f"Páginas HTML: {result.get('pages', 0)}")
        print(f"\nERROS ({len(result['errors'])}):")
        for e in result["errors"]:
            print(f"  ✗ {e}")
        print(f"\nAVISOS ({len(result['warnings'])}):")
        for w in result["warnings"]:
            print(f"  ! {w}")
        print(f"\nINFO ({len(result['info'])}):")
        for i in result["info"]:
            print(f"  · {i}")
        print("\nRESULTADO:", "APROVADO" if result["ok"] else "REPROVADO (corrija os erros)")
        print(json.dumps(result, ensure_ascii=False))

    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
