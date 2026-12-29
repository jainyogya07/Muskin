"""Hallway props and the textures they need (agent B4).
python tools/art/props_hall.py tex [carve hallset webcard peel card papers flora salt]   texture sets into TEXDIR
python tools/art/props_hall.py NAME OUT [--quick]    one small GLB: card money tickets plate_set flowers_fresh flowers_dead salt broken_frames gilt_cross
house.py takes its building parts from here (frame, sconce, pilaster, casing, leaf, chandelier, curls, webs ...).
Atlas carve_gold / carve_oak (2048): the same carving in gold leaf and in oak. hallset (2048): dusty table top, silver, porcelain, brass, cloth, paper back, canvas back, raw wood, lacquer."""
import sys, os
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from kit import *
from kit import _pt
import props as P

TEX = os.environ["TEXDIR"]; AT = 2048
REG = dict(rin=(0, 0, 2048, 512), laur=(0, 512, 2048, 768), plain=(0, 768, 2048, 896), eb=(0, 896, 2048, 1024), cart=(0, 1024, 1024, 2048), rose=(1024, 1024, 1408, 1408), cap=(1408, 1024, 1792, 1536), plate=(1792, 1024, 2048, 1536), crest=(1024, 1536, 2048, 2048),
           table=(0, 0, 2048, 776), silver=(0, 776, 640, 1416), porc=(640, 776, 1408, 1416), brass=(1408, 776, 2048, 1096), cloth=(1408, 1096, 2048, 1416), back=(0, 1416, 632, 2048), canvas=(632, 1416, 1264, 2048), raw=(1264, 1416, 2048, 1732), lacq=(1264, 1732, 2048, 2048))
rnd = np.random.default_rng


# ------------------------------------------------------------------ mapping helpers ----------------------------------------------------------
def rbx(n, i=3):
    """region -> u0, v0, u1, v1 (v up)"""
    x0, y0, x1, y1 = REG[n]; k = 0 if x1 - x0 == AT else i; return (x0 + k) / AT, 1 - (y1 - i) / AT, (x1 - k) / AT, 1 - (y0 + i) / AT


SM = dict(table="oak", silver="silver", porc="porc_w", brass="brass", cloth="linen", back="paper_o", canvas="linen", raw="oak", lacq="lac_k")      # regions of 'hallset' -> cells of smalls_tex
def into(g, n, mat, q=None):
    """0..1 uv squeezed into a region"""
    if mat == "hallset": from smalls import img; g.UV = np.clip(g.UV if q is None else q, 0, 1); return img(g, SM[n])
    u0, v0, u1, v1 = rbx(n); q = np.clip(g.UV if q is None else q, 0, 1); g.UV = np.stack([u0 + (u1 - u0) * q[:, 0], v0 + (v1 - v0) * q[:, 1]], -1).astype(np.float32); g.M[:] = mat; return g


def swatch(g, n, mat="hallset", ppm=1700, seed=0):
    """metric uv (built with uvs=1) laid into a swatch without repeating; shrinks only when the part is bigger than the swatch"""
    if mat == "hallset": from smalls import sw; return sw(g, SM[n], .2 if n not in ("raw", "table") else .4, seed)
    x0, y0, x1, y1 = REG[n]; q = g.UV - g.UV.min(0); e = q.max(0) + 1e-6; w, h = x1 - x0 - 8, y1 - y0 - 8; s = min(ppm, w / e[0], h / e[1]); r = rnd(seed + len(g.V)).random(2) * np.maximum([w, h] - e * s, 0)
    g.UV = np.stack([(x0 + 4 + r[0] + q[:, 0] * s) / AT, 1 - (y1 - 4 - r[1] - q[:, 1] * s) / AT], -1).astype(np.float32); g.M[:] = mat; return g


def strip(g, n="plain", mat="carve_gold", swap=False, seed=0):
    """metric uv on a strip that repeats along u (1 m per repeat). swap for tubes (their v runs along)"""
    q = g.UV[:, ::-1].copy() if swap else g.UV.copy(); _, v0, _, v1 = rbx(n); lo, e = q[:, 1].min(), np.ptp(q[:, 1]) + 1e-6; s = min(1, .058 / e); o = rnd(seed).random() * (1 - s * e / .058)
    g.UV = np.stack([q[:, 0] + seed * .37, v0 + (v1 - v0) * ((q[:, 1] - lo) * s / .058 + o)], -1).astype(np.float32); g.M[:] = mat; return g


_C = {}
def hreg(n, sig):
    """height of a carved region, smoothed for a mesh whose cells are about 3 sig texels wide"""
    from scipy.ndimage import gaussian_filter
    k = (n, round(sig, 1))
    if k not in _C: x0, y0, x1, y1 = REG[n]; H = P.H("carve_h")[y0:y1, x0:x1]; _C[k] = gaussian_filter(H, sig, mode=("nearest", "wrap" if x1 - x0 == AT else "nearest")) if sig > .6 else H
    return _C[k]


def sides(g, drop):
    """walls around the open border of a carved plate, so that it is closed when seen from the side"""
    e = np.concatenate([g.F[:, [0, 1]], g.F[:, [1, 2]], g.F[:, [2, 0]]]); k = np.sort(e, 1); _, i, c = np.unique(k[:, 0].astype(np.int64) * len(g.V) + k[:, 1], return_index=True, return_counts=True); b = e[i[c == 1]]; n = len(b)
    a0, b0 = g.V[b[:, 0]], g.V[b[:, 1]]; d = np.array([0, 0, drop], np.float32); V = np.stack([a0, a0 - d, b0 - d, b0], 1).reshape(-1, 3); ua, ub = g.UV[b[:, 0]], g.UV[b[:, 1]]; s = np.array([0, .004]); UV = np.stack([ua, ua + s, ub + s, ub], 1).reshape(-1, 2)
    return Geo(V, (np.arange(n)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3), UV, g.M[0], 50)


