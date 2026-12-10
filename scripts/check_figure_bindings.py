#!/usr/bin/env python3
"""Geometry and count check for the four-bindings figure.

Two things are proven here, and they are different checks:

1. rsvg-convert parses the file and the raster is not blank.
2. Containment. Every <text> is matched to the ONE container that holds it on
   BOTH axes (the container whose x-range contains the anchor AND whose y-range
   contains the baseline). Matching on x alone picks the wrong container: the
   chips share an x-range with the cards above them, so a chip label would be
   measured against a wide card and the check would pass for the wrong reason.

Advance widths are estimated: IBM Plex Mono is monospace at ~0.60em plus
letter-spacing, Archivo is ~0.52em. The estimate is deliberately generous so
the check fails on real overflow rather than on rounding.

The figure also has to agree with the prose. Every number it asserts (31
capabilities split 11/11/2/7, 15 answer rules, 5 Datalog rules, 1 skill, and
the zero counts in the manifest) is re-derived here from the repository, so a
drifted figure fails the check.
"""
import json
import re
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
SVG = ROOT / "content/posts/assets/2026-12-10-portability-is-a-property-of-the-binding/four-bindings.svg"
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

    manifest = json.loads((ROOT / "dist/agent-manifest.json").read_text(encoding="utf-8"))
    caps = manifest["capabilities"]
    out["capabilities"] = len(caps)
    kinds = {}
    for cap in caps:
        kinds[cap.get("kind")] = kinds.get(cap.get("kind"), 0) + 1
    out["kinds"] = kinds
    out["manifest_ids"] = {cap["id"] for cap in caps}

    kb = (ROOT / "src/agent/knowledge.js").read_text(encoding="utf-8")

    # The Datalog block: `new KnowledgeBase({ facts: [], rules: [ ... ] })`.
    block = re.search(
        r"new KnowledgeBase\(\{\s*facts: \[\],\s*rules: \[(.*?)\n    \],\s*\}\)", kb, re.S
    )
    out["datalog"] = re.findall(r"'([^']*:-\s*[^']*)'", block.group(1)) if block else []

    # The answer rules: the ids in the `answers` array.
    answers = kb.split("const answers = [", 1)[1] if "const answers = [" in kb else ""
    out["answers"] = re.findall(r"^      id: '([^']+)'", answers, re.M)

    # The one skill.
    skills = (ROOT / "src/agent/skills.js").read_text(encoding="utf-8")
    out["skills"] = re.findall(r"^  id: '([^']+)'", skills, re.M)

    # Which of those ids actually reach the manifest.
    out["answers_in_manifest"] = [i for i in out["answers"] if i in out["manifest_ids"]]
    out["skills_in_manifest"] = [i for i in out["skills"] if i in out["manifest_ids"]]
    out["datalog_heads_in_manifest"] = [
        d.split("(")[0] for d in out["datalog"] if d.split("(")[0] in out["manifest_ids"]
    ]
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

    panels, cards, chips, strips = [], [], [], []
    for el in root.iter(f"{NS}rect"):
        cls = el.get("class", "")
        box = {
            "x": float(el.get("x")),
            "y": float(el.get("y")),
            "w": float(el.get("width")),
            "h": float(el.get("height")),
        }
        classes = cls.split()
        # Match on class membership, not on an exact class string: a chip
        # carries a modifier (`chip chip--ink`) and a class that does not match
        # here is a chip the check cannot see.
        if "panel" in classes:
            panels.append(box)
        elif "card" in classes:
            cards.append(box)
        elif "chip" in classes:
            chips.append(box)
        elif "strip" in classes:
            strips.append(box)

    check(len(panels) == 3, f"expected 3 panels, found {len(panels)}")
    check(len(strips) == 1, f"expected 1 strip, found {len(strips)}")
    check(len(cards) == 7, f"expected 7 cards, found {len(cards)}")
    check(len(chips) == 4, f"expected 4 chips, found {len(chips)}")

    texts = [el for el in root.iter(f"{NS}text")]
    check(len(texts) >= 45, f"expected >=45 text nodes, found {len(texts)}")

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

        # The ONE container that holds this text on both axes. Chip labels are
        # matched against chips; everything else against panels and cards.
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

    # The three upper panels are a row: they must not overlap.
    top = sorted([p for p in panels if p["y"] < 200], key=lambda p: p["x"])
    check(len(top) == 3, f"expected 3 upper panels, found {len(top)}")
    for a, b in zip(top, top[1:]):
        check(a["x"] + a["w"] <= b["x"], f"panel at x={a['x']} overlaps the panel at x={b['x']}")

    # The two arrows must cross the gap BETWEEN two panels: they start at or
    # just inside the right edge of one panel and end at or just inside the
    # left edge of the next.
    lines = [el for el in root.iter(f"{NS}line")]
    check(len(lines) == 2, f"expected 2 connector lines, found {len(lines)}")
    for ln in lines:
        x1, x2 = float(ln.get("x1")), float(ln.get("x2"))
        y1, y2 = float(ln.get("y1")), float(ln.get("y2"))
        check(y1 == y2, "a connector line is not horizontal")
        check(x2 > x1, "a connector line points backwards")
        starts = [p for p in top if p["x"] + p["w"] - 2 <= x1 <= p["x"] + p["w"] + 2]
        ends = [p for p in top if p["x"] - 2 <= x2 <= p["x"] + 2]
        check(bool(starts), f"a connector does not start at a panel's right edge (x1={x1})")
        check(bool(ends), f"a connector does not end at the next panel's left edge (x2={x2})")
        if starts and ends:
            check(starts[0] is not ends[0], "a connector starts and ends at the same panel")
            check(ends[0]["x"] > starts[0]["x"], "a connector crosses backwards")
            check(
                x1 <= starts[0]["x"] + starts[0]["w"] and x2 >= ends[0]["x"],
                "a connector does not span the gap it is meant to cross",
            )

    # The figure must agree with the prose, and the prose with the repo.
    counts = derive_counts()
    check(counts["capabilities"] == 31, f"the manifest holds {counts['capabilities']} capabilities, the figure says 31")
    check(counts["kinds"].get("action") == 11, f"{counts['kinds'].get('action')} actions, the figure says 11")
    check(counts["kinds"].get("query") == 11, f"{counts['kinds'].get('query')} queries, the figure says 11")
    check(counts["kinds"].get("knowledge") == 2, f"{counts['kinds'].get('knowledge')} knowledge entries, the figure says 2")
    check(counts["kinds"].get("route") == 7, f"{counts['kinds'].get('route')} routes, the figure says 7")
    check(len(counts["answers"]) == 15, f"{len(counts['answers'])} answer rules, the figure says 15")
    check(len(counts["datalog"]) == 5, f"{len(counts['datalog'])} Datalog rules, the figure says 5")
    check(len(counts["skills"]) == 1, f"{len(counts['skills'])} skill, the figure says 1")
    check(
        not counts["answers_in_manifest"],
        f"{len(counts['answers_in_manifest'])} answer rule ids are in the manifest, the figure says 0",
    )
    check(
        not counts["skills_in_manifest"],
        f"{len(counts['skills_in_manifest'])} skill ids are in the manifest, the figure says 0",
    )
    check(
        not counts["datalog_heads_in_manifest"],
        f"{len(counts['datalog_heads_in_manifest'])} Datalog heads are in the manifest, the figure says 0",
    )

    # rsvg-convert proves the file parses and renders to a real raster.
    png = Path("/tmp/figure-bindings-check.png")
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
        f"figure check: {len(texts)} text nodes, {len(cards)} cards, {len(chips)} chips, "
        f"all contained, counts match the repo ({counts['capabilities']} capabilities, "
        f"{len(counts['answers'])} answer rules, {len(counts['datalog'])} Datalog rules, "
        f"{len(counts['skills'])} skill)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
