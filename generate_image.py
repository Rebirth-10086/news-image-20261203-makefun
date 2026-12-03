#!/usr/bin/env python3
"""Draw the one-image summary of 3 December 2026 world news (1024x1024 PNG).

Front-page style infographic: a masthead naming the day, one hero story and
eight more stories across regions and beats. Every story was reported on
3 December 2026; see SOURCES.md for the reporting behind each panel.
"""
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (247, 243, 234)
INK = (18, 22, 28)
MUTED = (84, 90, 98)
RED = (176, 30, 40)
NAVY = (16, 42, 74)
PANEL = (255, 253, 247)
LINE = (196, 188, 168)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, xy, text, fnt, fill, width, leading):
    x, y = xy
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# ---------- masthead ----------
d.rectangle([0, 0, W, 8], fill=RED)
d.text((W / 2, 26), "THE WORLD IN ONE DAY", font=font(SERIF_B, 40), fill=INK, anchor="ma")
d.text((W / 2, 76), "THURSDAY · 3 DECEMBER 2026", font=font(SANS_B, 47), fill=RED, anchor="ma")
d.line([36, 138, W - 36, 138], fill=INK, width=3)
d.line([36, 144, W - 36, 144], fill=INK, width=1)

# ---------- hero: Ukraine ----------
hx0, hy0, hx1, hy1 = 36, 156, W - 36, 350
d.rectangle([hx0, hy0, hx1, hy1], fill=NAVY)
# skyline + burst motif on the right side of the hero panel
for bx, bh in [(716, 104), (772, 74), (828, 114), (884, 82)]:
    d.rectangle([bx, hy1 - 16 - bh, bx + 44, hy1 - 16], fill=(28, 62, 102))
cx, cy = 700, 218
for dx, dy in [(0, -34), (24, -24), (34, 0), (24, 24), (0, 34), (-24, 24), (-34, 0), (-24, -24)]:
    d.polygon([(cx, cy), (cx + dx, cy + dy), (cx + dx * 0.35, cy + dy * 0.35)], fill=(240, 178, 60))
d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=(246, 196, 80))
d.rectangle([hx0, hy1 - 16, hx1, hy1], fill=RED)
d.text((hx0 + 26, hy0 + 16), "EUROPE — WAR IN UKRAINE", font=font(SANS_B, 23), fill=(240, 178, 60))
text_block(d, (hx0 + 26, hy0 + 48), "Russian strikes kill at least 25 across Ukraine",
           font(SANS_B, 42), (255, 255, 255), 620, 49)
text_block(d, (hx0 + 26, hy0 + 152), "Kyiv mall hit, German embassy damaged; Berlin summons Russia's ambassador.",
           font(SANS, 21), (206, 219, 233), 900, 27)

# ---------- story grid ----------
stories = [
    ("GULF — ENERGY", RED, "Tanker hits a sea mine in the Strait of Hormuz",
     "Ship explodes on the southern route; oil up a third day, Brent $95.37."),
    ("ASIA — NEPAL", (29, 106, 160), "Nepal flood toll leaps to 5,366 dead",
     "Nearly 4,000 people missing since August's floods are now declared dead."),
    ("ISRAEL — POLITICS", (90, 74, 160), "Eisenkot's bid to oust Netanyahu revives",
     "Six MPs break ranks from Bennett's party and open coalition talks with him."),
    ("SAUDI ARABIA", (176, 30, 40), "Houthi missile debris injures 4 in Riyadh",
     "Fragments of an intercepted missile strike an office tower in the capital."),
    ("TECH — CHIPS", (16, 122, 110), "Nvidia chief grilled in the Senate over China",
     "Jensen Huang testifies in public on AI-chip exports to China."),
    ("MARKETS — CRYPTO", (198, 124, 18), "Bitcoin plunges 12% to a two-year low",
     "Crypto value slips under $2 trillion as encryption fears mount."),
    ("USA — CONGRESS", (29, 106, 160), "Senate passes Epstein files bill unanimously",
     "After the House's 419-4 vote, it goes to President Trump."),
    ("AFRICA — MIGRATION", (90, 74, 160), "Over 100 feared dead in boat sinking",
     "A migrant boat capsizes off Mauritania, toward Europe."),
]

gx0, gy0 = 36, 364
col_w, row_h, gap = 470, 148, 10
for i, (tag, color, head, body) in enumerate(stories):
    r, c = divmod(i, 2)
    x0 = gx0 + c * (col_w + gap)
    y0 = gy0 + r * (row_h + gap)
    x1, y1 = x0 + col_w, y0 + row_h
    d.rectangle([x0, y0, x1, y1], fill=PANEL, outline=LINE, width=2)
    d.rectangle([x0, y0, x0 + 8, y1], fill=color)
    d.text((x0 + 24, y0 + 10), tag, font=font(SANS_B, 17), fill=color)
    yy = text_block(d, (x0 + 24, y0 + 36), head, font(SANS_B, 23), INK, col_w - 44, 28)
    text_block(d, (x0 + 24, yy + 3), body, font(SANS, 17), MUTED, col_w - 44, 21)

# ---------- footer ----------
fy = gy0 + 4 * row_h + 3 * gap + 8
d.line([36, fy, W - 36, fy], fill=INK, width=2)
d.text((W / 2, fy + 7), "One image, one day: the world's biggest stories of 3 December 2026, as reported that day.",
       font=font(SANS, 16), fill=MUTED, anchor="ma")

img.save("/home/hatch/workspace/goals/make-fun/hidden_files/news-kit/entry/entry.png", optimize=True)
print("saved entry.png", img.size)
