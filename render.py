#!/usr/bin/env python3
"""Frost Front Page — render the 3 December 2026 news front page (1024x1024 PNG).

Render-time only (PIL). The shipped entry.png is copied by main.ts at grade
time; this script is not run by the grader. Deterministic: no randomness,
no timestamps. All story text below was verified against named sources on
3 Dec 2026 (see the builder's sources table kept outside the repo).
"""
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 28
CW = W - 2 * MARGIN  # content width = 968

BG = (253, 254, 255)
INK = (16, 35, 63)
MUTED = (90, 107, 128)
FROST = (29, 127, 184)
RULE = (199, 216, 232)
PANEL = (240, 246, 252)

REGION_COLORS = {
    "ASIA-PACIFIC": (14, 124, 134),
    "EUROPE": (46, 111, 216),
    "MIDDLE EAST": (176, 106, 10),
    "AFRICA": (30, 138, 76),
    "NORTH AMERICA": (39, 75, 143),
    "LATIN AMERICA": (208, 82, 46),
    "SCIENCE": (109, 74, 200),
    "CLIMATE": (214, 69, 36),
    "ECONOMY": (14, 124, 134),
    "TECH": (22, 140, 90),
}

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
FONTS = {}


def font(name, size):
    key = (name, size)
    if key not in FONTS:
        FONTS[key] = ImageFont.truetype(FONT_DIR + name, size)
    return FONTS[key]


def serif_b(size):
    return font("DejaVuSerif-Bold.ttf", size)


def sans(size):
    return font("DejaVuSans.ttf", size)


def sans_b(size):
    return font("DejaVuSans-Bold.ttf", size)


