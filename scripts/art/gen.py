"""Pixel-art generator for Act 1. Everything is drawn from code: no third-party art.

python scripts/art/gen.py preview   -> _art/preview.png (3 style options side by side)
python scripts/art/gen.py build <A|B|C> -> public/assets/*.png for the chosen style
"""
import random, sys, os
from PIL import Image

T = 16  # native tile size; the game scales it up

# ---------- styles ----------
STYLES = {
    "A": {  # Warm kampung: saturated, dark outlines
        "name": "A · Warm kampung",
        "outline": (34, 24, 30), "skin": (232, 178, 132), "skin2": (196, 138, 98), "eye": (34, 24, 30),
        "grass": [(98, 168, 82), (86, 152, 72), (112, 184, 92)], "path": [(214, 176, 118), (196, 158, 102), (228, 194, 140)],
        "tree": [(46, 110, 64), (62, 138, 78), (30, 82, 48)], "trunk": (110, 72, 44),
        "water": [(58, 134, 200), (88, 164, 224), (196, 232, 250)],
        "roof": [(176, 64, 52), (140, 46, 40)], "wall": [(236, 214, 168), (206, 182, 136)], "wood": (128, 84, 52),
        "flower": [(250, 214, 226), (250, 236, 120)],
        "songkok": (30, 30, 36), "baju": (46, 150, 110), "baju2": (32, 118, 86), "pants": (60, 60, 92), "feet": (40, 30, 30),
        "white": (244, 240, 228), "robe": (220, 210, 186), "robe2": (186, 174, 150), "tudung": (236, 122, 138), "kurung": (126, 92, 182), "kurung2": (98, 70, 150),
        "shade": True,
    },
    "B": {  # Soft pastel: no black outline, gentle colours
        "name": "B · Soft pastel",
        "outline": None, "skin": (246, 204, 170), "skin2": (226, 176, 142), "eye": (70, 56, 70),
        "grass": [(170, 214, 150), (158, 202, 140), (182, 224, 162)], "path": [(238, 218, 180), (226, 204, 166), (246, 230, 198)],
        "tree": [(116, 178, 132), (140, 200, 150), (96, 152, 112)], "trunk": (168, 128, 96),
        "water": [(140, 196, 232), (168, 214, 240), (232, 246, 252)],
        "roof": [(232, 140, 128), (210, 116, 106)], "wall": [(252, 240, 216), (236, 220, 192)], "wood": (190, 146, 108),
        "flower": [(255, 236, 244), (255, 244, 170)],
        "songkok": (80, 80, 100), "baju": (122, 196, 170), "baju2": (100, 172, 146), "pants": (130, 140, 180), "feet": (120, 100, 100),
        "white": (255, 252, 244), "robe": (240, 232, 214), "robe2": (220, 210, 188), "tudung": (250, 178, 190), "kurung": (190, 166, 226), "kurung2": (168, 142, 206),
        "shade": True,
    },
    "C": {  # 4-tone handheld: limited palette, very retro
        "name": "C · 4-tone retro",
        "outline": (24, 40, 36), "skin": (180, 206, 140), "skin2": (110, 150, 96), "eye": (24, 40, 36),
        "grass": [(140, 176, 104), (140, 176, 104), (110, 150, 96)], "path": [(196, 220, 160), (180, 206, 140), (196, 220, 160)],
        "tree": [(60, 96, 72), (110, 150, 96), (24, 40, 36)], "trunk": (24, 40, 36),
        "water": [(60, 96, 72), (110, 150, 96), (196, 220, 160)],
        "roof": [(60, 96, 72), (24, 40, 36)], "wall": [(196, 220, 160), (140, 176, 104)], "wood": (60, 96, 72),
        "flower": [(196, 220, 160), (196, 220, 160)],
        "songkok": (24, 40, 36), "baju": (60, 96, 72), "baju2": (24, 40, 36), "pants": (24, 40, 36), "feet": (24, 40, 36),
        "white": (196, 220, 160), "robe": (196, 220, 160), "robe2": (140, 176, 104), "tudung": (110, 150, 96), "kurung": (60, 96, 72), "kurung2": (24, 40, 36),
        "shade": False,
    },
}

