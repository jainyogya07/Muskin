"""python tools/art/people.py OUTDIR [tex] name...     everybody of the story who is not the guest, the double or the old woman (guest.py, dadi.py) -> NAME.glb (skinned like them), texture sets NAME_* (skin) and NAMEc_* (clothes), h_* (hair)
Clothes are cut from patterns and fall on the body as real cloth (tailor.py). Vertex attributes _JAW _BLK _SML _FID drive mouth, lids, smile and gaze in the shader of src/actors/guest.js"""
import sys, os, json, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human as H, room as RM, tailor as T, wear as WR
from kit import *
from framehead import geo_prims, wide, TEX
from scipy import ndimage as nd, sparse as sp
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
from PIL import Image
mm = np.linalg.norm; C_ = T.srgb
# skin sheet 2048 x 1024
CELLS = dict(head=(0, 0, .5, 1), hand=(.5, 0, .25, .5), eye=(.75, 0, .25, .5), limb=(.5, .5, .25, .5), teeth=(.75, .5, .125, .25), print=(.875, .5, .125, .25), hair=(.75, .75, .25, .25))
def cell(uv, k, pad=.004): x, y, w, h = CELLS[k]; u = np.clip(uv, 0, 1) * (1 - 2 * pad) + pad; return np.stack([x + u[:, 0] * w, 1 - (y + (1 - u[:, 1]) * h)], 1)


# ---------------------------------------------------------------- faces
def rings_of(F, weld):
    e = np.sort(np.r_[F[:, :2], F[:, 1:], F[:, [2, 0]]], 1); e = np.sort(weld[e], 1); u, k = np.unique(e, axis=0, return_counts=True); e = u[k == 1]; nb = {}; out = []
    for a, b in e.tolist(): nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
    left = set(nb)
    while left:
        o = [min(left)]; left.discard(o[0])
        while True:
            q = [x for x in nb[o[-1]] if x in left]
            if not q: break
            o.append(q[0]); left.discard(q[0])
        out.append(o)
    return out


def faceless(hd, hint=.17):
    """no eyes, no nose, no mouth: skin has grown over everything. Channels: J a mouth opens under the skin, S two hollows look at one, B it is sucked in"""
    b = hd.pick("body"); inn = (b.A[:, 4] + b.A[:, 5]) > .5; q = np.where(b.Q < 0, b.Q[:, :1], b.Q); m = b.sub(~inn[q].any(1)); u, w = H.face_uw(m.B); Pw = np.zeros((m.weld.max() + 1, 2)); Pw[m.weld] = np.stack([u, w], 1); first = np.unique(m.weld, return_index=True)[1]; at = {k: getattr(m, k) for k in ("V", "UV", "W", "B", "A")}; Q, weld = m.Q, m.weld; n = len(m.V); k0 = weld.max() + 1
    for o in rings_of(m.F, m.weld):
        c = Pw[o].mean(0)
        if abs(c[0]) > 70 or not -90 < c[1] < 30: continue
        ids = first[o]; at = {k: np.r_[v, v[ids].mean(0)[None]] for k, v in at.items()}; f = [[ids[i], ids[(i + 1) % len(o)], n, -1] for i in range(len(o))]; t = at["V"][np.array(f)[:, :3]]; nn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]).sum(0); f = f if nn[1] > 0 else [[a, d, c_, -1] for a, c_, d, _ in f]; Q = np.r_[Q, np.array(f)]; weld = np.r_[weld, k0]; n += 1; k0 += 1
    m = H.Mesh(at["V"], Q, at["UV"], at["W"], {}, weld=weld, B=at["B"], A=at["A"], J=hd.J, info=hd.info); u, w = H.face_uw(m.B); N = m.weld.max() + 1; f = m.weld[m.F]; e = np.unique(np.sort(np.r_[f[:, :2], f[:, 1:], f[:, [2, 0]]], 1), axis=0); A = sp.csr_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(N, N)); A = sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A; L = sp.identity(N, format="csr") - A; BL = (L.T @ L).tocsr()
    inside = np.zeros(N, bool); el = (u / 80) ** 2 + ((w + 32) / 88) ** 2; inside[m.weld] = (el < 1) & (m.B[:, 1] > .03); fr, fx = np.flatnonzero(inside), np.flatnonzero(~inside); out = []; from scipy.interpolate import RBFInterpolator as RBF
    for real, src in ((True, m.V), (False, m.B)):
        X = np.zeros((N, 3)); X[m.weld] = src; S = X.copy(); S[fr] = np.stack([spsolve(BL[fr][:, fr], -(BL[fr][:, fx] @ X[fx, c])) for c in range(3)], 1); y0 = src[(np.abs(np.abs(u) - 133) < 7) & (np.abs(w) < 16)][:, 1].mean(); sc = (src[np.abs(w - 60) < 3][:, 2].mean() - src[np.abs(w + 60) < 3][:, 2].mean()) / .120; ze = src[np.abs(w) < 3][:, 2].mean(); th = lambda P: np.arctan2(-P[:, 0], P[:, 1] - y0); band = (el > 1.0) & (el < 2.4) & (m.B[:, 1] > .0); q = src[band][::3]; f = RBF(np.stack([th(q) * .085, q[:, 2]], 1), np.hypot(q[:, 0], q[:, 1] - y0), smoothing=1e-6, neighbors=None)
        def skin_at(P):
            a_ = th(P); uu, ww = a_ * 85, (P[:, 2] - ze) / sc * 1e3; r = f(np.stack([a_ * .085, P[:, 2]], 1)); g = lambda u0, w0, su, sw: np.exp(-((uu - u0) / su) ** 2 - ((ww - w0) / sw) ** 2); r = r + (sc * (.0050 * g(0, -34, 46, 42) - .0052 * (g(31, 0, 14, 10) + g(-31, 0, 14, 10)) + .0045 * g(0, -30, 11, 24) + .0022 * g(0, 17, 40, 8) - .0020 * g(0, -72, 26, 5)) if real else 0); return np.stack([-r * np.sin(a_), y0 + r * np.cos(a_), P[:, 2]], 1)
        for _ in range(46): S[fr] = .5 * S[fr] + .5 * (A @ S)[fr]; S[fr] = skin_at(S[fr])
        out.append(S[m.weld])
    m.V, B = out; J = H._cj()
    for k in ("eyeL", "eyeR"): d = B - J[k]; r = mm(d, axis=1); q = r < .027; B[q] = J[k] + d[q] / np.maximum(r[q], 1e-6)[:, None] * .027                       # the painter must not find any lids
    m.B = B; G = lambda u0, w0, su, sw: np.exp(-((u - u0) / su) ** 2 - ((w - w0) / sw) ** 2)[:, None]; nn = H.normals(m.V, m.F, m.weld); fw = np.array([0, 1., 0]); dn = np.array([0, 0, 1.]); hole = G(0, -71, 15, 15); jaw = G(0, -112, 46, 26); rim = G(0, -71, 27, 27) - hole
    m.expr = dict(jawOpen=(-.021 * hole + .004 * rim) * fw - .012 * jaw * dn - .006 * G(0, -92, 30, 16) * dn, smile=-.0085 * (G(31, -2, 13, 9) + G(-31, -2, 13, 9)) * fw + .002 * G(0, 16, 44, 8) * fw, blinkL=-.007 * G(0, -71, 20, 9) * fw - .003 * (G(26, -50, 12, 20) + G(-26, -50, 12, 20)) * fw, blinkR=0 * m.V, wide=0 * m.V)
    return m


