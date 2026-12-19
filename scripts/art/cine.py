"""Cinematic close-ups: big animated pixel panels (96x64 per frame), drawn in code.
python scripts/art/cine.py  -> public/assets/cine/<name>.png (horizontal strip of frames)
"""
import os, math
from PIL import Image, ImageDraw

W, H = 96, 64
OUT = (34, 24, 30)
SKIN, SKIN2 = (232, 178, 132), (196, 138, 98)
WHITE, WHITE2 = (246, 244, 236), (214, 210, 198)
BEARD, BEARD2 = (52, 44, 44), (80, 70, 68)
ROBE, ROBE2 = (46, 110, 90), (32, 86, 70)
RED = (214, 64, 58)

def ellipse(d, box, fill, outline=OUT):
    d.ellipse(box, fill=fill, outline=outline)

def ustaz_frame(i, angry=True):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im)
    # background: warm radial-ish bands (speed lines when angry)
    for y in range(H):
        c = (120 + y, 60 + y // 2, 50) if angry else (60, 90 + y, 120 + y)
        d.line([(0, y), (W, y)], fill=c)
    if angry:
        for k in range(14):
            a = k / 14 * math.tau + i * 0.15
            d.line([(48, 30), (48 + math.cos(a) * 80, 30 + math.sin(a) * 80)], fill=(160, 80, 60), width=2)
    # shoulders / robe
    d.rectangle([18, 50, 78, 64], fill=ROBE, outline=OUT)
    d.polygon([(30, 50), (48, 62), (66, 50)], fill=ROBE2, outline=OUT)
    # head (shakes a little)
    sx = (-1, 1, -1, 1)[i] if angry else 0
    hx, hy = 48 + sx, 30
    ellipse(d, [hx - 16, hy - 16, hx + 16, hy + 18], SKIN)
    d.ellipse([hx + 6, hy - 10, hx + 15, hy + 14], fill=SKIN2)  # shade
    # beard
    d.chord([hx - 16, hy - 4, hx + 16, hy + 26], 0, 180, fill=BEARD, outline=OUT)
    d.ellipse([hx - 10, hy + 2, hx + 10, hy + 14], fill=SKIN)  # mouth area
    # kopiah
    d.rectangle([hx - 14, hy - 22, hx + 14, hy - 10], fill=WHITE, outline=OUT)
    d.line([(hx - 13, hy - 14), (hx + 13, hy - 14)], fill=WHITE2)
    # eyes + brows
    for ex in (hx - 7, hx + 7):
        d.rectangle([ex - 2, hy - 4, ex + 1, hy - 1], fill=OUT)
    if angry:
        d.line([(hx - 11, hy - 9), (hx - 3, hy - 6)], fill=OUT, width=2)
        d.line([(hx + 11, hy - 9), (hx + 3, hy - 6)], fill=OUT, width=2)
    else:
        d.line([(hx - 10, hy - 8), (hx - 4, hy - 8)], fill=OUT, width=2)
        d.line([(hx + 4, hy - 8), (hx + 10, hy - 8)], fill=OUT, width=2)
    # mouth: talking frames
    open_ = (2, 6, 3, 7)[i]
    d.rectangle([hx - 5, hy + 6, hx + 5, hy + 6 + open_], fill=(110, 30, 34), outline=OUT)
    if open_ > 4: d.rectangle([hx - 4, hy + 6, hx + 4, hy + 7], fill=WHITE)
    # wagging finger (right side)
    fx = (74, 80, 74, 68)[i] if angry else 76
    d.rectangle([fx - 4, 40, fx + 4, 52], fill=SKIN, outline=OUT)   # fist
    d.rectangle([fx - 1, 26, fx + 2, 40], fill=SKIN, outline=OUT)   # finger
    # anger vein, blinking
    if angry and i % 2 == 0:
        vx, vy = hx + 13, hy - 20
        for dx, dy in ((0, 0), (5, 0), (0, 5), (5, 5)):
            d.line([(vx + dx, vy + dy), (vx + dx + 2, vy + dy + 2)], fill=RED, width=2)
    return im

def strip(frames):
    im = Image.new("RGBA", (W * len(frames), H))
    for k, f in enumerate(frames): im.paste(f, (k * W, 0))
    return im

if __name__ == "__main__":
    os.makedirs("public/assets/cine", exist_ok=True)
    strip([ustaz_frame(i, True) for i in range(4)]).save("public/assets/cine/ustaz_scold.png")
    strip([ustaz_frame(i, False) for i in range(4)]).save("public/assets/cine/ustaz_calm.png")
    big = strip([ustaz_frame(i, True) for i in range(4)] + [ustaz_frame(i, False) for i in (0, 1)]).resize((W * 6 * 4, H * 4), Image.NEAREST)
    big.save("_art/cine.png"); print("ok")
