#!/usr/bin/env python3
"""Geometry and count check for the editable-names figure.

Two things are proven here, and they are different checks:

1. rsvg-convert parses the file and the raster is not blank.
2. Containment. Every <text> is matched to the ONE container that holds it on
   BOTH axes (the container whose x-range contains the anchor AND whose y-range
   contains the baseline). Matching on x alone picks the wrong container: the
   thumbnails in the right panel share an x-range with the panel above them,
   so a thumbnail label would be measured against a wide panel and the check
   would pass for the wrong reason.

Advance widths are estimated: IBM Plex Mono is monospace at ~0.60em plus
letter-spacing, Archivo is ~0.52em. The estimate is deliberately generous so
the check fails on real overflow rather than on rounding.

The figure also has to agree with the prose. Every number it asserts (13
figures, 471 text labels, 682 drawn elements, 2 groups, 0 ids on drawables)
is re-derived here from the repository, so a drifted figure fails the check.

The figure's own claim is that a part you can name needs a group with an id
on it and its own colour defaults, so the check asserts those too.
"""
import glob
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
SVG = ROOT / "content/posts/assets/2026-12-12-an-editable-figure-needs-names/parts-you-can-name.svg"
NS = "{http://www.w3.org/2000/svg}"

MONO_EM = 0.60
SANS_EM = 0.52
DRAWABLE = ["rect", "text", "path", "line", "circle", "ellipse", "polygon", "polyline", "tspan"]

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
        # Match on class membership, not on an exact class string: a label
        # carries a modifier (`mono mono--cobalt`) and a class that does not
        # match here is a label the check cannot see.
        for name in cls.split():
            m = re.search(rf"\.{re.escape(name)}\s*\{{[^}}]*font-size:\s*([\d.]+)px", style)
            if m:
                size = float(m.group(1))
            m2 = re.search(rf"\.{re.escape(name)}\s*\{{[^}}]*letter-spacing:\s*([\d.]+)em", style)
            if m2:
                letter_spacing = float(m2.group(1))
    mono = any(token in cls for token in ("mono", "metric", "label"))
    em = MONO_EM if mono else SANS_EM
    return len(txt) * (em + letter_spacing) * size


def derive_counts():
    """Re-derive every number the figure asserts from the repo itself.

    The figure under test is excluded. Once this post ships, the figure is
    itself referenced by a post, so a census that included it would drift the
    moment the post went out. The counts describe the figures that existed
    before this one, which is what the figure claims.
    """
    posts = {p.stem: p.read_text(encoding="utf-8") for p in (ROOT / "content/posts").glob("*.md")}
    svgs = sorted(glob.glob(str(ROOT / "content/posts/assets/**/*.svg"), recursive=True))
    # A figure counts as published if a post references it by name.
    ref = [
        f for f in svgs
        if Path(f).resolve() != SVG.resolve()
        and any(Path(f).stem in v for v in posts.values())
    ]

    census = Counter()
    groups = 0
    ids_on_drawables = 0
    for f in ref:
        root = ET.fromstring(Path(f).read_text(encoding="utf-8"))
        for el in root.iter():
            tag = el.tag.replace(NS, "")
            if tag in DRAWABLE:
                census[tag] += 1
                if el.get("id"):
                    ids_on_drawables += 1
            elif tag == "g":
                groups += 1
    return {
        "figures": len(ref),
        "texts": census["text"],
        "drawn": sum(census.values()),
        "groups": groups,
        "ids_on_drawables": ids_on_drawables,
    }


