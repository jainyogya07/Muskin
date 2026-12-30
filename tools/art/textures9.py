"""Real surfaces (CC0 scans: ambientCG and Poly Haven) cut, coloured and joined for this house. python textures9.py NAME…  (sources: tools/scan/README)"""
import os, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
import texlib as T
S = "/tmp/claude-0/s/544605272764/scratchpad"; OUT = S + "/tex"; E = S + "/dl/enviro/x/package/asset/"; A = S + "/dl/mav/x/package/Textures/ambientCG/"; H = S + "/dl/mav/x/package/Textures/PolyHaven/"; M = S + "/scan/m/"; N = 2048
lin = lambda c: np.where(c <= .04045, c / 12.92, ((np.clip(c, 0, 1) + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-9, None) ** (1 / 2.4) - .055); LUM = np.array([.21, .72, .07], np.float32)
hexc = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


def img(p, n=N, tile=1):
    im = Image.open(p).convert("RGB"); k = n // tile; a = np.asarray(im.resize((k, k), Image.LANCZOS), np.float32) / 255; return np.tile(a, (tile, tile, 1)) if tile > 1 else a


def nrm(p, n=N, tile=1):
    """normal map as (dh/dx, dh/drow); finds out by itself whether green points up or down (a real surface has no curl)"""
    a = img(p, n, tile) * 2 - 1; z = np.clip(a[..., 2], .2, 1); p_ = -a[..., 0] / z; q = a[..., 1] / z; f = lambda q: np.mean((np.gradient(nd.gaussian_filter(p_, 2, mode="wrap"), axis=0) - np.gradient(nd.gaussian_filter(q, 2, mode="wrap"), axis=1)) ** 2); return np.stack([p_, q if f(q) <= f(-q) else -q], -1)


def rot(a, g=None):
    """quarter turn (grain that ran left-right now runs up)"""
    a = np.rot90(a); return a if g is None else (a, np.stack([np.rot90(g[..., 1]), -np.rot90(g[..., 0])], -1))


def rough(d, n=N, tile=1):
    """from a roughness jpg or the alpha (smoothness) of a unity png"""
    im = Image.open(d)
    if "Smoothness" in d: im = Image.eval(im.split()[-1], lambda v: 255 - v)
    k = n // tile; a = np.asarray(im.convert("L").resize((k, k), Image.LANCZOS), np.float32) / 255; return np.tile(a, (tile, tile)) if tile > 1 else a


def save(name, a, g, r, m=0, o=1, h=None, k=1.):
    """g: slopes; h: extra height map added to them"""
    if h is not None: g = g + np.stack([(np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5], -1)
    n = np.stack([-g[..., 0] * k, g[..., 1] * k, np.ones(g.shape[:2])], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); f = lambda q: np.clip(np.broadcast_to(np.asarray(q, np.float32), g.shape[:2]), 0, 1); q8 = lambda q: Image.fromarray((np.clip(q, 0, 1) * 255 + .5).astype(np.uint8))
    q8(a).save(f"{OUT}/{name}_a.png", compress_level=1); q8(n * .5 + .5).save(f"{OUT}/{name}_n.png", compress_level=1); q8(np.stack([f(o), np.clip(f(r), .04, 1), f(m)], -1)).save(f"{OUT}/{name}_r.png", compress_level=1); print(" ", name, np.round(a.mean((0, 1)), 3), "r", round(float(f(r).mean()), 2), flush=True)


def recol(a, c, sat=.0, contrast=1., flat=0):
    """same picture in another colour. c: target mean (hex), sat: how much of its own hue stays, flat: take out big blotches"""
    l = lin(a); u = (l @ LUM)
    if flat: b = nd.gaussian_filter(u, flat, mode="wrap"); l = l * (b.mean() / b)[..., None]; u = l @ LUM
    t = lin(hexc(c)); k = (u / u.mean()) ** contrast; k /= k.mean(); own = l / (u[..., None] + 1e-4); mean = own.reshape(-1, 3).mean(0); return srgb(np.clip(k[..., None] * t * (own / mean) ** sat, 0, 1))


def lev(r, lo, hi): a, b = np.quantile(r[::4, ::4], (.02, .98)); return lo + (hi - lo) * np.clip((r - a) / (b - a + 1e-6), 0, 1)


# ---- wood ---------------------------------------------------------------------------------------------------------------------------------------------
def w027(): d = E + "Wood027_2K-JPG/Wood027_2K_"; return img(d + "Color.jpg"), nrm(d + "Normal.jpg"), rough(d + "Roughness.jpg")
def mahog(name="mahog", c="#3a251b", lo=.24, hi=.40, sat=.42, con=.95): a, g, r = w027(); (a, g), r = rot(a, g), rot(r); wear = T.n01(3, 1, 40, 1.5); save(name, recol(a, c, sat, con), g, lev(r, lo, hi) + .10 * T.smooth(wear, .55, .8), k=.8)
def walnut(): mahog("walnut", "#4b3322", .30, .46, .5, .85)
def ebony(): mahog("ebony", "#1a1412", .16, .30, .3, .8)
def oak_h(): mahog("oak_h", "#94683c", .34, .50, .45, .8)
def paintwood():
    d = A + "PaintedWood009C/PaintedWood009C_"; a = img(d + "1K-JPG_Color.jpg"); save("paintwood", a, nrm(d + "1K-JPG_NormalGL.jpg"), rough(d + "MetallicSmoothness.png"), o=img(d + "1K-JPG_AmbientOcclusion.jpg")[..., 0])


def parquet(name="parquet", c="#6e4526", n=6, per=2, seed=5, spread=.30, lo=.17, hi=.34):
    """herringbone: planks n long and 1 wide, cut one by one out of a real wood scan"""
    a, g, r = w027(); a = recol(a, c, .6, .85); r = lev(r, lo, hi); K = 2 * n * per; q = np.linspace(0, K, N, endpoint=False) + K / N / 2; X, Y = np.meshgrid(q, q); i, j = np.floor(X).astype(int), np.floor(Y).astype(int); k = (i - j) % (2 * n); hz = k < n
    i0 = i - k; j0 = j - (2 * n - 1 - k); al = np.where(hz, X - i0, Y - j0); ac = np.where(hz, Y - j, X - i); ID = np.where(hz, (i0 % K) * 4096 + j % K, (i % K) * 4096 + (j0 % K) + 2048); u, inv = np.unique(ID, return_inverse=True); inv = inv.reshape(ID.shape); rn = np.random.default_rng(seed); m = len(u)
    s = N / 14.; px = (al * s + rn.integers(0, N, m)[inv]).astype(int) % N; py = (ac * s + rn.integers(0, N, m)[inv]).astype(int) % N; fl = rn.random(m)[inv] > .5; px = np.where(fl, N - 1 - px, px); A_ = a[py, px]; G = g[py, px] * .7; G[..., 0] = np.where(fl, -G[..., 0], G[..., 0]); R = r[py, px]
    G = np.where(hz[..., None], G, G[..., ::-1]); tone = np.exp(rn.normal(0, spread, m))[inv]; warm = rn.normal(0, .05, m)[inv]; A_ = srgb(np.clip(lin(A_) * tone[..., None] * np.stack([1 + warm, np.ones_like(warm), 1 - warm], -1), 0, 1)); G = G + np.stack([rn.normal(0, .010, m)[inv], rn.normal(0, .010, m)[inv]], -1)
    e = np.minimum(np.minimum(ac, 1 - ac), np.minimum(al, n - al)) * N / K; gap = np.clip(1 - e / 1.6, 0, 1); bev = -np.clip(1 - e / 5., 0, 1) ** 2 * 2.2; A_ = A_ * (1 - .72 * gap - .12 * np.clip(1 - e / 8, 0, 1))[..., None]; scr = np.zeros((N, N), np.float32)
    for _ in range(170): x, y = rn.integers(0, N, 2); th = rn.random() * np.pi; L = rn.integers(40, 420); t = np.arange(L); scr[((y + np.sin(th + t * .0006) * t).astype(int)) % N, ((x + np.cos(th + t * .0006) * t).astype(int)) % N] = rn.random() * .8 + .2
    scr = nd.gaussian_filter(scr, .6, mode="wrap"); foot = T.n01(12, 1, 24, 1.4); save(name, A_, G, np.clip(R + rn.normal(0, .025, m)[inv] + .5 * gap + .22 * scr + .13 * T.smooth(foot, .5, .8), .1, 1), o=1 - .5 * gap, h=nd.gaussian_filter(bev, .7, mode="wrap") - scr * .25)
def parquet_old(): parquet("parquet_old", "#4b3422", seed=5, spread=.42, lo=.42, hi=.72)


def planks():
    d = E + "WoodFloor041_2K-JPG/WoodFloor041_2K_"; a = img(d + "Color.jpg"); save("planks", recol(a, "#4e3422", .8, .9, 200), nrm(d + "Normal.jpg"), lev(rough(d + "Roughness.jpg"), .34, .62), o=img(d + "AmbientOcclusion.jpg")[..., 0])


# ---- plaster, stone, metal ----------------------------------------------------------------------------------------------------------------------------
def plaster_n(): d = A + "PaintedPlaster004/PaintedPlaster004_"; a = img(d + "1K-JPG_Color.jpg", N, 2); save("plaster_n", recol(a, "#d8d0c0", .05, .30, 60), nrm(d + "1K-JPG_NormalGL.jpg", N, 2) * .35, .80 + .06 * (T.n01(4, 2, 60, 1.4) - .5))
def gilt(): d = E + "Metal035_2K-JPG/Metal035_2K_"; a = img(d + "Color.jpg"); r = rough(d + "Roughness.jpg"); t = T.smooth(T.n01(8, 3, 200, 1.4), .62, .82); c = recol(a, "#c08f3e", .12, .55); c = c + (hexc("#5a3216") - c) * (t * .55)[..., None]; save("gilt", c, nrm(d + "Normal.jpg") * .6, lev(r, .26, .46) + t * .16, 1 - .35 * t)
def silver_p(): d = E + "Metal009_2K-JPG/Metal009_2K_"; a = img(d + "Color.jpg"); t = T.smooth(T.n01(18, 3, 260, 1.4), .60, .85); c = recol(a, "#b9b4aa", .1, .4); c = c + (hexc("#5b4c36") - c) * (t * .5)[..., None]; save("silver_p", c, nrm(d + "Normal.jpg") * .3, .16 + .10 * T.n01(9, 3, 90, 1.3) + t * .22, 1)
def marble_top(): d = A + "Marble012/Marble012_"; a = img(d + "1K-JPG_Color.jpg"); save("marble_top", recol(a, "#cfc8bd", .8, 1.1), nrm(d + "1K-JPG_NormalGL.jpg") * .15, .13 + .08 * T.n01(6, 2, 90, 1.4))
def bricks(): d = A + "Bricks051/Bricks051_"; a = img(d + "1K-JPG_Color.jpg"); save("bricks", recol(a, "#6b4231", .7, 1., 220), nrm(d + "1K-JPG_NormalGL.jpg"), rough(d + "MetallicSmoothness.png"))
def slab(): d = H + "large_floor_tiles_02/large_floor_tiles_02_"; save("slab", recol(img(d + "diff_1k.jpg"), "#57534b", .6, 1.1), nrm(d + "nor_gl_1k.jpg"), lev(rough(d + "MetallicSmoothness.png"), .38, .75), o=img(d + "ao_1k.jpg")[..., 0])
def tile_terra(): d = H + "floor_tiles_08/floor_tiles_08_"; save("tile_terra", img(d + "diff_1k.jpg"), nrm(d + "nor_gl_1k.jpg"), rough(d + "MetallicSmoothness.png"), o=img(d + "ao_1k.jpg")[..., 0])


# ---- cloth --------------------------------------------------------------------------------------------------------------------------------------------
def weave(p, k): """fine plain weave as a height: p threads across the tile"""; u, v = T.uv(); a = np.sin(u * np.pi * p); b = np.sin(v * np.pi * p); return (np.where(np.sin(u * np.pi * p) * np.sin(v * np.pi * p) > 0, np.abs(a) ** .7, np.abs(b) ** .7)) * k * (1 + .25 * T.noise(31, 60, 900, .6) * .5)
def sheet_w(): h = weave(512, .5); c = np.ones((N, N, 3)) * hexc("#e4dfd3") * (1 + .025 * T.noise(3, 2, 40, 1.3) * .4 + .03 * (h - h.mean()))[..., None]; save("sheet_w", c, np.zeros((N, N, 2)), .82, h=h * 1.1)
def velvet_f(name, c): a = img(M + "fabric.velvet/a_0.png", N, 2); n = T.noise(41, 3, 60, 1.3) * .5; save(name, recol(a, c, .1, .6) * (1 + .10 * n)[..., None], nrm(M + "fabric.velvet/n_0.png", N, 2) * .6, .72 + .05 * n, h=T.noise(42, 90, 1000, .3) * .28)
def velvet_g(): velvet_f("velvet_g", "#1d3a2c")
def velvet_r(): velvet_f("velvet_r", "#5c1216")
def velvet_b(): velvet_f("velvet_b", "#1c2a42")
def knit(): d = A + "Fabric019/Fabric019_"; save("knit", recol(img(d + "1K-JPG_Color.jpg", N, 2), "#cbbda3", .4, 1.2), nrm(d + "1K-JPG_NormalGL.jpg", N, 2), .93)
def carpet_w(): a = img(M + "floor.carpet-wool/a_0.png", N, 2); save("carpet_w", recol(a, "#7d705c", .4, 1.), nrm(M + "floor.carpet-wool/n_0.png", N, 2), .96)


# ---- outside ------------------------------------------------------------------------------------------------------------------------------------------
def ph(name, src, c=None, sat=.9, con=1., flat=0, k=1.):
    d = f"{H}{src}/{src}_"; a = img(d + "diff_1k.jpg"); f = lambda q: os.path.exists(d + q); save(name, recol(a, c, sat, con, flat) if c else a, nrm(d + "nor_gl_1k.jpg"), rough(d + "MetallicSmoothness.png") if f("MetallicSmoothness.png") else .85, o=img(d + "ao_1k.jpg")[..., 0] if f("ao_1k.jpg") else 1, k=k)
def lawn(): ph("lawn", "leafy_grass", "#3d4a22", .8, 1., 160)
def mud(): ph("mud", "brown_mud_leaves_01")
def sand(): ph("sand", "coast_sand_01", "#8a7759", .7, 1., 160)
def pave(): ph("pave", "concrete_pavement_02")
def rock(): ph("rock", "mossy_rock")
def trail(): ph("trail", "rocky_trail")
def wild(): ph("wild", "forrest_ground_01", "#474a2c", .75, 1.05, 200)                                 # a lawn nobody has cut for years: moss, twigs, last year's leaves
def litter(): d = E + "forrest_ground_03_2k_jpg/forrest_ground_03_"; save("litter", recol(img(d + "diff_2k.jpg"), "#5c4733", .8, 1.1, 260), nrm(d + "nor_2k.jpg"), rough(d + "rough_2k.jpg"), o=img(d + "AO_2k.jpg")[..., 0])   # dry needles and stalks


def treadp():
    """checker plate that was painted once: the bumps are bare and bright, rust sits between them (.8 m)"""
    d = A + "DiamondPlate001/DiamondPlate001_"; a = img(d + "1K-JPG_Color.jpg"); g = nrm(d + "1K-JPG_NormalGL.jpg"); r = rough(d + "MetallicSmoothness.png"); s = np.hypot(g[..., 0], g[..., 1]); e = T.smooth(nd.gaussian_filter(s, 5, mode="wrap"), .10, .42); m, b, f = T.n01(71, 5, 200, 1.3), T.n01(72, 2, 16, 1.2), T.n01(73, 60, 800, .8); q = np.clip(m * .6 + b * .4, 0, 1)
    ru = np.stack([.12 + .26 * f, .055 + .10 * f, .03 + .028 * f], -1); pa = hexc("#5b6664") * (.7 + .5 * m)[..., None]; st = np.ones(3) * (.34 + .16 * f)[..., None]; k = T.smooth(q + .25 * (f - .5), .50, .56)[..., None]; c = pa + (ru - pa) * k; w = (e * T.smooth(b, .30, .62))[..., None]; c = c + (st - c) * w * .8; save("treadp", c, g * 1.1, np.clip(.52 + .36 * k[..., 0] - .22 * w[..., 0], .2, .95), w[..., 0] * .8, 1 - .3 * k[..., 0] * (1 - e), h=k[..., 0] * f * 2.)


if __name__ == "__main__":
    for n in sys.argv[1:]: globals()[n]()