def wide_mouth(m, k=.34, chin=0.):
    """the cheeks are drawn in from inside, so that they stay behind the skin when the mouth is torn open. chin: metres by which the chin drops further than any chin should (goes with jawOpen)"""
    b = m.G == m.gnames.index("body"); inn = m.A[:, 4]; lip = m.V[(inn > .35) & (inn < .65)]; c = lip.mean(0) if len(lip) else m.V[inn > .5].mean(0); d = np.clip((inn - .5) / .4, 0, 1)[:, None]; m.V = m.V + (c + [0, -.012, 0] - m.V) * np.array([k, .10, .04]) * d
    for n, e in m.expr.items(): m.expr[n] = e * (1 - d * np.array([k, 0, 0]))
    if chin: u, w = H.face_uw(m.B); f = m.B[:, 1] > .02; q = (H.smooth(-w, 58, 108) * np.exp(-(u / 75) ** 2) * f * H.smooth(m.B[:, 2], 1.385, 1.44))[:, None]; m.expr["jawOpen"] = m.expr["jawOpen"] - q * np.array([0, .10, 1.]) * chin
    return m


def strands(P, D, L, wid, bend, tint, seg=3, r=None):
    """thin real hairs: roots P, directions D, lengths L -> V, F, (u along the hair, tint)"""
    n = len(P); t = np.linspace(0, 1, seg + 1); up = np.cross(D, [0, .3, 1.]); up /= np.maximum(mm(up, axis=1), 1e-6)[:, None]; V = []; U = []
    for q in t: c = P + D * (L * q)[:, None] + bend * (L * q ** 2)[:, None]; w = up * (wid * (1 - .85 * q))[:, None]; V += [c - w, c + w]; U += [np.stack([np.full(n, q), tint], 1)] * 2
    V = np.stack(V, 1).reshape(-1, 3); U = np.stack(U, 1).reshape(-1, 2); k = 2 * (seg + 1); f = np.array([[2 * i, 2 * i + 1, 2 * i + 3] for i in range(seg)] + [[2 * i, 2 * i + 3, 2 * i + 2] for i in range(seg)]); return V, (f[None] + np.arange(n)[:, None, None] * k).reshape(-1, 3), U


def on_skin(m, V, N, uu, ww, top=.03):
    """places on the face by its own map (u, w in mm): place, normal, nearest corner"""
    u, w = H.face_uw(m.B); ok = np.flatnonzero((m.B[:, 1] > top) & (m.A[:, 4] < .3) & (m.A[:, 5] < .3)); d, i = cKDTree(np.stack([u, w], 1)[ok]).query(np.stack([uu, ww], 1), 4); k = 1 / (d + .3) ** 2; k /= k.sum(1)[:, None]; ix = ok[i]; n = (N[ix] * k[..., None]).sum(1); n /= mm(n, axis=1)[:, None]; return (V[ix] * k[..., None]).sum(1), n, ix[:, 0]


def moustache(m, V, N, n=1500, w0=-54.5, half=27., L=.0095, thick=1., seed=5, wid=.00021):
    """hairs over the upper lip, lying down, combed outwards"""
    r = np.random.default_rng(seed); x = r.uniform(-1, 1, n); y = r.uniform(-1, 1, n); uu = x * half; ww = w0 - 3.4 * np.abs(x) ** 1.7 + y * 3.6 * thick * (1 - .55 * np.abs(x) ** 2); P, nn, ix = on_skin(m, V, N, uu, ww, .08); sd = -np.sign(uu)[:, None] * np.array([1., 0, 0]); D = nn * (.10 + .16 * r.random(n))[:, None] + sd * (.15 + .75 * np.abs(x))[:, None] + np.array([0, 0, -1.]) * (.9 - .35 * np.abs(x) + .2 * r.random(n))[:, None] + r.normal(0, .09, (n, 3)); D /= mm(D, axis=1)[:, None]; Vh, F, U = strands(P - nn * .0003, D, L * r.uniform(.6, 1.1, n) * (1 - .2 * np.abs(x)), np.full(n, wid), -nn * .16, r.random(n), seg=2); return Vh, F, U, np.repeat(ix, 6)


def brows(m, V, N, n=420, thick=1., L=1., seed=8, wid=.00020):
    """real hairs standing on the painted brows (same places as in human.py)"""
    r = np.random.default_rng(seed); b = np.array(H.BROW); s_ = np.linspace(0, 1, len(b)); s = np.where(r.random(n) < .5, -1., 1.); t = r.beta(1.05, 1.15, n); q = r.uniform(-1, 1, n) * (1 - .15 * t); cu, cw, hw = (np.interp(t, s_, b[:, i]) for i in range(3)); an = np.radians(np.interp(t, [0, .12, .35, .7, 1], [78, 58, 30, 6, -22]) - q * np.interp(t, [0, .3, 1], [6, 26, 14]) + r.normal(0, 7, n)); l = np.interp(t, [0, .3, .75, 1], [5.2, 7.6, 7.0, 4.6]) * r.uniform(.7, 1.1, n) * L; uu, ww = cu - .3 * l * np.cos(an), cw + q * hw * thick - .25 * l * np.sin(an); P, nn, ix = on_skin(m, V, N, s * uu, ww, .05); D = nn * .16 - s[:, None] * np.cos(an)[:, None] * np.array([1., 0, 0]) + np.sin(an)[:, None] * np.array([0, 0, 1.]); D -= nn * ((D * nn).sum(1) - .16)[:, None]; D /= mm(D, axis=1)[:, None]; Vh, F, U = strands(P - nn * .0003, D, l * 1e-3, np.full(n, wid), -nn * .10, r.random(n), seg=2); return Vh, F, U, np.repeat(ix, 6)


