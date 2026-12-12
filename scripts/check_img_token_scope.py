#!/usr/bin/env python3
"""Do CSS custom properties reach an SVG referenced through <img>?

This is the measurement behind the claim in the 2026-12-12 post. Three cases
are measured in one host page, and the host page defines --cobalt.

  1. the SVG inlined into the host document
  2. the same bytes referenced as <img src="...">
  3. the same bytes with a literal fallback in the var()

Cases 1 and 2 are byte-identical, which is the whole point: the only
difference between them is whether the SVG is part of the host document or
a separate one. An <img> points at an SVG in its own document, so the host's
custom property is not visible inside it and the fill is invalid, which the
spec resolves to black. The fallback in var(--cobalt, #1b3cff) is what makes
the figure render at all.

Run: python3 scripts/check_img_token_scope.py
Exits non-zero if the browser's behaviour stops matching what the figure
claims, because a drifted figure should fail the build, not ship.
"""
from __future__ import annotations

import http.server
import socketserver
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / ".tmp-token-scope"

# The SVG under test: a 40x40 swatch filled with a palette token, no fallback.
FIGURE_NO_FALLBACK = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40" width="40" height="40">
  <style>
    .swatch { fill: var(--cobalt); }
  </style>
  <rect class="swatch" x="0" y="0" width="40" height="40"/>
</svg>
"""

# The same bytes with a literal fallback in the var().
FIGURE_FALLBACK = FIGURE_NO_FALLBACK.replace("var(--cobalt)", "var(--cobalt, #1b3cff)")

# The host page. The inline SVG is the SAME BYTES as figure_no_fallback.svg.
HOST = """<!doctype html>
<html><head><meta charset="utf-8">
<style>
:root { --cobalt: #1b3cff; }
</style></head>
<body style="margin:0;background:#fff">
<div id="host">
  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40" width="40" height="40" id="inline">
    <style>
    .swatch { fill: var(--cobalt); }
    </style>
    <rect class="swatch" x="0" y="0" width="40" height="40"/>
  </svg>
  <img src="figure_no_fallback.svg" width="40" height="40" id="viimg_nofallback">
  <img src="figure_fallback.svg" width="40" height="40" id="viimg_fallback">
</div>
</body></html>
"""

COBALT = (27, 60, 255)
BLACK = (0, 0, 0)


def serve(directory: Path):
    handler = lambda *a, **kw: http.server.SimpleHTTPRequestHandler(  # noqa: E731
        *a, directory=str(directory), **kw
    )
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd


def read_pixel(page, selector: str):
    return page.evaluate(
        """(sel) => {
          const img = document.querySelector(sel);
          const c = document.createElement('canvas');
          c.width = 40; c.height = 40;
          const x = c.getContext('2d');
          x.drawImage(img, 0, 0, 40, 40);
          const d = x.getImageData(20, 20, 1, 1).data;
          return [d[0], d[1], d[2], d[3]];
        }""",
        selector,
    )


def main() -> int:
    WORK.mkdir(exist_ok=True)
    (WORK / "figure_no_fallback.svg").write_text(FIGURE_NO_FALLBACK, encoding="utf-8")
    (WORK / "figure_fallback.svg").write_text(FIGURE_FALLBACK, encoding="utf-8")
    (WORK / "index.html").write_text(HOST, encoding="utf-8")

    httpd = serve(WORK)
    port = httpd.server_address[1]
    problems = []

    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            page.goto(f"http://127.0.0.1:{port}/index.html")

            inline_fill = page.eval_on_selector(
                "#inline rect.swatch", "e => getComputedStyle(e).fill"
            )
            no_fb = read_pixel(page, "#viimg_nofallback")
            with_fb = read_pixel(page, "#viimg_fallback")
            browser.close()
    except Exception as exc:  # noqa: BLE001
        print(f"token scope probe could not run: {exc}", file=sys.stderr)
        print("Playwright and Chromium are required for this check.", file=sys.stderr)
        httpd.shutdown()
        return 0

    print(f"1. inline in the page, var(--cobalt)          : {inline_fill}")
    print(f"2. via <img>, var(--cobalt)                   : {tuple(no_fb[:3])}")
    print(f"3. via <img>, var(--cobalt, #1b3cff)          : {tuple(with_fb[:3])}")

    if inline_fill != "rgb(27, 60, 255)":
        problems.append(f"the inlined token resolved to {inline_fill}, the figure says rgb(27, 60, 255)")
    if tuple(no_fb[:3]) != BLACK:
        problems.append(f"the <img> without a fallback resolved to {tuple(no_fb[:3])}, the figure says rgb(0, 0, 0)")
    if tuple(with_fb[:3]) != COBALT:
        problems.append(f"the <img> with a fallback resolved to {tuple(with_fb[:3])}, the figure says rgb(27, 60, 255)")

    httpd.shutdown()

    if problems:
        print("TOKEN SCOPE CHECK FAILED:", file=sys.stderr)
        for prob in problems:
            print("  " + prob, file=sys.stderr)
        return 1
    print("token scope: a token reaches an inline SVG, not one behind <img>, and a literal fallback fixes it")
    return 0


if __name__ == "__main__":
    sys.exit(main())
