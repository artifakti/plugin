#!/usr/bin/env python3
"""Render a built page in headless Chrome: a phone and a laptop screenshot, plus JS errors.

Usage: python3 -I shot.py <page.html> <out-dir>

Writes <out-dir>/phone.png and phone-dark.png (390 px wide), laptop.png (1280 px wide),
and phone-1.png, phone-2.png, ...: the whole page at phone width in 1800 px tiles.
Prints every console error and uncaught exception. Exit 1 if there is one.
Uses the Chrome app that is already installed; it installs nothing.
WebGL runs on SwiftShader (software), so 3D scenes show in the shots; --disable-gpu would leave them blank.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

def _find_chrome():
    import os, shutil
    for c in (os.environ.get("CHROME"), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "/Applications/Chromium.app/Contents/MacOS/Chromium",
              r"C:\Program Files\Google\Chrome\Application\chrome.exe"):
        if c and Path(c).exists():
            return c
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"):
        if shutil.which(name):
            return shutil.which(name)
    return ""


CHROME = _find_chrome()


def run(page, png, w, h, dark=False):
    with tempfile.TemporaryDirectory() as prof:
        p = subprocess.run(
            [CHROME, "--headless=new", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--hide-scrollbars", "--no-first-run",
             "--no-default-browser-check", f"--user-data-dir={prof}", "--enable-logging=stderr", "--v=0",
             "--virtual-time-budget=9000"] + (["--force-dark-mode"] if dark else []) + [f"--window-size={w},{h}", f"--screenshot={png}",
             page.resolve().as_uri()],
            capture_output=True, text=True, timeout=90)
        return p.stderr


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    page, out = Path(sys.argv[1]), Path(sys.argv[2])
    if not CHROME:
        print("SKIP   Chrome not found (set CHROME to its path); no screenshots")
        sys.exit(0)
    out.mkdir(parents=True, exist_ok=True)
    bad = []
    # Headless Chrome will not make a window narrower than about 500 px, so the phone
    # view renders the page in a 390 px iframe inside a wider window.
    frame = out / "_phone.html"
    frame.write_text('<!DOCTYPE html><body style="margin:0;background:#888">'
                     f'<iframe src="{page.resolve().as_uri()}" style="border:0;width:390px;height:2400px;display:block"></iframe>',
                     encoding="utf-8")
    for name, target, w, h, dark in (("phone", frame, 520, 2400, False), ("phone-dark", frame, 520, 2400, True),
                                     ("laptop", page, 1280, 1600, False)):
        log = run(target, out / f"{name}.png", w, h, dark)
        for line in log.splitlines():
            if "CONSOLE" in line and "chrome-extension://" not in line and "browser is shutting down" not in line and not ("fetching the script" in line and "source:  (0)" in line) and re.search(r"error|Uncaught|explain-viz", line, re.I):
                bad.append(f"{name}: {line.strip()[:300]}")
        print(f"SHOT   {out / (name + '.png')}")
    # Phone tiles of the whole page, so every viz is checked at 390 px, not only the first one.
    TILE = 1800  # arbitrary: one tile fits one Read; 8 tiles cover the longest page so far
    for n in range(1, 9):
        frame.write_text('<!DOCTYPE html><body style="margin:0;background:#888"><div style="width:390px;height:%dpx;overflow:hidden">'
                         '<iframe src="%s" style="border:0;width:390px;height:%dpx;margin-top:-%dpx;display:block"></iframe></div>'
                         % (TILE, page.resolve().as_uri(), TILE * n, TILE * (n - 1)), encoding="utf-8")
        tile = out / f"phone-{n}.png"
        run(frame, tile, 520, TILE)
        # a tile past the end of the page is flat colour and compresses to a few KB
        if not tile.exists() or tile.stat().st_size < 30000:
            tile.unlink(missing_ok=True)
            break
        print(f"SHOT   {tile}")
    frame.unlink()
    for b in dict.fromkeys(bad):
        print("JSERR  " + b)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