def beard(m, V, N, n=900, L=.012, lo=-150., hi=-28., seed=9, wid=.00030, chin=1.6):
    """a short beard: hairs over jaw, chin and cheeks, growing down and out"""
    r = np.random.default_rng(seed); u, w = H.face_uw(m.B); ok = (m.A[:, 4] < .3) & (m.B[:, 1] > -.005) & (w > lo) & (w < hi) & (np.abs(u) < 118); line = -34 - 50 * np.exp(-((np.abs(u) - 28) / 26) ** 2) * (w > -76) - 8 * (np.abs(u) < 14) * (w > -60); ok &= (w < line) | ((np.abs(u) < 34) & (w > -64) & (w < -47)); ok &= ~((np.abs(u) < 27) & (w < -60) & (w > -80)); F = m.F[ok[m.F].all(1)]; a = mm(np.cross(m.V[F[:, 1]] - m.V[F[:, 0]], m.V[F[:, 2]] - m.V[F[:, 0]]), axis=1); f = F[r.choice(len(F), n, p=a / a.sum())]; k = r.dirichlet([1, 1, 1], n); P = (V[f] * k[..., None]).sum(1); nn = (N[f] * k[..., None]).sum(1); nn /= mm(nn, axis=1)[:, None]; ix = f[:, 0]; g = np.exp(-(u[ix] / 34) ** 2) * (w[ix] < -84); D = nn * .55 + np.array([0, 0, -1.]) * .8 + r.normal(0, .16, (n, 3)); D /= mm(D, axis=1)[:, None]; Vh, Fh, U = strands(P - nn * .0004, D, L * r.uniform(.5, 1.1, n) * (1 + chin * g), np.full(n, wid), -nn * .25, r.random(n), seg=2); return Vh, Fh, U, np.repeat(ix, 6)


def loose(m, V, N, locks, seed=3, hairs=9, width=.0052, seg=11, wid=.00042, off=.0016):
    """wet hair that sticks to the face: locks = (u, w of the root, u, w of the end, bend)"""
    r = np.random.default_rng(seed); PV, PF, PU, PI = [], [], [], []; t = np.linspace(0, 1, seg + 1)
    for u0, w0, u1, w1, bd in locks:
        for h_ in range(hairs):
            e = r.normal(0, 1); du = e * width * 1e3 * (.35 + .9 * t * r.uniform(.5, 1.3)); q = r.uniform(.7, 1.04); uu = u0 + (u1 - u0) * t * q + bd * np.sin(np.pi * t) + du + 1.6 * np.sin(t * 7 + r.uniform(0, 6)) * t; ww = w0 + (w1 - w0) * t * q; P, nn, ix = on_skin(m, V, N, uu, ww, -.02); P = nd.gaussian_filter1d(P, 1.2, axis=0, mode="nearest") + nn * (off * r.uniform(.5, 1.6)); T_ = np.gradient(P, axis=0); T_ /= np.maximum(mm(T_, axis=1), 1e-9)[:, None]; sd = np.cross(T_, nn); sd /= np.maximum(mm(sd, axis=1), 1e-9)[:, None]; ww_ = wid * r.uniform(.6, 1.3) * (1 - .8 * t ** 2); k = sum(len(x) for x in PV); PV.append(np.stack([P - sd * ww_[:, None], P + sd * ww_[:, None]], 1).reshape(-1, 3)); g = np.arange(seg) * 2 + k; PF.append(np.r_[np.stack([g, g + 1, g + 3], 1), np.stack([g, g + 3, g + 2], 1)]); c = r.random(); PU.append(np.stack([np.repeat(t, 2), np.full(2 * len(t), c)], 1)); PI.append(np.repeat(ix, 2))
    return np.concatenate(PV), np.concatenate(PF), np.concatenate(PU), np.concatenate(PI)


def hair_piece(h, name):
    """MakeHuman hair (CC0) as one mesh, weights of the head above the neck, of the chest below"""
    t = WR.soup(WR.wear(h, "hair_" + name)); z = h.J["neck"][2]; k = np.clip((t["V"][:, 2] - z + .03) / .10, 0, 1); k = k * k * (3 - 2 * k); W = np.zeros((len(t["V"]), len(H.BONES))); W[:, H.BI["head"]] = k; W[:, H.BI["chest"]] = 1 - k; c = T.Cloth(t["V"], t["F"], t["UV"], W, t["weld"], "hair", t["UV"]); c.tex = t["tex"]; return c


def ragged(shape, v0, L, seed=6):
    """uneven ends: every strand stops somewhere in the last L (parts of the picture) above v0"""
    r = np.random.default_rng(seed); n = shape[1]; k = lambda s: (lambda q: (q - q.min()) / np.ptp(q))(nd.gaussian_filter1d(r.random(n), s, mode="wrap")); e = (.50 * k(n / 40) + .30 * k(n / 130) + .20 * k(1.1)); y = 1 - (np.arange(shape[0]) + .5) / shape[0]; return np.clip((y[:, None] - v0 - L * (1.15 * e[None] - .08)) / (3. / shape[0]) + .5, 0, 1).astype(np.float32)


def corner(al, g, c, short):
    """what belongs where the small web mark was: the other half of the picture, turned round, or nothing"""
    if short != "long": return 0 if al.min() < .1 else 1, np.median(g)
    h, w = c[0].stop, c[1].stop; y = slice(int(.05 * len(al)), int(.45 * len(al))); x = np.arange(0, int(.28 * len(al))); ax = min(range(int(.27 * len(al)), int(.34 * len(al))), key=lambda k: np.abs(al[y][:, x] - al[y][:, 2 * k - x]).mean()); m = 2 * ax - np.arange(w); print("  mirror of the hair picture at", ax); return al[:h, m], g[:h, m]


