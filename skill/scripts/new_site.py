#!/usr/bin/env python3
"""Cria um projeto de site a partir do template da agência.

Uso:
  python new_site.py --name meu-site --title "Meu Site"
  python new_site.py --name clinica-vida --title "Clínica Vida" --keyword "dentista em Boa Viagem"
  python new_site.py --name festival --archetype cinematic --motion 3 --budget rico
  python new_site.py --name clinica --vibe saude --motion 1 --budget leve

Cria:
  <dest>/<slug>/
    brief.md, plano.md, copy.md, design.md, design-direction.md, qa-report.md
    site/  (index.html, styles.css, script.js, 404.html, assets/, .nojekyll)

Aplica automaticamente uma direção de arte única (pick_style.py): paleta,
tipografia, layout, motivo, tier de movimento e orçamento de dados.
Nunca sobrescreve uma pasta existente. Saída em JSON.
"""
import argparse
import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path

SLUG_RE = re.compile(r"^[a-z][a-z0-9-]{1,50}$")

# Garante que o script funcione tanto importado quanto executado direto.
sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from backgrounds import BACKGROUNDS
    from compositions import COMPOSITIONS
    from pick_style import ARCHETYPES, design_direction_md, load_recent_styles, pick
    from signatures import SIGNATURES
except ImportError:  # pragma: no cover
    ARCHETYPES = {}
    BACKGROUNDS = {}
    COMPOSITIONS = {}
    SIGNATURES = {}
    design_direction_md = None
    load_recent_styles = None
    pick = None


def default_dest() -> Path:
    local = Path.home() / "AppData" / "Local" if sys.platform == "win32" else Path.home() / ".local" / "share"
    return local / "hermes" / "web-agency" / "projects"


def replace_tokens(text: str, style: dict | None) -> str:
    """Troca o bloco @tokens pelo CSS gerado."""
    if not style:
        return text
    return re.sub(
        r"/\* @tokens:start \*/.*?/\* @tokens:end \*/",
        style["css_tokens"],
        text,
        count=1,
        flags=re.S,
    )


def replace_fonts(text: str, style: dict | None) -> str:
    """Troca o bloco @fonts pelo link do Google Fonts gerado."""
    if not style:
        return text
    return re.sub(
        r"<!-- @fonts:start -->.*?<!-- @fonts:end -->",
        style["fonts_html"],
        text,
        count=1,
        flags=re.S,
    )


def replace_html_block(text: str, name: str, content: str) -> str:
    """Preenche um marcador HTML `<!-- @name:start --> ... <!-- @name:end -->`."""
    pattern = rf"<!-- @{name}:start -->.*?<!-- @{name}:end -->"
    replacement = f"<!-- @{name}:start -->\n{content}\n<!-- @{name}:end -->"
    return re.sub(pattern, replacement, text, count=1, flags=re.S)


def replace_comment_block(text: str, name: str, content: str) -> str:
    """Preenche um marcador CSS/JS `/* @name:start */ ... /* @name:end */`."""
    pattern = rf"/\* @{name}:start \*/.*?/\* @{name}:end \*/"
    replacement = f"/* @{name}:start */\n{content}\n/* @{name}:end */"
    return re.sub(pattern, replacement, text, count=1, flags=re.S)


