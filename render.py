#!/usr/bin/env python3
"""Render the 3 December 2026 world-news front page (news-image-20261203).

Reads news.json in this directory and paints a 1024x1024 palette PNG:
a masthead, one lead story, a dotted world map with fourteen numbered
pins, fourteen story cards, a UTC timeline, thirty-five wire briefs and
a footer stating the date window. Deterministic: identical input bytes
always produce identical output bytes.
"""

import json
import os

from PIL import Image, ImageDraw, ImageFont

PAGE_W, PAGE_H = 1024, 1024
MARGIN = 36
CONTENT_RIGHT = PAGE_W - MARGIN
CONTENT_W = PAGE_W - 2 * MARGIN

PAPER = (247, 243, 232)
INK = (28, 28, 28)
MUTED = (118, 116, 110)
RED = (184, 28, 28)
MAP_BG = (233, 239, 244)
DOT = (110, 132, 155)
RULE = (212, 206, 192)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF = "DejaVuSerif-Bold.ttf"
SANS = "DejaVuSans.ttf"
SANS_BOLD = "DejaVuSans-Bold.ttf"

_FONT_CACHE = {}


def get_font(name, size):
    key = (name, size)
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    return _FONT_CACHE[key]


def text_width(draw, text, font):
    return draw.textlength(text, font=font)


def shrink_font(draw, text, name, size, max_w, floor=7):
    font = get_font(name, size)
    while size > floor and text_width(draw, text, font) > max_w:
        size -= 1
        font = get_font(name, size)
    return font


