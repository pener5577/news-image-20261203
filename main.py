#!/usr/bin/env python3
"""
THE WORLD IN ONE IMAGE - Thursday 3 December 2026.

Entry program for the make.fun bounty "Sum up 3 December's world news
in one image" (make.fun/bounty/news-image-20261203).

Deterministic, no network: renders a 1024x1024 newspaper-style PNG
with Pillow and writes it to entry.png next to this script (and to
/output/entry.png when that directory exists). Running it twice
produces identical bytes.

Stories (all reported on 3 Dec 2026; see README.md for sources):
  LEAD  Ukraine - Kyiv shopping-centre strike, German embassy damaged
  1     Hormuz  - tanker hits sea mine, IRGC says (Reuters)
  2     Nepal   - 3,915 flood missing declared dead (AP/BBC)
  3     Climate - WMO: strongest El Nino on record (WMO/BBC)
  4     Israel  - Eisenkot coalition back on track (Reuters)
  5     Nvidia  - Huang grilled over China in Washington (AP/CNBC)
  6     Riyadh  - Houthi missile debris hits tower, 4 hurt (Al Jazeera)
  Ticker: Nobel committee chief ousted; billionaires pass 3,000 / ~$20tn;
          Denmark-France nuclear-deterrence declaration.
"""

import os
from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- fonts
# Fonts are bundled next to this script so the program runs identically in
# any environment; fall back to the system Noto fonts when the bundle is absent.
_FONT_DIR = os.path.dirname(os.path.abspath(__file__))
_SYS_DIR = "/usr/share/fonts/truetype/noto"


def _font_path(name):
    local = os.path.join(_FONT_DIR, name)
    return local if os.path.isfile(local) else os.path.join(_SYS_DIR, name)


SERIF_BLACK = _font_path("NotoSerif-Black.ttf")
SERIF_BOLD = _font_path("NotoSerif-Bold.ttf")
SERIF = _font_path("NotoSerif-Regular.ttf")
SANS_BOLD = _font_path("NotoSans-Bold.ttf")
SANS_SEMI = _font_path("NotoSans-SemiBold.ttf")
SANS = _font_path("NotoSans-Regular.ttf")


