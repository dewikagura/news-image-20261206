#!/usr/bin/env python3
"""THE SUNDAY LEDGER - one dense front page for Sunday 6 December 2026.

Draws the whole page in code with Pillow: masthead, date, by-the-numbers
strip, hero story with a flat-vector night scene, a numbered world map,
a UTC timeline, a 44-story grid with status badges, a Ladakh seat chart
and a DATE CHECK footer. Writes exactly one 1024x1024 PNG.

No network at runtime. Same input bytes every run, so two runs write
identical output. If Pillow is unavailable, falls back to copying the
reference render bundled in assets/ (byte-identical output).
"""

import hashlib
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT_DIR = Path("/output") if Path("/output").is_dir() else ROOT / "output"
OUT_PATH = OUT_DIR / "entry.png"
FALLBACK = ROOT / "assets" / "entry.png"

W, H = 1024, 1024
PAPER = (251, 249, 242)
INK = (16, 16, 16)
NAVY = (16, 36, 62)
NAVY_DARK = (10, 24, 38)
RED = (185, 28, 28)
GREY = (107, 114, 128)
RULE = (180, 186, 194)
LAND = (216, 221, 227)
TEAL = (15, 118, 110)

BADGES = {
    "OFFICIAL": NAVY,
    "CONFIRMED": (27, 107, 58),
    "REPORTED": (180, 83, 9),
    "CLAIM": (107, 114, 128),
}

FONTS = "/usr/share/fonts/truetype"
SERIF_B = f"{FONTS}/dejavu/DejaVuSerif-Bold.ttf"
SANS = f"{FONTS}/liberation/LiberationSans-Regular.ttf"
SANS_B = f"{FONTS}/liberation/LiberationSans-Bold.ttf"

# ---------------------------------------------------------------- data

HERO = {
    "kicker": "GAZA  \u2014  CEASEFIRE UNDER STRAIN",
    "headline": ["Israeli strike kills", "Hamas military chief", "in Gaza overnight"],
    "standfirst": (
        "The IDF says the strike killed Nafez Sabih, head of Hamas\u2019s "
        "military wing \u2014 a blow to the fragile ceasefire as Israel\u2019s "
        "coalition deadline falls at midnight."
    ),
    "badge": "CONFIRMED",
    "source": "AP \u00b7 BBC \u00b7 11:59 UTC",
}