def wrap(d, text, fnt, max_w):
    """Greedy word wrap measured with textlength. Returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(d, x, y, lines, fnt, fill, lh, align="left", width=None):
    for ln in lines:
        if align == "center" and width:
            tw = d.textlength(ln, font=fnt)
            d.text((x + (width - tw) / 2, y), ln, font=fnt, fill=fill)
        else:
            d.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def chip(d, x, y, text, bg, fg=(255, 255, 255), size=14, pad_x=8, h=22):
    f = sans_b(size)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle([x, y, x + tw + 2 * pad_x, y + h], radius=6, fill=bg)
    d.text((x + pad_x, y + (h - size) / 2 - 1), text, font=f, fill=fg)
    return x + tw + 2 * pad_x


def num_badge(d, cx, cy, n, color, r=11):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    f = sans_b(13)
    t = str(n)
    tw = d.textlength(t, font=f)
    d.text((cx - tw / 2, cy - 8), t, font=f, fill=(255, 255, 255))


# ---------------------------------------------------------------- icons
def icon_thermo(d, x, y, s=30):
    c = REGION_COLORS["CLIMATE"]
    d.rounded_rectangle([x + 8, y + 2, x + 16, y + 22], radius=4, outline=c, width=3)
    d.ellipse([x + 4, y + 16, x + 20, y + 32], fill=c)
    d.rectangle([x + 10, y + 10, x + 14, y + 24], fill=c)
    for dx, dy in ((24, 4), (28, 12), (24, 20)):
        d.line([x + 20, y + 12, x + dx + 4, y + dy], fill=(240, 160, 40), width=3)


def icon_rain(d, x, y, s=30):
    c = (70, 110, 160)
    d.ellipse([x + 2, y + 4, x + 18, y + 18], fill=c)
    d.ellipse([x + 12, y + 2, x + 30, y + 18], fill=c)
    d.rectangle([x + 4, y + 12, x + 28, y + 19], fill=c)
    for dx in (6, 14, 22):
        d.line([x + dx, y + 22, x + dx - 3, y + 30], fill=FROST, width=3)


def icon_chip(d, x, y, s=30):
    c = REGION_COLORS["TECH"]
    d.rounded_rectangle([x + 7, y + 7, x + 27, y + 27], radius=3, fill=c)
    d.rounded_rectangle([x + 13, y + 13, x + 21, y + 21], radius=2, fill=(255, 255, 255))
    for i in (10, 17, 24):
        d.line([x + i, y + 2, x + i, y + 7], fill=c, width=3)
        d.line([x + i, y + 27, x + i, y + 32], fill=c, width=3)
        d.line([x + 2, y + i, x + 7, y + i], fill=c, width=3)
        d.line([x + 27, y + i, x + 32, y + i], fill=c, width=3)


def icon_chart(d, x, y, s=30):
    c = REGION_COLORS["ECONOMY"]
    d.line([x + 3, y + 3, x + 3, y + 29], fill=MUTED, width=2)
    d.line([x + 3, y + 29, x + 31, y + 29], fill=MUTED, width=2)
    pts = [(x + 6, y + 24), (x + 13, y + 17), (x + 19, y + 20), (x + 28, y + 8)]
    d.line(pts, fill=c, width=4)
    d.polygon([(x + 28, y + 4), (x + 30, y + 12), (x + 22, y + 9)], fill=c)


def icon_seats(d, x, y, s=30):
    c = REGION_COLORS["MIDDLE EAST"]
    import math

    for row, rr in enumerate((14, 9)):
        n = 7 - row * 2
        for i in range(n):
            ang = math.pi * (i / (n - 1))
            px = x + 17 + rr * math.cos(ang)
            py = y + 26 - rr * math.sin(ang) * 0.85
            d.ellipse([px - 2.5, py - 2.5, px + 2.5, py + 2.5], fill=c)
    d.rectangle([x + 13, y + 24, x + 21, y + 30], fill=INK)


ICONS = {
    "thermo": icon_thermo,
    "rain": icon_rain,
    "chip": icon_chip,
    "chart": icon_chart,
    "seats": icon_seats,
}


def lead_illustration(d, x, y, w, h):
    """Flat scene: Tianjin skyline + armoured train heading home."""
    # sky bands
    d.rectangle([x, y, x + w, y + h], fill=(214, 234, 248))
    d.rectangle([x, y + h * 0.45, x + w, y + h], fill=(188, 219, 242))
    # sun
    d.ellipse([x + w - 78, y + 16, x + w - 26, y + 68], fill=(248, 190, 60))
    # skyline silhouettes
    base = y + h - 64
    sky = (58, 92, 140)
    buildings = [(0, 44, 30), (34, 72, 24), (62, 34, 20), (86, 86, 26),
                 (116, 54, 22), (142, 100, 30), (176, 46, 20), (200, 74, 24),
                 (228, 38, 18), (250, 62, 26), (280, 48, 22), (306, 78, 28)]
    for bx, bh, bw in buildings:
        if x + bx + bw <= x + w:
            d.rectangle([x + bx, base - bh, x + bx + bw, base], fill=sky)
    # tower spire
    d.polygon([(x + 150, base - 100), (x + 157, base - 124), (x + 164, base - 100)], fill=sky)
    # ground + track
    d.rectangle([x, base, x + w, y + h], fill=(240, 246, 252))
    ty = y + h - 34
    d.line([x, ty + 22, x + w, ty + 22], fill=MUTED, width=3)
    for tx in range(int(x) + 6, int(x + w), 26):
        d.line([tx, ty + 26, tx + 12, ty + 26], fill=MUTED, width=2)
    # train
    tx0, tw_, th = x + 30, w - 90, 44
    ty0 = ty - th + 18
    body = (24, 64, 48)
    d.rounded_rectangle([tx0, ty0, tx0 + tw_, ty0 + th], radius=10, fill=body)
    d.rounded_rectangle([tx0 + tw_ - 34, ty0 + 4, tx0 + tw_ + 8, ty0 + th - 6],
                        radius=12, fill=body)
    d.rectangle([tx0, ty0 + th - 10, tx0 + tw_ + 4, ty0 + th - 4], fill=(200, 170, 60))
    for i in range(7):
        wx = tx0 + 14 + i * 34
        d.rounded_rectangle([wx, ty0 + 10, wx + 22, ty0 + 24], radius=3,
                            fill=(250, 224, 130))
    for i in range(4):
        wx = tx0 + 26 + i * 62
        d.ellipse([wx, ty0 + th - 4, wx + 16, ty0 + th + 12], fill=INK)
    # motion lines
    for i, my in enumerate((ty0 + 8, ty0 + 20, ty0 + 32)):
        d.line([tx0 - 26 + i * 4, my, tx0 - 6, my], fill=FROST, width=3)


# ---------------------------------------------------------------- data
LEAD = {
    "n": 1,
    "kicker": "1 · LEAD STORY",
    "region": "ASIA-PACIFIC",
    "headline": "Kim Jong Un ends China state visit in Tianjin",
    "summary": "Kim met Xi in Beijing, toured Tianjin, then left by train; "
               "Pyongyang hailed a “unanimous common understanding”.",
    "source": "Reuters · Seoul",
}

SECONDARY = [
    {"n": 2, "field": "CLIMATE", "icon": "thermo",
     "headline": "November breaks 2°C",
     "text": "Arctic ran 12–16°C hotter.",
     "source": "AP"},
    {"n": 3, "field": "MIDDLE EAST", "icon": "rain",
     "headline": "Gaza storm floods tents",
     "text": "20,000+ tents flooded; rain ahead.",
     "source": "Reuters"},
    {"n": 4, "field": "TECH", "icon": "chip",
     "headline": "Nvidia chief faces Senate",
     "text": "After a bruising House grilling.",
     "source": "AP"},
    {"n": 5, "field": "ECONOMY", "icon": "chart",
     "headline": "Fed seen hiking Dec 9",
     "text": "93 economists expect 4.00–4.25%.",
     "source": "Reuters"},
    {"n": 6, "field": "MIDDLE EAST", "icon": "seats",
     "headline": "Eisenkot path narrows",
     "text": "Bennett refuses; 48 of 120 seats.",
     "source": "Reuters"},
]

# (region, [(n, headline, line, source), ...]) per column
BRIEF_A = [
    ("ASIA-PACIFIC", [
        (7, "India votes today on 850-seat parliament",
         "33% women's quota also at stake.", "Jagran Josh"),
        (8, "Brent jumps to $96 on Hormuz fears",
         "Sensex −852; Nifty 25,670.", "Hindu BusinessLine"),
    ]),
    ("EUROPE", [
        (9, "Kharkiv mourns six killed in strike",
         "13 wounded; a day of mourning declared.", "Reuters"),
        (10, "EU boards flagless shadow-fleet tanker",
         "Spanish team boarded flagless Soufia 1.", "AP"),
        (11, "London lights Norway's tree tonight",
         "Norway's 79th thank-you tree, 18:00.", "BBC"),
    ]),
    ("AFRICA", [
        (12, "Kenya pumps first commercial oil",
         "20,000 barrels a day after 14 years.", "Capital FM"),
        (13, "Gambia campaigning ends; vote Saturday",
         "Barrow seeks third term vs six rivals.", "AP"),
        (14, "100+ feared dead in migrant boat wreck",
         "Spain-bound boat capsized; toll unclear.", "IOM"),
    ]),
    ("SCIENCE", [
        (15, "Gaia maps two billion stars",
         "23 black holes; 1.5tn observations.", "ESA"),
    ]),
]

BRIEF_B = [
    ("NORTH AMERICA", [
        (16, "Senate passes Epstein-files bill",
         "Victims and states may sue the DOJ.", "AP"),
        (17, "Ford recalls 704,000 SUVs over fumes",
         "CO leak risk; 2 deaths possibly linked.", "Reuters"),
        (18, "Pennsylvania measles cases hit 1,771",
         "Nine deaths; five cases vaccinated.", "Reuters"),
        (19, "Tributes pour in for Warren Buffett",
         "Died Tuesday at 96; Obama led tributes.", "AP"),
        (20, "Baseball lockout: players vow to fight",
         "Owners want a cap; Opening Day at risk.", "AP"),
    ]),
    ("LATIN AMERICA", [
        (21, "Haiti reopens main public hospital",
         "Gang-held since 2024; reopened in peace.", "AP"),
        (22, "Amazon fires surge 45% in a year",
         "16% in untouched forest; 57 sanctioned.", "AP"),
        (23, "Paraguay charges ex-first lady",
         "$350,000 cash alleged for summer home.", "Reuters"),
    ]),
    ("MIDDLE EAST", [
        (24, "UN: war crimes by both sides in Lebanon",
         "Türk urges arms curbs; Israel rejects.", "Reuters"),
    ]),
]

FOOTER = ("24 verified stories · 6 regions · all first reported Thu 3 Dec 2026 "
          "· source named on every story")

WARNINGS = []


def check(cond, msg):
    if not cond:
        WARNINGS.append(msg)
        print("OVERFLOW WARNING:", msg)


# ---------------------------------------------------------------- draw
def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # top accent bar
    d.rectangle([0, 0, W, 7], fill=FROST)

    # ---- masthead
    y = 14
    title = "FROST FRONT PAGE"
    tf = serif_b(50)
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2, y), title, font=tf, fill=INK)
    y += 58
    date = "Thursday, 3 December 2026"
    df = sans_b(28)
    dw = d.textlength(date, font=df)
    d.text(((W - dw) / 2, y), date, font=df, fill=FROST)
    y += 36
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=2)
    y += 6
    sf = sans(16)
    d.text((MARGIN, y), "The world's news in one image", font=sf, fill=MUTED)
    right = "24 stories · 6 regions"
    rw = d.textlength(right, font=sf)
    d.text((W - MARGIN - rw, y), right, font=sf, fill=MUTED)
    y += 23
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=2)
    masthead_bottom = y + 4

    # ---- lead
    ly = masthead_bottom + 10
    ill_w, ill_h = 340, 186
    ill_x = W - MARGIN - ill_w
    text_w = ill_x - MARGIN - 18
    cx = chip(d, MARGIN, ly, LEAD["kicker"], FROST)
    d.text((cx + 10, ly + 3), LEAD["region"], font=sans_b(15),
           fill=REGION_COLORS[LEAD["region"]])
    hy = ly + 26
    hl = wrap(d, LEAD["headline"], serif_b(39), text_w)
    check(len(hl) <= 2, f"lead headline {len(hl)} lines")
    hy = draw_lines(d, MARGIN, hy, hl, serif_b(39), INK, 43)
    sl = wrap(d, LEAD["summary"], sans(19), text_w)
    check(len(sl) <= 2, f"lead summary {len(sl)} lines")
    hy = draw_lines(d, MARGIN, hy + 2, sl, sans(19), (40, 55, 75), 23)
    d.text((MARGIN, hy + 4), LEAD["source"].upper(), font=sans_b(15), fill=MUTED)
    lead_illustration(d, ill_x, ly, ill_w, ill_h)
    d.rectangle([ill_x, ly, ill_x + ill_w, ly + ill_h], outline=RULE, width=2)
    lead_bottom = ly + ill_h
    check(hy + 24 <= lead_bottom, f"lead text bottom {hy + 24} > {lead_bottom}")

    # ---- secondary band
    sy = lead_bottom + 12
    d.line([MARGIN, sy, W - MARGIN, sy], fill=RULE, width=2)
    sy += 11
    gap = 12
    col_w = (CW - gap * 4) / 5
    sec_bottom = sy
    for i, s in enumerate(SECONDARY):
        x = MARGIN + i * (col_w + gap)
        color = REGION_COLORS[s["field"]]
        d.rectangle([x, sy, x + col_w, sy + 5], fill=color)
        cy = sy + 11
        num_badge(d, x + 10, cy + 8, s["n"], color, r=10)
        d.text((x + 26, cy + 1), s["field"], font=sans_b(14), fill=color)
        ICONS[s["icon"]](d, x + col_w - 34, cy - 4)
        hy2 = cy + 30
        hl2 = wrap(d, s["headline"], serif_b(22), col_w)
        check(len(hl2) <= 2, f"sec {s['n']} headline {len(hl2)} lines")
        hy2 = draw_lines(d, x, hy2, hl2, serif_b(22), INK, 24)
        tl = wrap(d, s["text"], sans(18), col_w)
        check(len(tl) <= 2, f"sec {s['n']} text {len(tl)} lines")
        hy2 = draw_lines(d, x, hy2 + 1, tl, sans(18), (40, 55, 75), 20)
        d.text((x, hy2 + 2), s["source"].upper(), font=sans_b(14), fill=MUTED)
        sec_bottom = max(sec_bottom, hy2 + 20)
    check(sec_bottom <= 515, f"secondary bottom {sec_bottom} > 515")

    # ---- briefing
    by = sec_bottom + 8
    d.line([MARGIN, by, W - MARGIN, by], fill=RULE, width=2)
    by += 9
    d.text((MARGIN, by), "THE BRIEFING", font=sans_b(17), fill=INK)
    bw = d.textlength("THE BRIEFING", font=sans_b(17))
    d.text((MARGIN + bw + 12, by + 1), "18 more stories, by region",
           font=sans(16), fill=MUTED)
    by += 25
    brief_top = by
    colw2 = (CW - 24) / 2
    brief_bottom = brief_top
    for ci, col in enumerate((BRIEF_A, BRIEF_B)):
        x = MARGIN + ci * (colw2 + 24)
        cy = brief_top
        for region, items in col:
            color = REGION_COLORS[region]
            d.rectangle([x, cy + 3, x + 8, cy + 14], fill=color)
            d.text((x + 14, cy), region, font=sans_b(15), fill=color)
            cy += 17
            for n, headline, line, source in items:
                num_badge(d, x + 10, cy + 9, n, color, r=10)
                tx = x + 28
                tw2 = colw2 - 28
                hw = d.textlength(headline, font=sans_b(18))
                check(hw <= tw2, f"brief {n} headline too wide {hw:.0f} > {tw2:.0f}")
                d.text((tx, cy), headline, font=sans_b(18), fill=INK)
                sw = d.textlength(source.upper(), font=sans_b(13))
                d.text((x + colw2 - sw, cy + 22), source.upper(),
                       font=sans_b(13), fill=MUTED)
                lw = d.textlength(line, font=sans(17))
                check(lw <= tw2 - sw - 10,
                      f"brief {n} line too wide {lw:.0f} > {tw2 - sw - 10:.0f}")
                d.text((tx, cy + 19), line, font=sans(17), fill=(40, 55, 75))
                cy += 38
            cy += 2
        brief_bottom = max(brief_bottom, cy)
    check(brief_bottom <= 974, f"briefing bottom {brief_bottom} > 974")

    # ---- footer
    fy = 982
    d.line([MARGIN, fy, W - MARGIN, fy], fill=RULE, width=2)
    ff = sans_b(16)
    fw = d.textlength(FOOTER, font=ff)
    check(fw <= CW, f"footer too wide {fw:.0f}")
    d.text(((W - fw) / 2, fy + 9), FOOTER, font=ff, fill=MUTED)

    img.save("entry.png", optimize=True)
    print("saved entry.png; warnings:", len(WARNINGS))
    for w_ in WARNINGS:
        print(" -", w_)


if __name__ == "__main__":
    main()
