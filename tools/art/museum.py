"""Real 19th century wallpapers, friezes and silks (Cooper Hewitt, Smithsonian Design Museum, CC0) turned into tileable materials.
python museum.py look ID…        finds the repeat, writes a sheet to judge it        python museum.py [NAME…]   writes TEXDIR/NAME_{a,r,n}.png"""
import sys, os, numpy as np
from PIL import Image
from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS = None
SRC = os.environ.get("MUSEUM", "/tmp/claude-0/s/544605272764/scratchpad/dl/sim/full"); OUT = os.environ.get("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.clip(a, 0, None) ** (1 / 2.4) - .055)


def load(i, crop=(0, 0, 1, 1), px=2600, rot=0.0):
    im = Image.open(f"{SRC}/{i}.jpg").convert("RGB"); im = im.rotate(rot, Image.BICUBIC, expand=False) if rot else im; w, h = im.size; im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h))); k = px / max(im.size)
    return np.asarray(im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.LANCZOS) if k < 1 else im, np.float32) / 255


def corr(a, n=900):
    """normalised autocorrelation (overlap corrected) of the pattern without its slow stains"""
    k = n / max(a.shape[:2]); g = nd.zoom(a, (k, k, 1), order=1); g = g - nd.gaussian_filter(g, (40, 40, 0)); H, W = g.shape[:2]; m = np.ones((H, W)); F = lambda q: np.fft.rfft2(q, (2 * H, 2 * W)); M = F(m); I = lambda q: np.fft.irfft2(q, (2 * H, 2 * W))
    num = sum(I(np.abs(F(g[..., c])) ** 2) for c in range(3)); e = F((g ** 2).sum(-1)); den = np.sqrt(np.maximum(I(e * np.conj(M)), 1e-6) * np.maximum(I(M * np.conj(e)), 1e-6)); ov = I(np.abs(M) ** 2) / (H * W); r = np.where(ov > .06, num / den, 0); return np.fft.fftshift(r), k


def peaks(a, top=14):
    r, k = corr(a); H, W = r.shape; mx = nd.maximum_filter(r, 25); y, x = np.where((r == mx) & (r > .12)); o = np.argsort(-r[y, x]); out = []
    for i in o[:60]:
        dy, dx = y[i] - H // 2, x[i] - W // 2
        if dy < 0 or (dy == 0 and dx <= 0): continue
        out.append((round(float(r[y[i], x[i]]), 3), round(dx / k), round(dy / k)))
    return out[:top]



def refine(a, vs, r=14):
    """sub-pixel lattice vectors: best place of the full resolution autocorrelation near the rough guess"""
    g = a @ np.array([.3, .55, .15], np.float32); g = g - nd.gaussian_filter(g, 60); H, W = g.shape; G = np.fft.rfft2(g, (2 * H, 2 * W)); q = np.fft.irfft2(np.abs(G) ** 2, (2 * H, 2 * W)); out = []
    for dx, dy in vs:
        P = np.array([[q[(int(round(dy)) + j) % (2 * H), (int(round(dx)) + i) % (2 * W)] / max(1, (H - abs(dy + j)) * (W - abs(dx + i))) for i in range(-r, r + 1)] for j in range(-r, r + 1)]); j, i = np.unravel_index(P.argmax(), P.shape); f = lambda m, c, p: 0 if m == 0 or p == 0 else .5 * (m - p) / (m - 2 * c + p) if abs(m - 2 * c + p) > 1e-12 else 0
        ox = f(P[j, i - 1], P[j, i], P[j, i + 1]) if 0 < i < 2 * r else 0; oy = f(P[j - 1, i], P[j, i], P[j + 1, i]) if 0 < j < 2 * r else 0; out.append(np.array([round(dx) + i - r + ox, round(dy) + j - r + oy]))
    return out


