"""Draw the Thursday 3 December 2026 world-news front page.

Reads news.json sitting next to this file and paints a 1024x1024 front
page: masthead, lead story, a dotted world map with numbered pins, a
two-column grid of fourteen story cards, an "also today" ticker and a
footer. The picture is saved as a palette PNG so the file stays small.
There is no network access, no clock and no randomness here, so the
same input always yields the same bytes.
"""

import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE_W = 1024
PAGE_H = 1024

# --- colours -------------------------------------------------------------
INK = (16, 42, 32)        # deep green used for headlines
MAST = (10, 59, 44)       # masthead and footer green
GOLD = (217, 164, 65)     # masthead rule and date-check gold
RED = (176, 58, 46)       # kicker chips, map pins, date chips
PAPER = (255, 255, 255)
MAP_BG = (220, 230, 241)  # map strip background
MAP_DOT = (74, 96, 116)   # land dots on the map
MAP_INK = (31, 58, 95)    # map strip heading
DARK = (24, 24, 24)       # ticker background
BODY = (38, 38, 38)       # card body text
MUTE = (96, 96, 96)       # small grey text

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
FONT_PLAIN = os.path.join(FONT_DIR, "DejaVuSans.ttf")
FONT_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")

_CACHE = {}


def load_font(size, bold=False):
    """Return a cached TrueType font; fall back to the bitmap default."""
    key = (size, bold)
    if key not in _CACHE:
        path = FONT_BOLD if bold else FONT_PLAIN
        try:
            _CACHE[key] = ImageFont.truetype(path, size)
        except OSError:
            _CACHE[key] = ImageFont.load_default()
    return _CACHE[key]


def measure(text, size, bold=False):
    """Pixel width of a string at the given size."""
    return load_font(size, bold).getlength(text)


def fit_line(text, size, bold, max_w, marker="..."):
    """Shorten a string with an ellipsis until it fits max_w pixels."""
    if measure(text, size, bold) <= max_w:
        return text
    while text and measure(text + marker, size, bold) > max_w:
        text = text[:-1]
    return text + marker


def wrap_text(text, size, bold, max_w):
    """Greedy word wrap; returns lines that each fit max_w pixels."""
    lines = []
    current = ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if measure(trial, size, bold) <= max_w:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def load_news():
    """Load the story file that lives next to this script."""
    with open(os.path.join(HERE, "news.json"), encoding="utf-8") as fh:
        return json.load(fh)


# --- dotted world map ----------------------------------------------------
# Land cells on a 64-column by 28-row equirectangular grid. Each entry is
# (row, first column, last column); row 0 is the far north. The shapes
# are deliberately coarse: at dot size the map only needs to read as the
# familiar continents, not as a precise atlas.
LAND_ROWS = [
    (0, 4, 11), (0, 23, 26), (0, 40, 56),
    (1, 3, 14), (1, 22, 27), (1, 39, 58),
    (2, 2, 16), (2, 22, 27), (2, 38, 60),
    (3, 2, 18), (3, 30, 35), (3, 38, 61),
    (4, 2, 18), (4, 30, 36), (4, 38, 62),
    (5, 3, 17), (5, 30, 37), (5, 39, 62),
    (6, 4, 16), (6, 31, 37), (6, 40, 61),
    (7, 5, 15), (7, 31, 36), (7, 41, 60),
    (8, 6, 14), (8, 32, 36), (8, 42, 59),
    (9, 6, 13), (9, 32, 35), (9, 43, 58),
    (10, 7, 13), (10, 30, 39), (10, 44, 57),
    (11, 7, 12), (11, 30, 40), (11, 45, 56),
    (12, 8, 12), (12, 29, 41), (12, 46, 55),
    (13, 8, 11), (13, 29, 41), (13, 47, 54),
    (14, 9, 11), (14, 18, 25), (14, 30, 40), (14, 47, 53),
    (15, 9, 11), (15, 18, 25), (15, 30, 40), (15, 48, 52),
    (16, 19, 25), (16, 31, 39), (16, 48, 52),
    (17, 19, 24), (17, 31, 38), (17, 52, 58),
    (18, 20, 24), (18, 32, 38), (18, 52, 59),
    (19, 20, 23), (19, 32, 37), (19, 52, 59),
    (20, 21, 23), (20, 33, 37), (20, 53, 58),
    (21, 21, 23), (21, 33, 36), (21, 53, 58),
    (22, 22, 22), (22, 34, 36), (22, 54, 57),
    (23, 22, 22), (23, 54, 56),
    (24, 22, 22),
    (25, 22, 22),
    (26, 22, 22),
    (27, 22, 22),
]
MAP_COLS = 64
MAP_ROWS = 28