def hair_tex(short, file, size=1024, down=False, tips=None, raw=False, flat=False):
    """its picture in grey (the colour comes from the material), edges bled out, strands as bumps -> h_SHORT_{a,n,r}"""
    from texlib import normal
    im = Image.open(file).convert("RGBA"); im = im.resize((size, int(size * im.height / im.width)), Image.LANCZOS); a = np.asarray(im, np.float32) / 255; g = np.where(a[..., :3] < .04045, a[..., :3] / 12.92, ((a[..., :3] + .055) / 1.055) ** 2.4) @ [.2126, .7152, .0722]; al = a[..., 3]; c_ = (slice(0, int(.032 * size)), slice(0, int(.175 * size))); al[c_], g[c_] = corner(al, g, c_, short); m = al > .5; al = al if tips is None else al * ragged(al.shape, *tips); i = nd.distance_transform_edt(~m, return_indices=True)[1]; g = g[tuple(i)]; lo = nd.gaussian_filter(g, (size / 400, size / 16) if down else size / (90 if flat else 28)); lo = np.where(down, lo, lo); q = np.clip(g / np.maximum(lo, min(.02, .15 * np.percentile(lo[m], 60))), .25, 2.6); q = .5 * q / np.percentile(q[m], 90); q = np.clip(q * (1. if down or flat else .55 + .45 * np.clip(lo / np.percentile(lo[m], 85), 0, 1.4)), .02, 1); q = q if not raw else np.clip(.16 + .75 * nd.gaussian_filter(g, .6), 0, 1); u8 = lambda z: (np.clip(z, 0, 1) * 255 + .5).astype(np.uint8)
    Image.fromarray(np.dstack([u8(H.to_srgb(np.repeat(q[..., None], 3, 2))), u8(al)])).save(f"{TEX}/h_{short}_a.png"); Image.fromarray(u8(normal(nd.gaussian_filter(q, .7).astype(np.float32) * 1.4, .8) * .5 + .5)).save(f"{TEX}/h_{short}_n.png"); Image.fromarray(u8(np.dstack([np.clip(.45 + .55 * lo / np.percentile(lo[m], 70), 0, 1) if not (down or flat) else np.full_like(q, .9), np.clip(.46 - .10 * (q - .4), .3, .6), 0 * q]))).save(f"{TEX}/h_{short}_r.png")


def pictured(hp, c): hair_tex(hp.get("tex", hp["name"].replace("_", "")), c.tex["diffuse"], hp.get("size", 1024), hp.get("down", False), (c.U[:, 1].min(), hp["tips"]) if "tips" in hp else None, hp.get("raw", False), hp.get("flat", False))


def combed(c, h, crown=(0, -.030, .150), wide=.62, long=.24, box=(.03, .63, .04, .97)):
    """uv for hair modelled in tufts without a picture of its own: strands run from the crown outwards (picture of the bob)"""
    o = h.J["head"] + np.asarray(crown); V = c.V - o; ax = np.array([0, -.35, 1.]); ax /= mm(ax); e1 = np.array([1., 0, 0]); e2 = np.cross(ax, e1); a = np.arctan2(V @ e1, V @ e2) / (2 * np.pi); r = mm(V, axis=1); F = c.F.copy(); src = np.arange(len(c.V)); A = a.copy(); cr = np.flatnonzero(np.ptp(a[F], axis=1) > .5); k = F[cr].ravel(); F[cr] = len(src) + np.arange(len(k)).reshape(-1, 3); A = np.r_[A, np.where(a[k] < 0, a[k] + 1, a[k])]; src = np.r_[src, k]; tri = lambda x: np.abs((x % 2) - 1); x0, x1, y0, y1 = box; U = np.stack([x0 + (x1 - x0) * tri(A * 2 * np.pi * .085 / (wide * .30) * 1.0), y1 - (y1 - y0) * np.clip(r[src] / long, 0, 1)], 1); q = T.Cloth(c.V[src], F, U, c.W[src], c.weld[src], "hair", U); q.tex = c.tex; return q


# ---------------------------------------------------------------- pieces that are sewn on
def like(c, k=4):
    """weights of the cloth under a place"""
    o = c.one; t = cKDTree(c.V[o]); W = c.W[o]
    def f(p): d, i = t.query(p, k); w = 1 / (d + .002) ** 2; q = (W[i] * w[..., None]).sum(1); return q / q.sum(1, keepdims=True)
    return f


def girth(c, z, dz=.014, n=96, half=.27, back=None):
    """how far the cloth is from the middle line at this height, all round -> f(angle), centre"""
    V = c.V[(np.abs(c.V[:, 2] - z) < dz) & (np.abs(c.V[:, 0]) < half)]; y0 = (V[:, 1].min() + V[:, 1].max()) / 2; a = np.arctan2(V[:, 0], V[:, 1] - y0); r = np.hypot(V[:, 0], V[:, 1] - y0); g = np.zeros(n); k = np.round(a / (2 * np.pi) * n).astype(int) % n; np.maximum.at(g, k, r); m = g > 0; g = np.interp(np.arange(n), np.flatnonzero(m), g[m], period=n); g = np.maximum(nd.gaussian_filter1d(g, 1.6, mode="wrap"), g - .0015); return (lambda f: np.interp((np.asarray(f) % (2 * np.pi)) / (2 * np.pi) * n, np.arange(n + 1), np.r_[g, g[0]])), np.array([0, y0, 0])


def waist(h, z, off=.0055, n=96, half=.24):
    """the body at this height as a smooth ring: where a tight belt lies -> f(angle), centre"""
    g, ct = girth(h.pick("body"), z, .012, n, half); f = np.linspace(0, 2 * np.pi, n, endpoint=False); r = nd.gaussian_filter1d(g(f), 2.5, mode="wrap") + off; return (lambda a: np.interp((np.asarray(a) % (2 * np.pi)) / (2 * np.pi) * n, np.arange(n + 1), np.r_[r, r[0]])), ct


def cinched(D, cs, z, hb, ring, soft=.035):
    """cloth under a belt lies on the body, above and below it swells again. cs: (cloth, how far inside the belt)"""
    g, ct = ring
    for c, e in cs: q = c.V[:, :2] - ct[:2]; r = mm(q, axis=1); d = np.maximum(np.abs(c.V[:, 2] - z) - hb / 2, 0); lim = g(np.arctan2(q[:, 0], q[:, 1])) - e + d * (.35 + d / soft * .9); k = np.where((d < soft) & (np.abs(c.V[:, 0]) < .27) & (r > lim), lim / np.maximum(r, 1e-6), 1.); c.V[:, :2] = ct[:2] + q * k[:, None]; c.X = T.lbs(D.t.M, H.max4(c.W), c.V)