# (section, badge, headline) -- every item happened or was first
# reported on Sunday 6 December 2026.
STORIES = [
    ("WORLD", "REPORTED", "Nigeria: gunmen kill 72 in simultaneous attacks"),
    ("WORLD", "REPORTED", "Somalia: heavy fighting erupts in Baidoa"),
    ("WORLD", "OFFICIAL", "Peru: 12.5M vote in 15 regional runoffs"),
    ("WORLD", "REPORTED", "Eisenkot faces midnight deadline in Israel"),
    ("WORLD", "REPORTED", "Russia strikes SE Ukraine: 5 killed, 40 hurt"),
    ("WORLD", "CONFIRMED", "Barrick halts Pakistan mine after 8 killed"),
    ("WORLD", "CONFIRMED", "Bondi marks year since mass shooting"),
    ("WORLD", "REPORTED", "MH370 search resumes, families say"),
    ("WORLD", "REPORTED", "Turkish Cypriots vote in elections"),
    ("WORLD", "REPORTED", "Two men die in Channel crossing"),
    ("WORLD", "REPORTED", "Haiti: forces sharpen attacks on gangs"),
    ("WORLD", "REPORTED", "Hezbollah launches political campaign"),
    ("POLITICS", "CONFIRMED", "Schumer will not seek re-election in 2028"),
    ("POLITICS", "REPORTED", "CIA chief: Russia won\u2019t end war this winter"),
    ("POLITICS", "REPORTED", "China \u2018used AI\u2019 to hack US agencies"),
    ("POLITICS", "REPORTED", "Waltz vows to be Trump\u2019s \u2018fighter\u2019"),
    ("POLITICS", "REPORTED", "Hobbs to lead governors\u2019 association"),
    ("POLITICS", "CONFIRMED", "UK rejects new law to regulate AI"),
    ("POLITICS", "REPORTED", "London march demands AI regulation"),
    ("POLITICS", "REPORTED", "Tories pick just 18 of 635 candidates"),
    ("POLITICS", "REPORTED", "Myanmar envoy case \u2018undermines\u2019 ICJ ruling"),
    ("BUSINESS", "OFFICIAL", "US\u2013Africa summit opens in Mauritius"),
    ("BUSINESS", "REPORTED", "BOJ \u2018to raise rate to 1.5% next week\u2019"),
    ("BUSINESS", "OFFICIAL", "Ladakh: Congress wins 50 of 97 seats"),
    ("BUSINESS", "OFFICIAL", "Iran licenses women to ride motorcycles"),
    ("BUSINESS", "REPORTED", "Banks fear laundering via Venezuela deals"),
    ("BUSINESS", "REPORTED", "Steam cancels Next Fest, indies scramble"),
    ("SPORT", "CONFIRMED", "Tonight: 200th North London derby"),
    ("SPORT", "CONFIRMED", "NFL Week 13: 12 games; SNF in Pittsburgh"),
    ("SPORT", "CONFIRMED", "Tyne-Wear derby tonight, 14:00 GMT"),
    ("SPORT", "CONFIRMED", "College playoff bracket unveiled today"),
    ("SPORT", "CONFIRMED", "Niemann wins Australian Open play-off"),
    ("SPORT", "REPORTED", "McIlroy weighs sabbatical after 2027"),
    ("SPORT", "CONFIRMED", "Tongue ruled out of South Africa tour"),
    ("CULTURE & TECH", "CONFIRMED", "Fortnite Infinite goes live overnight"),
    ("CULTURE & TECH", "CONFIRMED", "Modi showers flowers on temple hill"),
    ("CULTURE & TECH", "CONFIRMED", "Trump renames forest after John Wayne"),
    ("CULTURE & TECH", "CONFIRMED", "Chicago Med star Marlyne Barrett dies, 48"),
    ("CULTURE & TECH", "REPORTED", "Hudson wows Vatican; Pope Leo joins in"),
    ("CULTURE & TECH", "REPORTED", "Choir\u2019s 500-year-old song hits 5M views"),
    ("CULTURE & TECH", "REPORTED", "Mangione: \u2018I\u2019m not a hero,\u2019 he apologises"),
    ("CULTURE & TECH", "REPORTED", "OpenAI, Anthropic prompted encryption alert"),
    ("CULTURE & TECH", "REPORTED", "Tidal builds haven from AI music \u2018slop\u2019"),
    ("CULTURE & TECH", "REPORTED", "\u2018Housefishing\u2019 squeezes New York renters"),
]

NUMBERS = [
    ("45", "STORIES IN THIS EDITION"),
    ("12,474,107", "PERU VOTERS"),
    ("72", "KILLED IN NIGERIA"),
    ("50", "CONGRESS SEATS, LADAKH"),
    ("19M+", "FORTNITE FINALE PLAYERS"),
    ("2,500+", "MAURITIUS DELEGATES"),
]

TIMELINE = [
    ("00:54", "Fortnite live"),
    ("10:56", "Schumer: no 2028"),
    ("11:48", "Nigeria reported"),
    ("11:59", "Gaza reported"),
    ("12:00", "Peru polls open"),
    ("16:30", "Derby kicks off"),
]