def carve(n, w, h, depth, nx, ny, mat="carve_gold", base=0.0, skirt=0.0, flare=0.0):
    """carved plate from a region of the atlas, faces +Z"""
    x0, y0, x1, y1 = REG[n]; g = relief(w, h, hreg(n, .33 * (x1 - x0) / nx), depth, nx, ny, mat, base=base, mask=P.H("carve_m")[y0:y1, x0:x1])
    if flare: g.V[:, 2] += flare * np.clip(g.V[:, 1] / h + .5, 0, 1) ** 2
    into(g, n, mat); return merge([g, sides(g, skirt)]) if skirt else g


def spikes(at, dr, n, ln, spread, seed=0, mat="hallset", r=.0035):
    """splintered wood: thin three sided needles. at = (k,3) start points or one point"""
    rn = rnd(seed); at = np.atleast_2d(np.asarray(at, float)); dr = np.asarray(dr, float) / np.linalg.norm(dr); gs = []
    for i in range(n):
        p = at[rn.integers(len(at))] + rn.normal(size=3) * spread * [1, 1, .6]; d = dr + rn.normal(size=3) * .16; d /= np.linalg.norm(d); L = ln * (.35 + .9 * rn.random() ** 1.6); u = np.cross(d, [.3, .5, .8]); u /= np.linalg.norm(u); v = np.cross(d, u); q = r * (.6 + rn.random())
        a = np.array([p - d * ln * .25 + q * (np.cos(t) * u + np.sin(t) * v) for t in (0, 2.09, 4.19)]); m = a * .45 + (p + d * L * .5) * .55 + (a - a.mean(0)) * .25; e = p + d * L; V = np.r_[a, m, [e]]; F = [[0, 1, 4], [0, 4, 3], [1, 2, 5], [1, 5, 4], [2, 0, 3], [2, 3, 5], [3, 4, 6], [4, 5, 6], [5, 3, 6]]
        g = Geo(V, F, np.c_[np.linalg.norm(V - p, axis=1), (V @ u) * 1.0], mat, 20); gs.append(swatch(g, "raw", mat, seed=i + seed))
    return merge(gs)


# ------------------------------------------------------------------ building parts --------------------------------------------------------------
STY = [dict(W=.135, D=.070, b=(.030, .108), amp=.015, kind="rin", cart=.30), dict(W=.105, D=.055, b=(.024, .082), amp=.010, kind="laur", cart=.17),
       dict(W=.165, D=.085, b=(.040, .135), amp=.020, kind="rin", cart=.38, mid=.32), dict(W=.095, D=.046, b=(.024, .072), amp=0, kind="eb", cart=0)]


def profile(st, nb=5):
    """three runs of the moulding (offset from the canvas edge, height over the wall): inner lip, carved band, outer side"""
    s = STY[st]; W, D, (b0, b1) = s["W"], s["D"], s["b"]; q = np.linspace(0, 1, nb)
    return (np.array([(-.006, D * .28), (-.003, D * .43), (.007, D * .47), (b0 - .004, D * .53), (b0, D * .60)]), np.c_[b0 + (b1 - b0) * q, D * (.60 + .36 * np.sin(q * np.pi * .5) ** 1.2)], np.array([(b1, D * .96), (b1 + .006, D), (W - .007, D * .97), (W, D * .82), (W, 0)]))


def rail(a, b, st, step=.016, o=0.0, nb=5, mitre=(1, 1), jag=None, back=False):
    """one straight side of a picture frame from a to b (points on the canvas edge), carved. mitre 0/1 per end, jag = seed: broken ends"""
    s = STY[st]; b0, b1 = s["b"]; a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); d /= L; side = np.cross(d, [0, 0, 1]); K = 4 if s["kind"] == "rin" else 8; bw = b1 - b0; gs = []; runs = profile(st, nb)
    rj = None if jag is None else rnd(jag)
    def grid(pr, n):
        t = np.linspace(0, 1, n + 1)[:, None]; x = pr[None, :, 0]; lo, hi = -x * mitre[0], L + x * mitre[1]
        if rj is not None: j = np.interp(pr[:, 0], np.linspace(-.01, .2, 24), rnd(jag + 5).random(24) * .05); lo = lo + (j if not mitre[0] else 0); hi = hi - (np.interp(pr[:, 0], np.linspace(-.01, .2, 24), rnd(jag + 9).random(24) * .05) if not mitre[1] else 0)
        q = lo + (hi - lo) * t; V = a + q[..., None] * d + x[..., None] * side; V[..., 2] += np.broadcast_to(pr[None, :, 1], q.shape); return V, q
    for i, pr in enumerate(runs):
        if i == 1 and s["amp"]:
            n = max(4, int(L / step)); V, q = grid(pr, n); tv = (pr[:, 0] - b0) / bw; tu = q / (bw * K) + o; H = hreg(s["kind"], .33 * step / (bw * K) * AT); r = np.clip((1 - (tv * .94 + .03)) * (H.shape[0] - 1), 0, H.shape[0] - 1).astype(int)
            V[..., 2] += H[r[None, :], (np.mod(tu, 1) * (AT - 1)).astype(int)] * s["amp"] * np.sin(np.pi * tv)[None] ** .4; _, v0, _, v1 = rbx(s["kind"]); g = Geo(V, grid_faces(n + 1, len(pr)), np.stack([tu, np.broadcast_to(v0 + (v1 - v0) * tv, tu.shape)], -1), "carve_gold", 70)
        else:
            n = max(2, int(L / .16)); V, q = grid(pr, n); w = _pt(pr); reg = "eb" if s["kind"] == "eb" and i == 1 else "plain"; g = strip(Geo(V, grid_faces(n + 1, len(pr)), np.stack([q, np.broadcast_to(w, q.shape)], -1), "carve_gold", 50), reg, seed=int(o * 100) + i)
        gs.append(g.flip())
    if back or rj is not None:                                          # raw wood behind, visible on broken pieces
        pr = np.array([(s["W"], 0), (.004, 0), (-.006, s["D"] * .28)]); V, q = grid(pr, 6); g = Geo(V, grid_faces(7, 3), np.stack([q, np.broadcast_to(_pt(pr), q.shape)], -1), "hallset", 40); gs.append(swatch(g, "raw").flip())
        for e, k in ((0, -1), (1, 1)):
            if not mitre[e]: c = (a if e == 0 else b) + side * s["W"] * .45 + [0, 0, s["D"] * .42]; gs.append(spikes([c + side * x + [0, 0, z] for x in (-.045, -.02, 0, .02, .04) for z in (-.012, .008)], d * k, 16, .075, .004, jag + e))
    return merge(gs)


