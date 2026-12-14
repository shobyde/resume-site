#!/usr/bin/env python3
"""Geometry, token and count check for the scraper-boundary figure.

Proves three different things:

1. rsvg-convert parses the SVG and it renders to a non-blank raster.
2. Containment: every <text> is matched to the ONE container whose x-range
   holds its anchor AND whose y-range holds its baseline. Matching on x alone
   picks the wrong container (cards share x-ranges with panels).
3. The figure's numbers are re-derived from the app's real source files, and
   the figure's own text must carry those numbers, so a copy edit that changes
   one digit is caught even though the repo did not change.

Every var() in the figure must carry a literal fallback: a figure referenced
through <img> is a separate document and cannot inherit the host's tokens.
"""
import re
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
SVG = ROOT / "content/posts/assets/2026-12-14-the-scraper-was-the-interface/boundary.svg"
NS = "{http://www.w3.org/2000/svg}"
MONO_EM, SANS_EM = 0.60, 0.52

problems = []


def check(cond, msg):
    if not cond:
        problems.append(msg)


def text_advance(el, style):
    txt = "".join(el.itertext())
    cls = el.get("class", "")
    size, letter_spacing = 12.0, 0.0
    for name in cls.split():
        m = re.search(rf"\.{re.escape(name)}\s*\{{[^}}]*font-size:\s*([\d.]+)px", style)
        if m:
            size = float(m.group(1))
        m2 = re.search(rf"\.{re.escape(name)}\s*\{{[^}}]*letter-spacing:\s*([\d.]+)em", style)
        if m2:
            letter_spacing = float(m2.group(1))
    mono = "mono" in cls.split()
    return len(txt) * ((MONO_EM if mono else SANS_EM) + letter_spacing) * size


def derive_counts():
    app_dir = Path.home() / "apps" / "ar-quiz"
    app = (app_dir / "app.py").read_text(encoding="utf-8")
    arfetch = (app_dir / "arfetch.py").read_text(encoding="utf-8")
    # The four public scrape functions named in the figure must all exist.
    funcs = ["new_session", "search_books", "book_detail", "quiz_and_points"]
    found = [f for f in funcs if re.search(rf"^def {f}\(", arfetch, re.M)]
    # The consumer still reads the lbl* keys and the detail field.
    consumer_keys = ["lblBookTitle", "quiz_no", "points", "detail"]
    used = [k for k in consumer_keys if k in app]
    retries = int(re.search(r"for attempt in range\((\d+)\):", app).group(1))
    threshold = re.search(r'ARQUIZ_PASS_THRESHOLD",\s*"([\d.]+)"', app)
    # Count the distinct Razor-Page paths the scraper actually requests. One
    # (BookDetail) is assembled with a variable, so match the literal prefix.
    paths = set(re.findall(r'BASE \+ "(/[A-Za-z?=&]+/?)"', arfetch))
    return {
        "funcs": len(found),
        "consumer": len(used),
        "retries": retries,
        "threshold": float(threshold.group(1)) if threshold else None,
        "endpoints": len(paths),
    }


