#!/usr/bin/env python3
"""Tira capturas de tela de uma página LOCAL com o Chrome, Edge ou Chromium que já estiverem instalados.

Não instala nada e não usa a internet: só aceita arquivos do computador ou endereços localhost/127.0.0.1.
O Edge já vem no Windows 11, então normalmente funciona sem preparar nada.

Como funciona: abre o navegador sem janela e conversa com ele pelo protocolo de depuração (DevTools),
usando só a biblioteca padrão do Python. Isso permite emular tema claro/escuro (prefers-color-scheme),
várias larguras de tela e capturar a PÁGINA INTEIRA. Se essa conversa falhar, usa o modo simples de linha
de comando (só tema claro, só a primeira tela) e avisa; nunca entrega uma captura clara como se fosse escura.

Por padrão emula prefers-reduced-motion: reduce para as capturas saírem estáveis (use --keep-motion para manter).
Saída: JSON no stdout com os arquivos gerados.
Códigos de saída: 0 ok | 1 erro de uso ou navegador não encontrado | 2 alguma captura falhou

Exemplos:
  python screenshot.py index.html --widths 375 768 1280 --both
  python screenshot.py demo.html --dark --viewport-only
  python screenshot.py index.html --browser "C:/Program Files/Google/Chrome/Application/chrome.exe"
"""
import argparse
import base64
import glob
import hashlib
import json
import os
import shutil
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}
COMMON_FLAGS = ["--disable-gpu", "--hide-scrollbars", "--no-first-run", "--no-default-browser-check",
                "--disable-extensions", "--disable-background-networking", "--disable-component-update",
                "--disable-sync", "--disable-default-apps", "--disable-dev-shm-usage", "--mute-audio",
                "--force-device-scale-factor=1"]


def fail(msg, code=1):
    print(f"ERRO: {msg}", file=sys.stderr)
    sys.exit(code)


# ------------------------------------------------------------------ descoberta do navegador
def find_browser(explicit):
    if explicit:
        p = Path(explicit)
        return str(p) if p.is_file() else shutil.which(explicit)
    env = os.environ.get("HERMES_BROWSER")
    if env and Path(env).is_file():
        return env
    shell = shutil.which("chrome-headless-shell")
    if shell:
        return shell
    local = os.environ.get("LOCALAPPDATA")
    bases = [os.environ.get("PLAYWRIGHT_BROWSERS_PATH"), str(Path.home() / ".cache" / "ms-playwright"),
             str(Path.home() / "Library" / "Caches" / "ms-playwright"),
             str(Path(local) / "ms-playwright") if local else None]
    for base in filter(None, bases):
        hits = sorted(glob.glob(os.path.join(base, "chromium_headless_shell-*", "*", "chrome-headless-shell*")))
        hits = [h for h in hits if os.path.isfile(h) and os.access(h, os.X_OK) and not h.endswith((".json", ".txt"))]
        if hits:
            return hits[-1]
    cands = []
    if os.name == "nt":
        for var in ("PROGRAMFILES(X86)", "PROGRAMFILES", "LOCALAPPDATA"):
            base = os.environ.get(var)
            if base:
                cands += [Path(base) / "Microsoft/Edge/Application/msedge.exe",
                          Path(base) / "Google/Chrome/Application/chrome.exe"]
    elif sys.platform == "darwin":
        cands += [Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
                  Path("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"),
                  Path("/Applications/Chromium.app/Contents/MacOS/Chromium")]
    for c in cands:
        if c.is_file():
            return str(c)
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "chrome"):
        found = shutil.which(name)
        if found:
            return found
    return None


def to_url(target):
    if target.lower().startswith(("http://", "https://")):
        if (urlparse(target).hostname or "").lower() not in LOCAL_HOSTS:
            fail("só são aceitos arquivos locais ou endereços localhost/127.0.0.1")
        return target
    p = Path(target).expanduser()
    if not p.is_file():
        fail(f"arquivo não encontrado: {target}")
    return p.resolve().as_uri()


def png_size(path):
    try:
        with open(path, "rb") as f:
            head = f.read(24)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            w, h = struct.unpack(">II", head[16:24])
            return f"{w}x{h}"
    except OSError:
        pass
    return None


