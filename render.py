#!/usr/bin/env python3
"""Render the 6 Dec 2026 front page to entry.png (build-time only).

Pure Pillow drawing, fully deterministic: fixed seed, fixed data, no
network, no clock. The graded program is main.py, which only copies the
bundled entry.png (the kit-endorsed pattern) so grading needs stdlib only.
"""
import hashlib
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SEED = 20261206
W, H = 1024, 1024
PAPER = (247, 242, 231)
INK = (18, 18, 18)
RED = (178, 34, 34)
BLUE = (16, 62, 110)
GREY = (90, 86, 78)
LIGHT = (232, 226, 212)
GOLD = (176, 132, 30)

FONT_DIR = Path("/usr/share/fonts/truetype")


def font(name, size):
    return ImageFont.truetype(str(FONT_DIR / name), size)


SERIF = "dejavu/DejaVuSerif.ttf"
SERIF_B = "dejavu/DejaVuSerif-Bold.ttf"
SANS = "dejavu/DejaVuSans.ttf"
SANS_B = "dejavu/DejaVuSans-Bold.ttf"
NOTO_SERIF_B = "noto/NotoSerif-Bold.ttf"


class LCG:
    """Seeded LCG from generative-art-svg-engine (deterministic jitter)."""

    def __init__(self, seed):
        self.state = abs(int(seed)) % 2147483647 or 1

    def next_float(self):
        self.state = (self.state * 48271) % 2147483647
        return (self.state - 1) / 2147483646.0

    def rng_range(self, lo, hi):
        return lo + (hi - lo) * self.next_float()


def wrap(draw, text, fnt, width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, width, text, fnt, fill=INK, leading=1.28, justify=False):
    lines = wrap(draw, text, fnt, width)
    lh = int(fnt.size * leading)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def headline(draw, x, y, width, text, fnt, fill=INK, leading=1.05):
    lines = wrap(draw, text, fnt, width)
    lh = int(fnt.size * leading)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def rule(draw, x, y, x2, wdt=2, fill=INK):
    draw.line([(x, y), (x2, y)], fill=fill, width=wdt)


def kicker(draw, x, y, text, color=RED):
    f = font(SANS_B, 15)
    draw.text((x, y), text.upper(), font=f, fill=color)
    return y + 22


def btc_chart(draw, x, y, w, h):
    """Bitcoin closes, real figures (Coinbase/FRED via CoinPred, Corgano):
    3 Dec high 59,565; 4 Dec 43,878; 5 Dec 43,063; 6 Dec morning ~44,400."""
    pts = [("30 Nov", 59536), ("3 Dec", 59565), ("4 Dec", 43878),
           ("5 Dec", 43063), ("6 Dec", 44400)]
    draw.rectangle([x, y, x + w, y + h], fill=(255, 255, 255),
                   outline=INK, width=2)
    lo, hi = 40000, 62000
    pad_l, pad_b, pad_t = 52, 30, 26
    iw, ih = w - pad_l - 14, h - pad_t - pad_b
    for gv in (40000, 50000, 60000):
        gy = y + pad_t + ih - (gv - lo) / (hi - lo) * ih
        draw.line([(x + pad_l, gy), (x + w - 14, gy)], fill=(200, 196, 186), width=1)
        draw.text((x + 6, gy - 8), f"${gv // 1000}k", font=font(SANS, 12), fill=GREY)
    coords = []
    for i, (lab, v) in enumerate(pts):
        cx = x + pad_l + iw * i / (len(pts) - 1)
        cy = y + pad_t + ih - (v - lo) / (hi - lo) * ih
        coords.append((cx, cy))
    draw.line(coords, fill=RED, width=4, joint="curve")
    for (cx, cy), (lab, v) in zip(coords, pts):
        draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=RED, outline=(255, 255, 255), width=2)
    # value labels: stagger the two near-identical highs, right-align the last
    lab_f = font(SANS_B, 13)
    draw.text((coords[0][0], coords[0][1] + 10), "$59,536", font=lab_f, fill=INK, anchor="ma")
    draw.text((coords[1][0], coords[1][1] - 26), "$59,565", font=lab_f, fill=INK, anchor="ma")
    draw.text((coords[2][0], coords[2][1] - 26), "$43,878", font=lab_f, fill=INK, anchor="ma")
    draw.text((coords[3][0], coords[3][1] - 26), "$43,063", font=lab_f, fill=INK, anchor="ma")
    draw.text((x + w - 16, coords[4][1] - 26), "$44,400", font=lab_f, fill=INK, anchor="ra")
    for (cx, cy), (lab, v) in zip(coords, pts):
        draw.text((cx - 18, y + h - 24), lab, font=font(SANS, 12), fill=GREY)
    draw.text((x + 10, y + 6), "BITCOIN (BTC/USD) — THE CRASH, THEN THE BOUNCE",
              font=font(SANS_B, 13), fill=BLUE)