def F(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- palette
PAPER = (247, 242, 231)
INK = (26, 23, 19)
GRAY = (96, 90, 80)
CARD = (253, 251, 245)
LEAD_BG = (250, 233, 224)
RED = (172, 44, 34)
GOLD = (198, 148, 42)
DARK = (30, 27, 23)


def wrap(draw, text, font, max_w):
    """Greedy word wrap; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_font(draw, text, path, start, max_w, minimum=9):
    """Largest font size <= start whose single line fits max_w."""
    size = start
    while size > minimum:
        f = F(path, size)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 2
    return F(path, minimum)


# ---------------------------------------------------------------- icons
def icon_ship(d, x, y, s, c):
    # tanker hull + bridge + waves
    d.polygon([(x, y + 0.52 * s), (x + s, y + 0.52 * s),
               (x + 0.86 * s, y + 0.72 * s), (x + 0.12 * s, y + 0.72 * s)], fill=c)
    d.rectangle([x + 0.58 * s, y + 0.30 * s, x + 0.80 * s, y + 0.52 * s], fill=c)
    d.rectangle([x + 0.16 * s, y + 0.40 * s, x + 0.34 * s, y + 0.52 * s], fill=c)
    for i in range(3):
        yy = y + (0.82 + 0.09 * i) * s
        d.arc([x + 0.05 * s, yy - 0.07 * s, x + 0.45 * s, yy + 0.07 * s], 0, 180, fill=c, width=3)
        d.arc([x + 0.55 * s, yy - 0.07 * s, x + 0.95 * s, yy + 0.07 * s], 0, 180, fill=c, width=3)


def icon_mountain(d, x, y, s, c):
    d.polygon([(x + 0.05 * s, y + 0.78 * s), (x + 0.38 * s, y + 0.22 * s),
               (x + 0.62 * s, y + 0.78 * s)], outline=c, width=4)
    d.polygon([(x + 0.42 * s, y + 0.78 * s), (x + 0.68 * s, y + 0.38 * s),
               (x + 0.95 * s, y + 0.78 * s)], outline=c, width=4)
    d.polygon([(x + 0.315 * s, y + 0.36 * s), (x + 0.38 * s, y + 0.22 * s),
               (x + 0.445 * s, y + 0.36 * s), (x + 0.405 * s, y + 0.30 * s),
               (x + 0.36 * s, y + 0.40 * s)], fill=c)
    for i in range(2):
        yy = y + (0.86 + 0.08 * i) * s
        d.arc([x + 0.08 * s, yy - 0.06 * s, x + 0.48 * s, yy + 0.06 * s], 0, 180, fill=c, width=3)
        d.arc([x + 0.52 * s, yy - 0.06 * s, x + 0.92 * s, yy + 0.06 * s], 0, 180, fill=c, width=3)


def icon_sun_thermo(d, x, y, s, c):
    cx, cy, r = x + 0.36 * s, y + 0.36 * s, 0.20 * s
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=c, width=4)
    for a in range(0, 360, 45):
        import math
        x1 = cx + (r + 0.05 * s) * math.cos(math.radians(a))
        y1 = cy + (r + 0.05 * s) * math.sin(math.radians(a))
        x2 = cx + (r + 0.16 * s) * math.cos(math.radians(a))
        y2 = cy + (r + 0.16 * s) * math.sin(math.radians(a))
        d.line([x1, y1, x2, y2], fill=c, width=4)
    # thermometer
    tx = x + 0.78 * s
    d.rounded_rectangle([tx - 0.07 * s, y + 0.14 * s, tx + 0.07 * s, y + 0.72 * s],
                        radius=0.07 * s, outline=c, width=4)
    d.ellipse([tx - 0.13 * s, y + 0.66 * s, tx + 0.13 * s, y + 0.92 * s], fill=c)
    d.rectangle([tx - 0.03 * s, y + 0.42 * s, tx + 0.03 * s, y + 0.78 * s], fill=c)


def icon_ballot(d, x, y, s, c):
    d.rectangle([x + 0.14 * s, y + 0.14 * s, x + 0.86 * s, y + 0.86 * s], outline=c, width=4)
    d.line([x + 0.28 * s, y + 0.52 * s, x + 0.45 * s, y + 0.68 * s], fill=c, width=6)
    d.line([x + 0.45 * s, y + 0.68 * s, x + 0.74 * s, y + 0.32 * s], fill=c, width=6)


def icon_chip(d, x, y, s, c):
    d.rectangle([x + 0.26 * s, y + 0.26 * s, x + 0.74 * s, y + 0.74 * s], outline=c, width=4)
    d.rectangle([x + 0.42 * s, y + 0.42 * s, x + 0.58 * s, y + 0.58 * s], fill=c)
    for t in (0.34, 0.50, 0.66):
        d.line([x + t * s, y + 0.08 * s, x + t * s, y + 0.26 * s], fill=c, width=4)
        d.line([x + t * s, y + 0.74 * s, x + t * s, y + 0.92 * s], fill=c, width=4)
        d.line([x + 0.08 * s, y + t * s, x + 0.26 * s, y + t * s], fill=c, width=4)
        d.line([x + 0.74 * s, y + t * s, x + 0.92 * s, y + t * s], fill=c, width=4)


def icon_tower(d, x, y, s, c):
    d.rectangle([x + 0.34 * s, y + 0.16 * s, x + 0.62 * s, y + 0.92 * s], outline=c, width=4)
    for i in range(3):
        yy = y + (0.30 + 0.18 * i) * s
        d.rectangle([x + 0.42 * s, yy, x + 0.54 * s, yy + 0.08 * s], fill=c)
    d.arc([x + 0.02 * s, y + 0.02 * s, x + 0.98 * s, y + 0.62 * s], 200, 320, fill=c, width=4)
    d.ellipse([x + 0.80 * s, y + 0.10 * s, x + 0.90 * s, y + 0.20 * s], fill=c)


# ---------------------------------------------------------------- content
LEAD = {
    "kicker": "LEAD STORY  ·  KYIV, UKRAINE  ·  WAR",
    "headline": "Russian Strikes Batter Ukraine; German Embassy Damaged in Kyiv",
    "summary": ("A Russian strike on a Kyiv shopping centre killed at least four this morning, "
                "a day after at least 24 were killed across Ukraine. Berlin summoned Russia's "
                "ambassador over the embassy damage."),
}

CARDS = [
    {
        "kicker": "STRAIT OF HORMUZ · IRAN WAR",
        "color": (38, 74, 120),
        "icon": icon_ship,
        "headline": "Tanker Burns After Striking Sea Mine in Hormuz",
        "summary": ("Iran's IRGC says a tanker leaving the strait on an 'unauthorised' route hit a "
                    "mine and caught fire, under cover of US aircraft."),
    },
    {
        "kicker": "NEPAL · DISASTER",
        "color": (150, 84, 32),
        "icon": icon_mountain,
        "headline": "Nepal Declares 3,915 Flood Missing Dead",
        "summary": ("People missing since August's floods are confirmed dead, lifting the disaster's "
                    "toll to 5,366 and unlocking state aid for families."),
    },
    {
        "kicker": "CLIMATE · UN WMO",
        "color": (24, 116, 96),
        "icon": icon_sun_thermo,
        "headline": "Strongest El Niño Ever Recorded",
        "summary": ("The WMO says this El Niño is the most powerful since records began in the 1950s "
                    "and will last until at least March 2027."),
    },
    {
        "kicker": "ISRAEL · POLITICS",
        "color": (52, 84, 160),
        "icon": icon_ballot,
        "headline": "Eisenkot Back on Track to Oust Netanyahu",
        "summary": ("Six of Bennett's faction partners broke with him to open coalition talks with "
                    "prime minister-elect Gadi Eisenkot."),
    },
    {
        "kicker": "TECH · WASHINGTON",
        "color": (96, 62, 140),
        "icon": icon_chip,
        "headline": "Nvidia Grilled Over China as Testimony Clashes",
        "summary": ("Lawmakers pressed CEO Jensen Huang on China ties; his general counsel's account "
                    "contradicted his own testimony."),
    },
    {
        "kicker": "SAUDI ARABIA · RIYADH",
        "color": (140, 40, 52),
        "icon": icon_tower,
        "headline": "Missile Debris Hits Riyadh Tower, 4 Hurt",
        "summary": ("Shrapnel from an intercepted Houthi missile struck an office tower in the Saudi "
                    "capital's Olaya district, injuring four."),
    },
]

TICKER = ("Nobel Peace Prize committee chief ousted by Norway's Labour Party — a first in 125 years   ·   "
          "World's billionaires pass 3,000, holding nearly $20 trillion   ·   "
          "Denmark and France sign a nuclear-deterrence cooperation declaration")


# ---------------------------------------------------------------- render
def main():
    W = H = 1024
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 36                      # page margin
    CW = W - 2 * M              # content width

    # frame
    d.rectangle([14, 14, W - 14, H - 14], outline=INK, width=3)
    d.rectangle([22, 22, W - 22, H - 22], outline=INK, width=1)

    # ---- masthead
    topper = "O N E   P A G E  ·  E V E R Y   C O N T I N E N T  ·  T H U R S D A Y   3   D E C E M B E R   2 0 2 6"
    f_top = fit_font(d, topper, SANS_BOLD, 19, CW)
    d.text((W / 2, 44), topper, font=f_top, fill=GRAY, anchor="ma")

    title = "THE WORLD IN ONE IMAGE"
    f_title = fit_font(d, title, SERIF_BLACK, 72, CW)
    d.text((W / 2, 70), title, font=f_title, fill=INK, anchor="ma")

    d.line([M, 158, W - M, 158], fill=INK, width=3)
    d.line([M, 164, W - M, 164], fill=INK, width=1)
    sub = "Thursday, 3 December 2026 — the day's biggest world stories, summed up on a single page"
    f_sub = fit_font(d, sub, SERIF, 21, CW)
    d.text((W / 2, 174), sub, font=f_sub, fill=GRAY, anchor="ma")

    # ---- lead story
    ly0, ly1 = 208, 402
    d.rectangle([M, ly0, W - M, ly1], fill=LEAD_BG)
    d.rectangle([M, ly0, M + 10, ly1], fill=RED)
    lx = M + 34
    lw = W - M - lx - 8
    d.text((lx, ly0 + 16), LEAD["kicker"], font=F(SANS_BOLD, 18), fill=RED)
    f_lh = F(SERIF_BOLD, 39)
    y = ly0 + 46
    for line in wrap(d, LEAD["headline"], f_lh, lw):
        d.text((lx, y), line, font=f_lh, fill=INK)
        y += 47
    f_ls = F(SANS, 20)
    y += 4
    for line in wrap(d, LEAD["summary"], f_ls, lw):
        d.text((lx, y), line, font=f_ls, fill=(52, 47, 40))
        y += 27

    # ---- grid of cards
    gy0, gy1 = 416, 898
    gap = 12
    cols, rows = 2, 3
    cw = (CW - gap) // cols
    ch = (gy1 - gy0 - gap * (rows - 1)) // rows
    for i, card in enumerate(CARDS):
        r, c = divmod(i, cols)
        x0 = M + c * (cw + gap)
        y0 = gy0 + r * (ch + gap)
        x1, y1 = x0 + cw, y0 + ch
        d.rectangle([x0, y0, x1, y1], fill=CARD, outline=(205, 196, 178), width=1)
        d.rectangle([x0, y0, x1, y0 + 6], fill=card["color"])
        # icon
        card["icon"](d, x0 + 14, y0 + 34, 74, card["color"])
        tx = x0 + 102
        tw = x1 - tx - 12
        d.text((tx, y0 + 14), card["kicker"], font=F(SANS_BOLD, 14), fill=card["color"])
        f_h = F(SANS_BOLD, 21)
        y = y0 + 36
        for line in wrap(d, card["headline"], f_h, tw)[:2]:
            d.text((tx, y), line, font=f_h, fill=INK)
            y += 25
        f_s = F(SANS, 16)
        y += 3
        for line in wrap(d, card["summary"], f_s, tw)[:4]:
            d.text((tx, y), line, font=f_s, fill=(62, 57, 49))
            y += 21

    # ---- also-today ticker
    ty0, ty1 = 912, 968
    d.rectangle([M, ty0, W - M, ty1], fill=DARK)
    d.text((M + 16, ty0 + 10), "ALSO", font=F(SANS_BOLD, 16), fill=GOLD)
    d.text((M + 16, ty0 + 30), "TODAY", font=F(SANS_BOLD, 16), fill=GOLD)
    f_t = F(SANS_SEMI, 15)
    y = ty0 + 9
    for line in wrap(d, TICKER, f_t, CW - 120)[:3]:
        d.text((M + 96, y), line, font=f_t, fill=(240, 236, 226))
        y += 20

    # ---- footer
    foot = "Sources: Reuters · BBC News · AP · SCMP · Al Jazeera · UN World Meteorological Organization — as reported on 3 December 2026"
    f_f = fit_font(d, foot, SANS, 13, CW)
    d.text((W / 2, 975), foot, font=f_f, fill=GRAY, anchor="ma")

    # ---- save (deterministic bytes). Best-effort: in the grading sandbox
    # the script's own directory is read-only and /output is the writable
    # target, so no save may raise.
    if os.path.isdir("/output"):
        try:
            img.save("/output/entry.png", format="PNG")
        except OSError:
            pass
    here = os.path.dirname(os.path.abspath(__file__))
    try:
        img.save(os.path.join(here, "entry.png"), format="PNG")
    except OSError:
        pass


if __name__ == "__main__":
    main()
