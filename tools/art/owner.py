"""python tools/art/owner.py OUTDIR [tex]   The Owner: a very tall host in a perfect suit. Keyholes for eyes, keys for fingertips, and a face that opens like a double door -> owner.glb
Texture set owner_* (head left, hand right). Attribute _SID: 0 head, -1 left leaf of the face, +1 right leaf. The game cuts the door shape out of the head in the shader (same numbers there: DOOR)."""
import sys, os, copy, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human as H, room as RM, framehead as FH, furnace as FU, guest as GU
from kit import *
from framehead import geo_prims, TEX
from scipy.spatial import cKDTree
from PIL import Image
mm = np.linalg.norm
EB = len(H.BONES); X = ["faceL", "faceR"]; NB = EB + 2; BI = {**H.BI, "faceL": EB, "faceR": EB + 1}; FH.NB = NB; FH.BI = BI
wide = lambda W: np.c_[W, np.zeros((len(W), NB - W.shape[1]))]
def one(n, k): W = np.zeros((n, NB)); W[:, BI[k]] = 1; return W
BIG = 1.215                                                      # he is a man of 1.80 m, enlarged; only the head keeps its size
SMALL = 1.04
LIFT = .085                                                      # so much longer is the neck
DOOR = dict(a=.0600, z0=-.106, z1=.080, arc=.032)                # half width, bottom, spring line, height of the arch; z from the middle of the eyes


def door(d=0., n=26):
    """outline of the double door in the face, d smaller all round: up the left side, over the arch, down the right side, along the chin"""
    a, z0, z1, h = DOOR["a"] - d, DOOR["z0"] + d, DOOR["z1"], DOOR["arc"] - d; t = np.linspace(np.pi, 0, n); s = np.linspace(z0, z1, 14)[:-1]
    b = np.linspace(a, -a, 14)[1:-1]; return np.r_[np.c_[0 * s - a, s], np.c_[a * np.cos(t), z1 + h * np.sin(t)], np.c_[0 * s + a, s[::-1]], np.c_[b, 0 * b + z0]]


def key(l=.045, r=.0021, bit=.010, teeth=3, mat="iron", seed=0):
    """old key without its bow, along +z from 0 to l, sharpened"""
    q = np.random.default_rng(seed); g = [lathe([[r * 1.7, 0], [r * 1.9, l * .03], [r * 1.2, l * .06], [r, l * .1], [r * .95, l * .8], [r * .3, l]], 9, mat), lathe([[r, l * .16], [r * 1.7, l * .18], [r * 1.7, l * .21], [r, l * .23]], 9, mat)]
    for k in range(teeth): z = l * (.52 + .36 * k / max(teeth - 1, 1)); h = l * .30 / teeth; g.append(rbox(bit * q.uniform(.65, 1.), r * .9, h, .0003, mat).mv(bit * .45, 0, z))
    g.append(rbox(bit * .42, r * .9, l * .44, .0003, mat).mv(bit * .20, 0, l * .70)); return merge(g)


def ring(k, seg=26, n=9):
    """bow of a key"""
    t = np.linspace(0, 2 * np.pi, seg + 1); return tube(np.stack([k * np.cos(t), 0 * t, k * .8 * np.sin(t) + k * .8], 1), k * .16, n, "iron", caps=False)


def align(g, at, d, roll=0.):
    d = np.asarray(d, float) / mm(d); u = np.cross([0, 1, 0] if abs(d[1]) < .9 else [1, 0, 0], d); u /= mm(u); v = np.cross(d, u); c, s = np.cos(roll), np.sin(roll); V = np.asarray(g.V, float); g = copy.copy(g); g.V = (np.asarray(at) + V[:, :1] * (u * c + v * s) + V[:, 1:2] * (v * c - u * s) + V[:, 2:] * d).astype(np.float32); return g