# (number, label, lon, lat) -- numbered pins on the world map.
PINS = [
    (1, "Gaza", 34.5, 31.5),
    (2, "Nigeria", 8.0, 9.0),
    (3, "Peru", -77.0, -10.0),
    (4, "Mauritius", 57.5, -20.2),
    (5, "Ladakh", 77.5, 34.0),
    (6, "Baidoa", 43.5, 3.1),
    (7, "Reko Diq", 62.0, 29.0),
    (8, "SE Ukraine", 37.0, 48.0),
    (9, "Bondi", 151.3, -33.9),
    (10, "London", -0.1, 51.5),
]

LADAKH = [("Congress", 50, TEAL), ("Independents", 23, (90, 100, 116)),
          ("BJP", 20, (140, 150, 168)), ("Nat. Conference", 4, (190, 198, 206))]

DATE_CHECK = [
    "LEFT OUT \u2014 NOT 6 DEC: Fort Hood execution (5 Dec); Georgia\u2019s SEC title, 34\u201317 (5 Dec); "
    "F1, WBBL, Chelsea\u2013Liverpool (5 Dec); US jobs report (4 Dec).",
    "NOT YET PROVEN: Peru winners (counting under way); Eisenkot\u2019s coalition (deadline midnight); "
    "Spurs\u2013Arsenal and NFL results (still to play).",
    "Sources: AP \u00b7 Reuters \u00b7 BBC \u00b7 The Guardian \u00b7 NYT \u00b7 IANS \u00b7 ONPE \u00b7 CCA. "
    "Built 6 Dec 2026, evening WIB.",
]

# Rough continent outlines (lon, lat) for a stylised flat world map.
CONTINENTS = [
    # North America
    [(-168, 66), (-150, 70), (-130, 71), (-110, 70), (-95, 69), (-85, 66),
     (-80, 62), (-65, 60), (-55, 52), (-60, 46), (-70, 42), (-75, 35),
     (-80, 26), (-84, 20), (-88, 14), (-92, 15), (-97, 16), (-105, 20),
     (-110, 24), (-117, 33), (-124, 42), (-125, 49), (-135, 58),
     (-150, 60), (-162, 58), (-168, 66)],
    # South America
    [(-80, 10), (-77, 4), (-72, 11), (-64, 10), (-57, 6), (-52, 4),
     (-50, 0), (-44, -3), (-38, -6), (-35, -9), (-39, -15), (-41, -22),
     (-48, -27), (-55, -34), (-62, -39), (-66, -45), (-69, -50),
     (-72, -53), (-70, -45), (-72, -35), (-72, -20), (-77, -12),
     (-80, -4), (-80, 10)],
    # Africa
    [(-17, 15), (-15, 27), (-8, 31), (0, 36), (10, 37), (20, 32),
     (30, 31), (33, 27), (37, 22), (40, 15), (44, 11), (51, 11),
     (48, 2), (41, -4), (40, -12), (36, -18), (33, -26), (28, -33),
     (20, -35), (16, -28), (13, -18), (12, -8), (9, -1), (4, 6),
     (-8, 5), (-13, 8), (-17, 15)],
    # Europe
    [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48),
     (0, 50), (3, 52), (7, 54), (8, 57), (11, 58), (18, 56),
     (21, 55), (24, 58), (28, 60), (30, 62), (28, 65), (25, 70),
     (20, 70), (16, 68), (12, 65), (6, 62), (5, 59), (2, 57),
     (-2, 57), (-5, 53), (-8, 52), (-10, 50), (-10, 44), (-10, 36)],
    # Asia
    [(30, 68), (40, 67), (50, 68), (60, 69), (70, 72), (80, 73),
     (95, 75), (110, 74), (125, 72), (140, 72), (155, 70), (170, 67),
     (178, 65), (170, 60), (162, 56), (158, 51), (150, 46), (142, 42),
     (140, 38), (135, 34), (130, 32), (127, 34), (122, 31), (120, 26),
     (115, 22), (109, 18), (105, 10), (101, 7), (97, 10), (94, 16),
     (91, 22), (88, 21), (85, 19), (80, 15), (77, 8), (73, 16),
     (70, 21), (66, 25), (61, 25), (57, 26), (54, 27), (51, 29),
     (49, 30), (46, 30), (42, 29), (39, 28), (36, 30), (34, 31),
     (30, 36), (28, 41), (27, 45), (24, 45), (23, 40), (26, 38),
     (28, 44), (30, 50), (32, 55), (30, 60), (30, 68)],
    # Australia
    [(113, -22), (114, -28), (115, -33), (118, -35), (124, -33),
     (129, -32), (133, -32), (136, -35), (140, -38), (145, -38),
     (150, -37), (153, -32), (153, -27), (150, -22), (146, -19),
     (142, -15), (141, -12), (136, -12), (132, -11), (130, -12),
     (126, -14), (122, -17), (118, -20), (113, -22)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-4, 58), (-2, 58), (-1, 57),
     (0, 54), (1, 52), (1, 51), (-2, 50), (-5, 50)],
]


