#!/usr/bin/env python3
"""AA contrast for the four-bindings figure's own colour pairs.

Same method as scripts/contrast-check.py: a pair that fails AA at body size is
a bug, not a taste call. The fills are the figure's own, read from the SVG.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SVG = ROOT / "content/posts/assets/2026-12-10-portability-is-a-property-of-the-binding/four-bindings.svg"

CANVAS = "e9edf0"
SURFACE = "fbfcfc"
STRIP = "f3f5f6"
INK = "0b1220"
DIM = "46515f"
MUTE = "5f6a76"
COBALT = "1b3cff"
ACID = "e4ff3d"


def lum(h):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = map(f, (r, g, b))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def cr(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


pairs = [
    ("label mute on surface", MUTE, SURFACE, 4.5),
    ("label mute on strip", MUTE, STRIP, 4.5),
    ("label cobalt on surface", COBALT, SURFACE, 4.5),
    ("label cobalt on strip", COBALT, STRIP, 4.5),
    ("metric ink on surface", INK, SURFACE, 4.5),
    ("metric ink on strip", INK, STRIP, 4.5),
    ("body dim on surface", DIM, SURFACE, 4.5),
    ("body dim on strip", DIM, STRIP, 4.5),
    ("body ink on surface", INK, SURFACE, 4.5),
    ("mono ink on surface", INK, SURFACE, 4.5),
    ("mono cobalt on surface", COBALT, SURFACE, 4.5),
    ("mono mute on surface", MUTE, SURFACE, 4.5),
    ("chip text ink on acid", INK, ACID, 4.5),
    ("chip text cobalt on surface", COBALT, SURFACE, 4.5),
    ("chip text light on ink", "f4f6f7", INK, 4.5),
]

bad = []
for label, fg, bg, need in pairs:
    ratio = cr(fg, bg)
    status = "PASS" if ratio >= need else "FAIL"
    if ratio < need:
        bad.append((label, ratio))
    print(f"{status} {label:32s} {fg} on {bg}  {ratio:.2f} (needs {need})")

# The figure must actually use these fills.
raw = SVG.read_text(encoding="utf-8")
for name, value in [("canvas", CANVAS), ("surface", SURFACE), ("strip", STRIP), ("acid", ACID), ("cobalt", COBALT), ("ink", INK)]:
    if f"#{value}" not in raw.lower():
        bad.append((f"figure does not use {name} #{value}", 0))
        print(f"FAIL figure does not use {name} #{value}")

if bad:
    print("\nCONTRAST CHECK FAILED", file=sys.stderr)
    sys.exit(1)
print("\ncontrast check: every pair in the figure passes AA at body size")
