"""Captura una app o galería hecha con Standard con Flet real (modo web + Chrome headless) sin abrir ventana.

    python .claude/skills/standard-ui/scripts/snap.py standard/StandardGallery/standard_components.py --package Standard
    ... snap.py <app.py> --package Standard --width 760 --height 1400 --out /tmp/estrecha.png
    ... snap.py <app.py> --package Standard --click 1328,840      # pulsa en orden y luego captura

- ``--package Standard`` (obligatorio si la carpeta no se llama ``<Paquete>Gallery``). El paquete se busca
  primero junto al script de la app (copia local de ``Standard/``) y luego en ``standard/`` del repo
  (``SNAP_COMPONENTS=<carpeta>`` para otra).
- Descarga ``Standard.tokens.FONTS`` a una carpeta temporal y las sirve en local: en modo web Flutter
  no carga las fuentes desde GitHub.
- Espera a que Flutter pinte ``LIGHT.bg`` (``--dark``: ``DARK.bg``; o ``--bg #hex``) en la esquina.
- Si falla, imprime el log del servidor (ahí salen las trazas de Python y de los handlers).

Hay que ejecutarlo fuera del sandbox de Claude Code: dentro, Chrome no llega a cargar Flutter.
Necesita Google Chrome (``CHROME=...`` para otra ruta), ``websockets`` y ``pillow``, y un Python con
``flet[web]==1.0.3`` y ``fastapi==0.135.0`` (``SNAP_PY=<python>``): con FastAPI más nuevo el servidor web
de Flet 1.0.3 falla con «unexpected keyword argument 'openapi_prefix'».
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import importlib
import io
import json
import os
import runpy
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]          # .claude/skills/standard-ui/scripts → raíz del repo
COMPONENTS = Path(os.environ.get("SNAP_COMPONENTS", ROOT / "standard"))   # carpeta que contiene Standard/
FONTS_DIR = Path(tempfile.gettempdir()) / "standard-snap" / "assets" / "fonts"
PY = Path(os.environ.get("SNAP_PY", sys.executable))
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
LOAD_TIMEOUT = 120
SETTLE = 3


def font_file(name: str) -> Path:
    return FONTS_DIR / (name.replace(" ", "") + ".ttf")


def package_of(gallery: Path, forced: str | None) -> str:
    if forced:
        return forced
    folder = gallery.parent.name
    if not folder.endswith("Gallery"):
        sys.exit(f"No sé qué familia es «{folder}»: usa --package")
    return folder[: -len("Gallery")]


# ─── Modo servidor (lo lanza el propio script) ───────────────────────────
def serve(gallery: Path, package: str, port: int) -> None:
    sys.path.insert(0, str(COMPONENTS))
    sys.path.insert(0, str(gallery.parent))           # showcase.py y hermanos
    import flet as ft

    tokens = importlib.import_module(f"{package}.tokens")
    for name in list(getattr(tokens, "FONTS", {})):
        if font_file(name).exists():
            tokens.FONTS[name] = f"/fonts/{font_file(name).name}"   # en sitio: setup_page usa este dict
    ns = runpy.run_path(str(gallery), run_name="snap_gallery")
    if "main" not in ns:
        sys.exit(f"{gallery.name} no define main(page)")
    ft.run(ns["main"], view=None, port=port, assets_dir=str(FONTS_DIR.parent))


# ─── Modo captura ────────────────────────────────────────────────────────
def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def wait_port(port: int, proc: subprocess.Popen | None = None, timeout: float = 60) -> None:
    end = time.time() + timeout
    while time.time() < end:
        if proc and proc.poll() is not None:
            raise RuntimeError("el servidor terminó antes de abrir el puerto")
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", port)) == 0:
                return
        time.sleep(0.5)
    raise RuntimeError(f"el puerto {port} no respondió")


def download_fonts(package: str) -> None:
    sys.path.insert(0, str(COMPONENTS))
    tokens = importlib.import_module(f"{package}.tokens")
    FONTS_DIR.mkdir(parents=True, exist_ok=True)
    for name, url in getattr(tokens, "FONTS", {}).items():
        dest = font_file(name)
        if not dest.exists():
            print(f"  fuente {name}…", flush=True)
            try:
                with urllib.request.urlopen(url, timeout=60) as r:
                    dest.write_bytes(r.read())
            except Exception as exc:  # una URL mala no debe impedir la captura
                print(f"  ✗ {name}: {exc}  (revisa la URL en tokens.FONTS)", flush=True)


def bg_of(package: str, dark: bool = False) -> str:
    """Fondo a esperar: ``Standard`` guarda hex en LIGHT/DARK (``tokens.BG`` es un rol, no un hex)."""
    tokens = importlib.import_module(f"{package}.tokens")
    palette = getattr(tokens, "DARK" if dark else "LIGHT", None)
    return getattr(palette, "bg", None) or getattr(tokens, "BG", "#ffffff")


async def shoot(
    cdp_port: int,
    url: str,
    width: int,
    height: int,
    bg: str,
    clicks: list[tuple[int, int]] = (),
) -> bytes:
    import websockets
    from PIL import Image

    req = urllib.request.Request(f"http://127.0.0.1:{cdp_port}/json/new?about:blank", method="PUT")
    ws_url = json.load(urllib.request.urlopen(req))["webSocketDebuggerUrl"]
    target = tuple(int(bg[i:i + 2], 16) for i in (1, 3, 5))
    async with websockets.connect(ws_url, max_size=300_000_000) as ws:
        seq = 0

        async def cmd(method: str, **params):
            nonlocal seq
            seq += 1
            await ws.send(json.dumps({"id": seq, "method": method, "params": params}))
            while True:
                r = json.loads(await ws.recv())
                if r.get("id") == seq:
                    if "error" in r:
                        raise RuntimeError(r["error"])
                    return r.get("result")

        await cmd("Emulation.setDeviceMetricsOverride", width=width, height=height,
                  deviceScaleFactor=1, mobile=False)
        await cmd("Page.navigate", url=url)
        end = time.time() + LOAD_TIMEOUT
        while True:
            if time.time() > end:
                raise TimeoutError(f"Flutter no pintó {bg} en {LOAD_TIMEOUT} s")
            await asyncio.sleep(1)
            shot = await cmd("Page.captureScreenshot", format="png",
                             clip={"x": 0, "y": 0, "width": 8, "height": 8, "scale": 1})
            img = Image.open(io.BytesIO(base64.b64decode(shot["data"]))).convert("RGB")
            # cualquier píxel de la esquina vale: un fondo con textura (puntos, ruido) no es uniforme
            if any(all(abs(a - b) <= 6 for a, b in zip(img.getpixel((x, y)), target))
                   for x in range(8) for y in range(8)):
                break
        await asyncio.sleep(SETTLE)
        for x, y in clicks:      # clic real: prueba handlers y estados antes de capturar
            for kind in ("mousePressed", "mouseReleased"):
                await cmd("Input.dispatchMouseEvent", type=kind, x=x, y=y, button="left", clickCount=1)
            await asyncio.sleep(1.2)
        shot = await cmd("Page.captureScreenshot", format="png")
        return base64.b64decode(shot["data"])


def default_out(gallery: Path, width: int) -> Path:
    base = Path(os.environ.get("CLAUDE_SCRATCHPAD", tempfile.gettempdir()))
    return base / f"snap-{gallery.stem}-{width}.png"


def capture(args) -> None:
    gallery = Path(args.gallery).resolve()
    package = package_of(gallery, args.package)
    download_fonts(package)
    bg = args.bg or bg_of(package, args.dark)
    out = Path(args.out) if args.out else default_out(gallery, args.width)

    tmp = Path(tempfile.mkdtemp(prefix="venux-snap-"))
    port, cdp = free_port(), free_port()
    log_path = tmp / "server.log"
    log = open(log_path, "w")
    env = {**os.environ, "FLET_FORCE_WEB_SERVER": "true"}
    server = subprocess.Popen(
        [str(PY), __file__, "--serve", str(gallery), "--package", package, "--port", str(port)],
        stdout=log, stderr=subprocess.STDOUT, env=env, cwd=str(ROOT),
    )
    chrome = None
    ok = False
    try:
        wait_port(port, server)
        chrome = subprocess.Popen(
            [CHROME, "--headless=new", f"--remote-debugging-port={cdp}",
             f"--user-data-dir={tmp / 'chrome'}", "--hide-scrollbars", "about:blank"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        wait_port(cdp)
        print(f"Cargando {gallery.name} ({args.width}×{args.height})…", flush=True)
        clicks = [tuple(int(v) for v in c.split(",")) for c in args.click]
        png = asyncio.run(shoot(cdp, f"http://127.0.0.1:{port}/", args.width, args.height, bg, clicks))
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(png)
        ok = True
        print(f"✓ {out}")
    except Exception as exc:
        print(f"✗ {exc}")
    finally:
        if chrome:
            chrome.terminate()
        server.terminate()
        log.close()
    text = log_path.read_text(errors="replace")
    if not ok or "Traceback" in text or "Unhandled error" in text:
        print("\n── log del servidor ──\n" + (text.strip() or "(vacío)"))
    if not ok:
        sys.exit(1)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gallery", help="ruta a la galería (.py con main(page))")
    ap.add_argument("--package", help="paquete de la familia (por defecto, del nombre de la carpeta)")
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=900)
    ap.add_argument("--bg", help="color de fondo a esperar (por defecto LIGHT.bg)")
    ap.add_argument("--dark", action="store_true", help="la app arranca en oscuro: espera DARK.bg")
    ap.add_argument("--out", help="PNG de salida")
    ap.add_argument("--click", action="append", default=[], help="x,y: clic antes de capturar (repetible, en orden)")
    ap.add_argument("--serve", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--port", type=int, help=argparse.SUPPRESS)
    args = ap.parse_args()
    if args.serve:
        serve(Path(args.gallery), args.package, args.port)
    else:
        capture(args)


if __name__ == "__main__":
    main()
