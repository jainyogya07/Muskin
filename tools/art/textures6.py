"""python textures6.py TEXDIR [names]   kitchen: glazed white tiles, octagon floor with black dots, cream enamel, polished copper, brain, and one atlas (tie, ID card, plate rim, tea towel, enamel sign)"""
import sys, numpy as np
import textures as T
from texlib import *
OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/s/544605272764/scratchpad/tex"


def tile_white():
    """0.9 m: 6 x 12 glazed bricks, each a little out of plane, so every tile mirrors the lamp somewhere else"""
    nx, ny = 6, 12; u, v = uv(); Y = v * ny; j = np.floor(Y).astype(int); X = u * nx + .5 * (j % 2); i = np.floor(X).astype(int); fx, fy = X - i, Y - j; i = np.mod(i, nx); e = np.minimum(np.minimum(fx, 1 - fx) * 2, np.minimum(fy, 1 - fy)); r = np.random.default_rng(61); Q = r.random((nx * ny, 4))[(j % ny) * nx + i].astype(np.float32)
    e = e + noise(62, 20, 200, 1.2) * .0035; g = 1 - smooth(e, .018, .034); f = n01(63, 3, 500, 1.3); c = ramp(.55 * Q[..., 0] + .45 * f, (0, "#d9d8cf"), (.45, "#e6e5dd"), (1, "#f0efe9")); wear = smooth(n01(64, 2, 90, 1.5), .62, .9)
    c = mix(c, col("#cfc9b8"), .35 * smooth(.10 - e, 0, .08) + .12 * wear); c = mix(c, col("#a59f92") * (.8 + .4 * f[..., None]), g); cr, _, _ = voronoi(65, 900, warp=(noise(66, 4, 300, 1.3) * .004,) * 2); craze = (1 - smooth(cr[..., 1] - cr[..., 0], .0002, .0007)) * (Q[..., 1] > .80); c = mix(c, col("#b9b2a2"), craze * .30)
    pil = 1 - (np.abs(fx - .5) * 2) ** 6 * .5 - (np.abs(fy - .5) * 2) ** 6 * .5; h = smooth(e, .018, .085) * 1.0 + pil * .22 + ((fx - .5) * (Q[..., 2] - .5) * 1.0 + (fy - .5) * (Q[..., 3] - .5) * .7) + .035 * noise(67, 5, 60, 1.4)
    save(OUT, "tile_white", c, h, .085 + .07 * wear + g * .70 + .02 * Q[..., 1], 5.5, aoamt=.35)


def tile_oct():
    """1.2 m: 10 x 10 white octagons, black glazed dots at the corners"""
    n = 10; u, v = uv(); X, Y = u * n, v * n; i, j = np.floor(X).astype(int), np.floor(Y).astype(int); ax, ay = .5 - np.abs(X - i - .5), .5 - np.abs(Y - j - .5); c_ = .27; s = ax + ay - c_; dot = s < 0; e = np.where(dot, -s / np.sqrt(2), np.minimum(np.minimum(ax, ay), s / np.sqrt(2))) + noise(71, 20, 220, 1.2) * .003; di, dj = np.mod(np.round(X), n).astype(int), np.mod(np.round(Y), n).astype(int); r = np.random.default_rng(72)
    Q = np.where(dot[..., None], r.random((n * n, 3))[dj * n + di], r.random((n * n, 3))[j * n + i]).astype(np.float32); g = 1 - smooth(e, .014, .030); f = n01(73, 3, 600, 1.2); c = np.where(dot[..., None], ramp(.5 * Q[..., 0] + .5 * f, (0, "#15161a"), (1, "#2b2c31")), ramp(.5 * Q[..., 0] + .5 * f, (0, "#cfccc0"), (.5, "#dddacf"), (1, "#e9e6dd"))); wear = smooth(n01(74, 1, 60, 1.5), .5, .9)
    c = mix(c, col("#a39a86"), wear * .16 * (~dot)); c = mix(c, col("#7c766a") * (.75 + .5 * f[..., None]), g); fx, fy = np.where(dot, X - np.round(X), X - i - .5), np.where(dot, Y - np.round(Y), Y - j - .5); h = smooth(e, .014, .06) + (fx * (Q[..., 1] - .5) + fy * (Q[..., 2] - .5)) * .9 + .03 * f; save(OUT, "tile_oct", c, h, .13 + .12 * wear + g * .6 + .03 * f, 4.5, aoamt=.4)


def enamel():
    """1.0 m: cream lacquer, polished every week, with the marks of the cloth in it"""
    f = n01(81, 2, 40, 1.6); p = noise(82, 60, 260, .6); w = n01(83, 2, 300, 1.4, 1, 6); c = ramp(.6 * f + .4 * w, (0, "#d8cdb1"), (.5, "#e2d8bf"), (1, "#eae2cd")); spot = smooth(noise(84, 30, 400, 1.0), 3.0, 3.6); c = mix(c, col("#5b5348"), spot * .6); save(OUT, "enamel", c, .30 * p + .5 * f, .16 + .10 * smooth(w, .5, .9) + .3 * spot, 1.1, aoamt=.1)


def paint_w():
    """1.6 m: chalky white wall paint, rolled on by somebody careful. Only grazing light shows it"""
    f = n01(121, 2, 30, 1.6); r = noise(122, 90, 520, .5); v = noise(123, 3, 24, 1.8); c = ramp(f, (0, "#dcd6c8"), (.5, "#e3ddd0"), (1, "#e9e4d8")); c = c * (1 + .012 * np.clip(r, -2, 2)[..., None]); save(OUT, "paint_w", np.clip(c, 0, 1), .22 * r + .7 * v, .70 + .05 * f, .8, aoamt=.05)