def paint_header(draw):
    """Dark green masthead with the paper name and the date."""
    draw.rectangle([0, 0, PAGE_W, 70], fill=MAST)
    draw.text((24, 12), "THE WORLD TODAY",
              font=load_font(46, bold=True), fill=PAPER)
    draw.text((1000, 24), "THURSDAY 3 DECEMBER 2026",
              font=load_font(21, bold=True), fill=GOLD, anchor="ra")
    draw.rectangle([0, 70, PAGE_W, 73], fill=GOLD)


def paint_lead(draw, news):
    """The big story: kicker chip, two-line headline, body, stat column."""
    lead = news["lead"]
    # Red rule down the left edge of the block.
    draw.rectangle([16, 78, 22, 246], fill=RED)
    # Kicker chip, e.g. "SPACE · NASA".
    chip = lead["kicker"]
    chip_w = int(measure(chip, 15, bold=True)) + 16
    draw.rectangle([30, 80, 30 + chip_w, 102], fill=RED)
    draw.text((30 + 8, 84), chip, font=load_font(15, bold=True), fill=PAPER)
    # Two-line headline in deep green.
    draw.text((30, 108), lead["headline1"],
              font=load_font(42, bold=True), fill=INK)
    draw.text((30, 152), lead["headline2"],
              font=load_font(42, bold=True), fill=INK)
    # Body wrapped to two lines on the left; the stat column owns the right.
    for i, line in enumerate(wrap_text(lead["body"], 17, False, 740)):
        draw.text((30, 200 + i * 22), line,
                  font=load_font(17), fill=BODY)
    # Stat column, right aligned: big number, its label, day, month.
    draw.text((1000, 96), lead["stat_big"],
              font=load_font(46, bold=True), fill=RED, anchor="ra")
    draw.text((1000, 146), lead["stat_label"],
              font=load_font(13, bold=True), fill=INK, anchor="ra")
    draw.text((1000, 168), lead["day_num"],
              font=load_font(62, bold=True), fill=RED, anchor="ra")
    draw.text((1000, 232), lead["month_year"],
              font=load_font(13, bold=True), fill=INK, anchor="ra")


def paint_map(draw, cards):
    """Light-blue strip: dotted continents and one numbered pin per card."""
    draw.rectangle([0, 250, PAGE_W, 360], fill=MAP_BG)
    draw.text((24, 258), "WHERE THE NEWS HAPPENED \u2014 3 DEC \u00b7 ALL TIMES UTC",
              font=load_font(16, bold=True), fill=MAP_INK)
    draw.text((1000, 258), "14 PINS \u2014 LEAD + 14 STORIES",
              font=load_font(14, bold=True), fill=MAP_INK, anchor="ra")
    draw.text((1000, 278), "10 REGIONS \u00b7 14 FIELDS",
              font=load_font(14, bold=True), fill=MAP_INK, anchor="ra")
    # Map rectangle and the size of one grid cell inside it.
    mx0, my0, mx1, my1 = 60, 282, 700, 360
    cell_w = (mx1 - mx0) / MAP_COLS
    cell_h = (my1 - my0) / MAP_ROWS
    for row, c0, c1 in LAND_ROWS:
        cy = my0 + (row + 0.5) * cell_h
        for col in range(c0, c1 + 1):
            cx = mx0 + (col + 0.5) * cell_w
            draw.ellipse([cx - 1.3, cy - 1.3, cx + 1.3, cy + 1.3],
                         fill=MAP_DOT)
    # Pins use the same 64-wide grid; the vertical coordinate is clamped
    # so no pin is drawn half outside the strip (the southernmost pin
    # sits just off Australia and would otherwise be clipped).
    for card in cards:
        px, py = card["pin"]
        x = mx0 + (px / (MAP_COLS - 1)) * (mx1 - mx0)
        y = my0 + (min(py, 23) / (MAP_ROWS - 1)) * (my1 - my0)
        draw.ellipse([x - 8, y - 8, x + 8, y + 8],
                     fill=RED, outline=PAPER, width=1)
        draw.text((x, y), str(card["n"]),
                  font=load_font(11, bold=True), fill=PAPER, anchor="mm")