# ------------------------------------------------------------------ processos
def popen_group(cmd, **kw):
    extra = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
    return subprocess.Popen(cmd, **kw, **extra)


def kill_tree(proc):
    if proc.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True)
    else:
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            proc.kill()
    try:
        proc.wait(timeout=5)
    except subprocess.SubprocessError:
        pass


def sweep_profile(profile):
    """No Linux e no macOS, encerra qualquer processo que ainda use a pasta de perfil temporária."""
    if os.name == "nt":
        return
    try:
        out = subprocess.run(["ps", "-axo", "pid=,args="], capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return
    for line in out.splitlines():
        if profile in line:
            try:
                pid = int(line.split(None, 1)[0])
                if pid != os.getpid():
                    os.kill(pid, signal.SIGKILL)
            except (ValueError, OSError):
                pass


def browser_cmd(browser, extra):
    cmd = [browser] + COMMON_FLAGS + extra
    if "headless-shell" not in Path(browser).name:
        cmd.insert(1, "--headless")
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        cmd.insert(1, "--no-sandbox")
    return cmd


# ------------------------------------------------------------------ cliente mínimo de WebSocket + DevTools
class CDP:
    def __init__(self, ws_url, timeout=30):
        u = urlparse(ws_url)
        self.sock = socket.create_connection((u.hostname, u.port), timeout=timeout)
        self.buf, self.n, self.events, self.messages = b"", 0, [], []
        key = base64.b64encode(os.urandom(16)).decode()
        req = (f"GET {u.path} HTTP/1.1\r\nHost: {u.hostname}:{u.port}\r\nUpgrade: websocket\r\n"
               f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n")
        self.sock.sendall(req.encode())
        head = b""
        while b"\r\n\r\n" not in head:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise ConnectionError("o navegador fechou a conexão no handshake")
            head += chunk
        head, _, self.buf = head.partition(b"\r\n\r\n")
        if b" 101 " not in head.split(b"\r\n")[0]:
            raise ConnectionError("handshake recusado: " + head.split(b"\r\n")[0].decode(errors="replace"))
        expected = base64.b64encode(hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest())
        if expected not in head:
            raise ConnectionError("handshake com chave inválida")

    def _send_frame(self, opcode, payload):
        header = bytes([0x80 | opcode])
        n = len(payload)
        if n < 126:
            header += bytes([0x80 | n])
        elif n < 65536:
            header += bytes([0x80 | 126]) + struct.pack(">H", n)
        else:
            header += bytes([0x80 | 127]) + struct.pack(">Q", n)
        mask = os.urandom(4)
        self.sock.sendall(header + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(payload)))

    def _read(self, n, deadline):
        while len(self.buf) < n:
            self.sock.settimeout(max(0.1, deadline - time.time()))
            chunk = self.sock.recv(262144)
            if not chunk:
                raise ConnectionError("conexão fechada pelo navegador")
            self.buf += chunk
        data, self.buf = self.buf[:n], self.buf[n:]
        return data

    def _recv(self, deadline):
        payload = b""
        while True:
            b1, b2 = self._read(2, deadline)
            fin, opcode, length = b1 & 0x80, b1 & 0x0F, b2 & 0x7F
            if length == 126:
                length = struct.unpack(">H", self._read(2, deadline))[0]
            elif length == 127:
                length = struct.unpack(">Q", self._read(8, deadline))[0]
            mask = self._read(4, deadline) if b2 & 0x80 else None
            data = self._read(length, deadline) if length else b""
            if mask:
                data = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
            if opcode == 0x9:
                self._send_frame(0xA, data)
                continue
            if opcode == 0xA:
                continue
            if opcode == 0x8:
                raise ConnectionError("conexão encerrada pelo navegador")
            payload += data
            if fin:
                return json.loads(payload.decode("utf-8"))

    def call(self, method, params=None, timeout=30):
        self.n += 1
        mid = self.n
        self._send_frame(0x1, json.dumps({"id": mid, "method": method, "params": params or {}}).encode())
        deadline = time.time() + timeout
        while True:
            msg = self._recv(deadline)
            if msg.get("id") == mid:
                if "error" in msg:
                    raise RuntimeError(f"{method}: {msg['error'].get('message')}")
                return msg.get("result", {})
            if "method" in msg:
                self.events.append(msg["method"])
                self.messages.append(msg)

    def wait_event(self, name, timeout=30):
        deadline = time.time() + timeout
        while name not in self.events:
            msg = self._recv(deadline)
            if "method" in msg:
                self.events.append(msg["method"])
                self.messages.append(msg)
        self.events.remove(name)

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass


def devtools_target(profile, proc, timeout):
    port_file = Path(profile) / "DevToolsActivePort"
    deadline = time.time() + timeout
    port = None
    while time.time() < deadline:
        if proc.poll() is not None:
            raise RuntimeError("o navegador fechou sozinho ao iniciar")
        if port_file.is_file():
            try:
                first = port_file.read_text(errors="replace").splitlines()[:1]
            except OSError:
                first = []
            if first and first[0].strip().isdigit():
                port = int(first[0])
                break
        time.sleep(0.1)
    if port is None:
        raise TimeoutError(f"o navegador não abriu o protocolo de depuração em {timeout} s")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    while time.time() < deadline + 10:
        try:
            targets = json.loads(opener.open(f"http://127.0.0.1:{port}/json/list", timeout=5).read())
            pages = [t for t in targets if t.get("type") == "page" and t.get("webSocketDebuggerUrl")]
            if pages:
                return pages[0]["webSocketDebuggerUrl"]
        except (OSError, ValueError):
            pass
        time.sleep(0.2)
    raise TimeoutError("nenhuma aba encontrada no navegador")


def capture_cdp(browser, url, schemes, widths, args, out_dir, stem):
    shots = []
    profile = tempfile.mkdtemp(prefix="hermes-shot-")
    proc = popen_group(browser_cmd(browser, [f"--user-data-dir={profile}", "--remote-debugging-port=0", "about:blank"]),
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    cdp = None
    try:
        cdp = CDP(devtools_target(profile, proc, args.timeout), timeout=args.timeout)
        cdp.call("Page.enable")
        cdp.call("Page.navigate", {"url": url})
        cdp.wait_event("Page.loadEventFired", args.timeout)
        cdp.call("Runtime.evaluate", {"expression": "document.fonts ? document.fonts.ready.then(() => true) : true",
                                      "awaitPromise": True, "returnByValue": True})
        motion = "no-preference" if args.keep_motion else "reduce"
        for scheme in schemes:
            for width in widths:
                cdp.call("Emulation.setEmulatedMedia", {"features": [
                    {"name": "prefers-color-scheme", "value": scheme},
                    {"name": "prefers-reduced-motion", "value": motion}]})
                cdp.call("Emulation.setDeviceMetricsOverride", {"width": width, "height": args.height,
                                                                "deviceScaleFactor": 1, "mobile": width <= 480})
                time.sleep(args.wait / 1000.0)
                height = args.height
                if not args.viewport_only:
                    res = cdp.call("Runtime.evaluate", {"returnByValue": True, "expression":
                        "Math.ceil(Math.max(document.documentElement.scrollHeight, document.body ? document.body.scrollHeight : 0))"})
                    measured = int(res.get("result", {}).get("value") or args.height)
                    height = min(max(measured, args.height), args.max_height)
                    cdp.call("Emulation.setDeviceMetricsOverride", {"width": width, "height": height,
                                                                    "deviceScaleFactor": 1, "mobile": width <= 480})
                    time.sleep(0.15)
                data = cdp.call("Page.captureScreenshot", {"format": "png"}, timeout=60)["data"]
                out = (out_dir / f"{stem}-{width}-{scheme}.png").resolve()
                out.write_bytes(base64.b64decode(data))
                shots.append({"width": width, "scheme": scheme, "file": str(out), "bytes": out.stat().st_size,
                              "image_size": png_size(out)})
        try:
            cdp.call("Browser.close", timeout=5)
        except (RuntimeError, OSError, ConnectionError, TimeoutError):
            pass
        try:
            proc.wait(timeout=5)  # deixa o navegador sair sozinho, com os processos filhos
        except subprocess.TimeoutExpired:
            pass
    finally:
        if cdp:
            cdp.close()
        kill_tree(proc)
        sweep_profile(profile)
        shutil.rmtree(profile, ignore_errors=True)
    return shots


def capture_cli(browser, url, schemes, widths, args, out_dir, stem):
    """Modo simples: só tema claro e só a primeira tela."""
    shots, failed = [], []
    for scheme in schemes:
        if scheme == "dark":
            failed += [{"width": w, "scheme": "dark", "erro": "tema escuro exige o modo DevTools, que falhou"} for w in widths]
            continue
        for width in widths:
            out = (out_dir / f"{stem}-{width}-{scheme}.png").resolve()
            profile = tempfile.mkdtemp(prefix="hermes-shot-")
            cmd = browser_cmd(browser, [f"--window-size={width},{args.height}", f"--virtual-time-budget={args.wait}",
                                        f"--user-data-dir={profile}", f"--screenshot={out}", url])
            proc = popen_group(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True,
                               encoding="utf-8", errors="replace")
            try:
                _, err = proc.communicate(timeout=args.timeout)
            except subprocess.TimeoutExpired:
                kill_tree(proc)
                failed.append({"width": width, "scheme": scheme, "erro": f"o navegador travou por mais de {args.timeout} s"})
                continue
            finally:
                kill_tree(proc)
                sweep_profile(profile)
                shutil.rmtree(profile, ignore_errors=True)
            if out.is_file() and out.stat().st_size > 0:
                shots.append({"width": width, "scheme": scheme, "file": str(out), "bytes": out.stat().st_size,
                              "image_size": png_size(out)})
            else:
                failed.append({"width": width, "scheme": scheme, "erro": (err or "sem saída")[-300:]})
    return shots, failed


def main():
    ap = argparse.ArgumentParser(description="Capturas de tela de uma página local (Chrome, Edge ou Chromium)")
    ap.add_argument("page", help="arquivo .html local ou endereço http://localhost:porta/...")
    ap.add_argument("--widths", nargs="+", type=int, default=[375, 768, 1280], help="larguras em px (padrão: 375 768 1280)")
    ap.add_argument("--height", type=int, default=900, help="altura mínima em px (padrão 900)")
    ap.add_argument("--max-height", type=int, default=8000, help="altura máxima da página inteira (padrão 8000)")
    ap.add_argument("--viewport-only", action="store_true", help="só a primeira tela, sem rolar a página inteira")
    ap.add_argument("--dark", action="store_true", help="só no esquema de cores escuro")
    ap.add_argument("--both", action="store_true", help="claro e escuro")
    ap.add_argument("--keep-motion", action="store_true", help="não emular prefers-reduced-motion: reduce")
    ap.add_argument("--out", default="screenshots", help="pasta de saída (padrão: screenshots)")
    ap.add_argument("--wait", type=int, default=600, help="espera em ms antes de cada captura (padrão 600)")
    ap.add_argument("--browser", help="caminho do navegador (senão procura chrome-headless-shell, Edge, Chrome, Chromium)")
    ap.add_argument("--timeout", type=int, default=45, help="segundos de limite para o navegador responder (padrão 45)")
    ap.add_argument("--no-cdp", action="store_true", help="usa direto o modo simples (só claro, só a primeira tela)")
    args = ap.parse_args()

    browser = find_browser(args.browser)
    if not browser:
        fail("nenhum Chrome, Edge ou Chromium encontrado. Passe --browser <caminho> ou defina HERMES_BROWSER "
             "(o Edge vem com o Windows 11).")
    url = to_url(args.page)
    schemes = ["light", "dark"] if args.both else (["dark"] if args.dark else ["light"])
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = "pagina" if args.page.lower().startswith("http") else Path(args.page).stem

    mode, shots, failed, note = "devtools", [], [], None
    if not args.no_cdp:
        try:
            shots = capture_cdp(browser, url, schemes, args.widths, args, out_dir, stem)
        except (RuntimeError, OSError, ConnectionError, TimeoutError, ValueError) as e:
            note = f"modo DevTools falhou ({type(e).__name__}: {str(e)[:160]}); usando o modo simples"
            shots = []
    if args.no_cdp or note:
        mode = "simples (só tema claro, só a primeira tela)"
        shots, failed = capture_cli(browser, url, schemes, args.widths, args, out_dir, stem)

    print(json.dumps({"browser": browser, "page": url, "mode": mode, "note": note, "shots": shots, "failed": failed},
                     ensure_ascii=False, indent=2))
    sys.exit(0 if shots and not failed else 2)


if __name__ == "__main__":
    main()
