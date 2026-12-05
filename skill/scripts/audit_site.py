#!/usr/bin/env python3
"""Audita um site estático: HTML, acessibilidade, SEO, performance, movimento e prontidão para o GitHub Pages.

Uso:
  python audit_site.py "C:/caminho/do/site"
  python audit_site.py "C:/caminho/do/site" --keyword "dentista em Boa Viagem"
  python audit_site.py "C:/caminho/do/site" --budget leve --motion 1
  python audit_site.py "C:/caminho/do/site" --json

Saída: relatório legível + JSON. Código 0 = sem erros; 1 = erros (P0); 2 = uso inválido.
Não instala nada e não acessa a internet.
"""
import argparse
import json
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError):
        pass

HTML_EXT = {".html", ".htm"}
IMG_EXT = {".jpg", ".jpeg", ".png", ".webp", ".avif", ".gif", ".svg"}
FONT_EXT = {".woff2", ".woff", ".ttf", ".otf"}
DOC_FILES = {"README.md", ".nojekyll", ".gitignore", ".gitattributes", "robots.txt", "sitemap.xml"}
LARGE_IMAGE = 300 * 1024
HUGE_IMAGE = 1024 * 1024
MOTION_LIBS = ("gsap", "scrolltrigger", "three", "lenis", "motion", "anime")

BUDGETS = {
    "leve": {"total": 700, "js": 60, "css": 60, "images": 500, "requests": 12},
    "padrao": {"total": 1800, "js": 150, "css": 120, "images": 1400, "requests": 25},
    "rico": {"total": 4000, "js": 400, "css": 200, "images": 3200, "requests": 40},
}


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", text or "")
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", text.lower()).strip()


def strip_html_comments(text: str) -> str:
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def strip_js_comments(code: str) -> str:
    """Remove comentários JS sem quebrar strings (URLs com // continuam inteiras)."""
    pattern = re.compile(
        r"(\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`)|/\*.*?\*/|//[^\n]*",
        re.S,
    )
    return pattern.sub(lambda m: m.group(1) or "", code)


class AuditParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.html_attrs = {}
        self.body_attrs = {}
        self.title = ""
        self.in_title = False
        self.in_head = False
        self.in_body = False
        self.metas = []
        self.links = []
        self.stylesheets = []
        self.headings = []
        self.images = []
        self.sources = []
        self.videos = []
        self.iframes = []
        self.anchors = []
        self.scripts = []
        self.forms = []
        self.buttons = []
        self.ids = []
        self.jsonld = []
        self.inline_styles = 0
        self.has_skip_link = False
        self.visible_text = []

        self._current_heading = None
        self._heading_text = []
        self._current_anchor = None
        self._anchor_text = []
        self._current_script = None
        self._script_text = []
        self._in_script = False
        self._in_style = False
        self._current_form = None
        self._inputs = []
        self._label_for = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.html_attrs = a
        elif tag == "head":
            self.in_head = True
        elif tag == "body":
            self.in_body = True
            self.body_attrs = a
        elif tag == "title":
            self.in_title = True
        elif tag == "meta":
            self.metas.append(a)
        elif tag == "link":
            self.links.append(a)
            rel = (a.get("rel") or "").lower()
            if "stylesheet" in rel:
                self.stylesheets.append(a)
        elif tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self._current_heading = tag
            self._heading_text = []
        elif tag == "img":
            self.images.append(a)
        elif tag == "source":
            self.sources.append(a)
        elif tag == "video":
            self.videos.append(a)
        elif tag == "iframe":
            self.iframes.append(a)
        elif tag == "a":
            self._current_anchor = a
            self._anchor_text = []
            href = (a.get("href") or "").strip()
            if href.startswith("#conteudo") or href in {"#main", "#content", "#conteúdo"}:
                self.has_skip_link = True
        elif tag == "script":
            self._current_script = a
            self._script_text = []
            self._in_script = True
            if "ld+json" in (a.get("type") or "").lower():
                self.jsonld.append(a)
        elif tag == "style":
            self._in_style = True
        elif tag == "form":
            self._current_form = a
            self._inputs = []
            self._label_for = []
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
        if tag == "head":
            self.in_head = False
        elif tag == "body":
            self.in_body = False
        elif tag == "title":
            self.in_title = False
        elif tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            if self._current_heading == tag:
                self.headings.append((tag, "".join(self._heading_text).strip()))
                self._current_heading = None
                self._heading_text = []
        elif tag == "a":
            if self._current_anchor is not None:
                anchor = dict(self._current_anchor)
                anchor["_text"] = "".join(self._anchor_text).strip()
                self.anchors.append(anchor)
                self._current_anchor = None
                self._anchor_text = []
        elif tag == "script":
            if self._current_script is not None:
                script = dict(self._current_script)
                script["_inline"] = "".join(self._script_text).strip()
                self.scripts.append(script)
                self._current_script = None
                self._script_text = []
            self._in_script = False
        elif tag == "style":
            self._in_style = False
        elif tag == "form" and self._current_form is not None:
            self.forms.append((self._current_form, self._inputs, list(self._label_for)))
            self._current_form = None
            self._inputs = []
            self._label_for = []

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        if self._current_heading is not None:
            self._heading_text.append(data)
        if self._current_anchor is not None:
            self._anchor_text.append(data)
        if self._in_script and self._current_script is not None:
            self._script_text.append(data)
        if self.in_body and not self._in_script and not self._in_style:
            self.visible_text.append(data)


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
    return (base / path.lstrip("/")).resolve()