def frame(w, h, style=0, step=.016, seed=0, cart=15, nb=5):
    """gilded picture frame round a w x h canvas: carved band, plain gilded lip and sides, corner leaves. one material (carve_gold), faces +Z, back on z=0"""
    s = STY[style]; W, D = s["W"], s["D"]; p = P.frame_path(w, h); rn = rnd(seed + 11); gs = [rail(p[e], p[(e + 1) % 4], style, step, rn.random() * 4, nb) for e in range(4)]
    if s["cart"]:
        c = min(s["cart"], min(w, h) * .62); g0 = carve("cart", c, c, s["amp"] * 1.8, cart, cart, base=D * .80, skirt=.014); g0.V[:, 0] *= -1; g0.F = g0.F[:, ::-1]
        for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1)): gs.append(g0.copy().sc(sx, sy, 1).mv(sx * (w / 2 + W - c / 2 + .006), sy * (h / 2 + W - c / 2 + .006)))
    if s.get("mid"):
        m = min(s["mid"], w * .42); g0 = carve("crest", m, m * .5, s["amp"] * 1.6, cart + 4, cart // 2 + 2, base=D * .82, skirt=.014); y = W * .5 + .012
        for r, x_, y_ in ((0, 0, h / 2 + y), (180, 0, -h / 2 - y), (-90, w / 2 + y, 0), (90, -w / 2 - y, 0)): gs.append(g0.copy().rot("z", r).mv(x_, y_))
    return merge(gs)


def candle(h, r, seed=0, n=12):
    """used candle: pooled top, runs of wax down the side"""
    rn = rnd(seed); zs = np.r_[0, np.linspace(.012, h - .012, 5), h - .003, h, h - .005, h - .009]; rs = np.r_[r * 1.06, np.full(5, r), r * 1.02, r * .90, r * .55, 0]; a = np.linspace(0, 2 * np.pi, n + 1); R = np.repeat(rs[None], n + 1, 0)
    for k in range(4):
        c = rn.random() * 6.28; ln = .3 + .7 * rn.random(); g = np.exp(-(np.angle(np.exp(1j * (a - c))) / .30) ** 2); R += g[:, None] * ((zs > h * (1 - ln)) * (np.arange(len(zs)) < 7)) * r * (.22 + .25 * rn.random())
    V = np.stack([R * np.cos(a)[:, None], R * np.sin(a)[:, None], np.repeat(zs[None], n + 1, 0)], -1); g = Geo(V, grid_faces(n + 1, len(zs)), np.stack(np.broadcast_arrays((a / 6.28)[:, None], (zs / h)[None]), -1), "wax", 80)
    return merge([g, tube([[0, 0, h - .010], [.0008, 0, h + .004], [.0022, .0006, h + .011]], .0012, 4, "iron", caps=False)])


def drip(L, r, seed=0):
    """wax icicle hanging down from the origin (z up)"""
    rn = rnd(seed); t = np.array([0, .12, .45, .80, .93, 1.0]); q = np.array([1.25, .85, .62, .42, .58, .06]) * r; w = np.cumsum(rn.normal(size=(6, 2)) * .0009, 0); w[0] = 0; return tube(np.c_[w, -t * L], q, 5, "wax", caps=False)


def sconce(seed=0, old=0.0):
    """gilt bronze wall bracket with one candle; flame stays at (0, .233, .150). old > 0: wax has kept growing"""
    rn = rnd(seed + 40); pl = carve("plate", .125, .29, .017, 9, 18, base=.005, skirt=.006); m = lambda g, **k: strip(g, seed=seed, **k)
    arm = m(tube(catmull([[0, -.07, .012], [0, -.115, .050], [0, -.105, .105], [0, -.050, .138], [0, .010, .150], [0, .045, .150]], 3), np.linspace(.0082, .0062, 16), 7, "carve_gold", uvs=1), swap=True)
    curl = m(tube([[0, -.055 + .030 * np.cos(t) * (1 - t / 9), .085 + .030 * np.sin(t) * (1 - t / 9)] for t in np.linspace(-.6, 6.2, 18)], np.linspace(.0052, .0028, 18), 5, "carve_gold", uvs=1), swap=True)
    pan = m(lathe([[0, .040], [.013, .041], [.018, .048], [.036, .053], [.049, .067], [.0465, .067], [.034, .059], [.0175, .058], [.0190, .072], [.0190, .092], [.0205, .096], [.0160, .097], [.0145, .076], [0, .075]], 16, "carve_gold", uvs=1).rot("x", -90)).mv(0, 0, .150)
    lf = carve("cap", .05, .062, .012, 4, 5).rot("x", 62).mv(0, .010, .162); gs = [pl, arm, curl, pan, lf, candle(.135, .0135 * (1 + .10 * (old > 0)), seed).rot("x", -90).mv(0, .076, .150)]
    if old:
        a = np.linspace(0, 2 * np.pi, 15); rr = np.array([.0150, .030, .043, .049, .0505]); zz = np.array([.090, .074, .0700, .0675, .061]); wob = 1 + .10 * np.sin(a * 3 + seed) + .07 * np.sin(a * 7 + seed * 2); wob[-1] = wob[0]; V = np.stack([np.stack([r * np.where(i > 0, wob, 1) * np.cos(a), np.full(15, z) + (i > 2) * .002 * np.sin(a * 5), -r * np.where(i > 0, wob, 1) * np.sin(a)], -1) for i, (r, z) in enumerate(zip(rr, zz))], 1); gs.append(Geo(V, grid_faces(15, 5), np.stack(np.broadcast_arrays((a / 6.28)[:, None], np.linspace(0, 1, 5)[None]), -1), "wax", 80).flip().mv(0, 0, .150))
        for k in range(int(5 + 4 * old)): t = rn.random() * 6.28; L = (.025 + .13 * rn.random() ** 1.7) * (.6 + old); gs.append(drip(L, .0042 + .002 * rn.random(), seed * 9 + k).rot("x", -90).mv(.047 * np.cos(t), .064, .150 + .047 * np.sin(t)))
        for k in range(2): gs.append(drip(.05 + .09 * rn.random(), .004, seed * 7 + k).rot("x", -90).mv(.004 * (k - .5), -.04 - .05 * k, .140 - .02 * k))
    return merge(gs)


def wrap(prof, w, z0, d, y, mat="oak_dark"):
    """moulding round three sides of a pilaster (left, front, right). prof bottom to top"""
    return sweep(np.asarray(prof, float), [[-w / 2, y, z0], [-w / 2, y, d], [w / 2, y, d], [w / 2, y, z0]], mat, up=(0, 1, 0))


def pilaster(h0, h1, w=.25, d=.095, mat="oak_dark"):
    """fluted shaft standing on the wall plane (z=0), moulded base, carved leaf capital"""
    pts = [(-w / 2, 0), (-w / 2, d - .004), (-w / 2 + .004, d)]; n = 5; fw = (w - .06) / n
    for i in range(n): x = -w / 2 + .03 + i * fw; pts += [(x + .004, d)] + [(x + fw / 2 - (fw / 2 - .006) * np.cos(a), d - .013 * np.sin(a)) for a in np.linspace(.15, np.pi - .15, 4)] + [(x + fw - .004, d)]
    pts += [(w / 2 - .004, d), (w / 2, d - .004), (w / 2, 0)]; pts = np.array(pts); ys = np.linspace(h0 + .28, h1 - .36, 9); m = len(ys)
    V = np.stack([np.stack([pts[:, 0], np.full(len(pts), y), pts[:, 1]], -1) for y in ys], 1); UV = np.stack(np.broadcast_arrays(_pt(pts)[:, None], ys[None]), -1) / TILE[mat]; gs = [Geo(V, grid_faces(len(pts), m), UV, mat, 50)]
    gs.append(wrap([(.032, 0), (.032, .17), (.025, .186), (.036, .196), (.036, .214), (.020, .236), (.012, .262), (.003, .286), (0, .300)], w, 0, d, h0, mat)); gs.append(wrap([(0, -.392), (.012, -.386), (.013, -.372), (.002, -.360), (-.02, -.358)], w, 0, d, h1, mat)); gs.append(wrap([(-.02, -.066), (.008, -.062), (.022, -.050), (.032, -.034), (.038, -.014), (.038, 0), (-.06, 0)], w, 0, d + .012, h1, mat))
    gs.append(carve("cap", w + .012, .305, .030, 9, 11, "carve_oak", base=d - .002, skirt=.09, flare=.012).mv(0, h1 - .212, 0)); return merge(gs)


CAS = CASING * [1, 2.1]


def seg(p, step):
    """extra points on long straight runs, so that light per vertex has something to hold on to"""
    p = np.asarray(p, float); o = [p[:1]]
    for a, b in zip(p[:-1], p[1:]): n = max(1, int(np.ceil(np.linalg.norm(b - a) / step))); o.append(a + (b - a) * np.linspace(0, 1, n + 1)[1:, None])
    return np.concatenate(o)


def casing(x0, x1, h, mat="oak_dark", head=True):
    """deep door surround: plinths, moulded casing, frieze with laurel, cap. the dado and the skirting die into it"""
    gs = [sweep(CAS, seg([[x1, 0, 0], [x1, h, 0], [x0, h, 0], [x0, 0, 0]], .45), mat, up=(0, 0, 1)).flip()]
    for x in (x0 - .07, x1 + .07): gs.append(rbox(.156, .27, .098, .005, mat, "y", open_="-z-y").mv(x, .135, .049))
    if not head: return merge(gs)
    top = h + .14; w = x1 - x0 + .28; c = (x0 + x1) / 2; gs.append(rbox(w + .012, .13, .070, .003, mat, "x", open_="-z").mv(c, top + .062, .035)); n = max(2, int(w / .4))
    t = quad([c - w * .47, top + .014, .0715], [c + w * .47, top + .014, .0715], [c + w * .47, top + .108, .0715], [c - w * .47, top + .108, .0715], "carve_oak", n, 1); _, v0, _, v1 = rbx("laur"); t.UV = np.stack([(t.V[:, 0] - c) / (.094 * 8), v0 + (v1 - v0) * (t.V[:, 1] - top - .014) / .094], -1).astype(np.float32); gs.append(t)
    cap = np.array([[0, 0], [.072, .002], [.080, .014], [.086, .030], [.104, .042], [.118, .050], [.122, .058], [.122, .070], [.116, .075], [0, .078]]); gs.append(sweep(cap, seg([[c - w / 2 - .012, top + .126, 0], [c + w / 2 + .012, top + .126, 0]], .5), mat, up=(0, 1, 0)))
    for x, s in ((c - w / 2 - .012, -1), (c + w / 2 + .012, 1)): gs.append(endcap(cap + [0, top + .126], x, s, mat))
    return merge(gs)


def endcap(prof, x, s, mat="oak_dark"):
    """closes the end of a wall moulding at x. s = -1 faces -x, +1 faces +x. the profile must rise steadily"""
    n = len(prof); a = np.c_[np.full(n, x), prof[:, 1], prof[:, 0]]; b = np.c_[np.full(n, x), prof[:, 1], np.zeros(n)]; V = np.stack([a, b], 1); g = Geo(V, grid_faces(n, 2), np.stack([V[..., 2], V[..., 1]], -1) / TILE.get(mat, 1), mat); t = V.reshape(-1, 3)[g.F]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]).sum(0)[0]; return g if c * s > 0 else g.flip()