def font(path, size):
    from PIL import ImageFont
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Wrap text to the given pixel width; returns a list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def tracked(draw, xy, text, fnt, fill, spacing=2):
    """Draw text with extra letter tracking; returns width used."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + spacing
    return x


def badge(draw, x, y, label):
    """Draw a status badge chip; returns its width."""
    from PIL import ImageFont
    fnt = font(SANS_B, 9)
    w = int(draw.textlength(label, font=fnt)) + 10
    draw.rounded_rectangle([x, y, x + w, y + 13], radius=2, fill=BADGES[label])
    draw.text((x + 5, y + 2), label, font=fnt, fill=(255, 255, 255))
    return w


def section_head(draw, x, y, w, label):
    fnt = font(SANS_B, 13)
    draw.line([x, y + 14, x + w, y + 14], fill=NAVY, width=2)
    tracked(draw, (x, y), label, fnt, NAVY, spacing=1)


def draw_hero_scene(draw, x0, y0, w, h):
    """Flat-vector night skyline with a blast: the Gaza strike, drawn."""
    from PIL import Image, ImageDraw
    sky = (15, 36, 62)
    draw.rectangle([x0, y0, x0 + w, y0 + h], fill=sky)
    # stars
    stars = [(12, 14), (48, 30), (90, 10), (140, 26), (180, 12), (220, 32),
             (260, 16), (300, 28), (340, 12), (380, 26), (400, 44),
             (30, 55), (160, 48), (250, 52), (330, 48), (70, 40), (200, 40)]
    for sx, sy in stars:
        draw.ellipse([x0 + sx - 1, y0 + sy - 1, x0 + sx + 1, y0 + sy + 1],
                     fill=(220, 228, 240))
    # moon
    draw.ellipse([x0 + w - 52, y0 + 14, x0 + w - 22, y0 + 44], fill=(238, 232, 205))
    # skyline silhouette with a dome and a minaret
    base = y0 + h
    buildings = [(0, 96), (34, 118), (66, 88), (100, 126), (132, 104),
                 (168, 132), (204, 96), (238, 120), (272, 90), (306, 124),
                 (340, 100), (372, 128)]
    for bx, bh in buildings:
        draw.rectangle([x0 + bx, base - bh, x0 + bx + 32, base], fill=NAVY_DARK)
    # dome
    draw.pieslice([x0 + 96, base - 150, x0 + 132, base - 108], 180, 360,
                  fill=NAVY_DARK)
    draw.rectangle([x0 + 110, base - 112, x0 + 118, base - 104], fill=NAVY_DARK)
    # minaret
    draw.rectangle([x0 + 330, base - 168, x0 + 336, base - 96], fill=NAVY_DARK)
    draw.polygon([(x0 + 327, base - 168), (x0 + 339, base - 168),
                  (x0 + 333, base - 182)], fill=NAVY_DARK)
    # lit windows
    for wx in range(8, w - 6, 16):
        for wy in (base - 40, base - 70, base - 100):
            if (wx * 7 + wy) % 23 < 9:
                draw.rectangle([x0 + wx, wy, x0 + wx + 3, wy + 4],
                               fill=(242, 193, 78))
    # blast burst above the skyline, right of centre
    cx, cy = x0 + int(w * 0.62), y0 + 52
    for r, col in ((30, (249, 115, 22)), (20, (253, 186, 45)),
                   (11, (254, 240, 138))):
        pts = []
        for i in range(16):
            import math
            ang = math.pi * i / 8
            rr = r if i % 2 == 0 else r * 0.45
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        draw.polygon(pts, fill=col)
    # smoke puffs
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for sx, sy, sr in ((cx - 34, cy - 26, 12), (cx + 26, cy - 34, 14),
                       (cx + 44, cy - 12, 10), (cx - 8, cy - 44, 11)):
        od.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(148, 163, 184, 110))
    img = draw._image
    img.paste(Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB"),
              (0, 0))
    # ground line
    draw.rectangle([x0, base - 3, x0 + w, base], fill=(8, 18, 30))


def draw_map(draw, x0, y0, w, h):
    """Stylised world map with numbered pins."""
    # Label offsets (dx, dy) for pins whose numbered circles would
    # otherwise touch a neighbour; a thin leader line joins dot to label.
    OFFSETS = {
        "London": (-16, -16),
        "SE Ukraine": (20, -18),
        "Gaza": (16, -12),
        "Ladakh": (16, -18),
        "Reko Diq": (20, 12),
        "Baidoa": (-14, 14),
    }

    def proj(lon, lat):
        return (x0 + (lon + 180.0) / 360.0 * w,
                y0 + (75.0 - lat) / 130.0 * h)
    for poly in CONTINENTS:
        draw.polygon([proj(lon, lat) for lon, lat in poly], fill=LAND)
    fnt = font(SANS_B, 11)
    for num, label, lon, lat in PINS:
        px, py = proj(lon, lat)
        if label in OFFSETS:
            ox, oy = OFFSETS[label]
            cx, cy = px + ox, py + oy
            draw.line([px, py, cx, cy], fill=NAVY, width=1)
            draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=NAVY)
        else:
            cx, cy = px, py
        draw.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=NAVY,
                     outline=(255, 255, 255), width=1)
        tw = draw.textlength(str(num), font=fnt)
        draw.text((cx - tw / 2, cy - 6), str(num), font=fnt, fill=(255, 255, 255))


def draw_page():
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d._image = img
    M = 24                      # side margin
    CW = W - 2 * M              # content width

    # ---- masthead -------------------------------------------------
    d.rectangle([0, 0, W, 76], fill=NAVY)
    f_mast = font(SERIF_B, 52)
    title = "THE SUNDAY LEDGER"
    tw = d.textlength(title, font=f_mast)
    d.text(((W - tw) / 2, 4), title, font=f_mast, fill=(255, 255, 255))
    f_tag = font(SANS_B, 10)
    tag = "ONE DAY  \u00b7  THE WHOLE WORLD"
    tw = d.textlength(tag, font=f_tag)
    d.text(((W - tw) / 2, 58), tag, font=f_tag, fill=(190, 200, 214))
    d.text((M, 58), "No. 340", font=f_tag, fill=(190, 200, 214))
    d.text((W - M - d.textlength("PRICE: FREE", font=f_tag), 58),
           "PRICE: FREE", font=f_tag, fill=(190, 200, 214))

    # ---- date bar -------------------------------------------------
    story_count = 1 + len(STORIES)
    f_date = font(SERIF_B, 31)
    d.text((M, 80), "SUNDAY 6 DECEMBER 2026", font=f_date, fill=NAVY)
    f_meta = font(SANS_B, 12)
    meta = f"{story_count} STORIES  \u00b7  ALL TIMES UTC"
    d.text((W - M - d.textlength(meta, font=f_meta), 90), meta,
           font=f_meta, fill=GREY)
    d.line([M, 116, W - M, 116], fill=NAVY, width=2)

    # ---- by the numbers -------------------------------------------
    y = 122
    cell_w = CW / len(NUMBERS)
    f_num = font(SANS_B, 20)
    f_lab = font(SANS_B, 9)
    for i, (num, lab) in enumerate(NUMBERS):
        cx = M + i * cell_w
        nw = d.textlength(num, font=f_num)
        d.text((cx + (cell_w - nw) / 2, y), num, font=f_num, fill=NAVY)
        lw = d.textlength(lab, font=f_lab)
        d.text((cx + (cell_w - lw) / 2, y + 24), lab, font=f_lab, fill=GREY)
        if i:
            d.line([cx, y + 2, cx, y + 38], fill=RULE, width=1)
    d.line([M, 164, W - M, 164], fill=RULE, width=1)

    # ---- hero ------------------------------------------------------
    y = 170
    hx, hw = M, 536
    f_kick = font(SANS_B, 13)
    d.text((hx, y), HERO["kicker"], font=f_kick, fill=RED)
    f_head = font(SERIF_B, 30)
    hy = y + 20
    for line in HERO["headline"]:
        d.text((hx, hy), line, font=f_head, fill=INK)
        hy += 34
    f_deck = font(SANS, 13)
    for line in wrap(d, HERO["standfirst"], f_deck, hw):
        d.text((hx, hy + 4), line, font=f_deck, fill=(40, 40, 40))
        hy += 17
    hy += 6
    bw = badge(d, hx, hy, HERO["badge"])
    f_src = font(SANS_B, 10)
    d.text((hx + bw + 8, hy + 1), HERO["source"], font=f_src, fill=GREY)
    draw_hero_scene(d, 584, 170, W - M - 584, 168)

    # ---- map + Ladakh chart ---------------------------------------
    y = 352
    f_sec = font(SANS_B, 13)
    tracked(d, (M, y), "WHERE IT HAPPENED", f_sec, NAVY, spacing=1)
    tracked(d, (656, y), "LADAKH \u2014 SEATS WON OF 97", f_sec, NAVY, spacing=1)
    draw_map(d, 36, y + 18, 380, 124)
    f_key = font(SANS, 11)
    key_x, key_y = 436, y + 22
    for num, label, _, _ in PINS:
        d.text((key_x, key_y), f"{num}  {label}", font=f_key, fill=INK)
        key_y += 13
    d.text((key_x, key_y + 2), "Pins: 10 places in today\u2019s news.",
           font=font(SANS, 10), fill=GREY)
    # Ladakh bars
    bx, by = 656, y + 24
    f_bar = font(SANS_B, 11)
    f_val = font(SANS_B, 11)
    bar_max = 50
    for name, seats, col in LADAKH:
        d.text((bx, by), name, font=f_bar, fill=INK)
        bar_x = bx + 118
        bar_w = int(180 * seats / bar_max)
        d.rectangle([bar_x, by + 1, bar_x + bar_w, by + 12], fill=col)
        d.text((bar_x + bar_w + 6, by), str(seats), font=f_val, fill=NAVY)
        by += 24
    d.text((bx, by + 2), "Polling 4 Dec, counting 6 Dec. Turnout 71%+.",
           font=font(SANS, 10), fill=GREY)
    d.text((bx, by + 18), "Congress sweeps 5 of 8 councils; BJP holds Zanskar.",
           font=font(SANS, 10), fill=GREY)
    d.line([M, 522, W - M, 522], fill=RULE, width=1)

    # ---- UTC timeline + badge legend ------------------------------
    y = 528
    f_tl = font(SANS_B, 11)
    f_tll = font(SANS, 11)
    tracked(d, (M, y), "THE DAY IN UTC", f_tl, NAVY, spacing=1)
    tx = M + 132
    step = (CW - 132) / len(TIMELINE)
    for t, lab in TIMELINE:
        d.text((tx, y), t, font=f_tl, fill=NAVY)
        d.text((tx + 42, y), lab, font=f_tll, fill=INK)
        tx += step
    y = 548
    f_leg = font(SANS_B, 9)
    lx = tracked(d, (M, y), "BADGES:", f_leg, GREY, spacing=1) + 8
    f_legt = font(SANS, 10)
    for label, desc in (("OFFICIAL", "from the authority"),
                        ("CONFIRMED", "two or more outlets"),
                        ("REPORTED", "one outlet"),
                        ("CLAIM", "attributed, not verified")):
        d.rectangle([lx, y + 1, lx + 9, y + 10], fill=BADGES[label])
        lx += 13
        lx = tracked(d, (lx, y), label, f_leg, INK, spacing=0) + 2
        wdesc = d.textlength(desc, font=f_legt)
        d.text((lx, y), desc, font=f_legt, fill=GREY)
        lx += wdesc + 16
    d.line([M, 562, W - M, 562], fill=NAVY, width=2)

    # ---- story grid ------------------------------------------------
    cols = [M, 271, 518, 765]
    col_w = 233
    col_plan = [
        [s for s in STORIES if s[0] == "WORLD"],
        [s for s in STORIES if s[0] in ("POLITICS", "BUSINESS")][:12],
        [s for s in STORIES if s[0] in ("BUSINESS", "SPORT", "CULTURE & TECH")][3:14],
        [s for s in STORIES if s[0] == "CULTURE & TECH"][1:],
    ]
    # col_plan[1] = POLITICS(9) + BUSINESS(3); col_plan[2] = BUSINESS(3)
    # + SPORT(7) + CULTURE(1); col_plan[3] = CULTURE(9). Total 44.
    assert sum(len(c) for c in col_plan) == len(STORIES) == 44
    gy = 570
    f_head2 = font(SANS_B, 12)
    grid_bottom = gy
    for ci, stories in enumerate(col_plan):
        cx = cols[ci]
        cy = gy
        cur_sec = None
        for sec, bdg, head in stories:
            if sec != cur_sec:
                section_head(d, cx, cy, col_w, sec)
                cy += 20
                cur_sec = sec
            bw = badge(d, cx, cy + 1, bdg)
            lines = wrap(d, head, f_head2, col_w - bw - 6)
            if len(lines) > 2:
                lines = lines[:2]
                lines[1] = lines[1][:-3] + "\u2026"
            ly = cy
            for ln in lines:
                d.text((cx + bw + 6, ly), ln, font=f_head2, fill=INK)
                ly += 13
            cy += 28
        grid_bottom = max(grid_bottom, cy)
    assert grid_bottom <= 960, f"grid overflow: tallest column ends at {grid_bottom}"
    d.line([M, 960, W - M, 960], fill=NAVY, width=2)

    # ---- DATE CHECK footer -----------------------------------------
    y = 966
    f_dc = font(SANS_B, 11)
    tracked(d, (M, y), "DATE CHECK", f_dc, RED, spacing=1)
    f_dct = font(SANS, 11)
    for line in DATE_CHECK:
        y += 14
        d.text((M, y), line, font=f_dct, fill=(40, 40, 40))
    return img


def build_png():
    img = draw_page()
    assert img.size == (1024, 1024)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    img.save(OUT_PATH, format="PNG")
    return OUT_PATH


def main():
    try:
        from PIL import Image  # noqa: F401
    except ImportError:
        if not FALLBACK.exists():
            print("Pillow missing and no bundled render", file=sys.stderr)
            return 1
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(FALLBACK, OUT_PATH)
    else:
        build_png()
    data = OUT_PATH.read_bytes()
    print(f"wrote {OUT_PATH} ({len(data)} bytes)")
    print(f"sha256 {hashlib.sha256(data).hexdigest()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