def main():
    raw = SVG.read_text(encoding="utf-8")
    root = ET.fromstring(raw)

    viewbox = root.get("viewBox").split()
    vb_w, vb_h = float(viewbox[2]), float(viewbox[3])
    check(root.get("width") is not None, "svg root has no width attribute")
    check(root.get("height") is not None, "svg root has no height attribute")
    check(root.get("role") == "img", "svg root has no role=img")
    check(root.get("aria-labelledby") is not None, "svg root has no aria-labelledby")

    panels, cards, thumbs, strips = [], [], [], []
    for el in root.iter(f"{NS}rect"):
        classes = (el.get("class") or "").split()
        box = {
            "x": float(el.get("x")),
            "y": float(el.get("y")),
            "w": float(el.get("width")),
            "h": float(el.get("height")),
        }
        if "panel" in classes:
            panels.append(box)
        elif "card" in classes:
            cards.append(box)
        elif "thumb" in classes:
            thumbs.append(box)
        elif "strip" in classes:
            strips.append(box)

    check(len(panels) == 2, f"expected 2 panels, found {len(panels)}")
    check(len(strips) == 1, f"expected 1 strip, found {len(strips)}")
    check(len(cards) == 3, f"expected 3 cards, found {len(cards)}")
    check(len(thumbs) == 13, f"expected 13 thumbnails, found {len(thumbs)}")

    texts = [el for el in root.iter(f"{NS}text")]
    check(len(texts) >= 40, f"expected >=40 text nodes, found {len(texts)}")

    containers = panels + cards + strips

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

        cands = [c for c in containers if c["x"] <= x <= c["x"] + c["w"] and c["y"] <= y <= c["y"] + c["h"]]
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

    # Baselines inside a card must be >= 12px apart. Two labels on the SAME
    # baseline are side by side, not stacked, so the rule only applies to
    # distinct baselines.
    for c in cards:
        ys = sorted(
            {
                float(t.get("y"))
                for t in texts
                if c["x"] <= float(t.get("x")) <= c["x"] + c["w"]
                and c["y"] <= float(t.get("y")) <= c["y"] + c["h"]
            }
        )
        for a, b in zip(ys, ys[1:]):
            check(b - a >= 12, f"baselines {a} and {b} are only {b - a:.1f}px apart in card at y={c['y']}")

    # The two upper panels are a row: they must not overlap.
    top = sorted([p for p in panels if p["y"] < 200], key=lambda p: p["x"])
    check(len(top) == 2, f"expected 2 upper panels, found {len(top)}")
    for a, b in zip(top, top[1:]):
        check(a["x"] + a["w"] <= b["x"], f"panel at x={a['x']} overlaps the panel at x={b['x']}")

    # The bottom strip sits below the upper panels.
    if len(strips) == 1 and len(top) == 2:
        strip = strips[0]
        check(
            strip["y"] >= max(p["y"] + p["h"] for p in top),
            "the bottom strip overlaps the upper panels",
        )

    # The figure's own claim: a part you can name needs a group with an id,
    # and every colour it uses must carry a literal fallback, because an
    # <img>-referenced SVG does not inherit the host's custom properties.
    named_groups = [
        el for el in root.iter(f"{NS}g")
        if el.get("id") and el.get("id").startswith("part-")
    ]
    check(len(named_groups) == 3, f"expected 3 named part groups, found {len(named_groups)}")
    for g in named_groups:
        check(bool(re.match(r"^part-[a-z-]+$", g.get("id"))), f"part group id {g.get('id')!r} is not a clean name")

    # Every var() in the figure's stylesheet carries a literal fallback.
    for name, value in re.findall(r"var\((--[a-z-]+)(?:,\s*([^)]+))?\)", raw):
        check(bool(value and value.strip()), f"the token {name} has no literal fallback")

    # The figure must agree with the prose, and the prose with the repo.
    counts = derive_counts()
    check(counts["figures"] == 13, f"{counts['figures']} published figures, the figure says 13")
    check(counts["texts"] == 471, f"{counts['texts']} text labels, the figure says 471")
    check(counts["drawn"] == 682, f"{counts['drawn']} drawn elements, the figure says 682")
    check(counts["groups"] == 2, f"{counts['groups']} groups, the figure says 2")
    check(counts["ids_on_drawables"] == 0, f"{counts['ids_on_drawables']} ids on drawables, the figure says 0")

    # The numbers have to be in the FIGURE, not just in the check. A copy edit
    # that changes "471" to "472" in the SVG leaves the repo untouched, so
    # the count assertions above would still pass. Assert the figure's own
    # text carries the numbers the repo just produced.
    figure_text = " ".join("".join(t.itertext()).strip() for t in texts)
    check(f"{counts['texts']} TEXT LABELS" in figure_text,
          f"the figure does not say {counts['texts']} TEXT LABELS")
    check(f"{counts['drawn']} drawn elements" in figure_text,
          f"the figure does not say {counts['drawn']} drawn elements")
    check(f"{counts['groups']} GROUPS" in figure_text,
          f"the figure does not say {counts['groups']} GROUPS")
    check(f"{counts['ids_on_drawables']} IDS" in figure_text,
          f"the figure does not say {counts['ids_on_drawables']} IDS")
    check(f"{counts['figures']} FIGURES" in figure_text,
          f"the figure does not say {counts['figures']} FIGURES")
    # The browser measurements are claims about a real browser, so the exact
    # triples have to appear in the figure too.
    check("rgb(27, 60, 255)" in figure_text, "the figure does not carry the resolved token colour")
    check("rgb(0, 0, 0)" in figure_text, "the figure does not carry the unresolved token colour")

    # rsvg-convert proves the file parses and renders to a real raster.
    png = Path("/tmp/figure-editable-names-check.png")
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
    print(
        f"figure check: {len(texts)} text nodes, {len(cards)} cards, {len(thumbs)} thumbnails, "
        f"all contained, counts match the repo ({counts['figures']} figures, "
        f"{counts['texts']} text labels, {counts['groups']} groups, "
        f"{counts['ids_on_drawables']} ids on drawables)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
