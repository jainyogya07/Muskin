"""Carved ornament sheet (the same carving in gold leaf, dark oak, mahogany and plaster) and cobweb cards.   python textures10.py carve web
Regions of the carving: props_hall.REG. The crest over mirrors, frames and wardrobes carries the sign of the house: an eye."""
import os, sys, numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
import texlib as T, ornament as O
from ornament import Relief, bez, arc
OUT = os.environ.get("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex"); N = 2048


def band(h=256):
    """laurel garland, repeats"""
    R = Relief(2048, h, wrapx=True); c = h / 2; n = 16
    for k in range(n):
        x = k * 2048 / n; p = 2048 / n
        for s in (-1, 1): R.leaf(bez([(x, c + s * 4), (x + p * .35, c + s * h * .16), (x + p * .8, c + s * h * .30), (x + p * 1.35, c + s * h * .30)]), h * .105, 1., 3.2, .5); R.bead(x + p * .92, c + s * h * .11, h * .045, 1.1)
        R.leaf([(x - p * .1, c), (x + p * .5, c), (x + p * 1.15, c)], h * .085, 1.15, 3, .5)
    for k in range(4):
        x = k * 512 + 40
        for o in (-26, 0, 26): R.stem([(x + o - 34, c - h * .44), (x + o, c), (x + o + 34, c + h * .44)], h * .046, h * .046, 1.35, .25)
    return R


def eggs(h=128):
    R = Relief(2048, h, wrapx=True); n = 16; p = 2048 / n
    for k in range(n):
        x = (k + .5) * p; R.bead(x, h * .44, h * .30, 1.25, .82, 1.15); a = np.linspace(-.5, np.pi + .5, 40); R.stem(np.stack([x + p * .42 * np.cos(a), h * .40 + h * .47 * np.sin(a)], -1), h * .045, h * .045, .8); R.leaf([(x + p / 2, h * .04), (x + p / 2, h * .45), (x + p / 2, h * .90)], h * .09, .9, 1.2, .2)
    for k in range(64): R.bead((k + .5) * 32, h * .035, h * .030, .7)
    return R


def capital(w=384, h=512):
    R = Relief(w, h); c = w / 2; b = h * .97
    for s in (-1, 1): R.leaf(bez([(c + s * w * .20, b), (c + s * w * .40, h * .70), (c + s * w * .46, h * .40), (c + s * w * .40, h * .26)]), w * .125, .85, 7, .55); R.leaf(bez([(c + s * w * .10, b), (c + s * w * .22, h * .70), (c + s * w * .24, h * .45), (c + s * w * .16, h * .30)]), w * .110, .95, 7, .6)
    R.leaf([(c, b), (c, h * .66), (c, h * .34)], w * .165, 1.2, 8, .6)
    for s in (-1, 1): R.scroll(c + s * w * .30, h * .145, w * .135, np.pi / 2 - s * .2, 1.35, s, w * .036, 1.25, 0, ros=True)
    R.stem([(c - w * .30, h * .035), (c, h * .075), (c + w * .30, h * .035)], w * .030, w * .030, 1.2, .3); R.rosette(c, h * .14, w * .10, 7, 1.25); return R


def drop(w=256, h=512):
    """hanging chain of husks from a bow"""
    R = Relief(w, h); c = w / 2
    for s in (-1, 1): R.stem(bez([(c, h * .11), (c + s * w * .30, h * .0), (c + s * w * .46, h * .08), (c, h * .115)]), w * .040, w * .034, 1., .35); R.stem(bez([(c, h * .115), (c + s * w * .16, h * .19), (c + s * w * .22, h * .20), (c + s * w * .38, h * .30)]), w * .038, w * .020, .9, .35)
    y = h * .13
    for k, l in enumerate((.20, .18, .16, .14, .11)):
        for s in (-1, 1): R.leaf(bez([(c, y), (c + s * w * (.20 - .02 * k), y + h * l * .35), (c + s * w * (.16 - .018 * k), y + h * l * .95)]), w * (.085 - .008 * k), .9, 3, .5)
        R.leaf([(c, y), (c, y + h * l * .5), (c, y + h * l)], w * (.075 - .006 * k), 1.1, 3, .5); y += h * l * .98; R.bead(c, y, w * .045, 1.2)
    return R


