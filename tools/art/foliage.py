"""python foliage.py [name…]   card textures with cover in alpha: leafcard (2x2 sprays of small oval leaves), ivycard (2x2), grasscard (4x1 tufts, root at the bottom), treecard (2x2 far trees, root at the bottom)
Everything is drawn at double size: colour, height (for the normal map) and cover."""
import sys, os, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from texlib import normal
TEX = os.environ.get("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex"); N = 1024; K = 2


class Sheet:
    def __init__(s, seed, w=N, h=N): s.w, s.h = w * K, h * K; s.c = Image.new("RGB", (s.w, s.h)); s.z = Image.new("F", (s.w, s.h)); s.a = Image.new("L", (s.w, s.h)); s.dc, s.dz, s.da = (ImageDraw.Draw(i) for i in (s.c, s.z, s.a)); s.r = np.random.default_rng(seed)
    def poly(s, p, col, z): q = [tuple(x) for x in p]; s.dc.polygon(q, fill=tuple(int(np.clip(v, 0, 255)) for v in col)); s.dz.polygon(q, fill=float(z)); s.da.polygon(q, fill=255)
    def stroke(s, p, w0, w1, col, z):
        p = np.asarray(p, float); n = len(p); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; m = np.stack([-t[:, 1], t[:, 0]], 1); w = np.linspace(w0, w1, n)[:, None] / 2
        for lo, hi, k, dz in ((-1, -.2, .7, 0), (-.2, .4, 1.15, 1.2), (.4, 1, .85, .4)): s.poly(np.r_[p + m * w * lo, (p + m * w * hi)[::-1]], np.array(col) * k, z + dz * w0 * .2)
    def leaf(s, o, ang, L, W, col, z, lobes=0, fold=None):
        """a leaf seen a little from the side: two halves of different light, a paler rib"""
        r = s.r; t = np.linspace(0, 1, 9); d = np.array([np.cos(ang), np.sin(ang)]); n = np.array([-d[1], d[0]]); bend = r.uniform(-.25, .25); rib = o + np.outer(t * L, d) + np.outer(np.sin(t * np.pi) * bend * L * .5, n); fold = r.uniform(.35, 1) if fold is None else fold
        if lobes: f = np.array([.05, .55, .80, .62, 1.0, .74, .42, .28, .0])
        else: f = np.sin(np.pi * t ** .8) ** .8
        for sg, k in ((1, 1.12), (-1, .78)): e = rib + n * (f * W / 2 * sg * (1 if sg > 0 else fold))[:, None]; s.poly(np.r_[rib, e[::-1]], np.array(col) * k, z + (3 if sg > 0 else -1))
        s.dc.line([tuple(q) for q in rib], fill=tuple(int(min(255, v * 1.45 + 6)) for v in col), width=max(1, int(W * .05))); s.dz.line([tuple(q) for q in rib], fill=z - 2., width=max(1, int(W * .06)))
    def save(s, name, strength=.35, rough=.42):
        A = np.asarray(s.a, np.float32) / 255; C = (np.asarray(s.c, np.float32) / 255) ** 2.2; Z = np.asarray(s.z, np.float32); down = lambda q: q.reshape(s.h // K, K, s.w // K, K, *q.shape[2:]).mean((1, 3)); a = down(A); c = down(C * A[..., None]) / np.maximum(a, 1e-3)[..., None]; z = down(nd.gaussian_filter(Z, 1.0))
        i = nd.distance_transform_edt(a < .3, return_distances=False, return_indices=True); c = c[i[0], i[1]]; c = np.where((a > .3)[..., None], c, nd.gaussian_filter(c, (6, 6, 0))); al = np.clip(nd.gaussian_filter(a, .6) * 1.25, 0, 1)
        u8 = lambda q: (np.clip(q, 0, 1) * 255 + .5).astype(np.uint8); Image.fromarray(np.dstack([u8(c ** (1 / 2.2)), u8(al)])).save(f"{TEX}/{name}_a.png"); Image.fromarray(u8(normal(z.astype(np.float32), strength) * .5 + .5)).save(f"{TEX}/{name}_n.png"); n = np.clip(z / max(z.max(), 1), 0, 1); Image.fromarray(u8(np.dstack([.45 + .55 * n, np.full_like(a, rough), 0 * a]))).save(f"{TEX}/{name}_r.png"); print(name, "cover", round(float((al > .45).mean()), 3))


GREEN = lambda r, k=1.: np.array([30, 44, 20]) * r.uniform(.6, 1.45) * k + np.array([r.uniform(0, 22), r.uniform(-4, 8), 0]) * (r.random() < .35)
DRY = lambda r: np.array([70, 46, 22]) * r.uniform(.6, 1.2)


def leafcard():
    s = Sheet(1); r = s.r; H = s.w // 2
    for c in range(4):
        ox, oy = (c % 2) * H, (c // 2) * H; root = np.array([ox + H / 2, oy + H * .97]); L = []
        for b in range(7):
            a = -np.pi / 2 + (b - 3) * .30 + r.normal(0, .06); ln = H * r.uniform(.62, .84) * (1 - .10 * abs(b - 3)); t = np.linspace(0, 1, 14)[:, None]; p = root + np.array([np.cos(a), np.sin(a)]) * ln * t + np.array([1, 0]) * np.sin(t * 2.5) * r.normal(0, .05) * H; p[:, 0] = np.clip(p[:, 0], ox + 34, ox + H - 34); p[:, 1] = np.clip(p[:, 1], oy + 34, oy + H); L.append((p, a))
        for p, a in L: s.stroke(p, 9, 3, (38, 27, 18), 4)
        for z in range(3):
            for p, a in L:
                for i in range(2, 14):
                    for sg in (-1, 1):
                        if r.random() < .16: continue
                        ln = r.uniform(48, 82) * (1 - .25 * i / 14); an = a + sg * r.uniform(.45, 1.25); o = p[i] + r.normal(0, 7, 2); e = o + np.array([np.cos(an), np.sin(an)]) * ln
                        if ox + 5 < e[0] < ox + H - 5 and oy + 5 < e[1] < oy + H - 2: s.leaf(o, an, ln, ln * r.uniform(.44, .60), DRY(r) if r.random() < .07 else GREEN(r, .65 + .22 * z), 8 + 9 * z + r.uniform(0, 5))
    s.save("leafcard")


def ivycard():
    s = Sheet(2); r = s.r; H = s.w // 2
    for c in range(4):
        ox, oy = (c % 2) * H, (c // 2) * H; P = []
        for b in range(5):
            x = ox + H * (.16 + .17 * b) + r.normal(0, 14); y = np.linspace(oy + 20, oy + H * r.uniform(.80, .97), 22); p = np.stack([np.clip(x + np.cumsum(r.normal(0, 11, 22)), ox + 60, ox + H - 60), y], 1); P.append(p); s.stroke(p, 9, 4, (46, 34, 24), 3)
        for z in range(3):
            for p in P:
                for q in p[1:]:
                    if r.random() < .22: continue
                    an = np.pi / 2 + r.normal(0, .75); ln = r.uniform(62, 112); o = np.clip(q + r.normal(0, 26, 2), [ox + 66, oy + 14], [ox + H - 66, oy + H - 120]); e = o + np.array([np.cos(an), np.sin(an)]) * ln
                    if ox + 8 < e[0] < ox + H - 8 and e[1] < oy + H - 6: s.leaf(o, an, ln, ln * r.uniform(.95, 1.2), GREEN(r, .55 + .24 * z) * [.85, 1, .9], 8 + 10 * z + r.uniform(0, 5), lobes=1, fold=r.uniform(.6, 1))
    s.save("ivycard")


def grasscard():
    s = Sheet(3, N, N // 2); r = s.r; W = s.w // 4
    for c in range(4):
        ox = c * W
        for z in range(3):
            for i in range((58, 44, 70, 34)[c]):
                x0 = ox + W * (.5 + r.normal(0, .15)); h = s.h * r.uniform(.45, .97) * (1, .9, .62, 1)[c]; ln = r.normal(0, .26) + (x0 - ox - W / 2) / W * .8; t = np.linspace(0, 1, 9); x = x0 + ln * h * .55 * t ** 1.8; k = r.uniform(.6, 1.3) * (.6 + .22 * z); col = (np.array([58, 62, 30]) if r.random() < .62 else np.array([96, 82, 48])) * k; x = np.clip(x, ox + 6, ox + W - 6); y = s.h - h * (t - .12 * abs(ln) * t ** 3); w = r.uniform(7, 13) * (1 - t) ** .7 + 1.0; p = np.stack([x, y], 1)
                for sg, q in ((-1, .8), (1, 1.15)): s.poly(np.r_[p, (p + np.stack([sg * w, 0 * w], 1))[::-1]], col * q * (.55 + .45 * h / s.h), 4 + 8 * z)
                if c == 3 and i % 3 == 0:
                    for j in range(9): s.poly([(x[-1] + r.normal(0, 3) + a, y[-1] + j * 7 + b) for a, b in ((-4, 0), (0, -5), (4, 0), (0, 5))], np.array([92, 76, 46]) * k, 24)
    s.save("grasscard", rough=.5)


def treecard():
    s = Sheet(4); r = s.r; H = s.w // 2
    def grow(p, a, L, w, d, leafy, box):
        n = 7; q = [np.array(p, float)]; an = a
        for _ in range(n): an += r.normal(0, .10) + (-.03 * np.sign(np.cos(an)) if d > 2 else 0); q.append(q[-1] + np.array([np.cos(an), np.sin(an)]) * L / n)
        q = np.array(q); q[:, 0] = np.clip(q[:, 0], box[0] + 6, box[0] + H - 6); q[:, 1] = np.maximum(q[:, 1], box[1] + 6); s.stroke(q, max(w, 1.6), max(w * .62, 1.2), (15, 14, 12), 10 - d)
        if d >= 6 or L < 14: return
        for b in range(3 if d else 5): i = r.integers(2, n + 1) if b else n; grow(q[i], an + (r.uniform(.25, .85) * (1 if b % 2 else -1) if b else r.normal(0, .2)), L * r.uniform(.62, .82), w * r.uniform(.45, .68) if b else w * .62, d + 1, leafy, box)
        if leafy and d >= 3:
            for _ in range(12): o = q[-1] + r.normal(0, 20, 2); o = np.clip(o, [box[0] + 12, box[1] + 12], [box[0] + H - 12, box[1] + H]); e = r.uniform(4, 10); s.poly([o + e * np.array([np.cos(t), np.sin(t) * .7]) * r.uniform(.6, 1.2) for t in np.linspace(0, 6.28, 7)[:-1]], np.array([16, 20, 12]) * r.uniform(.5, 1.5), 12 + r.uniform(0, 6))
    for c, leafy in enumerate((1, 0, 1, 0)): box = ((c % 2) * H, (c // 2) * H); grow((box[0] + H / 2, box[1] + H), -np.pi / 2 + r.normal(0, .05), H * .235, 36 if c < 2 else 28, 0, leafy, box)
    s.save("treecard", rough=.8)


def hedge():
    """tile 1.1 m: small box leaves, deep and dark between"""
    s = Sheet(5); r = s.r; W = s.w; s.dc.rectangle([0, 0, W, W], fill=(5, 7, 4)); s.da.rectangle([0, 0, W, W], fill=255)
    for z in range(4):
        for i in range((1500, 1400, 1100, 700)[z]):
            o = r.uniform(0, W, 2); an = r.uniform(0, 6.28); ln = r.uniform(46, 84); wd = ln * r.uniform(.42, .6); st = r.bit_generator.state; col = DRY(r) if r.random() < .05 else GREEN(r, .28 + .26 * z); f = r.uniform(.4, 1)
            for dx in (-W, 0, W):
                for dy in (-W, 0, W):
                    q = o + [dx, dy]
                    if -90 < q[0] < W + 90 and -90 < q[1] < W + 90: k = r.bit_generator.state; s.leaf(q, an, ln, wd, col, 6 + 12 * z, fold=f); r.bit_generator.state = k
            r.uniform()
    s.save("hedge")


def stumptop():
    """cut face of the old tree, 0.8 m across: rings, heart, drying cracks, saw marks, moss at the edge, one deep axe cut"""
    n = 1024; r = np.random.default_rng(7); y, x = (np.mgrid[0:n, 0:n] + .5) / n - .5; y = -y; nz = lambda s, a=1.: (lambda q: q / q.std())(nd.gaussian_filter(r.normal(size=(n, n)), (s * a, s), mode="wrap")); X, Y = x - .03, y + .02; a = np.arctan2(Y, X); d = np.hypot(X, Y) * (1 + .05 * np.sin(a * 2 + 1) + .03 * np.sin(a * 5) + .012 * nz(26)) * 2; rings = np.sin(np.cumsum(np.interp(np.arange(4000), np.arange(0, 4000, 40), r.uniform(.6, 1.5, 100)))[np.clip((d * 2600).astype(int), 0, 3999)] * .075); rg = rings * .5 + .5
    ck = np.zeros((n, n))
    for i in range(13): b = r.uniform(0, 6.283); l0, l1 = (0, r.uniform(.3, .9)) if i % 3 == 0 else (r.uniform(.35, .6), 1); w = r.uniform(.006, .016); off = (np.sin(a - b)) * d + .012 * np.sin(d * 30 + i); ck = np.maximum(ck, np.exp(-(off / (w * (.35 + d))) ** 2) * (np.cos(a - b) > 0) * np.clip((d - l0) / .1, 0, 1) * np.clip((l1 - d) / .15, 0, 1))
    saw = np.sin((x * .8 + y * .6) * 420 + 4 * nz(40)) * .5 + .5; heart = np.clip(1 - d / .28, 0, 1); axe = np.exp(-((x * .5 + y * .86 - .012) / .008) ** 2) * (np.abs(x * .86 - y * .5) < .17); moss = np.clip((nz(9) * .5 + nz(30) * .8 + (d - .78) * 6), 0, 1) * np.clip(nz(2) * .4 + .7, 0, 1)
    C = np.array([.30, .215, .13]) * (.55 + .45 * rg)[..., None] * (1 + .10 * nz(3)[..., None]) * (1 - .10 * saw[..., None]); C = C * (1 - .55 * heart[..., None] * [.6, .8, 1]); gray = np.clip(.45 + .25 * nz(50), 0, 1)[..., None]; C = C * (1 - gray) + C.mean(-1, keepdims=True) * np.array([.95, .97, 1.]) * .8 * gray; C = C * (1 - .92 * ck[..., None]) * (1 - .8 * axe[..., None]); C = C * (1 - moss[..., None]) + np.array([.045, .062, .018]) * (1 + .3 * nz(2)[..., None]) * moss[..., None]; C *= np.clip(1.15 - .5 * np.clip(d - .8, 0, 1), .3, 2)[..., None]
    h = rg * 2 + saw * 1.2 + nz(2) * .5 - ck * 16 - axe * 22 + moss * (6 + 2 * nz(3)); u8 = lambda q: (np.clip(q, 0, 1) * 255 + .5).astype(np.uint8); Image.fromarray(u8(np.clip(C, 0, 1) ** (1 / 2.2))).save(f"{TEX}/stumptop_a.png"); Image.fromarray(u8(normal(h.astype(np.float32), .30) * .5 + .5)).save(f"{TEX}/stumptop_n.png"); Image.fromarray(u8(np.dstack([1 - .8 * ck - .6 * axe, .62 + .2 * moss + .04 * nz(4), 0 * ck]))).save(f"{TEX}/stumptop_r.png"); print("stumptop")


ALL = dict(hedge=hedge, stumptop=stumptop, leafcard=leafcard, ivycard=ivycard, grasscard=grasscard, treecard=treecard)
if __name__ == "__main__":
    for n in sys.argv[1:] or ALL: ALL[n]()