# ---------- characters (16x16 grids) ----------
BODY = [
    "....obbbbbbo....",
    "...obbbbbbbbo...",
    "...osbbbbbbso...",
    "....oBBBBBBo....",
    "....oppppppo....",
    "....oppooppo....",
    "....offooffo....",
    "................",
]
FACE = ["....osssssso....", "....osesseso....", "....osssssso....", ".....oSSSSo....."]

def boy():
    return ["................", ".....oooooo.....", "....okkkkkko....", "....okkkkkko...."] + FACE + BODY

def elder():
    head = ["................", ".....oooooo.....", "....owwwwwwo....", "....osssssso....", "....osesseso....", "....owsssswo....", "....owwwwwwo....", ".....owwwwo....."]
    body = ["....orrrrrro....", "...orrrrrrrro...", "...osrrrrrrso...", "....oRRRRRRo....", "....orrrrrro....", "....orrrrrro....", "....offooffo....", "................"]
    return head + body

def girl():
    head = ["................", ".....oooooo.....", "....otttttto....", "...otssssssto...", "...otsessesto...", "...otssssssto...", "...ottSSSSttto..".replace("ttto..", "tto..."), "...otttttttto..."]
    body = ["...oggggggggo...", "...osggggggso...", "....oGGGGGGo....", "....oggggggo....", "....oggggggo....", "....oggggggo....", "....offooffo....", "................"]
    return head + body

def man():  # adult with kopiah and baju melayu
    return ["................", ".....oooooo.....", "....owwwwwwo...."] + ["....osssssso....", "....osesseso....", "....osssssso....", "....oSssssSo....", ".....oSSSSo....."] + BODY

def sprite(grid, S, clothes=None):
    clothes = clothes or {}
    pal = {
        "o": S["outline"], "s": S["skin"], "S": S["skin2"] if S["shade"] else S["skin"], "e": S["eye"],
        "k": S["songkok"], "b": clothes.get("b", S["baju"]), "B": clothes.get("B", S["baju2"]) if S["shade"] else clothes.get("b", S["baju"]),
        "p": S["pants"], "f": S["feet"], "w": S["white"], "r": S["robe"], "R": S["robe2"] if S["shade"] else S["robe"],
        "t": S["tudung"], "g": S["kurung"], "G": S["kurung2"] if S["shade"] else S["kurung"],
    }
    im = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    for y, row in enumerate(grid):
        for x, c in enumerate(row[:T]):
            if c == "." or c == " ": continue
            col = pal.get(c)
            if col is None:  # no-outline style: outline pixels become a darker tone of their neighbour, or vanish
                continue
            im.putpixel((x, y), col + (255,))
    return im

# ---------- tiles ----------
def tile_noise(cols, seed, density=0.18):
    r = random.Random(seed); im = Image.new("RGBA", (T, T), cols[0] + (255,))
    for y in range(T):
        for x in range(T):
            v = r.random()
            if v < density / 2: im.putpixel((x, y), cols[1] + (255,))
            elif v < density: im.putpixel((x, y), cols[2] + (255,))
    return im

def grass(S, seed=1):
    im = tile_noise(S["grass"], seed, 0.14)
    r = random.Random(seed + 7)
    for _ in range(3):  # little grass tufts
        x, y = r.randrange(1, T - 2), r.randrange(2, T - 1)
        for dx, dy in ((0, 0), (1, -1), (2, 0)): im.putpixel((x + dx, y + dy), S["grass"][1] + (255,))
    return im

def path(S, seed=2):
    im = tile_noise(S["path"], seed, 0.2)
    r = random.Random(seed + 3)
    for _ in range(2):
        x, y = r.randrange(1, T - 2), r.randrange(1, T - 2)
        im.putpixel((x, y), S["path"][1] + (255,)); im.putpixel((x + 1, y), S["path"][1] + (255,))
    return im

