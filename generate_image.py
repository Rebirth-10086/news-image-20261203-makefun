#!/usr/bin/env python3
"""Draw entry.png for make.fun's "Sum up 3 December's world news in one image".

Version 2: a dark, modern news-magazine infographic (the first version was a
cream newspaper front page). Pure PIL, no network, deterministic output:
same text in, same pixels out. Every story is cited in SOURCES.md.
"""
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
NOTO = "/usr/share/fonts/truetype/noto/{}"

def font(name, size):
    return ImageFont.truetype(NOTO.format(name), size)

F_BLACK = lambda s: font("NotoSans-Black.ttf", s)
F_XBOLD = lambda s: font("NotoSans-ExtraBold.ttf", s)
F_BOLD = lambda s: font("NotoSans-Bold.ttf", s)
F_SEMI = lambda s: font("NotoSans-SemiBold.ttf", s)
F_MED = lambda s: font("NotoSans-Medium.ttf", s)
F_REG = lambda s: font("NotoSans-Regular.ttf", s)

INK = (13, 18, 32)          # page background, deep ink navy
INK2 = (19, 27, 48)         # gradient foot
PANEL = (24, 34, 56)        # card background
PANEL_EDGE = (43, 58, 92)
TEXT = (242, 245, 250)
MUTE = (159, 176, 204)
FAINT = (110, 128, 158)

CORAL = (255, 107, 94)
AMBER = (255, 179, 64)
CYAN = (62, 198, 224)
GREEN = (74, 222, 128)
VIOLET = (167, 139, 250)
SKY = (96, 165, 250)
RED = (248, 113, 113)