def cell(a, A, B, half=None, size=(1024, 1024), feather=70, seed=1, white=None):
    """one repeat, every spot taken from the cleanest of all its copies in the scan. a: picture, A and B: repeat to the right and down, half: the drop. Seamless by construction"""
    H, W = a.shape[:2]; cw, ch = size; tear = None if white is None else nd.gaussian_filter(nd.binary_dilation(a.min(-1) > white, iterations=9).astype(np.float32), 5); low = nd.gaussian_filter(a.mean(-1), min(A[0], B[1]) * .45, mode="nearest"); a = a / (low / low.mean())[..., None] ** .85                 # stains and uneven light out
    s, t = np.meshgrid((np.arange(cw) + .5) / cw, (np.arange(ch) + .5) / ch); O = np.array([W / 2, H / 2]) - (A + B) / 2; P0 = np.stack([O[k] + s * A[k] + t * B[k] for k in (0, 1)]); C = []; Q = []; rn = np.random.default_rng(seed); G = nd.zoom(nd.gaussian_filter(rn.normal(size=(24, 24)), 1.4), (H / 24, W / 24), order=1); G /= G.std()
    for h in (0, 1) if half is not None else (0,):
        for i in range(-4, 5):
            for j in range(-4, 5):
                P = P0 + (i * A + j * B + (half if h else 0))[:, None, None]; e = np.minimum(np.minimum(P[0], W - 1 - P[0]), np.minimum(P[1], H - 1 - P[1])) / feather
                if (e > 0).mean() < .01: continue
                w = np.clip(e, 0, 1); w = w * w * (3 - 2 * w); c = np.stack([nd.map_coordinates(a[..., q], P[::-1], order=1, mode="nearest") for q in range(3)], -1).astype(np.float32); g = nd.map_coordinates(G, [np.clip(P[1], 0, H - 1) * (G.shape[0] - 1) / (H - 1), np.clip(P[0], 0, W - 1) * (G.shape[1] - 1) / (W - 1)], order=1, mode="nearest"); w = w * np.exp(.9 * g); w = w if tear is None else w * np.clip(1 - 2.5 * nd.map_coordinates(tear, P[::-1], order=1, mode="nearest"), 1e-6, 1); C.append(c); Q.append(w)
    C, Q = np.stack(C), np.stack(Q); n = len(C); bl = lambda q, s: nd.gaussian_filter(q, (s, s), mode="wrap")
    if n > 2:                                                                    # a crack or a stain is in one copy only
        w = Q / (Q.sum(0) + 1e-9); m = (C * w[..., None]).sum(0)
        for _ in range(2): r = np.stack([bl(np.abs(c - m).sum(-1), 7) for c in C]); d = np.median(r[:, ::8, ::8]) + 1e-4; w = Q * np.exp(-(r / d) ** 1.5 * .8); w /= w.sum(0) + 1e-9; m = (C * w[..., None]).sum(0)
        Q = Q * np.exp(-(r / d) ** 1.5 * .8)
    w = Q ** 5; w = np.stack([bl(q, 2.5) for q in w / (w.sum(0) + 1e-12)]); w /= w.sum(0) + 1e-9; return np.clip((C * w[..., None]).sum(0), 0, 1), n


def mirror_cell(a, B=None, size=(1024, 1024), feather=60):
    """design that is the same left and right of its middle: half of it and its mirror image. a is cropped from the middle line to the join"""
    H, W = a.shape[:2]; cw, ch = size; B = np.array([0., H - feather]) if B is None else B; low = nd.gaussian_filter(a.mean(-1), W * .8, mode="nearest"); a = a / (low / low.mean())[..., None] ** .85; s, t = np.meshgrid((np.arange(cw) + .5) / cw * 2, (np.arange(ch) + .5) / ch); s = np.where(s > 1, 2 - s, s); f = lambda P: np.stack([nd.map_coordinates(a[..., q], P[::-1], order=1, mode="nearest") for q in range(3)], -1)
    P = np.stack([s * (W - 1) + t * B[0], t * B[1]]); c = f(P); k = np.clip((H - 1 - B[1] - P[1]) / feather, 0, 1); k = (k * k * (3 - 2 * k))[..., None]; w = np.clip(P[1] / feather, 0, 1)[..., None]; w = w * w * (3 - 2 * w); return np.clip(c * w + f(P + B[:, None, None]) * (1 - w), 0, 1) if H - B[1] > 8 else c, 1


