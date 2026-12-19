"""Cute chibi characters on the v2 kit. 32x32 frame, head ~55% of height.
Faces are flat skin + one soft shadow side (no sphere shading: it reads as dirt on faces).
python scripts/art/chars.py -> _art/chars.png
"""
from PIL import Image, ImageDraw
from kit import tone, px

T = 32
INK = (46, 30, 48)
HAIR = [(26, 20, 30), (44, 34, 46), (70, 54, 66)]

def ellipse(cx, cy, rx, ry):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1: yield x, y

def fill(im, pts, ramp, base, cx, cy, rx, ry):
    """flat base tone, light rim top-left, shadow band right/bottom, dark sel-out edge"""
    pts = set(pts)
    for x, y in pts:
        dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
        i = base
        if dx * 0.6 + dy * 0.8 > 0.55: i = base - 1
        elif dx * 0.6 + dy * 0.8 < -0.7: i = base + 1
        if any((x + a, y + b) not in pts for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): i = 0
        px(im, x, y, tone(ramp, i))
    return pts

def boy(eye="big", cloth="cloth_g", hat="songkok"):
    im = Image.new("RGBA", (T, T))
    for x in range(10, 22): px(im, x, 31, (0, 0, 0, 55))                  # ground shadow
    for x, y in ((12, 28), (13, 28), (18, 28), (19, 28), (12, 29), (13, 29), (18, 29), (19, 29)): px(im, x, y, tone("cloth_k", 2))
    for x in (11, 12, 13, 14, 17, 18, 19, 20): px(im, x, 30, tone("wood", 1))  # little shoes
    fill(im, ellipse(16, 24, 6.2, 4.8), cloth, 3, 16, 24, 6.2, 4.8)        # round body
    for x in range(14, 19): px(im, x, 20, tone(cloth, 4))                  # collar
    for x, y in ((15, 21), (16, 22), (17, 21)): px(im, x, y, tone(cloth, 1)) # V-neck
    for (x, y) in ((9, 24), (9, 25), (22, 24), (22, 25)): px(im, x, y, tone("skin", 3))  # hands
    head = fill(im, ellipse(16, 12.5, 9.6, 8.4), "skin", 3, 16, 12.5, 9.6, 8.4)
    for x, y in ((6, 13), (6, 14), (25, 13), (25, 14)): px(im, x, y, tone("skin", 2))   # ears
    for x in range(8, 24):                                                 # hair fringe under songkok
        for y in range(5, 8 if x % 3 else 9):
            if (x, y) in head: px(im, x, y, HAIR[1] if y < 7 else HAIR[0])
    for y in range(8, 12): px(im, 7, y, HAIR[0]); px(im, 24, y, HAIR[0])   # sideburns
    if hat == "songkok":
        for y in range(1, 7):
            for x in range(9, 23):
                i = 3 if y < 3 else 2 if x < 19 else 1
                if x in (9, 22) or y == 6: i = 0
                px(im, x, y, tone("cloth_k", i))
        for x in range(11, 14): px(im, x, 2, tone("cloth_k", 4))
    ey = 13
    if eye == "big":
        for ex in (11, 19):
            for dy in range(3):
                for dx in range(2): px(im, ex + dx, ey + dy, INK)
            px(im, ex, ey, (255, 255, 255))
    elif eye == "dot":
        for ex in (11, 19): px(im, ex, ey + 1, INK); px(im, ex + 1, ey + 1, INK); px(im, ex, ey + 2, INK); px(im, ex + 1, ey + 2, INK)
    elif eye == "happy":
        for ex in (10, 19): px(im, ex, ey + 2, INK); px(im, ex + 1, ey + 1, INK); px(im, ex + 2, ey + 2, INK)
    for x in (8, 9, 22, 23): px(im, x, 16, (236, 130, 140))                # blush
    if eye == "big": px(im, 15, 17, INK); px(im, 16, 17, INK)
    else: px(im, 14, 17, INK); px(im, 15, 18, INK); px(im, 16, 18, INK); px(im, 17, 17, INK)
    return im

if __name__ == "__main__":
    variants = [("A: big shiny eyes", boy("big")), ("B: dot eyes + smile", boy("dot")), ("C: happy closed eyes", boy("happy"))]
    sc, pad = 8, 20
    sheet = Image.new("RGBA", ((T * sc + pad) * 3 + 2 * T * 2, T * sc + 40), (96, 160, 70, 255)); d = ImageDraw.Draw(sheet)
    for i, (name, im) in enumerate(variants):
        sheet.alpha_composite(im.resize((T * sc, T * sc), Image.NEAREST), (i * (T * sc + pad), 30))
        d.text((i * (T * sc + pad) + 8, 8), name, fill=(255, 255, 255))
    x0 = 3 * (T * sc + pad)
    d.text((x0, 8), "in-game size", fill=(255, 255, 255))
    for i, (_, im) in enumerate(variants): sheet.alpha_composite(im.resize((T * 2, T * 2), Image.NEAREST), (x0 + (i % 2) * 64, 40 + (i // 2) * 80))
    sheet.save("_art/chars.png"); print("ok")