def crest(w=1024, h=512):
    """over a frame: an eye between leaves"""
    R = Relief(w, h); c = w / 2; e = h * .60; a, b = 128., 58.
    for k, q in enumerate(np.radians(np.linspace(18, 162, 11))): l = 1 + .35 * np.sin(q) ** 3; p0 = np.array([c + a * .95 * np.cos(q), e - b * 1.05 * np.sin(q)]); d = np.array([np.cos(q) * 1.12, -np.sin(q)]); R.leaf([p0, p0 + d * 74 * l, p0 + d * 150 * l], 27, .95, 3.4, .7)
    for s in (-1, 1):
        R.scroll(c + s * w * .285, h * .60, h * .185, np.pi / 2 + s * 1.2, 1.35, -s, h * .038, 1.1, 6, h * .068); R.scroll(c + s * w * .415, h * .775, h * .105, np.pi / 2 + s * 1.3, 1.2, s, h * .026, .95, 4, h * .042)
        R.leaf(bez([(c + s * w * .10, h * .90), (c + s * w * .24, h * .99), (c + s * w * .38, h * .86), (c + s * w * .49, h * .95)]), h * .062, .95, 7); R.leaf(bez([(c + s * w * .20, h * .44), (c + s * w * .28, h * .26), (c + s * w * .36, h * .30), (c + s * w * .43, h * .16)]), h * .060, .9, 6); R.leaf(bez([(c + s * w * .07, h * .84), (c + s * w * .15, h * .80), (c + s * w * .17, h * .90), (c + s * w * .13, h * .98)]), h * .040, 1., 4)
        for j in range(5): R.bead(c + s * (w * .455 + j * 9), h * (.62 - j * .035), 9 - j, 1.)
    X, Y = np.meshgrid(np.arange(w) + .5, np.arange(h) + .5); u = (X - c) / a; up = e - b * 1.10 * np.sqrt(np.clip(1 - u ** 2, 0, 1)) ** 1.15; lo = e + b * .72 * np.sqrt(np.clip(1 - u ** 2, 0, 1)) ** 1.3; ins = (np.abs(u) < 1) & (Y > up) & (Y < lo); R.H[ins] = 0; ball = .30 + .75 * np.sqrt(np.clip(1 - ((X - c) / (a * 1.02)) ** 2 - ((Y - e) / (b * 1.7)) ** 2, 0, 1)); d = np.hypot(X - c, Y - (e - 8)); ball = ball + .10 * T.smooth(44 - d, 0, 4) - .16 * T.smooth(20 - d, 0, 6) + .05 * np.cos(np.arctan2(Y - e + 8, X - c) * 28) * ((d < 42) & (d > 21)); R.H[ins] = ball[ins]; R.M[ins] = 1
    q = np.linspace(-1, 1, 90); R.stem(np.stack([c + a * 1.03 * q, e - b * 1.10 * np.sqrt(np.clip(1 - q ** 2, 0, 1)) ** 1.15 - 4], -1), 11, 11, 1.45, .2); R.stem(np.stack([c + a * 1.03 * q, e + b * .72 * np.sqrt(np.clip(1 - q ** 2, 0, 1)) ** 1.3 + 3], -1), 8, 8, 1.2, .2); R.stem(np.stack([c + a * 1.15 * q, e - b * 1.55 * np.sqrt(np.clip(1 - q ** 2, 0, 1)) - 6], -1), 7, 7, .95); return R


def height():
    from props_hall import REG
    H = np.zeros((N, N), np.float32); M = np.zeros((N, N), np.float32); rs = Relief(384, 384); rs.rosette(192, 192, 180, 8, 1.2); rs.rosette(192, 192, 96, 8, 1.45, np.pi / 8)
    for n, R in dict(rin=O.rinceau(2048, 512, 4), laur=band(), eb=eggs(), cart=O.cartouche(1024), rose=rs, cap=capital(), plate=drop(), crest=crest()).items(): x0, y0, x1, y1 = REG[n]; H[y0:y1, x0:x1] = R.H; M[y0:y1, x0:x1] = R.M
    return H, M, REG