def main():
    raw = SVG.read_text(encoding="utf-8")
    root = ET.fromstring(raw)
    vb = root.get("viewBox").split()
    vb_w = float(vb[2])
    check(root.get("width") is not None, "svg root has no width")
    check(root.get("height") is not None, "svg root has no height")
    check(root.get("role") == "img", "svg root has no role=img")
    check(root.get("aria-labelledby") is not None, "svg root has no aria-labelledby")

    panels, cards, strips = [], [], []
    for el in root.iter(f"{NS}rect"):
        classes = (el.get("class") or "").split()
        box = {k: float(el.get(k)) for k in ("x", "y", "width", "height")}
        if "panel" in classes:
            panels.append(box)
        elif "card" in classes:
            cards.append(box)
        elif "strip" in classes:
            strips.append(box)

    check(len(panels) == 3, f"expected 3 panels, found {len(panels)}")
    check(len(strips) == 2, f"expected 2 strips, found {len(strips)}")
    check(len(cards) == 8, f"expected 8 cards, found {len(cards)}")
    footer = max(strips, key=lambda s: s["y"])

    texts = [el for el in root.iter(f"{NS}text")]
    containers = panels + cards + strips
    for t in texts:
        txt = "".join(t.itertext()).strip()
        if not txt:
            continue
        x, y = float(t.get("x")), float(t.get("y"))
        anchor = t.get("text-anchor", "start")
        w = text_advance(t, raw)
        if anchor == "end":
            left, right = x - w, x
        elif anchor == "middle":
            left, right = x - w / 2, x + w / 2
        else:
            left, right = x, x + w
        cands = [
            c for c in containers
            if c["x"] <= x <= c["x"] + c["width"] and c["y"] <= y <= c["y"] + c["height"]
        ]
        if not cands:
            problems.append(f"text {txt[:36]!r} at ({x},{y}) has no container holding it on both axes")
            continue
        c = min(cands, key=lambda cc: cc["width"])
        check(left >= c["x"] - 0.5, f"text {txt[:36]!r} overflows left of container")
        check(right <= c["x"] + c["width"] + 0.5, f"text {txt[:36]!r} overflows right of container")
        check(right <= vb_w + 0.5, f"text {txt[:36]!r} runs past viewBox width")

    # Distinct baselines inside a card must be >= 16px apart.
    for c in cards:
        ys = sorted({
            float(t.get("y")) for t in texts
            if c["x"] <= float(t.get("x")) <= c["x"] + c["width"]
            and c["y"] <= float(t.get("y")) <= c["y"] + c["height"]
        })
        for a, b in zip(ys, ys[1:]):
            check(b - a >= 16, f"baselines {a} and {b} only {b - a:.1f}px apart in card y={c['y']}")

    # Panels are a row and must not overlap; strip sits below them.
    row = sorted(panels, key=lambda p: p["x"])
    for a, b in zip(row, row[1:]):
        check(a["x"] + a["width"] <= b["x"], f"panels at x={a['x']} and {b['x']} overlap")
    check(footer["y"] >= max(p["y"] + p["height"] for p in panels), "footer strip overlaps the panels")

    # Connectors start at a panel's right edge and end at the next panel's left
    # edge. A line drawn entirely in the gap asserts nothing.
    connectors = [el for el in root.iter(f"{NS}line") if "connector" in (el.get("class") or "").split()]
    check(len(connectors) == 2, f"expected 2 connectors, found {len(connectors)}")
    edges = sorted([p["x"] + p["width"] for p in row] + [p["x"] for p in row])
    for line in connectors:
        x1, x2 = float(line.get("x1")), float(line.get("x2"))
        check(any(abs(x1 - e) < 0.5 for e in edges), f"connector starts at {x1}, not a panel edge")
        check(any(abs(x2 - e) < 0.5 for e in edges), f"connector ends at {x2}, not a panel edge")
        check(x2 > x1, "connector runs backwards")

    # Every token carries a literal fallback (img SVG is a separate document).
    for name, value in re.findall(r"var\((--[a-z-]+)(?:,\s*([^)]+))?\)", raw):
        check(bool(value and value.strip()), f"token {name} has no literal fallback")

    counts = derive_counts()
    check(counts["funcs"] == 4, f"repo has {counts['funcs']} scrape functions, figure says 4")
    check(counts["consumer"] == 4, f"app.py reads {counts['consumer']} of the claimed keys")
    check(counts["retries"] == 3, f"repo has {counts['retries']} retries, figure says 3")
    check(counts["threshold"] == 0.6, f"pass threshold is {counts['threshold']}, figure says 60%")
    check(counts["endpoints"] == 4, f"scraper requests {counts['endpoints']} upstream paths")

    figure_text = " ".join("".join(t.itertext()).strip() for t in texts)
    for claim in ("4 SCRAPE FUNCTIONS REWRITTEN", "0 CONSUMER CALLS CHANGED",
                  "3 RETRIES", "60% PASS"):
        check(claim in figure_text, f"the figure does not say {claim!r}")

    png = Path("/tmp/figure-scraper-boundary.png")
    proc = subprocess.run(["rsvg-convert", "-o", str(png), str(SVG)], capture_output=True, text=True)
    check(proc.returncode == 0, f"rsvg-convert failed: {proc.stderr.strip()}")
    if png.exists():
        check(png.stat().st_size > 5000, f"rendered PNG only {png.stat().st_size} bytes, probably blank")

    if problems:
        print("FIGURE CHECK FAILED:", file=sys.stderr)
        for p in problems:
            print("  " + p, file=sys.stderr)
        print(f"\n{len(problems)} problem(s).", file=sys.stderr)
        return 1
    print(f"figure check: {len(texts)} texts, {len(cards)} cards, {len(panels)} panels, "
          f"all contained; repo counts match figure ({counts})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