def tree(S):
    im = grass(S, 5); o = S["outline"]; c0, c1, c2 = S["tree"]
    for y in range(T):
        for x in range(T):
            dx, dy = x - 7.5, y - 6.5
            d = (dx * dx + dy * dy) ** 0.5
            if d < 6.2: im.putpixel((x, y), (c1 if (dx + dy) < -2 and S["shade"] else c0) + (255,))
            elif d < 7.2 and o: im.putpixel((x, y), o + (255,))
    for y in range(12, 15):
        for x in (7, 8): im.putpixel((x, y), S["trunk"] + (255,))
    if S["shade"]:
        for x, y in ((5, 9), (9, 10), (11, 7)): im.putpixel((x, y), c2 + (255,))
    return im

def water(S, frame=0):
    im = Image.new("RGBA", (T, T), S["water"][0] + (255,))
    for y in (4, 11):
        for x in range(T):
            if (x + frame * 2 + (y // 4)) % 8 in (0, 1, 2): im.putpixel((x, y), S["water"][1] + (255,))
    for x, y in ((3, 7), (12, 2), (9, 13)): im.putpixel((x, y), S["water"][2] + (255,))
    return im

def flower(S):
    im = grass(S, 9)
    for (x, y), c in (((4, 5), 0), ((11, 9), 1), ((6, 12), 0)):
        col = S["flower"][c]
        for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)): im.putpixel((x + dx, y + dy), col + (255,))
        im.putpixel((x, y), S["flower"][1 - c] + (255,))
    return im