def belt(c, z, h=.034, off=.0035, tilt=0., n=88, W=None, ring=None):
    """a band round the waist"""
    f = np.linspace(0, 2 * np.pi, n, endpoint=False) + np.pi; g, ct = ring or girth(c, z); r = g(f); d = np.stack([np.sin(f), np.cos(f), 0 * f], 1); zz = z + tilt * np.cos(f); row = lambda e, dz: ct * [1, 1, 0] + d * (r + e)[:, None] + np.array([0, 0, 1.]) * (zz + dz)[:, None]; V = np.stack([row(-.003, -h / 2), row(off, -h / 2 + .0008), row(off + .0004, 0), row(off, h / 2 - .0008), row(-.003, h / 2)]); C = (r.mean() + off) * 2 * np.pi; u = np.linspace(0, C, n + 1); M = np.stack(np.broadcast_arrays(u[None], np.array([-.003, 0, .5, 1, 1.09])[:, None] * h), -1); q = T.facing(T.strip_cloth(V, M, "belt", W or like(c), closed=True), lambda m: m * [0, 0, 1] + ct * [1, 1, 0]); return q, (lambda a, dz=0., e=0.: ct * [1, 1, 0] + np.array([np.sin(a), np.cos(a), 0]) * (g(a) + off + e) + [0, 0, z + tilt * np.cos(a) + dz])


def patch_on(c, X, Z, off=.0016, sign=1, W=None, M=None, bulge=0.):
    """a piece of cloth sewn on: grids X, Z in metres -> lies on the front (sign 1) or back of c"""
    from scipy.interpolate import LinearNDInterpolator as LI; N = H.normals(c.V, c.F, c.weld); m = N[:, 1] * sign > .15; p = c.V[m]; k = np.argsort(-p[:, 1] * sign); f = LI(p[k][:, [0, 2]], p[k][:, 1]); y = f(X, Z); y = np.where(np.isnan(y), np.nanmean(y), y); y = nd.gaussian_filter(y, .8, mode="nearest"); a, b = np.meshgrid(np.linspace(-1, 1, X.shape[1]), np.linspace(-1, 1, X.shape[0])); y = y + sign * (off + bulge * (1 - a ** 2) * (1 - b ** 4)); V = np.stack([X, y, Z], -1); q = T.strip_cloth(V, np.stack([X, Z], -1) if M is None else M, "patch", W or like(c)); return T.facing(q, lambda m_: m_ - [0, .1 * sign, 0])


def placket(c, pairs, W=.030, off=.0022, lo=0.):
    """the strip with the buttons over a closed front; also gives the line itself"""
    P = np.zeros((c.weld.max() + 1, 3)); P[c.weld] = c.V; p = (P[pairs[:, 0].astype(int)] + P[pairs[:, 1].astype(int)]) / 2; p = p[np.argsort(p[:, 2])]; z = np.linspace(max(p[:, 2].min() + .002, lo), p[:, 2].max() - .002, max(12, int(np.ptp(p[:, 2]) / .012))); q = np.stack([np.interp(z, p[:, 2], nd.gaussian_filter1d(p[:, i], 6, mode="nearest")) for i in (0, 1)], 1); xs = np.array([-1, -.94, -.5, 0, .5, .94, 1]) * W / 2; X = q[:, :1] + xs[None]; Z = np.repeat(z[:, None], len(xs), 1); s = patch_on(c, X, Z, off); s.kind = "placket"; line = lambda zz, e=.004: np.array([np.interp(zz, z, q[:, 0]), 0, zz]); return s, z, q


def on_front(c, p, off=.003):
    """a point of the front of c at (x, z) and the direction it looks"""
    N = H.normals(c.V, c.F, c.weld); m = N[:, 1] > .1; V = c.V[m]; d, i = cKDTree(V[:, [0, 2]]).query(np.asarray(p)[[0, 2]], 8); i = i[V[i][:, 1] > V[i][:, 1].max() - .012]; n = N[m][i].mean(0); n /= mm(n); return np.array([p[0], V[i][:, 1].mean(), p[2]]) + n * off, n


def turned(g, n):
    """a small thing made to look along +y, turned to look along n"""
    y = n / mm(n); x = np.cross(y, [0, 0, 1.]); x /= max(mm(x), 1e-6); z = np.cross(x, y); R = np.stack([x, y, z], 1); g.V = (g.V @ R.T).astype(np.float32); return g


def ball(r, seg=6, rows=4, mat="gold"): a = np.linspace(0, np.pi, rows + 1); return lathe([[max(r * np.sin(x), 1e-5), -r * np.cos(x)] for x in a], seg, mat)
def button(r=.0058, mat="button"): return lathe([[0, .0022], [r * .55, .0020], [r * .72, .0026], [r * .95, .0022], [r, .0008], [r * .96, 0]], 14, mat).rot("x", -90)
def buckle(w=.040, h=.040, mat="buckle"): t = .0045; return merge([rbox(w, .0032, t, .0012, mat, "x").mv(0, 0, h / 2 - t / 2), rbox(w, .0032, t, .0012, mat, "x").mv(0, 0, -h / 2 + t / 2), rbox(t, .0032, h, .0012, mat, "x").mv(w / 2 - t / 2, 0, 0), rbox(t, .0032, h, .0012, mat, "x").mv(-w / 2 + t / 2, 0, 0), rbox(w * .62, .0026, .0035, .001, mat, "x").mv(.002, .0016, 0)])


def shoes(h, name="shoes03"): t = WR.soup(WR.wear(h, "shoes_" + name)); c = T.Cloth(t["V"], t["F"], t["UV"], t["w"], t["weld"], "shoe", t["UV"]); c.M = T.metric(c.V, c.F, c.M); c.tex = t["tex"]; return c


class Dress:
    """what somebody wears: pieces with their recipes, small things in one plain colour each"""
    def __init__(s, h, pose="dStand", cell=.010): s.h, s.J, s.t = h, h.J, T.Tailor(h, pose, cell=cell); s.p = []; s.g = []; s.col = {}
    def fall(s, c, look, share=1., **k): t0 = time.time(); s.t.put(c, **k); print(f"    {len(c.F)} triangles of cloth fell in {time.time() - t0:.0f} s", flush=True); s.p.append((c, look, share)); return c
    def lay(s, c, look, share=1.): T.laid(s.t, c); s.p.append((c, look, share)); return c
    def add(s, g, name, col, W, rough=.4, metal=0.): s.col.setdefault(name, (C_(col) if isinstance(col, str) else col, rough, metal)); s.g.append((g, name, W))