def face(w, h, lay, z=0.0, mat="oak_dark", off=(0, 0), cell=.40):
    """panelled door face: raised panels in the rects of lay, flat stiles and rails between them"""
    gs = [raised_panel(*r, mat=mat, z=z, off=(i * .31 + off[0], i * .47 + off[1])) for i, r in enumerate(lay)]; xs = sorted({0, w, *[r[0] for r in lay], *[r[2] for r in lay]}); ys = sorted({0, h, *[r[1] for r in lay], *[r[3] for r in lay]})
    for a, b in zip(xs[:-1], xs[1:]):
        for c, d in zip(ys[:-1], ys[1:]):
            if any(r[0] < (a + b) / 2 < r[2] and r[1] < (c + d) / 2 < r[3] for r in lay): continue
            wide = b - a > d - c; g = quad([a, c, z], [b, c, z], [b, d, z], [a, d, z], mat, max(1, round((b - a) / cell)), max(1, round((d - c) / cell))); g.UV = ((g.V[:, [1, 0]] if wide else g.V[:, :2]) / TILE[mat] + np.array(off) + (.4 if wide else 0)).astype(np.float32); gs.append(g)
    return merge(gs)


def lever():
    """brass handle on a long back plate, points to -x"""
    m = lambda g, i: swatch(g, "brass", seed=i); arm = m(tube(catmull([[0, 0, .034], [-.018, .001, .043], [-.055, .004, .046], [-.090, .001, .043], [-.110, -.006, .040]], 3), np.r_[np.linspace(.0088, .0074, 9), np.linspace(.0078, .0094, 4)], 7, uvs=1), 1)
    return merge([m(rbox(.046, .20, .006, .0025, "brass", "y", uvs=1, open_="-z").mv(0, -.02, .003), 2), m(lathe([[.022, 0], [.022, .004], [.013, .010], [.010, .034], [0, .036]], 12, uvs=1).mv(0, 0, .005), 3), arm, m(lathe([[.009, 0], [.009, .003], [.004, .0035], [0, .001]], 8, uvs=1).mv(0, -.082, .006), 4)])


