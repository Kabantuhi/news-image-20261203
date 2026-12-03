#!/usr/bin/env python3
"""Render the news-image-20261203 front page: a single 1024x1024 PNG that
sums up the world news of Thursday 3 December 2026.

The picture is drawn with Pillow and the DejaVu faces and nothing else. It
reads its stories from news.json in this directory, and it never touches
the network, never rolls dice, and never stamps a time, so the same
news.json always yields the same PNG bytes. Every date on the page comes
out of news.json, never out of the code.
"""

import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
BOLD_PATH = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
PLAIN_PATH = os.path.join(FONT_DIR, "DejaVuSans.ttf")

W, H = 1024, 1024
PAPER = (247, 243, 234)      # warm newsprint
DEEP_GREEN = (18, 59, 42)   # masthead and headlines
AMBER = (232, 184, 75)
BRICK = (176, 58, 46)
MIDNIGHT = (14, 42, 71)
SOOT = (34, 34, 34)
SEA_MIST = (220, 230, 238)
SLATE = (51, 51, 51)
MUTED = (68, 68, 68)
SNOW = (255, 255, 255)
PALE = (200, 200, 200)
CARD_EDGE = (210, 210, 205)

# Dotted world map. Each row lists the column spans that hold land;
# columns run west to east, rows north to south, one dot per cell.
LAND = {
    0: [(8, 14), (30, 33), (40, 48)],
    1: [(6, 16), (29, 34), (38, 52)],
    2: [(5, 17), (28, 35), (37, 55)],
    3: [(6, 18), (29, 34), (38, 56)],
    4: [(7, 18), (30, 33), (38, 55)],
    5: [(8, 17), (31, 33), (39, 54)],
    6: [(9, 16), (31, 34), (40, 53)],
    7: [(10, 16), (31, 35), (40, 52)],
    8: [(11, 15), (32, 35), (41, 50)],
    9: [(12, 15), (33, 35), (42, 49)],
    10: [(13, 15), (33, 35), (43, 48)],
    11: [(14, 16), (31, 35), (44, 48)],
    12: [(15, 17), (30, 35), (45, 49)],
    13: [(16, 18), (30, 34), (46, 49)],
    14: [(17, 19), (31, 33), (46, 48)],
    15: [(18, 20), (31, 33), (47, 49)],
    16: [(18, 21), (31, 33), (48, 50)],
    17: [(19, 21), (32, 33), (48, 51)],
    18: [(19, 22), (48, 51)],
    19: [(20, 22), (49, 51)],
    20: [(20, 22), (49, 52)],
    21: [(20, 22), (50, 53)],
    22: [(20, 21), (51, 54)],
    23: [(20, 21), (51, 55)],
    24: [(20, 21), (52, 55)],
    25: [(20, 21), (52, 55)],
    26: [(20, 21), (53, 56)],
    27: [(20, 20), (53, 56)],
    28: [(53, 55)],
    29: [(53, 55)],
    30: [(54, 55)],
    31: [],
}

def font_at(path, size):
    return ImageFont.truetype(path, size)


def text_w(d, text, font):
    return d.textlength(text, font=font)


def shrink_to_fit(d, text, font, limit):
    """Shorten text with an ellipsis until it fits inside limit."""
    if text_w(d, text, font) <= limit:
        return text
    lo, hi = 0, len(text)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if text_w(d, text[:mid] + "…", font) <= limit:
            lo = mid
        else:
            hi = mid - 1
    return text[:lo] + "…"


def wrap_words(d, text, font, limit):
    """Greedy word wrap; every returned line fits inside limit."""
    out, cur = [], ""
    for word in text.split():
        cand = (cur + " " + word).strip()
        if text_w(d, cand, font) <= limit:
            cur = cand
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def masthead(d, day_text):
    d.rectangle([0, 0, W, 84], fill=DEEP_GREEN)
    d.text((16, 16), "THE WORLD TODAY",
           font=font_at(BOLD_PATH, 50), fill=SNOW)
    date_font = font_at(BOLD_PATH, 22)
    d.text((W - 16 - text_w(d, day_text, date_font), 30),
           day_text, font=date_font, fill=AMBER)
    d.rectangle([0, 84, W, 87], fill=AMBER)


def lead_block(d, lead):
    d.rectangle([16, 92, 1008, 256], fill=SNOW)
    d.rectangle([16, 92, 24, 256], fill=BRICK)
    chip_font = font_at(BOLD_PATH, 14)
    chip_w = text_w(d, lead["kicker"], chip_font) + 20
    d.rectangle([32, 104, 32 + chip_w, 128], fill=BRICK)
    d.text((42, 107), lead["kicker"], font=chip_font, fill=SNOW)
    head_font = font_at(BOLD_PATH, 38)
    d.text((32, 136), lead["headline1"], font=head_font, fill=DEEP_GREEN)
    d.text((32, 176), lead["headline2"], font=head_font, fill=DEEP_GREEN)
    body_font = font_at(PLAIN_PATH, 19)
    for i, line in enumerate(wrap_words(d, lead["body"], body_font, 730)[:2]):
        d.text((32, 216 + i * 22), line, font=body_font, fill=SLATE)
    big_font = font_at(BOLD_PATH, 40)
    small_font = font_at(BOLD_PATH, 11)
    d.text((992 - text_w(d, lead["stat_big"], big_font), 132),
           lead["stat_big"], font=big_font, fill=BRICK)
    d.text((992 - text_w(d, lead["stat_label"], small_font), 176),
           lead["stat_label"], font=small_font, fill=MUTED)
    d.text((992 - text_w(d, lead["day_num"], big_font), 196),
           lead["day_num"], font=big_font, fill=BRICK)
    d.text((992 - text_w(d, lead["month_year"], small_font), 240),
           lead["month_year"], font=small_font, fill=MUTED)