# ---------------------------------------------------------------- putting it together
def hidden(D, V, N, W, near=.034, reach=.09):
    """what lies under the clothes: all that is three fingers from the edge of the piece that covers it, or covered by two. -> flags, how far the skin draws back where it stays"""
    import bpy; from mathutils.bvhtree import BVHTree; out = np.zeros(len(V), bool); deep = np.zeros(len(V))
    if not D.p: return out, deep
    M = D.t.M; p = T.lbs(M, W, V); q = T.lbs(M, W, V + N * .01) - p; q /= mm(q, axis=1)[:, None]; over = np.zeros(len(V), int)
    for c, _, _ in D.p:
        if c.kind == "shoe": out |= V[:, 2] < D.J["footL"][2] + .03; continue
        if c.kind in ("patch", "placket"): continue
        bvh = BVHTree.FromPolygons(c.X.tolist(), c.F.tolist()); P = np.zeros((c.weld.max() + 1, 3)); P[c.weld] = c.X; lp, _ = T.loops(c); big = np.concatenate([o for o in lp if len(o) > 30 or len(o) == max(len(x) for x in lp)]) if lp else np.zeros(0, int); te = cKDTree(P[big]) if len(big) else None; box = (p > c.X.min(0) - .1).all(1) & (p < c.X.max(0) + .1).all(1)
        for i in np.flatnonzero(~out & box):
            h_ = bvh.ray_cast((p[i] - q[i] * .010).tolist(), q[i].tolist(), reach)
            if h_[0] is not None: e = 9. if te is None else te.query(h_[0])[0]; over[i] += e > .012; deep[i] = max(deep[i], .0065 * min(e / .012, 1.)); out[i] = c.kind != "belt" and e > near
    return out | (over > 1), deep


def under(D, c, covers, near=.030, reach=.045):
    """cuts away what lies under other clothes, all but three fingers from their edges (its place in the picture goes to what one sees)"""
    import bpy; from mathutils.bvhtree import BVHTree; P = np.zeros((c.weld.max() + 1, 3)); P[c.weld] = c.X; N = H.normals(c.X, c.F, c.weld); hid = np.zeros(len(c.X), bool); deep = np.zeros(len(c.X))
    for o in covers:
        bvh = BVHTree.FromPolygons(o.X.tolist(), o.F.tolist()); Po = np.zeros((o.weld.max() + 1, 3)); Po[o.weld] = o.X; lp, _ = T.loops(o); big = np.concatenate([q for q in lp if len(q) > 30]); te = cKDTree(Po[big])
        for i in np.flatnonzero(~hid):
            co, n_, _, d_ = bvh.find_nearest(c.X[i].tolist(), reach + .03)
            if co is None: continue
            s_ = float(np.dot(c.X[i] - np.array(co), np.array(n_))); e = te.query(co)[0]
            if s_ < 0: hid[i] = e > near; deep[i] = max(deep[i], .005 * min(e / .010, 1.))
            elif d_ < .04: hid[i] = e > near                                                # it has come out through it
    dw = np.full(c.weld.max() + 1, 1.); np.minimum.at(dw, c.weld, deep); c.V = c.V - H.normals(c.V, c.F, c.weld) * dw[c.weld][:, None]; keep = ~hid[c.F].all(1); f = c.fw[keep]; lb = T.connected_components(sp.coo_matrix((np.ones(3 * len(f)), (f.ravel(), np.roll(f, 1, 1).ravel())), shape=(c.weld.max() + 1,) * 2), False)[1][f[:, 0]]; keep[np.flatnonzero(keep)[np.bincount(lb)[lb] < 150]] = False      # crumbs
    n = c.sub(keep); n.X = T.lbs(D.t.M, H.max4(n.W), n.V); D.p = [(n if q is c else q, l, s) for q, l, s in D.p]; return n