def leaf(w, h, lay, th=.045, mat="oak_dark", both=True, off=(0, 0), hz=1.05, right=True):
    """door leaf. pivot = (0, 0): hinge edge, front face z=0 (the side it opens to), back face z=-th"""
    f = face(w, h, lay, 0, mat, off); gs = [f]; x = w - .065 if right else .065; lv = lever() if right else lever().sc(-1, 1, 1); gs.append(lv.copy().mv(x, hz, 0))
    if both:
        b = f.copy(); b.V[:, 0] = w - b.V[:, 0]; b.V[:, 2] = -th - b.V[:, 2]; gs.append(b); gs.append(lv.copy().sc(1, 1, -1).mv(x, hz, -th)); e = rbox(w, h, th - .002, .003, mat, "y").mv(w / 2, h / 2, -th / 2); e.keep(np.abs(e.V[e.F][:, :, 2].mean(1) + th / 2) < th / 2 - .006); gs.append(e)
        for y in (.22, h / 2, h - .22): gs.append(swatch(lathe([[0, -.055], [.0075, -.052], [.0075, .052], [0, .055]], 8, uvs=1), "brass").rot("x", -90).mv(0, y, .003))
    return merge(gs)


def table(w=1.06, d=.40, h=.82, dust=False):
    """console table: turned legs, carved apron on three sides, shelf. front faces -y"""
    q = [(.95, 0), (1.05, .02), (.80, .045), (.55, .07), (.62, .10), (.98, .17), (.95, .25), (.55, .40), (.48, .47), (.72, .49), (.72, .52), (.50, .535), (.84, .70), (.98, .78), (.62, .845), (.86, .87), (.78, .89)]; hl = h - .032; r = .034; gs = []
    for x in (-w / 2 + .05, w / 2 - .05):
        for y in (-d / 2 + .05, d / 2 - .05): gs.append(lathe([[a * r, b * hl] for a, b in q], 12, "oak_dark").mv(x, y, 0)); gs.append(rbox(r * 2, r * 2, hl * .115, .004, "oak_dark", open_="+z").mv(x, y, hl * .9425))
    top = np.array([[0, 0], [.012, .002], [.016, .010], [.024, .018], [.024, .028], [.020, .032]]); p = seg([[w / 2, -d / 2, hl], [w / 2, d / 2, hl], [-w / 2, d / 2, hl], [-w / 2, -d / 2, hl], [w / 2, -d / 2, hl]], .28)[:-1]; gs.append(sweep(top, p, "oak_dark", up=(0, 0, 1), closed=True))
    e = .020; t = quad([-w / 2 - e, -d / 2 - e, h], [w / 2 + e, -d / 2 - e, h], [w / 2 + e, d / 2 + e, h], [-w / 2 - e, d / 2 + e, h], "oak_dark", 8, 4)
    if dust: into(t, "table", "hallset", np.stack([(t.V[:, 0] + w / 2 + e) / (w + 2 * e), (t.V[:, 1] + d / 2 + e) / (d + 2 * e)], -1))
    else: t.UV = t.UV[:, ::-1].copy()
    gs += [t, quad([-w / 2 - e, d / 2 + e, hl + .002], [w / 2 + e, d / 2 + e, hl + .002], [w / 2 + e, -d / 2 - e, hl + .002], [-w / 2 - e, -d / 2 - e, hl + .002], "oak_dark", 3, 2)]; ah = .105; _, v0, _, v1 = rbx("rin")
    for L, rr, tx, ty in ((w - .14, 0, 0, -d / 2 + .028), (d - .14, 90, w / 2 - .028, 0), (d - .14, -90, -w / 2 + .028, 0)):
        k = L / (ah * 4); nx = int(L / .022); U, Vv = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, 5), indexing="ij"); Hh = hreg("rin", .33 * AT * .022 / (ah * 4)); z = Hh[((1 - Vv) * 511).astype(int), (np.mod(U * k, 1) * 2047).astype(int)] * .010 * np.sin(np.pi * Vv) ** .3
        gs.append(Geo(np.stack([(U - .5) * L, -z - .002, hl - ah + Vv * ah], -1), grid_faces(nx + 1, 5), np.stack([U * k, v0 + (v1 - v0) * Vv], -1), "carve_oak", 70).rot("z", rr).mv(tx, ty, 0))
    gs.append(rbox(w - .08, d - .08, .022, .005, "oak_dark", "x").mv(0, 0, .16)); return merge(gs)