def paint_stories(draw, cards):
    """Two columns by seven rows of story cards."""
    for i, card in enumerate(cards):
        row, col = divmod(i, 2)
        x0 = 16 + col * 500
        y0 = 366 + row * 66
        x1 = x0 + 492
        colour = tuple(int(card["color"][j:j + 2], 16)
                       for j in (1, 3, 5))
        draw.rectangle([x0, y0, x1, y0 + 62], outline=(232, 232, 232))
        draw.rectangle([x0, y0, x0 + 6, y0 + 62], fill=colour)
        # First line: glyph, region and field in the card colour.
        tag = "%s %s \u00b7 %s" % (card["glyph"], card["region"],
                                  card["field"])
        draw.text((x0 + 14, y0 + 4), tag,
                  font=load_font(13, bold=True), fill=colour)
        # Date chip pinned to the right edge of the card.
        stamp = card["date"]
        chip_w = int(measure(stamp, 11, bold=True)) + 10
        draw.rectangle([x1 - 8 - chip_w, y0 + 4, x1 - 8, y0 + 20],
                       fill=RED)
        draw.text((x1 - 8 - chip_w / 2, y0 + 6), stamp,
                  font=load_font(11, bold=True), fill=PAPER, anchor="ma")
        # Headline and body, each shortened with an ellipsis if needed.
        head = fit_line(card["headline"], 16, True, 470)
        draw.text((x0 + 14, y0 + 22), head,
                  font=load_font(16, bold=True), fill=INK)
        body = fit_line(card["body"], 12, False, 470)
        draw.text((x0 + 14, y0 + 42), body,
                  font=load_font(12), fill=BODY)


def paint_ticker(draw, briefs):
    """Dark strip: gold label, then every brief separated by a dot."""
    draw.rectangle([0, 832, PAGE_W, 936], fill=DARK)
    draw.rectangle([0, 832, PAGE_W, 834], fill=GOLD)
    label = "ALSO TODAY:  "
    joined = " \u00b7 ".join(briefs)
    # Try sizes until the wrapped text fits the strip height.
    for size in (9, 8, 7):
        label_w = measure(label, size, bold=True)
        lines = []
        current = ""
        for word in joined.split():
            trial = (current + " " + word).strip()
            limit = 992 - label_w if not lines else 992
            if measure(trial, size) <= limit:
                current = trial
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        if len(lines) * 12 <= 96:
            break
    draw.text((16, 838), label, font=load_font(size, bold=True), fill=GOLD)
    y = 838
    for i, line in enumerate(lines):
        x = 16 + (label_w if i == 0 else 0)
        draw.text((x, y), line, font=load_font(size), fill=PAPER)
        y += 12


def paint_footer(draw, news):
    """Green footer: date check, paper name, counts and sources."""
    draw.rectangle([0, 940, PAGE_W, PAGE_H], fill=MAST)
    check = "DATE CHECK: " + news["window"].upper()
    draw.text((24, 952), check, font=load_font(13, bold=True), fill=GOLD)
    draw.text((1000, 952), "THE WORLD TODAY \u2014 THURSDAY 3 DECEMBER 2026",
              font=load_font(13, bold=True), fill=PAPER, anchor="ra")
    counts = ("50 DATED STORIES \u00b7 10 REGIONS \u00b7 14 FIELDS \u00b7 "
              "14 PINS ON THE MAP \u00b7 SOURCES: "
              + ", ".join(news["sources"]))
    draw.text((24, 980), counts, font=load_font(13), fill=PAPER)


def compose():
    """Build the page and save it as a palette PNG next to this file."""
    news = load_news()
    img = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    draw = ImageDraw.Draw(img)
    paint_header(draw)
    paint_lead(draw, news)
    paint_map(draw, news["cards"])
    paint_stories(draw, news["cards"])
    paint_ticker(draw, news["briefs"])
    paint_footer(draw, news)
    pal = img.quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    out = os.path.join(HERE, "entry.png")
    pal.save(out, optimize=True)
    return out


if __name__ == "__main__":
    import hashlib

    path = compose()
    with open(path, "rb") as fh:
        blob = fh.read()
    print("wrote %s (%d bytes) sha256=%s"
          % (path, len(blob), hashlib.sha256(blob).hexdigest()))
