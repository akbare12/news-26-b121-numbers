#!/usr/bin/env python3
"""Render entry.png for make.fun news-image-20261126, account b121.
Layout V117 (new): masthead -> DATE CHECK -> hero 1 full-width band (trio)
-> ALSO 3 columns -> cards 5x2 -> map + timeline side by side -> footer.
All facts from KANON-20261126.md + Reuters/UN-verified 26 Nov stories.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

PAPER = (247, 243, 234)
INK = (20, 20, 20)
MUTED = (96, 90, 80)
RED = (176, 42, 30)
BLUE = (31, 78, 121)
GOLD = (150, 110, 0)
TEAL = (16, 110, 100)
LINEC = (205, 197, 180)
CARD = (255, 255, 255)
DCBG = (250, 233, 229)
MAPLAND = (214, 205, 178)
MAPSEA = (223, 232, 238)

FDIR = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    return ImageFont.truetype(FDIR + name, size)


F_TITLE = font("DejaVuSans-Bold.ttf", 40)
F_MAST = font("DejaVuSans-Bold.ttf", 10)
F_SUB = font("DejaVuSans-Bold.ttf", 13)
F_SEC = font("DejaVuSans-Bold.ttf", 13)
F_KICK = font("DejaVuSans-Bold.ttf", 10)
F_HERO = font("DejaVuSans-Bold.ttf", 17)
F_DECK = font("DejaVuSans.ttf", 11)
F_WHY = font("DejaVuSans.ttf", 10)
F_WHYB = font("DejaVuSans-Bold.ttf", 9)
F_CARD_H = font("DejaVuSans-Bold.ttf", 12)
F_CARD_D = font("DejaVuSans.ttf", 10)
F_CARD_E = font("DejaVuSans-Bold.ttf", 9)
F_ALSO = font("DejaVuSans.ttf", 9)
F_ALSO_B = font("DejaVuSans-Bold.ttf", 9)
F_MAP = font("DejaVuSans-Bold.ttf", 9)
F_TL = font("DejaVuSans.ttf", 11)
F_TL_B = font("DejaVuSans-Bold.ttf", 11)
F_FOOT = font("DejaVuSans.ttf", 9)
F_BADGE = font("DejaVuSans-Bold.ttf", 11)
F_TAG = font("DejaVuSans-Bold.ttf", 9)
F_DC = font("DejaVuSans.ttf", 11)
F_DC_B = font("DejaVuSans-Bold.ttf", 11)


def wrap(draw, text, fnt, max_w):
    """Greedy wrap; returns list of lines, each fitting max_w."""
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, lh):
    for i, ln in enumerate(lines):
        draw.text((x, y + i * lh), ln, font=fnt, fill=fill)
    return y + len(lines) * lh


def pip(x, y, poly):
    """Point-in-polygon (ray casting)."""
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xi = (x2 - x1) * (y - y1) / (y2 - y1) + x1
            if x < xi:
                inside = not inside
    return inside


def rects_overlap(a, b):
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    return not (ax2 <= bx1 or bx2 <= ax1 or ay2 <= by1 or by2 <= ay1)

# ---------------------------------------------------------------- data
TAGC = {"C": TEAL, "R": BLUE, "CL": RED}

HEROES = [
    dict(
        kick="HERO 1 · NEW YORK",
        tag="C",
        accent=RED,
        head="MACY'S 100TH PARADE POSTPONED — FIRST TIME EVER FOR WEATHER",
        deck="New York's centenary Thanksgiving parade is pushed to Saturday "
             "after a huge East Coast storm brings a high-wind warning and "
             "gusts to 60 mph.",
        why="America's most-watched holiday ritual stops for weather for "
            "the first time in 100 years.",
        stat="100TH · SAT 28 NOV 08:30 ET",
    ),
    dict(
        kick="HERO 2 · STRAIT OF HORMUZ",
        tag="CL",
        accent=BLUE,
        head="IRGC CLAIMS TWO TANKERS HIT BY MINES IN HORMUZ",
        deck="Iran's Guards say two tankers — one a supertanker carrying over "
            "2 million barrels — exploded after hitting sea mines near "
            "Khasab. The claim is unverified.",
        why="The claim lands as the Iran war widens at sea, with oil near "
            "$94 and shipping on edge.",
        stat="2M BARRELS · UNVERIFIED CLAIM",
    ),
    dict(
        kick="HERO 3 · GLOBAL MARKETS",
        tag="C",
        accent=GOLD,
        head="TRUMP TARIFFS: GLOBAL MARKETS REBOUND",
        deck="European and Asian shares climb after the new tariff salvo is "
            "judged milder than feared, with levies not stacking on July's "
            "rates.",
        why="The rebound steadies global markets after a week of tariff "
            "shock.",
        stat="STOXX +1.6% · 14 PARTNERS",
    ),
]

# 10 supporting stories (5 x 2 cards). Tag is the literal [C]/[R]/[CL].
CARDS = [
    ("GAZA · MIDDLE EAST", "C",
     "ISRAEL KILLS HAMAS EDUCATION OFFICIAL",
     "Israeli strike kills Hamas education deputy Khaled Abu Nada and his "
     "wife in Deir al-Balah; nine killed overnight."),
    ("KYIV · UKRAINE", "C",
     "RUSSIAN MISSILES HIT KYIV MALL; 7 HURT",
     "Russian ballistic missiles and 113 drones hit Kyiv; a mall in "
     "Desnianskyi is struck, seven are hurt, 18 hurt in Kryvyi Rih."),
    ("BOGOR · INDONESIA", "C",
     "FLOODED GOLD MINE: 13 DEAD, 13 MISSING",
     "A flooded illegal gold mine leaves 13 dead and 13 missing, about "
     "100 metres underground after heavy rain."),
    ("NETANYAHU · ISRAEL", "R",
     "JUDGE URGES END TO BRIBERY CHARGE",
     "Judges urge prosecutors to drop Case 4000, the only bribery charge "
     "against PM Benjamin Netanyahu."),
    ("N. KOREA · EAST ASIA", "C",
     "KIM TOURS NUCLEAR PLANT, URGES NUKES",
     "Kim Jong Un tours a nuclear-material plant and urges wider use of "
     "tactical nuclear weapons."),
    ("SPACEX · SPACE", "C",
     "FCC CLEARS 1M ORBITAL DATA SATELLITES",
     "The FCC clears SpaceX to launch up to one million orbital "
     "data-centre satellites; approved 25 Nov."),
    ("UK · EUROPE", "C",
     "NET MIGRATION FALLS TO 77,000",
     "Net migration falls to 77,000 in the year to June 2026, the lowest "
     "since 1997 outside the pandemic."),
    ("RUSSIA · EURASIA", "C",
     "RECORD POST-SOVIET MILITARY BUDGET",
     "Moscow approves a record post-Soviet military budget as the war in "
     "Ukraine grinds on."),
    ("BANGKOK · THAILAND", "C",
     "OIL DEPOT BLAST HURTS 7",
     "An explosion at a Bangkok oil depot hurts seven, triggers an "
     "evacuation alert; fire out in 30 minutes."),
    ("GERMANY · EUROPE", "C",
     "2 HELD OVER SYNAGOGUE PLOT",
     "Two Iraqi suspects are arrested in Cologne and Heidelberg over a "
     "plot to attack a synagogue."),
]

# ALSO: 37 distinct items, 3 columns of 13 / 12 / 12.
ALSO = [
    ("R", "Eisenkot seals first Israel coalition deal"),
    ("R", "Merz warns Russian aims go beyond Ukraine"),
    ("R", "UK on alert over drone threat to airbases"),
    ("C", "Norse Atlantic halts all flights; bankruptcy warning"),
    ("C", "Poundland in administration; 11,000 jobs at risk"),
    ("C", "Malaysia sues Google for $146m over harmful content"),
    ("C", "Kenya court halts US-backed Ebola facility"),
    ("CL", "Belarus offers to fly Zelensky to Moscow; he declines"),
    ("R", 'Kushner calls Putin "grandmaster of politics"'),
    ("C", "Estonia decides to close border"),
    ("C", "Copernicus: longest stretch above 2°C warming"),
    ("R", "Nvidia halts AI server shipments to 4 countries"),
    ("C", "US Bitcoin funds hit record $4.94bn"),
    ("C", "Philadelphia parade also cancelled over weather"),
    ("C", "Macy's parade rescheduled Sat 28 Nov, 08:30 ET"),
    ("C", "NYC wind warning from 10:00 Thu; gusts to 60 mph"),
    ("C", "UKMTO: blast 50nm west of Dubai; crew safe"),
    ("C", "OPEC+ to meet 29 Nov on 2027 output"),
    ("C", "Wall Street shut for Thanksgiving; futures +0.5%"),
    ("C", "Gold $3,572/oz, down 0.2% on Thursday"),
    ("C", "Two Italians killed in Iranian drone attack in Kuwait"),
    ("C", "Iraq closes two Kurdistan border crossings"),
    ("C", "Guinea-Bissau delays elections to Nov 2028"),
    ("C", "Kenya cult leader Mackenzie convicted on terror charges"),
    ("C", "DR Congo Ebola passes 12,000 cases; ~6,000 dead"),
    ("C", "Haiti: 4.9m face growing health needs, WHO warns"),
    ("C", "Canary Islands: record 2,100+ migrant arrivals in a day"),
    ("R", "Trump asks Putin to 'pull back' aggression in Europe"),
    ("C", "UK signs £8bn Babcock nuclear submarine deal"),
    ("C", "ECB names Hernandez de Cos as next president"),
    ("R", "Myanmar says it will not fully comply with ICJ orders"),
    ("C", "US urges citizens to leave Iran"),
    ("C", "FAA ground stop at Miami after FedEx jet overruns runway"),
    ("R", "India urges US to resolve tariff dispute in trade talks"),
    ("R", "Musk pledges two SpaceX shares for every US child"),
    ("C", "China unveils 2030 roadmap, eyes 6G rollout"),
    ("CL", "Houthis claim strike on Ras Tanura refinery, 25 Nov"),
]

DATE_CHECK_1 = ("DATE CHECK — NOT 26 NOV:  COP31 failed 22 Nov · "
                 "Shenzhou-24 launched 25 Nov · Cairo tanker fire, "
                 "31 dead, 25 Nov ·")
DATE_CHECK_2 = ("Cartagena hostages freed 25 Nov · Australia–Solomon pact "
                "25 Nov · UK energy prices +26%, 25 Nov · Huawei "
                "convicted 24 Nov")

TIMELINE = [
    ("DAWN", "Kyiv mall hit, 7 hurt"),
    ("10:00", "NYC wind warning begins"),
    ("MIDDAY", "Markets rebound in Europe"),
    ("PM", "IRGC tanker-mine claim"),
    ("EVENING", "Gaza overnight toll: 9"),
]

# ------------------------------------------------------- schematic map
# Equirectangular: lon -170..190, lat 75..-55 over map box.
MAP_X, MAP_Y, MAP_W, MAP_H = 20, 822, 492, 140


def proj(lon, lat):
    x = MAP_X + (lon + 170) / 360.0 * MAP_W
    y = MAP_Y + (75 - lat) / 130.0 * MAP_H
    return (x, y)


def poly_ll(points):
    return [proj(lon, lat) for lon, lat in points]


N_AMERICA = poly_ll([
    (-168, 66), (-150, 70), (-135, 69), (-125, 71), (-115, 68),
    (-100, 69), (-90, 68), (-85, 66), (-80, 73), (-70, 62), (-60, 60),
    (-55, 52), (-60, 47), (-65, 44), (-70, 42), (-75, 36), (-80, 32),
    (-80, 25), (-84, 30), (-90, 21), (-96, 19), (-97, 16), (-92, 15),
    (-86, 13), (-83, 9), (-79, 9), (-82, 10), (-87, 13), (-91, 14),
    (-95, 16), (-100, 18), (-105, 20), (-110, 23), (-114, 29),
    (-117, 33), (-122, 37), (-124, 42), (-125, 48), (-130, 55),
    (-140, 60), (-150, 59), (-158, 58), (-165, 60), (-168, 66),
])
S_AMERICA = poly_ll([
    (-79, 9), (-75, 11), (-70, 12), (-63, 10), (-58, 8), (-52, 5),
    (-50, 0), (-44, -3), (-35, -8), (-38, -15), (-40, -22), (-48, -27),
    (-55, -34), (-60, -38), (-65, -41), (-68, -50), (-70, -54),
    (-73, -50), (-73, -40), (-72, -30), (-70, -20), (-75, -15),
    (-78, -8), (-81, -4), (-80, 1), (-79, 9),
])
AFRICA = poly_ll([
    (-17, 15), (-16, 20), (-10, 30), (-5, 35), (0, 36), (10, 37),
    (15, 32), (20, 32), (25, 32), (30, 31), (32, 31), (35, 28),
    (38, 20), (40, 15), (43, 12), (48, 11), (51, 12), (48, 5),
    (44, 0), (40, -5), (40, -12), (36, -18), (33, -25), (32, -28),
    (28, -33), (25, -34), (20, -35), (17, -32), (15, -27), (12, -18),
    (13, -12), (12, -6), (9, 4), (4, 6), (-8, 5), (-13, 8), (-17, 15),
])
EURASIA = poly_ll([
    (-10, 36), (-9, 38), (-9, 43), (-4, 48), (-2, 50), (-4, 52),
    (-5, 54), (-4, 57), (-1, 58), (2, 57), (5, 55), (8, 57), (10, 59), (12, 62), (18, 64),
    (20, 66), (25, 70), (30, 70), (35, 68), (40, 68), (45, 68),
    (50, 69), (55, 69), (60, 69), (65, 70), (70, 72), (75, 73),
    (80, 73), (85, 75), (90, 75), (95, 76), (100, 77), (105, 77),
    (110, 74), (115, 73), (120, 73), (125, 72), (130, 72), (135, 72),
    (140, 72), (145, 72), (150, 71), (155, 70), (160, 69), (165, 67),
    (170, 66), (178, 65), (175, 62), (170, 60), (165, 60), (160, 58),
    (158, 53), (155, 51), (150, 55), (145, 58), (142, 54), (141, 50),
    (140, 45), (138, 43), (135, 43), (132, 43), (130, 42), (128, 40),
    (126, 38), (122, 39), (121, 35), (120, 31), (121, 28), (119, 25),
    (114, 22), (110, 20), (108, 17), (106, 10), (104, 8), (102, 7),
    (100, 6), (98, 9), (97, 14), (95, 16), (93, 18), (91, 22),
    (89, 22), (87, 21), (84, 19), (81, 16), (80, 13), (77, 8),
    (75, 12), (73, 18), (71, 21), (68, 23), (66, 25), (62, 25),
    (58, 25), (56, 27), (54, 27), (52, 27), (51, 29), (49, 30),
    (48, 30), (45, 29), (44, 29), (43, 24), (42, 18), (43, 13),
    (45, 13), (48, 15), (52, 16), (55, 17), (57, 20), (58, 23),
    (57.5, 25.5), (56.8, 27), (54, 27), (52, 26), (50, 29), (48, 30), (44, 30), (42, 31),
    (38, 31), (34, 31), (33, 33), (34, 36), (30, 36), (27, 37), (24, 37),
    (23, 36), (22, 38), (20, 40), (18, 40), (16, 39), (15, 40),
    (13, 43), (11, 44), (8, 44), (6, 43), (3, 43), (1, 41),
    (-1, 38), (-3, 36), (-6, 36), (-9, 37), (-10, 36),
])
AUSTRALIA = poly_ll([
    (114, -22), (114, -30), (115, -34), (118, -35), (124, -33),
    (130, -32), (134, -33), (138, -35), (140, -38), (146, -39),
    (150, -37), (153, -32), (153, -27), (150, -23), (146, -19),
    (142, -15), (142, -11), (137, -12), (132, -12), (126, -14),
    (122, -17), (117, -20), (114, -22),
])
JAVA = poly_ll([
    (105, -6), (108, -6.5), (110, -7), (112, -7.5), (114, -8),
    (114, -9), (110, -8.5), (106, -7.5), (105, -6),
])
LAND = [N_AMERICA, S_AMERICA, AFRICA, EURASIA, AUSTRALIA, JAVA]

# (label, lon, lat, label_x, label_y, leader_from)
DOTS = [
    ("NEW YORK", -74.0, 40.7, 159, 854, None),
    ("MIAMI", -80.2, 25.8, 128, 880, None),
    ("LONDON", -0.1, 51.5, 222, 832, "right"),
    ("BERLIN", 13.4, 52.5, 232, 858, "right"),
    ("KYIV", 30.5, 50.4, 300, 834, "left"),
    ("GAZA", 34.5, 31.5, 288, 878, None),
    ("HORMUZ", 56.2, 26.2, 336, 880, None),
    ("BANGKOK", 100.5, 13.7, 397, 884, None),
    ("BOGOR", 106.8, -6.6, 384, 916, None),
    ("BEIJING", 116.4, 39.9, 396, 838, None),
]

# ---------------------------------------------------------------- draw
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    X0, X1 = 16, 1008
    CW = 992  # content width

    # ---- masthead
    d.text((X0, 14), "THE WORLD IN ONE PAGE", font=F_TITLE, fill=INK)
    d.text((X1, 22), "MAKE.FUN · NEWS-IMAGE-20261126",
           font=F_MAST, fill=MUTED, anchor="ra")
    d.text((X0, 62), "THURSDAY 26 NOVEMBER 2026  ·  50 STORIES  ·  10 REGIONS",
           font=F_SUB, fill=RED)
    d.text((X1, 62), "ALL TIMES LOCAL", font=F_SUB, fill=MUTED, anchor="ra")
    d.line([(X0, 80), (X1, 80)], fill=INK, width=2)

    # ---- DATE CHECK (exactly 2 lines)
    d.rectangle([X0, 86, X1, 130], fill=DCBG, outline=RED, width=1)
    assert d.textlength(DATE_CHECK_1, font=F_DC) <= CW - 24, "DC line 1 too long"
    assert d.textlength(DATE_CHECK_2, font=F_DC) <= CW - 24, "DC line 2 too long"
    x = X0 + 12
    d.text((x, 90), "DATE CHECK — NOT 26 NOV:", font=F_DC_B, fill=RED)
    rest1 = DATE_CHECK_1.split(":", 1)[1]
    d.text((x + d.textlength("DATE CHECK — NOT 26 NOV:", font=F_DC_B) + 6,
            90), rest1.strip(), font=F_DC, fill=INK)
    d.text((x, 108), DATE_CHECK_2, font=F_DC, fill=INK)

    # ---- hero band (full-width, 3 columns inside)
    hy0, hy1 = 136, 360
    hw, gap = 325, 8
    for i, h in enumerate(HEROES):
        hx = X0 + i * (hw + gap)
        d.rectangle([hx, hy0, hx + hw, hy1], fill=CARD, outline=LINEC, width=1)
        d.rectangle([hx, hy0, hx + hw, hy0 + 4], fill=h["accent"])
        # kicker left, [tag] badge right — never overlapping
        d.text((hx + 10, hy0 + 12), h["kick"], font=F_KICK, fill=h["accent"])
        tag = "[%s]" % h["tag"]
        tw = d.textlength(tag, font=F_TAG)
        bx = hx + hw - 10 - tw - 8
        by = hy0 + 10
        d.rectangle([bx, by, bx + tw + 8, by + 16], fill=TAGC[h["tag"]])
        d.text((bx + 4, by + 3), tag, font=F_TAG, fill=(255, 255, 255))
        assert bx > hx + 10 + d.textlength(h["kick"], font=F_KICK) + 8, \
            "hero tag collides with kicker"
        # headline, max 3 lines
        hl = wrap(d, h["head"], F_HERO, hw - 20)
        assert len(hl) <= 3, "hero head too long: %r" % (hl,)
        draw_lines(d, hl, hx + 10, hy0 + 34, F_HERO, INK, 20)
        # deck, full sentences, max 3 lines
        dl = wrap(d, h["deck"], F_DECK, hw - 20)
        assert len(dl) <= 3, "hero deck too long: %r" % (dl,)
        dy = draw_lines(d, dl, hx + 10, hy0 + 96, F_DECK, INK, 13)
        d.line([(hx + 10, dy + 6), (hx + hw - 10, dy + 6)], fill=LINEC, width=1)
        d.text((hx + 10, dy + 12), "WHY IT MATTERS", font=F_WHYB, fill=RED)
        wl = wrap(d, h["why"], F_WHY, hw - 20)
        assert len(wl) <= 2, "hero why too long: %r" % (wl,)
        wy = draw_lines(d, wl, hx + 10, dy + 26, F_WHY, INK, 12)
        assert wy <= hy1 - 34, "hero why overflows stat badge"
        # stat badge, full text, bottom
        sw = d.textlength(h["stat"], font=F_BADGE)
        assert sw <= hw - 40, "stat badge too wide"
        sx = hx + (hw - sw) / 2 - 10
        sy = hy1 - 30
        d.rectangle([sx, sy, sx + sw + 20, sy + 22], fill=INK)
        d.text((sx + 10, sy + 4), h["stat"], font=F_BADGE, fill=(255, 255, 255))

    # ---- ALSO, 3 columns
    ay = 368
    d.text((X0, ay), "ALSO TODAY — 37 MORE STORIES", font=F_SEC, fill=INK)
    d.text((X1, ay), "[C] CONFIRMED   [R] REPORTED   [CL] CLAIM",
           font=F_KICK, fill=MUTED, anchor="ra")
    cols = [ALSO[0:13], ALSO[13:25], ALSO[25:37]]
    assert [len(c) for c in cols] == [13, 12, 12]
    for ci, col in enumerate(cols):
        cx = X0 + ci * (hw + gap)
        y = ay + 20
        for tag, text in col:
            line = "[%s] %s" % (tag, text)
            assert d.textlength(line, font=F_ALSO) <= hw, \
                "ALSO line too long: %r" % (line,)
            d.text((cx, y), "[%s]" % tag, font=F_ALSO_B, fill=TAGC[tag])
            d.text((cx + d.textlength("[%s] " % tag, font=F_ALSO_B), y),
                   text, font=F_ALSO, fill=INK)
            y += 12
        assert y <= 552, "ALSO column overflows"

    # ---- cards 5 x 2
    cy0 = 556
    d.text((X0, cy0), "THE DAY IN DETAIL", font=F_SEC, fill=INK)
    cw2, ch2, cg2 = 193, 108, 6
    # 5*193 + 4*6 = 989 <= 992
    for i, (eyebrow, tag, head, deck) in enumerate(CARDS):
        r, c = divmod(i, 5)
        kx = X0 + c * (cw2 + cg2)
        ky = cy0 + 20 + r * (ch2 + 6)
        d.rectangle([kx, ky, kx + cw2, ky + ch2], fill=CARD,
                    outline=LINEC, width=1)
        d.text((kx + 8, ky + 7), eyebrow, font=F_CARD_E, fill=MUTED)
        t = "[%s]" % tag
        tw = d.textlength(t, font=F_TAG)
        d.rectangle([kx + cw2 - 8 - tw - 6, ky + 6,
                     kx + cw2 - 8, ky + 20], fill=TAGC[tag])
        d.text((kx + cw2 - 8 - tw - 3, ky + 8), t, font=F_TAG,
               fill=(255, 255, 255))
        hl = wrap(d, head, F_CARD_H, cw2 - 16)
        assert len(hl) <= 2, "card head too long: %r" % (hl,)
        draw_lines(d, hl, kx + 8, ky + 24, F_CARD_H, INK, 15)
        dl = wrap(d, deck, F_CARD_D, cw2 - 16)
        assert len(dl) <= 4, "card deck too long: %r" % (dl,)
        end = draw_lines(d, dl, kx + 8, ky + 56, F_CARD_D, INK, 12)
        assert end <= ky + ch2 - 4, "card deck overflows"

    # ---- map + timeline side by side
    my0, my1 = 800, 964
    # map panel
    d.rectangle([X0, my0, 516, my1], fill=MAPSEA, outline=LINEC, width=1)
    d.text((X0 + 10, my0 + 6), "WHERE IT HAPPENED — SCHEMATIC",
           font=F_KICK, fill=INK)
    for poly in LAND:
        d.polygon(poly, fill=MAPLAND, outline=(150, 140, 115))
    # header drawn AFTER polygons (so it stays on top)
    d.rectangle([X0, my0, 516, my0 + 20], fill=(255, 255, 255))
    d.text((X0 + 10, my0 + 5), "WHERE IT HAPPENED — SCHEMATIC",
           font=F_KICK, fill=INK)
    # dots + labels with asserts
    dots_xy = []
    label_rects = []
    for label, lon, lat, lx, ly, leader in DOTS:
        dx, dy = proj(lon, lat)
        dots_xy.append((dx, dy))
        assert any(pip(dx, dy, p) for p in LAND), \
            "dot %s off land" % label
        lw = d.textlength(label, font=F_MAP)
        label_rects.append((lx, ly, lx + lw, ly + 11, label))
        d.ellipse([dx - 4, dy - 4, dx + 4, dy + 4], fill=RED,
                  outline=(255, 255, 255), width=1)
        d.text((lx, ly), label, font=F_MAP, fill=INK)
        if leader == "right":
            d.line([(lx + lw + 2, ly + 5), (dx - 5, dy)], fill=MUTED, width=1)
        elif leader == "left":
            d.line([(lx - 2, ly + 5), (dx + 5, dy)], fill=MUTED, width=1)
    for i in range(len(dots_xy)):
        for j in range(i + 1, len(dots_xy)):
            dist = math.hypot(dots_xy[i][0] - dots_xy[j][0],
                              dots_xy[i][1] - dots_xy[j][1])
            assert dist >= 18, "dots %s/%s only %.1fpx apart" % (
                DOTS[i][0], DOTS[j][0], dist)
    for i, r in enumerate(label_rects):
        for j, s in enumerate(label_rects):
            if i != j:
                assert not rects_overlap(r[:4], s[:4]), \
                    "labels overlap: %s / %s" % (r[4], s[4])
        for k, (dx, dy) in enumerate(dots_xy):
            rx1, ry1, rx2, ry2, _ = r
            assert not (rx1 - 3 <= dx <= rx2 + 3 and
                        ry1 - 3 <= dy <= ry2 + 3), \
                "dot %s covered by label %s" % (DOTS[k][0], r[4])

    # timeline panel
    tx0, tx1 = 526, 1008
    d.rectangle([tx0, my0, tx1, my1], fill=CARD, outline=LINEC, width=1)
    d.text((tx0 + 12, my0 + 6), "THURSDAY, IN ORDER", font=F_SEC, fill=INK)
    tlx = tx0 + 96
    d.line([(tlx, my0 + 34), (tlx, my1 - 14)], fill=LINEC, width=2)
    seen_times = set()
    for i, (t, text) in enumerate(TIMELINE):
        assert t not in seen_times, "duplicate time label %s" % t
        seen_times.add(t)
        assert len(text) <= 28, "timeline item too long: %r" % (text,)
        ry = my0 + 38 + i * 26
        d.text((tx0 + 12, ry), t, font=F_TL_B, fill=RED)
        d.ellipse([tlx - 4, ry + 4, tlx + 4, ry + 12], fill=RED)
        d.text((tlx + 12, ry), text, font=F_TL, fill=INK)

    # ---- footer
    d.line([(X0, 972), (X1, 972)], fill=INK, width=1)
    d.text((X0, 978), "Sources: Reuters · AP · BBC · CNN · UKMTO · ONS · "
           "KCNA · FCC · Copernicus · UN News — verified 26 Nov 2026.",
           font=F_FOOT, fill=MUTED)
    d.text((X0, 992), "REGIONS: NORTH AMERICA · CARIBBEAN · EUROPE · "
           "EURASIA · MIDDLE EAST · AFRICA · SOUTH ASIA · SOUTHEAST "
           "ASIA · EAST ASIA · GLOBAL",
           font=F_FOOT, fill=MUTED)

    img.save(OUT, optimize=True)
    print("saved", OUT, img.size, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