def build(NAME, Q, out, tex):
    h = H.Human(**Q["h"]); J = h.J; S = Q.get("sheet", 2048); base = Q.get("base", {}); D = Dress(h, Q.get("pose", "dStand"), Q.get("cell", .010)); Q["dress"](h, D); bones = H.BONES
    # ---- skin: head, hands, what the clothes leave open
    hd = H.own_uv(H.part(h, "head")); hd = hd.drop("lashes") if "lashes" in hd.gnames else hd; full = h.pick("body"); FV = H.posed(full, None, base); FN = H.normals(FV, full.F, full.weld); ft = cKDTree(FV); maps = [np.zeros((S // 2, S, 3), np.uint8) for _ in range(3)] if tex else None
    def put(k, m):
        x, y, w, q = CELLS[k]; R = S // 2
        for a, i in zip(maps, m): a[int(y * R):int((y + q) * R), int(x * S):int((x + w) * S)] = np.asarray(Image.fromarray(i).resize((int(w * S), int(q * R)), Image.LANCZOS))
    H.grayness = lambda *a: Q.get("gray", 0.); blank = Q.get("faceless"); fl0 = H._face_layers
    if blank: rest = hd.pick(); hd = faceless(hd); H._face_layers = lambda *a, **k: {n: (v if n == "pore" else v * 0) for n, v in fl0(*a, **k).items()}
    if tex:
        hm = [a.copy() for a in H.skin(hd, S // 2, tone=Q["tone"], **Q["skin"])]
        if "marks" in Q:
            b_ = hd.pick("body"); f, b, _ = T.raster(b_.F, b_.UV, S // 2); u, w = H.face_uw(b_.B); u, w = (u[b_.F[f]] * b).sum(-1), (w[b_.F[f]] * b).sum(-1); front_ = (b_.B[b_.F[f]][..., 1] * b).sum(-1) > .03
            for u0, w0, ru, rw, col, ro in Q["marks"]: k = T.step(-np.hypot((u - u0) / ru, (w - w0) / rw), -1.12, -.94) * front_; hm[0] = (hm[0] * (1 - k[..., None]) + k[..., None] * 255 * H.to_srgb(np.asarray(col, float))).astype(np.uint8); hm[2][..., 1] = (hm[2][..., 1] * (1 - k) + k * 255 * ro).astype(np.uint8)
        put("head", hm)
        if not blank: put("teeth", H.teeth_maps(512, **Q["teeth"])); put("eye", H.eye_maps(512, **Q["eye"]))
    if Q.get("scream") is not None: hd = wide_mouth(hd, chin=Q["scream"])
    H._face_layers = fl0; ch = Q.get("channels", {}); JW, SW = ch.get("J", dict(jawOpen=.7)), ch.get("S", dict(smile=.55, wide=.5)); P_ = []; body = hd.pick("body"); eyes = [] if blank else [hd.pick(n) for n in ("eyeL", "eyeR")]; teeth = None if blank else hd.drop("body", "eyeL", "eyeR"); K = Q.get("tris", dict(head=5200, eye=420, teeth=1100, hand=1500, limb=2600))
    def add(m, k, fl, N=None):
        V = H.posed(m, None, {} if blank else base); z = np.zeros_like(V); mix = lambda w: sum((m.expr[n] * a for n, a in w.items() if n in m.expr), z); N = H.normals(V, m.F, m.weld) if N is None else N; return dict(V=V, F=m.F, N=N, U=cell(m.UV, k), J=mix(JW), B=mix(dict(blinkL=1, blinkR=1)), S=mix(SW), W=wide(m.W), I=np.full(len(V), fl), O=np.clip(m.A[:, 4], 0, 1) if k == "head" and not blank else np.full(len(V), .75 if k == "teeth" else 0.))
    def shaded(m): V = H.posed(m, None, base); return FN[ft.query(V)[1]]
    def show(m):
        """without the triangles nobody can see"""
        N = H.normals(m.V, m.F, m.weld); hid, deep = hidden(D, H.posed(m, None, base), N, H.max4(m.W)); q = np.where(m.Q < 0, m.Q[:, :1], m.Q); dw = np.full(m.weld.max() + 1, 1.); np.minimum.at(dw, m.weld, deep); m.V = m.V - N * dw[m.weld][:, None]; return m.sub(~hid[q].all(1))
    nb = H.normals(body.V, body.F, body.weld) if blank else None; sk = H.decimate(body, K["head"]); sk = show(sk); P_.append(add(sk, "head", 0., None if blank else shaded(sk)))
    if teeth is not None:
        teeth = H.decimate(teeth, K["teeth"]) if teeth.tris > K["teeth"] * 1.1 else teeth; P_.append(add(teeth, "teeth", 0.))
        for n, m in zip(("eyeL", "eyeR"), eyes): m = H.decimate(m, K["eye"]) if m.tris > K["eye"] * 1.1 else m; d = add(m, "eye", 1.); d["J"] = d["V"] - J[n]; t = d["V"][d["F"]]; bad = (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * (t.mean(1) - J[n])).sum() < 0; d["F"] = d["F"][:, ::-1] if bad else d["F"]; d["N"] = -d["N"] if bad else d["N"]; d["B"] *= 0; d["S"] *= 0; P_.append(d)
    for s in "LR" if Q.get("hands", True) else "":
        q = H.own_uv(H.part(h, "hand" + s))
        if s == "L" and tex: put("hand", H.skin(q, S // 2, tone=Q["tone"], **{k: v for k, v in Q.get("hand", {}).items()}))
        q = H.decimate(q, K["hand"]); q = show(q); d = add(q, "hand", 0., shaded(q)); d["J"] *= 0; d["B"] *= 0; d["S"] *= 0; P_.append(d)
    R_ = H._regions(); gb = np.flatnonzero(h.G == h.gnames.index("body")); lim = h.sub(gb[~(R_["head"] | R_["handL"] | R_["handR"])]); lim = show(lim)
    if len(lim.Q) > 20 and Q.get("limbs", True):
        l = T.islands(lim.F, len(lim.V)); M = T.metric(lim.V, lim.F, lim.UV); ids = np.unique(l); lo = np.array([M[l == i].min(0) for i in ids]); hi = np.array([M[l == i].max(0) for i in ids]); k, pos, rot = T.pack(hi - lo, 1., 1., .008); U = np.zeros_like(M)
        for i, a, b, p, r in zip(ids, lo, hi, pos, rot): m = l == i; q = (M[m] - a) * k; U[m] = (np.stack([q[:, 1], (b[0] - a[0]) * k - q[:, 0]], 1) if r else q) + p
        lim.UV = U
        if tex:
            lm = [a.copy() for a in H.skin(lim, S // 4, tone=Q["tone"], **Q.get("limb", Q.get("hand", {})))]
            if Q.get("stockings") is not None:
                f, b, _ = T.raster(lim.F, lim.UV, S // 4); z = (lim.V[lim.F[f]][..., 2] * b).sum(-1); k = T.step(z, J["thighL"][2] - .02, J["thighL"][2] - .06)[..., None]; k = np.where(z < J["thighL"][2] - .04, 1., 0.)[..., None]; g = lm[0].astype(float).mean(-1, keepdims=True); rib = 1 + .03 * np.sin((lim.V[lim.F[f]][..., 0] * b).sum(-1) * 2 * np.pi / .0016)[..., None]; lm[0] = np.clip(lm[0] * (1 - .86 * k) + .86 * k * rib * np.asarray(Q["stockings"], float) * (.55 + .45 * g / g.mean()), 0, 255).astype(np.uint8); lm[2][..., 1] = np.where(k[..., 0] > 0, 165, lm[2][..., 1]); lm[1] = (lm[1] * (1 - .7 * k) + np.array([128, 128, 255]) * .7 * k).astype(np.uint8)
            put("limb", lm)
        q = H.decimate(lim, K["limb"]) if lim.tris > K["limb"] * 1.05 else lim; d = add(q, "limb", 0., shaded(q)); [d[k].fill(0) for k in "JBS"]; P_.append(d)
    BV = body.V if blank else H.posed(body, None, base); BNn = nb if blank else H.normals(BV, body.F, body.weld)
    if "fur" in Q or "cap" in Q:
        import guest as G
        if tex: put("hair", G.hair_maps(col=Q.get("haircol", (.021, .015, .012)), old=Q.get("hairold")))
        if "cap" in Q:
            m, V, U = G.hair_cap(hd, base, **Q["cap"]); m.V = V; m.UV = U; keep = dict(m.expr); m.expr = {k: v for k, v in m.expr.items() if k in ("jawOpen", "blinkL", "blinkR", "smile", "wide")}; m = H.decimate(m, 2600, keep=lambda q: np.zeros(len(q.V))); d = add(m, "hair", 0.); d["V"] = m.V; d["N"] = H.normals(m.V, m.F, m.weld); P_.append(d)
        for fu in Q.get("fur", ()):
            V, F, U, src = fu(body, BV, BNn); mx = lambda w: sum((body.expr[n][src] * a for n, a in w.items() if n in body.expr), np.zeros_like(V)); N = BNn[src]; P_.append(dict(V=V, F=F, N=N, U=cell(np.stack([U[:, 0] * .5 + .2, U[:, 1]], 1), "hair"), J=mx(JW), B=mx(dict(blinkL=1, blinkR=1)), S=mx(SW), W=wide(body.W[src]), I=np.zeros(len(V))))
    if tex and "print" in Q: put("print", Q["print"]())
    if "sew" in Q: P_ += Q["sew"](h, D)                                                 # printed things that use the skin sheet (a wristband)
    if tex: [Image.fromarray(a).save(f"{TEX}/{NAME}_{q}.png") for a, q in zip(maps, "anr")]
    n0 = np.cumsum([0] + [len(p["V"]) for p in P_]); cat = lambda k: np.concatenate([p[k] for p in P_]); q20 = lambda a: H._y(np.clip(a * 20, -1, 1)); U = cat("U")
    def skinned(W):
        W = H.max4(W); o = np.argsort(-W, 1, "stable")[:, :4]; w = np.take_along_axis(W, o, 1); w = w / w.sum(1, keepdims=True); w8 = np.floor(w * 255 + .5).astype(int); w8[:, 0] += 255 - w8.sum(1); return np.where(w8 > 0, o, 0).astype(np.uint8), w8.astype(np.uint8)
    j, w = skinned(cat("W")); prims = [dict(node="body", mat=NAME, idx=np.concatenate([p["F"] + k for p, k in zip(P_, n0)]), attr=dict(POSITION=H._y(cat("V")), NORMAL=H._y(cat("N")), TEXCOORD_0=np.stack([U[:, 0], 1 - U[:, 1]], -1), JOINTS_0=j, WEIGHTS_0=w, _JAW=q20(cat("J")), _BLK=q20(cat("B")), _SML=q20(cat("S")), _FID=np.stack([np.concatenate([p.get("O", 0 * p["I"]) for p in P_]), cat("I")], 1)))]
    # ---- clothes
    if D.p:
        cs, lk, sh = [c for c, _, _ in D.p], [l for _, l, _ in D.p], [s for _, _, s in D.p]; bd = [(D.t.VB, D.t.body.F[D.t.W[D.t.body.F][..., T.ARM].sum(-1).max(1) < .5])]; low, cm, pal = T.sheet(cs, lk, Q.get("cloth", 2048), Q.get("ctris", 7000), sh, D.col, bodies=bd, height=Q.get("clothh"), spp=20 if tex and "clothes" not in Q else 1); CN = Q.get("clothes", NAME) + "c"      # clothes="double": the same clothes, the same picture
        if tex and "clothes" not in Q: [Image.fromarray(a).save(f"{TEX}/{NAME}c_{q}.png") for a, q in zip(cm, "anr")]
        V, F, N, U, W = low.V, low.F, low.N, low.UV, low.W; A = [dict(V=V, F=F, N=N, U=U, W=wide(W))]
        for g, nm, wf in D.g: w_ = RM.weld(g); A.append(dict(V=w_["P"], F=w_["F"], N=w_["N"], U=np.tile(pal[nm], (len(w_["P"]), 1)), W=wide(wf(w_["P"]))))
        n0 = np.cumsum([0] + [len(p["V"]) for p in A]); cat = lambda k: np.concatenate([p[k] for p in A]); U = cat("U"); j, w = skinned(cat("W")); z = cat("V")[:, 2]; sy = Q.get("sway"); hang = {} if sy is None else dict(_SWY=np.stack([H.smooth(-z, -sy[0], -sy[1]) * (z > (sy[2] if len(sy) > 2 else .16)), 0 * z], 1)); prims.append(dict(node="body", mat=CN, idx=np.concatenate([p["F"] + k for p, k in zip(A, n0)]), attr=dict(POSITION=H._y(cat("V")), NORMAL=H._y(cat("N")), TEXCOORD_0=np.stack([U[:, 0], 1 - U[:, 1]], -1), JOINTS_0=j, WEIGHTS_0=w, **hang)))
    # ---- hair
    for hp in Q.get("hair", ()):
        c = hair_piece(h, hp["name"]); short = hp.get("tex", hp["name"].replace("_", "")); c = hp["cut"](c, h) if "cut" in hp else c
        if "fall" in hp: k = hp["fall"](h, c, body); D.t.put(c, **k)
        if tex and "like" not in hp: pictured(hp, c)
        mv = hp.get("move"); V = c.V if mv is None else mv(c.V, h); N = H.normals(V, c.F, c.weld); ctr = J["head"] + [0, -.01, .045]; o = V - ctr; o[:, 2] = np.where(o[:, 2] < 0, 0, o[:, 2]); o /= np.maximum(mm(o, axis=1), 1e-6)[:, None]; N = np.where(((N * o).sum(1) < 0)[:, None], -N, N) * .45 + o * .55; N /= mm(N, axis=1)[:, None]; j, w = skinned(wide(c.W)); prims.append(dict(node="body", mat="h_" + short, idx=c.F, attr=dict(POSITION=H._y(V), NORMAL=H._y(N), TEXCOORD_0=np.stack([c.U[:, 0], 1 - c.U[:, 1]], -1), JOINTS_0=j, WEIGHTS_0=w, **(dict(_SWY=np.stack([np.clip((J["neck"][2] + .05 - V[:, 2]) / hp["swing"], 0, 1), 0 * V[:, 2]], 1)) if "swing" in hp else {}))))
    import framehead as FH; extra = [(n, "head" if n == "frame" else "hips", [0, 0, 1.]) for n in FH.X]; e = (J["eyeL"] + J["eyeR"]) / 2; RM.write_glb(f"{out}/{NAME}.glb", prims, dict(name=NAME, joints={b: [round(float(q), 5) for q in J[b]] for b in bones}, height=float(np.ptp(h.V[:, 2])), eye=[round(float(x), 5) for x in e]), skins=H.skeleton(J, extra)); print(NAME, {p["mat"]: len(p["idx"]) for p in prims}, "total", sum(len(p["idx"]) for p in prims), flush=True)


def main():
    from cast import WHO                                                                # who they are and what they wear
    out = sys.argv[1]; names = [a for a in sys.argv[2:] if a in WHO]
    if "hair" in sys.argv:                                                              # only the pictures of their hair
        for n in names: h = H.Human(**WHO[n]["h"]); [pictured(hp, hair_piece(h, hp["name"])) for hp in WHO[n].get("hair", ()) if "like" not in hp]
        return
    for n in names: build(n, WHO[n], out, "tex" in sys.argv)


if __name__ == "__main__": main()
