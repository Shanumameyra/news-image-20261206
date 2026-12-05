#!/usr/bin/env python3
"""Today's News in One Image - Sunday 6 December 2026.

Pure-stdlib program (zlib/struct/json only). Draws a one-page
newspaper front page into /output/entry.png (1024x1024, <=1 MiB).

All text is rendered from bitmap glyphs embedded in font.json, which
was rasterised at build time from the system DejaVu fonts (freely
licensed) - no font files, no Pillow and no network are needed at run
time. Every illustration is drawn from code (shapes, lines, polygons);
no photos or copied artwork are used. Fully deterministic: no time,
no randomness, no network.
"""
import json
import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

PAPER = (247, 242, 230)
CARD = (255, 253, 244)
INK = (26, 26, 26)
GREY = (107, 103, 92)
RED = (168, 35, 28)
BLUE = (32, 80, 122)
GOLD = (176, 132, 26)
LIGHT_LINE = (201, 194, 175)

# ---------------------------------------------------------------- font
with open(os.path.join(HERE, "font.json"), encoding="utf-8") as fh:
    FONT = json.load(fh)


def text_width(s, face):
    g = FONT[face]
    w = 0
    for ch in s:
        gl = g.get(ch) or g["?"]
        w += gl["adv"]
    return w


def draw_text(px, x, y, s, face, color, scale=1):
    """Draw s with its top at y (ascender top). Returns width used."""
    g = FONT[face]
    cx = x
    r, gg, b = color
    for ch in s:
        gl = g.get(ch) or g["?"]
        w, h = gl["w"], gl["h"]
        dy = gl.get("dy", 0)
        rows = gl["rows"]
        for ri, hx in enumerate(rows):
            bits = int(hx, 16) if hx else 0
            yy0 = y + dy + ri
            for col in range(w):
                if bits & (1 << (w - 1 - col)):
                    _fill(px, cx + col * scale, yy0 * scale,
                          scale, scale, r, gg, b)
        cx += gl["adv"] * scale
    return cx - x


def wrap_text(s, face, max_w, scale=1):
    """Greedy word wrap; returns list of lines."""
    lines, cur = [], ""
    for word in s.split(" "):
        trial = word if not cur else cur + " " + word
        if text_width(trial, face) * scale <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(px, x, y, s, face, color, max_w, line_h, scale=1):
    for ln in wrap_text(s, face, max_w, scale):
        draw_text(px, x, y, ln, face, color, scale)
        y += line_h
    return y


# ---------------------------------------------------------------- canvas
def new_canvas():
    return bytearray(bytes(PAPER) * (W * H))


def _fill(px, x, y, w, h, r, g, b):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes([r, g, b]) * (x1 - x0)
    for yy in range(y0, y1):
        o = (yy * W + x0) * 3
        px[o:o + len(row)] = row


def rect(px, x, y, w, h, color):
    _fill(px, x, y, w, h, color[0], color[1], color[2])


def rect_outline(px, x, y, w, h, color, t=1):
    rect(px, x, y, w, t, color)
    rect(px, x, y + h - t, w, t, color)
    rect(px, x, y, t, h, color)
    rect(px, x + w - t, y, t, h, color)


