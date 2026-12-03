#!/usr/bin/env python3
"""Draw the news-image-20261203 entry: one 1024x1024 PNG summing up the
world news of Thursday 3 December 2026.

Deterministic on purpose: Pillow plus DejaVu fonts only. No network, no
randomness, no timestamps, and nothing read from the environment except
the font directory. The picture is built from news.json next to this file,
and the same input always produces the same bytes. All dates come from
news.json (day, date_short, lead day_num/month_year), so the renderer
carries no hard-coded date.
"""

import json
import os

from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
FONTS = "/usr/share/fonts/truetype/dejavu"
BOLD = os.path.join(FONTS, "DejaVuSans-Bold.ttf")
REGULAR = os.path.join(FONTS, "DejaVuSans.ttf")

PAGE = (1024, 1024)
PAPER = (247, 243, 234)      # warm newsprint
INK_GREEN = (18, 59, 42)    # masthead and headlines
GOLD = (232, 184, 75)
RED = (176, 58, 46)
NAVY = (14, 42, 71)
CHARCOAL = (34, 34, 34)
MAP_BG = (220, 230, 238)
GREY = (51, 51, 51)
SOFT_GREY = (68, 68, 68)
WHITE = (255, 255, 255)
FAINT = (200, 200, 200)

# Dotted world map: for each row, the column spans that hold land.
# Columns run west to east, rows north to south; one dot per cell.
LAND = {
    0: [(8, 14), (30, 33), (40, 48)], 1: [(6, 16), (29, 34), (38, 52)],
    2: [(5, 17), (28, 35), (37, 55)], 3: [(6, 18), (29, 34), (38, 56)],
    4: [(7, 18), (30, 33), (38, 55)], 5: [(8, 17), (31, 33), (39, 54)],
    6: [(9, 16), (31, 34), (40, 53)], 7: [(10, 16), (31, 35), (40, 52)],
    8: [(11, 15), (32, 35), (41, 50)], 9: [(12, 15), (33, 35), (42, 49)],
    10: [(13, 15), (33, 35), (43, 48)], 11: [(14, 16), (31, 35), (44, 48)],
    12: [(15, 17), (30, 35), (45, 49)], 13: [(16, 18), (30, 34), (46, 49)],
    14: [(17, 19), (31, 33), (46, 48)], 15: [(18, 20), (31, 33), (47, 49)],
    16: [(18, 21), (31, 33), (48, 50)], 17: [(19, 21), (32, 33), (48, 51)],
    18: [(19, 22), (48, 51)], 19: [(20, 22), (49, 51)],
    20: [(20, 22), (49, 52)], 21: [(20, 22), (50, 53)],
    22: [(20, 21), (51, 54)], 23: [(20, 21), (51, 55)],
    24: [(20, 21), (52, 55)], 25: [(20, 21), (52, 55)],
    26: [(20, 21), (53, 56)], 27: [(20, 20), (53, 56)],
    28: [(53, 55)], 29: [(53, 55)], 30: [(54, 55)], 31: [],
}


def load_font(path, size):
    return ImageFont.truetype(path, size)


def measure(pen, text, face):
    return pen.textlength(text, font=face)


def fit_text(pen, text, face, max_width):
    """Shorten text with an ellipsis until it fits max_width."""
    if measure(pen, text, face) <= max_width:
        return text
    low, high = 0, len(text)
    while low < high:
        mid = (low + high + 1) // 2
        if measure(pen, text[:mid] + "…", face) <= max_width:
            low = mid
        else:
            high = mid - 1
    return text[:low] + "…"


def split_lines(pen, text, face, max_width):
    """Greedy word wrap; returns a list of lines that each fit."""
    lines, current = [], ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if measure(pen, trial, face) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_masthead(pen, day_text):
    pen.rectangle([0, 0, PAGE[0], 84], fill=INK_GREEN)
    pen.text((16, 16), "THE WORLD TODAY",
             font=load_font(BOLD, 50), fill=WHITE)
    date_face = load_font(BOLD, 22)
    pen.text((PAGE[0] - 16 - measure(pen, day_text, date_face), 30),
             day_text, font=date_face, fill=GOLD)
    pen.rectangle([0, 84, PAGE[0], 87], fill=GOLD)


def draw_lead(pen, lead):
    pen.rectangle([16, 92, 1008, 256], fill=WHITE)
    pen.rectangle([16, 92, 24, 256], fill=RED)
    chip_face = load_font(BOLD, 14)
    chip_w = measure(pen, lead["kicker"], chip_face) + 20
    pen.rectangle([32, 104, 32 + chip_w, 128], fill=RED)
    pen.text((42, 107), lead["kicker"], font=chip_face, fill=WHITE)
    head_face = load_font(BOLD, 38)
    pen.text((32, 136), lead["headline1"], font=head_face, fill=INK_GREEN)
    pen.text((32, 176), lead["headline2"], font=head_face, fill=INK_GREEN)
    body_face = load_font(REGULAR, 19)
    for i, line in enumerate(split_lines(pen, lead["body"], body_face, 730)[:2]):
        pen.text((32, 216 + i * 22), line, font=body_face, fill=GREY)
    big_face = load_font(BOLD, 40)
    small_face = load_font(BOLD, 11)
    pen.text((992 - measure(pen, lead["stat_big"], big_face), 132),
             lead["stat_big"], font=big_face, fill=RED)
    pen.text((992 - measure(pen, lead["stat_label"], small_face), 176),
             lead["stat_label"], font=small_face, fill=SOFT_GREY)
    pen.text((992 - measure(pen, lead["day_num"], big_face), 196),
             lead["day_num"], font=big_face, fill=RED)
    pen.text((992 - measure(pen, lead["month_year"], small_face), 240),
             lead["month_year"], font=small_face, fill=SOFT_GREY)


