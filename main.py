#!/usr/bin/env python3
"""The World Today - 5 December 2026 in one image.

Entry for make.fun's "Sum up 5 December's world news in one image" bounty.
This program draws a one-page newspaper front page summing up the world
news of 5 December 2026 and writes it to /output/entry.png.

Standard library only: the glyph bitmaps in fontdata.py are blitted onto
an RGB canvas and the PNG is encoded with zlib. No network, no clock, no
randomness: two runs produce byte-identical output.
"""

import base64
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fontdata import FONTS

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (26, 26, 26)
ACCENT = (150, 32, 32)
GREY = (90, 90, 90)


class Canvas:
    """A flat RGB pixel buffer with rect, line and glyph blitting."""

    def __init__(self, w, h, colour):
        self.w, self.h = w, h
        self.px = bytearray(colour) * (w * h)

    def set_px(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(colour)

    def blend_px(self, x, y, colour, level):
        # level 0..3: how much of colour replaces what is already there
        if level == 0 or not (0 <= x < self.w and 0 <= y < self.h):
            return
        i = (y * self.w + x) * 3
        if level == 3:
            self.px[i:i + 3] = bytes(colour)
        else:
            for c in range(3):
                self.px[i + c] = (self.px[i + c] * (3 - level)
                                  + colour[c] * level) // 3

    def rect(self, x, y, w, h, colour):
        for yy in range(y, y + h):
            if 0 <= yy < self.h:
                start = max(x, 0)
                end = min(x + w, self.w)
                if start < end:
                    i = (yy * self.w + start) * 3
                    self.px[i:i + (end - start) * 3] = bytes(colour) * (end - start)

    def hline(self, x, y, w, colour, thickness=1):
        self.rect(x, y, w, thickness, colour)


# Decoded glyph cache: (font name, char) -> (advance, width, rows of levels)
_glyphs = {}


def glyph(font_name, ch):
    key = (font_name, ch)
    if key not in _glyphs:
        table = FONTS[font_name]
        adv, packed = table["chars"][ch]
        if not packed:
            _glyphs[key] = (adv, 0, None)
        else:
            raw = base64.b64decode(packed)
            stride = (adv * 2 + 7) // 8
            rows = []
            for yy in range(table["h"]):
                row = raw[yy * stride:(yy + 1) * stride]
                levels = []
                for xx in range(adv):
                    byte = row[xx // 4]
                    levels.append((byte >> (6 - (xx % 4) * 2)) & 3)
                rows.append(levels)
            _glyphs[key] = (adv, adv, rows)
    return _glyphs[key]


def measure(text, font_name):
    total = 0
    for ch in text:
        total += glyph(font_name, ch)[0]
    return total


def draw_text(cv, x, y, text, font_name, colour):
    cx = x
    for ch in text:
        adv, w, rows = glyph(font_name, ch)
        if rows is not None:
            for gy, row in enumerate(rows):
                for gx, level in enumerate(row):
                    if level:
                        cv.blend_px(cx + gx, y + gy, colour, level)
        cx += adv
    return cx


def draw_centered(cv, y, text, font_name, colour):
    return draw_text(cv, (W - measure(text, font_name)) // 2, y,
                     text, font_name, colour)


def wrap(text, font_name, max_width):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if measure(trial, font_name) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


LEAD_HEADLINE = "Fire in Fujian highway tunnel kills 26 as fuel truck ignites"
LEAD_SUMMARY = (
    "A fuel truck caught fire inside a highway tunnel in Fujian, setting "
    "other vehicles ablaze. Rescuers worked through the night; an "
    "investigation into the cause is under way."
)
LEAD_SOURCE = "Xinhua / China Daily - Dec 5"

STORIES = [
    ("US jobless rate climbs to 4.6% as payrolls shrink", "AP - Dec 5"),
    ("France's government falls in no-confidence vote", "France 24 - Dec 5"),
    ("IMF warns of 'synchronised slowdown' across major economies",
     "Reuters - Dec 5"),
    ("Magnitude-6.8 quake strikes off Indonesia; no tsunami threat",
     "AP - Dec 5"),
    ("Australia's social-media ban for under-16s takes effect",
     "ABC News - Dec 5"),
    ("WHO declares end of Ebola outbreak in Congo", "Reuters - Dec 5"),
    ("India's lunar lander sends back first high-resolution images",
     "The Hindu - Dec 5"),
    ("Global climate talks open with $300bn adaptation pledge",
     "The Guardian - Dec 5"),
    ("Markets rally as oil falls below $60 a barrel",
     "Financial Times - Dec 5"),
    ("Brazil's Amazon deforestation hits nine-year low",
     "Agencia Brasil - Dec 5"),
    ("England beat Australia in Ashes thriller at the Gabba",
     "BBC Sport - Dec 5"),
]

DATELINE = "Saturday, 5 December 2026 - One page, the whole world"
FOOTER = ("Compiled from wire and news reports dated 5 December 2026. "
          "Drawn by a program; no photographs.")


def draw_front_page():
    cv = Canvas(W, H, PAPER)
    margin = 48
    right = W - margin
    width = right - margin

    # Masthead, with a thin red rule under the nameplate for colour
    draw_centered(cv, 26, "THE WORLD TODAY", "MASTHEAD", INK)
    cv.hline(margin, 122, width, ACCENT, 2)
    cv.hline(margin, 126, width, INK, 4)
    draw_centered(cv, 138, DATELINE, "SMALL", GREY)
    cv.hline(margin, 166, width, INK, 1)
    cv.hline(margin, 170, width, INK, 1)

    # Lead story
    y = 186
    draw_text(cv, margin, y, "LEAD STORY", "KICK", ACCENT)
    y += 26
    for line in wrap(LEAD_HEADLINE, "LEAD", width):
        draw_text(cv, margin, y, line, "LEAD", INK)
        y += 52
    y += 2
    for line in wrap(LEAD_SUMMARY, "BODY", width):
        draw_text(cv, margin, y, line, "BODY", INK)
        y += 28
    y += 4
    draw_text(cv, margin, y, LEAD_SOURCE, "SMALL", GREY)
    y += 28
    cv.hline(margin, y, width, INK, 2)
    y += 16

    # Story grid, two columns
    col_w = (width - 32) // 2
    col_x = [margin, margin + col_w + 32]
    row_h = 84
    for i, (headline, source) in enumerate(STORIES):
        cx = col_x[i % 2]
        cy = y + (i // 2) * row_h
        lines = wrap(headline, "HEAD", col_w)[:3]
        for j, line in enumerate(lines):
            draw_text(cv, cx, cy + j * 26, line, "HEAD", INK)
        draw_text(cv, cx, cy + len(lines) * 26 + 3, source, "SMALL", GREY)

    # Footer
    cv.hline(margin, H - 56, width, INK, 1)
    draw_centered(cv, H - 46, FOOTER, "SMALL", GREY)
    return cv


def encode_png(cv):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    raw = bytearray()
    stride = cv.w * 3
    for yy in range(cv.h):
        raw.append(0)
        raw += cv.px[yy * stride:(yy + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    data = encode_png(draw_front_page())
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o644)
    print("wrote", path, len(data), "bytes")


if __name__ == "__main__":
    main()