def main() -> int:
    ap = argparse.ArgumentParser(description="Cria um projeto de site da agência")
    ap.add_argument("--name", required=True, help="slug do projeto (minúsculas, números e hífens)")
    ap.add_argument("--title", default="", help="nome legível do projeto")
    ap.add_argument("--dest", default=str(default_dest()), help="pasta onde criar o projeto")
    ap.add_argument("--template", default="", help="pasta do template (padrão: site-starter ao lado da skill)")
    ap.add_argument("--keyword", default="", help="palavra-chave principal (SEO)")
    ap.add_argument("--archetype", choices=sorted(ARCHETYPES), help="força um arquétipo de direção de arte")
    ap.add_argument("--vibe", default="", help="filtra arquétipos por contexto (ex.: saude, tech, luxo)")
    ap.add_argument("--motion", type=int, choices=[0, 1, 2, 3], help="tier de movimento (0–3)")
    ap.add_argument("--budget", choices=["leve", "padrao", "rico"], help="orçamento de dados")
    ap.add_argument("--background", choices=sorted(BACKGROUNDS), help="força um fundo")
    ap.add_argument("--composition", choices=sorted(COMPOSITIONS), help="força uma composição")
    ap.add_argument("--signature", choices=sorted(SIGNATURES), help="força uma assinatura")
    ap.add_argument("--seed", default="", help="seed alternativa para variar a direção")
    ap.add_argument("--avoid-recent", default="", help="pasta de projetos para o motor de variedade (padrão: --dest)")
    ap.add_argument("--no-variety", action="store_true", help="não compara com os últimos projetos")
    ap.add_argument("--no-style", action="store_true", help="não gera direção de arte; mantém o starter neutro")
    args = ap.parse_args()

    slug = args.name.strip().lower()
    if not SLUG_RE.match(slug):
        print("ERRO: nome inválido. Use minúsculas, números e hífens, começando por letra (2–51).", file=sys.stderr)
        return 1

    title = args.title.strip() or slug.replace("-", " ").title()
    dest = Path(args.dest).expanduser().resolve()
    project = dest / slug
    if project.exists():
        print(f"ERRO: a pasta já existe e não será sobrescrita: {project}", file=sys.stderr)
        return 1

    skill_dir = Path(__file__).resolve().parent.parent
    template = Path(args.template).expanduser().resolve() if args.template else skill_dir / "templates" / "site-starter"
    if not (template / "index.html").is_file():
        print(f"ERRO: template não encontrado em {template}", file=sys.stderr)
        return 1

    style = None
    if not args.no_style and pick is not None:
        avoid: list[dict[str, str]] = []
        if not args.no_variety and load_recent_styles is not None:
            recent_dir = Path(args.avoid_recent).expanduser().resolve() if args.avoid_recent else dest
            avoid = load_recent_styles(recent_dir)
        try:
            style = pick(
                slug=slug,
                archetype=args.archetype,
                vibe=args.vibe or None,
                motion=args.motion,
                budget=args.budget,
                seed=args.seed or None,
                background=args.background or None,
                composition=args.composition or None,
                signature=args.signature or None,
                avoid=avoid,
            )
        except ValueError as exc:
            print(f"ERRO: {exc}", file=sys.stderr)
            return 1

    project.mkdir(parents=True)
    (project / "site").mkdir()

    # Copia o site
    for item in template.iterdir():
        target = project / "site" / item.name
        if item.is_dir():
            shutil.copytree(item, target, dirs_exist_ok=True)
        else:
            shutil.copy2(item, target)

    keyword = args.keyword.strip() or "[definir palavra-chave]"
    if style:
        motion_tier = str(style["motion"]["tier"])
        motion_signature = style["motion"]["signature"]
        budget = f'{style["budget"]["name"]} — {style["budget"]["label"]}'
        archetype = f'{style["archetype_name"]} ({style["archetype"]})'
        concept = style["concept"]
        palette = style["palette"]["name"]
        type_pair = style["typography"]["name"]
        layout = style["layout"]
        motif = style["motif"]
        background_name = f'{style["background"]["name"]} — {style["background"]["description"]}'
        composition_name = f'{style["composition"]["name"]} — {style["composition"]["description"]}'
        signature_name = f'{style["signature"]["name"]} — {style["signature"]["description"]}'
        bg_hex = style["palette"]["bg_hex"]
        accent_hex = style["palette"]["accent_hex"]
        fonts_url = style["fonts_url"]
    else:
        motion_tier = "1"
        motion_signature = "a definir"
        budget = "padrao — a definir"
        archetype = "a definir"
        concept = "a definir"
        palette = "a definir"
        type_pair = "a definir"
        layout = "a definir"
        motif = "a definir"
        background_name = "a definir"
        composition_name = "a definir"
        signature_name = "a definir"
        bg_hex = "#f6f6f3"
        accent_hex = "#2f5d50"
        fonts_url = "a definir"

    replacements = {
        "{{PROJECT_NAME}}": title,
        "{{NOME_DO_PROJETO}}": title,
        "{{PROJECT_SLUG}}": slug,
        "{{YEAR}}": str(date.today().year),
        "{{DATE}}": date.today().isoformat(),
        "{{ARCHETYPE_ID}}": style["archetype"] if style else "starter",
        "{{SUGGESTED_ARCHETYPE}}": archetype,
        "{{CONCEPT}}": concept,
        "{{PALETTE_NAME}}": palette,
        "{{TYPE_PAIR}}": type_pair,
        "{{LAYOUT}}": layout,
        "{{MOTIF}}": motif,
        "{{MOTION_TIER}}": motion_tier,
        "{{MOTION_SIGNATURE}}": motion_signature,
        "{{SUGGESTED_MOTION}}": motion_tier,
        "{{SUGGESTED_BUDGET}}": budget,
        "{{BACKGROUND_ID}}": style["background"]["id"] if style else "none",
        "{{BACKGROUND_NAME}}": background_name,
        "{{COMPOSITION_ID}}": style["composition"]["id"] if style else "none",
        "{{COMPOSITION_NAME}}": composition_name,
        "{{SIGNATURE_ID}}": style["signature"]["id"] if style else "none",
        "{{SIGNATURE_NAME}}": signature_name,
        "{{DATA_BUDGET}}": budget,
        "{{BUDGET_NAME}}": style["budget"]["name"] if style else "padrao",
        "{{KEYWORD}}": keyword,
        "{{BG_HEX}}": bg_hex,
        "{{ACCENT_HEX}}": accent_hex,
        "{{FONTS_URL}}": fonts_url,
    }

    # Site: aplica tokens/fontes e substitui placeholders
    for path in (project / "site").rglob("*"):
        if not path.is_file() or path.suffix.lower() not in {".html", ".css", ".js", ".md", ".json", ".txt", ".svg"}:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if path.suffix.lower() == ".css":
            text = replace_tokens(text, style)
            if style:
                text = replace_comment_block(text, "background-css", style["background"]["css"])
                text = replace_comment_block(text, "composition-css", style["composition"]["css"])
                text = replace_comment_block(text, "signature-css", style["signature"]["css"])
        if path.suffix.lower() == ".html":
            text = replace_fonts(text, style)
            if style:
                text = replace_html_block(text, "background", style["background"]["html"])
                text = replace_html_block(text, "signature", style["signature"]["html"])
        if path.suffix.lower() == ".js" and style:
            text = replace_comment_block(text, "background-js", style["background"]["js"])
            text = replace_comment_block(text, "signature-js", style["signature"]["js"])
        for key, value in replacements.items():
            text = text.replace(key, value)
        path.write_text(text, encoding="utf-8", newline="\n")

    # Documentos de trabalho
    doc_templates = {
        "brief.md": "brief.md",
        "plano.md": "plano.md",
        "copy.md": "copy.md",
        "design.md": "design.md",
        "qa-report.md": "qa-report.md",
    }
    for src_name, dst_name in doc_templates.items():
        src = skill_dir / "templates" / src_name
        if not src.is_file():
            continue
        text = src.read_text(encoding="utf-8")
        for key, value in replacements.items():
            text = text.replace(key, value)
        (project / dst_name).write_text(text, encoding="utf-8", newline="\n")

    if style and design_direction_md is not None:
        (project / "design-direction.md").write_text(
            design_direction_md(style), encoding="utf-8", newline="\n"
        )

    if style:
        style_record = {
            "slug": slug,
            "title": title,
            "created": date.today().isoformat(),
            "archetype": style["variety_axes"]["archetype"],
            "palette": style["variety_axes"]["palette"],
            "typography": style["variety_axes"]["typography"],
            "layout": style["variety_axes"]["layout"],
            "background": style["variety_axes"]["background"],
            "composition": style["variety_axes"]["composition"],
            "signature": style["variety_axes"]["signature"],
            "motion": style["variety_axes"]["motion"],
            "ids": {
                "archetype": style["archetype"],
                "background": style["background"]["id"],
                "composition": style["composition"]["id"],
                "signature": style["signature"]["id"],
                "motion": style["motion"]["tier"],
            },
            "variety_axes": style["variety_axes"],
        }
        (project / ".style.json").write_text(
            json.dumps(style_record, ensure_ascii=False, indent=2),
            encoding="utf-8",
            newline="\n",
        )

    (project / "site" / ".nojekyll").write_text("", encoding="utf-8")
    (project / ".gitignore").write_text(
        "node_modules/\n.DS_Store\nThumbs.db\nscreenshots/\npublish.json\n", encoding="utf-8"
    )

    audit_cmd = (
        f'python "{skill_dir / "scripts" / "audit_site.py"}" "{project / "site"}" '
        f'--keyword "{keyword}" --budget {style["budget"]["name"] if style else "padrao"} '
        f'--motion {motion_tier}'
    )

    result = {
        "project_dir": str(project),
        "site_dir": str(project / "site"),
        "title": title,
        "style": {
            "archetype": style["archetype"] if style else None,
            "archetype_name": style["archetype_name"] if style else None,
            "palette": style["palette"]["name"] if style else None,
            "typography": style["typography"]["name"] if style else None,
            "motion_tier": style["motion"]["tier"] if style else None,
            "motion_signature": style["motion"]["signature"] if style else None,
            "budget": style["budget"]["name"] if style else None,
            "layout": style["layout"] if style else None,
            "motif": style["motif"] if style else None,
            "background": style["background"]["id"] if style else None,
            "composition": style["composition"]["id"] if style else None,
            "signature": style["signature"]["id"] if style else None,
        },
        "files": {
            "design_direction": str(project / "design-direction.md") if style else None,
            "brief": str(project / "brief.md"),
            "copy": str(project / "copy.md"),
            "design": str(project / "design.md"),
            "qa": str(project / "qa-report.md"),
        },
        "next": {
            "1_briefing": f"preencha {project / 'brief.md'}",
            "2_copy": f"pesquise keywords e preencha {project / 'copy.md'}",
            "3_design": f"revise {project / 'design.md'} e {project / 'design-direction.md'}",
            "4_build": f"edite {project / 'site' / 'index.html'}",
            "5_audit": audit_cmd,
            "6_screens": f'python "{skill_dir / "scripts" / "screenshot.py"}" "{project / "site" / "index.html"}" --widths 375 768 1280 --both',
            "7_publish": f'python "{skill_dir / "scripts" / "publish_pages.py"}" --site "{project / "site"}" --repo {slug}',
        },
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