def plate(r=.16):
    """silver salver, beaded rim, engraved well (planar map)"""
    g = lathe([[0, .006], [r * .62, .006], [r * .72, .009], [r * .80, .016], [r * .94, .020], [r, .024], [r * 1.01, .021], [r * .80, .010], [r * .68, .002], [r * .60, 0], [0, 0]], 44, "silver"); g.crease = 60; b = np.array([[1, 0, 0], [0, 1, 0], [-1, 0, 0], [0, -1, 0], [0, 0, 1.1]]) * .0042; f = [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]]
    gs = [g] + [Geo(b + [np.cos(a) * r * .985, np.sin(a) * r * .985, .0235], f, np.zeros((5, 2)), "silver", 80) for a in np.linspace(0, 2 * np.pi, 56, endpoint=False)]; g = merge(gs); return into(g, "silver", "hallset", g.V[:, :2] / (2 * r * 1.02) + .5)


def vase(h=.30):
    p = np.array([[0, 0], [.055, 0], [.058, .008], [.048, .02], [.060, .07], [.076, .13], [.074, .18], [.050, .225], [.034, .25], [.036, .27], [.050, .295], [.054, h], [.049, h - .002], [.038, .272], [.028, .24], [0, .20]]); n = 26; a = np.linspace(0, 2 * np.pi, n + 1); g = lathe(p, n, "porcelain"); v = p[:, 1] / h; v[12:] = 1; q = np.stack(np.broadcast_arrays((a / (2 * np.pi))[:, None], v[None]), -1).reshape(-1, 2); g.crease = 70; return into(g, "porc", "hallset", q)


def umbrella(seed=0):
    """closed black umbrella with a lacquered crook, one material"""
    rn = rnd(seed); n = 32; zs = np.linspace(.10, .72, 7); a = np.linspace(0, 2 * np.pi, n + 1); pr = np.array([.009, .023, .030, .033, .034, .030, .013]) * (.94 + .12 * rn.random()); R = pr[None] * (1 + .24 * np.sin(a * 8 + rn.random() * 6)[:, None] * np.linspace(.6, 1, 7)[None]); tw = zs * 2.2
    V = np.stack([R * np.cos(a[:, None] + tw), R * np.sin(a[:, None] + tw), np.repeat(zs[None], n + 1, 0)], -1); g = into(Geo(V, grid_faces(n + 1, 7), np.stack(np.broadcast_arrays((a / 6.2832)[:, None], np.linspace(0, 1, 7)[None]), -1), "hallset", 70), "cloth", "hallset")
    return merge([g, swatch(tube([[0, 0, 0], [0, 0, .12]], [.003, .005], 6, uvs=1), "lacq"), swatch(tube(catmull([[0, 0, .70], [0, 0, .82], [0, 0, .865], [.018, 0, .895], [.045, 0, .892], [.060, 0, .865], [.060, 0, .845]], 3), .0088, 7, uvs=1), "lacq"), swatch(lathe([[.0315, .43], [.038, .432], [.038, .446], [.0315, .448]], 12, uvs=1), "lacq")])


