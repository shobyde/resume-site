#!/usr/bin/env python3
"""Geometry check for the mid-session-rule figure.

Two things are proven here, and they are different checks:

1. rsvg-convert parses the file and the raster is not blank.
2. Containment. Every <text> is matched to the ONE container that holds it on
   BOTH axes (the container whose x-range contains the anchor AND whose y-range
   contains the baseline). Matching on x alone picks the wrong container: the
   chip rects share an x-range with the cards above them, so a header line
   would be measured against a 118px chip and every header would be flagged.

Advance widths are estimated: IBM Plex Mono is monospace at ~0.60em plus
letter-spacing, Archivo is ~0.52em. The estimate is deliberately generous so
the check fails on real overflow rather than on rounding.
"""
import re
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
SVG = ROOT / "content/posts/assets/2026-12-07-appending-a-rule-is-not-withdrawing-one/where-a-mid-session-rule-is-enforced.svg"
NS = "{http://www.w3.org/2000/svg}"

MONO_EM = 0.60
SANS_EM = 0.52

problems = []


def check(cond, msg):
    if not cond:
        problems.append(msg)


def text_advance(el, style):
    """Estimated rendered width of a <text> element in px."""
    txt = "".join(el.itertext())
    cls = el.get("class", "")
    size = 10.0
    letter_spacing = 0.0
    if cls:
        m = re.search(rf"\.{re.escape(cls)}\s*\{{[^}}]*font-size:\s*([\d.]+)px", style)
        if m:
            size = float(m.group(1))
        m2 = re.search(rf"\.{re.escape(cls)}\s*\{{[^}}]*letter-spacing:\s*([\d.]+)em", style)
        if m2:
            letter_spacing = float(m2.group(1))
    mono = "Mono" in cls or "chip-text" in cls or "metric" in cls or "label" in cls
    em = MONO_EM if mono else SANS_EM
    return len(txt) * (em + letter_spacing) * size


def main():
    raw = SVG.read_text(encoding="utf-8")
    root = ET.fromstring(raw)

    viewbox = root.get("viewBox").split()
    vb_w, vb_h = float(viewbox[2]), float(viewbox[3])
    check(root.get("width") is not None, "svg root has no width attribute")
    check(root.get("height") is not None, "svg root has no height attribute")

    panels, cards, chips = [], [], []
    for el in root.iter(f"{NS}rect"):
        cls = el.get("class", "")
        box = {
            "x": float(el.get("x")),
            "y": float(el.get("y")),
            "w": float(el.get("width")),
            "h": float(el.get("height")),
        }
        if cls == "panel":
            panels.append(box)
        elif cls in ("card", "card--stop"):
            cards.append(box)
        elif cls == "" and 12 <= box["h"] <= 24:
            chips.append(box)

    check(len(panels) == 2, f"expected 2 panels, found {len(panels)}")
    check(len(chips) == 6, f"expected 6 chips, found {len(chips)}")

    texts = [el for el in root.iter(f"{NS}text")]
    check(len(texts) >= 30, f"expected >=30 text nodes, found {len(texts)}")

    for t in texts:
        txt = "".join(t.itertext()).strip()
        if not txt:
            continue
        x = float(t.get("x"))
        y = float(t.get("y"))
        anchor = t.get("text-anchor", "start")
        w = text_advance(t, raw)
        if anchor == "end":
            left, right = x - w, x
        elif anchor == "middle":
            left, right = x - w / 2, x + w / 2
        else:
            left, right = x, x + w

        # The ONE container that holds this text on both axes. Chips are matched
        # only for chip labels; everything else must land in a card or panel.
        pool = chips if "chip-text" in (t.get("class") or "") else cards + panels
        cands = [c for c in pool if c["x"] <= x <= c["x"] + c["w"] and c["y"] <= y <= c["y"] + c["h"]]
        if not cands:
            problems.append(f"text {txt[:34]!r} at ({x}, {y}) has no container holding it on both axes")
            continue
        c = min(cands, key=lambda cc: cc["w"])

        check(
            left >= c["x"] - 0.5,
            f"text {txt[:34]!r} overflows left of its container ({left:.1f} < {c['x']})",
        )
        check(
            right <= c["x"] + c["w"] + 0.5,
            f"text {txt[:34]!r} overflows right of its container ({right:.1f} > {c['x'] + c['w']})",
        )
        check(right <= vb_w + 0.5, f"text {txt[:34]!r} runs past viewBox width ({right:.1f} > {vb_w})")
        check(left >= -0.5, f"text {txt[:34]!r} runs past viewBox left ({left:.1f})")

    # Baselines inside a card must be >= 12px apart.
    for c in cards:
        ys = sorted(
            float(t.get("y"))
            for t in texts
            if c["x"] <= float(t.get("x")) <= c["x"] + c["w"]
            and c["y"] <= float(t.get("y")) <= c["y"] + c["h"]
        )
        for a, b in zip(ys, ys[1:]):
            check(b - a >= 12, f"baselines {a} and {b} are only {b - a:.1f}px apart in card at y={c['y']}")

    # The two panels must not overlap, and their prose columns must stop before
    # the other panel starts.
    if len(panels) == 2:
        a, b = sorted(panels, key=lambda p: p["x"])
        check(a["x"] + a["w"] <= b["x"], "the two panels overlap horizontally")

    # rsvg-convert proves the file parses and renders to a real raster.
    png = Path("/tmp/figure-check.png")
    proc = subprocess.run(["rsvg-convert", "-o", str(png), str(SVG)], capture_output=True, text=True)
    check(proc.returncode == 0, f"rsvg-convert failed: {proc.stderr.strip()}")
    if png.exists():
        check(png.stat().st_size > 5000, f"rendered PNG is only {png.stat().st_size} bytes, probably blank")

    if problems:
        print("FIGURE CHECK FAILED:", file=sys.stderr)
        for p in problems:
            print("  " + p, file=sys.stderr)
        print(f"\n{len(problems)} problem(s).", file=sys.stderr)
        return 1
    print(f"figure check: {len(texts)} text nodes, {len(cards)} cards, {len(chips)} chips, all contained")
    return 0


if __name__ == "__main__":
    sys.exit(main())
