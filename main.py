#!/usr/bin/env python3
"""news-image-20261203: one-page newspaper poster of Thursday 3 December 2026.

Draws a 1024x1024 PNG with the Python standard library only: a hand-drawn
5x7 bitmap font, flat pictograms, a layout engine with an internal fit-check,
and a from-scratch PNG encoder (zlib, no timestamps), so two runs are
byte-identical. Writes entry.png to $MAKEFUN_OUTPUT_DIR (default ./out).

33 verified stories, all first reported 3 December 2026 (in some time zone):
3 leads, 11 medium cards, 19 briefs, plus a six-figure numbers band drawn
only from those stories. Headlines are paraphrased in our own words.
Sources: Reuters, AP, BBC, AFP, CNN, Copernicus, The Hindu, Al Jazeera.
"""

import hashlib
import os
import struct
import sys
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- font: 5x7
# Each glyph is 7 rows of 5 cells. Written by hand in this file; the poster
# renders everything in capitals, so only capitals, digits and punctuation
# are defined. Unknown characters fall back to a blank glyph.
FONT = {
    "A": ("..#..", ".#.#.", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "%": ("##...", "##...", "..#..", "..#..", "..#..", "...##", "...##"),
    "$": ("..#..", ".####", "#.#.#", ".###.", "..#.#", "####.", "..#.."),
    "&": (".###.", "#...#", "#.#.#", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "*": (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "\u00b0": (".###.", "#...#", ".###.", ".....", ".....", ".....", "....."),
    "\u2022": (".....", ".....", ".###.", ".###.", ".###.", ".....", "....."),
}
BLANK = (".....", ".....", ".....", ".....", ".....", ".....", ".....")


def char_advance(scale):
    """Pixel width of one character cell at this scale (glyph + spacing)."""
    return 5 * scale + max(1, scale // 2)


def text_width(text, scale):
    return len(text) * char_advance(scale) - max(1, scale // 2)


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def _set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = color

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i:i + 3] = color

    def hline(self, x, y, w, color, thick=1):
        self.fill_rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.fill_rect(x, y, thick, h, color)

    def rect(self, x, y, w, h, color, thick=1):
        self.hline(x, y, w, color, thick)
        self.hline(x, y + h - thick, w, color, thick)
        self.vline(x, y, h, color, thick)
        self.vline(x + w - thick, y, h, color, thick)

    def disc(self, cx, cy, r, color):
        # Filled circle, scanline by scanline; deterministic integer math.
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def ring(self, cx, cy, r, color, thick=1):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            inner = int(max(0, (r - thick) * (r - thick) - dy * dy) ** 0.5) \
                if abs(dy) < r - thick + 1 else 0
            self.fill_rect(cx - dx, cy + dy, dx - inner, 1, color)
            self.fill_rect(cx + inner + 1, cy + dy, dx - inner, 1, color)

    def glyph(self, x, y, ch, scale, color):
        rows = FONT.get(ch, BLANK)
        for r, row in enumerate(rows):
            for c, cell in enumerate(row):
                if cell == "#":
                    self.fill_rect(x + c * scale, y + r * scale,
                                   scale, scale, color)

    def text(self, x, y, s, scale, color):
        """Draw one line, upper-cased; returns pixel width drawn."""
        s = s.upper()
        cx = x
        for ch in s:
            self.glyph(cx, y, ch, scale, color)
            cx += char_advance(scale)
        return cx - x - max(1, scale // 2)

    def text_center(self, x, y, w, s, scale, color):
        tw = text_width(s.upper(), scale)
        self.text(x + (w - tw) // 2, y, s, scale, color)


def wrap_text(s, scale, max_w):
    """Greedy word wrap; returns a list of lines (upper-cased)."""
    s = s.upper()
    adv = char_advance(scale)
    max_chars = max(1, (max_w + max(1, scale // 2)) // adv)
    lines = []
    for para in s.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for word in words[1:]:
            if len(cur) + 1 + len(word) <= max_chars:
                cur += " " + word
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def draw_lines(canvas, x, y, lines, scale, color, leading=None):
    if leading is None:
        leading = 7 * scale + 1
    for i, line in enumerate(lines):
        canvas.text(x, y + i * leading, line, scale, color)
    return y + len(lines) * leading


# ---------------------------------------------------------------------- PNG
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(w, h, rgb):
    raw = bytearray()
    stride = w * 3
    for yy in range(h):
        raw.append(0)
        raw += rgb[yy * stride:(yy + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _chunk(b"IEND", b""))


# ------------------------------------------------------------------ palette
PAPER = bytes((247, 242, 227))
INK = bytes((20, 20, 20))
INK_SOFT = bytes((70, 70, 70))
RED = bytes((178, 39, 30))
BLUE = bytes((21, 101, 192))
PURPLE = bytes((106, 27, 154))
OCHRE = bytes((178, 106, 0))
GREEN = bytes((46, 125, 50))
AFRICA_RED = bytes((198, 40, 40))
TEAL = bytes((0, 131, 143))
ORANGE = bytes((239, 108, 0))
CARD_BG = bytes((255, 253, 246))
BAND_BG = bytes((20, 20, 20))
BAND_NUM = bytes((247, 242, 227))
BAND_LBL = bytes((200, 190, 160))

# -------------------------------------------------------------------- icons
# Flat two-tone pictograms for the three lead cards, drawn with the same
# canvas primitives as the rest of the poster.

def icon_train(c, x, y, w, h, color):
    # Armoured train on a rail: body, roof, windows, wheels.
    c.fill_rect(x + 2, y + 8, w - 4, h - 20, color)
    c.fill_rect(x + 8, y + 2, w - 16, 8, color)
    c.fill_rect(x, y + h - 8, w, 3, color)
    for wx in (x + 10, x + w // 2 - 6, x + w - 22):
        c.fill_rect(wx, y + 14, 12, 10, PAPER)
    c.disc(x + 12, y + h - 12, 5, INK)
    c.disc(x + w - 12, y + h - 12, 5, INK)
    c.disc(x + 12, y + h - 12, 2, PAPER)
    c.disc(x + w - 12, y + h - 12, 2, PAPER)


def icon_parliament(c, x, y, w, h, color):
    # Parliament house: stepped pediment, columns, base.
    c.fill_rect(x + w // 2 - 4, y + 2, 8, 6, color)
    c.fill_rect(x + 8, y + 8, w - 16, 6, color)
    c.fill_rect(x + 2, y + 14, w - 4, 5, color)
    for i in range(4):
        cx = x + 8 + i * ((w - 16) // 4)
        c.fill_rect(cx, y + 19, 6, h - 28, color)
    c.fill_rect(x + 2, y + h - 9, w - 4, 6, color)
    c.fill_rect(x, y + h - 3, w, 3, color)


def icon_thermometer(c, x, y, w, h, color):
    # Thermometer: tube, bulb, mercury, tick marks.
    cx = x + w // 2
    c.fill_rect(cx - 6, y + 2, 12, h - 16, color)
    c.disc(cx, y + h - 12, 10, color)
    c.fill_rect(cx - 3, y + 8, 6, h - 22, RED)
    c.disc(cx, y + h - 12, 6, RED)
    for ty in (y + 10, y + 18, y + 26):
        c.fill_rect(cx + 8, ty, 8, 2, color)


# --------------------------------------------------------------------- data
# Every story was verified against two independent sources and first
# reported 3 December 2026 in some time zone (Dec 2 evening in the US
# is Dec 3 in Asia). Headlines are paraphrased in our own words.
#
# Leads: (icon, region, headline, deck)
LEADS = [
    ("train", "EAST ASIA",
     "KIM LEAVES BEIJING",
     "After tea with Xi, Kim tours Tianjin as his first state visit in 44 "
     "years winds down. He is due home Thursday."),
    ("parliament", "SOUTH ASIA",
     "INDIA VOTE TODAY",
     "Rajya Sabha debated delimitation and the women's quota past 2 a.m. "
     "The 363-166 win now needs 163 votes to pass."),
    ("thermometer", "CLIMATE",
     "NOVEMBER PASSES 2C",
     "Copernicus: November averaged 2.05\u00b0C above pre-industrial times, "
     "the first month ever past 2C and the hottest by 0.27\u00b0C."),
]

# Medium cards: (region, colour, headline, deck)
MEDIUM = [
    ("UK", BLUE, "BBC ORDERS REVIEW OF ITS ISRAEL-GAZA COVERAGE",
     "Sir Jonathan Stephens to chair a year-long review."),
    ("US", TEAL, "CALIFORNIA SUES KALSHI OVER SPORTS BETTING",
     "State calls it an illegal sportsbook; seeks fines."),
    ("US", TEAL, "TRUMP: APPROVE $1.5TN MILITARY BUDGET",
     "President says the request 'cannot be cut'."),
    ("MIDEAST", OCHRE, "ASSAD AIDE SENT TO FRANCE OVER SARIN ATTACKS",
     "Bassam Hassan flown to Paris over sarin attacks."),
    ("E ASIA", BLUE, "JAPAN SERVICES GROWTH SLOWS TO 6-MONTH LOW",
     "PMI eases to 50.9; confidence at Covid low."),
    ("UK", BLUE, "UK ELECTRIC CARS HIT RECORD 34.3% OF SALES",
     "55,104 battery cars registered in November."),
    ("UK", BLUE, "WEGOVY BACKED FOR SERIOUS LIVER DISEASE",
     "UK watchdog backs the weekly jab for fatty liver."),
    ("MARKETS", GREEN, "DOLLAR HITS 21-MONTH HIGH; YEN AT 161.47",
     "Traders bet on US growth and rate rises."),
    ("AFRICA", AFRICA_RED, "41 ELEPHANTS DIE OF THIRST IN BOTSWANA",
     "Broken pumps blamed in the Kalahari reserve."),
    ("TECH", PURPLE, "OPENAI MODELS COMING TO GROK BUILD",
     "SpaceX deal brings the models to the coding tool."),
    ("TECH", PURPLE, "TESLA SCRAPS AI4.5 CHIP OVER MEMORY LIMITS",
     "The Information reports memory bandwidth problems."),
]

# Briefs: one or two lines each at scale 2.
BRIEFS = [
    "Germany plans 6.7bn-euro space defence package",
    "Nvidia chief Huang grilled on Capitol Hill",
    "Israel razes six settler outposts in West Bank",
    "Russia summons Albanian, Libyan envoys",
    "Nobel Peace Prize chief denied a new term",
    "Trump clears Syria for US military aid",
    "Epstein estate $35m settlement approved",
    "UAE quits Sudan peace group as talks falter",
    "Rubio warns of spillover with 'unimaginable' risks",
    "Haiti reopens main hospital after gunfire",
    "Trump pardons boxer Joe Louis over tax offences",
    "Senegal asks TikTok to pull migrant-boat videos",
    "Hezbollah supporters rally in Beirut again",
    "Arsenal draw 1-1 at Brentford; lead cut to four",
    "Japan, US finance chiefs to meet online today",
    "AI cyberattacks stir debate over who pays",
    "British runner critical after Colombia crash",
    "Saudi coalition says it hit a missile pad in Yemen",
    "LA warns of life-threatening flash floods",
]

# Numbers band: (big figure, label) - every figure comes from the stories.
NUMBERS = [
    ("2.05\u00b0C", "NOV WARMING"),
    ("363-166", "LOK SABHA"),
    ("50.9", "JAPAN PMI"),
    ("34.3%", "UK EV SHARE"),
    ("$1.5TN", "DEFENCE ASK"),
    ("41", "ELEPHANTS"),
]

TOTAL_STORIES = len(LEADS) + len(MEDIUM) + len(BRIEFS)
assert TOTAL_STORIES == 33, TOTAL_STORIES

# ------------------------------------------------------------------- layout
MARGIN = 16
COL_W = 322
COL_X = (16, 350, 684)

LEAD_COLORS = {"EAST ASIA": BLUE, "SOUTH ASIA": PURPLE, "CLIMATE": RED}
LEAD_ICONS = {"train": icon_train, "parliament": icon_parliament,
              "thermometer": icon_thermometer}


def _fit_lines(s, scale, max_w, max_lines, what):
    lines = wrap_text(s, scale, max_w)
    if len(lines) > max_lines:
        raise SystemExit("FIT FAIL %s: %d lines > %d: %r"
                         % (what, len(lines), max_lines, s))
    return lines


def render():
    c = Canvas(W, H, PAPER)

    # ---- masthead
    c.text_center(0, 14, W, "THE WORLD IN ONE PAGE", 4, INK)
    c.text_center(0, 50, W, "THURSDAY, DECEMBER 3, 2026", 6, INK)
    c.text_center(0, 98, W,
                  "33 VERIFIED STORIES - 7 REGIONS - "
                  "ALL FIRST REPORTED 3 DECEMBER 2026", 2, INK_SOFT)
    c.hline(MARGIN, 118, W - 2 * MARGIN, INK, 3)
    c.hline(MARGIN, 123, W - 2 * MARGIN, INK, 1)

    # ---- numbers band (figures drawn only from the stories)
    c.fill_rect(MARGIN, 130, W - 2 * MARGIN, 46, BAND_BG)
    for i, (num, lbl) in enumerate(NUMBERS):
        x = MARGIN + i * 166
        c.text_center(x, 134, 162, num, 3, BAND_NUM)
        c.text_center(x, 159, 162, lbl, 2, BAND_LBL)

    # ---- leads: 3 columns
    for col, (icon, region, head, deck) in enumerate(LEADS):
        x = COL_X[col]
        y = 180
        c.rect(x, y, COL_W, 212, INK, 2)
        LEAD_ICONS[icon](c, x + 12, y + 10, 64, 46, INK)
        c.text(x + 86, y + 22, region, 2, LEAD_COLORS[region])
        lines = _fit_lines(head, 3, 302, 2, "lead headline")
        draw_lines(c, x + 10, y + 66, lines, 3, INK)
        lines = _fit_lines(deck, 2, 302, 5, "lead deck")
        draw_lines(c, x + 10, y + 116, lines, 2, INK_SOFT)

    # ---- medium cards: 3 columns x 4 rows (11 cards + region key)
    for idx, (region, color, head, deck) in enumerate(MEDIUM):
        col = idx % 3
        row = idx // 3
        x = COL_X[col]
        y = 400 + row * 80
        c.fill_rect(x, y, COL_W, 72, CARD_BG)
        c.rect(x, y, COL_W, 72, INK, 1)
        c.fill_rect(x, y, 6, 72, color)
        lines = _fit_lines(head, 2, 300, 2, "medium headline")
        draw_lines(c, x + 14, y + 8, lines, 2, INK)
        lines = _fit_lines(deck, 2, 300, 2, "medium deck")
        draw_lines(c, x + 14, y + 40, lines, 2, INK_SOFT)
    # 12th cell: region key
    x, y = COL_X[2], 400 + 3 * 80
    c.fill_rect(x, y, COL_W, 72, CARD_BG)
    c.rect(x, y, COL_W, 72, INK, 1)
    key_lines = ["7 REGIONS: E ASIA, S ASIA,",
                 "MIDEAST, EUROPE, AFRICA,",
                 "N AMERICA, CARIBBEAN",
                 "33 STORIES, ALL VERIFIED"]
    draw_lines(c, x + 14, y + 6, key_lines, 2, INK)

    # ---- briefs: 3 columns x 7 rows, bullet + up to 2 lines
    for idx, brief in enumerate(BRIEFS):
        col = idx % 3
        row = idx // 3
        x = COL_X[col]
        y = 722 + row * 34
        lines = _fit_lines("\u2022 " + brief, 2, COL_W, 2, "brief")
        draw_lines(c, x, y, lines, 2, INK)

    # ---- footer
    c.hline(MARGIN, 968, W - 2 * MARGIN, INK, 2)
    c.text_center(0, 978, W,
                  "SOURCES: REUTERS, AP, BBC, AFP, CNN, COPERNICUS, THE HINDU",
                  2, INK_SOFT)
    c.text_center(0, 996, W,
                  "HEADLINES PARAPHRASED IN OUR OWN WORDS - "
                  "THE WORLD IN ONE PAGE", 2, INK_SOFT)

    return encode_png(W, H, c.px)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "./out")
    os.makedirs(out_dir, exist_ok=True)
    data = render()
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s %d bytes sha256=%s"
          % (path, len(data), hashlib.sha256(data).hexdigest()))


if __name__ == "__main__":
    main()
