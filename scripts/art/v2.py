"""v2 assets, all built from kit.py so they share palette, light and edges.
python scripts/art/v2.py preview  -> _art/v2-preview.png (day | night test scene)
"""
import math, random, sys, os
from PIL import Image
from kit import RAMPS, tone, px, blob, selout, noise_fill, shade_index, night

T = 32

def grass_tile(seed=0):
    r = random.Random(seed); im = Image.new("RGBA", (T, T))
    noise_fill(im, (0, 0, T, T), "grass", 2, r, 0.07)
    for _ in range(3):  # soft lighter patches
        cx, cy = r.randrange(T), r.randrange(T)
        for y in range(cy - 2, cy + 3):
            for x in range(cx - 3, cx + 4):
                if r.random() < 0.55: px(im, x % T, y % T, tone("grass", 3))
    for _ in range(3):  # tufts: dark base, lit tips
        x, y = r.randrange(2, T - 3), r.randrange(4, T - 1)
        for k, (dx, h) in enumerate(((-1, 2), (0, 4), (1, 3))):
            for j in range(h): px(im, x + dx, y - j, tone("grass", 1 if j == 0 else 3 if j < h - 1 else 4))
    return im

def path_tile(seed=1):
    r = random.Random(seed); im = Image.new("RGBA", (T, T))
    noise_fill(im, (0, 0, T, T), "dirt", 3, r, 0.12)
    for _ in range(3):
        blob(im, r.randrange(4, T - 4) + 0.5, r.randrange(5, T - 4) + 0.5, r.choice((2.6, 3.2)), "dirt", r, squash=0.6, bias=0.25)
    return im

