#!/usr/bin/env python3
"""Geometry check for the disclosure-is-the-rule figure.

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

The figure also has to agree with the prose. The numbers in the SVG (18, 4, 9,
1, 4, seven words, six promises, one implementation detail) are re-derived
here from the repository, so a drifted figure fails the check.
"""
import re
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
SVG = ROOT / "content/posts/assets/2026-12-09-the-copy-was-also-the-rule-s-input/rule-reads-the-card.svg"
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
    """Re-derive the numbers the figure asserts from the repo itself."""
    out = {}

    pat = re.compile(r"no model|No model|no LLM|No LLM|model-free|0 kB")
    head = re.compile(r"<head>.*?</head>", re.S | re.I)
    script = re.compile(r"<script\b.*?</script>", re.S | re.I)
    style = re.compile(r"<style\b.*?</style>", re.S | re.I)
    tag = re.compile(r"<[^>]*>")

    groups = {"boaz": 0, "labs_pages": 0, "labs_hub": 0, "home": 0}
    for f, key in [
        ("boaz/index.html", "boaz"),
        ("labs/ledger/index.html", "labs_pages"),
        ("labs/rota/index.html", "labs_pages"),
        ("labs/runbook/index.html", "labs_pages"),
        ("labs/index.html", "labs_hub"),
    ]:
        text = (ROOT / f).read_text(encoding="utf-8")
        body = head.sub("", text)
        body = script.sub("", body)
        body = style.sub("", body)
        body = tag.sub("\n", body)
        for n in body.split("\n"):
            if n.strip() and pat.search(n):
                groups[key] += len(pat.findall(n))

    main = (ROOT / "src/main.js").read_text(encoding="utf-8")
    for m in re.finditer(r'<p class="(?:register__body|footer__colophon)">(.*?)</p>', main, re.S):
        txt = re.sub(r"<[^>]*>", "", m.group(1)).replace("${esc(boazPackage.version)}", "0.9.6")
        groups["home"] += len(pat.findall(txt))

    data = (ROOT / "src/data.js").read_text(encoding="utf-8")
    for m in re.finditer(r"(?:title:\s*'([^']*)'|summary:\s*`([^`]*)`)", data, re.S):
        txt = (m.group(1) or m.group(2) or "")
        if pat.search(txt) and re.search(r"model|llm", txt, re.I):
            groups["home"] += len(pat.findall(txt))

    out.update(groups)
    out["total"] = sum(groups.values())

    # The rule's own vocabulary, read from the shipped source.
    src = (ROOT / "src/agent/knowledge.js").read_text(encoding="utf-8")
    m = re.search(r"const local = /([^/]+)/", src)
    terms = m.group(1).split("|") if m else []
    out["terms"] = terms
    out["promises"] = [t for t in terms if t != "no model"]
    out["implementation"] = [t for t in terms if t == "no model"]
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

    panels, cards, chips, marks = [], [], [], []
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
        elif cls == "card":
            cards.append(box)
        elif cls == "mark":
            marks.append(box)
        elif cls == "chip":
            chips.append(box)

    check(len(panels) == 4, f"expected 4 panels, found {len(panels)}")
    check(len(cards) == 2, f"expected 2 cards, found {len(cards)}")
    check(len(chips) == 4, f"expected 4 chips, found {len(chips)}")
    check(len(marks) == 3, f"expected 3 highlighted marks, found {len(marks)}")

    texts = [el for el in root.iter(f"{NS}text")]
    check(len(texts) >= 45, f"expected >=45 text nodes, found {len(texts)}")

    containers = panels + cards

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

    # A highlighted mark must be wide enough for the text it covers.
    for m in marks:
        check(m["w"] >= 30, f"a highlight mark is only {m['w']}px wide")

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
        # start: at or inside the right edge of a panel
        starts = [p for p in top if p["x"] + p["w"] - 2 <= x1 <= p["x"] + p["w"] + 2]
        # end: at or inside the left edge of the next panel
        ends = [p for p in top if p["x"] - 2 <= x2 <= p["x"] + 2]
        check(bool(starts), f"a connector does not start at a panel's right edge (x1={x1})")
        check(bool(ends), f"a connector does not end at the next panel's left edge (x2={x2})")
        if starts and ends:
            check(starts[0] is not ends[0], "a connector starts and ends at the same panel")
            check(ends[0]["x"] > starts[0]["x"], "a connector crosses backwards")
            # the line must actually span the gap between the two panels
            check(
                x1 <= starts[0]["x"] + starts[0]["w"] and x2 >= ends[0]["x"],
                "a connector does not span the gap it is meant to cross",
            )

    # The figure must agree with the prose, and the prose with the repo.
    counts = derive_counts()
    check(counts["total"] == 18, f"the repo shows {counts['total']} disclosure hits, the figure says 18")
    check(counts["boaz"] == 4, f"/boaz/ shows {counts['boaz']}, the figure says 4")
    check(counts["labs_pages"] == 9, f"the three lab pages show {counts['labs_pages']}, the figure says 9")
    check(counts["labs_hub"] == 1, f"the labs hub shows {counts['labs_hub']}, the figure says 1")
    check(counts["home"] == 4, f"the home page shows {counts['home']}, the figure says 4")
    check(len(counts["terms"]) == 7, f"the rule has {len(counts['terms'])} terms, the figure says seven")
    check(len(counts["promises"]) == 6, f"the rule has {len(counts['promises'])} promise terms, the figure says six")
    check(counts["implementation"] == ["no model"], f"the implementation term is {counts['implementation']}")

    # rsvg-convert proves the file parses and renders to a real raster.
    png = Path("/tmp/figure-disclosure-check.png")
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
        f"all contained, counts match the repo ({counts['total']} hits, "
        f"{len(counts['terms'])} terms, {len(counts['promises'])} promises)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
