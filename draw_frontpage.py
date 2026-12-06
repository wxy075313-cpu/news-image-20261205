#!/usr/bin/env python3
"""Draw the front page for 5 December 2026 world news -> entry.png (1024x1024).

Every story below was reported on Saturday, 5 December 2026; the source
labelled on the page is the outlet whose 5 Dec 2026 reporting carries it.
"""
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (247, 243, 234)
INK = (26, 26, 26)
GRAY = (96, 92, 84)
RED = (164, 38, 30)
BLUE = (30, 64, 120)
CARD = (255, 253, 247)
RULE = (40, 40, 40)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def F(path, size):
    return ImageFont.truetype(path, size)

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

def text_w(s, font):
    return d.textlength(s, font=font)

def wrap(s, font, maxw):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if text_w(t, font) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w_
    if cur:
        lines.append(cur)
    return lines

def draw_lines(x, y, lines, font, fill=INK, leading=1.22):
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += int(font.size * leading)
    return y

def center(y, s, font, fill=INK):
    d.text(((W - text_w(s, font)) / 2, y), s, font=font, fill=fill)

# ---------- masthead ----------
d.line([(36, 30), (W - 36, 30)], fill=RULE, width=3)
center(36, "THE  WORLD  TODAY", F(SERIF_B, 58))
center(106, "Saturday, December 5, 2026  ·  The day's world news on one page", F(SANS_B, 21), fill=RED)
d.line([(36, 140), (W - 36, 140)], fill=RULE, width=3)
d.line([(36, 146), (W - 36, 146)], fill=RULE, width=1)

# ---------- lead story ----------
LY = 158
d.text((36, LY), "CHINA  ·  DISASTER", font=F(SANS_B, 19), fill=RED)
yy = draw_lines(36, LY + 30, wrap("Truck Fire in a Fujian Tunnel Kills 26", F(SERIF_B, 50), 616), F(SERIF_B, 50), leading=1.18)
yy = draw_lines(36, yy + 6,
                wrap("A truck caught fire inside a highway tunnel in Fujian, trapping vehicles in smoke "
                     "and flame - one of China's deadliest road disasters of the year.", F(SANS, 20), 616),
                F(SANS, 20))
d.text((36, yy + 8), "Source: Horizon · December 5, 2026", font=F(SANS, 15), fill=GRAY)

ix0, iy0, ix1, iy1 = 684, 158, 988, 400
d.rectangle([ix0, iy0, ix1, iy1], fill=(38, 40, 48))
d.pieslice([ix0 + 28, iy0 + 26, ix1 - 28, iy1 + 110], 180, 360, fill=(16, 16, 20))
d.rectangle([ix0 + 28, iy0 + 140, ix1 - 28, iy1], fill=(16, 16, 20))
for fx, fs, col in [(770, 46, (232, 110, 40)), (815, 62, (245, 160, 50)), (862, 44, (232, 110, 40))]:
    d.polygon([(fx, iy1 - 46), (fx + fs // 2, iy1 - 46 - fs * 2), (fx + fs, iy1 - 46)], fill=col)
d.rectangle([ix0 + 60, iy1 - 48, ix1 - 60, iy1 - 38], fill=(90, 90, 96))
d.text((ix0 + 14, iy1 - 28), "Fujian highway tunnel", font=F(SANS, 13), fill=(200, 200, 205))

lead_bottom = max(yy + 36, iy1 + 12)
d.line([(36, lead_bottom), (W - 36, lead_bottom)], fill=RULE, width=2)

# ---------- story cards (dynamic row heights) ----------
cards = [
    ("MIDDLE EAST", "U.S. F-16 Crashes Near Strait of Hormuz; Pilot Rescued",
     "A U.S. F-16 went down over the strait; an unmanned drone boat helped rescue the pilot.",
     "Associated Press"),
    ("MIDDLE EAST", "Saudi Arabia Accuses Houthis of Port Attack",
     "Riyadh accused Houthi forces of attacking a Saudi port and announced an escalated response.",
     "Associated Press"),
    ("UKRAINE", "Russian Barrage on Kyiv Kills 2, Wounds 17",
     "Russian ballistic missiles struck Kyiv overnight, killing two people and injuring 17.",
     "Daily Digest"),
    ("RUSSIA", "Blast at Nuclear Research Centre Kills 5",
     "A munitions explosion at a Russian nuclear research centre killed five, authorities said.",
     "Horizon"),
    ("SPACE", "China's Tianwen-2 Samples Asteroid Kamo'oalewa",
     "China's probe sampled asteroid 2016 HO3, the smallest body ever sampled; return due 2027.",
     "The News Observatory"),
    ("HEALTH · AFRICA", "$40-a-Year HIV Prevention Drug Reaches Zambia",
     "Generic lenacapavir, nearly 100% effective, reached Zambia at about $40 per person a year.",
     "The News Observatory"),
    ("TECHNOLOGY", "MI6 Chief Warns of AI's 'Catastrophic Risks'",
     "Britain's spy chief warned of AI's catastrophic risks and urged a crisis hotline with China.",
     "The i Paper"),
    ("UNITED STATES", "Trump Names Waltz White House Press Secretary",
     "President Trump appointed UN ambassador Mike Waltz as press secretary, starting January 1.",
     "Associated Press"),
    ("MARKETS", "Chip Stocks Slide: S&P 500 -1.5%, Nasdaq -2.4%",
     "Stocks fell as Nvidia's control failures hit chip shares; the Dow closed near 50,761.",
     "Horizon"),
]

HF, BF, KF, SF = F(SERIF_B, 19), F(SANS, 13), F(SANS_B, 13), F(SANS, 12)
cx = [36, 356, 676]
cw = 312
inner = cw - 24

def card_height(head, body):
    hl = len(wrap(head, HF, inner)); bl = len(wrap(body, BF, inner))
    return 8 + 15 + 3 + int(19 * 1.18) * hl + 3 + int(13 * 1.22) * bl + 18

y = lead_bottom + 14
for r in range(3):
    row = cards[r * 3:(r + 1) * 3]
    rh = max(card_height(h, b) for _, h, b, _ in row)
    for c, (kick, head, body, src) in enumerate(row):
        x = cx[c]
        d.rectangle([x, y, x + cw, y + rh], fill=CARD, outline=(210, 204, 190), width=1)
        d.text((x + 12, y + 8), kick, font=KF, fill=BLUE)
        hy = draw_lines(x + 12, y + 26, wrap(head, HF, inner), HF, leading=1.18)
        draw_lines(x + 12, hy + 3, wrap(body, BF, inner), BF, fill=(52, 50, 46))
        d.text((x + 12, y + rh - 17), f"{src} · Dec 5, 2026", font=SF, fill=GRAY)
    y += rh + 10

# ---------- footer ----------
d.line([(36, y + 2), (W - 36, y + 2)], fill=RULE, width=2)
center(y + 10, "Also on Dec 5: 23 migrants died off Tunisia's coast (Horizon) · Putin to skip Trump-hosted G20 in Florida (AFP)",
       F(SANS, 13), fill=GRAY)
center(y + 30, "Every story above was reported on Saturday, December 5, 2026. Sources as labelled.",
       F(SANS, 13), fill=GRAY)
print("footer ends at", y + 48)

img.save("/home/hatch/workspace/makefun/news-image-20261205/repo/entry.png", optimize=True)
print("saved")
