"""python tools/art/furnace.py OUTDIR [tex]   Furnace-head: 2.6 m, burnt body, open coat that still burns at the hem, an iron furnace instead of a head with nine guests in the fire -> furnace.glb
Texture set burnt_*: colour, normal, ORM with the glow of the cracks in the metal channel. Attributes: _EDG metres to the burning edge of the coat; faces use the sheet and attributes of the Frame-head."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human as H, room as RM, framehead as FH
from kit import *
from room import Wall
from framehead import geo_prims, TEX
from guest import fix
from scipy.spatial import cKDTree
from scipy import ndimage as nd
from PIL import Image
mm = np.linalg.norm; rnd = np.random.default_rng
EB = len(H.BONES); X = [f"coat{i:02d}" for i in range(14)] + ["furn", "door"]; XI = {n: EB + i for i, n in enumerate(X)}; NB = EB + len(X); BI = {**H.BI, **XI}
FH.NB = NB; FH.BI = BI
wide = lambda W: np.c_[W, np.zeros((len(W), NB - W.shape[1]))]
def one(n, k): W = np.zeros((n, NB)); W[:, BI[k]] = 1; return W


def cells(P, size, seed):
    """3d voronoi with a warp: distance to the crack between two plates (mm), id noise of the plate"""
    r = rnd(seed); lo, hi = P.min(0) - 2 * size, P.max(0) + 2 * size; n = np.ceil((hi - lo) / size).astype(int); g = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing="ij"), -1).reshape(-1, 3); c = lo + (g + r.uniform(.05, .95, g.shape)) * size
    W = P + np.stack([H.noise3(P, size * .8, seed + 1 + k) for k in range(3)], 1) * size * .28; d, i = cKDTree(c).query(W, 2); v = r.random(len(c)); return (d[:, 1] - d[:, 0]) * .5, v[i[:, 0]]


def maps(g, C, h, rough, glow, ao, R, size, at):
    """height in mm -> normal map with the right scale everywhere, colour, ORM (B = glow)"""
    F = g.F; S = size; nr = R["near"]; f = R["f"]; Hm = (h * 1e-3).astype(np.float32)[nr].reshape(S, S); Hx = np.zeros_like(Hm); Hy = np.zeros_like(Hm); Hx[:, 1:-1] = (Hm[:, 2:] - Hm[:, :-2]) * .5 * S; Hy[1:-1] = (Hm[:-2] - Hm[2:]) * .5 * S; t = g.V[F]; q = g.UV[F]; e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; d1, d2 = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]; D = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; D = np.where(np.abs(D) < 1e-12, 1e-12, D)[:, None]
    Pu = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) / D; Pv = (e2 * d1[:, :1] - e1 * d2[:, :1]) / D; E_, F_, G_ = (Pu * Pu).sum(1), (Pu * Pv).sum(1), (Pv * Pv).sum(1); dt = np.maximum(E_ * G_ - F_ * F_, 1e-14); mx = np.sqrt(np.maximum(E_, G_) / dt); vm = np.bincount(F.ravel(), np.repeat(mx, 3), len(g.V)) / np.maximum(np.bincount(F.ravel(), minlength=len(g.V)), 1); k = at(vm)[nr].reshape(S, S); nx, ny = np.clip(-Hx * k, -2, 2), np.clip(-Hy * k, -2, 2); l = np.sqrt(nx * nx + ny * ny + 1)
    u8 = lambda z: (np.clip(z, 0, 1) * 255 + .5).astype(np.uint8); im = lambda a: a[nr].reshape(S, S, -1); return u8(im(H.to_srgb(C))), u8(np.stack([nx / l, ny / l, 1 / l], -1) * .5 + .5), u8(im(np.stack([.25 + .75 * ao, np.clip(rough, .06, 1), np.clip(glow, 0, 1)], 1)))


def burnt(g, size, J, hot):
    R = H._raster(g, size); F, f, b = g.F, R["f"], R["b"]; b3 = np.c_[1 - b.sum(1), b]; at = lambda q: np.einsum("nk,nk...->n...", b3, q[F][f] if q.ndim == 1 else q[F[f]]); P = at(g.V) * 1e3; N = at(H.normals(g.V, F, g.weld)); N /= mm(N, axis=1)[:, None] + 1e-9; ao = np.clip(at(g.A)[:, 0], 0, 1); n = lambda k, s: H.noise3(P, k, s)
    e1, v1 = cells(P, 34, 5); e2, v2 = cells(P, 11, 9); heat = np.clip(hot(P * 1e-3, N) + .30 * n(120, 3) + .15 * n(40, 4), 0, 1); wd = .5 + 2.6 * heat; cr = 1 - H.smooth(e1, .15 * wd, wd); c2 = 1 - H.smooth(e2, .1, .75); raw = H.smooth(n(70, 6) + .5 * n(22, 7), .30, .62) * (1 - heat * .6)
    h = .9 * H.smooth(e1, 0, 3.2) + .55 * np.exp(-((e1 - 3.0) / 1.6) ** 2) + .30 * H.smooth(e2, 0, 1.1) * (1 - .6 * raw) + .5 * (v1 - .5) + .16 * n(5, 8) + .10 * n(2.2, 9) - .7 * raw + .35 * raw * np.abs(n(9, 10))
    ch = np.array([.0115, .0098, .0090]); C = ch * (.65 + .9 * v1[:, None]) * (1 + .5 * n(6, 11)[:, None]); ash = H.smooth(n(28, 12) + .6 * n(8, 13) + .5 * N[:, 2] + .3 * (H.smooth(e1, 0, 4)), .55, 1.25); C = C * (1 - ash[:, None] * .75) + np.array([.115, .108, .100]) * ash[:, None] * .75
    C = C * (1 - raw[:, None]) + raw[:, None] * np.array([.085, .012, .008]) * (1 + .5 * n(7, 14)[:, None]) * (.35 + .65 * H.smooth(np.abs(n(9, 10)), 0, .35))[:, None]; C *= (1 - .75 * np.maximum(cr, .5 * c2))[:, None] * (.4 + .6 * ao[:, None])
    gl = cr * H.smooth(heat, .12, .75) + .16 * np.exp(-e1 / (2.2 + 4 * heat)) * H.smooth(heat, .3, .9) + .35 * c2 * H.smooth(heat, .62, 1.); return maps(g, np.clip(C, .002, 1), h, .92 - .5 * raw - .1 * ash, gl, ao * (1 - .3 * cr), R, size, at)


# ------------------------------------------------------------------ the iron box. Local frame: x = his left, y = up, z = forward
A_, B0, B1, ARC, ZF, ZB = .235, -.250, .135, .165, .190, -.215
def prof(d=0., n=22, bot=0.):
    """outline of the front, d smaller all round: from the lower right corner over the arch to the lower left one"""
    a = A_ - d; t = np.linspace(0, np.pi, n); r = np.stack([a * np.cos(t), B1 + (ARC - d) * np.sin(t)], 1); s = np.linspace(B0 + d + bot, B1, 7)[:-1]; L = np.r_[np.stack([0 * s + a, s], 1), r, np.stack([0 * s - a, s], 1)[::-1]]; b = np.linspace(-a, a, 8)[1:-1]; return np.r_[L, np.stack([b, 0 * b + B0 + d + bot], 1)]


def band(ps, zs_, mat, crease=40, T=.5):
    """closed outlines ps[i] at depth zs_[i], lofted"""
    P_ = np.stack([np.c_[p, np.full(len(p), z)] for p, z in zip(ps, zs_)]); P_ = np.concatenate([P_, P_[:, :1]], 1); L = np.r_[0, np.cumsum(mm(np.diff(P_[0], axis=0), axis=1))]; K = np.r_[0, np.cumsum([mm(P_[i + 1] - P_[i], axis=1).mean() + 1e-4 for i in range(len(P_) - 1)])]; return Geo(P_, grid_faces(*P_.shape[:2]), np.stack([np.repeat(L[None], len(K), 0), np.repeat(K[:, None], len(L), 1)], -1) / T, mat, crease)


def plate(p, z, mat, T=.5, front=True):
    import mapbox_earcut as ec
    f = np.asarray(ec.triangulate_float64(p.astype(np.float64), np.array([len(p)], np.uint32))).reshape(-1, 3); a, b = p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]; c = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]; f = np.where((c > 0)[:, None], f, f[:, ::-1]); return Geo(np.c_[p, np.full(len(p), z)], f if front else f[:, ::-1], p / T, mat, 30)


def furnace():
    gs, dr = [], []; o, i0 = prof(0), prof(.052, bot=.012); mid = lambda m: m * 0 + np.array([0, .02, 0]); inn = lambda g: fix(g, lambda m: m * [0, 0, 1] + [0, .02, 0])
    gs.append(inn(band([prof(.012), o, o, prof(-.010), prof(-.010), o, o, prof(-.006), prof(-.006), o, prof(.010)], [ZB, ZB + .010, -.110, -.106, -.074, -.070, .110, .113, .150, .154, ZF], "iron")))                                    # shell with two riveted bands
    gs.append(plate(prof(.012), ZB, "iron", front=False)); gs.append(fix(band([prof(.010), prof(.026), prof(.030), prof(.044), i0], [ZF, ZF + .003, ZF + .010, ZF + .010, ZF], "iron"), lambda m: m - [0, 0, 1])); gs.append(inn(band([i0, prof(.056, bot=.012)], [ZF, ZF - .05], "iron")).flip())
    gs.append(inn(band([prof(.056, bot=.012), prof(.050, bot=.02), prof(.050, bot=.02)], [ZF - .05, 0, ZB + .03], "firebrick", 60, .3)).flip()); gs.append(plate(prof(.050, bot=.02), ZB + .03, "firebrick", .3))
    riv = lambda x, y, z, ax=None, r=.0085: (lathe([[r * 1.25, 0], [r * 1.1, .003], [r * .7, .0065], [0, .008]], 9, "iron") if ax is None else lathe([[r * 1.25, 0], [r * 1.1, .003], [r * .7, .0065], [0, .008]], 9, "iron").rot(*ax)).mv(x, y, z)
    p = prof(-.0); L = np.r_[0, np.cumsum(mm(np.diff(np.r_[p, p[:1]], axis=0), axis=1))]
    for zc_ in (-.09, .132):
        for s in np.arange(.02, L[-1], .062): j = np.searchsorted(L, s) - 1; a, b = p[j], p[(j + 1) % len(p)]; q = a + (b - a) * (s - L[j]) / max(L[j + 1] - L[j], 1e-6); t = (b - a) / mm(b - a); nn = np.array([t[1], -t[0]]); g = riv(0, 0, 0, None); V = np.asarray(g.V); g.V = (q[0] + nn[0] * (V[:, 2] + .008) + V[:, 0] * t[0], q[1] + nn[1] * (V[:, 2] + .008) + V[:, 0] * t[1], zc_ + V[:, 1]); g.V = np.stack(g.V, 1).astype(np.float32); gs.append(fix(g, [q[0], q[1], zc_]))
    # name plate, feet of the stove as a crown of leaves, pipe
    gs.append(tube(np.c_[prof(.036), np.full(len(prof(.036)), ZF + .012)][np.r_[0:len(prof(.036)), 0]], .0055, 6, "iron", caps=False))
    for a in np.linspace(.35, np.pi - .35, 7): c, s = np.cos(a), np.sin(a); l = .034 + .030 * np.sin(a) ** 6; q = np.array([A_ * c, B1 + ARC * s]); gs.append(fix(Geo([[*(q - np.array([-s, c]) * .020), ZF - .01], [*(q + np.array([-s, c]) * .020), ZF - .01], [*(q + np.array([c, s]) * l), ZF + .012], [*q, ZF + .022], [*q, ZF - .03]], [[0, 3, 2], [3, 1, 2], [0, 2, 4], [1, 4, 2]], [[0, 0], [.1, 0], [.05, .1], [.05, 0], [.05, .02]], "iron", 40), [q[0] * .8, q[1] * .8, ZF - .02]))
    pp = catmull(np.array([[-.06, B1 + ARC - .02, -.10], [-.06, B1 + ARC + .09, -.10], [-.075, B1 + ARC + .16, -.12], [-.15, B1 + ARC + .20, -.17]]), 6); gs.append(tube(pp, .046, 16, "iron", caps=False)); gs.append(tube(pp, .040, 14, "firebrick", caps=False).flip()); gs += [tube(pp[[k, k + 1]] + (pp[k + 1] - pp[k]) * .0, .052, 16, "iron", caps=True) for k in (1, 8, 14)]
    # collar and four straps that hold it on the neck
    gs.append(lathe([[.088, -.10], [.098, -.095], [.098, -.055], [.080, -.05], [.076, .01], [.13, .02], [.13, .03]], 28, "iron").rot("x", -90).mv(0, B0 - .025, -.02))
    # coals on the floor
    r = rnd(3)
    for k in range(46): gs.append(lathe([[0, -.6], [.8, -.4], [1, .1], [.6, .5], [0, .6]], 6, "coal").sc(r.uniform(.014, .030)).rot("z", r.uniform(0, 90)).rot("x", r.uniform(0, 180)).mv(r.uniform(-A_ + .07, A_ - .07), B0 + .045 + r.uniform(0, .02), r.uniform(ZB + .06, ZF - .03)))
    # door, hinge on his left: closed here, the bone turns it
    d0, d1, d2 = prof(.040, bot=.008), prof(.050, bot=.008), prof(.118, bot=.09); zf = ZF + .016; dr.append(fix(band([d0, d0, d1, prof(.060, bot=.012), prof(.064, bot=.014), prof(.108, bot=.08), prof(.112, bot=.085), d2, d2, d0], [zf, zf + .018, zf + .024, zf + .024, zf + .018, zf + .018, zf + .024, zf + .020, zf, zf], "iron", 30), lambda m: np.c_[m[:, :2] * 0 + [0, .02], 0 * m[:, 2] + zf + .010])); 
    F_ = dr[-1]; m = F_.V[F_.F].mean(1); nn = np.cross(F_.V[F_.F[:, 1]] - F_.V[F_.F[:, 0]], F_.V[F_.F[:, 2]] - F_.V[F_.F[:, 0]])
    n_ = len(d0); want = np.zeros((len(F_.F), 3)); ring_ = F_.F.min(1) // (n_ + 1); want[ring_ == 0] = (m * [1, 1, 0] - [0, .02, 0])[ring_ == 0]; want[(ring_ > 0) & (ring_ < 7)] = [0, 0, 1]; want[ring_ == 7] = -(m * [1, 1, 0] - [0, .02, 0])[ring_ == 7]; want[ring_ == 8] = [0, 0, -1]; F_.F = np.where(((nn * want).sum(1) < 0)[:, None], F_.F[:, ::-1], F_.F)
    for x in np.linspace(-.085, .085, 5): y1 = B1 + (ARC - .118) * np.sqrt(max(0, 1 - (x / (A_ - .118)) ** 2)); dr.append(tube(np.array([[x, B0 + .20, zf + .010], [x, y1 + .012, zf + .010]]), .0065, 7, "iron", caps=False))
    dr += [tube(np.array([[-.13, -.05, zf + .012], [.13, -.05, zf + .012]]), .007, 7, "iron", caps=False), tube(catmull(np.array([[-A_ + .055, -.02, zf + .02], [-A_ + .055, -.02, zf + .055], [-A_ + .055, -.075, zf + .065], [-A_ + .055, -.095, zf + .06]]), 5), .009, 9, "brass"), rbox(.10, .030, .012, .003, "iron").mv(-A_ + .045, -.02, zf + .026)]
    for y in (-.17, .10): dr += [rbox(.16, .028, .010, .003, "iron").mv(A_ - .085, y, zf + .026), tube(np.array([[A_ - .012, y - .026, zf + .010], [A_ - .012, y + .026, zf + .010]]), .012, 10, "iron")] + [riv(A_ - .05 - .045 * k, y, zf + .031) for k in range(3)]
    hinge = np.array([A_ - .012, 0, zf + .010])
    # fire: three sheets, drawn by the game
    fl = [quad([-w_, B0 + .03, z_], [w_, B0 + .03, z_], [w_, B0 + .03 + h_, z_], [-w_, B0 + .03 + h_, z_], "flame", 1, 1) for w_, h_, z_ in ((.17, .30, ZF - .035), (.178, .46, .02), (.178, .50, -.10))]
    for k, q in enumerate(fl): q.UV = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], np.float32)[np.lexsort((q.V[:, 1], q.V[:, 0]))[np.argsort(np.lexsort((q.V[:, 1], q.V[:, 0])))]] * 0 + np.stack([(q.V[:, 0] > 0) * 1. + k, (q.V[:, 1] > B0 + .1) * 1.], 1)
    return merge(gs), merge(dr), hinge, merge(fl)


def main():
    out = sys.argv[1]; tex = "tex" in sys.argv; h = H.Human(gender=1, age=62, weight=.02, muscle=.62, height=2.16, seed=77, prop=.62, expr=False); J = {k: np.array(v, float) for k, v in h.J.items()}; nk = J["neck"]; prims = []
    m = h.pick("body"); hd = H.part(h, "head").rows if hasattr(H.part(h, "head"), "rows") else []; keep = ~np.isin(m.Q[:, 0], m.Q[0:0, 0]); c = m.V[np.where(m.Q < 0, m.Q[:, :1], m.Q)].mean(1); m = m.sub(~((c[:, 2] > nk[2] + .075) & (np.abs(c[:, 0]) < .22)))
    # fingers grow: everything beyond the wrist is stretched along the hand, the joints with it
    for s in "LR":
        w0, ax = J["hand" + s], J["mid" + s + "2"] - J["hand" + s]; L0 = mm(J["mid" + s + "1"] - w0); ax /= mm(ax)
        def grow(p, w0=w0, ax=ax, L0=L0): t = (p - w0) @ ax; e = np.maximum(t - L0 * .55, 0); return p + (e * .95)[..., None] * ax
        k = mm(m.V - J["mid" + s + "1"], axis=1) < .36; k &= (m.V - w0) @ ax > 0; m.V[k] = grow(m.V[k])
        for n_ in ("thumb", "index", "mid", "ring", "pinky"):
            for i in "123": J[f"{n_}{s}{i}"] = grow(J[f"{n_}{s}{i}"][None])[0]
    # starved: the belly falls in, the ribs stand out
    V = m.V; ch, hp = J["chest"], J["hips"]; bz = np.interp(V[:, 2], [hp[2] + .02, (hp[2] + ch[2]) / 2, ch[2] - .02], [0, 1, 0]) * (np.abs(V[:, 0]) < .20) * (V[:, 1] > hp[1] - .02); V[:, 1] -= .050 * bz * np.clip((V[:, 1] - hp[1] + .02) / .10, 0, 1); V[:, 0] *= 1 - .12 * np.interp(V[:, 2], [hp[2] + .02, (hp[2] + ch[2]) / 2, ch[2] - .02], [0, 1, 0]) * (np.abs(V[:, 0]) < .20)
    m.V = V; m = H.own_uv(m, faces=0.); ribs = lambda P: np.cos((P[:, 2] + .42 * np.abs(P[:, 0]) - ch[2]) / .036 * np.pi)
    def hot(P, N):
        fr = H.smooth(N[:, 1], -.15, .5); d = np.hypot(P[:, 0] / .13, (P[:, 2] - ch[2] - .03) / .22); a = 1.05 * np.exp(-d**2) * fr; a = a * (.55 + .45 * H.smooth(-ribs(P), -.3, .6)); nd_ = mm(P - nk, axis=1); a = np.maximum(a, .95 * np.exp(-(nd_ / .13) ** 2))
        for s in "LR": a = np.maximum(a, .55 * np.exp(-(mm(P - J["fore" + s], axis=1) / .16) ** 2)); a = np.maximum(a, .70 * np.exp(-(mm(P - J["mid" + s + "2"], axis=1) / .15) ** 2)); a = np.maximum(a, .62 * np.exp(-((P[:, 2] - .10) / .20) ** 2))
        return a
    if tex: [Image.fromarray(a).save(f"{TEX}/burnt_{q}.png") for a, q in zip(burnt(m, 2048, J, hot), "anr")]
    m.V = m.V + H.normals(m.V, m.F, m.weld) * (.0045 * ribs(m.V) * np.exp(-((m.V[:, 2] - ch[2] - .01) / .12) ** 4) * (np.abs(m.V[:, 0]) < .17))[:, None]
    lo = H.decimate(m, 15000); W = H.max4(wide(lo.W)); o = np.argsort(-W, 1, "stable")[:, :4]; w = np.take_along_axis(W, o, 1); w /= w.sum(1, keepdims=True); w8 = np.floor(w * 255 + .5).astype(int); w8[:, 0] += 255 - w8.sum(1); o = np.where(w8 > 0, o, 0)
    prims.append(dict(node="body", mat="burnt", idx=lo.F, attr=dict(POSITION=H._y(lo.V), NORMAL=H._y(H.normals(lo.V, lo.F, lo.weld)), TEXCOORD_0=np.stack([lo.UV[:, 0], 1 - lo.UV[:, 1]], -1), JOINTS_0=o.astype(np.uint8), WEIGHTS_0=w8.astype(np.uint8))))
    bd = lo; tr = cKDTree(bd.V); print("body", len(lo.F), "neck", nk.round(3), "hand", J["handR"].round(3))
    # ---- claws
    cl_ = []; tipw = []
    for s in "LR":
        for f in ("thumb", "index", "mid", "ring", "pinky"): a, b = J[f"{f}{s}2"], J[f"{f}{s}3"]; d = (b - a) / mm(b - a); on = bd.W[:, H.BI[f"{f}{s}3"]] > .5; t = b + d * ((bd.V[on] - b) @ d).max(); cl_.append(tube(catmull(np.array([t - d * .030, t + d * .004, t + d * .035 - [0, 0, .004], t + d * .062 - [0, 0, .014]]), 4), np.interp(np.linspace(0, 1, 13), [0, .35, 1], [.0075, .0072, .0008]), 8, "claw")); tipw.append((t, f"{f}{s}3"))
    ct = cKDTree(np.array([t for t, _ in tipw]))
    def wclaw(p): k = ct.query(p)[1]; W = np.zeros((len(p), NB)); W[np.arange(len(p)), [BI[tipw[i][1]] for i in k]] = 1; return W
    prims += geo_prims(merge(cl_), wclaw)
    # ---- the coat: open from the collar to the hem
    arm = bd.W[:, [H.BI[b] for b in H.BONES if b[:3] in ("arm", "for", "han", "thu", "ind", "mid", "rin", "pin")]].sum(1); tv = bd.V[arm < .35]; hipz = J["thighL"][2] + .03; top = nk[2] + .005; hem = .42; nph = 110; ph = np.linspace(0, 2 * np.pi, nph, endpoint=False); zs = np.r_[np.linspace(hem, hipz, 30)[:-1], np.linspace(hipz, top, 32)]; cy = lambda z: np.interp(z, [hem, hipz, ch[2], top], [hp[1] - .03, hp[1], ch[1] + .01, nk[1]]); Rr = np.zeros((len(zs), nph)); an = np.arctan2(tv[:, 0], tv[:, 1]) % (2 * np.pi); rn = rnd(12)
    for i, z in enumerate(zs):
        zz = max(z, hipz); q = np.abs(tv[:, 2] - zz) < .035; r = np.zeros(nph); k = (an[q] / (2 * np.pi) * nph).round().astype(int) % nph; np.maximum.at(r, k, np.hypot(tv[q, 0], tv[q, 1] - cy(zz))); v = r > 0; Rr[i] = nd.gaussian_filter1d(np.interp(np.arange(nph), np.flatnonzero(v), r[v], period=nph), 2.5, mode="wrap")
    Rr = nd.gaussian_filter1d(Rr, 1.6, axis=0); low = np.clip((hipz - zs) / (hipz - hem), 0, 1)[:, None]; Rr = Rr * (1 - .25 * low) + .25 * low * Rr.mean(1, keepdims=True) + .026 + .135 * low**.8; fold = sum(a * np.sin(ph * f + p + 1.7 * low * np.sin(p * 3)) for a, f, p in ((.5, 8, 1.), (.4, 13, 2.4), (.3, 5, .3), (.2, 21, 4.))); Rr += low * (.012 + .040 * low) * fold + .005 * nd.gaussian_filter(rn.normal(size=Rr.shape), (1.2, 2.5), mode=("nearest", "wrap")) * 6
    def S(z, f, e=0.): c = np.stack([np.interp(z, zs, np.arange(len(zs))), (f % (2 * np.pi)) / (2 * np.pi) * nph]); r = nd.map_coordinates(np.c_[Rr, Rr[:, :1]], c, order=1, mode="nearest") + e; return np.stack([r * np.sin(f), cy(z) + r * np.cos(f), z], -1)
    axis = lambda q: np.stack([0 * q[:, 0], cy(q[:, 2]), q[:, 2]], -1); gap = lambda z: np.interp(z, [hem, hipz, ch[2] - .10, ch[2] + .06, top], [.62, .55, .60, .66, .80]); nf = 96; zz = np.r_[np.linspace(hem, hipz, 24)[:-1], np.linspace(hipz, top, 24)]; Fz, U_ = np.meshgrid(zz, np.linspace(0, 1, nf + 1), indexing="ij"); G_ = gap(Fz); Ff = G_ + U_ * (2 * np.pi - 2 * G_); gc, eg = [], []
    side = np.minimum(U_, 1 - U_) * (2 * np.pi - 2 * G_) * .20; ed = np.minimum(Fz - hem, side * 1.2 + .10 + .25 * H.smooth(Fz, hipz, ch[2]))
    for e_, mt in ((0, "coat_b"), (-.010, "coat_b")): V = S(Fz.ravel(), Ff.ravel(), e_).reshape(*Fz.shape, 3); g = fix(Geo(V, grid_faces(*Fz.shape), np.stack([Ff * .28, Fz], -1) / 1.1, mt, 75), axis); gc.append(g if e_ == 0 else g.flip()); eg.append((V.reshape(-1, 3), ed.ravel()))
    for s in (1, -1):                                                                      # wide lapels, bent back
        z1 = np.linspace(hipz + .05, top - .01, 26); k = np.linspace(0, 1, 26); wd = np.interp(k, [0, .3, .78, .82, 1], [.03, .085, .15, .11, .10]); f0 = gap(z1) * s; r_ = .17; T = np.stack([S(z1, f0, .002), S(z1, f0 - s * .01 / r_, .010), S(z1, f0 + s * wd * .5 / r_, .022), S(z1, f0 + s * wd / r_, .012), S(z1, f0 + s * wd * .97 / r_, .003)], 1); g = fix(Geo(T, grid_faces(26, 5), np.stack([np.repeat([[0, .02, .06, .12, .125]], 26, 0), np.repeat(z1[:, None], 5, 1)], -1) / 1.1, "coat_b", 60), axis); gc.append(g); eg.append((T.reshape(-1, 3), np.full(26 * 5, .3)))
    fc = np.linspace(.75, 2 * np.pi - .75, 44); c0 = S(np.full(44, top - .02), fc); dn = c0 - np.array([0, cy(top), top]); dn[:, 2] = 0; dn /= mm(dn, axis=1)[:, None]; hg = .11 * (.7 - .3 * np.cos(fc)) * (1 + .12 * np.sin(fc * 7)); up = np.array([0, 0, 1.]); C = np.stack([c0, c0 + dn * .012 + up * .04, c0 + dn * .045 + hg[:, None] * up, c0 + dn * .055 + (hg - .010)[:, None] * up, c0 + dn * .035 + .03 * up], 1); g = fix(Geo(C, grid_faces(44, 5), np.stack([np.repeat((fc * .15)[:, None], 5, 1), np.repeat([[0, .05, .12, .14, .2]], 44, 0)], -1) / 1.1, "coat_b", 60), axis); gc += [g]; eg.append((C.reshape(-1, 3), np.repeat([[.3, .2, .02, .02, .2]], 44, 0).ravel()))
    for s in "LR":
        a, b_, c = J["arm" + s], J["fore" + s], J["hand" + s]; sg = -1 if s == "L" else 1; d0 = (b_ - a) / mm(b_ - a); end = b_ + (c - b_) * (.80 if s == "L" else .55); path = catmull(np.array([a - d0 * .070 + [-sg * .012, 0, .010], a + d0 * .10, (a + b_) / 2, b_, (b_ + end) / 2, end]), 8); n = len(path); t = np.linspace(0, 1, n); T = np.gradient(path, axis=0); T /= mm(T, axis=1)[:, None]; u = np.cross(T, [0, 1, 0]); u /= mm(u, axis=1)[:, None]; v = np.cross(T, u); k = 20; f = np.linspace(0, 2 * np.pi, k + 1)
        r = np.interp(t, [0, .05, .14, .24, .5, .56, .85, 1], [.040, .072, .088, .084, .064, .070, .066, .082]); wr = .006 * np.sin(t[:, None] * 95 + 2 * np.sin(f * 2)) * (np.exp(-((t - .52) / .12) ** 2) + .35)[:, None] * (.5 + .5 * np.cos(f - 1)); rr = r[:, None] + wr; ds = np.repeat((mm(path[-1] - path[0]) * 1.05 * (1 - t))[:, None], k + 1, 1) + .012
        for e_ in (0, -.007): Vs = path[:, None] + (rr + e_)[..., None] * (np.cos(f)[None, :, None] * u[:, None] + np.sin(f)[None, :, None] * v[:, None]); pt = cKDTree(path); g = fix(Geo(Vs, grid_faces(n, k + 1), np.stack([np.repeat((f * .075)[None], n, 0), np.repeat(t[:, None], k + 1, 1) * .75], -1) / 1.1, "coat_b", 60), lambda q: path[pt.query(q)[1]]); gc.append(g if e_ == 0 else g.flip()); eg.append((Vs.reshape(-1, 3), ds.ravel()))
    # rags of trousers
    for s in "LR":
        a, b_, c = J["thigh" + s], J["shin" + s], J["foot" + s]; path = catmull(np.array([a * [.60, 1, 1] + [0, 0, .085], a * [.86, 1, 1] + [0, 0, .035], a * [1.0, 1, 1] + [0, 0, -.06], (a + b_) / 2 + [0, .02, 0], b_ + [0, .012, 0], (b_ + c) / 2 + [0, -.012, 0]]), 7); t = np.linspace(0, 1, len(path)); r = np.interp(t, [0, .10, .22, .40, .7, 1], [.086, .100, .102, .088, .068, .074]); k = 18; f = np.linspace(0, 2 * np.pi, k + 1); Vs = np.stack([np.stack([p[0] + q * np.cos(f), p[1] + q * np.sin(f) * 1.05, np.full(k + 1, p[2])], -1) for p, q in zip(path, r)]); Vs[..., :2] += (.006 * np.sin(Vs[..., 2:] * 60 + 3 * np.sin(f * 2)[None, :, None])); pt = cKDTree(path); g = fix(Geo(Vs, grid_faces(len(path), k + 1), np.stack([np.repeat((f * .08)[None], len(path), 0), Vs[..., 2]], -1) / .9, "coat_b", 60), lambda q: path[pt.query(q)[1]]); gc.append(g); eg.append((Vs.reshape(-1, 3), (Vs[..., 2] - path[-1][2]).ravel() + .02))
    ca = np.radians(np.linspace(0, 360, 8)[:-1] + 25.7); cb = [np.array([.20 * np.sin(a), cy(hipz) + .16 * np.cos(a), hipz - .03]) for a in ca]; cl = [np.array([.30 * np.sin(a), cy(hipz) + .27 * np.cos(a), (hipz + hem) / 2 - .02]) for a in ca]
    def wcoat(p):
        d_, k = tr.query(p, 6); w = 1 / (d_ + .004) ** 2; W = wide((bd.W[k] * w[..., None]).sum(1) / w.sum(1)[:, None]); z = p[:, 2]; legs = lg.query(p)[0] < .002; lowm = np.clip((hipz + .05 - z) / .12, 0, 1) * ~legs; a = np.arctan2(p[:, 0], p[:, 1] - cy(z)); dd = np.abs((a[:, None] - ca[None] + np.pi) % (2 * np.pi) - np.pi); wa = np.clip(1 - dd / (2 * np.pi / 7), 0, 1); wa /= np.maximum(wa.sum(1, keepdims=True), 1e-6); kz = np.clip((hipz - .05 - z) / (hipz - hem) * 1.7 - .35, 0, 1)[:, None]; C = np.zeros((len(p), NB)); C[:, XI["coat00"]:XI["coat00"] + 7] = wa * (1 - kz); C[:, XI["coat07"]:XI["coat07"] + 7] = wa * kz; return W * (1 - lowm[:, None]) + C * lowm[:, None]
    lg = cKDTree(np.concatenate([v for v, _ in eg[-2:]])); ev = np.concatenate([v for v, _ in eg]); et = cKDTree(ev); ee = np.concatenate([d for _, d in eg]); cp = geo_prims(merge(gc), wcoat)
    for p in cp: q = p["attr"]["POSITION"]; p["attr"]["_EDG"] = ee[et.query(np.stack([q[:, 0], -q[:, 2], q[:, 1]], -1))[1]].clip(0, 1).astype(np.float32)
    prims += cp
    # ---- the furnace
    fy, zc = nk[1] + .055, nk[2] + .315; W0 = Wall([0, fy, zc], [-1, 0, 0], [0, 1, 0]); box, door, hinge, fire = furnace(); prims += geo_prims(W0(box), lambda p: one(len(p), "furn")); prims += geo_prims(W0(door), lambda p: one(len(p), "door")); fp_ = geo_prims(W0(fire), lambda p: one(len(p), "furn")); prims += fp_
    hp_ = W0(Geo([hinge], [[0, 0, 0]], [[0, 0]])).V[0]
    for sx, sy in ((-1, 1), (1, 1), (-1, -1), (1, -1)): a = np.array([sx * .10, fy + sy * .08, zc + B0 + .01]); b = np.array([sx * .165, nk[1] + sy * .085 - .01, nk[2] - .055]); prims += geo_prims(tube(catmull(np.array([a, (a + b) / 2 + [sx * .03, sy * .01, .02], b, b + [sx * .05, sy * .005, -.05]]), 5), .009, 7, "iron"), lambda p: one(len(p), "chest") * np.clip((nk[2] + .02 - p[:, 2:]) / .08, 0, 1) + one(len(p), "furn") * (1 - np.clip((nk[2] + .02 - p[:, 2:]) / .08, 0, 1)))
    # nine guests in the fire
    P9 = [(x, z) for z in (.125, -.005, -.130) for x in (-.112, .002, .114)]; pick = [6, 1, 0, 3, 2, 4, 5, 8, 7]; F0 = list(FH.FACES); ps = []
    for k, (i, (x, z)) in enumerate(zip(pick, P9)): q = list(F0[i]); q[4], q[5], q[6], q[7] = x, z - .02, q[6] * (.70 if k != 4 else .80), {"scream": .8, "browUp": .5} if k % 2 == 0 else {"cry": .7, "scream": .35}; FH.FACES[i] = tuple(q); O, _ = FH.face(i, None, None); ps += O
    V, F, N, U, J_, B_, S_, I_ = FH.flesh_prim(ps, at=(0, fy - .015, zc + .012)); W = H.max4(one(len(V), "furn")); o = np.argsort(-W, 1, "stable")[:, :4]; w8 = np.zeros((len(V), 4), int); w8[:, 0] = 255; o = np.where(w8 > 0, o, 0); q = lambda a: H._y(np.clip(a * 20, -1, 1))
    prims.append(dict(node="body", mat="fh_flesh", idx=F, attr=dict(POSITION=H._y(V), NORMAL=H._y(N), TEXCOORD_0=np.stack([U[:, 0], 1 - U[:, 1]], -1), JOINTS_0=o.astype(np.uint8), WEIGHTS_0=w8.astype(np.uint8), _JAW=q(J_), _BLK=q(B_), _SML=q(S_), _FID=I_)))
    merged = {}
    for p in prims:
        if p["mat"] in merged and set(p["attr"]) == set(merged[p["mat"]]["attr"]): q = merged[p["mat"]]; q["idx"] = np.r_[q["idx"], p["idx"] + len(q["attr"]["POSITION"])]; q["attr"] = {k: np.concatenate([q["attr"][k], p["attr"][k]]) for k in q["attr"]}
        else: merged[p["mat"]] = p
    extra = [(f"coat{i:02d}", "hips", cb[i]) for i in range(7)] + [(f"coat{i+7:02d}", f"coat{i:02d}", cl[i]) for i in range(7)] + [("furn", "head", [0, fy, zc]), ("door", "furn", hp_)]
    os.makedirs(out, exist_ok=True); RM.write_glb(f"{out}/furnace.glb", list(merged.values()), dict(name="furnace", joints={**{b: [round(float(q), 5) for q in J[b]] for b in H.BONES}, **{n: [round(float(q), 5) for q in p] for n, _, p in extra}}, faces=[[i, *p] for i, p in zip(pick, P9)], height=round(float(zc + .3), 3)), skins=H.skeleton(J, extra)); print({k: len(v["idx"]) for k, v in merged.items()}, "total", sum(len(v["idx"]) for v in merged.values()), "top", zc + .3)


if __name__ == "__main__": main()