def stand():
    gs = [lathe([[0, 0], [.13, 0], [.135, .008], [.135, .03], [.128, .038], [.118, .030], [.116, .014], [0, .014]], 20, "iron")]
    for z in (.30, .56): gs.append(tube([[.118 * np.cos(t), .118 * np.sin(t), z] for t in np.linspace(0, 2 * np.pi, 21)], .006, 5, "iron", caps=False))
    for k in range(6):
        t = k * np.pi / 3; c, s = np.cos(t), np.sin(t); gs.append(tube([[.124 * c, .124 * s, .02], [.121 * c, .121 * s, .575]], .0055, 5, "iron", caps=False)); gs.append(lathe([[.005, 0], [.010, .006], [.008, .016], [0, .024]], 7, "iron").mv(.121 * c, .121 * s, .572)); t2 = t + np.pi / 6
        gs.append(tube([[.120 * np.cos(t2 + .16 * np.sin(q)), .120 * np.sin(t2 + .16 * np.sin(q)), .30 + .26 * q / 6.28] for q in np.linspace(0, 6.28, 10)], .0035, 4, "iron", caps=False))
    return merge(gs)


def chandelier(arms=8, R=.46, seed=3):
    """dead iron chandelier, origin = ceiling. light mesh: nobody gets closer than 1.6 m"""
    gs = []; drop = 1.15; rn = rnd(seed)
    for i in range(12): t = np.linspace(0, 2 * np.pi, 8); l = np.stack([.013 * np.cos(t), np.zeros(8), .044 * np.sin(t)], -1); l = l if i % 2 else l[:, [1, 0, 2]]; gs.append(tube(l + [0, 0, -.075 - i * .074], .0036, 4, "iron", caps=False))
    gs.append(lathe([[0, -drop - .34], [.030, -drop - .30], [.020, -drop - .265], [.060, -drop - .17], [.040, -drop - .12], [.020, -drop - .08], [.050, -drop + .01], [.030, -drop + .05], [.012, -drop + .10], [.010, -drop + .22], [0, -drop + .24]], 12, "iron")); gs.append(lathe([[.075, -.002], [.075, -.012], [.05, -.03], [.02, -.045], [0, -.05]], 12, "iron").flip())
    for k in range(arms):
        a = k * 2 * np.pi / arms; p = catmull([[.03, 0, -drop - .16], [.12, 0, -drop - .27], [.27, 0, -drop - .26], [.40, 0, -drop - .13], [R, 0, -drop - .02], [R, 0, -drop + .03]], 2)
        g = [tube(p, np.linspace(.009, .0065, len(p)), 5, "iron", caps=False), lathe([[.004, 0], [.040, .014], [.034, .016], [.013, .012], [.015, .035], [0, .034]], 9, "iron").mv(R, 0, -drop + .02), tube([[.20 + .05 * np.cos(t) * (1 - t / 10), 0, -drop - .17 + .05 * np.sin(t) * (1 - t / 10)] for t in np.linspace(-1.2, 6, 13)], .0045, 4, "iron", caps=False)]
        if rn.random() > .25: hh = .03 + .07 * rn.random(); g.append(lathe([[.0115, 0], [.0115, hh * .8], [.0105, hh], [0, hh - .004]], 7, "wax").mv(R, 0, -drop + .05))
        gs.append(merge(g).rot("z", np.degrees(a)))
    return merge(gs)


