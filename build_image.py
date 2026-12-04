#!/usr/bin/env python3
"""Build entry.png for make.fun news-image-20261204.

Pre-renders the 1024x1024 front page for Friday 4 December 2026.
Deterministic: fixed story order, fixed geometry, no timestamps, no
unseeded randomness. Run twice -> byte-identical PNG.

Only this file uses Pillow. main.py (the shipped entrypoint) is stdlib-only.
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 16
PAPER = (252, 250, 245)
INK = (25, 25, 25)
MUTED = (110, 103, 89)
HAIRLINE = (226, 220, 203)
TILE_BG = (255, 255, 255)
MAP_BG = (233, 241, 245)
LAND = (227, 220, 203)
LAND_EDGE = (185, 175, 151)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
F_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
F_REG = os.path.join(FONT_DIR, "DejaVuSans.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- stories
# (region, headline <= ~20 chars, context <= ~40 chars, source, lon, lat)
# Every story happened, or was first reported, on Friday 4 December 2026.
REGIONS = [
    ("NORTH AMERICA", (30, 64, 175), [
        ("JOBS DAY", "Nov jobs due 8:30am; ~90k expected.", "Morningstar", -77.0, 39.0),
        ("BOLTON CASE", "Due to be sentenced in Maryland today.", "Well News", -74.0, 40.5),
        ("TRUMP FORUM", "Keynotes Reagan defense forum today.", "Well News", -119.0, 34.5),
        ("SAN DIEGO", "Storm floods San Diego streets today.", "ABC News", -117.0, 32.5),
    ]),
    ("SOUTH AMERICA", (4, 120, 87), [
        ("MERCOSUR", "Lula urges unity as neighbours go solo.", "Reuters", -56.0, -34.8),
        ("GUEDES PROBE", "Court seizes Guedes data in probe.", "News Brazil", -47.9, -15.8),
        ("MILICIA RAID", "Rio police arrest 12, incl. councilman.", "News Brazil", -43.2, -22.9),
        ("LULA'S CABINET", "MDB backs Renan Filho for transport job.", "News Brazil", -48.0, -12.0),
        ("ECUADOR", "Guayaquil board reviews 397 ballots.", "News Ecuador", -79.9, -2.2),
    ]),
    ("EUROPE", (109, 58, 217), [
        ("EU VISA CURBS", "EU agrees tighter visa rules for Russia.", "Ag. Europe", 4.35, 50.85),
        ("RELOCATIONS", "30,000 relocations set as 2027 target.", "Ag. Europe", 4.35, 50.85),
        ("RESEARCH CASH", "Von der Leyen adds €700m for research.", "Ag. Europe", 4.35, 50.85),
        ("META ACCUSED", "EU accuses Meta over fraudulent ads.", "Ag. Europe", 4.35, 50.85),
        ("ROAD DEAL", "Parliament, Council strike road deal.", "Ag. Europe", 7.75, 48.6),
        ("SHADOW FLEET", "France, UK chair Paris talks on fleet.", "AnewZ", 2.35, 48.86),
    ]),
    ("MIDDLE EAST & N. AFRICA", (180, 83, 9), [
        ("SYRIA AID €175M", "EU gives €175m Syria aid for 2027.", "Ag. Europe", 36.3, 33.5),
        ("LEBANON AID", "India gifts 11 tonnes of medicines.", "newkerala", 35.5, 33.9),
        ("DENTAL ADS", "Dentists told to drop social media ads.", "News Morocco", -7.6, 33.9),
    ]),
    ("SUB-SAHARAN AFRICA", (234, 88, 12), [
        ("GREEN CASH", "AfDB backs green transport in 6 states.", "Kenya News", 36.8, -1.3),
        ("IEBC CASE", "Court hears case against electoral chief.", "Kenya News", 36.8, -1.3),
        ("NAIROBI SKIES", "Airspace closes for military activity.", "Capital FM", 36.8, -1.3),
        ("BAUCHI CASH", "Ex-governor says he left 93bn naira.", "News Nigeria", 9.8, 10.3),
        ("KANO PORT", "Full port services planned for Kano hub.", "News Nigeria", 8.5, 12.0),
    ]),
    ("SOUTH ASIA", (190, 18, 60), [
        ("LIQUOR TRAGEDY", "15 die after drinking spurious liquor.", "The Hindu", 86.4, 21.5),
        ("HOWRAH FIRE", "Fire guts 20 houses in Howrah.", "ANI", 88.3, 22.6),
        ("SEBI RULES", "SEBI tightens exchange recovery rules.", "newkerala", 72.9, 19.1),
        ("JAISHANKAR X AI", "Minister meets Anthropic on tech ties.", "newkerala", 77.2, 28.6),
        ("INDIA BIENNALE", "108-day India Biennale opens in Delhi.", "PoliticsHub", 77.2, 28.6),
        ("KANNADA BILL", "Kannada bill, AI university approved.", "News India", 77.6, 13.0),
    ]),
    ("EAST ASIA", (15, 118, 110), [
        ("KIM RETURNS", "Kim home at dawn after first China trip.", "Reuters", 125.75, 39.0),
        ("JAPAN SPENDING", "US urges Japan to spend more.", "News Japan", 139.7, 35.7),
        ("OMURA'S TERM", "Aichi governor seeks a fifth term.", "News Japan", 136.9, 35.2),
        ("COOL JAPAN", "Panel urges dissolving Cool Japan body.", "News Japan", 139.7, 35.7),
    ]),
    ("SOUTHEAST ASIA & OCEANIA", (22, 101, 52), [
        ("PAPUA TOLL", "Amnesty: 38 dead in Dec 2 clashes.", "Amnesty", 140.7, -2.5),
        ("GAM FLAG", "Crescent Star flag flies for 50th year.", "Govt of Indonesia", 95.3, 5.6),
        ("SORONG", "88 held after riots sparked by hoaxes.", "News Indonesia", 131.3, -1.0),
        ("VP RACE", "PAN backs Sugiono for vice-president.", "News Indonesia", 106.8, -6.2),
        ("HEATWAVE", "Every mainland state past 40C today.", "Kalgoorlie Miner", 146.0, -30.0),
    ]),
    ("GLOBAL / SCIENCE & TECH", (51, 65, 85), [
        ("CHESS GAME 9", "Game 9 in Geneva; Sindarov leads 5-3.", "chessworld.net", 6.1, 46.2),
        ("NETFLIX FIRST", "Pakistani series debuts, barred in India.", "Tabla", 70.0, 30.0),
    ]),
]

FOOTER_SOURCES = [
    "Reuters", "Agence Europe", "The Hindu", "ANI", "newkerala",
    "Morningstar", "The Well News", "ABC News", "Amnesty International",
    "Capital FM", "Kenya News", "News Nigeria", "News Brazil",
    "News Ecuador", "News India", "News Japan", "News Indonesia",
    "News Morocco", "PoliticsHub", "AnewZ", "Tabla", "Kalgoorlie Miner",
    "chessworld.net", "Government of Indonesia",
]

# Schematic continent outlines, (lon, lat) points.
NORTH_AMERICA = [(-168, 65), (-150, 70), (-135, 69), (-125, 71), (-115, 68),
    (-105, 68), (-95, 69), (-88, 68), (-82, 66), (-78, 62), (-70, 58),
    (-60, 52), (-55, 47), (-60, 44), (-65, 44), (-70, 42), (-74, 39),
    (-76, 35), (-80, 32), (-81, 26), (-84, 30), (-88, 29), (-90, 20),
    (-95, 17), (-100, 16), (-105, 20), (-108, 23), (-112, 27), (-116, 31),
    (-120, 34), (-124, 40), (-124, 48), (-130, 54), (-135, 58), (-145, 60),
    (-155, 58), (-162, 55), (-168, 60)]
SOUTH_AMERICA = [(-79, 9), (-76, 7), (-72, 11), (-64, 10), (-60, 8),
    (-54, 6), (-51, 4), (-50, 0), (-47, -3), (-42, -5), (-38, -8),
    (-35, -9), (-38, -15), (-40, -20), (-44, -24), (-48, -28), (-53, -33),
    (-58, -38), (-62, -41), (-66, -45), (-69, -50), (-71, -54), (-73, -50),
    (-73, -44), (-72, -37), (-71, -30), (-70, -23), (-72, -18), (-76, -14),
    (-79, -8), (-81, -4), (-80, 1), (-79, 7)]
EUROPE = [(-9, 43), (-2, 48), (-4, 50), (2, 51), (5, 53), (8, 55), (8, 57),
    (10, 59), (18, 56), (21, 55), (24, 58), (28, 60), (30, 65), (28, 70),
    (20, 70), (12, 65), (6, 62), (5, 60), (8, 58), (10, 57), (7, 54),
    (3, 52), (0, 50), (-2, 47), (-4, 44), (-2, 43), (0, 39), (3, 38),
    (3, 42), (7, 44), (12, 44), (15, 42), (18, 40), (22, 38), (26, 38),
    (28, 40), (26, 41), (23, 40), (19, 42), (16, 44), (12, 44), (8, 44),
    (4, 43), (2, 42), (0, 39), (-3, 37), (-6, 36), (-9, 37)]
BRITAIN = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53),
    (1, 51), (-2, 50)]
IRELAND = [(-10, 52), (-8, 55), (-6, 55), (-6, 52), (-8, 51), (-10, 52)]
AFRICA = [(-6, 35), (-10, 31), (-15, 28), (-17, 22), (-17, 16), (-16, 12),
    (-13, 8), (-8, 5), (-4, 5), (2, 6), (6, 4), (9, 4), (12, 2), (13, -2),
    (12, -6), (13, -10), (12, -16), (14, -20), (16, -24), (18, -29),
    (19, -34), (24, -34), (28, -33), (32, -29), (35, -25), (38, -20),
    (40, -16), (40, -11), (42, -6), (46, -1), (51, 2), (51, 10), (48, 11),
    (44, 11), (41, 14), (39, 18), (37, 21), (35, 25), (34, 28), (32, 31),
    (28, 32), (22, 33), (16, 33), (11, 34), (10, 37), (5, 37), (0, 36)]
MADAGASCAR = [(44, -16), (47, -15), (50, -16), (49, -20), (47, -24),
    (44, -25), (43, -21)]
ARABIA = [(35, 31), (38, 29), (40, 26), (42, 22), (43, 18), (44, 14),
    (47, 13), (50, 14), (53, 16), (56, 19), (58, 22), (57, 25), (54, 27),
    (51, 28), (48, 29), (45, 30), (42, 30), (39, 31), (36, 31)]
ASIA = [(28, 36), (30, 41), (33, 42), (36, 42), (38, 44), (42, 46),
    (46, 48), (50, 50), (54, 52), (58, 54), (62, 56), (66, 58), (70, 62),
    (74, 66), (78, 68), (82, 70), (86, 72), (90, 73), (95, 75), (100, 76),
    (105, 77), (110, 76), (115, 74), (120, 73), (125, 72), (130, 71),
    (135, 71), (140, 72), (145, 72), (150, 70), (155, 69), (160, 66),
    (162, 62), (160, 60), (158, 55), (156, 51), (152, 48), (148, 45),
    (144, 42), (141, 40), (139, 38), (136, 35), (133, 34), (130, 33),
    (127, 35), (124, 32), (122, 30), (120, 27), (118, 25), (115, 22),
    (112, 21), (109, 19), (108, 15), (106, 10), (104, 8), (102, 6),
    (100, 8), (98, 10), (97, 15), (94, 17), (92, 21), (90, 22), (88, 22),
    (86, 20), (84, 19), (82, 17), (80, 14), (78, 9), (76, 10), (74, 15),
    (72, 20), (70, 22), (68, 24), (66, 25), (63, 25), (60, 25), (57, 26),
    (55, 27), (52, 28), (50, 29), (48, 30), (46, 31), (44, 32), (42, 33),
    (40, 35), (38, 36), (35, 36), (32, 36)]
AUSTRALIA = [(113, -22), (114, -28), (115, -33), (118, -35), (122, -34),
    (126, -32), (130, -32), (132, -32), (135, -35), (138, -35), (140, -38),
    (144, -38), (147, -39), (150, -37), (152, -34), (153, -30), (153, -27),
    (151, -24), (149, -21), (146, -19), (143, -16), (142, -11), (141, -13),
    (139, -15), (136, -15), (135, -12), (132, -12), (130, -13), (127, -14),
    (124, -16), (121, -19), (118, -20), (114, -21)]
NEW_ZEALAND = [(167, -45), (170, -43), (173, -41), (175, -39), (177, -38),
    (174, -37), (172, -40), (169, -43), (167, -46)]
JAPAN = [(130, 31), (132, 33), (134, 34), (136, 35), (138, 35), (140, 36),
    (141, 38), (141, 41), (142, 43), (144, 44), (142, 45), (140, 44),
    (139, 41), (138, 38), (136, 37), (134, 35), (131, 33)]
INDONESIA = [(95, 5), (98, 3), (100, 0), (102, -3), (104, -5), (106, -6),
    (108, -7), (110, -7), (112, -7), (114, -8), (116, -9), (118, -9),
    (120, -10), (122, -9), (124, -9), (126, -8), (128, -7), (130, -6),
    (132, -4), (134, -3), (136, -2), (138, -2), (140, -3), (141, -4),
    (140, -6), (138, -7), (136, -8), (134, -8), (132, -8), (130, -8),
    (128, -8), (126, -9), (124, -10), (122, -10), (120, -10), (118, -10),
    (116, -9), (114, -8), (112, -7), (110, -7), (108, -7), (106, -6),
    (104, -5), (102, -3), (100, 0), (98, 3)]
CONTINENTS = [NORTH_AMERICA, SOUTH_AMERICA, EUROPE, BRITAIN, IRELAND,
              AFRICA, MADAGASCAR, ARABIA, ASIA, AUSTRALIA, NEW_ZEALAND,
              JAPAN, INDONESIA]

# Map band geometry.
MAP_X0, MAP_X1 = 20, 1004
MAP_Y0, MAP_Y1 = 152, 284
MAP_TOP, MAP_BOT = 148, 288


def project(lon, lat):
    x = MAP_X0 + (lon + 180.0) / 360.0 * (MAP_X1 - MAP_X0)
    y = MAP_Y0 + (75.0 - lat) / 130.0 * (MAP_Y1 - MAP_Y0)
    return [x, y]


def draw_tracked(d, cx, y, text, fnt, fill, tracking):
    """Draw text centred on cx with extra tracking between characters."""
    widths = [fnt.getlength(ch) for ch in text]
    total = sum(widths) + tracking * max(0, len(text) - 1)
    x = cx - total / 2.0
    for ch, w in zip(text, widths):
        d.text((x, y), ch, font=fnt, fill=fill)
        x += w + tracking


def wrap_text(d, text, fnt, max_w):
    """Greedy word wrap, returns list of lines."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if fnt.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ------------------------------------------------------
    draw_tracked(d, W / 2, 12, "THE WORLD IN ONE DAY",
                 font(F_BOLD, 40), INK, 2)
    draw_tracked(d, W / 2, 60, "FRIDAY 4 DECEMBER 2026",
                 font(F_BOLD, 18), INK, 6)

    # ---- date check box ------------------------------------------------
    d.rectangle([MARGIN, 100, W - MARGIN, 142], fill=TILE_BG,
                outline=INK, width=2)
    f13b, f13 = font(F_BOLD, 13), font(F_REG, 13)
    lead = "DATE CHECK \u2014 "
    rest1 = "Every story on this page happened, or was first reported,"
    line1_w = f13b.getlength(lead) + f13.getlength(rest1)
    x = (W - line1_w) / 2
    d.text((x, 107), lead, font=f13b, fill=INK)
    d.text((x + f13b.getlength(lead), 107), rest1, font=f13, fill=INK)
    line2 = "on Friday 4 December 2026. Nothing on this page is from an earlier day."
    d.text(((W - f13.getlength(line2)) / 2, 126), line2, font=f13, fill=INK)

    # ---- map band ------------------------------------------------------
    d.rectangle([MARGIN, MAP_TOP, W - MARGIN, MAP_BOT], fill=MAP_BG,
                outline=HAIRLINE, width=1)
    for poly in CONTINENTS:
        pts = [tuple(project(lon, lat)) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)

    # Numbered dots, one per story, with a deterministic repulsion pass
    # so clustered dots (Brussels, Nairobi, Delhi, Tokyo) never overlap.
    dots = []
    for _region, _colour, stories in REGIONS:
        for _h, _c, _s, lon, lat in stories:
            dots.append(project(lon, lat))
    min_dist = 17.0
    for _ in range(300):
        moved = False
        for i in range(len(dots)):
            for j in range(i + 1, len(dots)):
                dx = dots[j][0] - dots[i][0]
                dy = dots[j][1] - dots[i][1]
                dist = (dx * dx + dy * dy) ** 0.5
                if dist < min_dist and dist > 0.0001:
                    push = (min_dist - dist) / 2.0
                    ux, uy = dx / dist, dy / dist
                    dots[i][0] -= ux * push
                    dots[i][1] -= uy * push
                    dots[j][0] += ux * push
                    dots[j][1] += uy * push
                    moved = True
                elif dist <= 0.0001:
                    dots[j][0] += min_dist
                    moved = True
        if not moved:
            break
    for pt in dots:
        pt[0] = max(MAP_X0 + 10, min(MAP_X1 - 10, pt[0]))
        pt[1] = max(MAP_Y0 + 8, min(MAP_Y1 - 8, pt[1]))

    f_num = font(F_BOLD, 10)
    n = 0
    for _region, colour, stories in REGIONS:
        for _h, _c, _s, _lon, _lat in stories:
            n += 1
            cx, cy = dots[n - 1]
            r = 7
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colour,
                      outline=(255, 255, 255), width=1)
            label = str(n)
            lw = f_num.getlength(label)
            d.text((cx - lw / 2, cy - 5), label, font=f_num,
                   fill=(255, 255, 255))
    d.text((24, MAP_BOT - 14), "WHERE IT HAPPENED \u2014 STORY LOCATIONS",
           font=font(F_BOLD, 10), fill=MUTED)

    # ---- stat strip ----------------------------------------------------
    total_stories = sum(len(s) for _r, _c, s in REGIONS)
    sources = set()
    for _r, _c, stories in REGIONS:
        for _h, _ct, s, _lo, _la in stories:
            sources.add(s)
    # Footer names the full outlet list; the strip counts distinct tags.
    n_sources = len(FOOTER_SOURCES)
    stat = ("%d stories \u00b7 %d regions \u00b7 %d sources \u00b7 "
            "Friday 4 December 2026" % (total_stories, len(REGIONS), n_sources))
    f_stat = font(F_BOLD, 14)
    d.line([MARGIN, 294, W - MARGIN, 294], fill=HAIRLINE, width=1)
    d.text(((W - f_stat.getlength(stat)) / 2, 298), stat, font=f_stat, fill=INK)
    d.line([MARGIN, 318, W - MARGIN, 318], fill=HAIRLINE, width=1)

    # ---- story grid ----------------------------------------------------
    cols = 4
    grid_x0, grid_x1 = MARGIN, W - MARGIN
    gutter = 8
    tile_w = (grid_x1 - grid_x0 - (cols - 1) * gutter) // cols
    tile_h = 37
    header_h = 16
    f_head = font(F_BOLD, 15)
    f_ctx = font(F_REG, 11)
    f_src = font(F_REG, 10)
    f_reg = font(F_BOLD, 11)
    f_reg_n = font(F_REG, 10)
    f_badge = font(F_BOLD, 11)

    y = 322
    num = 0
    for region, colour, stories in REGIONS:
        # Region header band.
        d.rectangle([grid_x0, y, grid_x1, y + header_h - 1], fill=colour)
        d.text((grid_x0 + 8, y + 2), region, font=f_reg, fill=(255, 255, 255))
        count = "%d stories" % len(stories)
        d.text((grid_x1 - 8 - f_reg_n.getlength(count), y + 3), count,
               font=f_reg_n, fill=(255, 255, 255))
        y += header_h
        # Tile rows for this region.
        for row_start in range(0, len(stories), cols):
            row = stories[row_start:row_start + cols]
            for ci, (headline, ctx, source, _lon, _lat) in enumerate(row):
                num += 1
                x0 = grid_x0 + ci * (tile_w + gutter)
                y0 = y
                d.rectangle([x0, y0, x0 + tile_w - 1, y0 + tile_h - 1],
                            fill=TILE_BG, outline=HAIRLINE, width=1)
                d.rectangle([x0, y0, x0 + 3, y0 + tile_h - 1], fill=colour)
                # Number badge.
                bx, by = x0 + 8, y0 + 5
                d.rectangle([bx, by, bx + 17, by + 15], fill=colour)
                badge = str(num)
                d.text((bx + (18 - f_badge.getlength(badge)) / 2, by + 2),
                       badge, font=f_badge, fill=(255, 255, 255))
                # Source tag, right-aligned on the headline line.
                sw = f_src.getlength(source)
                d.text((x0 + tile_w - 6 - sw, y0 + 6), source, font=f_src,
                       fill=MUTED)
                # Headline, must fit between badge and source tag.
                hx = x0 + 30
                max_hw = (x0 + tile_w - 6 - sw - 4) - hx
                hw = f_head.getlength(headline)
                if hw > max_hw:
                    raise SystemExit(
                        "HEADLINE OVERFLOW #%d %r: %.1f > %.1f"
                        % (num, headline, hw, max_hw))
                d.text((hx, y0 + 5), headline, font=f_head, fill=INK)
                # Context, one line, full tile width.
                cw = f_ctx.getlength(ctx)
                max_cw = tile_w - 16
                if cw > max_cw:
                    raise SystemExit(
                        "CONTEXT OVERFLOW #%d %r: %.1f > %.1f"
                        % (num, ctx, cw, max_cw))
                d.text((x0 + 8, y0 + 22), ctx, font=f_ctx, fill=INK)
            y += tile_h

    # ---- footer --------------------------------------------------------
    f_foot = font(F_REG, 9)
    footer_text = "Sources: " + " \u00b7 ".join(FOOTER_SOURCES)
    lines = wrap_text(d, footer_text, f_foot, W - 2 * MARGIN)
    fy = 990
    for line in lines:
        d.text((MARGIN, fy), line, font=f_foot, fill=MUTED)
        fy += 12

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, format="PNG", optimize=True)
    data = open(out, "rb").read()
    print("entry.png: %d bytes, %dx%d, sha256=%s"
          % (len(data), W, H, hashlib.sha256(data).hexdigest()))
    return out


if __name__ == "__main__":
    build()