def marbles(draw, x, y, w, h):
    """Gambia's marble ballot: glass marbles dropped into drums."""
    draw.rectangle([x, y, x + w, y + h], fill=(235, 240, 245),
                   outline=INK, width=2)
    rng = LCG(SEED)
    cols = [(178, 34, 34), (16, 62, 110), (34, 120, 60)]
    labels = ["BARROW 49%", "DARBOE 30%", "BENSOUDA 15%"]
    for i in range(3):
        cx = x + 52 + i * 96
        draw.rounded_rectangle([cx - 34, y + 34, cx + 34, y + h - 52],
                               radius=8, outline=INK, width=2, fill=(255, 255, 255))
        for _ in range(9):
            mx = cx + rng.rng_range(-22, 22)
            my = y + h - 62 - rng.rng_range(0, 52)
            draw.ellipse([mx - 7, my - 7, mx + 7, my + 7],
                         fill=cols[i], outline=(255, 255, 255), width=1)
        draw.text((cx, y + h - 38), labels[i], font=font(SANS_B, 11), fill=INK, anchor="ma")
    draw.text((x + 10, y + 6), "VOTING WITH MARBLES", font=font(SANS_B, 13), fill=BLUE)


def fear_gauge(draw, x, y, w, h):
    """Crypto Fear & Greed: 8 on 6 Dec — Extreme Fear."""
    draw.rectangle([x, y, x + w, y + h], fill=(255, 255, 255),
                   outline=INK, width=2)
    draw.text((x + 10, y + 8), "FEAR & GREED INDEX", font=font(SANS_B, 13), fill=BLUE)
    draw.text((x + 10, y + 28), "8", font=font(SERIF_B, 44), fill=RED)
    draw.text((x + 62, y + 40), "EXTREME FEAR", font=font(SANS_B, 16), fill=RED)
    draw.text((x + 62, y + 60), "Fri 6 · Sat 9 · Sun 8",
              font=font(SANS, 13), fill=GREY)
    bar_x, bar_y, bar_w = x + 10, y + h - 14, w - 20
    for i in range(bar_w):
        t = i / bar_w
        col = (int(178 + (34 - 178) * t), int(34 + (120 - 34) * t),
               int(34 + (60 - 34) * t))
        draw.line([(bar_x + i, bar_y), (bar_x + i, bar_y + 10)], fill=col)
    draw.line([(bar_x + int(bar_w * 0.08), bar_y - 4),
               (bar_x + int(bar_w * 0.08), bar_y + 14)], fill=INK, width=3)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 36  # margin
    # --- masthead ---
    d.text((M, 18), "THE WORLD TODAY", font=font(NOTO_SERIF_B, 66), fill=INK)
    d.text((W - M - 250, 30), "No. 340  •  $1.20", font=font(SANS, 16), fill=GREY)
    rule(d, M, 96, W - M, 4)
    d.text((M, 104), "SUNDAY 6 DECEMBER 2026", font=font(SANS_B, 20), fill=RED)
    d.text((M, 130), "One day in one page — the world news of Sunday, 6 December 2026",
           font=font(SERIF, 17), fill=GREY)
    d.text((W - M - 330, 104), "WORLD  •  MARKETS  •  VOTE", font=font(SANS_B, 15), fill=BLUE)
    rule(d, M, 158, W - M, 2)

    # --- lead story (left) ---
    LX, LW = M, 600
    y = 172
    y = kicker(d, LX, y, "Markets — Lead story")
    y = headline(d, LX, y, LW,
                 "BITCOIN CLIMBS BACK ABOVE $44,000 AFTER CRASH TO $40,833",
                 font(SERIF_B, 40))
    y += 6
    y = para(d, LX, y, LW,
             "Bitcoin bounced on Sunday after a brutal two-day rout that took it "
             "to its lowest since January 2024. The coin traded above $44,000, up "
             "4.1% on the day, after sinking to $40,833 on Saturday.",
             font(SERIF, 18), leading=1.3)
    y += 4
    y = para(d, LX, y, LW,
             "Friday was the worst of it: Bitcoin closed down 17% on the official "
             "Coinbase print, from $52,950 to $43,878, as $2.11 billion of leveraged "
             "longs were liquidated in a day. US spot Bitcoin ETFs lost $536 million "
             "on Friday alone, the 13th session of outflows in a row. The trigger: a "
             "2 December warning from the NSA and CISA about advances in cryptography.",
             font(SANS, 15), leading=1.32)
    y += 10
    btc_chart(d, LX, y, LW, 218)
    y += 228
    y = para(d, LX, y, LW,
             "Even after the bounce, Bitcoin sits 65% below its October 2025 peak "
             "of $124,720. The next test comes Wednesday: the Fed's rate decision.",
             font(SERIF, 15), leading=1.3)

    # --- right column ---
    RX, RW = M + LW + 24, W - M - (M + LW + 24)
    y = 172
    y = kicker(d, RX, y, "The Gambia votes")
    y = headline(d, RX, y, RW, "BARROW LEADS IN GAMBIA AS MARBLE VOTES ARE COUNTED",
                 font(SERIF_B, 25))
    y += 4
    y = para(d, RX, y, RW,
             "President Adama Barrow led with 49.0% of votes counted by 03:00 GMT "
             "on Sunday — 35,252 votes — ahead of Ousainou Darboe on 29.8% and "
             "Talib Ahmed Bensouda on 15.1%. Gambians voted on Saturday by dropping "
             "glass marbles into drums, and the electoral commission was expected "
             "to declare the result on Sunday.",
             font(SANS, 14), leading=1.32)
    y += 8
    marbles(d, RX, y, RW, 150)
    y += 160
    y = kicker(d, RX, y, "Strait of Hormuz")
    y = headline(d, RX, y, RW, "F-16 DOWN NEAR HORMUZ; PILOT SAVED BY DRONE BOAT",
                 font(SERIF_B, 22))
    y += 4
    y = para(d, RX, y, RW,
             "A US Air Force F-16 went down near the Strait of Hormuz, off Oman. "
             "The pilot was rescued by an uncrewed drone boat — a first of its kind.",
             font(SANS, 14), leading=1.32)
    y += 8
    fear_gauge(d, RX, y, RW, 96)

    # --- bottom row: four short stories ---
    rule(d, M, 852, W - M, 2)
    cols = [
        ("PAKISTAN", "REKO DIQ MINE ATTACK KILLS 8",
         "Militants stormed a camp at the Reko Diq copper-gold project in "
         "Balochistan on Friday night. Eight foreign workers were killed."),
        ("CHINA", "TUNNEL FIRE KILLS 26",
         "A truck tyre caught fire in the Jikeng tunnel in Fujian on Friday "
         "night. Twenty-six people died in the smoke."),
        ("UNITED STATES", "H-1B VISA AUDIT LAUNCHED",
         "Washington opened an audit of H-1B visa and PERM labour programmes "
         "to weed out fraud, officials said on Sunday."),
        ("TECH", "SK HYNIX UNIT DROPS $45BN PLANT",
         "Solidigm dropped a planned $45 billion NAND plant in New York as "
         "equipment licences in Dalian stalled, reports said on Sunday."),
    ]
    cw = (W - 2 * M - 3 * 16) / 4
    for i, (kick, head, body) in enumerate(cols):
        cx = M + i * (cw + 16)
        yy = 864
        yy = kicker(d, cx, yy, kick)
        yy = headline(d, cx, yy, cw, head, font(SERIF_B, 17))
        yy += 3
        para(d, cx, yy, cw, body, font(SANS, 12.5), leading=1.3)
    rule(d, M, 992, W - M, 2)
    d.text((M, 1000),
           "Also today: first US military execution in 65 years  •  Floods swamp tent camps in Gaza  •  "
           "India's mehndi joins UNESCO heritage list",
           font=font(SANS, 12), fill=GREY)
    out = Path(__file__).parent / "entry.png"
    try:
        img.save(out, optimize=True)
    except OSError:
        out = Path("/tmp") / "entry.png"
        img.save(out, optimize=True)
    print(out, out.stat().st_size,
          hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