def water_tile(frame=0, seed=2):
    r = random.Random(seed); im = Image.new("RGBA", (T, T), (*tone("water", 2), 255))
    for y in range(T):
        for x in range(T):
            w = math.sin((x + frame * 3) * 0.25 + (y // 4) * 2.1) + 0.6 * math.sin(x * 0.11 + y * 0.05)
            if y % 4 == 0 and w > 1.15: px(im, x, y, tone("water", 3))
            elif y % 6 == 3 and w < -1.25: px(im, x, y, tone("water", 1))
    for _ in range(3): px(im, r.randrange(T), r.randrange(T), tone("water", 4))
    return im

def tree(seed=3):
    """2x3 tiles: clustered canopy (back clusters darker), trunk with roots."""
    r = random.Random(seed); W, H = 64, 88; im = Image.new("RGBA", (W, H))
    for y in range(62, 82):  # trunk
        for x in range(27, 37):
            i = 1 if x < 29 else 3 if x < 31 else 2
            px(im, x, y, tone("wood", i if (y + x) % 7 else i - 1))
    for dx in (-5, 5):  # roots
        for k in range(5): px(im, 32 + dx + (k if dx > 0 else -k), 81 + k // 2, tone("wood", 1))
    clusters = [(32, 34, 22), (13, 42, 14), (51, 42, 14), (20, 24, 14), (44, 22, 14), (32, 13, 13), (22, 54, 12), (42, 55, 12), (32, 50, 15), (10, 32, 10), (54, 32, 10)]
    clusters.sort(key=lambda c: c[1])
    for cx, cy, rr in clusters: blob(im, cx, cy, rr, "leaf", r, bias=-0.18 if cy > 45 else 0.06 if cy < 26 else 0.0)
    for _ in range(40):  # leaf speckle highlights on the lit side
        x, y = r.randrange(8, 44), r.randrange(6, 40)
        if im.getpixel((x, y))[3]: px(im, x, y, tone("leaf", 4))
    return im

def bush(seed=4):
    r = random.Random(seed); im = Image.new("RGBA", (T, T))
    for cx, cy, rr in sorted([(10, 20, 8), (22, 20, 8), (16, 14, 8), (16, 22, 9)], key=lambda c: c[1]): blob(im, cx, cy, rr, "leaf", r)
    for x, y in ((9, 15), (20, 12), (24, 19)):
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)): px(im, x + dx, y + dy, tone("flower", 2 if dx + dy else 3))
    return im

def rock(seed=5):
    r = random.Random(seed); im = Image.new("RGBA", (T, T))
    blob(im, 15, 20, 10, "stone", r, squash=0.75); blob(im, 22, 23, 6, "stone", r, squash=0.8)
    for x in range(8, 20): px(im, x, 14 + (x % 3 == 0), tone("leaf", 3))  # moss cap
    return im

def lantern():
    im = Image.new("RGBA", (16, 48))
    for y in range(10, 48): px(im, 7, y, tone("wood", 1)); px(im, 8, y, tone("wood", 3))
    for y in range(4, 12):
        for x in range(4, 12): px(im, x, y, tone("glow", 3 if 5 < x < 10 and 5 < y < 10 else 1))
    for x in range(3, 13): px(im, x, 3, tone("wood", 1)); px(im, x, 12, tone("wood", 1))
    return im

def rumah(seed=6):
    """Rumah kampung in 3/4 top-down view: big gable roof seen from above, plank facade on stilts, verandah stairs."""
    r = random.Random(seed); W, H = 192, 160; im = Image.new("RGBA", (W, H))
    # stilts + shadow under the house
    for y in range(136, 156):
        for x in range(24, 168): px(im, x, y, (40, 70, 60, 110))
    for sx in (28, 60, 96, 132, 160):
        for y in range(128, 156):
            for x in range(sx, sx + 5): px(im, x, y, tone("wood", 1 if x == sx else 2))
    # facade: vertical planks
    for y in range(78, 132):
        for x in range(20, 172):
            plank = (x - 20) // 6
            i = 2 + (plank % 2) if (x - 20) % 6 else 1
            if y > 124: i = 1
            px(im, x, y, tone("wood", i))
    # windows with shutters (glow later at night)
    for wx in (36, 132):
        for y in range(88, 112):
            for x in range(wx, wx + 22): px(im, x, y, tone("glow", 0) if 2 < x - wx < 19 and 2 < y - 88 < 21 else tone("wood", 0))
        for y in range(88, 112): px(im, wx + 10, y, tone("wood", 0)); px(im, wx + 11, y, tone("wood", 0))
    # door + stairs
    for y in range(90, 132):
        for x in range(86, 106): px(im, x, y, tone("wood", 1 if x in (86, 105) else 0 if y < 92 else 1 if (y // 6) % 2 else 2))
    for k in range(4):
        for x in range(82 - k * 2, 110 + k * 2): px(im, x, 132 + k * 6, tone("wood", 3)); px(im, x, 133 + k * 6, tone("wood", 1))
    # roof: two slopes seen from above, ridge line, eaves overhang, banded zinc/attap
    for y in range(4, 82):
        t = (y - 4) / 78
        inset = int(46 * (1 - t))
        for x in range(8 + inset, W - 8 - inset):
            band = (y // 5) % 2
            left = x < W // 2
            i = (3 if left else 2) - band
            if y > 74: i = 0  # eave shadow line
            if x in (8 + inset, W - 9 - inset): i = 0
            px(im, x, y, tone("roof", i))
    for x in range(54, 138): px(im, x, 4, tone("roof", 4)); px(im, x, 5, tone("roof", 3))
    # gable ornament (tebar layar) as a lighter triangle
    for x in range(56, 136):
        if x % 6 == 0:
            for y in range(1, 5): px(im, x, y, tone("wood", 3))
    return im

def boy():
    """32x32 chibi: big sphere-shaded head, songkok, baju melayu. Same kit, same light."""
    r = random.Random(7); im = Image.new("RGBA", (T, T))
    for y in range(26, 31):  # legs + feet
        for x in (12, 13, 14, 18, 19, 20): px(im, x, y, tone("cloth_k", 1 if x in (12, 18) else 2))
    for x in (11, 12, 13, 14, 18, 19, 20, 21): px(im, x, 31, tone("wood", 0))
    for y in range(17, 27):  # body
        for x in range(10, 23):
            i = 3 if x < 14 else 2 if x < 20 else 1
            if x in (10, 22) or y == 26: i = 0
            px(im, x, y, tone("cloth_g", i))
    for y in range(18, 25): px(im, 8, y, tone("cloth_g", 2)); px(im, 9, y, tone("cloth_g", 2)); px(im, 23, y, tone("cloth_g", 1)); px(im, 24, y, tone("cloth_g", 1))
    px(im, 8, 25, tone("skin", 3)); px(im, 9, 25, tone("skin", 2)); px(im, 23, 25, tone("skin", 2)); px(im, 24, 25, tone("skin", 1))
    for x in range(14, 19): px(im, x, 17, tone("cloth_g", 4))  # collar
    blob(im, 16, 11, 8, "skin", r, squash=0.85)
    for y in range(1, 7):  # songkok
        for x in range(9, 24):
            i = 3 if y < 3 else 2
            if x in (9, 23) or y == 6: i = 0
            px(im, x, y, tone("cloth_k", i))
    for ex in (12, 19):  # eyes
        px(im, ex, 11, (30, 24, 36)); px(im, ex, 12, (30, 24, 36)); px(im, ex + 1, 11, (30, 24, 36)); px(im, ex + 1, 12, (30, 24, 36)); px(im, ex, 11, (250, 250, 250))
    px(im, 9, 14, tone("flower", 2)); px(im, 23, 14, tone("flower", 2))  # blush
    return im

def scene():
    W, H = 16 * T, 10 * T; im = Image.new("RGBA", (W, H))
    for y in range(0, H, T):
        for x in range(0, W, T): im.alpha_composite(grass_tile(x * 7 + y), (x, y))
    for x in range(0, W, T): im.alpha_composite(path_tile(x), (x, 6 * T))
    for y in range(6 * T, H, T): im.alpha_composite(path_tile(y + 3), (9 * T, y))
    for y in range(T, 3 * T, T):
        for x in range(12 * T, 16 * T, T): im.alpha_composite(water_tile(0, x + y), (x, y))
    im.alpha_composite(rumah(), (1 * T, 0))
    for (x, y, s) in ((7 * T, -2, 3), (13 * T + 10, 3 * T + 8, 9), (1 * T, 6 * T + 20, 5)): im.alpha_composite(tree(s), (x, y))
    for (x, y, s) in ((11 * T, 4 * T, 1), (6 * T + 12, 4 * T + 18, 2), (12 * T, 7 * T + 8, 3)): im.alpha_composite(bush(s), (x, y))
    im.alpha_composite(rock(), (15 * T, 7 * T)); im.alpha_composite(rock(8), (4 * T, 8 * T + 6))
    im.alpha_composite(lantern(), (8 * T + 6, 4 * T + 6))
    im.alpha_composite(boy(), (9 * T, 6 * T + 4))
    lights = [(8 * T + 14, 4 * T + 14, 70), (1 * T + 47, 100, 60), (1 * T + 143, 100, 60)]
    return im, lights

if __name__ == "__main__":
    os.makedirs("_art", exist_ok=True)
    day, lights = scene(); nt = night(day, lights)
    sheet = Image.new("RGBA", (day.width * 2 + 8, day.height), (0, 0, 0, 255))
    sheet.alpha_composite(day, (0, 0)); sheet.alpha_composite(nt, (day.width + 8, 0))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save("_art/v2-preview.png")
    print("ok")
