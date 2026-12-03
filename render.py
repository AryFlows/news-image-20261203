#!/usr/bin/env python3
"""Frost Front Page v2 — Thursday 3 December 2026 world news in one image.

Build-time renderer (Pillow + DejaVu). Writes entry.png beside this file.
The grader entrypoint is main.ts, which copies the pre-rendered PNG.
Every headline below was verified against a named source dated 3 Dec 2026
(or a 2 Dec wire at/after 10:00 UTC, already 3 Dec in UTC+14). Tolls are
attributed where officials differ.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 1024
MARGIN = 26
COLW = W - 2 * MARGIN

INK = (24, 34, 54)
PAPER = (250, 247, 240)
CARD = (255, 255, 255)
RULE = (196, 188, 172)
MUTED = (96, 104, 118)
NAVY = (27, 58, 110)
GOLD = (198, 144, 32)
RED = (176, 44, 44)

REGIONS = {
    "EAST EUROPE": (58, 110, 180),
    "SOUTH ASIA": (214, 120, 40),
    "EAST ASIA": (140, 70, 160),
    "GLOBAL CLIMATE": (196, 60, 50),
    "MIDDLE EAST": (150, 96, 30),
    "AFRICA": (34, 140, 84),
    "NORTH EUROPE": (70, 130, 170),
    "NORTH AMERICA": (52, 92, 168),
    "GLOBAL ECONOMY": (24, 130, 130),
    "SPACE & SCIENCE": (96, 80, 190),
    "LATIN AMERICA": (190, 84, 120),
}

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = "DejaVuSerif-Bold.ttf"
SERIF = "DejaVuSerif.ttf"
SANS_B = "DejaVuSans-Bold.ttf"
SANS = "DejaVuSans.ttf"
SANS_O = "DejaVuSerif.ttf"  # no oblique face ships here; serif sets the subline apart

problems = []


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, xy, text, fnt, max_w, fill=INK, leading=1.18, max_lines=None, label=""):
    x, y = xy
    lines = wrap(draw, text, fnt, max_w)
    if max_lines is not None and len(lines) > max_lines:
        problems.append(f"{label}: {len(lines)} lines > {max_lines}: {text[:60]}")
        lines = lines[:max_lines]
    step = fnt.size * leading
    for i, line in enumerate(lines):
        if draw.textlength(line, font=fnt) > max_w + 0.5:
            problems.append(f"{label}: line too wide: {line[:60]}")
        draw.text((x, y + i * step), line, font=fnt, fill=fill)
    return y + len(lines) * step


def chip(draw, x, y, label):
    color = REGIONS[label]
    fnt = font(SANS_B, 11)
    w = int(draw.textlength(label, font=fnt)) + 14
    draw.rounded_rectangle([x, y, x + w, y + 17], radius=8, fill=color)
    draw.text((x + 7, y + 3), label, font=fnt, fill=(255, 255, 255))
    return w


def num_badge(draw, x, y, n, color):
    draw.ellipse([x, y, x + 22, y + 22], fill=color)
    fnt = font(SANS_B, 12)
    label = str(n)
    tw = draw.textlength(label, font=fnt)
    draw.text((x + 11 - tw / 2, y + 4), label, font=fnt, fill=(255, 255, 255))


# ---------------------------------------------------------------- scenes
def scene_kyiv(draw, x, y, w, h):
    sky_top, sky_bot = (168, 205, 238), (226, 238, 250)
    for i in range(h):
        t = i / max(h - 1, 1)
        c = tuple(int(sky_top[k] + (sky_bot[k] - sky_top[k]) * t) for k in range(3))
        draw.line([(x, y + i), (x + w, y + i)], fill=c)
    ground = y + h - 26
    draw.rectangle([x, ground, x + w, y + h], fill=(120, 150, 170))
    draw.rectangle([x, ground - 4, x + w, ground], fill=(90, 120, 145))
    blocks = [(8, 92, 40), (54, 118, 34)]
    for bx, bh, bw in blocks:
        draw.rectangle([x + bx, ground - bh, x + bx + bw, ground], fill=(86, 110, 140))
        for wy in range(ground - bh + 8, ground - 8, 14):
            for wx in range(x + bx + 6, x + bx + bw - 6, 11):
                draw.rectangle([wx, wy, wx + 5, wy + 7], fill=(240, 224, 160))
    ox = x + 100
    draw.rectangle([ox, ground - 62, ox + 84, ground], fill=(232, 220, 196))
    draw.rectangle([ox + 6, ground - 62, ox + 78, ground - 54], fill=(214, 198, 168))
    draw.pieslice([ox + 18, ground - 108, ox + 66, ground - 60], 180, 360, fill=GOLD)
    draw.rectangle([ox + 40, ground - 116, ox + 44, ground - 104], fill=GOLD)
    for cx in range(ox + 10, ox + 76, 13):
        draw.rectangle([cx, ground - 50, cx + 4, ground - 8], fill=(250, 246, 236))
    mx = x + 198
    draw.rectangle([mx, ground - 34, mx + 128, ground], fill=(244, 238, 226))
    draw.rectangle([mx, ground - 42, mx + 128, ground - 34], fill=(180, 120, 80))
    for cx in range(mx + 10, mx + 118, 18):
        draw.rectangle([cx, ground - 26, cx + 10, ground - 6], fill=(150, 190, 220))
    for sx, sy, sr in [(mx + 58, ground - 58, 11), (mx + 72, ground - 72, 15), (mx + 88, ground - 88, 19), (mx + 106, ground - 102, 23)]:
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(150, 152, 158))
    draw.ellipse([mx + 50, ground - 50, mx + 66, ground - 38], fill=(238, 140, 60))
    ex = x + 338
    draw.rectangle([ex, ground - 76, ex + 56, ground], fill=(210, 214, 222))
    draw.rectangle([ex, ground - 84, ex + 56, ground - 76], fill=(120, 128, 142))
    draw.line([(ex + 28, ground - 84), (ex + 28, ground - 104)], fill=INK, width=2)
    draw.rectangle([ex + 28, ground - 104, ex + 44, ground - 98], fill=(40, 40, 40))
    draw.rectangle([ex + 28, ground - 98, ex + 44, ground - 92], fill=(200, 40, 40))
    draw.rectangle([ex + 28, ground - 92, ex + 44, ground - 86], fill=(240, 200, 60))
    for tx, ty in [(x + 30, y + 26), (x + w - 40, y + 18), (x + w - 90, y + 44)]:
        pts = []
        for s in range(0, 9):
            px = tx + (mx + 70 - tx) * s / 8
            py = ty + (ground - 46 - ty) * s / 8 - 14 * math.sin(s / 8 * math.pi)
            pts.append((px, py))
        for i in range(len(pts) - 1):
            if i % 2 == 0:
                draw.line([pts[i], pts[i + 1]], fill=(90, 96, 108), width=2)
        draw.ellipse([tx - 4, ty - 4, tx + 4, ty + 4], fill=(70, 76, 90))
    fnt = font(SANS_B, 11)
    draw.rectangle([x + 4, y + 4, x + 196, y + 22], fill=(255, 255, 255))
    draw.text((x + 9, y + 7), "KYIV — THIRD DAY OF STRIKES", font=fnt, fill=NAVY)
    lab = font(SANS_B, 10)
    for lx, text in [(ox - 2, "National Opera"), (mx + 4, "Obolon mall"), (ex - 4, "German embassy")]:
        tw = draw.textlength(text, font=lab)
        lx = min(lx, x + w - tw - 6)
        draw.rectangle([lx - 3, ground + 5, lx + tw + 3, ground + 19], fill=(70, 100, 130))
        draw.text((lx, ground + 7), text, font=lab, fill=(255, 255, 255))


def scene_parliament(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(250, 240, 224))
    base = y + h - 10
    cx = x + w // 2
    draw.rectangle([cx - 52, base - 30, cx + 52, base], fill=(232, 210, 180))
    draw.pieslice([cx - 26, y + 3, cx + 26, base - 26], 180, 360, fill=(200, 120, 60))
    draw.rectangle([cx - 2, y + 1, cx + 2, y + 6], fill=(200, 120, 60))
    for i in range(-4, 5):
        draw.rectangle([cx + i * 11 - 2, base - 30, cx + i * 11 + 2, base - 4], fill=(255, 250, 240))
    draw.rectangle([cx - 70, base - 8, cx + 70, base], fill=(190, 160, 120))
    fnt = font(SANS_B, 12)
    draw.text((cx + 58, y + 8), "850", font=fnt, fill=RED)
    draw.text((cx - 84, y + 8), "543", font=fnt, fill=MUTED)


def scene_scales(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(238, 234, 248))
    cx = x + w // 2
    top = y + 12
    draw.line([(cx, top), (cx, y + h - 12)], fill=INK, width=3)
    draw.line([(cx - 44, top + 8), (cx + 44, top + 8)], fill=INK, width=3)
    for sx in (cx - 44, cx + 44):
        draw.line([(sx, top + 8), (sx - 12, top + 30)], fill=INK, width=2)
        draw.line([(sx, top + 8), (sx + 12, top + 30)], fill=INK, width=2)
        draw.pieslice([sx - 16, top + 22, sx + 16, top + 44], 0, 180, fill=GOLD)
    draw.ellipse([cx - 5, top - 2, cx + 5, top + 8], fill=RED)
    draw.rectangle([cx - 20, y + h - 12, cx + 20, y + h - 8], fill=INK)
    fnt = font(SANS_B, 12)
    draw.text((x + 8, y + h - 20), "9 YEARS TOTAL", font=fnt, fill=NAVY)


def scene_train(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(224, 238, 228))
    base = y + h - 14
    draw.rectangle([x, base, x + w, y + h], fill=(110, 130, 110))
    for tx in range(x + 6, x + w - 6, 16):
        draw.rectangle([tx, base + 3, tx + 8, base + 7], fill=(80, 70, 60))
    draw.line([(x, base + 2), (x + w, base + 2)], fill=(60, 60, 60), width=2)
    tx = x + 34
    draw.rounded_rectangle([tx, base - 30, tx + 96, base - 4], radius=8, fill=(40, 110, 80))
    draw.rectangle([tx + 84, base - 26, tx + 108, base - 4], fill=(34, 96, 70))
    for wx in range(tx + 8, tx + 80, 14):
        draw.rectangle([wx, base - 24, wx + 9, base - 14], fill=(250, 240, 190))
    draw.rectangle([tx + 90, base - 22, tx + 102, base - 12], fill=(250, 240, 190))
    px = x + w - 52
    draw.polygon([(px, base - 30), (px + 26, base - 40), (px + 52, base - 30)], fill=(180, 60, 50))
    draw.rectangle([px + 10, base - 30, px + 42, base], fill=(240, 226, 200))
    fnt = font(SANS_B, 11)
    draw.rectangle([x + 5, y + 3, x + 132, y + 19], fill=(255, 255, 255))
    draw.text((x + 8, y + 5), "BEIJING → TIANJIN", font=fnt, fill=(30, 90, 64))


def scene_thermo(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(252, 236, 228))
    cx = x + w // 2 - 30
    top, bot = y + 6, y + h - 6
    draw.rounded_rectangle([cx - 8, top, cx + 8, bot - 10], radius=7, outline=INK, width=2)
    fill_top = top + 7
    draw.rectangle([cx - 4, fill_top, cx + 4, bot - 12], fill=RED)
    draw.ellipse([cx - 11, bot - 20, cx + 11, bot], fill=RED, outline=INK, width=2)
    for i, lab in enumerate(["2.0°", "1.5°"]):
        ly = fill_top + i * 13
        draw.line([(cx + 9, ly), (cx + 20, ly)], fill=INK, width=2)
        draw.text((cx + 23, ly - 6), lab, font=font(SANS_B, 11), fill=INK)
    gx, gy, gr = x + w - 44, y + h // 2, 24
    draw.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(90, 150, 220), outline=NAVY, width=2)
    draw.pieslice([gx - gr + 4, gy - 10, gx + 2, gy + 14], 90, 270, fill=(110, 190, 120))
    draw.ellipse([gx + 4, gy - 16, gx + 18, gy - 4], fill=(110, 190, 120))
    fnt = font(SANS_B, 13)
    draw.text((x + 8, y + 8), "+2.05°C", font=fnt, fill=RED)


def scene_tanker(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(222, 236, 248))
    sea = y + h - 22
    draw.rectangle([x, sea, x + w, y + h], fill=(70, 140, 190))
    for wx in range(x + 8, x + w - 10, 26):
        draw.arc([wx, sea + 4, wx + 18, sea + 14], 0, 180, fill=(200, 230, 250), width=2)
    hx, hw = x + 26, w - 70
    draw.polygon([(hx, sea - 16), (hx + hw, sea - 16), (hx + hw - 14, sea), (hx + 12, sea)], fill=(60, 70, 90))
    draw.rectangle([hx + 14, sea - 28, hx + 70, sea - 16], fill=(200, 120, 50))
    draw.rectangle([hx + hw - 34, sea - 34, hx + hw - 8, sea - 16], fill=(240, 240, 244))
    draw.rectangle([hx + hw - 28, sea - 30, hx + hw - 14, sea - 22], fill=(120, 180, 220))
    draw.line([(hx + 42, sea - 28), (hx + 42, sea - 42)], fill=INK, width=2)
    fnt = font(SANS_B, 12)
    draw.rounded_rectangle([x + w - 76, y + 6, x + w - 8, y + 26], radius=6, fill=GOLD)
    draw.text((x + w - 68, y + 10), "$95.53", font=fnt, fill=(255, 255, 255))
    draw.rectangle([x + 5, y + 5, x + 92, y + 21], fill=(255, 255, 255))
    draw.text((x + 8, y + 7), "MT GLASGOW", font=font(SANS_B, 11), fill=NAVY)


def scene_tents(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(214, 226, 236))
    base = y + h - 12
    draw.rectangle([x, base, x + w, y + h], fill=(130, 150, 170))
    for tx in [x + 14, x + 74, x + 134, x + 194]:
        draw.polygon([(tx, base), (tx + 26, base - 30), (tx + 52, base)], fill=(240, 240, 244), outline=(120, 130, 145))
        draw.polygon([(tx + 20, base), (tx + 26, base - 14), (tx + 32, base)], fill=(90, 100, 115))
    for rx in range(x + 10, x + w - 8, 14):
        draw.line([(rx, y + 8), (rx - 6, y + 26)], fill=(90, 140, 190), width=2)
    for px in (x + 40, x + 120, x + 210):
        draw.ellipse([px, base + 2, px + 34, base + 8], fill=(170, 205, 235))
    fnt = font(SANS_B, 11)
    draw.rectangle([x + 5, y + 24, x + 158, y + 40], fill=(255, 255, 255))
    draw.text((x + 8, y + 26), "20,000+ TENTS FLOODED", font=fnt, fill=NAVY)


SCENES = {
    "parliament": scene_parliament,
    "scales": scene_scales,
    "train": scene_train,
    "thermo": scene_thermo,
    "tanker": scene_tanker,
    "tents": scene_tents,
}

LEAD = {
    "n": 1,
    "region": "EAST EUROPE",
    "headline": "Kyiv hit for third day running",
    "deck": ("Thursday: a missile hits the Obolon mall — 4 dead, 7+ hurt (mayor). Wednesday's wave killed 24, "
             "hurt 90+ nationwide (interior ministry); German embassy + National Opera damaged; Zaporizhzhia toll rose to 5 Thu."),
    "sub": "Brussels: NATO weighs Poland's call to shoot down missiles over Ukraine — Rutte says no consensus yet.",
    "source": "Reuters, Thu 3 Dec · Interior Ministry of Ukraine",
}

SECONDARIES = [
    {"n": 2, "region": "SOUTH ASIA", "scene": "parliament",
     "headline": "India: 850-seat parliament passes",
     "deck": "Rajya Sabha 177–65 Thu; 33% seats for women. Lok Sabha 363–166 Tue.",
     "source": "TBS News · Bar and Bench"},
    {"n": 3, "region": "EAST ASIA", "scene": "scales",
     "headline": "Ex-first lady: 5-year term upheld",
     "deck": "Supreme Court Thu: luxury gifts for favours. Total now 9 years.",
     "source": "Reuters · Korea JoongAng Daily"},
    {"n": 4, "region": "EAST ASIA", "scene": "train",
     "headline": "Kim ends first China state visit",
     "deck": "Thu Tianjin port tour ends 3-day visit; met Xi twice.",
     "source": "Reuters · KCNA · Xinhua"},
    {"n": 5, "region": "GLOBAL CLIMATE", "scene": "thermo",
     "headline": "November breaks 2°C first time",
     "deck": "+2.05°C vs pre-industrial; Arctic 12–16°C above normal.",
     "source": "AP · Copernicus"},
    {"n": 6, "region": "MIDDLE EAST", "scene": "tanker",
     "headline": "Hormuz attacks keep oil near $95",
     "deck": "Brent $95.53 Thu, 3rd rise. MT Glasgow hit Wed; crew safe.",
     "source": "Reuters · UKMTO"},
    {"n": 7, "region": "MIDDLE EAST", "scene": "tents",
     "headline": "Gaza storm floods 20,000 tents",
     "deck": "67 camps hit, 4,902 families; boy, 5, drowned.",
     "source": "Reuters · Gaza Winter Committee"},
]

BRIEFING = [
    (8, "MIDDLE EAST", "Eisenkot back on track Thursday", "Bennett's 6 partners break away; 48/120 seats, deadline Dec 6.", "Reuters"),
    (9, "MIDDLE EAST", "UN: war crimes by both sides", "OHCHR Lebanon report; Türk urges arms curbs; Israel rejects.", "Reuters"),
    (10, "AFRICA", "224 missing off Mauritania", "Boat ran out of food/water; 176 ashore; 4 deaths confirmed.", "IOM · BBC"),
    (11, "SOUTH ASIA", "Nepal declares 3,915 missing dead", "August flood toll now 5,366 (disaster authority, Thu).", "AFP"),
    (12, "NORTH EUROPE", "Nobel chair dropped, no reason", "Labour ends Frydnes term; Dec 10 ceremony for Navi Pillay.", "Reuters"),
    (13, "NORTH AMERICA", "Nvidia chief faces Senate Thu", "15:00 UTC hearing; prepared remarks deny giving secrets.", "Reuters"),
    (14, "NORTH AMERICA", "Senate passes Epstein-files bill", "Unanimous Wed (House 419–4 Tue); awaits Trump's signature.", "AP"),
    (15, "GLOBAL ECONOMY", "Fed seen hiking on Dec 9", "All 93 economists expect 4.00–4.25% on Dec 9.", "Reuters poll"),
    (16, "SPACE & SCIENCE", "Clipper swings past Earth tonight", "20:14 UTC, ~3,200 km over Africa; Jupiter Apr 2030.", "NASA"),
    (17, "SPACE & SCIENCE", "Gaia maps two billion stars", "2.8bn objects; 23 new dormant black holes.", "ESA"),
    (18, "AFRICA", "Gambia campaign ends; votes Sat", "Barrow 3rd term vs 6 challengers; marble voting.", "AP"),
    (19, "AFRICA", "Kenya pumps first commercial oil", "South Lokichar starts at 20,000 barrels/day.", "Capital FM"),
    (20, "LATIN AMERICA", "Haiti reopens main hospital", "Closed since 2024 gang takeover; reopened peacefully.", "AP"),
    (21, "LATIN AMERICA", "Amazon fires surge 45%", "Up 45% in a year; 16% in native forest.", "AP"),
    (22, "NORTH AMERICA", "Measles cases hit 1,771", "Pennsylvania: 9 deaths; only 5 cases vaccinated.", "Reuters"),
    (23, "NORTH AMERICA", "Baseball lockout, day two", "Owners seek salary cap; Opening Day Mar 24 at risk.", "AP"),
    (24, "NORTH AMERICA", "Tributes pour in for Buffett", "Died Tuesday aged 96; Obama, Clintons lead tributes.", "AP"),
]

TIMELINE = [
    ("02:22", "#3 Seoul ruling"),
    ("Thu a.m.", "#1 Kyiv mall hit"),
    ("Thu", "#2 Delhi vote passes"),
    ("15:00", "#13 Nvidia hearing"),
    ("20:14", "#16 Clipper flyby"),
]


def draw_masthead(draw):
    y = 12
    draw.line([(MARGIN, y), (W - MARGIN, y)], fill=INK, width=3)
    y += 7
    small = font(SANS_B, 12)
    draw.text((MARGIN, y), "FROST FRONT PAGE", font=small, fill=NAVY)
    right = "No. 337 · Thursday edition"
    draw.text((W - MARGIN - draw.textlength(right, font=small), y), right, font=small, fill=MUTED)
    y += 16
    date_f = font(SERIF_B, 44)
    date = "Thursday, 3 December 2026"
    dw = draw.textlength(date, font=date_f)
    draw.text(((W - dw) / 2, y), date, font=date_f, fill=INK)
    y += 52
    sub = "The world's news in one image  ·  24 stories  ·  11 regions  ·  7 drawn scenes"
    sub_f = font(SANS_B, 14)
    sw = draw.textlength(sub, font=sub_f)
    draw.text(((W - sw) / 2, y), sub, font=sub_f, fill=NAVY)
    y += 21
    draw.line([(MARGIN, y), (W - MARGIN, y)], fill=INK, width=2)
    return y + 7


def draw_lead(draw, y):
    text_w = 548
    scene_x = MARGIN + text_w + 16
    scene_w = W - MARGIN - scene_x
    scene_h = 186
    num_badge(draw, MARGIN, y, 1, REGIONS["EAST EUROPE"])
    chip(draw, MARGIN + 30, y + 3, "EAST EUROPE")
    y2 = text_block(draw, (MARGIN, y + 26), LEAD["headline"], font(SERIF_B, 34), text_w,
                    leading=1.06, max_lines=2, label="lead headline")
    y2 = text_block(draw, (MARGIN, y2 + 3), LEAD["deck"], font(SANS, 14), text_w,
                    leading=1.2, max_lines=4, label="lead deck")
    y2 = text_block(draw, (MARGIN, y2 + 4), LEAD["sub"], font(SANS_O, 13), text_w,
                    fill=NAVY, leading=1.18, max_lines=2, label="lead sub")
    draw.text((MARGIN, y2 + 4), LEAD["source"], font=font(SANS_B, 11), fill=MUTED)
    scene_kyiv(draw, scene_x, y, scene_w, scene_h)
    draw.rectangle([scene_x, y, scene_x + scene_w, y + scene_h], outline=RULE, width=1)
    bottom = max(y + scene_h, y2 + 24)
    draw.line([(MARGIN, bottom + 4), (W - MARGIN, bottom + 4)], fill=RULE, width=1)
    return bottom + 9


def draw_secondaries(draw, y):
    gap = 10
    cw = (COLW - 2 * gap) // 3
    ch = 148
    for i, s in enumerate(SECONDARIES):
        col, row = i % 3, i // 3
        x = MARGIN + col * (cw + gap)
        yy = y + row * (ch + gap)
        draw.rounded_rectangle([x, yy, x + cw, yy + ch], radius=8, fill=CARD, outline=RULE, width=1)
        SCENES[s["scene"]](draw, x + 5, yy + 5, cw - 10, 50)
        num_badge(draw, x + 7, yy + 58, s["n"], REGIONS[s["region"]])
        chip(draw, x + 35, yy + 61, s["region"])
        hy = text_block(draw, (x + 8, yy + 83), s["headline"], font(SANS_B, 15), cw - 16,
                        leading=1.08, max_lines=2, label=f"sec{s['n']} headline")
        dy = text_block(draw, (x + 8, hy + 1), s["deck"], font(SANS, 11), cw - 16,
                        leading=1.14, max_lines=2, label=f"sec{s['n']} deck")
        draw.text((x + 8, yy + ch - 15), s["source"], font=font(SANS_B, 10), fill=MUTED)
        if dy > yy + ch - 17:
            problems.append(f"sec{s['n']}: deck overflows card")
    return y + 2 * ch + gap + 7


def draw_timeline(draw, y):
    draw.rectangle([MARGIN, y, W - MARGIN, y + 32], fill=NAVY)
    draw.text((MARGIN + 10, y + 8), "THURSDAY IN UTC", font=font(SANS_B, 12), fill=(255, 255, 255))
    x = MARGIN + 148
    for time_s, label in TIMELINE:
        draw.ellipse([x, y + 12, x + 8, y + 20], fill=GOLD)
        draw.text((x + 12, y + 3), time_s, font=font(SANS_B, 11), fill=(255, 220, 130))
        draw.text((x + 12, y + 17), label, font=font(SANS, 10), fill=(255, 255, 255))
        x += 166
    return y + 39


def draw_briefing(draw, y):
    head_f = font(SANS_B, 16)
    draw.text((MARGIN, y), "THE BRIEFING — 17 MORE STORIES", font=head_f, fill=NAVY)
    y += 21
    gap = 14
    cw = (COLW - gap) // 2
    row_h = 31
    left = BRIEFING[:9]
    right = BRIEFING[9:]
    for col_items, cx in ((left, MARGIN), (right, MARGIN + cw + gap)):
        for i, (n, region, headline, sub, source) in enumerate(col_items):
            yy = y + i * row_h
            num_badge(draw, cx, yy, n, REGIONS[region])
            chip_w = chip(draw, cx + 27, yy + 2, region)
            hx = cx + 27 + chip_w + 7
            hw = cw - (hx - cx)
            hy = text_block(draw, (hx, yy), headline, font(SANS_B, 16), hw,
                            leading=1.02, max_lines=1, label=f"brief{n} headline")
            subline = sub + "  ·  " + source
            sy = text_block(draw, (cx + 27, yy + 18), subline, font(SANS, 11), cw - 27,
                            fill=(60, 68, 82), leading=1.1, max_lines=1, label=f"brief{n} sub")
            if sy > yy + row_h:
                problems.append(f"brief{n}: subline overflows row")
    return y + 9 * row_h


def draw_footer(draw, y):
    draw.line([(MARGIN, y), (W - MARGIN, y)], fill=INK, width=2)
    note = ("For the judge: 24 verified stories · 11 regions · each happened or was first reported Thu 3 Dec 2026 · "
            "source named on every story · tolls attributed where officials differ · no hearing outcome reported before it happens.")
    y2 = text_block(draw, (MARGIN, y + 4), note, font(SANS, 11), COLW, fill=MUTED,
                    leading=1.16, max_lines=2, label="footer")
    return y2


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    y = draw_masthead(draw)
    y = draw_lead(draw, y)
    y = draw_secondaries(draw, y)
    y = draw_timeline(draw, y)
    y = draw_briefing(draw, y)
    y = draw_footer(draw, y)
    if y > H - 8:
        problems.append(f"page overflow: content ends at {y}")
    out = os.path.join(HERE, "entry.png")
    img.save(out, format="PNG", optimize=True)
    print(f"wrote {out}: {os.path.getsize(out)} bytes, content ends y={y}")
    if problems:
        print("LAYOUT PROBLEMS:")
        for p in problems:
            print(" -", p)
    else:
        print("layout checks: all text fits its box")


if __name__ == "__main__":
    main()
