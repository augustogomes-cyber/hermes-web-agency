#!/usr/bin/env python3
"""Captura checkpoints de scroll de uma página local com Chrome/Edge, sem Playwright.

Abre o navegador em modo headless, habilita WebGL por software (SwiftShader), rola até
0/25/50/75/100% da página e salva uma captura por checkpoint, em uma ou mais larguras.
Também mede altura de scroll, overflow horizontal, erros de console e FPS aproximado.

Não instala nada e, por padrão, só aceita arquivos locais ou localhost/127.0.0.1.
Use --allow-remote para conferir uma URL publicada.

Exemplos:
  python scroll_checkpoints.py index.html
  python scroll_checkpoints.py index.html --widths 390 1280 --steps 0 25 50 75 100
  python scroll_checkpoints.py index.html --reduced --out qa-scroll-reduced
  python scroll_checkpoints.py https://exemplo.github.io/site/ --allow-remote

Saída: JSON no stdout com checkpoints, erros e veredito.
Códigos: 0 ok | 1 erro de uso/navegador | 2 problemas encontrados
"""
import argparse
import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.parse import urlparse

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parent))
from screenshot import (  # noqa: E402
    CDP,
    LOCAL_HOSTS,
    devtools_target,
    find_browser,
    kill_tree,
    png_size,
    popen_group,
    sweep_profile,
)

# Sem --disable-gpu: a cena 3D precisa de WebGL. O SwiftShader dá conta no headless.
CINEMATIC_FLAGS = [
    "--hide-scrollbars",
    "--no-first-run",
    "--no-default-browser-check",
    "--disable-extensions",
    "--disable-background-networking",
    "--disable-component-update",
    "--disable-sync",
    "--disable-default-apps",
    "--disable-dev-shm-usage",
    "--mute-audio",
    "--force-device-scale-factor=1",
    "--enable-unsafe-swiftshader",
    "--use-angle=swiftshader",
]

FPS_JS = """
new Promise((resolve) => {
  const start = performance.now();
  let frames = 0;
  function tick(t) {
    frames++;
    if (t - start < 600) requestAnimationFrame(tick);
    else resolve({ frames, ms: Math.round(t - start), fps: Math.round(frames * 1000 / (t - start)) });
  }
  requestAnimationFrame(tick);
});
"""

DIAGNOSTICS_JS = """
(() => {
  const doc = document.documentElement;
  const body = document.body;
  const scrollHeight = Math.ceil(Math.max(doc.scrollHeight, body ? body.scrollHeight : 0, doc.offsetHeight));
  const scrollWidth = Math.ceil(Math.max(doc.scrollWidth, body ? body.scrollWidth : 0));
  const canvases = [...document.querySelectorAll('canvas')];
  return {
    scrollY: Math.round(window.scrollY),
    scrollHeight,
    innerHeight: window.innerHeight,
    scrollWidth,
    clientWidth: doc.clientWidth,
    horizontalOverflow: scrollWidth > doc.clientWidth + 1,
    canvases: canvases.length,
    canvasPixels: canvases.slice(0, 4).map((c) => ({ w: c.width, h: c.height })),
    motion: doc.getAttribute('data-motion'),
    budget: doc.getAttribute('data-budget'),
    title: document.title,
    h1: ((document.querySelector('h1') || {}).textContent || '').trim().replace(/\\s+/g, ' ').slice(0, 120),
    bodyTextLength: ((body && body.innerText) || '').length
  };
})()
"""


def fail(msg, code=1):
    print(f"ERRO: {msg}", file=sys.stderr)
    sys.exit(code)


def to_url(target, allow_remote):
    if target.lower().startswith(("http://", "https://")):
        host = (urlparse(target).hostname or "").lower()
        if host not in LOCAL_HOSTS and not allow_remote:
            fail("só são aceitos arquivos locais ou localhost/127.0.0.1; use --allow-remote para uma URL publicada")
        return target
    p = Path(target).expanduser()
    if not p.is_file():
        fail(f"arquivo não encontrado: {target}")
    return p.resolve().as_uri()


