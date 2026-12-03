#!/usr/bin/env python3
"""Compose entry.png for make.fun's "Sum up 3 December's world news in one image".

Version 3: an editorial poster, not an infographic. Four illustrations in one
flat screen-print / woodcut style (deep ink navy, warm cream, burnt orange,
muted teal) are laid out like a magazine cover — one hero image and a row of
three — under a big serif date masthead, with a single short headline per
picture and no other copy but a source line. The illustrations live in
assets/ (they were drawn for this entry; the story each one tells, and the
reporting behind it, is in SOURCES.md).

Pure PIL, no network, deterministic: same assets in, same bytes out.
The gate accepts a PNG or a JPEG of at most 1 MiB under the name entry.png,
so the poster is saved as PNG when that fits and as JPEG when it does not.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
OUT = HERE / "entry.png"

W = H = 1024
MARGIN = 44
CW = W - 2 * MARGIN  # content width, 936

NOTO = "/usr/share/fonts/truetype/noto/{}"

INK = (11, 17, 30)        # page, deep ink navy (the illustrations' own dark)
CREAM = (239, 230, 204)   # masthead and headlines
MUTE = (154, 167, 190)    # source line
ACCENT = (228, 87, 46)    # burnt orange, echoing the art
FRAME = (96, 104, 122)    # hairline frame


def font(name, size):
    return ImageFont.truetype(NOTO.format(name), size)


def tracked_width(draw, text, fnt, tracking):
    return sum(draw.textlength(ch, font=fnt) for ch in text) + tracking * (len(text) - 1)


def draw_tracked(draw, cx, y, text, fnt, fill, tracking):
    """Draw letterspaced text centred on cx; returns its total width."""
    total = tracked_width(draw, text, fnt, tracking)
    x = cx - total / 2
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking
    return total


def fit_font(draw, text, name, width, start):
    """Largest size of font `name`, at or below `start`, that fits `width`."""
    size = start
    while size > 8 and draw.textlength(text, font=font(name, size)) > width:
        size -= 1
    return font(name, size)


def cover(im, tw, th, focus_y=0.5, focus_x=0.5, shave=0.03):
    """Crop `im` to fill a tw x th slot.

    A few percent is shaved off every edge first: the illustrations carry a
    thin printed-paper border of their own, which the page does not want.
    focus_x / focus_y say where the crop window sits (0 = top/left).
    """
    w, h = im.size
    sx, sy = int(w * shave), int(h * shave)
    im = im.crop((sx, sy, w - sx, h - sy))
    w, h = im.size
    scale = max(tw / w, th / h)
    cw, ch = int(tw / scale), int(th / scale)
    x0 = min(max(int((w - cw) * focus_x), 0), w - cw)
    y0 = min(max(int((h - ch) * focus_y), 0), h - ch)
    return im.crop((x0, y0, x0 + cw, y0 + ch)).resize((tw, th), Image.LANCZOS)


def main():
    page = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(page)

    # Hairline frame, inset from the edge.
    d.rectangle((18, 18, W - 19, H - 19), outline=FRAME, width=2)

    # Masthead: a letterspaced kicker, then the date in a black serif.
    kicker = "THE WORLD IN ONE IMAGE"
    kf = font("NotoSans-SemiBold.ttf", 25)
    kw = draw_tracked(d, W // 2, 46, kicker, kf, CREAM, 10)
    for x0, x1 in ((MARGIN, W // 2 - kw / 2 - 20), (W // 2 + kw / 2 + 20, W - MARGIN)):
        d.line((x0, 60, x1, 60), fill=ACCENT, width=3)

    date = "3 DECEMBER 2026"
    df = fit_font(d, date, "NotoSerifDisplay-Black.ttf", 900, 116)
    d.text((W // 2, 84), date, font=df, fill=CREAM, anchor="ma")

    # Double rule under the masthead.
    d.line((MARGIN, 216, W - MARGIN, 216), fill=CREAM, width=3)
    d.line((MARGIN, 222, W - MARGIN, 222), fill=CREAM, width=1)

    # Hero: Kyiv, with its headline under it.
    hero = cover(Image.open(ASSETS / "kyiv.jpg").convert("RGB"), CW, 356, focus_y=0.56)
    page.paste(hero, (MARGIN, 240))
    d.text((MARGIN, 610), "KYIV UNDER FIRE",
           font=font("NotoSans-Black.ttf", 34), fill=CREAM)
    d.line((W - MARGIN - 120, 626, W - MARGIN, 626), fill=ACCENT, width=4)

    # The row of three.
    panels = [
        ("hormuz.jpg", "TANKER HITS MINE IN HORMUZ", 0.50, 0.50),
        ("boat.jpg", "224 FEARED LOST AT SEA", 0.58, 0.50),
        ("bitcoin.jpg", "BITCOIN FALLS 12%", 0.26, 0.44),
    ]
    pw, gap, top, ph = 296, 24, 664, 240
    for i, (name, headline, fy, fx) in enumerate(panels):
        x = MARGIN + i * (pw + gap)
        im = cover(Image.open(ASSETS / name).convert("RGB"), pw, ph,
                   focus_y=fy, focus_x=fx)
        page.paste(im, (x, top))
        cf = fit_font(d, headline, "NotoSans-CondensedBlack.ttf", pw, 30)
        d.text((x, top + ph + 12), headline, font=cf, fill=CREAM)

    # Source line.
    d.line((MARGIN, 962, W - MARGIN, 962), fill=FRAME, width=1)
    draw_tracked(d, W // 2, 972, "AS REPORTED BY REUTERS · BBC · AFP · AL JAZAERA",
                 font("NotoSans-SemiBold.ttf", 16), MUTE, 5)

    page.save(OUT, format="PNG", optimize=True)
    if OUT.stat().st_size > 1_048_576:
        page.save(OUT, format="JPEG", quality=87)
    print(f"entry.png: {OUT.stat().st_size} bytes")


if __name__ == "__main__":
    main()
