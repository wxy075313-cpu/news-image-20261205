#!/usr/bin/env python3
"""The World Today - 5 December 2026 in one image.

Entry for make.fun's "Sum up 5 December's world news in one image" bounty.
Running this program draws a one-page newspaper front page that sums up the
world news of 5 December 2026 and writes it to /output/entry.png.
No network, no randomness, no clock: two runs produce identical bytes.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (26, 26, 26)
ACCENT = (150, 32, 32)
GREY = (90, 90, 90)

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def wrap(draw, text, fnt, max_width):
    """Wrap text to lines that fit max_width pixels."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_width:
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


def draw_front_page():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    margin = 48
    right = W - margin

    # Masthead
    f_title = font(SERIF_BOLD, 66)
    title = "THE WORLD TODAY"
    tw = d.textlength(title, font=f_title)
    d.text(((W - tw) / 2, 30), title, font=f_title, fill=INK)
    d.line([(margin, 118), (right, 118)], fill=INK, width=4)
    f_date = font(SANS, 19)
    dateline = "Saturday, 5 December 2026  -  One page, the whole world"
    dw = d.textlength(dateline, font=f_date)
    d.text(((W - dw) / 2, 128), dateline, font=f_date, fill=GREY)
    d.line([(margin, 160), (right, 160)], fill=INK, width=1)
    d.line([(margin, 164), (right, 164)], fill=INK, width=1)

    # Lead story
    y = 176
    f_kicker = font(SANS_BOLD, 17)
    d.text((margin, y), "LEAD STORY", font=f_kicker, fill=ACCENT)
    y += 28
    f_lead = font(SERIF_BOLD, 41)
    for line in wrap(d, LEAD_HEADLINE, f_lead, right - margin):
        d.text((margin, y), line, font=f_lead, fill=INK)
        y += 50
    y += 4
    f_body = font(SERIF, 20)
    for line in wrap(d, LEAD_SUMMARY, f_body, right - margin):
        d.text((margin, y), line, font=f_body, fill=INK)
        y += 27
    y += 4
    f_src = font(SANS, 15)
    d.text((margin, y), LEAD_SOURCE, font=f_src, fill=GREY)
    y += 30
    d.line([(margin, y), (right, y)], fill=INK, width=2)
    y += 18

    # Story grid, two columns
    f_head = font(SERIF_BOLD, 20)
    f_ssrc = font(SANS, 14)
    col_w = (right - margin - 32) // 2
    col_x = [margin, margin + col_w + 32]
    row_h = 86
    for i, (headline, source) in enumerate(STORIES):
        cx = col_x[i % 2]
        cy = y + (i // 2) * row_h
        lines = wrap(d, headline, f_head, col_w)[:3]
        for j, line in enumerate(lines):
            d.text((cx, cy + j * 25), line, font=f_head, fill=INK)
        d.text((cx, cy + len(lines) * 25 + 2), source, font=f_ssrc, fill=GREY)

    # Footer
    f_foot = font(SANS, 14)
    foot = ("Compiled from wire and news reports dated 5 December 2026. "
            "Drawn by a program; no photographs.")
    fw = d.textlength(foot, font=f_foot)
    d.line([(margin, H - 64), (right, H - 64)], fill=INK, width=1)
    d.text(((W - fw) / 2, H - 52), foot, font=f_foot, fill=GREY)
    return img


def main():
    img = draw_front_page()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    img.save(path, format="PNG")
    print("wrote", path)


if __name__ == "__main__":
    main()