def cinematic_cmd(browser, extra):
    cmd = [browser] + CINEMATIC_FLAGS + extra
    if "headless-shell" not in Path(browser).name:
        cmd.insert(1, "--headless=new")
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        cmd.insert(1, "--no-sandbox")
    return cmd


def evaluate(cdp, expression, await_promise=False, timeout=30):
    res = cdp.call(
        "Runtime.evaluate",
        {"expression": expression, "returnByValue": True, "awaitPromise": await_promise},
        timeout=timeout,
    )
    result = res.get("result", {})
    if result.get("subtype") == "error":
        raise RuntimeError(result.get("description", "erro ao avaliar JavaScript"))
    return result.get("value")


def drain_console(cdp):
    """Devolve erros de console/exceções acumulados desde a última chamada."""
    errors = []
    for msg in list(cdp.messages):
        method = msg.get("method")
        params = msg.get("params", {})
        if method == "Runtime.exceptionThrown":
            details = params.get("exceptionDetails", {})
            text = (
                (details.get("exception") or {}).get("description")
                or details.get("text")
                or "exceção JavaScript"
            )
            errors.append({"type": "exception", "text": str(text)[:600], "url": details.get("url", "")})
        elif method == "Runtime.consoleAPICalled":
            if params.get("type") in ("error", "assert"):
                args = params.get("args", [])
                text = " ".join(
                    str(a.get("value") or a.get("description") or "") for a in args
                ).strip()
                errors.append({"type": "console", "text": text[:600] or "(console.error sem texto)"})
        elif method == "Log.entryAdded":
            entry = params.get("entry", {})
            if entry.get("level") == "error":
                errors.append(
                    {"type": "log", "text": str(entry.get("text", ""))[:600], "url": entry.get("url", "")}
                )
    cdp.messages.clear()
    return errors


def checkpoint(cdp, width, step, height, args, out_dir, scene=None):
    scroll_height = evaluate(
        cdp,
        "Math.ceil(Math.max(document.documentElement.scrollHeight, "
        "document.body ? document.body.scrollHeight : 0, document.documentElement.offsetHeight))",
    )
    page_max_scroll = max(int(scroll_height) - height, 0)
    if scene:
        max_scroll = scene["maxScroll"]
        target_y = scene["top"] + round(max_scroll * step / 100)
    else:
        max_scroll = page_max_scroll
        target_y = round(max_scroll * step / 100)
    evaluate(cdp, f"window.scrollTo({{ top: {target_y}, left: 0, behavior: 'instant' }}); true")
    time.sleep(args.wait / 1000.0)

    diag = evaluate(cdp, DIAGNOSTICS_JS) or {}
    fps = None
    if step == 50:
        try:
            fps = evaluate(cdp, FPS_JS, await_promise=True, timeout=10)
        except (RuntimeError, TimeoutError, ConnectionError):
            fps = None

    data = cdp.call(
        "Page.captureScreenshot",
        {"format": "png", "captureBeyondViewport": False},
        timeout=60,
    )["data"]
    out = (out_dir / f"scroll-{width}-{step:03d}.png").resolve()
    out.write_bytes(base64.b64decode(data))

    errors = drain_console(cdp)
    return {
        "width": width,
        "step": step,
        "target_y": target_y,
        "scroll_y": diag.get("scrollY"),
        "scroll_height": diag.get("scrollHeight"),
        "inner_height": diag.get("innerHeight"),
        "max_scroll": max_scroll,
        "scene_top": scene.get("top") if scene else None,
        "scene_height": scene.get("height") if scene else None,
        "scene_max_scroll": scene.get("maxScroll") if scene else None,
        "horizontal_overflow": bool(diag.get("horizontalOverflow")),
        "scroll_width": diag.get("scrollWidth"),
        "client_width": diag.get("clientWidth"),
        "canvases": diag.get("canvases", 0),
        "canvas_pixels": diag.get("canvasPixels", []),
        "motion": diag.get("motion"),
        "budget": diag.get("budget"),
        "h1": diag.get("h1", ""),
        "body_text_length": diag.get("bodyTextLength", 0),
        "fps": fps,
        "file": str(out),
        "bytes": out.stat().st_size,
        "image_size": png_size(out),
        "console_errors": errors,
    }


