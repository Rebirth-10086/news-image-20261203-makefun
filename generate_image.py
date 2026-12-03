#!/usr/bin/env python3
"""Build the poster saved as entry.png for the make.fun news-image bounty.

This is the third design of the entry: a magazine-cover poster rather than
an infographic. Four pictures drawn in a single flat screen-print style —
ink navy, warm cream, burnt orange and muted teal — sit under a large
serif date line: one wide hero image on top, three smaller ones in a row
beneath it. Each picture carries exactly one short headline; apart from
the masthead and a credit line at the foot, the page has no other words.
The pictures themselves are the files in assets/; SOURCES.md explains
which story each of them tells and which reporting it rests on.

Everything here is PIL and local files — no network access — and the
output is deterministic: feed in the same assets and the same bytes come
out. The bounty gate takes a PNG or a JPEG up to 1 MiB in size under the
name entry.png, so the poster is written as PNG when it fits under that
limit and falls back to JPEG only when it does not.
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

INK = (11, 17, 30)        # the page colour: the art's own deep ink navy
CREAM = (239, 230, 204)   # masthead, date and headline colour
MUTE = (154, 167, 190)    # the small credit line at the foot
ACCENT = (228, 87, 46)    # burnt orange, picked up from the illustrations
FRAME = (96, 104, 122)    # the thin border drawn inside the page edge


def font(name, size):
    return ImageFont.truetype(NOTO.format(name), size)


def spaced_width(draw, text, fnt, tracking):
    # Width of `text` when every character also carries `tracking` extra
    # pixels of letterspacing (except, in effect, past the final glyph).
    glyphs = sum(draw.textlength(ch, font=fnt) for ch in text)
    return glyphs + tracking * (len(text) - 1)


def draw_spaced(draw, cx, y, text, fnt, fill, tracking):
    """Draw letterspaced text centred on cx; returns its total width."""
    total = spaced_width(draw, text, fnt, tracking)
    x = cx - total / 2
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking
    return total


def fit_font(draw, text, name, width, start):
    """The biggest size of font `name`, no larger than `start`, whose
    rendering of `text` still fits inside `width` pixels."""
    size = start
    while size > 8 and draw.textlength(text, font=font(name, size)) > width:
        size -= 1
    return font(name, size)


def cover(im, tw, th, focus_y=0.5, focus_x=0.5, shave=0.03):
    """Crop image `im` so that it exactly fills a slot of tw x th pixels.

    Before cropping, a few percent is shaved off all four edges: each
    illustration has a thin printed-paper border of its own baked in, and
    the page should not show it. The focus arguments position the crop
    window inside the shaved image — 0 pins it to the top or the left,
    1 to the bottom or the right, and the default centres it.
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

    # A hairline frame runs just inside the edge of the page.
    d.rectangle((18, 18, W - 19, H - 19), outline=FRAME, width=2)

    # Masthead first: the kicker, letterspaced and centred, with a short
    # orange rule on either side of it, then the date itself set as large
    # as the measure allows in a heavy serif.
    kicker = "THE WORLD IN ONE IMAGE"
    kf = font("NotoSans-SemiBold.ttf", 25)
    kw = draw_spaced(d, W // 2, 46, kicker, kf, CREAM, 10)
    for x0, x1 in ((MARGIN, W // 2 - kw / 2 - 20), (W // 2 + kw / 2 + 20, W - MARGIN)):
        d.line((x0, 60, x1, 60), fill=ACCENT, width=3)

    date = "3 DECEMBER 2026"
    df = fit_font(d, date, "NotoSerifDisplay-Black.ttf", 900, 116)
    d.text((W // 2, 84), date, font=df, fill=CREAM, anchor="ma")

    # Two rules, one heavy and one light, close off the masthead.
    d.line((MARGIN, 216, W - MARGIN, 216), fill=CREAM, width=3)
    d.line((MARGIN, 222, W - MARGIN, 222), fill=CREAM, width=1)

    # The hero picture is Kyiv at night; its headline sits beneath it,
    # with a short orange underline out at the right-hand margin.
    hero = cover(Image.open(ASSETS / "kyiv.jpg").convert("RGB"), CW, 356, focus_y=0.56)
    page.paste(hero, (MARGIN, 240))
    d.text((MARGIN, 610), "KYIV UNDER FIRE",
           font=font("NotoSans-Black.ttf", 34), fill=CREAM)
    d.line((W - MARGIN - 120, 626, W - MARGIN, 626), fill=ACCENT, width=4)

    # Below the hero, a row of three smaller pictures, each captioned
    # with a single headline fitted to the panel's width.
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

    # At the foot, a final hairline and the credit line, letterspaced
    # and centred, naming the wires the reporting came from.
    d.line((MARGIN, 962, W - MARGIN, 962), fill=FRAME, width=1)
    draw_spaced(d, W // 2, 972, "AS REPORTED BY REUTERS · BBC · AFP · AL JAZAERA",
                font("NotoSans-SemiBold.ttf", 16), MUTE, 5)

    page.save(OUT, format="PNG", optimize=True)
    if OUT.stat().st_size > 1_048_576:
        page.save(OUT, format="JPEG", quality=87)
    print(f"entry.png: {OUT.stat().st_size} bytes")


if __name__ == "__main__":
    main()