PAPER = ["wp_hall_old"]            # the wall paper that hangs in strips
# ------------------------------------------------------------------ age: peeled paper, cobwebs, crumbs ----------------------------------------
def _two(V, UV, seed):
    """thin sheet from a grid (nu, nv, 3): printed front, old paper back 0.9 mm behind"""
    nu, nv = V.shape[:2]; a = np.gradient(V, axis=0); b = np.gradient(V, axis=1); n = np.cross(a, b); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9; f = grid_faces(nu, nv); front = Geo(V, f, UV, PAPER[0], 70); m = np.stack(np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij"), -1); r = rnd(seed).random(2) * .3
    return front, into(Geo(V - n * .0009, f, m * .7 + r, "hallset", 70).flip(), "back", "hallset")


def patch(x0, x1, z0, z1, seed, nx=4, nz=9, taper=.8, z=.0022):
    """bare plaster with torn edges, just in front of the paper"""
    rn = rnd(seed); t = np.linspace(0, 1, nz + 1); c, w = (x0 + x1) / 2, (x1 - x0) / 2; k = taper + (1 - taper) * t; j = lambda: rn.normal(size=nz + 1) * w * .10; l, r = c - w * k + j(), c + w * k + j(); u = np.linspace(0, 1, nx + 1); X = l[None] * (1 - u[:, None]) + r[None] * u[:, None]; Y = z0 + (z1 - z0) * np.repeat(t[None], nx + 1, 0); Y[:, 0] += rn.normal(size=nx + 1) * .02
    return Geo(np.stack([X, Y, np.full(X.shape, z)], -1), grid_faces(nx + 1, nz + 1), np.stack([X, Y], -1) / TILE["plaster"], "plaster"), X, Y


def flap(x0, x1, z0, z1, seed, off=0.0, rho=.045, keep=.85, twist=.05):
    """paper torn off above z0: it folds over, hangs down, shows its back and rolls up at the tip. returns patch, front, back"""
    pt, X, Y = patch(x0, x1, z0, z1, seed); rn = rnd(seed + 3); L = (z1 - z0) * keep; ns = 20; s = np.linspace(0, L, ns + 1); s1 = 3.05 * rho; l2 = min(.16, L * .4); th = 3.05 * np.clip(s / s1, 0, 1) ** .9 + (3.4 + 1.6 * rn.random()) * np.clip((s - L + l2) / l2, 0, 1) ** 1.5
    ds = np.diff(s); y = np.r_[0, np.cumsum(np.cos((th[1:] + th[:-1]) / 2) * ds)]; o = np.r_[0, np.cumsum(np.sin((th[1:] + th[:-1]) / 2) * ds)]; nu = 6; u = np.linspace(0, 1, nu + 1)
    c, w = (x0 + x1) / 2, (x1 - x0) / 2; k = .8 + .2 * s / L; jl, jr = (np.interp(s, np.linspace(0, L, 9), rn.normal(size=9)) * w * .10 for _ in (0, 1)); l, r = c - w * k + jl, c + w * k + jr; U = u[:, None]; X = l[None] * (1 - U) + r[None] * U; tw = twist * (U - .5) * (s / L)[None]; V = np.stack([X + .03 * np.sin(s * 5 + seed)[None] * (s / L)[None], z0 + y[None] + tw * .6, .0035 + o[None] + tw + .006 * np.sin(U * 6 + s[None] * 9)], -1); V[..., 2] = np.maximum(V[..., 2], .0035)
    UV = np.stack([X + off, z0 + np.repeat(s[None], nu + 1, 0)], -1) / TILE[PAPER[0]]; return (pt,) + _two(V, UV, seed)


def lift(x, z0, z1, w, side, seed, off=0.0, turn=3.6):
    """long edge of a paper sheet lifting off at a seam and rolling back. side +1: free edge points to +x"""
    rn = rnd(seed); nz = 16; t = np.linspace(0, 1, nz + 1); k = np.clip(np.sin(np.pi * t), 0, 1) ** .55 * (.75 + .25 * np.sin(t * 9 + seed)); ns = 9; s = np.linspace(0, 1, ns + 1); V = np.zeros((ns + 1, nz + 1, 3)); UV = np.zeros((ns + 1, nz + 1, 2))
    for j in range(nz + 1):
        ww = w * (.35 + .65 * k[j]); th = turn * k[j] * s ** 1.5; d = ww / ns; m = (th[1:] + th[:-1]) / 2; X = np.r_[0, np.cumsum(np.cos(m) * d)]; O = np.r_[0, np.cumsum(np.sin(m) * d)]; V[:, j] = np.stack([x + side * X, np.full(ns + 1, z0 + (z1 - z0) * t[j]), .003 + O], -1); UV[:, j] = np.stack([x + side * s * ww + off, np.full(ns + 1, z0 + (z1 - z0) * t[j])], -1) / TILE[PAPER[0]]
    a, b = _two(V if side > 0 else V[::-1], UV if side > 0 else UV[::-1], seed); e = w * 1.02 * side; pt, _, _ = patch(min(x, x + e), max(x, x + e), z0, z1, seed + 1, 3, 12, 1.0); q = np.clip(np.sin(np.pi * np.clip((pt.V[:, 1] - z0) / (z1 - z0), 0, 1)), 0, 1) ** .5; pt.V[:, 0] = x + (pt.V[:, 0] - x) * (.15 + .85 * q); return pt, a, b


def web(p, a, b, kind="corner", sag=.06, n=3):
    """cobweb card: p = the corner it hangs from, a and b = its two edges. webcard atlas (1024): corner = upper left quarter, strands = upper right, drape = lower half"""
    p, a, b = (np.asarray(q, float) for q in (p, a, b)); U, V = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, n + 1), indexing="ij"); nn = np.cross(a, b); nn /= np.linalg.norm(nn); X = p + U[..., None] * a + V[..., None] * b + (sag * np.sin(np.pi * U) * np.sin(np.pi * V))[..., None] * nn; X[..., 2] -= sag * .5 * np.sin(np.pi * U)
    x0, y0, w, h = dict(corner=(0, 0, .5, .5), strands=(.5, 0, .5, .5), drape=(0, .5, 1, .5))[kind]; return Geo(X, grid_faces(n + 1, n + 1), np.stack([x0 + (.005 + .99 * U) * w, 1 - y0 - (.005 + .99 * V) * h], -1), "webcard", 180)


def crumbs(pts, seed=0, r=(.004, .018), mat="plaster"):
    """bits of plaster on the floor: pts (n,2)"""
    rn = rnd(seed); gs = []; O = np.array([[1, 0, 0], [0, 1, 0], [-1, 0, 0], [0, -1, 0], [0, 0, 1.0], [0, 0, -.2]]); F = [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]]
    for x, y in pts: q = r[0] + (r[1] - r[0]) * rn.random() ** 3; V = O * q * (.6 + .8 * rn.random((6, 3))) * [1, 1, .7]; a = rn.random() * 6.28; V[:, :2] = V[:, :2] @ np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); gs.append(Geo(V + [x, y, 0], F, (V[:, :2] + V[:, 2:]) / .4 + rn.random(2), mat, 10))
    return merge(gs)