def escutcheon():
    """brass plate with a keyhole. x across, y up, z out; bent like a lid"""
    import mapbox_earcut as ec
    t = np.linspace(0, 2 * np.pi, 41)[:-1]; o = np.c_[.0165 * np.sin(t) * (1 + .10 * np.cos(4 * t)), .0225 * np.cos(t) * (1 + .06 * np.cos(4 * t))]; th = np.linspace(-np.pi + .42, np.pi - .42, 17); hole = np.r_[np.c_[.0056 * np.sin(th), .0046 + .0056 * np.cos(th)], [[.0050, -.0125], [-.0050, -.0125]]]
    P = np.r_[o, hole]; f = np.asarray(ec.triangulate_float64(P.astype(np.float64), np.array([len(o), len(P)], np.uint32))).reshape(-1, 3); bend = lambda p, z: np.c_[p, z - (p ** 2).sum(1) / .052]
    a, b = P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]]; f = np.where((a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0] > 0)[:, None], f, f[:, ::-1]); gs = [Geo(bend(P, .0022), f, P / .3, "brass", 30)]
    def wall(p, z0, z1, flip): V = np.stack([bend(p, z0), bend(p * (1 if flip else 1.03), z1)]); V = np.concatenate([V, V[:, :1]], 1); g = Geo(V, grid_faces(2, len(p) + 1), np.zeros((2, len(p) + 1, 2)), "brass", 30); return GU.fix(g, (lambda m: m * [0, 0, 1])) if not flip else GU.fix(g, (lambda m: m * [0, 0, 1])).flip()
    gs += [wall(o, .0022, -.004, False), wall(hole, .0022, -.0045, True)]; rim = o * .90; gs.append(tube(np.r_[bend(rim, .0026), bend(rim, .0026)[:1]], .0007, 6, "brass", caps=False))
    for y in (.0175, -.0182): gs.append(lathe([[.0017, 0], [.0014, .0007], [0, .0009]], 9, "brass").mv(0, y, .0022 - y * y / .052))
    return merge(gs)


