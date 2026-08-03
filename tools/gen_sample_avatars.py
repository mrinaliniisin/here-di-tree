#!/usr/bin/env python3
"""Generate the committed placeholder avatars for the demo/sample family trees.

These are ORIGINAL initials-on-a-disc images — not photos of the real characters —
so they are safe to commit (unlike sample-photos/, which holds copyrighted stills
and stays gitignored). One PNG per person: sample-avatars/<sample>/<id>.png.

The app (index.html) draws the same style at runtime as a fallback; when served it
swaps in these committed files, and a real sample-photos/<id>.jpg still wins if present.

Run from the repo root:  python3 tools/gen_sample_avatars.py
Requires Pillow:         python3 -m pip install --user Pillow
"""
import os, re, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, "index.html")
OUT = os.path.join(ROOT, "sample-avatars")
SIZE = 140

# Per-tree palette (background, text) — keep in sync with SAMPLE_AV in index.html.
PALETTE = {
    "friends":   ("#C0553B", "#FFF3EC"),  # warm rust
    "outlander": ("#2E6E6A", "#EAF6F4"),  # highland teal
    "got":       ("#3B4A5A", "#EAF0F6"),  # slate
    "tata":      ("#6A4E9C", "#F1EBFA"),  # violet
    "simpsons":  ("#FED90F", "#5A3D00"),  # classic yellow / brown
}
DEFAULT = ("#8A8378", "#FFFFFF")

FONT_CANDIDATES = [
    "/System/Library/Fonts/Helvetica.ttc",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/Library/Fonts/Arial.ttf",
    "DejaVuSans-Bold.ttf",
]


def load_font(px):
    for path in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(path, px)
        except Exception:
            continue
    return ImageFont.load_default()


def initials(given, sur):
    g, s = (given or "").strip(), (sur or "").strip()
    if g and s:
        return (g[0] + s[0]).upper()
    if g:
        return g[:2].upper()
    return "?"


def parse_samples(src):
    """Return {sample_key: [(id, given, surname), ...]} by reading the SAMPLES literal.

    People entries are 4-quoted-string tuples; union entries aren't (they use null and
    a nested array), so a 4-string match inside each sample block yields people only.
    """
    start = src.index("const SAMPLES = {")
    # brace-match to find the end of the object literal
    i = src.index("{", start)
    depth, s, q = 0, i, None
    while i < len(src):
        c, p = src[i], src[i - 1]
        if q:
            if c == q and p != "\\":
                q = None
        elif c in "\"'`":
            q = c
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                i += 1
                break
        i += 1
    block = src[s:i]
    # split into per-sample regions at top-level "  key: {"
    keys = [(m.group(1), m.start()) for m in re.finditer(r"\n  (\w+):\s*\{", block)]
    person = re.compile(r'\[\s*"([^"]+)"\s*,\s*"([^"]*)"\s*,\s*"([^"]*)"\s*,\s*"[^"]*"\s*\]')
    out = {}
    for idx, (key, pos) in enumerate(keys):
        end = keys[idx + 1][1] if idx + 1 < len(keys) else len(block)
        region = block[pos:end]
        # people come before unions; cut at the unions array to be safe
        u = region.find("unions:")
        if u != -1:
            region = region[:u]
        out[key] = [(m.group(1), m.group(2), m.group(3)) for m in person.finditer(region)]
    return out


def draw_avatar(text, bg, fg, path):
    img = Image.new("RGB", (SIZE, SIZE), bg)
    d = ImageDraw.Draw(img)
    font = load_font(58 if len(text) >= 2 else 66)
    l, t, r, b = d.textbbox((0, 0), text, font=font)
    d.text(((SIZE - (r - l)) / 2 - l, (SIZE - (b - t)) / 2 - t), text, font=font, fill=fg)
    img.save(path, "PNG")


def main():
    src = open(INDEX, encoding="utf-8").read()
    samples = parse_samples(src)
    total = 0
    for key, people in samples.items():
        bg, fg = PALETTE.get(key, DEFAULT)
        d = os.path.join(OUT, key)
        os.makedirs(d, exist_ok=True)
        for pid, given, sur in people:
            draw_avatar(initials(given, sur), bg, fg, os.path.join(d, pid + ".png"))
            total += 1
        print(f"  {key}: {len(people)} avatars -> sample-avatars/{key}/")
    print(f"Generated {total} avatars.")


if __name__ == "__main__":
    main()