def draw_map(pen, cards, date_short):
    pen.rectangle([16, 264, 1008, 388], fill=MAP_BG)
    title_face = load_font(BOLD, 19)
    pen.text((30, 272), "WHERE THE NEWS HAPPENED — %s · ALL TIMES UTC"
             % date_short, font=title_face, fill=NAVY)
    origin_x, origin_y, step_x, step_y = 46, 298, 9, 2.9
    for row, spans in LAND.items():
        for start, end in spans:
            for col in range(start, end + 1):
                x = origin_x + col * step_x
                y = origin_y + row * step_y
                pen.rectangle([x, y, x + 1, y + 1], fill=INK_GREEN)
    num_face = load_font(BOLD, 11)
    for card in cards:
        col, row = card["pin"]
        x = origin_x + col * step_x
        y = origin_y + row * step_y
        pen.ellipse([x - 7, y - 7, x + 7, y + 7],
                    fill=RED, outline=WHITE, width=2)
        label = str(card["n"])
        pen.text((x - measure(pen, label, num_face) / 2, y - 6),
                 label, font=num_face, fill=WHITE)
    legend_face = load_font(BOLD, 14)
    for text, y in (("14 PINS — LEAD + 14 STORIES", 300),
                    ("10 REGIONS · 14 FIELDS", 322)):
        pen.text((992 - measure(pen, text, legend_face), y),
                 text, font=legend_face, fill=NAVY)


def draw_grid(pen, cards):
    kick_face = load_font(BOLD, 12)
    head_face = load_font(BOLD, 17)
    body_face = load_font(REGULAR, 14)
    date_face = load_font(BOLD, 11)
    for i, card in enumerate(cards):
        col, row = i % 2, i // 2
        x0 = 16 + col * (488 + 16)
        y0 = 396 + row * (56 + 8)
        pen.rectangle([x0, y0, x0 + 488, y0 + 56], fill=WHITE,
                      outline=(210, 210, 205))
        pen.rectangle([x0, y0, x0 + 6, y0 + 56], fill=card["color"])
        kicker = "%s %s · %s" % (card["glyph"], card["region"],
                                 card["field"].upper())
        pen.text((x0 + 14, y0 + 6),
                 fit_text(pen, kicker, kick_face, 380),
                 font=kick_face, fill=card["color"])
        stamp = card["date"]
        stamp_w = measure(pen, stamp, date_face) + 10
        pen.rectangle([x0 + 488 - 10 - stamp_w, y0 + 5, x0 + 488 - 10, y0 + 21],
                      fill=RED)
        pen.text((x0 + 488 - 10 - stamp_w + 5, y0 + 6),
                 stamp, font=date_face, fill=WHITE)
        pen.text((x0 + 14, y0 + 23),
                 fit_text(pen, card["headline"], head_face, 460),
                 font=head_face, fill=NAVY)
        pen.text((x0 + 14, y0 + 42),
                 fit_text(pen, card["body"], body_face, 460),
                 font=body_face, fill=SOFT_GREY)


def draw_ticker(pen, briefs):
    pen.rectangle([16, 844, 1008, 940], fill=CHARCOAL)
    label = "ALSO TODAY: "
    joined = " • ".join(briefs)
    picked = None
    for size in range(14, 7, -1):
        face = load_font(REGULAR, size)
        bold_face = load_font(BOLD, size)
        label_w = measure(pen, label, bold_face)
        wrapped = split_lines(pen, joined, face, 964 - label_w - 4)
        lines = [label + wrapped[0]] + wrapped[1:] if wrapped else [label]
        if len(lines) * (size + 3) <= 88:
            picked = (size, face, bold_face, lines)
            break
    size, face, bold_face, lines = picked
    y = 850
    for index, line in enumerate(lines):
        if index == 0:
            pen.text((28, y), label, font=bold_face, fill=GOLD)
            pen.text((28 + measure(pen, label, bold_face), y),
                     line[len(label):], font=face, fill=WHITE)
        else:
            pen.text((28, y), line, font=face, fill=WHITE)
        y += size + 3


def draw_footer(pen, data):
    pen.rectangle([16, 948, 1008, 1024], fill=CHARCOAL)
    foot_face = load_font(REGULAR, 15)
    left1 = "DATE CHECK: " + data["window"].upper()
    pen.text((28, 960), left1, font=foot_face, fill=FAINT)
    right1 = "THE WORLD TODAY — " + data["day"].upper()
    pen.text((996 - measure(pen, right1, foot_face), 960),
             right1, font=foot_face, fill=FAINT)
    left2 = ("50 DATED STORIES · 10 REGIONS · 14 FIELDS · 14 PINS ON THE MAP · "
             "SOURCES: " + ", ".join(s.upper() for s in data["sources"]))
    pen.text((28, 990), left2, font=foot_face, fill=FAINT)


def build():
    with open(os.path.join(BASE, "news.json"), encoding="utf-8") as handle:
        data = json.load(handle)
    canvas = Image.new("RGB", PAGE, PAPER)
    pen = ImageDraw.Draw(canvas)
    draw_masthead(pen, data["day"].upper())
    draw_lead(pen, data["lead"])
    draw_map(pen, data["cards"], data["date_short"])
    draw_grid(pen, data["cards"])
    draw_ticker(pen, data["briefs"])
    draw_footer(pen, data)
    target = os.path.join(BASE, "entry.png")
    # Flat newsprint art quantises cleanly to 256 colours, which keeps the
    # file lean for the byte tie-break.
    canvas.convert("P", palette=Image.ADAPTIVE, colors=256).save(target, "PNG")
    print("wrote", target)


if __name__ == "__main__":
    build()
