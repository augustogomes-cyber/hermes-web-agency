#!/usr/bin/env python3
"""Baixa o GitHub CLI (gh) portátil para o runtime do Hermes, sem instalador e sem admin.

Uso:
  python install_gh.py
  python install_gh.py --force

Destino (Windows):
  %LOCALAPPDATA%\\hermes\\tools\\gh\\bin\\gh.exe

Depois:
  "<caminho>\\gh.exe" auth login --web
  "<caminho>\\gh.exe" auth setup-git

Em Linux/macOS, o script só orienta a instalação oficial.
"""
import argparse
import json
import os
import platform
import sys
import urllib.request
import zipfile
from pathlib import Path

API = "https://api.github.com/repos/cli/cli/releases/latest"
LATEST = "https://github.com/cli/cli/releases/latest"
UA = "hermes-web-agency/1.0"


def download(url: str, dest: Path) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as resp, open(dest, "wb") as fh:
        while True:
            chunk = resp.read(1024 * 256)
            if not chunk:
                break
            fh.write(chunk)


def _asset_from_api() -> dict | None:
    """Release mais recente pela API (traz nome, tamanho e URL do asset)."""
    req = urllib.request.Request(API, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as resp:
        release = json.loads(resp.read().decode("utf-8"))
    for item in release.get("assets", []):
        name = item.get("name", "")
        if "windows_amd64" in name and name.endswith(".zip"):
            return item
    return None


def _asset_from_redirect() -> dict | None:
    """Release mais recente sem a API: segue /releases/latest e monta a URL do zip."""
    req = urllib.request.Request(LATEST, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as resp:
        final = resp.geturl()  # https://github.com/cli/cli/releases/tag/vX.Y.Z
    tag = final.rstrip("/").rsplit("/", 1)[-1]
    if not tag.startswith("v"):
        return None
    version = tag[1:]
    name = f"gh_{version}_windows_amd64.zip"
    return {
        "name": name,
        "size": 0,
        "browser_download_url": f"https://github.com/cli/cli/releases/download/{tag}/{name}",
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Instala o GitHub CLI portátil")
    ap.add_argument("--force", action="store_true", help="reinstala mesmo se já existir")
    args = ap.parse_args()

    if platform.system() != "Windows":
        print("Este instalador é para Windows. No Linux/macOS use o gerenciador de pacotes oficial:")
        print("  https://github.com/cli/cli#installation")
        return 0

    local = os.environ.get("LOCALAPPDATA")
    if not local:
        print("ERRO: LOCALAPPDATA não definido.", file=sys.stderr)
        return 1
    tools = Path(local) / "hermes" / "tools"
    target = tools / "gh"
    exe = target / "bin" / "gh.exe"
    if exe.is_file() and not args.force:
        print(json.dumps({"already_installed": str(exe), "next": f'"{exe}" auth login --web'}, ensure_ascii=False, indent=2))
        return 0

    print("Consultando a última versão do GitHub CLI...")
    try:
        asset = _asset_from_api()
    except urllib.error.HTTPError as exc:
        if exc.code not in (403, 429):
            raise
        # A API sem token tem limite baixo (60 req/h). O redirect da página de
        # releases não tem esse limite, então montamos a URL do zip por ele.
        print("  API limitada; usando o redirect de /releases/latest...")
        asset = _asset_from_redirect()
    if not asset:
        print("ERRO: não encontrei o pacote windows_amd64 na release.", file=sys.stderr)
        return 1

    tools.mkdir(parents=True, exist_ok=True)
    zip_path = tools / asset["name"]
    print(f"Baixando {asset['name']} ({asset.get('size', 0) // 1024 // 1024} MB)...")
    download(asset["browser_download_url"], zip_path)

    print("Extraindo...")
    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(tools)
    # A release extrai para gh_<versao>_windows_amd64/bin/gh.exe
    extracted = sorted(tools.glob("gh_*_windows_amd64"))
    if extracted:
        if target.exists():
            import shutil
            shutil.rmtree(target, ignore_errors=True)
        extracted[-1].rename(target)
    zip_path.unlink(missing_ok=True)

    if not exe.is_file():
        print("ERRO: gh.exe não encontrado após extrair.", file=sys.stderr)
        return 1

    print(json.dumps({
        "installed": str(exe),
        "version": asset["name"].split("_")[1],
        "next": [
            f'"{exe}" auth login --web',
            f'"{exe}" auth setup-git',
            f'"{exe}" auth status',
        ],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