# ---- from one clean repeat to a material -------------------------------------------------------------------------------------------------------------
_M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]], np.float32); _M2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]], np.float32)
def oklab(c): return np.cbrt(np.clip(lin(c) @ _M1.T, 0, None)) @ _M2.T
def hexc(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


def groups(c, k, seeds=None, it=14):
    """the inks of a print: centres in Lab (dark to light, or near the given colours) and how much of each ink is at every spot"""
    L = oklab(c); X = L[::3, ::3].reshape(-1, 3) * [1, 1.6, 1.6]; C = oklab(np.stack([hexc(s) for s in seeds])) * [1, 1.6, 1.6] if seeds else X[np.argsort(X[:, 0])[(np.linspace(.12, .88, k) * len(X)).astype(int)]]
    for _ in range(it): i = ((X[:, None] - C[None]) ** 2).sum(-1).argmin(1); C = np.stack([X[i == j].mean(0) if (i == j).sum() > 20 else C[j] for j in range(len(C))])
    if not seeds: C = C[np.argsort(C[:, 0])]
    d = ((L[..., None, :] * [1, 1.6, 1.6] - C) ** 2).sum(-1); w = np.exp(-(d - d.min(-1, keepdims=True)) / .0011); w /= w.sum(-1, keepdims=True); return C / [1, 1.6, 1.6], nd.gaussian_filter(w, (.7, .7, 0), mode="wrap").astype(np.float32)


def material(name, c, nx, ny, inks=None, seeds=None, gain=1.0, sat=1.0, tone=None, gold=None, h=.35, rough=.72, strength=1.6, weave=.10, keep=.85, old=0, flock=None, N=2048):
    """inks: per ink (new colour or None, height, roughness, metal). gold: (roughness, metal) for everything that is printed in gold. old: 0..1 age"""
    import texlib as T
    H, W = c.shape[:2]; l = lin(c); lum = (l @ np.array([.21, .72, .07], np.float32))[..., None]; hh = np.zeros((H, W), np.float32); rr = np.full((H, W), rough, np.float32); mm = np.zeros((H, W), np.float32)
    if inks:
        C, w = groups(c, len(inks), seeds); o = np.zeros_like(l); cl = [(lin(np.zeros(3)) if False else None) for _ in inks]; m0 = [(l * w[..., i:i + 1]).sum((0, 1)) / (w[..., i].sum() + 1e-6) for i in range(len(inks))]; hh[:] = 0; rr[:] = 0
        for i, (new, q, r, m) in enumerate(inks): t = lin(hexc(new)) if new else m0[i]; f = l / m0[i]; f = f * keep + (lum / lum[w[..., i] > .5].mean() if (w[..., i] > .5).any() else 1) * (1 - keep); o += w[..., i:i + 1] * t * np.clip(f, .25, 2.6); hh += w[..., i] * q; rr += w[..., i] * r; mm += w[..., i] * m
        l = o
    else: hh = np.clip(nd.gaussian_filter(lum[..., 0], 1.0, mode="wrap") / (lum.mean() * 2.2), 0, 1) * h
    if gold:
        q = oklab(c); ch = np.hypot(q[..., 1], q[..., 2]); hu = np.degrees(np.arctan2(q[..., 2], q[..., 1])); lo = np.quantile(q[..., 0], gold[2] if len(gold) > 2 else .5); g = np.clip((ch - .055) / .03, 0, 1) * np.clip((hu - 62) / 10, 0, 1) * np.clip((112 - hu) / 10, 0, 1) * np.clip((q[..., 0] - lo) / .08, 0, 1); g = nd.gaussian_filter(g, .8, mode="wrap"); rr = rr * (1 - g) + gold[0] * g; mm = np.maximum(mm, g * gold[1]); hh += g * .25
    if tone: k = lin(hexc(tone[0])); k = k / (k @ [.21, .72, .07]); l = l * (1 - tone[1]) + (l @ np.array([.21, .72, .07], np.float32))[..., None] * k * tone[1]
    lu = (l @ np.array([.21, .72, .07], np.float32))[..., None]; l = np.clip((lu + (l - lu) * sat) * gain, 0, 1); f = lambda q: np.asarray(np.tile(q, (ny, nx) + (1,) * (q.ndim - 2)))
    from PIL import Image as I
    up = lambda q: np.asarray(I.fromarray(q.astype(np.float32)).resize((N, N), I.BICUBIC)); fit = lambda q: up(f(q)) if q.ndim == 2 else np.stack([up(f(q[..., i])) for i in range(3)], -1)
    det = nd.gaussian_filter(lum[..., 0], .6, mode="wrap") - nd.gaussian_filter(lum[..., 0], 3, mode="wrap"); hh = nd.gaussian_filter(hh, .8, mode="wrap") + det / (lum.mean() + 1e-3) * .35
    a, hh, rr, mm = srgb(fit(l)), fit(hh), fit(rr), fit(mm); u, v = T.uv(); fib = T.noise(5, 120, 1024, .5) * .5 + T.noise(6, 300, 1024, .2, .15, 1) * .5; a = a * (1 + .035 * np.clip(fib, -2, 2))[..., None]; hh = hh + fib * weave * .35 + (.5 + .5 * np.sin(v * 2 * np.pi * 512)) * weave * .35
    a = a * (1 + .05 * np.clip(T.noise(7, 1, 6, 1.6), -2, 2))[..., None]
    if old:                                                                      # damp that ran down, brown rings, soot, rubbed places, small tears
        n1 = T.n01(21, 1, 200, 1.5); run = T.smooth(T.n01(22, 2, 500, 1.2, .07, 1), .58, .80); fox = T.smooth(T.n01(23, 12, 400, 1.0), .70, .84); q = T.n01(24, 1, 60, 1.7); ring = np.exp(-((q - .60) / .012) ** 2) + .5 * np.exp(-((q - .66) / .010) ** 2); wear = T.smooth(T.n01(25, 6, 900, 1.05), .64, .80)
        g = a.mean(-1, keepdims=True); a = a * (1 - .30 * old) + g * .30 * old; a = a * (1 - old * (.30 * n1 + .34 * run + .30 * T.smooth(q, .60, .75)))[..., None] ; a = a + (np.array([.30, .19, .09]) - a) * (np.clip(ring * .45 + fox * .5, 0, 1) * old * .8)[..., None]; a = a + (np.array([.46, .40, .31]) * .8 - a) * (wear * old * .34)[..., None]; rr = np.clip(rr + old * (.12 + wear * .2), 0, 1); mm = mm * (1 - old * (.35 + .6 * wear)); hh = hh - wear * .22 * old + T.noise(26, 3, 60, 1.6) * .10 * old
    T.save(OUT, name, a, hh, rr, strength, mm, aoamt=.35); print(" ", name, "mean", np.round(a.mean((0, 1)), 3), flush=True)


# scan, crop, repeat right, repeat down, drop
P = {"8DFA665E43022": ((.06, .02, .95, .97), (940, -3.5), (1.3, 1234.5), (470.7, 615.4)), "151623_01": ((.05, .03, .93, .95), (1599.2, -4.5), (14.2, 2490.8), (803.9, 1243.2)), "0949B79063022": ((.05, .02, .95, .96), (1494.1, -11), (9.9, 1743), (753.2, 874.4)), "5A9DED8458542": ((.03, .03, .96, .95), (942.5, -1.5), (8.9, 1375.8), None),
     "1979-91-605-a": ((.05, .03, .965, .97), (449.2, 1.8), (-.9, 589.2), (224, 295)), "161522_01": ((.03, .03, .97, .97), (709, 2.3), (-1.4, 1252.2), (354, 627)), "160715_01": ((.03, .03, .97, .97), (1555, 4.1), (-2.7, 1645.6), (784.7, 826)), "849368525C0C2": ((.08, .03, .93, .96), (896.6, 11.7), (-10.3, 938.6), (443.6, 474.6)),
     "F5F447E9D07C2": ((.05, .04, .95, .96), (1491.5, -12.3), (22.2, 1568.4), (761.2, 782.3)), "161281_02": ((.03, .03, .97, .97), (859.8, 1.6), (-1.9, 1129.1), (429.2, 565)), "C6276123DD312": ((.04, .03, .93, .97), (1332.5, 3.8), (-11.2, 1395.8), (661.4, 705)), "0FDC110820622": ((.04, .03, .96, .95), (2681, -44), (36.6, 1827.7), (1367.1, 883.7)),
     "1980-73-26": ((.025, .025, .97, .975), (1696.9, -2.7), (2.7, 2467.4), (851.8, 1229.9)), "1952-147-2": ((.075, .055, .92, .95), (1690, 0), (-23, 1840), None)}
# silks: half of a design that is the same left and right. crop from its middle line to the selvedge, repeat down (0 = the whole piece)
PM = {"4E668E62F4A72": ((.500, .03, .915, .97), (2, 1228)), "4190B354079F2": ((.505, .03, .925, .97), (2, 1060)), "996A3D79CE3B2": ((.515, .03, .925, .97), None), "F24AC5C99A9D2": ((.500, .05, .935, .93), None), "1981-65-42": ((.497, .03, .955, .97), None)}
WHITE = {"151623_01": .62}
G = lambda i, nx, ny, **k: (i, nx, ny, k)
JOBS = dict(
    wp_bed=G("8DFA665E43022", 4, 3, gain=.62, sat=.95, rough=.62, gold=(.45, .25)), wp_bed_old=G("8DFA665E43022", 4, 3, gain=.55, sat=.8, rough=.75, old=1),
    wp_hall=G("1980-73-26", 3, 2, inks=[("#7d6636", .55, .40, .55), ("#0f2f2e", .0, .66, 0)], strength=1.9), wp_hall_old=G("1980-73-26", 3, 2, inks=[("#6d5f3c", .55, .58, .25), ("#142c2a", .0, .80, 0)], strength=1.9, old=1),
    wp_suite=G("151623_01", 3, 2, gain=.55, sat=1.05, rough=.60, gold=(.40, .55, .55)), wp_lounge=G("0949B79063022", 2, 2, gain=.58, sat=.95, rough=.55, gold=(.40, .45, .0)), wp_lounge_old=G("0949B79063022", 2, 2, gain=.46, sat=.8, rough=.75, old=1),
    wp_dining=G("1979-91-605-a", 4, 3, gain=.62, rough=.66, gold=(.40, .5)), wp_library=G("5A9DED8458542", 3, 2, gain=.62, rough=.88, gold=(.36, .75, .8)), wp_landing=G("161522_01", 5, 3, gain=.42, rough=.62), wp_cinema=G("161281_02", 4, 3, gain=.42, rough=.7), wp_smoke=G("0FDC110820622", 2, 3, gain=.75, rough=.6, gold=(.42, .5)),
    cp_gold=G("160715_01", 2, 2, gain=.72, sat=.9, rough=.72, gold=(.42, .45, .0)), cp_rose=G("849368525C0C2", 3, 3, gain=.68, rough=.7, gold=(.42, .4)), silk_gold=G("4E668E62F4A72", 2, 2, inks=[("#7c5a22", 0, .52, 0), ("#a8833c", .35, .34, .15)], strength=.9), silk_blue=G("4190B354079F2", 3, 4, inks=[("#1b2a3a", 0, .55, 0), ("#37506a", .35, .36, .1)], strength=.9), silk_red=G("996A3D79CE3B2", 2, 1, inks=[("#3d0b10", 0, .55, 0), ("#6d1a20", .35, .36, .1)], strength=.9), silk_green=G("4190B354079F2", 3, 4, inks=[("#14261d", 0, .55, 0), ("#345440", .35, .36, .1)], strength=.9),
    velvet_cut=G("F24AC5C99A9D2", 3, 2, inks=[("#123126", .6, .82, 0), ("#8d7a38", 0, .42, .25)], strength=1.7), flock_red=G("1981-65-42", 2, 2, inks=[("#3c070b", 0, .60, 0), ("#5f1015", .5, .85, 0)], strength=1.5), cp_white=G("F5F447E9D07C2", 2, 2, gain=.85, rough=.78), wall_nursery=G("1952-147-2", 2, 2, gain=.80, rough=.80))


def build(name):
    i, nx, ny, k = JOBS[name]; f = f"{SRC}/../cells/{i}.npy"; os.makedirs(os.path.dirname(f), exist_ok=True)
    if i in PM:
        if not os.path.exists(f): crop, B = PM[i]; a = load(i, crop); c, _ = mirror_cell(a, None if B is None else np.array(refine(a, [B])[0])); np.save(f, c.astype(np.float32))
        return material(name, np.load(f), nx, ny, **k)
    crop, A, B, h = P[i]
    if not os.path.exists(f): c, n = cell(load(i, crop), np.array(A, float), np.array(B, float), None if h is None else np.array(h, float), (1024, 1024), white=WHITE.get(i)); np.save(f, c.astype(np.float32))
    material(name, np.load(f), nx, ny, **k)


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] != "none":
    if sys.argv[1] == "look": [print(i, *peaks(load(i))) for i in sys.argv[2:]]
    else: [build(n) for n in (sys.argv[1:] if sys.argv[1] != "all" else JOBS)]