def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def spaced(draw, xy, text, fnt, fill, tracking=3):
    """Draw letter-spaced small caps style text; returns end x."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking
    return x


def main():
    img = Image.new("RGB", (W, H), INK)
    px = img.load()
    for y in range(H):  # gentle vertical gradient
        t = y / H
        for x in range(0, W, 4):
            c = tuple(int(INK[i] + (INK2[i] - INK[i]) * t) for i in range(3))
            for dx in range(4):
                px[x + dx, y] = c
    d = ImageDraw.Draw(img)
    M = 44  # margin

    # ---------- masthead ----------
    spaced(d, (M, 34), "THE WORLD · ONE DAY · ONE IMAGE", F_BOLD(19), CYAN, 4)
    d.text((W - M, 30), "BRIEFING Nº 03", font=F_BOLD(19), fill=FAINT, anchor="ra")
    d.text((M - 2, 56), "3 DECEMBER 2026", font=F_BLACK(84), fill=TEXT)
    d.text((M, 158), "THURSDAY — THE DAY IN BRIEF", font=F_SEMI(24), fill=MUTE)
    # gradient rule
    for x in range(M, W - M):
        t = (x - M) / (W - 2 * M)
        c = tuple(int(CYAN[i] + (VIOLET[i] - CYAN[i]) * t) for i in range(3))
        d.line([(x, 196), (x, 199)], fill=c)

    # ---------- lead story ----------
    LY, LH = 214, 228
    d.rounded_rectangle([M, LY, W - M, LY + LH], 18, fill=PANEL, outline=PANEL_EDGE, width=2)
    d.rounded_rectangle([M, LY, M + 10, LY + LH], 5, fill=CORAL)
    lx = M + 34
    spaced(d, (lx, LY + 20), "EUROPE — LEAD STORY", F_BOLD(17), CORAL, 3)
    d.text((W - M - 26, LY + 44), "21+", font=F_BLACK(88), fill=CORAL, anchor="ra")
    d.text((W - M - 26, LY + 140), "killed in one day of strikes", font=F_SEMI(17), fill=MUTE, anchor="ra")
    for i, line in enumerate(wrap(d, "Russian strikes kill at least 21 across Ukraine", F_XBOLD(38), 590)):
        d.text((lx, LY + 48 + i * 45), line, font=F_XBOLD(38), fill=TEXT)
    body = ("Missiles and drones hit Kyiv, Kharkiv and Zaporizhzhia, damaging the "
            "German embassy and the National Opera; at NATO, Rubio warned the "
            "war risks spilling over.")
    for i, line in enumerate(wrap(d, body, F_REG(19), 620)):
        d.text((lx, LY + 140 + i * 25), line, font=F_REG(19), fill=MUTE)
    d.text((W - M - 26, LY + 20), "REUTERS · BBC · AL JAZEERA", font=F_BOLD(13), fill=FAINT, anchor="ra")

    # ---------- card grid ----------
    cards = [
        ("ENERGY", AMBER, "Tanker hits sea mine in the Strait of Hormuz",
         "Iran's Guards say the tanker exploded and caught fire leaving via the "
         "southern route. Brent crude neared $96.", "REUTERS"),
        ("ASIA", CYAN, "Nepal declares 3,915 missing flood victims dead",
         "August's glacial flood toll rises to 5,366 — including 623 foreigners "
         "from 19 countries.", "AFP"),
        ("AFRICA", GREEN, "224 feared dead in migrant boat disaster",
         "A pirogue carrying 395 people from Senegal sank off Mauritania; "
         "only 171 survived.", "BBC"),
        ("MIDDLE EAST", VIOLET, "Bennett's own party abandons him",
         "All six of the ex-PM's MPs defected to open talks with Eisenkot on a "
         "government without Netanyahu.", "AL JAZEERA"),
        ("AMERICAS", SKY, "Senate passes Epstein files bill, unanimously",
         "After the House's 419–4 vote, the act forcing out more Justice "
         "Department files goes to Trump.", "REUTERS"),
        ("MARKETS", RED, "Bitcoin plunges 12% to a two-year low",
         "AI encryption fears drag crypto below $2 trillion as governments "
         "and Big Tech rush quantum-proofing.", "REUTERS"),
    ]
    GY, GH, GW, GAP = 456, 140, (W - 2 * M - 16) // 2, 16
    for idx, (tag, accent, head, body, src) in enumerate(cards):
        cx = M + (idx % 2) * (GW + GAP)
        cy = GY + (idx // 2) * (GH + 10)
        d.rounded_rectangle([cx, cy, cx + GW, cy + GH], 14, fill=PANEL, outline=PANEL_EDGE, width=2)
        d.rounded_rectangle([cx, cy, cx + GW, cy + 6], 3, fill=accent)
        spaced(d, (cx + 20, cy + 16), tag, F_BOLD(14), accent, 3)
        d.text((cx + GW - 20, cy + 14), src, font=F_BOLD(13), fill=FAINT, anchor="ra")
        for i, line in enumerate(wrap(d, head, F_BOLD(22), GW - 40)):
            d.text((cx + 20, cy + 38 + i * 27), line, font=F_BOLD(22), fill=TEXT)
        for i, line in enumerate(wrap(d, body, F_REG(16), GW - 40)):
            d.text((cx + 20, cy + 94 + i * 21), line, font=F_REG(16), fill=MUTE)

    # ---------- also-today ticker ----------
    TY = GY + 3 * GH + 2 * 10 + 12
    d.rounded_rectangle([M, TY, W - M, TY + 58], 12, fill=(16, 23, 40), outline=PANEL_EDGE, width=1)
    spaced(d, (M + 20, TY + 20), "ALSO TODAY", F_BOLD(15), CYAN, 3)
    ticker = ("Nvidia CEO Jensen Huang testifies before the Senate Banking Committee  ·  "
              "Finland closes its probe into a suspected Russian airspace violation")
    for i, line in enumerate(wrap(d, ticker, F_MED(16), W - 2 * M - 190)):
        d.text((M + 178, TY + 9 + i * 22), line, font=F_MED(16), fill=MUTE)

    # ---------- footer ----------
    d.text((M, H - 36), "Compiled from Reuters, BBC, Al Jazeera and AFP reporting of 3 Dec 2026.",
           font=F_REG(16), fill=FAINT)
    d.text((W - M, H - 36), "Full citations in SOURCES.md", font=F_REG(16), fill=FAINT, anchor="ra")

    img.save("entry.png", optimize=True)
    print("wrote entry.png")


if __name__ == "__main__":
    main()