def house(S, w=6, h=4):
    """A whole kampung house (rumah kampung on stilts look), w x h tiles."""
    W, H = w * T, h * T; im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); o = S["outline"]
    roof_h = H // 2
    for y in range(roof_h):  # pitched roof
        inset = max(0, (roof_h - y) * W // (roof_h * 6))
        for x in range(inset, W - inset):
            col = S["roof"][0] if (y // 3) % 2 == 0 or not S["shade"] else S["roof"][1]
            if o and (x in (inset, W - inset - 1) or y == 0): col = o
            im.putpixel((x, y), col + (255,))
    for y in range(roof_h, H - 4):  # walls
        for x in range(4, W - 4):
            col = S["wall"][0] if (x // 4) % 2 == 0 or not S["shade"] else S["wall"][1]
            if o and (x in (4, W - 5) or y == H - 5): col = o
            im.putpixel((x, y), col + (255,))
    for y in range(H - 4, H):  # stilts
        for x in (8, W // 2, W - 9): im.putpixel((x, y), S["wood"] + (255,)); im.putpixel((x + 1, y), S["wood"] + (255,))
    dx = W // 2 - 4  # door
    for y in range(roof_h + 4, H - 5):
        for x in range(dx, dx + 8): im.putpixel((x, y), S["wood"] + (255,))
    for wx in (12, W - 24):  # windows
        for y in range(roof_h + 5, roof_h + 11):
            for x in range(wx, wx + 10):
                im.putpixel((x, y), (S["water"][2] if (x - wx) not in (4, 5) else S["wood"]) + (255,))
    return im


# ---------- interiors + masjid ----------
def floor(S, seed=11):
    im = Image.new("RGBA", (T, T), S["wall"][1] + (255,))
    for y in range(T):
        for x in range(T):
            if y % 4 == 3: im.putpixel((x, y), S["wood"] + (255,))
            elif (x + (y // 4) * 5) % 9 == 0: im.putpixel((x, y), S["wall"][0] + (255,))
    return im

def wall(S):
    im = Image.new("RGBA", (T, T), S["wall"][0] + (255,))
    for y in range(T):
        for x in range(T):
            if y >= 12: im.putpixel((x, y), S["wood"] + (255,))
            elif y == 11 and S["outline"]: im.putpixel((x, y), S["outline"] + (255,))
            elif (x % 8 == 0) and y < 11: im.putpixel((x, y), S["wall"][1] + (255,))
    return im

def carpet(S):
    g, g2, gold = (46, 120, 86), (34, 96, 68), (226, 190, 92)
    im = Image.new("RGBA", (T, T), g + (255,))
    for y in range(T):
        for x in range(T):
            if x in (0, T - 1): im.putpixel((x, y), gold + (255,))
            elif 3 <= x <= 12 and 2 <= y <= 13:
                # little arch (prayer niche) on every rug
                cx, top = 7.5, 6
                inside = (y >= top and 4 <= x <= 11) or ((x - cx) ** 2 + (y - top) ** 2 <= 12 and y < top)
                if inside: im.putpixel((x, y), g2 + (255,))
    return im

def mihrab(S):
    im = wall(S); gold = (226, 190, 92)
    for y in range(2, 12):
        for x in range(4, 12):
            cx, top = 7.5, 5
            if (y >= top) or ((x - cx) ** 2 + (y - top) ** 2 <= 12):
                im.putpixel((x, y), ((46, 120, 86) if 5 <= x <= 10 and y >= 4 else gold) + (255,))
    return im

def masjid(S, w=6, h=4):
    W, H = w * T, h * T; im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); o = S["outline"]
    white, white2, green, green2, gold = (246, 244, 236), (214, 210, 198), (46, 150, 110), (32, 118, 86), (236, 196, 84)
    body_top = H // 2 - 2
    for y in range(body_top, H):  # body
        for x in range(4, W - 4):
            col = white if (x // 6) % 2 == 0 else white2
            if o and (x in (4, W - 5) or y in (body_top, H - 1)): col = o
            im.putpixel((x, y), col + (255,))
    cx, r = W // 2, 18  # dome
    for y in range(body_top - r, body_top + 1):
        for x in range(cx - r, cx + r + 1):
            d = ((x - cx) ** 2 + (y - body_top) ** 2) ** 0.5
            if d <= r - 1: im.putpixel((x, y), (green if x < cx + 4 else green2) + (255,))
            elif d <= r and o: im.putpixel((x, y), o + (255,))
    for y in range(body_top - r - 6, body_top - r):  # finial
        im.putpixel((cx, y), gold + (255,))
    for x, y in ((cx - 2, body_top - r - 8), (cx - 1, body_top - r - 9), (cx + 1, body_top - r - 9), (cx + 2, body_top - r - 8), (cx, body_top - r - 9)):
        im.putpixel((x, y), gold + (255,))
    for mx in (6, W - 10):  # minarets
        for y in range(6, body_top):
            for x in range(mx, mx + 4): im.putpixel((x, y), (white if x < mx + 3 else white2) + (255,))
        for x in range(mx - 1, mx + 5): im.putpixel((x, 5), green + (255,)); im.putpixel((x, 4), green2 + (255,))
    for ax in (16, W // 2 - 6, W - 28):  # arches; the middle one is the door
        aw = 12
        for y in range(body_top + 10, H - 1):
            for x in range(ax, ax + aw):
                cxa, top = ax + aw / 2 - 0.5, body_top + 16
                if y >= top or ((x - cxa) ** 2 + (y - top) ** 2 <= (aw / 2) ** 2):
                    im.putpixel((x, y), ((110, 72, 44) if ax == W // 2 - 6 else (120, 190, 220)) + (255,))
    return im


# ---------- walk-cycle sheets ----------
# 9 frames per character: down(idle, stepA, stepB), up(...), side(...) facing right. The game flips side frames for left.
HAIR = {"boy": "k", "elder": "w", "girl": "t", "man": "k"}
FEET_A, FEET_B = "....offo.ooo....", "....ooo.offo...."

def legs(grid, which):
    g = list(grid)
    if which == 1: g[14] = FEET_A
    if which == 2: g[14] = FEET_B
    if which:  # swing the hands a little
        for i, row in enumerate(g):
            if "osb" in row or "osr" in row or "osg" in row:
                g[i] = row.replace("os", "o" + ("b" if "b" in row else "r" if "r" in row else "g"), 1) if which == 1 else row[::-1].replace("os", "o" + ("b" if "b" in row else "r" if "r" in row else "g"), 1)[::-1]
                break
    return g

def back(grid, hair):
    g = list(grid)
    for i in range(1, 8):
        g[i] = "".join(hair if c in "seS" else c for c in g[i])
    return g

def side(grid):
    g = list(grid)
    for i in range(1, 8):
        if "e" in g[i]:
            row = g[i].replace("e", "s")
            last = max(j for j, c in enumerate(row) if c == "s")
            g[i] = row[:last - 1] + "e" + row[last:]
    return g

def sheet(grid_fn, kind, S, clothes=None):
    base = grid_fn()
    views = [base, back(base, HAIR[kind]), side(base)]
    im = Image.new("RGBA", (T * 9, T), (0, 0, 0, 0))
    for v, view in enumerate(views):
        for f in range(3):
            fr = sprite(legs(view, f), S, clothes)
            if f: fr = fr.transform(fr.size, Image.AFFINE, (1, 0, 0, 0, 1, 1))  # 1px bob on steps
            im.alpha_composite(fr, (T * (v * 3 + f), 0))
    return im

# ---------- preview ----------
def scene(S, cols=18, rows=11):
    im = Image.new("RGBA", (cols * T, rows * T))
    g = [grass(S, i) for i in range(4)]; p = path(S)
    for y in range(rows):
        for x in range(cols):
            t = p if y == 6 or x == 9 else g[(x * 7 + y * 3) % 4]
            im.alpha_composite(t, (x * T, y * T))
    for x, y in ((0, 0), (1, 0), (0, 1), (17, 3), (16, 9), (3, 9)): im.alpha_composite(tree(S), (x * T, y * T))
    for x, y in ((12, 1), (13, 1), (14, 1), (12, 2), (13, 2), (14, 2), (15, 1), (15, 2)): im.alpha_composite(water(S), (x * T, y * T))
    for x, y in ((5, 8), (7, 2), (13, 8)): im.alpha_composite(flower(S), (x * T, y * T))
    im.alpha_composite(house(S), (2 * T, 1 * T))
    im.alpha_composite(sprite(boy(), S), (9 * T, 7 * T))
    im.alpha_composite(sprite(elder(), S), (11 * T, 5 * T))
    im.alpha_composite(sprite(girl(), S), (6 * T, 7 * T))
    im.alpha_composite(sprite(man(), S, {"b": S["robe2"], "B": S["wood"]}), (13 * T, 7 * T))
    return im

def preview(out="_art/preview.png", scale=3):
    from PIL import ImageDraw
    panels = [scene(STYLES[k]).resize((18 * T * scale, 11 * T * scale), Image.NEAREST) for k in "ABC"]
    pw, ph = panels[0].size; pad = 40
    sheet = Image.new("RGBA", (pw, (ph + pad) * 3), (20, 20, 24, 255)); d = ImageDraw.Draw(sheet)
    for i, (k, p) in enumerate(zip("ABC", panels)):
        d.text((10, i * (ph + pad) + 12), STYLES[k]["name"], fill=(255, 255, 255))
        sheet.alpha_composite(p, (0, i * (ph + pad) + pad))
    os.makedirs(os.path.dirname(out), exist_ok=True); sheet.save(out); print(out)

def build(k, out="public/assets"):
    S = STYLES[k]; os.makedirs(out, exist_ok=True)
    assets = {"player": sprite(boy(), S), "elder": sprite(elder(), S), "girl": sprite(girl(), S), "man": sprite(man(), S, {"b": S["robe2"], "B": S["wood"]}),
              "grass": grass(S), "path": path(S), "floor": floor(S), "wall": wall(S), "carpet": carpet(S), "mihrab": mihrab(S), "masjid": masjid(S), "tree": tree(S), "water": water(S), "flower": flower(S), "house": house(S)}
    sheets = {"player": (boy, "boy", None), "elder": (elder, "elder", None), "girl": (girl, "girl", None), "man": (man, "man", {"b": S["robe2"], "B": S["wood"]})}
    for name, (fn, kind, cl) in sheets.items(): sheet(fn, kind, S, cl).save(f"{out}/{name}-walk.png")
    for name, im in assets.items(): im.save(f"{out}/{name}.png")
    print("built", k, list(assets))

if __name__ == "__main__":
    if sys.argv[1] == "preview": preview()
    else: build(sys.argv[2])