def wrap_lines(draw, text, font, max_w, limit=2):
    """Greedy word wrap, capped at `limit` lines; overflow ends with …"""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if text_width(draw, trial, font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if len(lines) <= limit:
        return lines
    head = lines[:limit - 1]
    rest = " ".join(lines[limit - 1:])
    last = ""
    for word in rest.split():
        trial = (last + " " + word).strip()
        if text_width(draw, trial + " …", font) <= max_w:
            last = trial
        else:
            break
    return head + [last + " …"]


def hex_to_rgb(spec):
    spec = spec.lstrip("#")
    return (int(spec[0:2], 16), int(spec[2:4], 16), int(spec[4:6], 16))


# Dotted world map: 64 columns x 24 rows, one span list per row.
# Row 0 is the far north, row 23 the far south. Spans are inclusive
# column ranges. Every numbered pin in news.json sits on a dot.
LAND_SPANS = [
    [(8, 14), (34, 56)],
    [(4, 17), (21, 24), (32, 60)],
    [(3, 18), (21, 25), (30, 61)],
    [(3, 16), (29, 35), (37, 62)],
    [(3, 17), (28, 29), (30, 37), (39, 62)],
    [(3, 16), (30, 37), (39, 61)],
    [(4, 16), (30, 36), (38, 43), (44, 60)],
    [(5, 16), (30, 39), (40, 44), (46, 49), (51, 55)],
    [(5, 16), (29, 40), (46, 50), (52, 56)],
    [(6, 16), (29, 40), (47, 50), (52, 57)],
    [(9, 14), (17, 20), (29, 40), (47, 49), (53, 57)],
    [(10, 13), (15, 21), (29, 39), (53, 59)],
    [(16, 22), (29, 39), (40, 44), (46, 50), (55, 59)],
    [(9, 12), (16, 22), (30, 38), (55, 58)],
    [(17, 22), (30, 37)],
    [(17, 21), (30, 36)],
    [(17, 21), (30, 36)],
    [(18, 20), (31, 38)],
    [(18, 20), (31, 34)],
    [(18, 20), (32, 34), (56, 58)],
    [(18, 19), (52, 60)],
    [(51, 60)],
    [(52, 60)],
    [(52, 60)],
]


def draw_masthead(draw, data):
    title = "THE WORLD TODAY"
    font = get_font(SERIF, 34)
    width = text_width(draw, title, font)
    draw.text(((PAGE_W - width) / 2, 26), title, font=font, fill=INK)
    draw.line([(MARGIN, 68), (CONTENT_RIGHT, 68)], fill=RED, width=2)
    small = get_font(SANS_BOLD, 11)
    draw.text((MARGIN, 76), data["day"].upper(), font=small, fill=INK)
    right = "50 STORIES · 10 REGIONS · 14 FIELDS"
    rw = text_width(draw, right, small)
    draw.text((CONTENT_RIGHT - rw, 76), right, font=small, fill=MUTED)


def draw_lead(draw, data):
    lead = data["lead"]
    kicker = get_font(SANS_BOLD, 11)
    draw.text((MARGIN, 96), lead["kicker"], font=kicker, fill=RED)
    head = get_font(SERIF, 29)
    draw.text((MARGIN, 114), lead["headline1"], font=head, fill=INK)
    draw.text((MARGIN, 148), lead["headline2"], font=head, fill=INK)
    body_font = get_font(SANS, 13)
    body_lines = wrap_lines(draw, lead["body"], body_font, 724, limit=2)
    by = 188
    for line in body_lines:
        draw.text((MARGIN, by), line, font=body_font, fill=INK)
        by += 18
    caption = get_font(SANS, 10)
    draw.text((MARGIN, 230),
              "Closest approach 20:14 UTC, about 2,000 miles west of Africa; Jupiter orbit in 2030.",
              font=caption, fill=MUTED)
    draw.rectangle([780, 96, 988, 248], outline=INK, width=1)
    big = get_font(SERIF, 44)
    stat = lead["stat_big"]
    sw = text_width(draw, stat, big)
    draw.text((884 - sw / 2, 106), stat, font=big, fill=INK)
    label = get_font(SANS_BOLD, 11)
    lab = lead["stat_label"]
    lw = text_width(draw, lab, label)
    draw.text((884 - lw / 2, 160), lab, font=label, fill=INK)
    draw.line([(800, 188), (968, 188)], fill=RULE, width=1)
    date_font = get_font(SANS_BOLD, 11)
    date = lead["date"] + " 2026"
    dw = text_width(draw, date, date_font)
    draw.text((884 - dw / 2, 198), date, font=date_font, fill=RED)
    small = get_font(SANS, 9)
    sub = "GRAVITY ASSIST"
    uw = text_width(draw, sub, small)
    draw.text((884 - uw / 2, 220), sub, font=small, fill=MUTED)


MAP_X0, MAP_Y0 = 48, 282
MAP_COLS, MAP_ROWS = 64, 24
MAP_CELL_W = (976 - 48) / MAP_COLS
MAP_CELL_H = (406 - 282) / MAP_ROWS


def pin_xy(col, row):
    row = max(0, min(MAP_ROWS - 1, row))
    return (MAP_X0 + (col + 0.5) * MAP_CELL_W,
            MAP_Y0 + (row + 0.5) * MAP_CELL_H)


def draw_map(draw, data):
    draw.rectangle([MARGIN, 256, CONTENT_RIGHT, 424], fill=MAP_BG)
    title = get_font(SANS_BOLD, 11)
    draw.text((48, 262), "THE WORLD IN ONE MAP — 14 STORIES PINNED",
              font=title, fill=INK)
    for row, spans in enumerate(LAND_SPANS):
        cy = MAP_Y0 + (row + 0.5) * MAP_CELL_H
        for lo, hi in spans:
            for col in range(lo, hi + 1):
                cx = MAP_X0 + (col + 0.5) * MAP_CELL_W
                draw.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=DOT)
    num_font = get_font(SANS_BOLD, 10)
    for card in data["cards"]:
        cx, cy = pin_xy(card["pin"][0], card["pin"][1])
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8],
                     fill=RED, outline=(255, 255, 255), width=1)
        label = str(card["n"])
        lw = text_width(draw, label, num_font)
        draw.text((cx - lw / 2, cy - 7), label, font=num_font,
                  fill=(255, 255, 255))
    draw.line([(48, 412), (976, 412)], fill=MUTED, width=1)
    tick_font = get_font(SANS, 8)
    for hour in (0, 6, 12, 18, 24):
        tx = 48 + hour / 24.0 * 928
        draw.line([(tx, 409), (tx, 415)], fill=MUTED, width=1)
        lab = "%02d:00" % hour
        lw = text_width(draw, lab, tick_font)
        lx = min(max(tx - lw / 2, 48), 976 - lw)
        draw.text((lx, 416), lab, font=tick_font, fill=MUTED)
    mx = 48 + (20 + 14 / 60.0) / 24.0 * 928
    draw.ellipse([mx - 3, 409, mx + 3, 415], fill=RED)
    draw.text((mx + 7, 408), "20:14 CLIPPER", font=tick_font, fill=RED)