def srcset_urls(value: str):
    for part in (value or "").split(","):
        url = part.strip().split(" ")[0].strip()
        if url:
            yield url


def add_ref(refs: set[Path], base: Path, value: str) -> None:
    target = local_target(base, value)
    if target is not None:
        refs.add(target)


def check_budget(metrics: dict, name: str, errors: list, warnings: list) -> dict:
    limits = BUDGETS[name]
    over = []
    checks = [
        ("total", metrics["total_kb"], limits["total"], 1.5),
        ("js", metrics["js_kb"], limits["js"], 2.0),
        ("css", metrics["css_kb"], limits["css"], 2.0),
        ("images", metrics["images_kb"], limits["images"], 1.5),
    ]
    for label, value, limit, hard in checks:
        if value > limit * hard:
            errors.append(f"budget {name}: {label} em {value:.0f} KB (limite {limit} KB, >{hard:.0f}×)")
            over.append(label)
        elif value > limit:
            warnings.append(f"budget {name}: {label} em {value:.0f} KB (limite {limit} KB)")
            over.append(label)
    if metrics["requests"] > limits["requests"] * 1.5:
        warnings.append(f"budget {name}: {metrics['requests']} requisições (limite {limits['requests']})")
        over.append("requests")
    elif metrics["requests"] > limits["requests"]:
        warnings.append(f"budget {name}: {metrics['requests']} requisições (limite {limits['requests']})")
        over.append("requests")
    return {"name": name, "limits": limits, "ok": not over, "over": over}


