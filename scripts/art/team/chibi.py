"""Chibi redesigns of the team characters (Danial, Nana, Ustaz Airil) in the game's style A:
16x20 px, dark outline, 2 art px per screen px like every tile. Silhouettes kept from the team's sketch, outfits new.
python scripts/art/team/chibi.py -> public/assets/{danial,nana,airil}-walk.png (+ still), _art/chibi.png
"""
import os
from PIL import Image

W, H = 16, 20
def C(*rows):
    out = []
    for r in rows:
        pad = W - len(r); r = "." * (pad // 2) + r + "." * (pad - pad // 2)
        assert len(r) == W, r; out.append(r)
    assert len(out) == H, len(out)
    return out

PAL = {
    "o": (40, 26, 34), "s": (236, 184, 140), "S": (204, 146, 104), "e": (40, 26, 34), "m": (180, 80, 80), "b": (240, 140, 140),
    "w": (250, 248, 240), "W": (214, 208, 196), "f": (60, 44, 44),
}
CHARS = {
  "danial": dict(hair="h", pal={"h": (44, 34, 40), "H": (86, 70, 80), "a": (246, 196, 72), "A": (214, 156, 48), "p": (64, 92, 160), "P": (48, 70, 128)},
    grid=C("oo.ooo.oo", "ohhohhhohho", "ohHhhhHhhhHho", "ohhhHhhhhHhhho", "ohhhhhhhhhhhho", "ohhshhhhhhshho",
           "ohssssssssssho", "ohsseesseessho", "ohsseesseessho", "osbssssmmsssbso".replace("osbssssmmsssbso", "osbsssmmsssbso"), "oSssssssssSo", "oooooooooo",
           "oaaaaaaaaaao", "oAaaaaaaaaaaAo".replace("oAaaaaaaaaaaAo", "oAaaaaaaaaaAo")[:0] + "osaaaaaaaaaaso", "osaaaaaaaaaaso", "oAaaaaaaaAo".replace("oAaaaaaaaAo", "oAaaaaaaaaAo"),
           "opppppppppo".replace("opppppppppo", "oppppppppppo"), "opppoopppo", "osso..osso", "offo..offo")),
  "nana": dict(hair="t", pal={"t": (186, 52, 96), "T": (226, 98, 136), "u": (150, 36, 72), "a": (96, 190, 170), "A": (64, 150, 136), "p": (96, 190, 170), "P": (64, 150, 136)},
    grid=C("oooooooo", "otTtttttto", "otTttttttto"[:0] + "otTtttttttto", "otTtttttttttto", "ottssssssssto"[:0] + "ottsssssssstto", "otssssssssssto",
           "otsseesseessto", "otsseesseessto", "otbsssmmsssbto", "ottSssssssStto", "otuttttttttuto", "ouuttttttttuuo",
           "osauuuuuuuuaso", "osaaaaaaaaaaso", "oAaaaaaaaaaAo"[:0] + "oAaaaaaaaaaaAo", "oPpppppppppPo"[:0] + "oPppppppppppPo", "oPppppppppppPo", "oPppppppppPo", "oooo..oooo"[:0] + "owwo..owwo", "offo..offo")),
  "airil": dict(hair="h", pal={"h": (34, 30, 38), "H": (70, 64, 76), "k": (250, 248, 240), "K": (214, 208, 196), "a": (240, 236, 226), "A": (206, 200, 186), "g": (120, 150, 110)},
    grid=C("oooooooo", "okkkkkkkko", "okKkkkkkkKko"[:0] + "okkkkkkkkkko", "oKKKKKKKKKKo", "ohhhhhhhhhhhho"[:0] + "ohhhHhhhhhhho", "ohsssssssssho",
           "ohsseesseessho"[:0] + "osseesseesso", "osseesseesso", "obssssssssbo"[:0] + "obsssmmsssbo", "oSssssssssSo", "oooooooooo", "oaagggggaao"[:0] + "oaaagggaaao",
           "oaaaagaaaaao"[:0] + "oaaaaagaaaaao", "osaaaaagaaaaaso"[:0] + "osaaaaaaaaaso", "osaaaaaaaaaaso", "oAaaaaaaaaaAo", "oAaaaaaaaaaAo", "oAaaaaaaaAo"[:0] + "oAaaaaaaaaAo", "offo..offo", "offo..offo")),
}

def render(grid, pal):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); P = {**PAL, **pal}
    for y, r in enumerate(grid):
        for x, c in enumerate(r):
            if c != "." and c in P: im.putpixel((x, y), P[c] + (255,))
    return im

LEG0 = H - 3  # first leg row
def step(grid, which):
    g = [list(r) for r in grid]; half = range(0, W // 2) if which == "L" else range(W // 2, W)
    for x in half:  # lift one leg: shift its pixels up a row, clear the foot row
        for y in range(LEG0, H):
            g[y - 1][x] = grid[y][x] if grid[y][x] != "." else (g[y - 1][x] if y - 1 < LEG0 else ".")
        g[H - 1][x] = "."
    return ["".join(r) for r in g]

def head_rows(grid):
    return [y for y, r in enumerate(grid) if "e" in r or "m" in r or "b" in r or ("s" in r and y < 11)]

def back(grid, hair):
    g = [list(r) for r in grid]
    for y in range(0, 11):
        for x, c in enumerate(g[y]):
            if c in "seSmb": g[y][x] = hair
    return ["".join(r) for r in g]

def side(grid, hair):
    g = [list(r) for r in grid]
    for y in range(0, 11):
        row = g[y]; xs = [x for x, c in enumerate(row) if c in "seSmb"]
        if not xs: continue
        for x in xs: row[x] = "s" if row[x] in "eb" else row[x]
        for x in xs[:3]: row[x] = hair                      # back of the head on the left
        if "e" in grid[y]:
            ex = max(x for x, c in enumerate(grid[y]) if c == "e") + 1
            if ex < W and row[ex] in "s": row[ex] = "e"
            if ex - 1 >= 0 and row[ex - 1] in "s": row[ex - 1] = "e"
        if "m" in grid[y]:
            for x in xs: row[x] = "s" if row[x] == "m" else row[x]
            mx = max(x for x, c in enumerate(grid[y]) if c == "m") + 2
            if mx < W and row[mx] == "s": row[mx] = "m"
    return ["".join(r) for r in g]

def sheet(name):
    d = CHARS[name]; base = d["grid"]
    views = [base, back(base, d["hair"]), side(base, d["hair"])]
    out = Image.new("RGBA", (W * 9, H), (0, 0, 0, 0))
    for v, g in enumerate(views):
        for f, gg in enumerate([g, step(g, "L"), step(g, "R")]):
            fr = render(gg, d["pal"])
            if f: fr = fr.transform(fr.size, Image.AFFINE, (1, 0, 0, 0, 1, 1))
            out.alpha_composite(fr, (W * (v * 3 + f), 0))
    return out

if __name__ == "__main__":
    os.makedirs("_art", exist_ok=True); prev = Image.new("RGBA", (W * 9 + 8, (H + 4) * 3), (98, 168, 82, 255))
    for i, n in enumerate(CHARS):
        sh = sheet(n); sh.save(f"public/assets/{n}-walk.png"); render(CHARS[n]["grid"], CHARS[n]["pal"]).save(f"public/assets/{n}.png")
        prev.alpha_composite(sh, (4, i * (H + 4) + 2))
    prev.resize((prev.width * 6, prev.height * 6), Image.NEAREST).save("_art/chibi.png"); print("ok")