def carve():
    H, M, REG = height(); np.save(OUT + "/carve_h.npy", H.astype(np.float32)); np.save(OUT + "/carve_m.npy", M.astype(np.float32)); bl = lambda s: nd.gaussian_filter(H, s); cav = np.clip(np.clip(bl(5) - H, 0, None) * 2.6 + np.clip(bl(16) - H, 0, None) * 1.3, 0, 1); top = np.clip((H - bl(9)) * 2.2, 0, 1); chis = T.noise(3, 60, 900, .9, .4, 1.) * .012; h2 = H + chis; dust = T.n01(8, 3, 120, 1.4); n = T.normal(h2, 26.)
    def out(name, a, r, m): A = np.clip(a, 0, 1); [Image.fromarray((np.clip(q, 0, 1) * 255 + .5).astype(np.uint8)).save(f"{OUT}/{name}_{k}.png", compress_level=1) for k, q in (("a", A), ("n", n * .5 + .5 if n.min() < -.01 else n), ("r", np.stack([1 - .75 * cav, np.broadcast_to(np.clip(r, .05, 1), H.shape), np.broadcast_to(m, H.shape)], -1)))]; print(" ", name, np.round(A.mean((0, 1)), 3), flush=True)
    c = T.col; t = lambda q: np.clip(q, 0, 1)[..., None]; leaf = T.n01(5, 8, 300, 1.2); g = c("#c4953c") * (1 + .12 * (leaf - .5))[..., None]; g = g * (1 - t(top * .55 * (dust > .52))) + c("#8a3a1c") * t(top * .55 * (dust > .52)); g = g * (1 - t(cav * .92)) + c("#2a1a0c") * t(cav * .92); out("carve_gold", g, .27 + .30 * cav + .10 * (dust - .5) + .06 * leaf, 1 - .85 * np.clip(cav * 1.3, 0, 1))
    im = lambda f: np.asarray(Image.open(f"{OUT}/{f}_a.png").convert("RGB").resize((N, N)), np.float32) / 255
    for nm, s, k in (("carve_oak", "oak_dark", 1.12), ("carve_mahog", "mahog", 1.08)): w = im(s); w = w * k * (1 + .35 * t(top)); w = w * (1 - t(cav * .85)) + c("#0c0705") * t(cav * .85); out(nm, w, .36 + .34 * cav - .08 * top, 0)
    p = np.ones((N, N, 3), np.float32) * c("#d6cfc0") * (1 + .05 * (dust - .5))[..., None]; p = p * (1 - t(cav * .8)) + c("#6a5f50") * t(cav * .8); out("carve_white", p, .82, 0)


def web():
    """card sheet 1024: corner web (upper left), single threads (upper right), hanging drape (lower half). colour = grey, transparency in the alpha of _a"""
    n = 2048; rn = np.random.default_rng(4); L = np.zeros((n, n), np.float32)
    def line(p, w=1.6, a=.9):
        im = Image.new("L", (n, n), 0); ImageDraw.Draw(im).line([tuple(q) for q in p], fill=int(255 * a), width=max(1, int(round(w)))); np.maximum(L, np.asarray(im, np.float32) / 255, out=L)
    m = n // 2; S = 12; an = np.radians(np.linspace(2, 88, S)) + rn.normal(0, .018, S); ln = m * .96 * (.74 + .25 * rn.random(S)); E = [np.array([np.cos(a), np.sin(a)]) * l for a, l in zip(an, ln)]
    for e in E: line([(2, 2), e], 2.4)
    for r in np.r_[np.linspace(.07, .97, 21) + rn.normal(0, .006, 21)]:
        for i in range(S - 1):
            if rn.random() < .10 + .22 * (r > .8): continue
            a, b = E[i] * r, E[i + 1] * r; c = (a + b) / 2 * (1 - .10 - .05 * rn.random()); t = np.linspace(0, 1, 9)[:, None]; line((1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b, 1.6, .75)
    for k in range(26):                                                             # threads, some torn ones hang
        x = m + rn.random() * m * .94 + 20; y1 = m * (.25 + .7 * rn.random()); t = np.linspace(0, 1, 24); line(np.stack([x + 26 * np.sin(t * 5 + k) * t + rn.normal(0, 60) * t, t * y1], -1), 1.6 + (k % 5 == 0), .55 + .35 * rn.random())
    for k in range(44): a, b = sorted(rn.random(2) * n * .98); d = (30 + 480 * rn.random() ** 1.6) * min(1, (b - a) / 700 + .2); t = np.linspace(0, 1, 40); line(np.stack([a + (b - a) * t, m + 6 + 4 * d * t * (1 - t) + 5 * np.sin(t * 13 + k)], -1), 1.7, .6)
    for k in range(60): x = rn.random() * n; y = rn.random() ** 2 * m * .16; t = np.linspace(0, 1, 16); line(np.stack([x + rn.normal(0, 46) * t, m + y + t * (40 + 420 * rn.random() ** 2)], -1), 1.6, .5)
    soft = nd.gaussian_filter(L, 7) * 1.1 + nd.gaussian_filter(L, 28) * .9; cl = np.random.default_rng(6).random((n, n)) > .99985; bits = nd.gaussian_filter(cl.astype(np.float32), 3.2); bits = np.clip(bits / bits.max() * 1.5, 0, 1) * (soft > .06); al = np.clip(nd.gaussian_filter(L, .7) * 1.0 + soft * .42 + bits * .8, 0, 1); al[:2] = 0; al[:, :2] *= 1; g = .62 + .2 * L - .25 * bits; a = np.stack([g * 1.0, g * .985, g * .95, al], -1); im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), "RGBA").resize((1024, 1024), Image.LANCZOS); im.save(OUT + "/webcard_a.png"); Image.new("RGB", (64, 64), (128, 128, 255)).save(OUT + "/webcard_n.png"); Image.new("RGB", (64, 64), (255, 230, 0)).save(OUT + "/webcard_r.png"); print("  webcard", round(float(al.mean()), 3))


if __name__ == "__main__":
    for n in sys.argv[1:]: globals()[n]()