def audit(site: Path, keyword: str = "", budget: str = "padrao", motion: int | None = None):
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
    js_text = ""
    refs: set[Path] = set()
    external_assets: set[str] = set()
    css_files = sorted(site.rglob("*.css"))
    for css in css_files:
        try:
            css_content = css.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        css_text += css_content
        for match in re.finditer(r"url\((['\"]?)([^)'\"]+)\1\)", css_content):
            url = match.group(2).strip()
            if url.startswith("http"):
                external_assets.add(url)
            elif not url.startswith(("data:", "#")):
                add_ref(refs, css.parent, url)
    for js in sorted(site.rglob("*.js")):
        try:
            js_text += strip_js_comments(js.read_text(encoding="utf-8", errors="ignore")) + "\n"
        except OSError:
            pass
    if "prefers-reduced-motion" not in css_text:
        warnings.append("CSS não trata prefers-reduced-motion")
    if "prefers-reduced-data" not in css_text:
        info.append("CSS não trata prefers-reduced-data (recomendado se houver vídeo/lib)")
    if "@import" in css_text:
        warnings.append("CSS usa @import (bloqueia renderização; prefira <link>)")
    for block in re.findall(r"@font-face\s*\{[^}]*\}", css_text, flags=re.S | re.I):
        if "font-display" not in block.lower():
            warnings.append("há @font-face sem font-display (risco de texto invisível)")
            break

    titles: dict[str, list[str]] = {}
    descriptions: dict[str, list[str]] = {}
    total_h1 = 0
    declared_motion = None
    declared_archetype = None
    all_jsonld = []
    total_html_bytes = 0

    for html in html_files:
        rel = html.relative_to(site)
        try:
            text = html.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            errors.append(f"{rel}: não foi possível ler ({exc})")
            continue
        total_html_bytes += len(text.encode("utf-8", errors="replace"))
        parser = AuditParser()
        try:
            parser.feed(text)
        except Exception as exc:  # parser tolerante
            warnings.append(f"{rel}: HTML com problema de parsing ({exc})")

        html_attrs = parser.html_attrs
        lang = (html_attrs.get("lang") or "").strip()
        if not lang:
            errors.append(f"{rel}: <html> sem lang")
        elif not lang.lower().startswith("pt"):
            warnings.append(f"{rel}: lang='{lang}' (esperado pt-BR)")

        if html_attrs.get("data-motion"):
            try:
                declared_motion = int(html_attrs["data-motion"])
            except ValueError:
                warnings.append(f"{rel}: data-motion='{html_attrs['data-motion']}' não é 0–3")
        else:
            warnings.append(f"{rel}: falta data-motion no <html> (tier não declarado)")
        declared_archetype = declared_archetype or html_attrs.get("data-archetype")

        title = re.sub(r"\s+", " ", parser.title).strip()
        if not title:
            errors.append(f"{rel}: <title> vazio ou ausente")
        else:
            titles.setdefault(title, []).append(str(rel))
            if len(title) > 65:
                warnings.append(f"{rel}: <title> com {len(title)} caracteres (ideal 50–60)")
            elif len(title) < 15:
                warnings.append(f"{rel}: <title> muito curto ({len(title)} caracteres)")

        metas = {m.get("name", "").lower(): m.get("content", "") for m in parser.metas if m.get("name")}
        props = {m.get("property", "").lower(): m.get("content", "") for m in parser.metas if m.get("property")}
        viewport = next((m.get("content", "") for m in parser.metas if m.get("name", "").lower() == "viewport"), "")
        if not viewport:
            errors.append(f"{rel}: falta meta viewport")
        elif "user-scalable=no" in viewport.lower() or "maximum-scale=1" in viewport.lower():
            warnings.append(f"{rel}: viewport bloqueia zoom (acessibilidade)")

        is_error_page = html.name.lower() == "404.html"
        description = metas.get("description", "").strip()
        if not is_error_page:
            if not description:
                warnings.append(f"{rel}: falta meta description")
            else:
                descriptions.setdefault(description, []).append(str(rel))
                if not (100 <= len(description) <= 180):
                    warnings.append(f"{rel}: meta description com {len(description)} caracteres (ideal 140–160)")

            if not props.get("og:title"):
                warnings.append(f"{rel}: falta og:title")
            if not props.get("og:description"):
                warnings.append(f"{rel}: falta og:description")
            if not props.get("og:image"):
                warnings.append(f"{rel}: falta og:image")
            if not props.get("og:url"):
                info.append(f"{rel}: falta og:url (o publish injeta com a URL final)")
            if not props.get("og:type"):
                info.append(f"{rel}: falta og:type")
            if not metas.get("twitter:card"):
                info.append(f"{rel}: falta twitter:card")

            robots_meta = (metas.get("robots") or "").lower()
            if "noindex" in robots_meta:
                warnings.append(f"{rel}: meta robots com noindex (não publique assim)")

            canonical = next(
                (l.get("href", "") for l in parser.links if "canonical" in (l.get("rel") or "").lower()),
                "",
            )
            if not canonical:
                info.append(f"{rel}: falta <link rel=canonical> (o publish injeta com a URL final)")
            elif not canonical.startswith(("http://", "https://")):
                warnings.append(f"{rel}: canonical não é absoluto: {canonical}")
        else:
            if "noindex" not in (metas.get("robots") or "").lower():
                info.append(f"{rel}: 404 sem meta robots noindex")

        if not is_error_page and not any("icon" in (l.get("rel") or "").lower() for l in parser.links):
            warnings.append(f"{rel}: falta favicon")

        h1_count = sum(1 for tag, _ in parser.headings if tag == "h1")
        total_h1 += h1_count
        if h1_count == 0:
            errors.append(f"{rel}: nenhum <h1>")
        elif h1_count > 1:
            errors.append(f"{rel}: {h1_count} <h1> (deve haver 1)")

        prev = 0
        for tag, heading_text in parser.headings:
            level = int(tag[1])
            if prev and level > prev + 1:
                warnings.append(f"{rel}: heading salta de h{prev} para h{level}")
            if not heading_text:
                warnings.append(f"{rel}: <{tag}> vazio")
            prev = level

        seen = set()
        for i in parser.ids:
            if i in seen:
                errors.append(f"{rel}: id duplicado '{i}'")
            seen.add(i)

        # Imagens
        for index, img in enumerate(parser.images):
            src = (img.get("src") or "").strip()
            alt = img.get("alt")
            if not src:
                errors.append(f"{rel}: <img> sem src")
                continue
            if alt is None:
                errors.append(f"{rel}: imagem '{src}' sem atributo alt")
            elif alt and re.search(r"\.(jpg|jpeg|png|webp|avif|gif|svg)$", alt, re.I):
                warnings.append(f"{rel}: alt parece nome de arquivo: '{alt}'")
            if not img.get("width") and not img.get("height") and not img.get("srcset"):
                warnings.append(f"{rel}: imagem '{src}' sem width/height (risco de CLS)")
            target = local_target(html.parent, src)
            if target and not target.exists():
                errors.append(f"{rel}: imagem não encontrada: {src}")
            elif target and target.exists() and target.suffix.lower() in IMG_EXT:
                size = target.stat().st_size
                if size > HUGE_IMAGE:
                    warnings.append(f"{rel}: imagem muito grande ({size // 1024} KB): {src}")
                elif size > LARGE_IMAGE:
                    warnings.append(f"{rel}: imagem grande ({size // 1024} KB): {src}")
                if target.suffix.lower() in {".jpg", ".jpeg", ".png"} and size > 100 * 1024:
                    info.append(f"{rel}: considere WebP/AVIF para '{src}' ({size // 1024} KB)")
                if size > 100 * 1024 and not img.get("srcset"):
                    info.append(f"{rel}: imagem '{src}' sem srcset (responsivo)")
                add_ref(refs, html.parent, src)
            if src.startswith("http://"):
                warnings.append(f"{rel}: imagem em http:// (use https)")
            if index == 0:
                if (img.get("loading") or "").lower() == "lazy":
                    warnings.append(f"{rel}: primeira imagem com loading=lazy (atrasa o LCP)")
                if not img.get("fetchpriority"):
                    info.append(f"{rel}: primeira imagem sem fetchpriority=high")
            else:
                if (img.get("loading") or "").lower() != "lazy":
                    warnings.append(f"{rel}: imagem '{src}' sem loading=lazy")
                if not img.get("decoding"):
                    info.append(f"{rel}: imagem '{src}' sem decoding=async")

        for source in parser.sources:
            for url in srcset_urls(source.get("srcset", "")):
                add_ref(refs, html.parent, url)
            add_ref(refs, html.parent, source.get("src", ""))

        for video in parser.videos:
            if video.get("autoplay") is not None:
                warnings.append(f"{rel}: vídeo com autoplay (custo de dados)")
                if video.get("muted") is None:
                    warnings.append(f"{rel}: vídeo com autoplay e sem muted")
            if not video.get("poster"):
                info.append(f"{rel}: vídeo sem poster")
            add_ref(refs, html.parent, video.get("src", ""))
            add_ref(refs, html.parent, video.get("poster", ""))

        for iframe in parser.iframes:
            if not iframe.get("title"):
                warnings.append(f"{rel}: iframe sem title (acessibilidade)")
            if (iframe.get("loading") or "").lower() != "lazy":
                warnings.append(f"{rel}: iframe sem loading=lazy")
            src = (iframe.get("src") or "").strip()
            if src.startswith("http"):
                external_assets.add(src)

        # Links
        for link in parser.anchors:
            href = (link.get("href") or "").strip()
            if not href:
                errors.append(f"{rel}: <a> sem href")
                continue
            if href == "#":
                warnings.append(f"{rel}: link href='#' sem ação")
            if not link.get("_text") and not link.get("aria-label") and not link.get("title"):
                warnings.append(f"{rel}: link sem texto nem aria-label: {href}")
            target = local_target(html.parent, href)
            if target and not target.exists():
                errors.append(f"{rel}: link interno não encontrado: {href}")
            if href.startswith("http://"):
                warnings.append(f"{rel}: link http:// (use https): {href}")
            if link.get("target") == "_blank" and "noopener" not in (link.get("rel") or ""):
                warnings.append(f"{rel}: target=_blank sem rel=noopener: {href}")

        # Scripts e CSS
        external_scripts = []
        for script in parser.scripts:
            src = (script.get("src") or "").strip()
            if src:
                add_ref(refs, html.parent, src)
                if src.startswith("http"):
                    external_scripts.append(src)
                    external_assets.add(src)
                else:
                    target = local_target(html.parent, src)
                    if target and not target.exists():
                        errors.append(f"{rel}: script não encontrado: {src}")
                if parser.in_head and not script.get("defer") and not script.get("async") and (script.get("type") or "") != "module":
                    warnings.append(f"{rel}: script no <head> sem defer/async: {src}")
            inline = script.get("_inline", "")
            if inline and any(lib in inline.lower() for lib in MOTION_LIBS):
                external_assets.add("inline-animation-lib")
        if len(external_scripts) > 3:
            warnings.append(f"{rel}: {len(external_scripts)} scripts externos (cada um é uma dependência)")

        for css in parser.stylesheets:
            href = (css.get("href") or "").strip()
            if not href:
                continue
            add_ref(refs, html.parent, href)
            if href.startswith("http"):
                external_assets.add(href)
            else:
                target = local_target(html.parent, href)
                if target and not target.exists():
                    errors.append(f"{rel}: CSS não encontrado: {href}")
        if len(parser.stylesheets) > 4:
            warnings.append(f"{rel}: {len(parser.stylesheets)} folhas de estilo (consolide)")

        # Google Fonts
        for link in parser.links:
            href = (link.get("href") or "").replace("&amp;", "&")
            if "fonts.googleapis.com" in href and ("/css" in href or "family=" in href):
                families = re.findall(r"family=([^&]+)", href)
                if len(families) > 2:
                    warnings.append(f"{rel}: {len(families)} famílias de fonte (máximo 2)")
                if "display=swap" not in href:
                    warnings.append(f"{rel}: Google Fonts sem display=swap")
                if not any("fonts.gstatic.com" in (l.get("href") or "") for l in parser.links):
                    info.append(f"{rel}: falta preconnect para fonts.gstatic.com")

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
                if not inp.get("autocomplete") and itype in {"email", "tel", "password"}:
                    warnings.append(f"{rel}: campo '{iid or name}' sem autocomplete")

        for btn in parser.buttons:
            if not btn.get("type"):
                warnings.append(f"{rel}: <button> sem type")

        if parser.inline_styles > 8:
            warnings.append(f"{rel}: {parser.inline_styles} estilos inline (prefira CSS externo)")

        if not parser.has_skip_link and html.name.lower() == "index.html":
            info.append(f"{rel}: sem skip link para o conteúdo")

        # JSON-LD
        for script in parser.scripts:
            if "ld+json" not in (script.get("type") or "").lower():
                continue
            raw = script.get("_inline", "").strip()
            if not raw:
                warnings.append(f"{rel}: JSON-LD vazio")
                continue
            try:
                data = json.loads(raw)
            except ValueError as exc:
                errors.append(f"{rel}: JSON-LD inválido ({exc})")
                continue
            all_jsonld.append(data)
            context = str(data.get("@context", "")) if isinstance(data, dict) else ""
            if "schema.org" not in context:
                warnings.append(f"{rel}: JSON-LD sem @context schema.org")
            if isinstance(data, dict) and not data.get("@type"):
                warnings.append(f"{rel}: JSON-LD sem @type")

        # Texto visível para densidade de keyword
        visible = re.sub(r"\s+", " ", "".join(parser.visible_text)).strip()
        if keyword and not is_error_page:
            kw = normalize(keyword)
            haystack = normalize(visible)
            occurrences = haystack.count(kw) if kw else 0
            words = len(re.findall(r"\w+", haystack))
            density = (occurrences / words * 100) if words else 0
            title_n = normalize(title)
            h1_text = next((t for tag, t in parser.headings if tag == "h1"), "")
            h1_n = normalize(h1_text)
            desc_n = normalize(description)
            if kw and kw not in title_n:
                warnings.append(f"{rel}: palavra-chave '{keyword}' não está no <title>")
            if kw and kw not in h1_n:
                warnings.append(f"{rel}: palavra-chave '{keyword}' não está no <h1>")
            if kw and desc_n and kw not in desc_n:
                warnings.append(f"{rel}: palavra-chave '{keyword}' não está na meta description")
            if occurrences == 0:
                warnings.append(f"{rel}: palavra-chave '{keyword}' não aparece no texto visível")
            elif density > 3.5:
                warnings.append(f"{rel}: densidade de '{keyword}' em {density:.1f}% (parece stuffing)")
            elif density < 0.2 and words > 150:
                info.append(f"{rel}: densidade de '{keyword}' baixa ({density:.1f}%)")
            keyword_metrics = {
                "keyword": keyword,
                "occurrences": occurrences,
                "words": words,
                "density": round(density, 2),
                "in_title": bool(kw and kw in title_n),
                "in_h1": bool(kw and kw in h1_n),
                "in_description": bool(kw and desc_n and kw in desc_n),
            }
        else:
            keyword_metrics = None

    if total_h1 == 0:
        errors.append("nenhum <h1> em nenhuma página")

    for title, where in titles.items():
        if len(where) > 1:
            warnings.append(f"título duplicado em {', '.join(where)}: {title[:60]}")
    for desc, where in descriptions.items():
        if len(where) > 1:
            warnings.append(f"meta description duplicada em {', '.join(where)}")

    # Arquivos essenciais
    if not (site / "index.html").exists():
        errors.append("falta index.html na raiz")
    if not (site / "robots.txt").exists():
        info.append("sem robots.txt (o publish gera com a URL final)")
    if not (site / "sitemap.xml").exists():
        info.append("sem sitemap.xml (o publish gera com a URL final)")
    if len(html_files) > 1 and not (site / "404.html").exists():
        warnings.append("site com várias páginas sem 404.html")

    sitemap = site / "sitemap.xml"
    if sitemap.exists():
        try:
            root = ET.fromstring(sitemap.read_text(encoding="utf-8", errors="replace"))
            locs = [el.text for el in root.iter() if el.tag.endswith("loc") and el.text]
            if not locs:
                warnings.append("sitemap.xml sem <loc>")
            elif len(html_files) > 1 and len(locs) < len(html_files) - (1 if (site / "404.html").exists() else 0):
                warnings.append(f"sitemap.xml tem {len(locs)} URLs para {len(html_files)} páginas")
        except ET.ParseError as exc:
            errors.append(f"sitemap.xml inválido ({exc})")

    robots = site / "robots.txt"
    if robots.exists():
        robots_text = robots.read_text(encoding="utf-8", errors="replace")
        if re.search(r"disallow:\s*/\s*$", robots_text, flags=re.I | re.M):
            errors.append("robots.txt bloqueia o site inteiro (Disallow: /)")
        if "sitemap:" not in robots_text.lower():
            info.append("robots.txt sem linha Sitemap:")

    # Arquivos e peso
    all_files = [p for p in site.rglob("*") if p.is_file() and ".git" not in p.parts]
    content_files = [
        p for p in all_files
        if p.name not in DOC_FILES and p.suffix.lower() not in {".pyc"}
    ]
    total_bytes = sum(p.stat().st_size for p in content_files)
    referenced = {p for p in refs if p.exists()}
    referenced_bytes = sum(p.stat().st_size for p in referenced)
    js_bytes = sum(p.stat().st_size for p in referenced if p.suffix.lower() == ".js")
    css_bytes = sum(p.stat().st_size for p in referenced if p.suffix.lower() == ".css")
    image_bytes = sum(p.stat().st_size for p in referenced if p.suffix.lower() in IMG_EXT)
    font_bytes = sum(p.stat().st_size for p in referenced if p.suffix.lower() in FONT_EXT)
    requests = len(referenced) + len(external_assets)

    metrics = {
        "pages": len(html_files),
        "requests": requests,
        "external_requests": len(external_assets),
        "bytes": {
            "html": total_html_bytes,
            "css": css_bytes,
            "js": js_bytes,
            "images": image_bytes,
            "fonts": font_bytes,
            "referenced": referenced_bytes,
            "total": total_bytes,
        },
        "kb": {
            "total": round(referenced_bytes / 1024, 1),
            "all_files": round(total_bytes / 1024, 1),
            "css": round(css_bytes / 1024, 1),
            "js": round(js_bytes / 1024, 1),
            "images": round(image_bytes / 1024, 1),
            "fonts": round(font_bytes / 1024, 1),
        },
        "declared_motion": declared_motion,
        "expected_motion": motion,
        "archetype": declared_archetype,
        "keyword": keyword_metrics,
    }
    metrics["total_kb"] = metrics["kb"]["total"]
    metrics["js_kb"] = metrics["kb"]["js"]
    metrics["css_kb"] = metrics["kb"]["css"]
    metrics["images_kb"] = metrics["kb"]["images"]

    budget_result = check_budget(metrics, budget, errors, warnings)
    metrics["budget"] = budget_result

    # Movimento
    libs = set()
    for script in re.findall(r"(?:src|href)=[\"']([^\"']+)[\"']", " ".join(p.read_text(encoding="utf-8", errors="ignore") for p in html_files)):
        low = script.lower()
        for lib in MOTION_LIBS:
            if lib in low:
                libs.add(lib)
    inline_scripts = []
    for p in html_files:
        text = p.read_text(encoding="utf-8", errors="ignore")
        inline_scripts.extend(re.findall(r"<script\b[^>]*>(.*?)</script>", text, flags=re.S | re.I))
    inline_all = strip_js_comments(strip_html_comments(" ".join(inline_scripts))).lower()
    all_js = (inline_all + " " + js_text).lower()
    all_js = all_js.replace("prefers-reduced-motion", "")
    for lib in MOTION_LIBS:
        if lib in all_js and ("import(" in all_js or f"{lib}." in all_js):
            libs.add(lib)

    if motion is not None and declared_motion is not None and declared_motion != motion:
        warnings.append(f"data-motion={declared_motion}, mas o esperado era {motion}")
    if motion == 0 and libs:
        warnings.append(f"tier 0 não deveria carregar lib de animação: {', '.join(sorted(libs))}")
    if motion == 1 and libs:
        warnings.append(f"tier 1 deveria ser CSS puro; libs encontradas: {', '.join(sorted(libs))}")
    if motion == 2 and not libs and "animation-timeline" not in css_text and "intersectionobserver" not in all_js:
        info.append("tier 2 sem lib, scroll-driven ou IntersectionObserver (reveals podem não acontecer)")
    if motion == 3:
        if not libs and "animation-timeline" not in css_text:
            info.append("tier 3 sem lib nem scroll-driven (a cena pode não existir)")
        if "prefers-reduced-data" not in css_text and "reduced-data" not in all_js:
            warnings.append("tier 3 sem fallback de prefers-reduced-data")
    metrics["motion"] = {
        "declared": declared_motion,
        "expected": motion,
        "libs": sorted(libs),
    }

    # Arquivos não referenciados
    known = {p.resolve() for p in html_files}
    unused = [p for p in content_files if p.resolve() not in referenced and p.resolve() not in known]
    if len(unused) > 2:
        names = ", ".join(str(p.relative_to(site)) for p in unused[:5])
        info.append(f"{len(unused)} arquivos não referenciados no HTML (ex.: {names})")

    # Documentos do projeto (se existirem ao lado de site/)
    project = site.parent
    for doc in ("brief.md", "plano.md", "copy.md", "design.md"):
        if not (project / doc).exists():
            info.append(f"documento ausente no projeto: {doc}")
    if not (project / "design-direction.md").exists():
        info.append("sem design-direction.md (direção de arte não registrada)")

    # Arquivos muito grandes
    for p in all_files:
        if p.stat().st_size > 2 * 1024 * 1024:
            warnings.append(f"arquivo grande (>2 MB): {p.relative_to(site)}")

    return {
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "info": info,
        "pages": len(html_files),
        "metrics": metrics,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Audita um site estático antes de publicar")
    ap.add_argument("site", help="pasta do site")
    ap.add_argument("--keyword", default="", help="palavra-chave principal para checar SEO on-page")
    ap.add_argument("--budget", choices=["leve", "padrao", "rico"], default="padrao", help="orçamento de dados")
    ap.add_argument("--motion", type=int, choices=[0, 1, 2, 3], help="tier de movimento esperado")
    ap.add_argument("--json", action="store_true", help="mostra só o JSON")
    args = ap.parse_args()

    site = Path(args.site).expanduser().resolve()
    result = audit(site, keyword=args.keyword, budget=args.budget, motion=args.motion)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        metrics = result.get("metrics", {})
        kb = metrics.get("kb", {})
        budget = metrics.get("budget", {})
        motion = metrics.get("motion", {})
        print(f"\nAuditoria: {site}")
        print(f"Páginas HTML: {result.get('pages', 0)}")
        print(
            f"Peso: {kb.get('total', 0)} KB referenciados · "
            f"{kb.get('js', 0)} KB JS · {kb.get('css', 0)} KB CSS · "
            f"{kb.get('images', 0)} KB imagens · {metrics.get('requests', 0)} requisições"
        )
        print(f"Budget: {budget.get('name', '-')} — {'OK' if budget.get('ok') else 'estourado: ' + ', '.join(budget.get('over', []))}")
        print(f"Movimento: declarado {motion.get('declared', '-')} · esperado {motion.get('expected', '-')} · libs {', '.join(motion.get('libs', [])) or 'nenhuma'}")
        if metrics.get("keyword"):
            kw = metrics["keyword"]
            print(f"Keyword: '{kw['keyword']}' · {kw['occurrences']}× · {kw['density']}% · title={kw['in_title']} h1={kw['in_h1']}")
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
