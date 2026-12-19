"""Chibi redesigns of the team characters (Danial, Nana, Ustaz Airil) in the game's style A:
16x20 px, dark outline, 2 art px per screen px like every tile. Silhouettes kept from the team's sketch, outfits new.
python scripts/art/team/chibi.py -> public/assets/{danial,nana,airil}-walk.png (+ still), _art/chibi.png
"""
import os
from PIL import Image

W, H = 16, 20
def C(*rows, n=None):
    out = []
    for r in rows:
        pad = W - len(r); r = "." * (pad // 2) + r + "." * (pad - pad // 2)
        assert len(r) == W, r; out.append(r)
    assert len(out) == (n or H), len(out)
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

# ---------- NPCs: built from the same head / body parts so the whole cast matches ----------
D, N, A = CHARS["danial"]["grid"], CHARS["nana"]["grid"], CHARS["airil"]["grid"]
HEAD_CAP = ["." * W] + A[:11]                                                  # kopiah / songkok (colour via palette k/K); A[10] is the chin
HEAD_SHORT = [r.replace("k", "h").replace("K", "H") for r in HEAD_CAP]       # neat short hair
HEAD_TUDUNG = N[:12]
def beard(head):
    h = list(head)
    h[9] = h[9].replace("bsssmmsssb", "swwwmmwwws"); h[10] = h[10].replace("Ssssssssss", "wwwwwwwwww"); return h
def moustache(head):
    h = list(head); h[9] = h[9].replace("sssmmsss", "soooooos"); return h
BODY_KID, BODY_KURUNG, BODY_LONG = D[12:], N[12:], A[12:]
BODY_PANTS = D[12:16] + [r for r in C("oppppppppppo", "opppoopppo", "oppo..oppo", "offo..offo", n=4)]
NPCS = {
  "mother":  (HEAD_TUDUNG, BODY_KURUNG, "t", {"t": (120, 46, 70), "T": (160, 70, 96), "u": (92, 32, 54), "a": (74, 140, 96), "A": (54, 110, 74), "p": (74, 140, 96), "P": (54, 110, 74)}),
  "makcik":  (HEAD_TUDUNG, BODY_KURUNG, "t", {"t": (128, 84, 170), "T": (160, 118, 200), "u": (100, 60, 140), "a": (214, 92, 92), "A": (176, 66, 70), "p": (214, 92, 92), "P": (176, 66, 70)}),
  "sharvin": (HEAD_SHORT, BODY_PANTS, "h", {"h": (30, 26, 30), "H": (60, 54, 60), "s": (166, 110, 74), "S": (136, 86, 58), "a": (196, 64, 60), "A": (156, 46, 46), "p": (60, 60, 70), "P": (44, 44, 54)}),
  "pakmat":  (moustache(HEAD_CAP), BODY_PANTS, "k", {"k": (34, 32, 40), "K": (70, 66, 80), "h": (60, 54, 56), "H": (90, 84, 86), "a": (150, 110, 70), "A": (120, 86, 54), "p": (90, 70, 56), "P": (70, 54, 44)}),
  "amir":    (HEAD_SHORT, BODY_KID, "h", {"h": (70, 44, 30), "H": (110, 74, 50), "a": (236, 132, 52), "A": (200, 100, 40), "p": (70, 110, 70), "P": (54, 88, 54)}),
  "hafiz":   (HEAD_SHORT, BODY_KID, "h", {"h": (30, 26, 34), "H": (64, 58, 70), "a": (244, 244, 244), "A": (200, 204, 214), "p": (40, 60, 120), "P": (30, 44, 96)}),
  "elder":   (beard(HEAD_CAP), BODY_LONG, "k", {"k": (250, 248, 240), "K": (214, 208, 196), "h": (200, 200, 204), "H": (230, 230, 232), "a": (176, 160, 130), "A": (146, 130, 104), "g": (110, 90, 70)}),
}
for k, (head, body, hair, pal) in NPCS.items():
    CHARS[k] = dict(hair=hair, pal=pal, grid=list(head) + list(body))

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
        for x in xs[:4 if hair == "t" else 3]: row[x] = hair     # back of the head on the left
        if hair == "t" and xs: row[xs[-1]] = "t"                    # tudung frames the face on the right too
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
    os.makedirs("_art", exist_ok=True); prev = Image.new("RGBA", (W * 9 + 8, (H + 4) * len(CHARS)), (98, 168, 82, 255))
    for i, n in enumerate(CHARS):
        sh = sheet(n); sh.save(f"public/assets/{n}-walk.png"); render(CHARS[n]["grid"], CHARS[n]["pal"]).save(f"public/assets/{n}.png")
        prev.alpha_composite(sh, (4, i * (H + 4) + 2))
    prev.resize((prev.width * 6, prev.height * 6), Image.NEAREST).save("_art/chibi.png"); print("ok")