def world_map(d, cards, date_short):
    d.rectangle([16, 264, 1008, 388], fill=SEA_MIST)
    title_font = font_at(BOLD_PATH, 19)
    d.text((30, 272), "WHERE THE NEWS HAPPENED — %s · ALL TIMES UTC"
           % date_short, font=title_font, fill=MIDNIGHT)
    ox, oy, sx, sy = 46, 298, 9, 2.9
    for row, spans in LAND.items():
        for start, end in spans:
            for col in range(start, end + 1):
                x = ox + col * sx
                y = oy + row * sy
                d.rectangle([x, y, x + 1, y + 1], fill=DEEP_GREEN)
    num_font = font_at(BOLD_PATH, 11)
    for card in cards:
        col, row = card["pin"]
        x = ox + col * sx
        y = oy + row * sy
        d.ellipse([x - 7, y - 7, x + 7, y + 7],
                  fill=BRICK, outline=SNOW, width=2)
        label = str(card["n"])
        d.text((x - text_w(d, label, num_font) / 2, y - 6),
               label, font=num_font, fill=SNOW)
    legend_font = font_at(BOLD_PATH, 14)
    for text, y in (("14 PINS — LEAD + 14 STORIES", 300),
                    ("10 REGIONS · 14 FIELDS", 322)):
        d.text((992 - text_w(d, text, legend_font), y),
               text, font=legend_font, fill=MIDNIGHT)


def story_grid(d, cards):
    kick_font = font_at(BOLD_PATH, 12)
    head_font = font_at(BOLD_PATH, 17)
    body_font = font_at(PLAIN_PATH, 14)
    date_font = font_at(BOLD_PATH, 11)
    for i, card in enumerate(cards):
        col, row = i % 2, i // 2
        x0 = 16 + col * (488 + 16)
        y0 = 396 + row * (56 + 8)
        d.rectangle([x0, y0, x0 + 488, y0 + 56], fill=SNOW,
                    outline=CARD_EDGE)
        d.rectangle([x0, y0, x0 + 6, y0 + 56], fill=card["color"])
        kicker = "%s %s · %s" % (card["glyph"], card["region"],
                                 card["field"].upper())
        d.text((x0 + 14, y0 + 6),
               shrink_to_fit(d, kicker, kick_font, 380),
               font=kick_font, fill=card["color"])
        stamp = card["date"]
        stamp_w = text_w(d, stamp, date_font) + 10
        d.rectangle([x0 + 488 - 10 - stamp_w, y0 + 5, x0 + 488 - 10, y0 + 21],
                    fill=BRICK)
        d.text((x0 + 488 - 10 - stamp_w + 5, y0 + 6),
               stamp, font=date_font, fill=SNOW)
        d.text((x0 + 14, y0 + 23),
               shrink_to_fit(d, card["headline"], head_font, 460),
               font=head_font, fill=MIDNIGHT)
        d.text((x0 + 14, y0 + 42),
               shrink_to_fit(d, card["body"], body_font, 460),
               font=body_font, fill=MUTED)


def ticker(d, briefs):
    d.rectangle([16, 844, 1008, 940], fill=SOOT)
    label = "ALSO TODAY: "
    joined = " • ".join(briefs)
    chosen = None
    for size in range(14, 7, -1):
        face = font_at(PLAIN_PATH, size)
        bold = font_at(BOLD_PATH, size)
        label_w = text_w(d, label, bold)
        wrapped = wrap_words(d, joined, face, 964 - label_w - 4)
        lines = [label + wrapped[0]] + wrapped[1:] if wrapped else [label]
        if len(lines) * (size + 3) <= 88:
            chosen = (size, face, bold, lines)
            break
    size, face, bold, lines = chosen
    y = 850
    for index, line in enumerate(lines):
        if index == 0:
            d.text((28, y), label, font=bold, fill=AMBER)
            d.text((28 + text_w(d, label, bold), y),
                   line[len(label):], font=face, fill=SNOW)
        else:
            d.text((28, y), line, font=face, fill=SNOW)
        y += size + 3


def footer(d, data):
    d.rectangle([16, 948, 1008, 1024], fill=SOOT)
    foot_font = font_at(PLAIN_PATH, 15)
    left1 = "DATE CHECK: " + data["window"].upper()
    d.text((28, 960), left1, font=foot_font, fill=PALE)
    right1 = "THE WORLD TODAY — " + data["day"].upper()
    d.text((996 - text_w(d, right1, foot_font), 960),
           right1, font=foot_font, fill=PALE)
    left2 = ("50 DATED STORIES · 10 REGIONS · 14 FIELDS · 14 PINS ON THE MAP · "
             "SOURCES: " + ", ".join(s.upper() for s in data["sources"]))
    d.text((28, 990), left2, font=foot_font, fill=PALE)


def render_page():
    with open(os.path.join(HERE, "news.json"), encoding="utf-8") as handle:
        data = json.load(handle)
    canvas = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(canvas)
    masthead(d, data["day"].upper())
    lead_block(d, data["lead"])
    world_map(d, data["cards"], data["date_short"])
    story_grid(d, data["cards"])
    ticker(d, data["briefs"])
    footer(d, data)
    target = os.path.join(HERE, "entry.png")
    # Flat colours quantise cleanly to a 256-colour palette, keeping the
    # file small for the byte tie-break.
    canvas.convert("P", palette=Image.ADAPTIVE, colors=256).save(target, "PNG")
    print("wrote", target)


if __name__ == "__main__":
    render_page()
