"""Style kit v2: one palette, one light, one set of shading rules for every asset.

Rules (from the team's references):
  - 32px tiles, detailed pixel density.
  - No black outlines: edges use the darkest tone of the object's own ramp ("sel-out").
  - Hue-shifted 5-tone ramps: shadows cooler/bluer, highlights warmer/yellower.
  - Light from the top-left. Rounded things are shaded as spheres, flat things as planes.
  - Organic shapes are clusters of shaded blobs (canopies, bushes, rocks).
  - Night = colour grade over the same art + glowing light sources.
"""
import math, random
from PIL import Image

# ---------- master palette: dark -> light, hue-shifted ----------
RAMPS = {
    "leaf":    [(22, 52, 58), (32, 86, 62), (58, 126, 60), (108, 166, 62), (178, 206, 96)],
    "grass":   [(40, 92, 66), (64, 128, 66), (96, 160, 70), (138, 190, 84), (192, 218, 122)],
    "wood":    [(50, 32, 44), (90, 56, 48), (132, 86, 58), (176, 126, 78), (216, 176, 120)],
    "stone":   [(44, 48, 72), (76, 82, 104), (116, 120, 138), (162, 164, 172), (210, 206, 198)],
    "roof":    [(66, 28, 46), (114, 42, 50), (166, 64, 56), (206, 106, 74), (236, 158, 108)],
    "plaster": [(118, 102, 112), (170, 150, 142), (212, 194, 172), (236, 224, 202), (252, 246, 230)],
    "water":   [(26, 48, 108), (34, 88, 164), (50, 136, 206), (108, 192, 234), (214, 244, 252)],
    "dirt":    [(96, 68, 64), (146, 106, 82), (190, 148, 104), (220, 188, 134), (240, 220, 172)],
    "skin":    [(90, 50, 54), (156, 96, 82), (210, 146, 110), (236, 184, 146), (250, 216, 186)],
    "cloth_g": [(22, 56, 66), (28, 94, 92), (42, 138, 112), (94, 184, 134), (168, 222, 160)],
    "cloth_k": [(18, 18, 30), (30, 30, 46), (46, 46, 64), (70, 70, 92), (104, 104, 128)],
    "cloth_w": [(140, 136, 150), (188, 184, 188), (222, 218, 212), (240, 236, 226), (252, 250, 242)],
    "cloth_p": [(70, 34, 78), (104, 56, 124), (142, 90, 170), (184, 134, 206), (224, 188, 234)],
    "tudung":  [(104, 40, 72), (160, 66, 96), (214, 106, 128), (238, 152, 166), (250, 200, 208)],
    "flower":  [(140, 40, 80), (210, 80, 120), (246, 150, 170), (252, 214, 120), (255, 246, 200)],
    "glow":    [(255, 170, 80), (255, 200, 110), (255, 226, 150), (255, 242, 196), (255, 252, 236)],
}
LIGHT = (-0.55, -0.65, 0.52)  # top-left, slightly from the front
_l = math.sqrt(sum(c * c for c in LIGHT)); LIGHT = tuple(c / _l for c in LIGHT)

def px(im, x, y, c):
    if 0 <= x < im.width and 0 <= y < im.height: im.putpixel((x, y), (*c, 255) if len(c) == 3 else c)

def tone(ramp, i): return RAMPS[ramp][max(0, min(4, i))]

def shade_index(nx, ny, nz, rnd=None, bias=0.0):
    """Light a surface normal and snap it to a ramp index 1..4 (0 is kept for edges)."""
    v = max(0.0, nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]) + bias
    if rnd: v += (rnd.random() - 0.5) * 0.12  # tiny dither so bands aren't perfectly smooth
    return 1 + min(3, int(v * 3.6))

def blob(im, cx, cy, r, ramp, rnd, squash=1.0, edge=True, bias=0.0):
    """A sphere-shaded blob: the building block for leaves, bushes, rocks, heads."""
    for y in range(int(cy - r * squash) - 1, int(cy + r * squash) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            dx, dy = (x + 0.5 - cx) / r, (y + 0.5 - cy) / (r * squash)
            d2 = dx * dx + dy * dy
            if d2 > 1: continue
            nz = math.sqrt(1 - d2)
            i = shade_index(dx, dy, nz, rnd, bias)
            if edge and d2 > (1 - 1.6 / r) ** 2: i = 0 if dy > -0.3 else 1  # sel-out: dark rim, softer on the lit top
            px(im, x, y, tone(ramp, i))

def selout(im, ramp, i=0):
    """Add a 1px edge around opaque pixels in the ramp's dark tone (used for flat shapes)."""
    src = im.copy(); W, H = im.size
    for y in range(H):
        for x in range(W):
            if src.getpixel((x, y))[3]: continue
            if any(0 <= x + dx < W and 0 <= y + dy < H and src.getpixel((x + dx, y + dy))[3] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                px(im, x, y, tone(ramp, i))

def noise_fill(im, box, ramp, base, rnd, density=0.22, spread=1):
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        for x in range(x0, x1):
            v = rnd.random()
            i = base - spread if v < density / 2 else base + spread if v < density else base
            px(im, x, y, tone(ramp, i))

# ---------- night grade ----------
def night(im, lights=()):
    """Cool, dark grade over the same art; lights = [(x, y, radius)] add warm glow."""
    out = im.copy(); W, H = im.size
    for y in range(H):
        for x in range(W):
            r, g, b, a = out.getpixel((x, y))
            l = (r * 0.3 + g * 0.59 + b * 0.11) / 255
            nr, ng, nb = int(r * 0.28 + 10), int(g * 0.36 + 18), int(b * 0.55 + 40)
            glow = 0.0
            for lx, ly, lr in lights:
                d = math.hypot(x - lx, y - ly) / lr
                if d < 1: glow = max(glow, (1 - d) ** 1.6)
            if glow:
                nr = int(nr + (r * 0.9 + 70 - nr) * glow); ng = int(ng + (g * 0.75 + 40 - ng) * glow); nb = int(nb + (b * 0.4 - nb) * glow)
            out.putpixel((x, y), (min(255, nr), min(255, ng), min(255, nb), a))
    return out