def set_px(px, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        o = (y * W + x) * 3
        px[o], px[o + 1], px[o + 2] = color


def line(px, x0, y0, x1, y1, color, t=1):
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        for a in range(t):
            for b_ in range(t):
                set_px(px, x0 + a, y0 + b_, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy


def circle(px, cx, cy, r, color, fill=True):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d = (xx - cx) ** 2 + (yy - cy) ** 2
            if fill:
                if d <= r * r:
                    set_px(px, xx, yy, color)
            else:
                if abs(d - r * r) <= r * 2:
                    set_px(px, xx, yy, color)


def poly(px, pts, color):
    """Scanline polygon fill."""
    if len(pts) < 3:
        return
    ys = [p[1] for p in pts]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(max(0, int(xs[i])), min(W, int(xs[i + 1]) + 1)):
                set_px(px, x, y, color)


# ---------------------------------------------------------------- icons
def icon_mine(px, x, y, s):
    rect(px, x, y + 26 * s // 10, 64 * s // 10, 14 * s // 10, (122, 90, 60))
    poly(px, [(x, y + 30 * s // 10), (x + 22 * s // 10, y + 2 * s // 10),
              (x + 44 * s // 10, y + 30 * s // 10)], (150, 116, 78))
    rect(px, x + 24 * s // 10, y + 28 * s // 10, 16 * s // 10, 12 * s // 10, (40, 30, 20))
    line(px, x + 50 * s // 10, y + 6 * s // 10, x + 60 * s // 10, y + 20 * s // 10, INK, 2)
    line(px, x + 60 * s // 10, y + 6 * s // 10, x + 50 * s // 10, y + 20 * s // 10, INK, 2)


def icon_jet(px, x, y, s):
    # side view: fuselage, nose, wing, tail fin, two cloud streaks
    line(px, x + 4 * s // 10, y + 22 * s // 10, x + 56 * s // 10, y + 16 * s // 10, (70, 90, 110), 3)
    poly(px, [(x + 52 * s // 10, y + 13 * s // 10), (x + 62 * s // 10, y + 18 * s // 10),
              (x + 52 * s // 10, y + 20 * s // 10)], (70, 90, 110))
    poly(px, [(x + 26 * s // 10, y + 20 * s // 10), (x + 34 * s // 10, y + 36 * s // 10),
              (x + 40 * s // 10, y + 19 * s // 10)], (70, 90, 110))
    poly(px, [(x + 8 * s // 10, y + 21 * s // 10), (x + 12 * s // 10, y + 8 * s // 10),
              (x + 16 * s // 10, y + 20 * s // 10)], (70, 90, 110))
    line(px, x, y + 6 * s // 10, x + 18 * s // 10, y + 6 * s // 10, GREY, 1)
    line(px, x + 6 * s // 10, y + 32 * s // 10, x + 26 * s // 10, y + 32 * s // 10, GREY, 1)


def icon_missile(px, x, y, s):
    for i, h in enumerate((26, 34, 22)):
        rect(px, x + 4 * s // 10 + i * 18 * s // 10, y + 38 * s // 10 - h * s // 10,
             10 * s // 10, h * s // 10, (60, 60, 66))
    line(px, x + 6 * s // 10, y + 4 * s // 10, x + 52 * s // 10, y + 30 * s // 10, RED, 2)
    circle(px, x + 54 * s // 10, y + 32 * s // 10, 4 * s // 10, (232, 120, 40))
    circle(px, x + 54 * s // 10, y + 32 * s // 10, 2 * s // 10, (255, 200, 60))


def icon_storm(px, x, y, s):
    circle(px, x + 18 * s // 10, y + 12 * s // 10, 9 * s // 10, (90, 100, 115))
    circle(px, x + 30 * s // 10, y + 9 * s // 10, 11 * s // 10, (70, 80, 95))
    circle(px, x + 42 * s // 10, y + 13 * s // 10, 9 * s // 10, (90, 100, 115))
    rect(px, x + 10 * s // 10, y + 16 * s // 10, 44 * s // 10, 6 * s // 10, (70, 80, 95))
    for i in range(4):
        line(px, x + 14 * s // 10 + i * 12 * s // 10, y + 24 * s // 10,
             x + 11 * s // 10 + i * 12 * s // 10, y + 32 * s // 10, BLUE, 2)
    poly(px, [(x + 8 * s // 10, y + 38 * s // 10), (x + 20 * s // 10, y + 28 * s // 10),
              (x + 32 * s // 10, y + 38 * s // 10)], (176, 132, 80))
    poly(px, [(x + 34 * s // 10, y + 38 * s // 10), (x + 46 * s // 10, y + 28 * s // 10),
              (x + 58 * s // 10, y + 38 * s // 10)], (150, 112, 66))


def icon_tunnel(px, x, y, s):
    rect(px, x, y + 6 * s // 10, 64 * s // 10, 34 * s // 10, (52, 52, 56))
    poly(px, [(x + 18 * s // 10, y + 40 * s // 10), (x + 32 * s // 10, y + 12 * s // 10),
              (x + 46 * s // 10, y + 40 * s // 10)], (30, 30, 34))
    poly(px, [(x + 26 * s // 10, y + 36 * s // 10), (x + 32 * s // 10, y + 18 * s // 10),
              (x + 38 * s // 10, y + 36 * s // 10)], (232, 110, 30))
    poly(px, [(x + 29 * s // 10, y + 36 * s // 10), (x + 32 * s // 10, y + 26 * s // 10),
              (x + 35 * s // 10, y + 36 * s // 10)], (255, 190, 60))
    line(px, x + 4 * s // 10, y + 2 * s // 10, x + 60 * s // 10, y + 2 * s // 10, GREY, 1)


def icon_gavel(px, x, y, s):
    line(px, x + 14 * s // 10, y + 26 * s // 10, x + 46 * s // 10, y + 8 * s // 10, (120, 84, 44), 3)
    rect(px, x + 40 * s // 10, y + 2 * s // 10, 20 * s // 10, 10 * s // 10, (96, 64, 32))
    rect(px, x + 8 * s // 10, y + 32 * s // 10, 34 * s // 10, 6 * s // 10, (150, 112, 66))
    rect(px, x + 14 * s // 10, y + 38 * s // 10, 22 * s // 10, 3 * s // 10, (120, 84, 44))


def icon_g20(px, x, y, s):
    cols = [(168, 35, 28), (32, 80, 122), (176, 132, 26), (60, 120, 70),
            (110, 70, 130), (200, 90, 40)]
    for i, c in enumerate(cols):
        ang = 3.14159 * 2 * i / 6
        cx = x + 32 * s // 10 + int(20 * s // 10 * 0.9 * __import__("math").cos(ang))
        cy = y + 18 * s // 10 + int(12 * s // 10 * 0.9 * __import__("math").sin(ang))
        circle(px, cx, cy, 4 * s // 10, c)
    rect(px, x + 22 * s // 10, y + 32 * s // 10, 20 * s // 10, 7 * s // 10, (90, 70, 50))


def icon_chip(px, x, y, s):
    rect(px, x + 16 * s // 10, y + 8 * s // 10, 32 * s // 10, 26 * s // 10, (28, 90, 60))
    rect(px, x + 22 * s // 10, y + 14 * s // 10, 20 * s // 10, 14 * s // 10, (16, 60, 40))
    for i in range(4):
        line(px, x + 20 * s // 10 + i * 8 * s // 10, y + 2 * s // 10,
             x + 20 * s // 10 + i * 8 * s // 10, y + 8 * s // 10, INK, 2)
        line(px, x + 20 * s // 10 + i * 8 * s // 10, y + 34 * s // 10,
             x + 20 * s // 10 + i * 8 * s // 10, y + 40 * s // 10, INK, 2)
    draw_text(px, x + 22 * s // 10, y + 15 * s // 10, "10-Q", "sans_12", (255, 255, 255))


def icon_ballot(px, x, y, s):
    rect(px, x + 12 * s // 10, y + 18 * s // 10, 40 * s // 10, 20 * s // 10, (70, 90, 130))
    rect(px, x + 24 * s // 10, y + 14 * s // 10, 16 * s // 10, 4 * s // 10, (30, 40, 60))
    rect(px, x + 24 * s // 10, y + 2 * s // 10, 14 * s // 10, 14 * s // 10, (255, 255, 255))
    line(px, x + 26 * s // 10, y + 9 * s // 10, x + 29 * s // 10, y + 13 * s // 10, (40, 140, 70), 2)
    line(px, x + 29 * s // 10, y + 13 * s // 10, x + 36 * s // 10, y + 4 * s // 10, (40, 140, 70), 2)


ICONS = {"mine": icon_mine, "jet": icon_jet, "missile": icon_missile,
         "storm": icon_storm, "tunnel": icon_tunnel, "gavel": icon_gavel,
         "g20": icon_g20, "chip": icon_chip, "ballot": icon_ballot}

# ---------------------------------------------------------------- stories
LEAD = {
    "kicker": "LEAD STORY  •  MARKETS",
    "headline": "Bitcoin crashes below $42,000 in a day of panic selling",
    "body": ("Bitcoin plunged below $42,000, touching about $41,700 before "
             "recovering to near $44,600 \u2014 a fall of 16.5% in 24 hours. "
             "Liquidations topped $3.79 billion, and the Fear & Greed Index "
             "sank to 8, deep in \u201cextreme fear\u201d."),
    "source": "Source: CoinDesk  •  6 December 2026",
}

CARDS = [
    {"tag": "PAKISTAN", "icon": "mine",
     "headline": "Militants seize Reko Diq copper mine",
     "body": ("Gunmen seized the Reko Diq mine, taking ~30 hostage, including "
              "two Australians. Five killed, 14 wounded."),
     "source": "Sources: BBC, DFAT  •  6 December 2026"},
    {"tag": "THE GULF", "icon": "jet",
     "headline": "US F-16 crashes near Strait of Hormuz",
     "body": ("A US F-16 crashed near the Strait of Hormuz. An uncrewed boat "
              "rescued the pilot, US Central Command said."),
     "source": "Source: US CENTCOM  •  6 December 2026"},
    {"tag": "MIDDLE EAST", "icon": "missile",
     "headline": "Houthi missiles and drones hit Riyadh",
     "body": ("Houthi missiles and drones hit Riyadh \u2014 an office tower and "
              "a Red Sea port \u2014 in attacks spanning 5\u20136 December."),
     "source": "Source: Wire reports  •  6 December 2026"},
    {"tag": "GAZA", "icon": "storm",
     "headline": "Winter storm floods 20,000 refugee tents",
     "body": ("A winter storm flooded about 20,000 tents sheltering displaced "
              "families across Gaza, aid groups said."),
     "source": "Source: Aid agencies  •  6 December 2026"},
    {"tag": "CHINA", "icon": "tunnel",
     "headline": "Truck fire in Fujian tunnel kills 26",
     "body": ("A truck caught fire inside a highway tunnel in Fujian, killing "
              "26 people, Chinese state media reported."),
     "source": "Source: China media  •  6 December 2026"},
    {"tag": "UNITED STATES", "icon": "gavel",
     "headline": "John Bolton jailed for six months",
     "body": ("Former national security adviser John Bolton was jailed for "
              "six months over classified records."),
     "source": "Source: US court ruling  •  6 December 2026"},
    {"tag": "G20  •  BACKGROUND", "icon": "g20",
     "headline": "Putin likely to skip G20 in Florida",
     "body": ("Trump said Putin will probably skip the G20 in Florida on "
              "14\u201315 December; Lavrov will go instead."),
     "source": "Source: Trump remarks  •  4 December 2026"},
    {"tag": "MARKETS", "icon": "chip",
     "headline": "Nvidia delays filing, flags control weakness",
     "body": ("Nvidia delayed its quarterly 10-Q filing and disclosed a "
              "material weakness in its financial controls."),
     "source": "Source: Nvidia filing  •  6 December 2026"},
    {"tag": "AFRICA", "icon": "ballot",
     "headline": "Gambia votes as Barrow seeks third term",
     "body": ("Gambians voted in a presidential election, with President "
              "Adama Barrow seeking a third term in office."),
     "source": "Source: Election reports  •  6 December 2026"},
]

# ---------------------------------------------------------------- chart
def draw_chart(px, x, y, w, h):
    rect(px, x, y, w, h, (255, 255, 255))
    rect_outline(px, x, y, w, h, LIGHT_LINE)
    # price scale $40k..$54k; plot area leaves room for title and footer
    lo, hi = 40000.0, 54000.0
    top, bot = y + 36, y + h - 34

    def py(p):
        return bot - int((p - lo) / (hi - lo) * (bot - top))

    draw_text(px, x + 12, y + 8, "BITCOIN  •  24 HOURS", "sans_bold_13", INK)
    for p in (40000, 45000, 50000):
        yy = py(p)
        line(px, x + 8, yy, x + w - 8, yy, (232, 228, 216), 1)
    pts = [(0.00, 53000), (0.12, 52400), (0.25, 49800), (0.38, 47200),
           (0.50, 44100), (0.60, 41700), (0.70, 42800), (0.82, 43900),
           (0.92, 44600), (1.00, 44400)]
    poly_pts = [(x + 8 + int(f * (w - 16)), py(p)) for f, p in pts]
    base = [(x + 8 + int(f * (w - 16)), bot) for f, p in pts]
    poly(px, poly_pts + list(reversed(base)), (248, 220, 215))
    for i in range(len(poly_pts) - 1):
        line(px, poly_pts[i][0], poly_pts[i][1],
             poly_pts[i + 1][0], poly_pts[i + 1][1], RED, 3)
    lx, ly = poly_pts[5]
    circle(px, lx, ly, 5, RED)
    draw_text(px, lx - 122, ly - 7, "$41,700 low", "sans_bold_13", RED)
    ex, ey = poly_pts[-1]
    circle(px, ex, ey, 4, BLUE)
    draw_text(px, ex - 82, ey - 22, "$44,600", "sans_bold_13", BLUE)
    # price labels last, on white backdrops so the pink fill never hides them
    for p in (40000, 45000, 50000):
        yy = py(p)
        lab = "$%dk" % (p // 1000)
        rect(px, x + 10, yy - 13, text_width(lab, "sans_12") + 6, 15,
             (255, 255, 255))
        draw_text(px, x + 13, yy - 12, lab, "sans_12", GREY)
    draw_text(px, x + 12, y + h - 24,
              "Liquidations $3.79bn  •  Fear & Greed 8 \u2014 Extreme Fear",
              "sans_12", GREY)


# ---------------------------------------------------------------- page
def render():
    px = new_canvas()
    rect_outline(px, 14, 14, W - 28, H - 28, INK, 2)
    rect_outline(px, 20, 20, W - 40, H - 40, INK, 1)

    # masthead
    y = 34
    draw_text(px, (W - text_width("SUNDAY EDITION  •  WORLD NEWS IN ONE PAGE",
                                  "sans_bold_13")) // 2, y,
              "SUNDAY EDITION  •  WORLD NEWS IN ONE PAGE", "sans_bold_13", GREY)
    y = 56
    title = "THE WORLD TODAY"
    draw_text(px, (W - text_width(title, "serif_bold_46")) // 2, y,
              title, "serif_bold_46", INK)
    y = 112
    line(px, 40, y, W - 40, y, RED, 3)
    y = 120
    d = "SUNDAY, 6 DECEMBER 2026"
    draw_text(px, (W - text_width(d, "sans_bold_20")) // 2, y, d, "sans_bold_20", INK)
    line(px, 40, 150, W - 40, 150, INK, 2)

    # ---- lead story
    lx, ly, lw, lh = 40, 162, W - 80, 240
    rect(px, lx, ly, lw, lh, CARD)
    rect_outline(px, lx, ly, lw, lh, INK, 2)
    rect(px, lx, ly, lw, 4, RED)
    tx = lx + 20
    ty = ly + 16
    draw_text(px, tx, ty, LEAD["kicker"], "sans_bold_13", RED)
    ty += 24
    ty = draw_para(px, tx, ty, LEAD["headline"], "sans_bold_30", INK, 540, 38)
    ty += 8
    ty = draw_para(px, tx, ty, LEAD["body"], "sans_16", INK, 540, 22)
    ty += 10
    draw_text(px, tx, ty, LEAD["source"], "sans_bold_13", BLUE)
    draw_chart(px, lx + 580, ly + 16, 344, 208)

    # ---- grid of cards
    gx, gy = 40, 418
    cw, ch, gap = 304, 178, 16
    for i, c in enumerate(CARDS):
        cx = gx + (i % 3) * (cw + gap)
        cy = gy + (i // 3) * (ch + 12)
        rect(px, cx, cy, cw, ch, CARD)
        rect_outline(px, cx, cy, cw, ch, LIGHT_LINE)
        rect(px, cx, cy, cw, 3, BLUE if i % 2 == 0 else GOLD)
        pad = 12
        draw_text(px, cx + pad, cy + 12, c["tag"], "sans_bold_13",
                  RED if "BACKGROUND" in c["tag"] else INK)
        ICONS[c["icon"]](px, cx + cw - 76, cy + 6, 10)
        hy = cy + 52
        hy = draw_para(px, cx + pad, hy, c["headline"], "sans_bold_20",
                       INK, cw - pad * 2, 24)
        hy += 4
        hy = draw_para(px, cx + pad, hy, c["body"], "sans_14", INK,
                       cw - pad * 2, 17)
        draw_text(px, cx + pad, cy + ch - 20, c["source"], "sans_12", BLUE)

    # footer
    fy = 980
    line(px, 40, fy, W - 40, fy, INK, 1)
    foot = ("All stories reported for Sunday 6 December 2026 (UTC).  "
            "The G20 item is labelled background, dated 4 December 2026.")
    draw_text(px, (W - text_width(foot, "sans_12")) // 2, fy + 8, foot,
              "sans_12", GREY)
    return px


# ---------------------------------------------------------------- png
def encode_png(px):
    raw = bytearray()
    prev = bytearray(W * 3)
    for y in range(H):
        row = px[y * W * 3:(y + 1) * W * 3]
        sub = bytearray(W * 3)
        for i in range(W * 3):
            left = row[i - 3] if i >= 3 else 0
            sub[i] = (row[i] - left) & 0xFF
        raw.append(1)
        raw.extend(sub)
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def main():
    px = render()
    data = encode_png(px)
    outdir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)
    import hashlib
    print("wrote %s %d bytes sha256=%s" % (
        path, len(data), hashlib.sha256(data).hexdigest()))
    print("dimensions %dx%d" % (W, H))
    return 0


if __name__ == "__main__":
    sys.exit(main())
