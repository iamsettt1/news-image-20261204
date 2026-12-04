#!/usr/bin/env python3
"""Build entry.png for make.fun news-image-20261204 — v2 legibility redesign.

v1 was a world map with numbered pins and dense story cards. The GLM gate
panel ruled its content identical to a clean region digest but its type too
small and tight to read at thumbnail size. v2 keeps v1's verified 40-story
data exactly (the REGIONS block below is carried over unchanged) and renders
it as a legibility-first digest:

  - bold masthead naming the day, "Friday 4 December 2026";
  - a summary bar (40 stories · 9 regions · 24 sources) and a thin
    colour strip keyed to the region palette;
  - three well-spaced columns grouped by region, with strong colour-coded
    region header bands; every story gets a 23px bold headline, a one-line
    14px context and a small source tag — sized to stay legible when the
    page is scaled to 300 px wide;
  - region blocks are partitioned across the three columns at story
    granularity (a small search over break points) so the columns balance
    and nothing overflows the page.

Deterministic: fixed story order, fixed geometry, no timestamps, no
unseeded randomness. Run twice -> byte-identical PNG.

Only this file uses Pillow. main.py (the shipped entrypoint) is stdlib-only.
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 22
PAPER = (252, 250, 245)
INK = (25, 25, 25)
BODY_INK = (38, 36, 32)
TAG = (84, 79, 68)
MUTED = (110, 103, 89)
HAIRLINE = (226, 220, 203)
WHITE = (255, 255, 255)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
F_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
F_REG = os.path.join(FONT_DIR, "DejaVuSans.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- stories
# (region, headline <= ~20 chars, context <= ~40 chars, source, lon, lat)
# Every story happened, or was first reported, on Friday 4 December 2026.
# Carried over unchanged from v1 — the data is final.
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

# ------------------------------------------------------------- layout
# Three digest columns. Type sizes are set for the 300 px thumbnail:
# at 300/1024 scale the 23px bold headlines keep ~5px cap height,
# where v1's 15px headlines fell to ~3px and were ruled illegible.
COLS = 3
GUTTER = 20
COL_W = (W - 2 * MARGIN - (COLS - 1) * GUTTER) // COLS   # 313
TEXT_OFF = 10                    # text starts this far into the column
BODY_Y0 = 166                    # first column content top
BODY_Y1 = 972                    # last column content bottom
HEADER_H = 40                    # region band 32 + 8 gap
HEADER_BAND = 32
CONT_H = 30                      # continuation band 22 + 8 gap
CONT_BAND = 22
STORY_H = 49                     # headline pitch 27 + context pitch 17 + 5

F_KICKER = font(F_BOLD, 16)
F_DATE = font(F_BOLD, 54)
F_SUMMARY = font(F_BOLD, 15)
F_REGION = font(F_BOLD, 17)
F_CONT = font(F_BOLD, 12)
F_HEAD = font(F_BOLD, 23)
F_CTX = font(F_REG, 14)
F_SRC = font(F_REG, 11)
F_FOOT = font(F_REG, 10)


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


def flatten_items():
    """The page as a flat item list: ('header', region_idx) and
    ('story', region_idx, story_idx), in reading order."""
    items = []
    for ri, (_name, _colour, stories) in enumerate(REGIONS):
        items.append(("header", ri, -1))
        for si in range(len(stories)):
            items.append(("story", ri, si))
    return items


def item_height(item):
    return HEADER_H if item[0] == "header" else STORY_H


def column_height(items, lo, hi, first):
    """Height of items[lo:hi] in one column. A column that starts
    mid-region (its first item is a story whose header is in the
    previous column) pays for a continuation band."""
    h = sum(item_height(it) for it in items[lo:hi])
    if not first and items[lo][0] == "story":
        h += CONT_H
    return h


def partition(items):
    """Choose two break points minimising the tallest column.
    A break may not fall immediately after a header (a header never
    sits alone at a column bottom)."""
    n = len(items)
    best = None
    for b1 in range(1, n - 1):
        if items[b1 - 1][0] == "header":
            continue
        h1 = column_height(items, 0, b1, True)
        if best is not None and h1 >= best[0]:
            continue
        for b2 in range(b1 + 1, n):
            if items[b2 - 1][0] == "header":
                continue
            h2 = column_height(items, b1, b2, False)
            h3 = column_height(items, b2, n, False)
            tallest = max(h1, h2, h3)
            if best is None or tallest < best[0]:
                best = (tallest, b1, b2)
    if best is None:
        raise SystemExit("no valid column partition")
    return best[1], best[2], best[0]


def draw_header(d, x, y, ri, cont=False):
    name, colour, _stories = REGIONS[ri]
    band = CONT_BAND if cont else HEADER_BAND
    fnt = F_CONT if cont else F_REGION
    label = name + " (CONT.)" if cont else name
    d.rectangle([x, y, x + COL_W, y + band], fill=colour)
    d.text((x + TEXT_OFF, y + (band - (12 if cont else 17)) // 2 - 1),
           label, font=fnt, fill=WHITE)


def draw_story(d, x, y, ri, si):
    _name, colour, stories = REGIONS[ri]
    headline, ctx, source, _lon, _lat = stories[si]
    # Colour tick tying the story to its region band.
    d.rectangle([x, y + 2, x + 3, y + 41], fill=colour)
    tx = x + TEXT_OFF
    # Source tag, right-aligned on the headline line.
    sw = F_SRC.getlength(source)
    d.text((x + COL_W - sw, y + 7), source, font=F_SRC, fill=TAG)
    hw = F_HEAD.getlength(headline)
    if hw + 8 + sw > COL_W - TEXT_OFF:
        raise SystemExit("HEADLINE+SOURCE OVERFLOW %r / %r: %.1f + %.1f"
                         % (headline, source, hw, sw))
    d.text((tx, y), headline, font=F_HEAD, fill=INK)
    cw = F_CTX.getlength(ctx)
    if cw > COL_W - TEXT_OFF:
        raise SystemExit("CONTEXT OVERFLOW %r: %.1f > %d"
                         % (ctx, cw, COL_W - TEXT_OFF))
    d.text((tx, y + 27), ctx, font=F_CTX, fill=BODY_INK)


def draw_column(d, x, items, lo, hi, first):
    y = BODY_Y0
    if not first and items[lo][0] == "story":
        draw_header(d, x, y, items[lo][1], cont=True)
        y += CONT_H
    for it in items[lo:hi]:
        if it[0] == "header":
            draw_header(d, x, y, it[1])
            y += HEADER_H
        else:
            draw_story(d, x, y, it[1], it[2])
            y += STORY_H
    return y - BODY_Y0


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ------------------------------------------------------
    draw_tracked(d, W / 2, 14, "THE WORLD IN ONE DAY", F_KICKER, MUTED, 4)
    date = "Friday 4 December 2026"
    d.text(((W - F_DATE.getlength(date)) / 2, 36), date, font=F_DATE, fill=INK)
    total_stories = sum(len(s) for _r, _c, s in REGIONS)
    stat = "%d stories \u00b7 %d regions \u00b7 %d sources" % (
        total_stories, len(REGIONS), len(FOOTER_SOURCES))
    d.line([MARGIN, 112, W - MARGIN, 112], fill=HAIRLINE, width=1)
    d.text(((W - F_SUMMARY.getlength(stat)) / 2, 119), stat,
           font=F_SUMMARY, fill=INK)
    d.line([MARGIN, 142, W - MARGIN, 142], fill=HAIRLINE, width=1)
    # Colour strip keyed to the region palette, segments sized by
    # story count — the one visual accent, it costs no legibility.
    sx = MARGIN
    strip_w = W - 2 * MARGIN
    for _name, colour, stories in REGIONS:
        seg = strip_w * len(stories) / total_stories
        d.rectangle([sx, 148, sx + seg, 154], fill=colour)
        sx += seg

    # ---- story columns ---------------------------------------------------
    items = flatten_items()
    b1, b2, tallest = partition(items)
    if BODY_Y0 + tallest > BODY_Y1:
        raise SystemExit("COLUMN OVERFLOW: tallest column %dpx, body %dpx"
                         % (tallest, BODY_Y1 - BODY_Y0))
    spans = [(0, b1, True), (b1, b2, False), (b2, len(items), False)]
    for ci, (lo, hi, first) in enumerate(spans):
        x = MARGIN + ci * (COL_W + GUTTER)
        draw_column(d, x, items, lo, hi, first)
        if ci:
            gx = x - GUTTER // 2
            d.line([gx, BODY_Y0, gx, BODY_Y1], fill=HAIRLINE, width=1)

    # ---- footer --------------------------------------------------------
    d.line([MARGIN, 978, W - MARGIN, 978], fill=HAIRLINE, width=1)
    footer_text = "Sources: " + " \u00b7 ".join(FOOTER_SOURCES)
    fy = 986
    for line in wrap_text(d, footer_text, F_FOOT, W - 2 * MARGIN):
        d.text((MARGIN, fy), line, font=F_FOOT, fill=MUTED)
        fy += 13

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, format="PNG", optimize=True)
    data = open(out, "rb").read()
    print("entry.png: %d bytes, %dx%d, sha256=%s"
          % (len(data), W, H, hashlib.sha256(data).hexdigest()))
    return out


if __name__ == "__main__":
    build()