def copper():
    """0.4 m: hammered and polished"""
    d, k, _ = voronoi(91, 620); h = -smooth(d[..., 0], 0, .030) * .0 + (d[..., 0] / .030) ** 2; h = blur(np.clip(h, 0, 1.4).astype(np.float32), 5); f = n01(92, 2, 200, 1.4); t = smooth(n01(93, 3, 260, 1.2), .70, .97); c = ramp(f, (0, "#a85c38"), (.5, "#cf8358"), (1, "#e6a176")); c = mix(c, col("#6b3a26"), t * .38); save(OUT, "copper", c, h, .20 + .22 * t + .06 * f, 6., metal=1., aoamt=.15)


def brain():
    """0.14 m: folds and furrows, small veins, wet"""
    a = noise(101, 5, 15, .4); b = noise(102, 5, 15, .4); w = a + .35 * noise(103, 14, 40, 1.0); s = np.abs(w); fur = 1 - smooth(s, .05, .42); h = smooth(s, 0, .9) ** .6; f = n01(104, 4, 500, 1.2); c = ramp(np.clip(h * .8 + .2 * f, 0, 1), (0, "#5e2626"), (.35, "#a5605a"), (.7, "#cd958a"), (1, "#dfb3a6")); vn = np.abs(noise(105, 6, 60, 1.2)); v = (1 - smooth(vn, .015, .06)) * smooth(b, -.2, .8); c = mix(c, col("#7a2130"), v * .55); save(OUT, "brain", c, h * 3 + .12 * f - .25 * v, .24 + .12 * f + .1 * fur, 6., aoamt=.7)


def kitchenset():
    """2048 atlas. y down: tie cloth 0..512 (left half), towel (right half); card 512..1160 x 0..1024; sign, plate rim"""
    from PIL import Image, ImageDraw, ImageFont
    import glob
    n = 2048; im = Image.new("RGB", (n, n), "#ddd6c4"); d = ImageDraw.Draw(im); y, x = np.mgrid[0:512, 0:1024].astype(np.float32); s = ((x + y) / 128) % 1; c = np.where((s < .56)[..., None], col("#4d1018"), np.where((s < .64)[..., None], col("#c9a24a"), np.where((s < .92)[..., None], col("#12203f"), col("#c9a24a")))); wv = .86 + .14 * np.sin(x * 1.57) * np.sin(y * 1.57 + x * .8); im.paste(Image.fromarray((np.clip(c * wv[..., None], 0, 1) * 255).astype(np.uint8)), (0, 0))
    y, x = np.mgrid[0:512, 0:1024].astype(np.float32); t = np.full((512, 1024, 3), 1., np.float32) * col("#e9e5da"); ln = ((np.abs((x % 256) - 128) < 9) | (np.abs((x % 256) - 100) < 3) | (np.abs((y % 256) - 128) < 9) | (np.abs((y % 256) - 100) < 3)); t = np.where(ln[..., None], t * .45 + .55 * col("#8d2a2a"), t) * (.90 + .10 * np.sin(x * 1.3) * np.sin(y * 1.3))[..., None]; im.paste(Image.fromarray((np.clip(t, 0, 1) * 255).astype(np.uint8)), (1024, 0))
    fs = sorted(glob.glob("/usr/share/fonts/**/*.ttf", recursive=True)); pick = lambda *k: next((f for q in k for f in fs if q in f.lower()), fs[0] if fs else None); F = lambda sz, *k: ImageFont.truetype(pick(*k), sz) if fs else ImageFont.load_default()
    # the ID card: the office is real enough, the photo is a grey shape (no face), and behind the clip a hospital band
    d.rounded_rectangle((20, 532, 1004, 1140), 46, fill="#ece7da", outline="#8a8577", width=5); d.rectangle((20, 590, 1004, 700), fill="#23415f"); d.text((60, 610), "NORTHLINE LOGISTICS", font=F(62, "sans-bold", "bold"), fill="#e9e4d6"); d.rectangle((60, 740, 360, 1090), fill="#9a978d"); d.ellipse((145, 790, 275, 950), fill="#5f5d57"); d.pieslice((95, 930, 325, 1210), 180, 360, fill="#5f5d57"); d.rectangle((60, 1090, 360, 1210), fill="#ece7da"); d.rounded_rectangle((20, 532, 1004, 1140), 46, outline="#8a8577", width=5)
    for k, tx in enumerate(("MUSKIN", "Night desk", "No. 0215")): d.text((400, 750 + k * 78), tx, font=F(60 if k == 0 else 44, "sans-bold" if k == 0 else "sans"), fill="#2b2b2b")
    for k in range(38): d.rectangle((400 + k * 14, 1000, 400 + k * 14 + (4 if k * 7 % 5 else 9), 1080), fill="#2b2b2b")
    d.rounded_rectangle((1060, 540, 2000, 720), 60, fill="#dfe6ea", outline="#8fa0aa", width=4); d.text((1110, 575), "BABY OF MUSKIN", font=F(70, "sans-bold", "bold"), fill="#3b4c63"); d.text((1110, 652), "girl   2.9 kg   02:15", font=F(42, "sans"), fill="#3b4c63")
    a = np.asarray(im).astype(np.float32) / 255; nz = n01(111, 4, 700, 1.2); st = smooth(n01(112, 2, 90, 1.5), .55, .9); a = a * (.93 + .12 * nz[..., None]); a = mix(a, col("#b39a6b"), st * .10); h = nz * .2 + a.mean(-1) * .15; save(OUT, "kitchenset", a, h, .52 + .12 * nz, 2., aoamt=.1)


if __name__ == "__main__":
    for n in sys.argv[2:] or ("tile_white", "tile_oct", "enamel", "paint_w", "copper", "brain", "kitchenset"): globals()[n](); print(n, flush=True)
