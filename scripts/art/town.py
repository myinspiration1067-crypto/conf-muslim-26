"""Town assets for the Act 1 layout (style A, same palette/outline as gen.py).
python scripts/art/town.py  -> public/assets/<name>.png + <char>-walk.png, preview _art/town.png
"""
import os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from gen import STYLES, T, sprite, sheet, boy, girl, man, elder, house

S = STYLES["A"]; O = S["outline"] + (255,)
def C(c): return tuple(c) + (255,) if len(c) == 3 else c

def canvas(w, h): return Image.new("RGBA", (w * T, h * T), (0, 0, 0, 0))
def rect(im, x0, y0, x1, y1, col, edge=True):
    for y in range(y0, y1):
        for x in range(x0, x1):
            e = edge and (x in (x0, x1 - 1) or y in (y0, y1 - 1))
            im.putpixel((x, y), O if e else C(col))
def px(im, x, y, col):
    if 0 <= x < im.width and 0 <= y < im.height: im.putpixel((x, y), C(col))

WOOD, WOOD2 = (128, 84, 52), (98, 62, 38)
RED, WHITE, GREEN, BLUE, YEL = (196, 62, 52), (244, 240, 228), (46, 150, 110), (70, 110, 190), (240, 200, 80)

# ---------- buildings ----------
def warung():  # 3x2 stall, striped awning
    im = canvas(3, 2); W, H = im.size
    for y in range(0, 10):
        for x in range(1, W - 1):
            px(im, x, y, RED if (x // 4) % 2 else WHITE)
    for x in range(1, W - 1): px(im, x, 0, O[:3]); px(im, x, 9, O[:3])
    for x in range(1, W - 1, 4): px(im, x, 10, RED if (x // 4) % 2 else WHITE)
    for y in range(10, H): px(im, 3, y, WOOD2); px(im, W - 4, y, WOOD2)
    rect(im, 2, 18, W - 2, H, WOOD)
    for x in range(4, W - 4, 2): px(im, x, 20, WOOD2)
    for x, c in ((8, (250, 250, 240)), (14, (90, 160, 80)), (22, (230, 120, 60)), (30, (250, 250, 240)), (38, YEL)):  # bungkus nasi lemak + kuih on the counter
        rect(im, x, 15, x + 5, 19, c)
    return im

def kedai():  # 4x3 grocery shopfront
    im = canvas(4, 3); W, H = im.size
    rect(im, 1, 6, W - 1, H, (236, 214, 168))
    rect(im, 0, 0, W, 8, GREEN)
    for x in range(6, W - 6, 3):
        for y in range(2, 6): px(im, x, y, YEL if y in (2, 5) else WHITE)  # sign lettering blocks
    for y in range(8, 13):
        for x in range(1, W - 1): px(im, x, y, GREEN if (x // 5) % 2 else WHITE)
    rect(im, 4, 16, 22, 34, (190, 228, 246))   # window
    rect(im, 26, 18, 38, H, WOOD)            # door
    rect(im, 42, 16, 60, 34, (190, 228, 246))
    for x, c in ((6, RED), (11, YEL), (16, GREEN), (44, BLUE), (50, RED), (55, YEL)):  # goods in windows
        rect(im, x, 26, x + 4, 33, c)
    rect(im, 2, 38, 22, H - 1, WOOD2)        # crates out front
    for x in range(4, 20, 4): rect(im, x, 40, x + 3, 44, (230, 120, 60) if x % 8 else (120, 180, 70), edge=False)
    return im

def sekolah():  # 5x4 school
    im = canvas(5, 4); W, H = im.size
    rect(im, 2, 22, W - 2, H, WHITE)
    for y in range(8, 24):
        inset = (24 - y) // 2
        for x in range(inset, W - inset): px(im, x, y, O[:3] if y == 8 or x in (inset, W - inset - 1) else (176, 64, 52) if (y // 3) % 2 else (150, 50, 44))
    for y in range(0, 10): px(im, W // 2, y, (90, 90, 90))
    rect(im, W // 2 + 1, 0, W // 2 + 9, 5, RED, edge=False)  # flag
    for x in range(W // 2 + 1, W // 2 + 9): px(im, x, 5, WHITE); px(im, x, 6, WHITE)
    for wx in range(6, W - 10, 12):
        if abs(wx - W // 2) < 10: continue
        rect(im, wx, 30, wx + 9, 40, (190, 228, 246))
    rect(im, W // 2 - 6, 40, W // 2 + 6, H, BLUE)
    rect(im, 6, 25, W - 6, 29, (60, 90, 160), edge=False)  # name band
    return im

def padang():  # 6x4 football field
    im = canvas(6, 4); W, H = im.size
    for y in range(H):
        for x in range(W): px(im, x, y, (92, 170, 80) if (x // 8) % 2 else (80, 154, 70))
    for x in range(2, W - 2): px(im, x, 2, WHITE); px(im, x, H - 3, WHITE)
    for y in range(2, H - 2): px(im, 2, y, WHITE); px(im, W - 3, y, WHITE); px(im, W // 2, y, WHITE)
    for a in range(0, 360, 8):
        import math
        px(im, int(W // 2 + 9 * math.cos(math.radians(a))), int(H // 2 + 9 * math.sin(math.radians(a))), WHITE)
    for gx in (2, W - 7):
        for y in range(H // 2 - 8, H // 2 + 8): px(im, gx + (0 if gx == 2 else 4), y, (220, 220, 220))
    return im

def wakaf():  # 3x2 open hut
    im = canvas(3, 2); W, H = im.size
    for y in range(0, 14):
        inset = max(0, 12 - y)
        for x in range(inset, W - inset): px(im, x, y, O[:3] if y == 0 or x in (inset, W - inset - 1) or y == 13 else (176, 64, 52) if (y // 3) % 2 else (140, 46, 40))
    for x in (4, W - 6):
        for y in range(14, H): px(im, x, y, WOOD); px(im, x + 1, y, WOOD2)
    rect(im, 3, 22, W - 3, 27, WOOD)
    return im

def house2():  # Nana's house: same build, blue roof
    S2 = dict(S, roof=[(66, 104, 168), (50, 82, 140)], wall=[(246, 232, 200), (220, 204, 170)])
    return house(S2)

# ---------- props (1 tile unless noted) ----------
def board(col=(60, 120, 80)):
    im = canvas(1, 1); rect(im, 1, 1, 15, 10, col)
    for y in (3, 5, 7): 
        for x in range(3, 13): px(im, x, y, WHITE if x % 4 else col)
    for y in range(10, 16): px(im, 3, y, WOOD); px(im, 12, y, WOOD)
    return im
def sign():
    im = canvas(1, 1); rect(im, 2, 2, 14, 8, WOOD)
    for x in range(4, 12): px(im, x, 5, (240, 220, 170))
    for y in range(8, 16): px(im, 7, y, WOOD2); px(im, 8, y, WOOD)
    return im
def bike():
    im = canvas(1, 1)
    import math
    for cx in (4, 12):
        for a in range(0, 360, 30): px(im, int(cx + 3 * math.cos(math.radians(a))), int(11 + 3 * math.sin(math.radians(a))), O[:3])
    for x in range(4, 13): px(im, x, 8, RED)
    for i in range(4): px(im, 8 - i, 8 + i, RED)
    rect(im, 10, 3, 15, 7, (200, 170, 110))  # basket
    px(im, 12, 4, YEL); px(im, 13, 4, YEL)   # torchlight inside
    return im
def bench():
    im = canvas(1, 1); rect(im, 0, 6, 16, 10, WOOD)
    for x in (2, 13): 
        for y in range(10, 15): px(im, x, y, WOOD2)
    return im
def cat():
    im = canvas(1, 1); g = ["................", "................", "................", "................", "................", "................",
        "...o...o........", "..oyo.oyo.......", "..oyyyyyo.......", "..oyeyeyo....oo.", "..oyyyyyoooooyo.", "...ooyyyyyyyyo..",
        "....oyyyyyyyyo..", "....oyoyooyoyo..", "....oo.oo.oo.o..", "................"]
    for y, r in enumerate(g):
        for x, c in enumerate(r):
            if c == "o": px(im, x, y, O[:3])
            elif c == "y": px(im, x, y, (236, 160, 70))
            elif c == "e": px(im, x, y, (40, 30, 30))
    return im
def chicken():
    im = canvas(1, 1); g = ["................", "................", "................", "................", "......oo........", ".....orro.......",
        "....owwwo.......", "...yowewo.......", "....owwwooo.....", "....owwwwwwo....", "....owwwwwwwo...", ".....owwwwwo....",
        "......ooooo.....", ".......y.y......", "......yy.yy.....", "................"]
    for y, r in enumerate(g):
        for x, c in enumerate(r):
            col = {"o": O[:3], "r": RED, "w": WHITE, "y": YEL, "e": (30, 30, 30)}.get(c)
            if col: px(im, x, y, col)
    return im
def lamp():
    im = canvas(1, 2)
    for y in range(6, 32): px(im, 7, y, (70, 70, 80)); px(im, 8, y, (90, 90, 100))
    rect(im, 4, 1, 12, 7, YEL); rect(im, 5, 29, 11, 32, (70, 70, 80))
    return im
def mailbox():
    im = canvas(1, 1); rect(im, 3, 3, 13, 9, RED)
    for y in range(9, 16): px(im, 7, y, WOOD); px(im, 8, y, WOOD2)
    return im
def motor():
    im = canvas(1, 1)
    for cx in (3, 12):
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if dx * dx + dy * dy <= 5: px(im, cx + dx, 12 + dy, O[:3] if dx * dx + dy * dy > 2 else (120, 120, 120))
    rect(im, 3, 7, 13, 11, BLUE); rect(im, 5, 5, 10, 8, (40, 40, 50))
    for y in range(3, 8): px(im, 13, y, (90, 90, 90))
    return im
def tall_tree(kind):
    im = canvas(1, 2)
    for y in range(12, 32): px(im, 7, y, (140, 100, 60) if kind == "coconut" else (110, 150, 60)); px(im, 8, y, (110, 76, 44) if kind == "coconut" else (90, 130, 50))
    leaf, leaf2 = ((60, 150, 70), (40, 110, 50)) if kind == "coconut" else ((110, 180, 70), (80, 150, 60))
    import math
    for a in range(0, 360, 45):
        for r in range(1, 9 if kind == "coconut" else 7):
            x = int(8 + r * math.cos(math.radians(a))); y = int(10 + r * math.sin(math.radians(a)) * 0.6 + (r * r) // 12)
            px(im, x, y, leaf if r % 2 else leaf2); px(im, x, y + 1, leaf2)
    if kind == "coconut":
        for x, y in ((6, 11), (9, 11), (8, 12)): px(im, x, y, (120, 80, 40))
    else:
        for y in range(14, 20): px(im, 10, y, YEL); px(im, 11, y, YEL)
    return im
def clothesline():  # 2x1
    im = canvas(2, 1); W = im.width
    for y in range(2, 16): px(im, 1, y, WOOD); px(im, W - 2, y, WOOD)
    for x in range(1, W - 1): px(im, x, 3, (200, 200, 200))
    for x0, c in ((4, BLUE), (12, (236, 122, 138)), (20, YEL)):
        rect(im, x0, 4, x0 + 6, 11, c)
    return im
def bed():  # 1x2
    im = canvas(1, 2); rect(im, 1, 1, 15, 31, WOOD); rect(im, 2, 3, 14, 30, (230, 230, 240), edge=False)
    rect(im, 3, 3, 13, 9, WHITE); rect(im, 2, 12, 14, 30, (90, 140, 200), edge=False)
    return im
def table():
    im = canvas(1, 1); rect(im, 1, 4, 15, 10, WOOD)
    for x in (2, 13):
        for y in range(10, 15): px(im, x, y, WOOD2)
    rect(im, 5, 1, 11, 5, (250, 250, 240))  # bungkus nasi lemak on the table
    px(im, 7, 2, (90, 160, 80)); px(im, 8, 2, (90, 160, 80))
    return im
def fence():
    im = canvas(1, 1)
    for x in (2, 8, 14):
        for y in range(4, 15): px(im, x, y, WOOD); px(im, x + 1, y, WOOD2)
    for x in range(0, 16): px(im, x, 7, WOOD); px(im, x, 11, WOOD)
    return im
def rug():
    im = canvas(2, 1); rect(im, 1, 3, im.width - 1, 14, (170, 70, 70))
    for x in range(3, im.width - 3, 2): px(im, x, 8, YEL)
    return im
def window_tile():
    im = canvas(1, 1); rect(im, 0, 0, 16, 16, (206, 182, 136), edge=False); rect(im, 3, 3, 13, 12, (190, 228, 246))
    px(im, 8, 4, WOOD); [px(im, 8, y, WOOD) for y in range(3, 12)]
    return im

def paving():
    im = canvas(1, 1)
    for y in range(16):
        for x in range(16):
            edge = (y % 8 == 0) or ((x + (4 if (y // 8) % 2 else 0)) % 8 == 0)
            px(im, x, y, (150, 140, 128) if edge else (196, 186, 168) if (x * 7 + y * 3) % 11 else (206, 198, 182))
    return im
def veg():
    im = canvas(1, 1)
    for y in range(16):
        for x in range(16): px(im, x, y, (118, 80, 52) if y % 8 < 6 else (96, 64, 42))
    for cx in (3, 8, 13):
        for cy in (2, 10):
            for dx, dy in ((0, 0), (-1, 1), (1, 1), (0, 1), (0, 2)): px(im, cx + dx, cy + dy, (80, 160, 70) if dy < 2 else (60, 130, 56))
    return im
def sand():
    import random
    r = random.Random(5); im = canvas(1, 1)
    for y in range(16):
        for x in range(16): px(im, x, y, (226, 204, 150) if r.random() > 0.15 else (206, 182, 128))
    return im

# ---------- characters (palette swaps of the base grids) ----------
def chars():
    hair_man = lambda: [r.replace("w", "k") for r in man()]
    defs = {
        "mother": (girl, "girl", dict(S, tudung=(120, 46, 70), kurung=(60, 130, 100), kurung2=(44, 104, 80))),
        "nana":   (girl, "girl", dict(S, tudung=(110, 170, 220), kurung=(240, 180, 90), kurung2=(210, 150, 70))),
        "makcik": (girl, "girl", dict(S, tudung=(150, 90, 180), kurung=(200, 80, 90), kurung2=(170, 60, 70))),
        "hafiz":  (boy, "boy", dict(S, baju=(240, 240, 240), baju2=(200, 200, 210), pants=(40, 60, 120))),
        "amir":   (boy, "boy", dict(S, baju=(230, 130, 50), baju2=(196, 100, 40))),
        "sharvin": (hair_man, "man", dict(S, skin=(150, 98, 66), skin2=(122, 76, 52), baju=(190, 60, 60), baju2=(150, 44, 44))),
        "pakmat": (man, "man", dict(S, baju=(150, 110, 70), baju2=(120, 86, 54))),
        "ustaz":  (man, "man", dict(S, baju=(244, 240, 228), baju2=(206, 200, 186))),
    }
    return defs

def build(out="public/assets"):
    os.makedirs(out, exist_ok=True)
    assets = {"warung": warung(), "kedai": kedai(), "sekolah": sekolah(), "padang": padang(), "wakaf": wakaf(), "house2": house2(),
              "board": board(), "board2": board((150, 90, 50)), "sign": sign(), "bike": bike(), "bench": bench(), "cat": cat(), "chicken": chicken(),
              "lamp": lamp(), "mailbox": mailbox(), "motor": motor(), "coconut": tall_tree("coconut"), "banana": tall_tree("banana"),
              "clothesline": clothesline(), "bed": bed(), "table": table(), "fence": fence(), "rug": rug(), "window": window_tile(), "paving": paving(), "veg": veg(), "sand": sand()}
    for k, im in assets.items(): im.save(f"{out}/{k}.png")
    # characters now come from scripts/art/team/chibi.py
    # preview
    os.makedirs("_art", exist_ok=True)
    sh = Image.new("RGBA", (16 * 32, 8 * 32), (98, 168, 82, 255)); x = y = 4
    for k, im in list(assets.items()):
        if x + im.width > sh.width: x, y = 4, y + 68
        sh.alpha_composite(im, (x, y)); x += im.width + 6
    sh.resize((sh.width * 2, sh.height * 2), Image.NEAREST).save("_art/town.png"); print("ok", len(assets))

if __name__ == "__main__": build()
