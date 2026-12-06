#!/usr/bin/env python3
"""Build-time font rasterizer (NOT part of the graded run).

Renders glyph bitmaps from the system DejaVu fonts (freely licensed,
Bitstream Vera-derived, freely redistributable) with Pillow and stores
them as compact JSON for main.py, which is pure stdlib and needs no
font files or Pillow at run time.
"""
import json, os
from PIL import Image, ImageDraw, ImageFont

CHARS = "".join(chr(c) for c in range(32, 127)) + "\u2013\u2014\u2018\u2019\u201c\u201d\u2022"
FACES = [
    ("serif_bold", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 46),
    ("sans_bold", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30),
    ("sans_bold", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20),
    ("sans_bold", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13),
    ("sans", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16),
    ("sans", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14),
    ("sans", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12),
]

def rasterize(font, ch):
    # Render glyph alone on a large canvas, crop to ink bbox.
    img = Image.new("L", (120, 120), 0)
    d = ImageDraw.Draw(img)
    d.text((10, 10), ch, fill=255, font=font)
    bbox = img.getbbox()
    if bbox is None:
        return {"w": 0, "h": 0, "rows": []}
    x0, y0, x1, y1 = bbox
    w, h = x1 - x0, y1 - y0
    # advance width from font metrics
    adv = font.getlength(ch)
    rows = []
    px = img.load()
    for y in range(y0, y1):
        bits = 0
        for x in range(x0, x1):
            bits = (bits << 1) | (1 if px[x, y] > 110 else 0)
        rows.append(format(bits, "0%dx" % ((w + 3) // 4)))
    return {"w": w, "h": h, "adv": int(round(adv)), "rows": rows, "dy": y0 - 10}

out = {}
for name, path, size in FACES:
    key = "%s_%d" % (name, size)
    font = ImageFont.truetype(path, size)
    out[key] = {ch: rasterize(font, ch) for ch in CHARS}
    # space: no ink, keep advance
    out[key][" "]["adv"] = int(round(font.getlength(" ")))
    print(key, "glyphs:", len(out[key]))

dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), "font.json")
with open(dest, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
print("wrote", dest, os.path.getsize(dest), "bytes")
