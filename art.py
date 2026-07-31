# -*- coding: utf-8 -*-
"""Процедурні неонові текстури (Pillow) для 3D-сцени.

Повертає PIL-зображення (кешовані в пам'яті) — ursina вміє робити з них
Texture напряму, тож зовнішні файли не потрібні.
"""

from PIL import Image, ImageDraw, ImageFont, ImageFilter

EMOJI_FONT = r"C:\Windows\Fonts\seguiemj.ttf"

# Неонові кольори (RGB)
NEON = {
    "cyan":    (40, 240, 255),
    "magenta": (255, 60, 210),
    "purple":  (170, 90, 255),
    "green":   (80, 255, 150),
    "red":     (255, 70, 90),
    "yellow":  (255, 220, 70),
    "white":   (235, 245, 255),
    "blue":    (90, 150, 255),
}

_cache = {}


def _key(*parts):
    return "|".join(str(p) for p in parts)


def radial_glow(rgb, size=256, power=2.2):
    """М'яке кругле сяйво (RGBA) з прозорими краями."""
    k = _key("glow", rgb, size, power)
    if k in _cache:
        return _cache[k]
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = img.load()
    c = (size - 1) / 2.0
    for y in range(size):
        for x in range(size):
            d = ((x - c) ** 2 + (y - c) ** 2) ** 0.5 / c
            if d < 1.0:
                a = (1.0 - d) ** power
                px[x, y] = (rgb[0], rgb[1], rgb[2], int(255 * a))
    _cache[k] = img
    return img


def glow(name, **kw):
    return radial_glow(NEON.get(name, NEON["cyan"]), **kw)


def soft_orb(rgb, size=256):
    """Яскраве ядро + ореол — для голови/очей."""
    k = _key("orb", rgb, size)
    if k in _cache:
        return _cache[k]
    base = radial_glow(rgb, size=size, power=1.6).copy()
    d = ImageDraw.Draw(base)
    r = size * 0.30
    c = size / 2
    d.ellipse([c - r, c - r, c + r, c + r],
              fill=(min(255, rgb[0] + 60), min(255, rgb[1] + 60), min(255, rgb[2] + 60), 255))
    base = base.filter(ImageFilter.GaussianBlur(size * 0.02))
    _cache[k] = base
    return base


def ring(rgb=(40, 240, 255), size=256, thickness=14):
    k = _key("ring", rgb, size, thickness)
    if k in _cache:
        return _cache[k]
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    m = size // 7
    d.ellipse([m, m, size - m, size - m], outline=(*rgb, 255), width=thickness)
    img = img.filter(ImageFilter.GaussianBlur(thickness * 0.7))
    d = ImageDraw.Draw(img)
    d.ellipse([m, m, size - m, size - m], outline=(*rgb, 255), width=max(2, thickness // 3))
    _cache[k] = img
    return img


def cyber_bg(w=768, h=512):
    """Темний кіберпанк-градієнт із легкою сіткою та вінʼєткою."""
    k = _key("bg", w, h)
    if k in _cache:
        return _cache[k]
    top, bot = (28, 14, 54), (6, 4, 16)
    img = Image.new("RGB", (w, h), bot)
    d = ImageDraw.Draw(img)
    for y in range(h):
        f = y / h
        d.line([(0, y), (w, y)],
               fill=tuple(int(top[i] + (bot[i] - top[i]) * f) for i in range(3)))
    img = img.convert("RGBA")
    grid = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grid)
    step = 36
    for x in range(0, w, step):
        gd.line([(x, 0), (x, h)], fill=(130, 80, 220, 26))
    for y in range(0, h, step):
        gd.line([(0, y), (w, y)], fill=(130, 80, 220, 26))
    img = Image.alpha_composite(img, grid)
    # вінʼєтка
    vig = Image.new("L", (w, h), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-w * 0.2, -h * 0.2, w * 1.2, h * 1.2], fill=70)
    vig = vig.filter(ImageFilter.GaussianBlur(80))
    dark = Image.new("RGBA", (w, h), (0, 0, 0, 130))
    img = Image.composite(img, Image.alpha_composite(img, dark), vig)
    _cache[k] = img.convert("RGBA")
    return _cache[k]


def panel(w=512, h=384, border=(40, 240, 255), radius=44):
    """Темна напівпрозора панель із неоновою облямівкою + сяйвом."""
    k = _key("panel", w, h, border, radius)
    if k in _cache:
        return _cache[k]
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pad = 16
    box = [pad, pad, w - pad, h - pad]
    d.rounded_rectangle(box, radius=radius, fill=(16, 12, 34, 225))
    glow_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_layer)
    gd.rounded_rectangle(box, radius=radius, outline=(*border, 255), width=8)
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(9))
    img = Image.alpha_composite(img, glow_layer)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box, radius=radius, outline=(*border, 255), width=3)
    _cache[k] = img
    return img


def emoji_img(char, px=256):
    """Кольоровий emoji як RGBA-зображення (через шрифт Segoe UI Emoji)."""
    k = _key("emoji", char, px)
    if k in _cache:
        return _cache[k]
    img = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype(EMOJI_FONT, int(px * 0.84))
        d.text((px / 2, px / 2), char, font=font, anchor="mm", embedded_color=True)
    except (OSError, TypeError):
        d.text((px / 2, px / 2), char, anchor="mm", fill="white")
    _cache[k] = img
    return img