def run(args):
    browser = find_browser(args.browser)
    if not browser:
        fail(
            "nenhum Chrome, Edge ou Chromium encontrado. Passe --browser <caminho> ou defina HERMES_BROWSER."
        )
    url = to_url(args.page, args.allow_remote)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    profile = tempfile.mkdtemp(prefix="hermes-scroll-")
    proc = popen_group(
        cinematic_cmd(browser, [f"--user-data-dir={profile}", "--remote-debugging-port=0", "about:blank"]),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    cdp = None
    checkpoints, issues, warnings = [], [], []
    try:
        cdp = CDP(devtools_target(profile, proc, args.timeout), timeout=args.timeout)
        cdp.call("Page.enable")
        cdp.call("Runtime.enable")
        cdp.call("Log.enable")
        motion_value = "reduce" if args.reduced else "no-preference"
        cdp.call(
            "Emulation.setEmulatedMedia",
            {
                "features": [
                    {"name": "prefers-color-scheme", "value": args.scheme},
                    {"name": "prefers-reduced-motion", "value": motion_value},
                ]
            },
        )
        cdp.call("Page.navigate", {"url": url})
        cdp.wait_event("Page.loadEventFired", args.timeout)
        cdp.call(
            "Runtime.evaluate",
            {
                "expression": "document.fonts ? document.fonts.ready.then(() => true) : true",
                "awaitPromise": True,
                "returnByValue": True,
            },
        )
        time.sleep(args.wait / 1000.0)
        initial_errors = drain_console(cdp)
        if initial_errors:
            issues.extend({"kind": "console", "width": None, "step": None, **e} for e in initial_errors)

        for width in args.widths:
            cdp.call(
                "Emulation.setDeviceMetricsOverride",
                {
                    "width": width,
                    "height": args.height,
                    "deviceScaleFactor": 1,
                    "mobile": width <= 480,
                },
            )
            time.sleep(args.wait / 1000.0)
            evaluate(cdp, "window.scrollTo({ top: 0, left: 0, behavior: 'instant' }); true")
            time.sleep(0.15)
            drain_console(cdp)

            scene = None
            if args.selector:
                scene = evaluate(
                    cdp,
                    f"""(() => {{
                      const el = document.querySelector({json.dumps(args.selector)});
                      if (!el) return null;
                      const rect = el.getBoundingClientRect();
                      const top = rect.top + window.scrollY;
                      const height = el.offsetHeight;
                      return {{
                        top: Math.round(top),
                        height: Math.round(height),
                        maxScroll: Math.max(Math.round(height - window.innerHeight), 0)
                      }};
                    }})()""",
                )
                if not scene:
                    issues.append(
                        {
                            "kind": "selector",
                            "width": width,
                            "step": None,
                            "text": f"seletor não encontrado: {args.selector}",
                        }
                    )
                    continue

            for step in args.steps:
                try:
                    cp = checkpoint(cdp, width, step, args.height, args, out_dir, scene)
                except (RuntimeError, TimeoutError, ConnectionError, OSError, ValueError) as exc:
                    issues.append(
                        {
                            "kind": "capture",
                            "width": width,
                            "step": step,
                            "text": f"{type(exc).__name__}: {str(exc)[:300]}",
                        }
                    )
                    continue
                checkpoints.append(cp)
                for err in cp["console_errors"]:
                    issues.append({"kind": "console", "width": width, "step": step, **err})
                if cp["horizontal_overflow"]:
                    issues.append(
                        {
                            "kind": "overflow",
                            "width": width,
                            "step": step,
                            "text": f"scrollWidth {cp['scroll_width']} > clientWidth {cp['client_width']}",
                        }
                    )
                if args.expect_canvas and cp["canvases"] == 0:
                    issues.append(
                        {
                            "kind": "canvas",
                            "width": width,
                            "step": step,
                            "text": "nenhum <canvas> encontrado (--expect-canvas)",
                        }
                    )
                if cp["fps"] and cp["fps"].get("fps", 60) < 30:
                    warnings.append(
                        {
                            "kind": "fps",
                            "width": width,
                            "step": step,
                            "text": f"FPS aproximado {cp['fps']['fps']} (meta ≥ 30 no mobile / 40 no desktop)",
                        }
                    )

            if checkpoints:
                last = [c for c in checkpoints if c["width"] == width]
                if last and args.expect_scroll:
                    scrollable = (scene["height"] if scene else last[-1]["scroll_height"]) > args.height + 5
                    if not scrollable:
                        issues.append(
                            {
                                "kind": "scroll",
                                "width": width,
                                "step": None,
                                "text": f"{args.selector or 'página'} não rola: altura {scene['height'] if scene else last[-1]['scroll_height']} ≤ viewport {args.height}",
                            }
                        )
                if last and last[-1]["step"] == 100 and last[-1]["max_scroll"] > 5:
                    if abs((last[-1]["scroll_y"] or 0) - last[-1]["max_scroll"]) > 3:
                        issues.append(
                            {
                                "kind": "scroll",
                                "width": width,
                                "step": 100,
                                "text": f"não chegou ao fim: scrollY {last[-1]['scroll_y']} de {last[-1]['max_scroll']}",
                            }
                        )

        try:
            cdp.call("Browser.close", timeout=5)
        except (RuntimeError, OSError, ConnectionError, TimeoutError):
            pass
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            pass
    finally:
        if cdp:
            cdp.close()
        kill_tree(proc)
        sweep_profile(profile)
        shutil.rmtree(profile, ignore_errors=True)

    result = {
        "page": url,
        "browser": browser,
        "mode": "devtools",
        "reduced_motion": bool(args.reduced),
        "scheme": args.scheme,
        "widths": args.widths,
        "steps": args.steps,
        "selector": args.selector or None,
        "checkpoints": checkpoints,
        "issues": issues,
        "warnings": warnings,
        "ok": not issues,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 2


def main():
    ap = argparse.ArgumentParser(
        description="Captura checkpoints de scroll (0–100%) de uma página local com Chrome/Edge"
    )
    ap.add_argument("page", help="arquivo .html local ou endereço http://localhost/...")
    ap.add_argument("--widths", nargs="+", type=int, default=[390, 1280], help="larguras em px (padrão: 390 1280)")
    ap.add_argument("--height", type=int, default=844, help="altura da viewport em px (padrão: 844)")
    ap.add_argument("--steps", nargs="+", type=int, default=[0, 25, 50, 75, 100], help="checkpoints em %% (padrão: 0 25 50 75 100)")
    ap.add_argument("--out", default="qa-scroll", help="pasta de saída (padrão: qa-scroll)")
    ap.add_argument("--selector", default="", help="CSS selector da cena; os passos 0–100%% passam a medir a cena, não a página")
    ap.add_argument("--wait", type=int, default=700, help="espera em ms antes de cada captura (padrão: 700)")
    ap.add_argument("--scheme", choices=["light", "dark"], default="light", help="esquema de cores emulado")
    ap.add_argument("--reduced", action="store_true", help="emula prefers-reduced-motion: reduce")
    ap.add_argument("--allow-remote", action="store_true", help="permite URL http(s) publicada")
    ap.add_argument("--expect-scroll", action="store_true", default=True, help="exige que a página role (padrão: sim)")
    ap.add_argument("--no-expect-scroll", dest="expect_scroll", action="store_false", help="não exige rolagem")
    ap.add_argument("--expect-canvas", action="store_true", help="exige pelo menos um <canvas> em cada checkpoint")
    ap.add_argument("--browser", help="caminho do navegador (senão procura Chrome, Edge ou Chromium)")
    ap.add_argument("--timeout", type=int, default=45, help="segundos de limite para o navegador responder (padrão: 45)")
    args = ap.parse_args()

    if any(s < 0 or s > 100 for s in args.steps):
        fail("--steps aceita valores entre 0 e 100")
    if any(w < 240 for w in args.widths):
        fail("--widths aceita larguras a partir de 240 px")
    raise SystemExit(run(args))


if __name__ == "__main__":
    main()
