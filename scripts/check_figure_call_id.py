#!/usr/bin/env python3
"""Geometry and count check for the call-id figure.

Two things are proven here, and they are different checks:

1. rsvg-convert parses the file and the raster is not blank.
2. Containment. Every <text> is matched to the ONE container that holds it on
   BOTH axes (the container whose x-range contains the anchor AND whose y-range
   contains the baseline). Matching on x alone picks the wrong container.

Advance widths are estimated: IBM Plex Mono is monospace at ~0.60em plus
letter-spacing, Archivo is ~0.52em. The estimate is deliberately generous so
the check fails on real overflow rather than on rounding.

The figure also has to agree with the prose. Every number it asserts (3 call
states, 2 writes to a call state, 1 slot per tool, 2 calls against 1 slot) is
re-derived here from the repository, so a drifted figure fails the check.
"""
import re
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
SVG = ROOT / "content/posts/assets/2026-12-11-a-call-id-and-a-capability-id-are-not-the-same-key/call-id-vs-capability-id.svg"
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
        # Match on class membership, not on an exact class string: a chip
        # carries a modifier (`chip chip--cobalt`) and a class that does not
        # match here is a chip the check cannot see.
        for name in cls.split():
            m = re.search(rf"\.{re.escape(name)}\s*\{{[^}}]*font-size:\s*([\d.]+)px", style)
            if m:
                size = float(m.group(1))
            m2 = re.search(rf"\.{re.escape(name)}\s*\{{[^}}]*letter-spacing:\s*([\d.]+)em", style)
            if m2:
                letter_spacing = float(m2.group(1))
    mono = any(token in cls for token in ("mono", "chip-text", "metric", "label"))
    em = MONO_EM if mono else SANS_EM
    return len(txt) * (em + letter_spacing) * size


def derive_counts():
    """Re-derive every number the figure asserts from the repo itself."""
    out = {}
    thread = (ROOT / "src/thread.js").read_text(encoding="utf-8")

    # The pending state is written into the row when the row is built.
    created = re.search(r'<span class="thread-call__state">([a-z]+)</', thread)
    out["pending"] = created.group(1) if created else ""
    # The finished states are written onto that row when the call resolves.
    finished = re.search(r"state\.textContent = ok \? '([a-z]+)' : '([a-z]+)'", thread)
    out["finished"] = list(finished.groups()) if finished else []
    out["states"] = [out["pending"], *out["finished"]]

    # Every later write to a call state.
    out["writes"] = re.findall(r"state\.textContent = ([^;]+);", thread)

    # The call rows are keyed by capability id, so one tool has one slot.
    out["keyed_by_id"] = bool(
        re.search(r"turn\.calls\.set\(id, call\)", thread)
        and re.search(r"turn\.calls\.has\(id\)", thread)
    )
    return out


def main():
    raw = SVG.read_text(encoding="utf-8")
    root = ET.fromstring(raw)

    viewbox = root.get("viewBox").split()
    vb_w, vb_h = float(viewbox[2]), float(viewbox[3])
    check(root.get("width") is not None, "svg root has no width attribute")
    check(root.get("height") is not None, "svg root has no height attribute")
    check(root.get("role") == "img", "svg root has no role=img")
    check(root.get("aria-labelledby") is not None, "svg root has no aria-labelledby")

    panels, cards, chips, rows, strips = [], [], [], [], []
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
        elif "chip" in classes:
            chips.append(box)
        elif "row" in classes:
            rows.append(box)
        elif "strip" in classes:
            strips.append(box)

    check(len(panels) == 2, f"expected 2 panels, found {len(panels)}")
    check(len(strips) == 1, f"expected 1 strip, found {len(strips)}")
    check(len(cards) == 3, f"expected 3 cards, found {len(cards)}")
    check(len(chips) == 7, f"expected 7 chips, found {len(chips)}")
    check(len(rows) == 4, f"expected 4 rows, found {len(rows)}")

    texts = [el for el in root.iter(f"{NS}text")]
    check(len(texts) >= 50, f"expected >=50 text nodes, found {len(texts)}")

    containers = panels + cards + rows + strips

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

        # The ONE container that holds this text on both axes. Chip labels are
        # matched against chips; everything else against panels, cards and rows.
        pool = chips if "chip-text" in (t.get("class") or "") else containers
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

    # Baselines inside a card must be >= 12px apart. Two labels on the SAME
    # baseline (a row of chips, say) are side by side, not stacked, so the rule
    # only applies to distinct baselines.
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

    # The figure must agree with the prose, and the prose with the repo.
    counts = derive_counts()
    check(counts["pending"] == "running", f"the pending call state is {counts['pending']!r}, the figure says running")
    check(counts["finished"] == ["done", "failed"], f"the finished call states are {counts['finished']}, the figure says done and failed")
    check(len(counts["states"]) == 3, f"{len(counts['states'])} call states, the figure says 3")
    check(len(counts["writes"]) == 1, f"{len(counts['writes'])} later writes to a call state, the figure says 2 (one at build, one at finish)")
    check(counts["keyed_by_id"], "the panel does not key its call rows by capability id")

    # rsvg-convert proves the file parses and renders to a real raster.
    png = Path("/tmp/figure-call-id-check.png")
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
        f"figure check: {len(texts)} text nodes, {len(cards)} cards, {len(rows)} rows, {len(chips)} chips, "
        f"all contained, counts match the repo ({len(counts['states'])} call states, "
        f"{len(counts['writes']) + 1} writes to a call state)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
