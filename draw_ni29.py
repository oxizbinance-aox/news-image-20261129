#!/usr/bin/env python3
"""NI29 — The World in One Day: Sunday 29 November 2026.
Fresh renderer for news-image-20261129. Template A (v5): masthead serif,
red deck, region pills, UTC timeline, number strip, 3 pictured leads,
10 pictured mids, ALSO without claim letters, small world map, DATE CHECK
+ LEFT OUT. Drawn with PIL only; deterministic (same bytes every run).
"""
import hashlib
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")
LAND = os.path.expanduser("~/workspace/makefun/land-ne110m.geojson")

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (26, 26, 26)
RED = (169, 22, 33)
NAVY = (20, 33, 61)
NAVY2 = (30, 58, 95)
GREY = (110, 108, 100)
LINE = (180, 175, 160)
CARD = (255, 253, 247)
BADGE = {"CONFIRMED": (27, 120, 70), "OFFICIAL": (15, 90, 110),
         "REPORTED": (176, 124, 12), "CLAIM": (169, 22, 33)}

FDIR = "/usr/share/fonts/truetype"
SERIF = os.path.join(FDIR, "liberation/LiberationSerif-Bold.ttf")
SERIF_IT = os.path.join(FDIR, "liberation/LiberationSerif-Italic.ttf")
SERIF_REG = os.path.join(FDIR, "liberation/LiberationSerif-Regular.ttf")
SANS = os.path.join(FDIR, "dejavu/DejaVuSans.ttf")
SANS_B = os.path.join(FDIR, "dejavu/DejaVuSans-Bold.ttf")
SANS_I = os.path.join(FDIR, "dejavu/DejaVuSans-Oblique.ttf")
SANS_C = os.path.join(FDIR, "dejavu/DejaVuSansCondensed.ttf")
SANS_CB = os.path.join(FDIR, "dejavu/DejaVuSansCondensed-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- stories
# (n, region, field, headline, deck, source, badge, chip, kicker-place, lat, lon)
LEADS = [
    (1, "EUROPE", "ELECTION",
     "Spain votes in a snap election",
     "Polls open 09:00 CET: 38.7m voters pick 350 seats. The PP leads "
     "most polls; Vox could nearly double its seats.",
     "BBC", "CONFIRMED", "38.7M VOTERS", "MADRID", 40.42, -3.70),
    (2, "SE ASIA", "WAR",
     "Myanmar strikes kill about 60",
     "Witnesses count three days of airstrikes; 21 die at a wedding in "
     "Moe Bye, among them five children.",
     "Witnesses", "REPORTED", "21 DIE AT A WEDDING", "MOE BYE", 19.65, 97.08),
    (3, "OCEANIA", "HONOUR",
     "Bondi hero takes top bravery award",
     "Ahmed Al-Ahmed, who wrestled a gun from the Bondi Beach attacker, "
     "receives the Cross of Valour.",
     "Reuters", "OFFICIAL", "CROSS OF VALOUR", "SYDNEY", -33.89, 151.27),
]

# (n, region, field, headline, deck, source, badge, chip, place, lat, lon)
MIDS = [
    (4, "EUROPE", "WAR", "Russian drones kill 10 in Ukraine",
     "Seven die in Nizhyn; Moscow claims 1,246 drones downed overnight.",
     "Reuters", "CLAIM", "1,246 CLAIMED", "NIZHYN", 51.05, 31.89),
    (5, "N. AMERICA", "QUAKE", "5.0 quake shakes Los Angeles",
     "Tremor off Manhattan Beach, aftershocks follow; no major damage.",
     "AP", "REPORTED", "MAGNITUDE 5.0", "LOS ANGELES", 33.88, -118.41),
    (6, "EUROPE", "PROTEST", "France marches, turnout falls",
     "44,500 protest nationwide, 12,500 in Paris, over prices and rights.",
     "Reuters", "OFFICIAL", "44,500 MARCH", "PARIS", 48.85, 2.35),
    (7, "MIDDLE EAST", "WAR", "Hamas: Israel tried to kill al-Hayya",
     "Strike hits Gaza City; Hamas says its leader and family survived.",
     "Hamas", "CLAIM", "LEADER SURVIVES", "GAZA CITY", 31.50, 34.55),
    (8, "MIDDLE EAST", "CLAIM", "Iran: drone downed over Hormuz",
     "Tehran claims an enemy drone downed in the strait; no proof shown.",
     "Iran", "CLAIM", "STRAIT OF HORMUZ", "HORMUZ", 26.30, 56.40),
    (9, "EAST ASIA", "QUAKE", "Japan quake injures 22",
     "5.7 tremor hits central Japan at 01:04; windows shatter, trains halt.",
     "JMA", "OFFICIAL", "MAGNITUDE 5.7", "AICHI", 35.18, 136.91),
    (10, "EUROPE", "CYBER", "UK pensions hit by cyberattack",
     "Department confirms a deliberate attack caused the outage; pay goes on.",
     "UK govt", "OFFICIAL", "ATTACK CONFIRMED", "LONDON", 51.50, -0.12),
    (11, "LATIN AMERICA", "DIPLOMACY", "Costa Rica bars UN rapporteur",
     "Francesca Albanese held two nights at San Jose airport, then flies out.",
     "Wires", "REPORTED", "HELD TWO NIGHTS", "SAN JOSE", 9.93, -84.09),
    (12, "OCEANIA", "RUGBY", "New Zealand beat England 26-8",
     "Third-place playoff at Twickenham; a week after losing 37-12.",
     "Verilumia", "CONFIRMED", "26-8 AT TWICKENHAM", "LONDON", 51.45, -0.32),
    (13, "MIDDLE EAST", "F1", "Russell on pole for Qatar GP",
     "Mercedes lock out the front row in Doha; Norris third, 0.48s back.",
     "Verilumia", "CONFIRMED", "POLE IN DOHA", "DOHA", 25.29, 51.53),
]

# (n, region, field, headline, source)
ALSO = [
    (14, "EUROPE", "SPORT", "Davis Cup final today: Italy v Spain, Bologna", "Reuters"),
    (15, "EUROPE", "SPORT", "Everton v Liverpool: derby day at Hill Dickinson", "Sportradar"),
    (16, "EUROPE", "SPORT", "Arsenal v Man City: title-race clash", "Sportradar"),
    (17, "EUROPE", "SPORT", "Brentford 4-0 Man Utd: United thrashed", "Sportradar"),
    (18, "EUROPE", "SPORT", "Ipswich 2-2 Villa: Davis header levels it twice", "TNT Sports"),
    (19, "EUROPE", "SPORT", "Leeds 3-0 Coventry: Longstaff scores twice", "Verilumia"),
    (20, "EUROPE", "SPORT", "Rangers 2-1 Falkirk: retaken penalty wins it", "Verilumia"),
    (21, "S. & C. ASIA", "CHESS", "Gukesh, Sindarov draw Game 4; final level", "Verilumia"),
    (22, "EUROPE", "SPORT", "MotoGP Valencia today: season finale", "Ess. Sports"),
    (23, "N. AMERICA", "SPORT", "Celtics at Spurs today, 21:00 UTC on NBA TV", "Ess. Sports"),
    (24, "N. AMERICA", "SPORT", "Raiders at Browns: Sunday Night Football", "Ess. Sports"),
    (25, "N. AMERICA", "BUSINESS", "AI shoppers hunt deals as holiday sales open", "Reuters"),
    (26, "EUROPE", "MIGRATION", "14 migrants found dead on boat off the Canaries", "Reuters"),
    (27, "SE ASIA", "CRIME", "Philippines: P661m drug seizure at airport", "United News"),
    (28, "SE ASIA", "LABOUR", "Philippines: unions seek P1,200 wage", "United News"),
    (29, "SE ASIA", "ECONOMY", "Philippines: inflation seen at 7.2-8.2%", "United News"),
    (30, "S. & C. ASIA", "POLITICS", "Bangladesh PM: schools free of factionalism", "Daily M. Voice"),
    (31, "S. & C. ASIA", "HEALTH", "Bangladesh: measles deaths reported", "Daily M. Voice"),
    (32, "S. & C. ASIA", "CRIME", "Bangladesh: major jewellery theft in Dhaka", "Daily M. Voice"),
    (33, "SE ASIA", "POLITICS", "Sarawak: GPS wins 29 seats unopposed", "N. Sunday Times"),
    (34, "SE ASIA", "SPORT", "Lai Yong Ren wins world U-15 doubles", "N. Sunday Times"),
    (35, "AFRICA", "POLITICS", "Kenya: Ruto-Tshisekedi thaw ties", "Sunday Nation"),
    (36, "AFRICA", "POLITICS", "Kenya: Sh8.4bn State House refit 'wasteful'", "Sunday Standard"),
    (37, "AFRICA", "ECONOMY", "Tanzania: meat, sugar and fuel prices soar", "Mwananchi"),
    (38, "MIDDLE EAST", "NAVAL", "US disables second ship off Iran, Gulf of Oman", "AP"),
    (39, "MIDDLE EAST", "DIPLOMACY", "Lebanon: UN peacekeepers may stay past year-end", "AP"),
    (40, "MIDDLE EAST", "DEFENCE", "Pakistan, Turkey pledge to back Saudi vs Houthis", "AP"),
    (41, "EUROPE", "DIPLOMACY", "Zelenskyy urges US to press Putin on war", "AP"),
    (42, "N. AMERICA", "MARKETS", "Stocks jump to best week in over a year", "AP"),
    (43, "N. AMERICA", "POLITICS", "Trump calls pre-election GDP figures fake", "AP"),
    (44, "N. AMERICA", "SPORT", "UNC beats NC State 35-6, reaches bowl eligibility", "Verilumia"),
    (45, "MIDDLE EAST", "SHIPPING", "Gulf of Aden hijack ends; crew safe", "Wires"),
    (46, "LATIN AMERICA", "WILDLIFE", "Peru seizes 677 live tarantulas and scorpions", "United News"),
]

REGION_COLOURS = {
    "EUROPE": (169, 22, 33), "MIDDLE EAST": (15, 90, 110),
    "N. AMERICA": (30, 58, 95), "SE ASIA": (196, 96, 10),
    "S. & C. ASIA": (110, 60, 140), "AFRICA": (27, 120, 70),
    "OCEANIA": (120, 72, 20), "LATIN AMERICA": (190, 60, 110),
    "EAST ASIA": (90, 90, 90),
}

NUMBERS = [
    ("38.7M", "SPAIN'S VOTERS"),
    ("60", "KILLED IN MYANMAR"),
    ("1,246", "DRONES: RUSSIA'S CLAIM"),
    ("5.7", "JAPAN QUAKE"),
    ("5.0", "LA QUAKE"),
    ("44,500", "MARCH IN FRANCE"),
]

TIMELINE = [
    ("08:00", "Spain polls open"),
    ("12:30", "MotoGP Valencia"),
    ("14:00", "Davis Cup final"),
    ("16:00", "Qatar GP, Doha"),
    ("19:00", "Spain polls close"),
    ("21:00", "Celtics at Spurs"),
]

LEFT_OUT = ("Kunar blast · Taiwan vote · Macy's parade · Argentina tribunal · "
            "Black Friday $13.1bn · Cloud One breach · Depardieu trial")

# ---------------------------------------------------------------- validators
PROBLEMS = []


def check(cond, msg):
    if not cond:
        PROBLEMS.append(msg)


def text_w(d, s, f):
    return d.textlength(s, font=f)


def wrap(d, s, f, maxw):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def fit_lines(d, s, f, maxw, maxlines, where):
    lines = wrap(d, s, f, maxw)
    check(len(lines) <= maxlines,
          "%s: %d lines > %d for %r" % (where, len(lines), maxlines, s))
    for ln in lines:
        check(d.textlength(ln, font=f) <= maxw,
              "%s: line too wide %r" % (where, ln))
    return lines


def pill(d, x, y, s, f, fg, bg=None, pad=5):
    w_ = d.textlength(s, font=f) + pad * 2
    if bg is not None:
        d.rounded_rectangle([x, y, x + w_, y + f.size + 6], radius=3, fill=bg)
    d.text((x + pad, y + 3), s, font=f, fill=fg)
    return w_


def badge(d, x, y, s):
    f = font(SANS_CB, 11)
    bg = BADGE[s]
    w_ = d.textlength(s, font=f) + 10
    d.rounded_rectangle([x, y, x + w_, y + 15], radius=2, fill=bg)
    d.text((x + 5, y + 2), s, font=f, fill=(255, 255, 255))
    return w_

# ---------------------------------------------------------------- scenes
def sky(d, x, y, w, h, top, bot):
    # banded gradient (14 steps): visually smooth at this size, and the
    # PNG stays small — a per-row gradient costs ~60 KB of entropy.
    bands = 14
    for i in range(bands):
        t = (i + 0.5) / bands
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        y0 = y + i * h // bands
        y1 = y + (i + 1) * h // bands
        d.rectangle([x, y0, x + w, y1], fill=c)


def sun(d, cx, cy, r, col=(255, 214, 90)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    d.ellipse([cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4], outline=col, width=2)


def building(d, x, y, w, h, col, win=(255, 240, 180)):
    d.rectangle([x, y, x + w, y + h], fill=col)
    for wy in range(y + 6, y + h - 4, 9):
        for wx in range(x + 4, x + w - 4, 9):
            d.rectangle([wx, wy, wx + 4, wy + 5], fill=win)


def scene_spain(d, x, y, w, h):
    sky(d, x, y, w, h, (168, 205, 235), (232, 238, 244))
    sun(d, x + w - 26, y + 20, 12)
    d.rectangle([x, y + h - 34, x + w, y + h], fill=(120, 110, 95))
    # parliament: cream block, columns, dome
    bx, bw = x + w // 2 - 52, 104
    d.rectangle([bx, y + 34, bx + bw, y + h - 34], fill=(238, 228, 200))
    d.polygon([(bx + 8, y + 34), (bx + bw // 2, y + 12), (bx + bw - 8, y + 34)],
              fill=(150, 40, 48))
    for cx in range(bx + 12, bx + bw - 8, 16):
        d.rectangle([cx, y + 44, cx + 6, y + h - 40], fill=(120, 105, 80))
    # ballot box, red, with slot
    d.rectangle([x + 16, y + h - 52, x + 52, y + h - 34], fill=(169, 22, 33))
    d.rectangle([x + 22, y + h - 56, x + 46, y + h - 52], fill=(255, 255, 255))
    d.rectangle([x + 24, y + h - 50, x + 44, y + h - 46], fill=(255, 255, 255))
    # Spanish flag stripes
    d.rectangle([x + w - 58, y + h - 50, x + w - 16, y + h - 34], fill=(198, 12, 48))
    d.rectangle([x + w - 58, y + h - 45, x + w - 16, y + h - 39], fill=(255, 196, 0))


def scene_myanmar(d, x, y, w, h):
    sky(d, x, y, w, h, (214, 186, 140), (240, 222, 190))
    d.polygon([(x, y + h), (x + w * 0.45, y + 26), (x + w, y + h)],
              fill=(150, 128, 88))
    d.polygon([(x, y + h), (x + w * 0.75, y + 44), (x + w, y + h)],
              fill=(126, 106, 70))
    # huts
    for hx, hw in ((x + 18, 34), (x + 62, 30), (x + 108, 36)):
        d.rectangle([hx, y + h - 30, hx + hw, y + h - 12], fill=(120, 84, 52))
        d.polygon([(hx - 4, y + h - 30), (hx + hw // 2, y + h - 46),
                   (hx + hw + 4, y + h - 30)], fill=(88, 60, 38))
    # smoke columns
    for sx in (x + 30, x + 78, x + 124):
        for i, r in enumerate((7, 9, 11, 8)):
            d.ellipse([sx - r, y + 12 + i * 9 - r, sx + r, y + 12 + i * 9 + r],
                      fill=(120, 118, 112))
    # fire glow at a hut
    d.polygon([(x + 108, y + h - 12), (x + 118, y + h - 30),
               (x + 128, y + h - 12)], fill=(230, 110, 30))


def scene_bondi(d, x, y, w, h):
    sky(d, x, y, w, h, (255, 190, 130), (150, 190, 225))
    sun(d, x + 30, y + 22, 13, (255, 226, 120))
    d.rectangle([x, y + h - 46, x + w, y + h], fill=(42, 110, 165))
    for wy in range(y + h - 44, y + h - 6, 8):
        d.line([(x, y + wy), (x + w, y + wy)], fill=(120, 180, 215), width=2)
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(238, 214, 160))
    # medal: gold disc + ribbon
    cx, cy = x + w - 52, y + 52
    d.polygon([(cx - 12, cy - 34), (cx + 12, cy - 34), (cx + 6, cy - 8),
               (cx - 6, cy - 8)], fill=(169, 22, 33))
    d.polygon([(cx - 6, cy - 8), (cx + 6, cy - 8), (cx + 2, cy + 2),
               (cx - 2, cy + 2)], fill=(255, 255, 255))
    d.ellipse([cx - 20, cy - 2, cx + 20, cy + 38], fill=(212, 160, 30),
              outline=(140, 100, 10), width=2)
    d.text((cx - 7, cy + 11), "V", font=font(SERIF, 20), fill=(120, 80, 5))


def scene_drones(d, x, y, w, h):
    s = h / 104.0
    sky(d, x, y, w, h, (14, 22, 48), (40, 52, 90))
    for sx, sy in ((14, 12), (40, 26), (70, 10), (120, 20), (150, 8),
                   (170, 28), (95, 16)):
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(255, 255, 255))
    # skyline (building heights scale with the box: the same painter
    # serves a 104px lead and a 52px mid)
    base = y + h - 18
    for bx, bw, bh in ((0, 26, 34), (30, 20, 48), (54, 30, 26), (88, 22, 56),
                       (114, 28, 36), (146, 24, 46), (174, 20, 30)):
        bh2 = max(8, int(bh * s))
        building(d, x + bx, base - bh2, bw, bh2 + 18, (10, 14, 30))
    # explosion burst
    ex, ey = x + w // 2, y + int(30 * s) + 6
    for ang in range(0, 360, 30):
        r = 16
        ex2 = ex + int(r * math.cos(math.radians(ang)))
        ey2 = ey + int(r * math.sin(math.radians(ang)))
        d.line([(ex, ey), (ex2, ey2)], fill=(255, 170, 40), width=3)
    d.ellipse([ex - 9, ey - 9, ex + 9, ey + 9], fill=(255, 210, 90))
    # drones: small dark crosses with red dots
    for dx, dy in ((x + 26, y + 22), (x + 150, y + 34), (x + 120, y + 14)):
        d.line([(dx - 7, dy), (dx + 7, dy)], fill=(20, 20, 20), width=2)
        d.line([(dx, dy - 4), (dx, dy + 4)], fill=(20, 20, 20), width=2)
        d.ellipse([dx - 2, dy - 2, dx + 2, dy + 2], fill=(230, 40, 40))


def scene_quake_la(d, x, y, w, h):
    s = h / 104.0
    sky(d, x, y, w, h, (150, 195, 225), (225, 232, 238))
    d.rectangle([x, y + h - 40, x + w, y + h], fill=(42, 110, 165))
    d.rectangle([x, y + h - 52, x + w // 2, y + h - 40], fill=(238, 214, 160))
    for bx, bw, bh in ((w - 78, 24, 34), (w - 50, 20, 46), (w - 26, 18, 28)):
        bh2 = max(8, int(bh * s))
        building(d, x + bx, y + h - int(52 * s) - bh2, bw, bh2 + 12,
                 (90, 95, 105))
    # seismograph strip
    d.rectangle([x + 8, y + 10, x + w - 8, y + 34], fill=(255, 255, 255),
                outline=(26, 26, 26))
    pts = []
    px = x + 12
    py = y + 22
    for i, amp in enumerate((0, 2, -3, 8, -14, 10, -6, 3, -2, 1, 0)):
        pts.append((px + i * 15, py + amp))
    d.line(pts, fill=(169, 22, 33), width=2)
    # crack in the ground
    d.line([(x + w // 2 - 8, y + h - 52), (x + w // 2 + 4, y + h - 40),
            (x + w // 2 - 2, y + h - 28)], fill=(60, 50, 40), width=2)


def scene_france(d, x, y, w, h):
    s = h / 104.0
    sky(d, x, y, w, h, (170, 200, 230), (235, 238, 242))
    sun(d, x + w - 24, y + 18, 10)
    # Eiffel silhouette
    tx = x + w - 42
    d.polygon([(tx - 16, y + h - 12), (tx, y + 8), (tx + 16, y + h - 12)],
              fill=(70, 70, 78))
    d.rectangle([tx - 12, y + h - 26, tx + 12, y + h - 22], fill=(240, 240, 240))
    # crowd: heads + placards
    for i, cx in enumerate(range(x + 8, x + w - 56, 16)):
        cy = y + h - 26 - (i % 3) * 4
        d.ellipse([cx, cy, cx + 10, cy + 10], fill=(60, 55, 50))
        d.rectangle([cx - 1, cy + 10, cx + 11, cy + 22], fill=(90, 80, 70))
    for px, py, col in ((x + 22, y + h - int(58 * s), (169, 22, 33)),
                        (x + 70, y + h - int(64 * s), (30, 58, 95)),
                        (x + 118, y + h - int(56 * s), (196, 96, 10))):
        d.rectangle([px, py, px + 26, py + 16], fill=col)
        d.line([(px + 13, py + 16), (px + 13, py + 26)], fill=(60, 60, 60),
               width=2)


def scene_gaza(d, x, y, w, h):
    s = h / 104.0
    sky(d, x, y, w, h, (230, 170, 110), (245, 215, 170))
    for bx, bw, bh in ((0, 34, 52), (38, 26, 66), (68, 30, 44), (102, 28, 58),
                       (134, 26, 40), (164, 30, 50)):
        bh2 = max(8, int(bh * s))
        d.rectangle([x + bx, y + h - bh2, x + bw + bx, y + h],
                    fill=(150, 130, 105))
        for wy in range(y + h - bh2 + 5, y + h - 4, 10):
            for wx in range(x + bx + 4, x + bx + bw - 4, 9):
                d.rectangle([wx, wy, wx + 4, wy + 5], fill=(60, 55, 50))
    # smoke column
    for i, r in enumerate((9, 12, 14, 11)):
        d.ellipse([x + 52 - r, y + 8 + i * 10 - r, x + 52 + r, y + 8 + i * 10 + r],
                  fill=(110, 106, 100))
    d.polygon([(x + 120, y + h), (x + 132, y + h - 22), (x + 144, y + h)],
              fill=(230, 110, 30))


def scene_hormuz(d, x, y, w, h):
    s = h / 104.0
    sky(d, x, y, w, h, (150, 195, 225), (225, 235, 240))
    sun(d, x + 24, y + 18, 11)
    d.rectangle([x, y + h - int(34 * s), x + w, y + h], fill=(42, 110, 165))
    for wy in range(y + h - int(30 * s), y + h - 4, 7):
        d.line([(x, y + wy), (x + w, y + wy)], fill=(120, 180, 215), width=2)
    # tanker
    d.rectangle([x + 24, y + h - int(56 * s), x + w - 24, y + h - int(34 * s)],
                fill=(40, 40, 48))
    for cx in range(x + 30, x + w - 30, 16):
        d.rectangle([cx, y + h - int(70 * s), cx + 11, y + h - int(56 * s)],
                    fill=(196, 96, 10) if (cx // 16) % 2 else (30, 58, 95))
    d.rectangle([x + w - 44, y + h - int(82 * s), x + w - 30,
                 y + h - int(56 * s)], fill=(240, 240, 240))
    # small drone in sky
    dx, dy = x + w - 40, y + 16
    d.line([(dx - 8, dy), (dx + 8, dy)], fill=(20, 20, 20), width=2)
    d.ellipse([dx - 2, dy - 2, dx + 2, dy + 2], fill=(230, 40, 40))


def scene_japan(d, x, y, w, h):
    s = h / 104.0
    sky(d, x, y, w, h, (168, 205, 235), (235, 238, 240))
    # Fuji
    d.polygon([(x + 8, y + h - 20), (x + 62, y + 14), (x + 116, y + h - 20)],
              fill=(90, 110, 140))
    d.polygon([(x + 46, y + 28), (x + 62, y + 14), (x + 78, y + 28),
               (x + 70, y + 34), (x + 54, y + 34)], fill=(255, 255, 255))
    # shaking buildings, slightly tilted
    for bx, bw, bh, tilt in ((130, 22, 40, -2), (156, 18, 52, 2), (178, 16, 34, -1)):
        bh2 = max(8, int(bh * s))
        d.polygon([(x + bx, y + h - 20), (x + bx + tilt, y + h - 20 - bh2),
                   (x + bx + bw + tilt, y + h - 20 - bh2),
                   (x + bx + bw, y + h - 20)], fill=(110, 105, 100))
    # train on a track
    d.rectangle([x + 8, y + h - 20, x + 118, y + h - 8], fill=(30, 58, 95))
    for wx in range(x + 14, x + 112, 14):
        d.rectangle([wx, y + h - 17, wx + 9, y + h - 11], fill=(255, 240, 180))
    d.line([(x, y + h - 6), (x + w, y + h - 6)], fill=(60, 60, 60), width=2)


def scene_cyber(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 30, 44))
    for rx in (x + 10, x + 56, x + 102, x + 148):
        d.rectangle([rx, y + 8, rx + 38, y + h - 8], fill=(45, 55, 75),
                    outline=(90, 100, 120))
        for ry in range(y + 14, y + h - 12, 12):
            d.rectangle([rx + 5, ry, rx + 12, ry + 5], fill=(80, 200, 120))
            d.rectangle([rx + 20, ry, rx + 33, ry + 5], fill=(60, 90, 130))
    # padlock
    cx, cy = x + w // 2, y + h // 2 + 6
    d.arc([cx - 12, cy - 22, cx + 12, cy - 2], 180, 360, fill=(212, 160, 30),
          width=4)
    d.rectangle([cx - 16, cy - 4, cx + 16, cy + 18], fill=(212, 160, 30))
    d.ellipse([cx - 3, cy + 3, cx + 3, cy + 9], fill=(24, 30, 44))


def scene_airport(d, x, y, w, h):
    sky(d, x, y, w, h, (170, 205, 235), (235, 240, 244))
    d.polygon([(x, y + h), (x + 60, y + 30), (x + 130, y + h)], fill=(90, 140, 90))
    d.polygon([(x + 90, y + h), (x + 150, y + 44), (x + w, y + h)],
              fill=(70, 120, 75))
    # runway
    d.polygon([(x, y + h), (x + w, y + h), (x + w - 30, y + h - 26),
               (x + 40, y + h - 26)], fill=(70, 70, 78))
    for i in range(5):
        d.rectangle([x + 60 + i * 26, y + h - 15, x + 72 + i * 26, y + h - 12],
                    fill=(255, 255, 255))
    # control tower
    d.rectangle([x + w - 30, y + 16, x + w - 22, y + h - 26], fill=(120, 120, 125))
    d.rectangle([x + w - 36, y + 8, x + w - 16, y + 18], fill=(30, 58, 95))
    # plane
    px, py = x + 34, y + 20
    d.ellipse([px, py, px + 44, py + 10], fill=(240, 240, 240))
    d.polygon([(px + 34, py + 2), (px + 52, py - 6), (px + 54, py + 2)],
              fill=(240, 240, 240))
    d.polygon([(px + 14, py + 8), (px + 22, py + 18), (px + 28, py + 8)],
              fill=(240, 240, 240))


def scene_rugby(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(46, 125, 62))
    for i in range(1, 5):
        d.line([(x + i * w // 5, y), (x + i * w // 5, y + h)],
               fill=(255, 255, 255), width=1)
    d.line([(x, y + h // 2), (x + w, y + h // 2)], fill=(255, 255, 255), width=1)
    # goalposts
    d.line([(x + 16, y + 10), (x + 16, y + h - 30)], fill=(255, 255, 255),
           width=3)
    d.line([(x + 16, y + 26), (x + 44, y + 26)], fill=(255, 255, 255), width=3)
    d.line([(x + 44, y + 10), (x + 44, y + h - 30)], fill=(255, 255, 255),
           width=3)
    # ball
    bx, by = x + w - 52, y + h - 34
    d.ellipse([bx - 20, by - 11, bx + 20, by + 11], fill=(150, 95, 50))
    d.line([(bx - 20, by), (bx + 20, by)], fill=(255, 255, 255), width=2)
    # players: two head+body pairs
    for px, col in ((x + 76, (20, 20, 20)), (x + 104, (255, 255, 255))):
        d.ellipse([px, y + h - 52, px + 12, y + h - 40], fill=(210, 170, 130))
        d.rectangle([px - 2, y + h - 40, px + 14, y + h - 18], fill=col)


def scene_f1(d, x, y, w, h):
    sky(d, x, y, w, h, (255, 170, 90), (60, 60, 95))
    sun(d, x + 26, y + 20, 12, (255, 226, 120))
    # floodlight poles
    for fx in (x + 60, x + 130):
        d.line([(fx, y + 8), (fx, y + h - 30)], fill=(40, 40, 48), width=3)
        d.ellipse([fx - 8, y + 4, fx + 8, y + 12], fill=(255, 240, 180))
    # track
    d.polygon([(x, y + h), (x + w, y + h - 18), (x + w, y + h),
               (x, y + h)], fill=(50, 50, 58))
    d.line([(x, y + h - 12), (x + w, y + h - 28)], fill=(255, 255, 255), width=2)
    # F1 car
    cx, cy = x + w // 2 - 10, y + h - 34
    d.polygon([(cx - 42, cy + 8), (cx + 38, cy + 8), (cx + 46, cy + 2),
               (cx + 30, cy - 2), (cx - 20, cy - 2)], fill=(200, 30, 40))
    d.polygon([(cx + 30, cy - 2), (cx + 44, cy - 12), (cx + 48, cy - 12),
               (cx + 44, cy - 2)], fill=(160, 20, 30))
    d.ellipse([cx - 34, cy + 2, cx - 20, cy + 14], fill=(20, 20, 20))
    d.ellipse([cx + 18, cy + 2, cx + 32, cy + 14], fill=(20, 20, 20))
    d.ellipse([cx - 2, cy - 6, cx + 8, cy + 2], fill=(240, 240, 240))


SCENES = {1: scene_spain, 2: scene_myanmar, 3: scene_bondi, 4: scene_drones,
          5: scene_quake_la, 6: scene_france, 7: scene_gaza, 8: scene_hormuz,
          9: scene_japan, 10: scene_cyber, 11: scene_airport,
          12: scene_rugby, 13: scene_f1}


# ---------------------------------------------------------------- world map
def load_land():
    with open(LAND) as f:
        gj = json.load(f)
    polys = []
    for feat in gj["features"]:
        g = feat["geometry"]
        if g["type"] == "Polygon":
            polys.append(g["coordinates"])
        elif g["type"] == "MultiPolygon":
            polys.extend(g["coordinates"])
    return polys


def point_in_poly(lon, lat, poly):
    inside = False
    ring = poly[0]
    n = len(ring)
    j = n - 1
    for i in range(n):
        xi, yi = ring[i]
        xj, yj = ring[j]
        if (yi > lat) != (yj > lat):
            xint = (xj - xi) * (lat - yi) / (yj - yi) + xi
            if lon < xint:
                inside = not inside
        j = i
    return inside


def on_land(lon, lat, polys):
    return any(point_in_poly(lon, lat, p) for p in polys)


def project(lon, lat, bx, by, bw, bh):
    # equirectangular: lon -170..190, lat -56..76
    px = bx + (lon + 170) / 360.0 * bw
    py = by + (76 - lat) / 132.0 * bh
    return px, py


def draw_map(d, bx, by, bw, bh, polys, pins):
    d.rectangle([bx, by, bx + bw, by + bh], fill=(214, 226, 232))
    for poly in polys:
        for ring in poly:
            pts = [project(lon, lat, bx, by, bw, bh) for lon, lat in ring]
            if len(pts) > 2:
                d.polygon(pts, fill=(196, 184, 150), outline=(150, 140, 120))
    # graticule
    for lon in (-120, -60, 0, 60, 120):
        px, _ = project(lon, 0, bx, by, bw, bh)
        d.line([(px, by), (px, by + bh)], fill=(190, 205, 215), width=1)
    d.text((bx + 4, by + bh - 12), "PACIFIC", font=font(SANS_C, 9),
           fill=(110, 130, 145))
    ax, _ = project(-30, 0, bx, by, bw, bh)
    d.text((ax - 20, by + bh - 12), "ATLANTIC", font=font(SANS_C, 9),
           fill=(110, 130, 145))
    # Europe-cluster jitter (px): drawn position moves, leader line back.
    JITTER = {6: (-10, 12), 10: (0, -12), 12: (12, 10)}
    for n, region, lat, lon in pins:
        px, py = project(lon, lat, bx, by, bw, bh)
        jx, jy = JITTER.get(n, (0, 0))
        dx, dy = px + jx, py + jy
        if (jx, jy) != (0, 0):
            d.line([(px, py), (dx, dy)], fill=(90, 90, 90), width=1)
        col = REGION_COLOURS[region]
        d.ellipse([dx - 7, dy - 7, dx + 7, dy + 7], fill=col,
                  outline=(255, 255, 255), width=1)
        nf = font(SANS_CB, 9)
        nw = d.textlength(str(n), font=nf)
        d.text((dx - nw / 2, dy - 5), str(n), font=nf,
               fill=(255, 255, 255))
    return

# ---------------------------------------------------------------- layout
MX = 16
CW = W - 2 * MX


def num_circle(d, x, y, n, r=9):
    d.ellipse([x - r, y - r, x + r, y + r], fill=NAVY)
    f = font(SANS_CB, 11)
    nw = d.textlength(str(n), font=f)
    d.text((x - nw / 2, y - 7), str(n), font=f,
           fill=(255, 255, 255))


def paint_scene(img, n, x, y, w, h):
    """Paint one flat-color scene onto its own tile and paste it: the tile
    is a hard clip, so no drawn geometry can ever escape its box and
    overlap the card below (the v5.2 drawn-geometry trap)."""
    tile = Image.new("RGB", (w, h), PAPER)
    td = ImageDraw.Draw(tile)
    SCENES[n](td, 0, 0, w, h)
    img.paste(tile, (x, y))


def fit_tag(d, region, field, maxw, size):
    # Category tag must never run under the claim badge (card 11:
    # "LATIN AMERICA · DIPLOMACY" overflowed into REPORTED). Abbreviate
    # the region first, then drop the field. Hard-fail if still too wide.
    tag = "%s · %s" % (region, field)
    f = font(SANS_CB, size)
    if d.textlength(tag, font=f) > maxw and region == "LATIN AMERICA":
        tag = "LATAM · %s" % field
    if d.textlength(tag, font=f) > maxw:
        tag = region if region != "LATIN AMERICA" else "LATAM"
    check(d.textlength(tag, font=f) <= maxw,
          "tag too wide %r (max %d)" % (tag, maxw))
    return tag


def draw_lead(d, img, x, y, w, h, st):
    n, region, field, head, deck, src, bdg, chip, place, lat, lon = st
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINE)
    sh = 104
    paint_scene(img, n, x + 1, y + 1, w - 2, sh)
    num_circle(d, x + 13, y + 14, n)
    cf = font(SANS_CB, 11)
    cw_ = d.textlength(chip, font=cf) + 12
    d.rectangle([x + w - cw_ - 6, y + 6, x + w - 6, y + 24], fill=(20, 20, 20))
    d.text((x + w - cw_, y + 9), chip, font=cf, fill=(255, 255, 255))
    # red punch banner
    by = y + sh + 1
    d.rectangle([x, y + sh + 1, x + w, by + 20], fill=RED)
    d.text((x + 8, by + 3), {"1": "SPAIN VOTES TODAY", "2": "WEDDING HIT",
                             "3": "BONDI HERO HONOURED"}[str(n)],
           font=font(SANS_CB, 13), fill=(255, 255, 255))
    ky = by + 24
    d.text((x + 8, ky), fit_tag(d, region, field, w - 90, 11),
           font=font(SANS_CB, 11), fill=RED)
    bw_ = badge(d, x + w - 78, ky - 1, bdg)
    hy = ky + 17
    for i, ln in enumerate(fit_lines(d, head, font(SERIF, 21), w - 16, 2,
                                     "lead%d head" % n)):
        d.text((x + 8, hy + i * 24), ln, font=font(SERIF, 21), fill=INK)
    dy = hy + 48
    for i, ln in enumerate(fit_lines(d, deck, font(SANS, 11), w - 16, 2,
                                     "lead%d deck" % n)):
        d.text((x + 8, dy + i * 14), ln, font=font(SANS, 11), fill=(60, 60, 60))
    d.text((x + 8, y + h - 14), "via " + src, font=font(SANS_I, 10),
           fill=GREY)


def draw_mid(d, img, x, y, w, h, st):
    n, region, field, head, deck, src, bdg, chip, place, lat, lon = st
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINE)
    sh = 52
    paint_scene(img, n, x + 1, y + 1, w - 2, sh)
    num_circle(d, x + 11, y + 12, n, r=8)
    cf = font(SANS_CB, 9)
    cw_ = d.textlength(chip, font=cf) + 10
    d.rectangle([x + w - cw_ - 4, y + 5, x + w - 4, y + 20], fill=(20, 20, 20))
    d.text((x + w - cw_ + 1, y + 8), chip, font=cf, fill=(255, 255, 255))
    ky = y + sh + 5
    d.text((x + 6, ky), fit_tag(d, region, field, w - 72, 9),
           font=font(SANS_CB, 9), fill=RED)
    badge(d, x + w - 62, ky - 1, bdg)
    hy = ky + 14
    for i, ln in enumerate(fit_lines(d, head, font(SERIF, 14), w - 12, 2,
                                     "mid%d head" % n)):
        d.text((x + 6, hy + i * 16), ln, font=font(SERIF, 14), fill=INK)
    dy = hy + 32
    for i, ln in enumerate(fit_lines(d, deck, font(SANS, 9), w - 12, 2,
                                     "mid%d deck" % n)):
        d.text((x + 6, dy + i * 11), ln, font=font(SANS, 9), fill=(60, 60, 60))
    d.text((x + 6, y + h - 12), "via " + src, font=font(SANS_I, 8),
           fill=GREY)


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # ---- top bar
    d.rectangle([0, 0, W, 22], fill=NAVY)
    d.text((MX, 5), "THE WORLD IN ONE DAY", font=font(SANS_CB, 11),
           fill=(255, 255, 255))
    hdr = "46 DATED STORIES · 9 REGIONS · 24 FIELDS · ALL FROM SUNDAY 29 NOVEMBER 2026"
    hw = d.textlength(hdr, font=font(SANS_CB, 11))
    check(hw <= CW - 190, "header too wide")
    d.text((W - MX - hw, 5), hdr, font=font(SANS_CB, 11), fill=(255, 220, 120))
    # ---- masthead
    y = 26
    t = "Sunday 29 November 2026"
    tf = font(SERIF, 54)
    tw = d.textlength(t, font=tf)
    check(tw <= CW, "masthead too wide")
    d.text(((W - tw) / 2, y), t, font=tf, fill=INK)
    y += 60
    # ---- red deck
    deck = ("Spain votes in a snap election  ·  Myanmar strikes kill about 60  ·  "
            "Bondi hero takes top bravery award")
    df = font(SERIF_IT, 17)
    dw = d.textlength(deck, font=df)
    check(dw <= CW, "deck too wide: %d" % dw)
    d.text(((W - dw) / 2, y), deck, font=df, fill=RED)
    y += 24
    # ---- number strip
    d.line([(MX, y), (W - MX, y)], fill=LINE, width=1)
    y += 4
    cell = CW // 6
    for i, (num, lab) in enumerate(NUMBERS):
        cx = MX + i * cell
        nf = font(SANS_B, 22)
        check(d.textlength(num, font=nf) <= cell - 8, "number too wide " + num)
        d.text((cx + 4, y), num, font=nf, fill=RED if i % 2 == 0 else NAVY2)
        d.text((cx + 4, y + 25), lab, font=font(SANS_CB, 8), fill=GREY)
        if i:
            d.line([(cx, y + 2), (cx, y + 36)], fill=LINE, width=1)
    y += 38
    d.line([(MX, y), (W - MX, y)], fill=LINE, width=1)
    y += 5
    # ---- region pills
    counts = {}
    for st in LEADS + MIDS + ALSO:
        counts[st[1]] = counts.get(st[1], 0) + 1
    check(sum(counts.values()) == 46, "story count %d" % sum(counts.values()))
    check(len(counts) == 9, "region count %d" % len(counts))
    order = sorted(counts, key=lambda r: -counts[r])
    px = MX
    pf = font(SANS_CB, 10)
    for r in order:
        s = "%s %d" % (r, counts[r])
        w_ = d.textlength(s, font=pf) + 14
        d.rounded_rectangle([px, y, px + w_, y + 18], radius=9,
                            fill=REGION_COLOURS[r])
        d.text((px + 7, y + 3), s, font=pf, fill=(255, 255, 255))
        px += w_ + 6
    check(px <= W - MX, "pills overflow by %d" % (px - (W - MX)))
    y += 24
    # ---- UTC timeline
    d.rectangle([0, y, W, y + 22], fill=NAVY)
    tf2 = font(SANS_CB, 10)
    parts = ["SUNDAY IN UTC"]
    for tm, ev in TIMELINE:
        parts.append("%s %s" % (tm, ev))
    line = "   ·   ".join(parts)
    lw = d.textlength(line, font=tf2)
    check(lw <= CW, "timeline too wide: %d" % lw)
    d.text((MX, y + 5), line, font=tf2, fill=(255, 255, 255))
    y += 26
    # ---- leads
    lw_ = (CW - 20) // 3
    lh = 238
    for i, st in enumerate(LEADS):
        draw_lead(d, img, MX + i * (lw_ + 10), y, lw_, lh, st)
    y += lh + 6
    # ---- mids, 2 rows x 5
    mw = (CW - 4 * 8) // 5
    mh = 140
    for row in range(2):
        for col in range(5):
            st = MIDS[row * 5 + col]
            draw_mid(d, img, MX + col * (mw + 8), y + row * (mh + 8), mw, mh, st)
    y += 2 * mh + 8 + 6
    # ---- ALSO header
    d.text((MX, y), "ALSO ON SUNDAY 29 NOVEMBER — 33 MORE DATED STORIES",
           font=font(SANS_CB, 12), fill=INK)
    note = "numbers 14-46 · every item names its source"
    nw = d.textlength(note, font=font(SANS_I, 10))
    map_x0 = MX + 2 * (330 + 6) + 2
    d.text((map_x0 - 10 - nw, y), note, font=font(SANS_I, 10), fill=GREY)
    y += 18
    # ---- ALSO columns + map
    zone_top = y
    zone_h = 206
    col_w = 330
    af = font(SANS, 10)
    nf = font(SANS_B, 10)
    sf = font(SANS_I, 9)
    for ci in range(2):
        items = ALSO[ci * 17:(ci + 1) * 17]
        cx = MX + ci * (col_w + 6)
        yy = zone_top
        for (n, region, field, head, src) in items:
            num_s = "%d." % n
            nw = d.textlength(num_s, font=nf)
            maxw = col_w - nw - 4 - d.textlength(" (" + src + ")", font=sf) - 2
            lines = fit_lines(d, head, af, maxw, 1, "also%d" % n)
            d.text((cx, yy), num_s, font=nf, fill=REGION_COLOURS[region])
            d.text((cx + nw + 4, yy), lines[0], font=af, fill=INK)
            sx = cx + nw + 4 + d.textlength(lines[0], font=af) + 3
            d.text((sx, yy + 1), "(" + src + ")", font=sf, fill=GREY)
            yy += 12
        check(yy <= zone_top + zone_h, "ALSO col %d overflow" % ci)
    # map, right (drawn on its own tile so Antarctica cannot spill below)
    map_x = MX + 2 * (col_w + 6) + 2
    map_w = W - MX - map_x
    d.text((map_x, zone_top - 2), "WHERE IT HAPPENED",
           font=font(SANS_CB, 12), fill=INK)
    sub = "pins = pictures 1-13"
    sw = d.textlength(sub, font=font(SANS_I, 9))
    d.text((map_x + map_w - sw, zone_top), sub,
           font=font(SANS_I, 9), fill=GREY)
    polys = load_land()
    pins = [(st[0], st[1], st[9], st[10]) for st in LEADS + MIDS]
    for (n, region, lat, lon) in pins:
        check(on_land(lon, lat, polys), "pin %d off land (%s, %s)" % (n, lat, lon))
    tile = Image.new("RGB", (map_w, 118), (214, 226, 232))
    td = ImageDraw.Draw(tile)
    draw_map(td, 0, 0, map_w, 118, polys, pins)
    img.paste(tile, (map_x, zone_top + 16))
    # pin list under map
    ly = zone_top + 140
    names = {1: "Madrid", 2: "Moe Bye", 3: "Sydney", 4: "Nizhyn",
             5: "Los Angeles", 6: "Paris", 7: "Gaza City", 8: "Hormuz",
             9: "Aichi", 10: "London", 11: "San Jose", 12: "Twickenham",
             13: "Doha"}
    lf = font(SANS, 9)
    for i in range(13):
        n = i + 1
        col = i % 3
        row = i // 3
        lx = map_x + col * (map_w // 3)
        s = "%d %s" % (n, names[n])
        d.text((lx, ly + row * 11), s, font=lf, fill=INK)
    y = zone_top + zone_h + 6
    # ---- footer: DATE CHECK + LEFT OUT + HOW SURE
    d.rectangle([MX, y, W - MX, y + 48], outline=RED, width=2)
    d.rectangle([MX, y, MX + 74, y + 48], fill=RED)
    d.text((MX + 8, y + 8), "DATE", font=font(SANS_CB, 13),
           fill=(255, 255, 255))
    d.text((MX + 8, y + 24), "CHECK", font=font(SANS_CB, 13),
           fill=(255, 255, 255))
    fx = MX + 84
    ff = font(SANS, 10)
    l1 = "Every story happened or was first reported on Sunday 29 November 2026."
    l2 = "LEFT OUT, from an earlier day: " + LEFT_OUT
    l3 = ("HOW SURE: CONFIRMED authority's word · OFFICIAL statement · "
          "REPORTED one outlet · CLAIM one side's word. Read at: BBC · "
          "Reuters · AP · JMA · Sportradar · TNT.")
    for i, ln in enumerate((l1, l2, l3)):
        lines = fit_lines(d, ln, ff, W - MX - fx - 8, 1, "footer%d" % i)
        d.text((fx, y + 3 + i * 15), lines[0], font=ff, fill=INK)
    y += 48
    check(y <= H, "page overflow: y=%d" % y)
    if PROBLEMS:
        for p in PROBLEMS:
            print("VALIDATOR FAIL:", p, file=sys.stderr)
        raise SystemExit("layout validator: %d problems" % len(PROBLEMS))
    return img


def quantize(img):
    # 256-colour adaptive palette: the art is flat colour + banded
    # gradients, so ~1% of pixels shift slightly and the file drops
    # from ~250 KB to ~95 KB (a real tie-break edge: smaller beats
    # bigger on an exact score tie). PIL's median-cut is deterministic.
    return img.convert("P", palette=Image.ADAPTIVE, colors=256)


def main():
    img = quantize(render())
    img.save(OUT, format="PNG", optimize=True, compress_level=9)
    h1 = hashlib.sha256(open(OUT, "rb").read()).hexdigest()
    img2 = quantize(render())
    buf = os.path.join(HERE, "entry2.png")
    img2.save(buf, format="PNG", optimize=True, compress_level=9)
    h2 = hashlib.sha256(open(buf, "rb").read()).hexdigest()
    os.remove(buf)
    print("sha256:", h1)
    print("deterministic:", h1 == h2)
    print("bytes:", os.path.getsize(OUT))
    assert h1 == h2, "non-deterministic render"
    assert os.path.getsize(OUT) < 200 * 1024, "file too big"


if __name__ == "__main__":
    main()
