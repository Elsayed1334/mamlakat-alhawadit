#!/usr/bin/env python3
"""Bake Arabic captions / speech bubbles / cover titles onto story illustrations."""
import os, sys, json
from PIL import Image, ImageDraw, ImageFont

F = "/tmp/fonts/"
FONT_BOLD = F + "Cairo-Bold.ttf"
FONT_BLACK = F + "Cairo-Black.ttf"
FONT_REG = F + "Cairo-Reg.ttf"
W, H = 1080, 1440
INK = (24, 20, 18)
CREAM = (255, 250, 240)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(text, f, maxw):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if f.getlength(trial, direction="rtl") <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_text(text, path, maxw, maxh, sizes):
    """Pick the largest size whose wrapped block fits the box."""
    for s in sizes:
        f = font(path, s)
        lines = wrap(text, f, maxw)
        lh = int(s * 1.52)
        if len(lines) * lh <= maxh:
            return f, lines, lh, s
    f = font(path, sizes[-1])
    return f, wrap(text, f, maxw), int(sizes[-1] * 1.52), sizes[-1]


def rrect(size, box, radius, fill, outline=None, width=0):
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)
    return layer


def draw_centered(d, lines, f, lh, cx, top, fill, shadow=None):
    y = top
    for ln in lines:
        if shadow:
            d.text((cx + 2, y + 3), ln, font=f, fill=shadow, anchor="ma", direction="rtl", language="ar")
        d.text((cx, y), ln, font=f, fill=fill, anchor="ma", direction="rtl", language="ar")
        y += lh


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def base_image(path):
    im = Image.open(path).convert("RGB")
    if im.size != (W, H):
        im = im.resize((W, H), Image.LANCZOS)
    return im.convert("RGBA")


def build_page(img_path, text, bubble, color, out_path):
    im = base_image(img_path)
    acc = hexrgb(color)

    # bottom scrim gradient for depth
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for i in range(300):
        a = int(120 * (i / 300) ** 1.4)
        gd.rectangle([0, H - 300 + i, W, H - 300 + i + 1], fill=(12, 10, 8, a))
    im = Image.alpha_composite(im, grad)

    # caption card
    maxw = W - 2 * 92
    f, lines, lh, size = fit_text(text, FONT_BOLD, maxw, 360, list(range(58, 33, -2)))
    pad = 40
    card_h = pad * 2 + len(lines) * lh
    card = rrect((W, H), (44, H - 44 - card_h, W - 44, H - 44), 34,
                 (14, 12, 16, 208), outline=acc + (235,), width=6)
    im = Image.alpha_composite(im, card)
    d = ImageDraw.Draw(im)
    draw_centered(d, lines, f, lh, W // 2, H - 44 - card_h + pad - int(size * 0.14),
                  CREAM, shadow=(0, 0, 0, 150))

    # speech bubble (top area)
    if bubble:
        bf, blines, blh, bsize = fit_text(bubble, FONT_BLACK, 520, 220, list(range(52, 29, -2)))
        bw = max(bf.getlength(l, direction="rtl") for l in blines) + 66
        bw = min(max(bw, 200), 620)
        bh = len(blines) * blh + 44
        x2, y1 = W - 46, 52
        x1 = x2 - bw
        y2 = y1 + bh
        bub = rrect((W, H), (x1, y1, x2, y2), 30, (255, 252, 244, 246), outline=(38, 30, 26, 255), width=6)
        # tail
        bd = ImageDraw.Draw(bub)
        bd.polygon([(x1 + 70, y2 - 8), (x1 + 60, y2 + 62), (x1 + 150, y2 - 6)], fill=(255, 252, 244, 246),
                   outline=(38, 30, 26, 255))
        im = Image.alpha_composite(im, bub)
        d = ImageDraw.Draw(im)
        draw_centered(d, blines, bf, blh, (x1 + x2) // 2, y1 + 22 - int(bsize * 0.12), (32, 26, 24))

    im.convert("RGB").save(out_path, "JPEG", quality=86, optimize=True, progressive=True)
    return out_path


def build_cover(img_path, title, cat, color, out_path, app="مملكة الحواديت"):
    im = base_image(img_path)
    acc = hexrgb(color)
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for i in range(300):
        a = int(120 * (1 - i / 300) ** 1.25)
        gd.rectangle([0, i, W, i + 1], fill=(14, 12, 10, a))
    im = Image.alpha_composite(im, grad)

    # slim title strip at the very top (covers only sky)
    f, lines, lh, size = fit_text(title, FONT_BLACK, W - 2 * 92, 210, list(range(72, 47, -3)))
    pad_y, pad_x = 18, 34
    strip_h = pad_y * 2 + len(lines) * lh
    top = 34
    strip = rrect((W, H), (pad_x, top, W - pad_x, top + strip_h), 26, acc + (232,), outline=(255, 255, 255, 210), width=5)
    im = Image.alpha_composite(im, strip)
    d = ImageDraw.Draw(im)
    draw_centered(d, lines, f, lh, W // 2, top + pad_y - int(size * 0.14), (255, 255, 255), shadow=(60, 30, 10, 110))
    im.convert("RGB").save(out_path, "JPEG", quality=86, optimize=True, progressive=True)
    return out_path


if __name__ == "__main__":
    build_page(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None,
               sys.argv[4], sys.argv[5])