def main():
    out = sys.argv[1]; tex = "tex" in sys.argv; h = H.Human(gender=1, age=54, weight=.50, muscle=.25, height=1.78, seed=31); hh = H.Human(gender=1, age=63, weight=.12, muscle=.25, height=1.78, seed=41); prims = []; gc = []; J0 = {k: np.array(v, float) for k, v in h.J.items()}; n0 = J0["neck"]
    lift = lambda m: (m.W[:, [H.BI[b] for b in ("head", "jaw", "eyeL", "eyeR")]].sum(1) + .45 * m.W[:, H.BI["neck"]]).clip(0, 1) * LIFT
    bd, tr = GU.suit(h, J0, n0, gc, .002); gc = [g.sc(BIG) for g in gc if g.M[0] != "tie"]; J = {k: v * BIG for k, v in J0.items()}; hd = H.own_uv(H.part(hh, "head")); maps = None; Jh = {k: np.array(v, float) + n0 - hh.J["neck"] for k, v in hh.J.items()}; hd.V = hd.V + n0 - hh.J["neck"]
    def up(V, W, l=True): f = (W[:, [H.BI[b] for b in ("head", "jaw", "eyeL", "eyeR")]].sum(1) + .45 * W[:, H.BI["neck"]]).clip(0, 1)[:, None]; return n0 * BIG + (V - n0) * (BIG + (SMALL - BIG) * f)
    for b in ("head", "jaw", "eyeL", "eyeR"): J[b] = n0 * BIG + (Jh[b] - n0) * SMALL
    H.grayness = lambda *a: .30
    base = {"smile": 1.0, "wide": .2, "jawOpen": .0, "browUp": .15}
    if tex:
        maps = [np.zeros((1024, 2048, 3), np.uint8) for _ in range(3)]; sk = [a.astype(np.float32) for a in H.skin(hd, 1024, tone=.20, scalp="short", extra=dict(pale=.95, circles=1., veins=.55), hair=(.010, .009, .009))]
        g = hd.pick("body"); R = H._raster(g, 1024); b3 = np.c_[1 - R["b"].sum(1), R["b"]]; P = np.einsum("nk,nkd->nd", b3, g.V[g.F[R["f"]]]) * 1e3; e, _ = FU.cells(P, 9., 3); e2, _ = FU.cells(P, 30., 8); cr = np.maximum((1 - H.smooth(e, .04, .22)) * H.smooth(H.noise3(P, 34, 4), -.2, .5), (1 - H.smooth(e2, .1, .4)) * .9); cr = cr[R["near"]].reshape(1024, 1024, 1)
        lin = H.to_lin(sk[0] / 255); gy = lin.mean(-1, keepdims=True); lin = (gy + (lin - gy) * .42) * np.array([1.02, 1.0, .90]) * (1 - .72 * cr); sk[0] = H.to_srgb(lin) * 255; gx, gz = np.gradient(cr[..., 0]); sk[1][..., 0] += gz * 150; sk[1][..., 1] -= gx * 150; sk[2][..., 1] = np.clip(sk[2][..., 1] * .62 + 90 * cr[..., 0], 40, 255)      # old glazed china
        for a, i in zip(maps, sk): a[:, :1024] = np.clip(i, 0, 255).astype(np.uint8)
        te = H.teeth_maps(512, age=70, dirt=.75)
        for a, i in zip(maps, te): a[512:, 1024:1536] = i
    # ---- head, twice where the leaves are
    cy = J["eyeL"][1]; ez = J["eyeL"][2] + LIFT; hb = hd.pick("body"); teeth = hd.pick("teeth"); lf = lift(hb); P_ = []
    skin = H.decimate(hb, 9000); V = up(H.posed(skin, None, base), skin.W); V[:, 2] += lift(skin); front = V[:, 1] > cy - .070; gaunt = np.exp(-((np.abs(V[:, 0]) - .050) / .020) ** 2 - ((V[:, 2] - ez + .050) / .026) ** 2) * front; V[:, 1] -= .010 * gaunt; V[:, 0] -= np.sign(V[:, 0]) * .007 * gaunt      # hollow cheeks
    so = np.exp(-((np.abs(V[:, 0]) - .034) / .021) ** 2 - ((V[:, 2] - ez) / .024) ** 2) * front; V[:, 1] = np.where(so > .05, V[:, 1] - .010 * so, V[:, 1]); N = H.normals(V, skin.F, skin.weld)
    def add(V, F, N, U, W, sid): P_.append(dict(V=V, F=F, N=N, U=U, W=W, S=np.full(len(V), float(sid)[()] if hasattr(sid, "__getitem__") else float(sid))))
    cell = lambda u, k: GU.cell(u, k); W = wide(skin.W); add(V, skin.F, N, cell(skin.UV, "head"), W, 0)
    zf = V[skin.F][..., 2] - ez; xf = V[skin.F][..., 0]; bc = np.random.default_rng(1).dirichlet([1, 1, 1], 40); T_ = V[skin.F]; pt = np.einsum("bk,tkd->tbd", bc, T_).reshape(-1, 3); pt = pt[pt[:, 1] > cy - .065]; ix = lambda q: tuple(np.clip(((q[..., [0, 2]] - [0, ez]) / .0015 + 100).astype(int), 0, 199).T); zb_ = np.zeros((200, 200)); np.maximum.at(zb_, ix(pt), pt[:, 1]); zc = T_.mean(1)[:, 2] - ez; dp = zb_[ix(T_.mean(1))] - T_.mean(1)[:, 1]
    ok = ~((dp > np.where(zc < -.057, .0045, .016)) & (zc > -.120) & (zc < -.018)) & (np.abs(xf).min(1) < DOOR["a"] + .002) & (zf.max(1) > DOOR["z0"] - .002) & (zf.min(1) < DOOR["z1"] + DOOR["arc"]) & (V[skin.F][..., 1].min(1) > cy - .060) & (N[skin.F][..., 1].mean(1) > -.35)
    for s, b in ((-1, "faceL"), (1, "faceR")): F = skin.F[ok & ((xf * s).max(1) > 0)]; u, i = np.unique(F, return_inverse=True); add(V[u], i.reshape(-1, 3), N[u], cell(skin.UV[u], "head"), one(len(u), b), s)
    # hair, combed back
    m, hv, hu = GU.hair_cap(hd, base); m.V = hv; m.UV = hu; m.expr = {}; m = H.decimate(m, 3000, keep=lambda q: np.zeros(len(q.V))); q = up(m.V, one(len(m.V), "head")[:, :EB]); q[:, 2] += LIFT; hn = H.normals(q, m.F, m.weld);
    if tex:
        for a, i in zip(maps, GU.hair_maps(512)): a[512:, 1536:] = i
    add(q, m.F, hn, cell(m.UV, "hair"), one(len(q), "head"), 0); hx_ = q[m.F][..., 0]; hz = q[m.F][..., 2] - ez; hk = (np.abs(hx_).min(1) < DOOR["a"] + .002) & (hz.min(1) < DOOR["z1"] + DOOR["arc"]) & (q[m.F][..., 1].min(1) > cy - .062)
    for s, b in ((-1, "faceL"), (1, "faceR")): F = m.F[hk & ((hx_ * s).max(1) > 0)]; u, i = np.unique(F, return_inverse=True); add(q[u], i.reshape(-1, 3), hn[u], cell(m.UV[u], "hair"), one(len(u), b), s)
    # hands: longer, and the last joint of every finger is a key
    ks, kw = [], []
    for s in "LR":
        w0, ax = J["hand" + s], J["mid" + s + "2"] - J["hand" + s]; L0 = mm(J["mid" + s + "1"] - w0); ax = ax / mm(ax); grow = lambda p: p + (np.maximum((p - w0) @ ax - L0 * .55, 0) * .55)[..., None] * ax; q = H.own_uv(H.part(h, "hand" + s))
        if s == "L" and tex:
            for a, i in zip(maps, H.skin(q, 512, tone=.20, extra=dict(pale=.95, veins=.8))): a[:512, 1024:1536] = i
        q = H.decimate(q, 2600) if q.tris > 2700 else q; q.V = q.V * BIG; qv = grow(q.V)
        for n_ in ("thumb", "index", "mid", "ring", "pinky"):
            for i in "123": J[f"{n_}{s}{i}"] = grow(J[f"{n_}{s}{i}"][None])[0]
            a, b = J[f"{n_}{s}2"], J[f"{n_}{s}3"]; d = (b - a) / mm(b - a); on = q.W[:, H.BI[f"{n_}{s}3"]] > .5; tip = ((qv[on] - b) @ d).max(); e = (qv - b) @ d; far = on & (e > tip * .25); r_ = np.abs((qv - b) - e[:, None] * d); qv = np.where(far[:, None], b + e[:, None] * d * .8 + ((qv - b) - e[:, None] * d) * np.interp(e, [tip * .25, tip], [1, .50])[:, None], qv)          # thinner to the tip
            k = align(key(.092 if n_ != "thumb" else .070, .0045, .017, 3, seed=hash(n_) % 7), b + d * tip * .52, d, .6 if s == "L" else -.6); ks.append(k); kw.append((b + d * tip, f"{n_}{s}3"))
        add(qv, q.F, H.normals(qv, q.F, q.weld), cell(q.UV, "hand"), wide(q.W), 0)
    if tex: [Image.fromarray(a).save(f"{TEX}/owner_{q}.png") for a, q in zip(maps, "anr")]
    n0 = np.cumsum([0] + [len(p["V"]) for p in P_]); cat = lambda k: np.concatenate([p[k] for p in P_]); W = H.max4(cat("W")); o = np.argsort(-W, 1, "stable")[:, :4]; w = np.take_along_axis(W, o, 1); w /= w.sum(1, keepdims=True); w8 = np.floor(w * 255 + .5).astype(int); w8[:, 0] += 255 - w8.sum(1); o = np.where(w8 > 0, o, 0); U = cat("U")
    prims.append(dict(node="body", mat="owner", idx=np.concatenate([p["F"] + k for p, k in zip(P_, n0)]), attr=dict(POSITION=H._y(cat("V")), NORMAL=H._y(cat("N")), TEXCOORD_0=np.stack([U[:, 0], 1 - U[:, 1]], -1), JOINTS_0=o.astype(np.uint8), WEIGHTS_0=w8.astype(np.uint8), _SID=cat("S").astype(np.float32))))
    ct = cKDTree(np.array([t for t, _ in kw]))
    def wkey(p): k = ct.query(p)[1]; W = np.zeros((len(p), NB)); W[np.arange(len(p)), [BI[kw[i][1]] for i in k]] = 1; return W
    prims += geo_prims(merge(ks), wkey)
    # ---- the door in the face. Points on the skin: from the front onto the mesh
    ft = V[:, 1] > cy - .065; xz = cKDTree(V[ft][:, [0, 2]] - [0, ez]); yv = V[ft][:, 1]
    def on(p, e=0.):
        d, i = xz.query(p, 14); y = yv[i]; w = np.exp(-(d / .0042) ** 2) * (y > y.max(1, keepdims=True) - .020) + 1e-9; return np.c_[p[:, 0], (y * w).sum(1) / w.sum(1) + e, p[:, 1] + ez]
    rim = on(door()); fr, L_, R_ = [], [], []; fr.append(tube(np.r_[rim, rim[:1]], .0017, 7, "brass", caps=False))
    for s, dst in ((-1, L_), (1, R_)):
        q = door(.0022); q = q[q[:, 0] * s > .0005]; sm = np.linspace(DOOR["z1"] + DOOR["arc"] - .0025, DOOR["z0"] + .0022, 46); se = np.c_[0 * sm + s * .0010, sm]; dst.append(tube(on(se, .0004), .0009, 6, "brass", caps=False)); q = q[np.argsort(np.arctan2(q[:, 1], q[:, 0] * s))]; dst.append(tube(on(q, -.0008), .0011, 6, "brass", caps=False))
        for z in (-.066, .044): p = on(np.array([[s * (DOOR["a"] + .0003), z]]))[0]; fr.append(lathe([[0, -.0085], [.0014, -.0080], [.0024, -.0070], [.0024, .0070], [.0014, .0080], [0, .0085]], 10, "brass").mv(*(p + [s * .0006, .0010, 0]))); dst.append(tube(on(np.array([[s * (DOOR["a"] - .002), z], [s * (DOOR["a"] - .011), z], [s * (DOOR["a"] - .019), z]]), .0009), .0016, 7, "brass"))
        e = J["eyeL" if s < 0 else "eyeR"] + [0, 0, LIFT]; q = np.array([e[0], e[2] - ez]); pl = escutcheon(); y0 = cy + .0175; V_ = np.asarray(pl.V) * 1.12; dst.append(Geo(np.c_[e[0] - V_[:, 0], y0 + V_[:, 2], e[2] + V_[:, 1]], pl.F, pl.UV, "brass", 30))
        dst.append(quad([e[0] + .0105, y0 - .0035, e[2] - .0165], [e[0] - .0105, y0 - .0035, e[2] - .0165], [e[0] - .0105, y0 - .0035, e[2] + .0145], [e[0] + .0105, y0 - .0035, e[2] + .0145], "own_eye", 1, 1))
        # inside of the leaf: dark red leather, buttoned
        gx, gz = np.meshgrid(np.linspace(.0012, DOOR["a"] - .0015, 13) * s, np.linspace(DOOR["z0"] + .0015, DOOR["z1"] + DOOR["arc"], 26), indexing="ij"); lim = DOOR["z1"] + (DOOR["arc"] - .002) * np.sqrt(np.clip(1 - (gx / DOOR["a"]) ** 2, 0, 1)); gz = np.minimum(gz, lim); Q = on(np.c_[gx.ravel(), gz.ravel()], -.0052).reshape(13, 26, 3); g = Geo(Q, grid_faces(13, 26), np.stack([gx, gz], -1) / .12, "own_in", 80); g = GU.fix(g, lambda m: m + [0, .05, 0]); dst.append(g)
    # the way in: walls of the opening, and the plane on which the corridor is drawn
    o = door(-.0006); a = on(o, -.0010); yb = cy - .047; b = np.c_[o[:, 0] * .97, 0 * o[:, 0] + yb, o[:, 1] * .97 + ez]; Q = np.stack([a, (a + b) / 2, b]); Q = np.concatenate([Q, Q[:, :1]], 1); c = np.array([0, cy - .005, ez + .01]); fr.append(GU.fix(Geo(Q, grid_faces(3, len(o) + 1), np.stack([np.repeat(np.linspace(0, 3, len(o) + 1)[None], 3, 0), np.repeat(np.linspace(0, .3, 3)[:, None], len(o) + 1, 1)], -1), "own_in", 60), lambda m: c * [1, 0, 1] + m * [0, 1, 0]).flip())
    import mapbox_earcut as ec
    p2 = o * .97; f = np.asarray(ec.triangulate_float64(p2.astype(np.float64), np.array([len(p2)], np.uint32))).reshape(-1, 3); g = Geo(np.c_[p2[:, 0], 0 * p2[:, 0] + yb + .0004, p2[:, 1] + ez], f, p2 / .12 + .5, "own_hall", 30); fr.append(GU.fix(g, lambda m: m - [0, 1, 0]))
    # teeth: keys on the frame, above and below, just behind the leaves
    r = np.random.default_rng(6)
    for i, t in enumerate(np.linspace(2.55, .59, 9)): p = np.array([(DOOR["a"] - .004) * np.cos(t), DOOR["z1"] + (DOOR["arc"] - .004) * np.sin(t)]); q = on(p[None], -.013)[0]; fr.append(align(key(r.uniform(.036, .050) * (1 - .22 * abs(np.cos(t))), .0019, .0082, 3, seed=i), q, [-.25 * np.cos(t), -.10 + .05 * r.uniform(-1, 1), -1], np.pi / 2 * (1 if i % 2 else -1) + r.uniform(-.3, .3)))
    for i, x in enumerate(np.linspace(-.046, .046, 8)): q = on(np.array([[x, DOOR["z0"] + .002]]), -.014)[0]; fr.append(align(key(r.uniform(.026, .036), .0017, .0074, 2, seed=20 + i), q, [-.6 * x / .046 * .2, -.05, 1], np.pi / 2 * (1 if i % 2 else -1) + r.uniform(-.3, .3)))
    for gs, b in ((fr, "head"), (L_, "faceL"), (R_, "faceR")): prims += geo_prims(merge(gs), lambda p, b=b: one(len(p), b))
    n_suit = len(gc)
    # a silk cravat wound three times round the long neck, its fall held by a small key, and the collar of the coat turned up behind it
    f = np.linspace(0, 2 * np.pi, 61); nb = J["neck"]; nx, ny, nz = nb[0], nb[1] + .020, nb[2]; nv = V[(V[:, 2] > nz + .035) & (V[:, 2] < nz + .075) & (np.abs(V[:, 0]) < .075) & (np.abs(V[:, 1] - ny) < .09)]; r0 = max(.5 * np.ptp(nv[:, 0]), .052) + .004; print("neck radius", round(r0, 3), len(nv))
    zz = np.linspace(-.030, .078, 25); prof_ = r0 + .010 + .0075 * np.abs(np.sin((zz + .030) / .108 * np.pi * 3)) + .030 * np.clip(-zz / .03, 0, 1) - .006 * np.clip((zz - .066) / .012, 0, 1) ** 2; Zf, Ff = np.meshgrid(zz, f, indexing="ij"); rr = prof_[:, None] + .0022 * np.sin(Ff * 3 + Zf * 190) + .0016 * np.sin(Ff * 5 - Zf * 260 + 1)
    cv = np.stack([nx + rr * np.sin(Ff), ny + rr * 1.12 * np.cos(Ff) - .10 * np.clip(Zf, 0, 1) * 0, nz + Zf + .010 * np.cos(Ff) * -1], -1); gc.append(GU.fix(Geo(cv, grid_faces(25, 61), np.stack([Ff * .08, Zf], -1) / .4, "cravat", 70), lambda m: np.stack([0 * m[:, 0] + nx, 0 * m[:, 0] + ny, m[:, 2]], -1)))
    t_, u_ = np.meshgrid(np.linspace(0, 1, 26), np.linspace(-1, 1, 25), indexing="ij"); wd = np.interp(t_, [0, .10, .35, .8, 1], [.018, .030, .056, .060, .052]); bs = np.array([nx, ny + (r0 + .012) * 1.12, nz + .038]); dz = -.255 * t_; bd_y = np.interp(t_, [0, .2, .5, 1], [0, .030, .046, .040]); bulge = .026 * np.sin(np.clip(t_ * 1.15, 0, 1) * np.pi) ** .7 * (1 - u_ ** 2)
    fd = .0050 * np.sin(u_ * 9 + 1.5 * np.sin(t_ * 5)) * np.clip(t_ * 4, 0, 1); gc.append(GU.fix(Geo(np.stack([bs[0] + u_ * wd, bs[1] + bd_y + bulge + fd, bs[2] + dz - .010 * u_ ** 2], -1), grid_faces(26, 25), np.stack([u_ * wd, dz], -1) / .4, "cravat", 70), lambda m: m - [0, 1, 0]))
    kn = lathe([[0, -.021], [.016, -.017], [.025, 0], [.016, .017], [0, .021]], 18, "cravat"); kn.V = kn.V * [1.15, .8, 1]; gc.append(kn.mv(bs[0], bs[1] + .012, bs[2] - .008)); gc.append(align(merge([key(.060, .0030, .012, 2, "brass", 3), ring(.008).mv(0, 0, -.014)]), bs + [-.030, .064, -.062], [1, .05, -.18], 1.2))
    g = gc[-1]; g.M[:] = "brass"; fc = np.linspace(.62, 2 * np.pi - .62, 52); d2 = np.stack([np.sin(fc), np.cos(fc), 0 * fc], 1); bk = .5 - .5 * np.cos(fc); bt = cKDTree(bd.V[:, :2] * BIG); up_ = bd.V[:, 2] * BIG
    def sh(p): i = bt.query_ball_point(p[:, :2], .022); return np.array([up_[k].max() if len(k) else nz for k in i])
    c0 = np.array([nx, ny, 0]); rows = []
    for rad, dz_, lift_ in ((r0 + .066, .046, 0), (r0 + .050, .056, 0), (r0 + .034, None, .030), (r0 + .036, None, .060), (r0 + .046, None, .100), (r0 + .042, None, .101), (r0 + .030, None, .060), (r0 + .026, None, .010)): p = c0 + d2 * [rad, rad * 1.10, 0]; z = np.clip(sh(p) + dz_, nz - .018, nz + .026) if dz_ is not None else nz + lift_ * (.45 + .55 * bk); p[:, 2] = z; rows.append(p)
    C = np.stack(rows, 1); gc.append(GU.fix(Geo(C, grid_faces(52, len(rows)), np.stack([np.repeat((fc * .12)[:, None], len(rows), 1), np.repeat(np.linspace(0, .2, len(rows))[None], 52, 0)], -1) / .8, "suit", 60), lambda m: np.stack([nx + (m[:, 0] - nx) * .62, ny + (m[:, 1] - ny) * .62, m[:, 2] * 0 + nz + .02], -1)))
    for g in gc[:n_suit]: c = g.V[g.F].mean(1); g_ = (c[:, 2] > nz - (.045 if g.M[0] == "linen" else .012)) & (np.hypot(c[:, 0] - nx, c[:, 1] - ny) < (.135 if g.M[0] == "linen" else r0 + .045)) & ((c[:, 1] > ny - .01) | (g.M[0] == "linen")); g.F = g.F[~g_]; g.M = g.M[~g_]           # the old neckline goes, the cravat and the high collar take its place
    # the ring of keys at his belt
    def wb(p): d_, k = tr.query(p / BIG, 6); w = 1 / (d_ + .004) ** 2; return wide((bd.W[k] * w[..., None]).sum(1) / w.sum(1)[:, None])
    prims += geo_prims(merge(gc), wb); hx = J["hips"]; k0 = np.array([.215, hx[1] + .030, J["thighL"][2] + .02]); kr = [tube(np.stack([k0[0] + 0 * (t := np.linspace(0, 2 * np.pi, 25)), k0[1] + .034 * np.sin(t), k0[2] + .034 * np.cos(t)], 1), .0022, 7, "iron", caps=False)]
    for i, a in enumerate(np.linspace(-.9, .9, 7)): kr.append(align(merge([key(.075 + .012 * (i % 3), .0026, .012, 3, seed=40 + i), ring(.009).mv(0, 0, -.016)]), k0 + [.004 * (i % 2), .034 * np.sin(a) * 1.0, -.034 * np.cos(a) - .012], [.05 * (i % 2), .35 * np.sin(a), -1], np.pi / 2 + .3 * i))
    prims += geo_prims(merge(kr), lambda p: one(len(p), "thighR") * .5 + one(len(p), "hips") * .5)
    for b in ("head", "jaw", "eyeL", "eyeR"): J[b] = J[b] + [0, 0, LIFT]
    merged = {}
    for p in prims:
        if p["mat"] in merged and set(p["attr"]) == set(merged[p["mat"]]["attr"]): q = merged[p["mat"]]; q["idx"] = np.r_[q["idx"], p["idx"] + len(q["attr"]["POSITION"])]; q["attr"] = {k: np.concatenate([q["attr"][k], p["attr"][k]]) for k in q["attr"]}
        else: merged[p["mat"]] = p
    extra = [("faceL", "head", on(np.array([[-DOOR["a"], 0]]))[0]), ("faceR", "head", on(np.array([[DOOR["a"], 0]]))[0])]
    os.makedirs(out, exist_ok=True); RM.write_glb(f"{out}/owner.glb", list(merged.values()), dict(name="owner", joints={**{b: [round(float(q), 5) for q in J[b]] for b in H.BONES}, **{n: [round(float(q), 5) for q in p] for n, _, p in extra}}, eyes=round(float(ez), 5), eyex=round(float(J["eyeR"][0]), 5), plane=round(float(yb), 5), door=DOOR, height=round(float(V[:, 2].max()), 3), cut=round(float(cy - .060), 5)), skins=H.skeleton(J, extra))
    print({k: len(v["idx"]) for k, v in merged.items()}, "total", sum(len(v["idx"]) for v in merged.values()))


if __name__ == "__main__": main()