def draw_cards(draw, data):
    head = get_font(SANS_BOLD, 12)
    draw.text((MARGIN, 434), "FOURTEEN STORIES THAT MOVED THE DAY",
              font=head, fill=INK)
    note = get_font(SANS, 9)
    right = "NUMBERED ON THE MAP ABOVE"
    rw = text_width(draw, right, note)
    draw.text((CONTENT_RIGHT - rw, 437), right, font=note, fill=MUTED)
    col_x = [MARGIN, 528]
    col_w = 460
    row_h = 50
    y0 = 456
    tag_font = get_font(SANS_BOLD, 9)
    head_font = get_font(SERIF, 12)
    body_font = get_font(SANS, 9)
    num_font = get_font(SANS_BOLD, 9)
    for idx, card in enumerate(data["cards"]):
        col = idx % 2
        row = idx // 2
        x = col_x[col]
        y = y0 + row * row_h
        accent = hex_to_rgb(card["color"])
        draw.ellipse([x, y + 2, x + 14, y + 16], fill=accent)
        nlab = str(card["n"])
        nw = text_width(draw, nlab, num_font)
        draw.text((x + 7 - nw / 2, y + 4), nlab, font=num_font,
                  fill=(255, 255, 255))
        tag = "%s · %s — %s · %s" % (card["region"], card["field"],
                                     card["date"], card["source"])
        draw.text((x + 20, y + 3), tag, font=tag_font, fill=accent)
        draw.text((x + 20, y + 15), card["headline"], font=head_font, fill=INK)
        lines = wrap_lines(draw, card["body"], body_font, col_w - 20, limit=2)
        by = y + 29
        for line in lines:
            draw.text((x + 20, by), line, font=body_font, fill=INK)
            by += 11


def draw_ticker(draw, data):
    head = get_font(SANS_BOLD, 11)
    draw.text((MARGIN, 816), "THE WIRE — 35 BRIEFS", font=head, fill=INK)
    note = get_font(SANS, 9)
    right = "2–3 DECEMBER 2026"
    rw = text_width(draw, right, note)
    draw.text((CONTENT_RIGHT - rw, 818), right, font=note, fill=MUTED)
    col_x = [MARGIN, 360, 684]
    col_w = 304
    y0 = 836
    for i, brief in enumerate(data["briefs"]):
        col = i // 12
        row = i % 12
        x = col_x[col]
        y = y0 + row * 10
        text = "•  " + brief
        font = shrink_font(draw, text, SANS, 8, col_w, floor=7)
        draw.text((x, y), text, font=font, fill=INK)


def draw_footer(draw, data):
    draw.line([(MARGIN, 968), (CONTENT_RIGHT, 968)], fill=RULE, width=1)
    line1 = data["window"].upper()
    f1 = get_font(SANS_BOLD, 11)
    w = text_width(draw, line1, f1)
    draw.text(((PAGE_W - w) / 2, 976), line1, font=f1, fill=INK)
    sources = "Sources: " + " · ".join(data["sources"])
    f2 = get_font(SANS, 9)
    w = text_width(draw, sources, f2)
    draw.text(((PAGE_W - w) / 2, 994), sources, font=f2, fill=MUTED)


def build_page(data):
    img = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    draw = ImageDraw.Draw(img)
    draw_masthead(draw, data)
    draw_lead(draw, data)
    draw_map(draw, data)
    draw_cards(draw, data)
    draw_ticker(draw, data)
    draw_footer(draw, data)
    return img.convert("P", palette=Image.ADAPTIVE, colors=256)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "news.json"), encoding="utf-8") as fh:
        data = json.load(fh)
    page = build_page(data)
    out = os.path.join(here, "entry.png")
    page.save(out, format="PNG", optimize=True)
    print("wrote %s (%d bytes)" % (out, os.path.getsize(out)))


if __name__ == "__main__":
    main()
