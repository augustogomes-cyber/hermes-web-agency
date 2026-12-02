#!/usr/bin/env python3
"""Cria um projeto de site a partir do template da agência.

Uso:
  python new_site.py --name meu-site --title "Meu Site"
  python new_site.py --name clinica-vida --title "Clínica Vida" --dest "C:/projetos"

Cria:
  <dest>/<slug>/
    brief.md, plano.md, copy.md, design.md
    site/  (index.html, styles.css, script.js, assets/, .nojekyll)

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


def default_dest() -> Path:
    local = Path.home() / "AppData" / "Local" if sys.platform == "win32" else Path.home() / ".local" / "share"
    return local / "hermes" / "web-agency" / "projects"


def main() -> int:
    ap = argparse.ArgumentParser(description="Cria um projeto de site da agência")
    ap.add_argument("--name", required=True, help="slug do projeto (minúsculas, números e hífens)")
    ap.add_argument("--title", default="", help="nome legível do projeto")
    ap.add_argument("--dest", default=str(default_dest()), help="pasta onde criar o projeto")
    ap.add_argument("--template", default="", help="pasta do template (padrão: site-starter ao lado da skill)")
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

    project.mkdir(parents=True)
    (project / "site").mkdir()

    # Copia o site
    for item in template.iterdir():
        target = project / "site" / item.name
        if item.is_dir():
            shutil.copytree(item, target, dirs_exist_ok=True)
        else:
            shutil.copy2(item, target)

    # Substitui placeholders do template
    replacements = {
        "{{PROJECT_NAME}}": title,
        "{{PROJECT_SLUG}}": slug,
        "{{YEAR}}": str(date.today().year),
        "{{DATE}}": date.today().isoformat(),
    }
    for path in (project / "site").rglob("*"):
        if path.is_file() and path.suffix.lower() in {".html", ".css", ".js", ".md", ".json", ".txt", ".svg"}:
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            for key, value in replacements.items():
                text = text.replace(key, value)
            path.write_text(text, encoding="utf-8", newline="\n")

    # Cria os documentos de trabalho a partir dos templates
    doc_templates = {
        "brief.md": "brief.md",
        "plano.md": "plano.md",
        "copy.md": "copy.md",
        "design.md": "design.md",
    }
    for src_name, dst_name in doc_templates.items():
        src = skill_dir / "templates" / src_name
        if src.is_file():
            text = src.read_text(encoding="utf-8")
            for key, value in replacements.items():
                text = text.replace(key, value)
            (project / dst_name).write_text(text, encoding="utf-8", newline="\n")

    (project / "site" / ".nojekyll").write_text("", encoding="utf-8")
    (project / ".gitignore").write_text(
        "node_modules/\n.DS_Store\nThumbs.db\nscreenshots/\npublish.json\n", encoding="utf-8"
    )

    result = {
        "project_dir": str(project),
        "site_dir": str(project / "site"),
        "title": title,
        "next": {
            "1_briefing": f"preencha {project / 'brief.md'}",
            "2_copy": f"preencha {project / 'copy.md'}",
            "3_design": f"preencha {project / 'design.md'}",
            "4_build": f"edite {project / 'site' / 'index.html'}",
            "5_audit": f"python {skill_dir / 'scripts' / 'audit_site.py'} \"{project / 'site'}\"",
            "6_screens": f"python {skill_dir / 'scripts' / 'screenshot.py'} \"{project / 'site' / 'index.html'}\" --widths 375 768 1280 --both",
            "7_publish": f"python {skill_dir / 'scripts' / 'publish_pages.py'} --site \"{project / 'site'}\" --repo {slug}",
        },
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
