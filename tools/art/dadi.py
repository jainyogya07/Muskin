"""python tools/art/dadi.py OUTDIR [tex] [nocloth]   Dadi: she has knitted for so long that her arms grew. White cotton sari over her head, a hunched back, nothing in her eyes but wool -> dadi.glb (skinned)
The sari is cloth that really fell on her (drape.py), in the pose oOver of the game, and then taken back to the rest pose."""
import sys, os, json, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human as H, room as RM, guest as G, drape as D
from kit import *
from framehead import geo_prims, wide, TEX
from scipy.spatial import cKDTree
from scipy import ndimage as nd, sparse as sp
from PIL import Image
mm = np.linalg.norm; HERE = os.path.dirname(os.path.abspath(__file__)); FI = ("thumb", "index", "mid", "ring", "pinky")
# sheet 2048 x 1024: bust | arm | feet, teeth, hair
CELLS = dict(bust=(0, 0, .5, 1), arm=(.5, 0, .25, 1), foot=(.75, 0, .25, .25), teeth=(.75, .25, .25, .25), hair=(.75, .5, .25, .5))
def cell(uv, k, pad=.004): x, y, w, h = CELLS[k]; u = np.clip(uv, 0, 1) * (1 - 2 * pad) + pad; return np.stack([x + u[:, 0] * w, 1 - (y + (1 - u[:, 1]) * h)], 1)


def stretch(h, S, top=(.98, .99, 1.05)):
    """longer bones, not bigger ones: S {bone: (along, across)}. Joints, skin and faces follow"""
    kid = dict(spine1="spine2", spine2="chest", chest="neck", neck="head", **{a + s: b + s for s in "LR" for a, b in (("arm", "fore"), ("fore", "hand"), ("hand", "mid"), ("thigh", "shin"), ("shin", "foot"))}); J, J2, A = h.J, {}, {}
    for b in H.BONES:
        p = H.PARENT[b]; J2[b] = J[b].copy() if p is None else J2[p] + A[p] @ (J[b] - J[p]); f = b[:-2] if b[:-2] in FI else None; k = f"{b[:-1]}{int(b[-1]) + 1}" if f and b[-1] != "3" else kid.get(b); k = k + "1" if k in ("midL", "midR") else k; a = J[k] - J[b] if k else J[b] - J[p] if f else None; key = "thu" if f == "thumb" else "fin" + b[-1] if f else b.rstrip("LR"); al, ac = S.get(key, (1, 1))
        if a is None: A[b] = np.eye(3)
        else: a = a / mm(a); A[b] = np.eye(3) * ac + (al - ac) * np.outer(a, a)
    A["head"] = np.diag(top); A["jaw"] = A["head"]; J2["jaw"] = J2["head"] + A["head"] @ (J["jaw"] - J["head"])
    for e in ("eyeL", "eyeR"): A[e] = A["head"]; J2[e] = J2["head"] + A["head"] @ (J[e] - J["head"])
    M = np.stack([A[b] for b in H.BONES]); o = np.stack([J[b] for b in H.BONES]); n = np.stack([J2[b] for b in H.BONES]); W = h.W / h.W.sum(1, keepdims=True); L = np.einsum("vb,bij->vij", W, M); T = W @ n - np.einsum("vb,bij,bj->vi", W, M, o); h.V = np.einsum("vij,vj->vi", L, h.V) + T; h.expr = {k: np.einsum("vij,vj->vi", L, d) for k, d in h.expr.items()}
    z = h.V[:, 2].min(); h.V[:, 2] -= z; h.J = {b: v - [0, 0, z] if b != "root" else v * 0 for b, v in J2.items()}; return h


def eyes_out(m):
    """no eyes: the lids sank in and stay open"""
    C = H._cj(); inn = m.A[:, 5] > .5; V = m.V
    for s, q in ((1, "eyeL"), (-1, "eyeR")):
        d = (m.B - C[q]) * 1e3; x, y, z = d[:, 0] * -s, d[:, 1], d[:, 2]; r = np.hypot(x, z * 1.25); on = (y > -24) & (np.abs(x) < 34) & (np.abs(z) < 34); e = np.sqrt((x / 14.5) ** 2 + (z / 5.5) ** 2); wide_ = (1 - H.smooth(e, 1.0, 3.4)) * on * ~inn
        V[:, 2] += (np.where(z > 0, 6.6, -6.8) * np.clip(np.abs(z) / 2.2, 0, 1) * wide_ + inn * on * np.where(z > 0, 3.4, -4.0) * np.clip(np.abs(z) / 3, 0, 1)) * 1e-3; V[:, 1] -= (7.0 * np.exp(-(r / 19) ** 2) * on * ~inn + 8.0 * np.exp(-(e / 1.55) ** 4) * on * ~inn + inn * on * 17) * 1e-3
    return m


def paint(maps, m, S):
    """two black holes with a torn, sore edge, brown stains where the wool has run for years, a pale mouth"""
    R = H._raster(m, S); f, b = R["f"], R["b"]; b3 = np.c_[1 - b.sum(1), b]; at = lambda q: np.einsum("nk,nk...->n...", b3, q[m.F[f]]); B = at(m.B); C = H._cj(); k, st, rim = (np.zeros(len(f)) for _ in range(3)); inn, mouth = at(m.A[:, 5]), at(m.A[:, 4]); r = np.random.default_rng(6); n = lambda s_, q: H.noise3(B * 1e3, s_, q)
    for s, q in ((1, "eyeL"), (-1, "eyeR")):
        d = (B - C[q]) * 1e3; x, z = d[:, 0] * -s, d[:, 2]; fr = d[:, 1] > -22; e = np.sqrt((x / 19.5) ** 2 + ((z - .5) / 13) ** 2) + .09 * n(5, 3) + .05 * n(1.6, 4); k = np.maximum(k, H.smooth(-e, -1.10, -.93) * fr); rim = np.maximum(rim, np.exp(-((e - 1.12) / .17) ** 2) * fr); k = np.maximum(k, .52 * np.exp(-(np.hypot(x, z * 1.05) / 27) ** 2) * fr)
        for x0, ln, w, am in ((-7, 34, 1.6, .55), (-2.5, 66, 1.1, .85), (1.5, 25, 2.4, .4), (5, 88 if s > 0 else 52, 1.3, .8), (9.5, 30, .9, .6)): xx = x - x0 - 1.6 * np.sin(z * .07 + x0 + s) - .8 * n(9, 6); st = np.maximum(st, np.exp(-(xx / (w * (1 + .02 * np.clip(-z - 10, 0, 60)))) ** 2) * H.smooth(-z, 8, 13) * H.smooth(z, -ln - 16, -ln * .5) * fr * am * (.75 + .5 * n(4, 7)))
    k = np.maximum(k, inn); full = lambda q: q[R["near"]].reshape(S, S, *q.shape[1:]).astype(np.float32); k, st, rim, mo = full(k)[..., None], nd.gaussian_filter(full(st), .6)[..., None], full(rim)[..., None], full(mouth)[..., None]; B2 = full(B); a = H.to_lin(maps[0] / 255.); lum = a.mean(-1, keepdims=True); lip = (H.smooth(a[..., :1] / (a[..., 1:2] + 1e-4), 2.0, 3.0) * (mm(B2 - (C["eyeL"] + C["eyeR"]) / 2 - [0, .01, -.066], axis=-1) < .034)[..., None]) * (1 - mo); a = a * (1 - .75 * lip) + lum * [1.02, .70, .60] * .75 * lip * .8; a *= 1 - mo * [.90, .965, .965]
    a = a * (1 - .62 * rim) + np.array([.115, .030, .022]) * .62 * rim; a = a * (1 - .78 * st) + np.array([.055, .013, .009]) * .78 * st; a = a * (1 - k) + np.array([.0016, .0006, .0006]) * k; maps[0][:] = (H.to_srgb(a) * 255 + .5).astype(np.uint8); g = maps[2].astype(np.float32); g[..., 1] = g[..., 1] * (1 - rim[..., 0] * .4) * (1 - k[..., 0]) + 245 * k[..., 0]; maps[2][:] = np.clip(g, 0, 255).astype(np.uint8)


def sockets(J):
    out = []
    for q in ("eyeL", "eyeR"):
        t, f = np.meshgrid(np.linspace(0, np.radians(118), 9), np.linspace(0, 2 * np.pi, 19), indexing="ij"); V = J[q] + np.array([0, -.0135, -.001]) + np.stack([.0205 * np.sin(t) * np.cos(f), -.0185 * np.cos(t), .0165 * np.sin(t) * np.sin(f)], -1); g = Geo(V, grid_faces(9, 19), np.stack([f / 6.28, t], -1), "socket", 180); n = np.cross(g.V[g.F][:, 1] - g.V[g.F][:, 0], g.V[g.F][:, 2] - g.V[g.F][:, 0]); out.append(g if (n * (g.V[g.F].mean(1) - J[q])).sum() < 0 else g.flip())
    return merge(out)


def wool(J, V):
    """red wool fills the holes and hangs out, over the cheeks"""
    r = np.random.default_rng(21); out = []; fr = V[(V[:, 1] > J["eyeL"][1] - .045) & (V[:, 2] < J["eyeL"][2] - .012)]; t = cKDTree(fr[:, [0, 2]]); skin = lambda x, z: fr[t.query([x, z], 9)[1], 1].max()
    for s, q in ((1, "eyeL"), (-1, "eyeR")):
        c = J[q] + np.array([0, -.004, -.0015]); d = r.normal(size=(26, 3)); d[:, 1] = -np.abs(d[:, 1]) * .5; d /= mm(d, axis=1)[:, None]; P = c + d * [.0150, .010, .0102] * r.uniform(.5, 1, (26, 1)); out.append(tube(catmull(P, 5), .00092, 5, "wool"))
        for x0, L, bend in ((-.0085, .034, .004), (-.001, .098, -.005), (.0035, .055, .006)) if s > 0 else ((-.004, .052, -.007), (.0065, .112, .003)):
            e = c + [x0 * .6, -.001, r.uniform(-.004, .003)]; z0 = J[q][2] - .0155; g = [e, [c[0] + x0, c[1] + .010, z0 + .004]]
            for k in np.linspace(.04, 1, 13): x = c[0] + x0 * (1 + .2 * k) + bend * np.sin(k * 3.4 + x0 * 700) * k; z = z0 - L * k; g.append([x, skin(x, z) + .0012, z])
            g = np.array(g); g[2:, 1] = nd.gaussian_filter1d(g[2:, 1], .8, mode="nearest"); out.append(tube(catmull(g, 2), .00092, 5, "wool"))
    return merge(out)


def roots(V, F, m, J, n=520):
    """single hairs over the hairline, so that it is no edge"""
    r = np.random.default_rng(17); N = H.normals(V, F, m.weld); t = cKDTree(V); u, w = H.face_uw(m.B); lo = np.flatnonzero((w - H.hairline(np.abs(u), "short", 72, 0) < 13) & (np.abs(u) < 88)); g = []
    for i in lo[r.integers(len(lo), size=n)]:
        p = V[i] + r.normal(0, .0015, 3); o = N[i]; L = r.uniform(.022, .060); q = []; d = np.array([np.sign(p[0]) * .22, -1., .30]) + r.normal(0, .085, 3)
        if abs(p[0]) > .05: d += [0, -.2, -.55]
        p = p - (d - o * (d @ o)) / mm(d) * r.uniform(.002, .009)
        for k in range(5): h, j = t.query(p, 4); nn = N[j].mean(0); nn /= mm(nn); c = V[j].mean(0); p = p - nn * ((p - c) @ nn) + nn * (.0003 + .0007 * np.sin(k / 4 * 3.1) + .0003 * r.random()); q.append((p, nn)); dd = d - nn * (d @ nn); p = p + dd / mm(dd) * L / 4
        q, nn = (np.array(a) for a in zip(*q)); sd = np.cross(np.gradient(q, axis=0), nn); sd /= mm(sd, axis=1)[:, None] + 1e-9; wd = np.array([.00022, .00065, .0008, .0006, .0002])[:, None]; uv = np.stack([np.repeat(np.linspace(0, 1, 5)[:, None], 2, 1), np.full((5, 2), r.random())], -1); x = Geo(np.stack([q - sd * wd, q + sd * wd], 1), grid_faces(5, 2), uv, "hairx", 70); fn = np.cross(x.V[x.F[0, 1]] - x.V[x.F[0, 0]], x.V[x.F[0, 2]] - x.V[x.F[0, 0]]); g.append(x if fn @ nn[0] > 0 else x.flip())
    return merge(g)


def cotton():
    """white cotton, washed a thousand times: soft creases, single thick threads, a little yellow"""
    from texlib import normal
    n = 1024; r = np.random.default_rng(31); g = lambda a, b: (lambda q: q / q.std())(nd.gaussian_filter(r.normal(size=(n, n)), (a, b), mode="wrap")); wv = .55 * g(.5, 22) + .55 * g(22, .5) + .35 * r.normal(size=(n, n)); slub = np.clip(g(.8, 60) - 2.1, 0, 2) + np.clip(g(60, .8) - 2.1, 0, 2); rid = lambda a, b: np.exp(-np.abs(g(a, b)) * 5); cr = 1.0 * rid(20, 46) + .8 * rid(52, 17) + .35 * rid(9, 12); yel = H.smooth(g(60, 60) + .3 * g(9, 9), .6, 2.1); C = np.array([.60, .575, .52]) * np.clip(1 + .035 * wv + .10 * slub - .10 * (cr - cr.mean()) + .05 * g(40, 40), .4, 1.35)[..., None] * (1 - yel[..., None] * [.05, .14, .30]); u8 = lambda z: (np.clip(z, 0, 1) * 255 + .5).astype(np.uint8)
    for q, a in zip("anr", (u8(H.to_srgb(C)), u8(normal((cr * .62 + .05 * wv + .3 * slub).astype(np.float32), .30) * .5 + .5), u8(np.stack([np.clip(.93 - .10 * cr, 0, 1), np.clip(.86 + .02 * wv, 0, 1), 0 * wv], -1)))): Image.fromarray(a).save(f"{TEX}/sari_{q}.png")


def wisps(m, V, J, n=64):
    """thin white hair that left the bun"""
    r = np.random.default_rng(12); u, w = H.face_uw(m.B); b = V[(np.abs(w - H.hairline(np.abs(u), "short", 72, 0) - 3) < 5) & (np.abs(u) < 92)]; g = []; c = J["head"] + [0, .01, .07]
    for i in range(n):
        p = b[r.integers(len(b))]; o = p - c; o /= mm(o); side = np.sign(p[0]) if abs(p[0]) > .012 else r.choice([-1, 1]); L = r.uniform(.05, .17); k = np.linspace(0, 1, 7)[:, None]; e = np.array([side * r.uniform(.15, .55), r.uniform(-.1, .30), 0]); q = p + o * .002 + (o * .32 + e * .55) * L * k * (1 - .45 * k) + np.array([0, 0, -1.]) * L * k ** 1.7 * r.uniform(.45, .95) + r.normal(0, .0016, (7, 3)) * k; t = np.gradient(q, axis=0); sd = np.cross(t, o); sd /= mm(sd, axis=1)[:, None] + 1e-9; wd = np.linspace(.00085, .00018, 7)[:, None]; uv = np.stack([np.repeat(k, 2, 1), np.full((7, 2), r.random())], -1); g += [Geo(np.stack([q - sd * wd, q + sd * wd], 1), grid_faces(7, 2), uv, "hairx", 70)]
    g = merge(g); return merge([g, g.copy().flip()])


def pick(m, f): return m.sub(f)
def cyl(V, J, k=.8): c = np.arctan2(V[:, 0], V[:, 1] - J["chest"][1]); return np.stack([c * .14, V[:, 2]], 1) / k


def main():
    out = sys.argv[1]; tex = "tex" in sys.argv; h = H.Human(gender=0, age=88, weight=.12, muscle=.28, height=1.62, seed=int(os.environ.get("SEED", 407)), firm=.12, cup=.3, targets={"cheek/cheek-volume": -.9, "cheek/cheek-bones": .55, "cheek/cheek-inner": -.6, "head/head-fat": -.7, "chin/chin-prognathism": .25, "mouth/mouth-scale-depth": -.35, "neck/neck-scale-horiz": -.45, "nose/nose-hump": .4, "nose/nose-point": -.3, "measure/measure-shoulder-dist": -.35})
    h = stretch(h, dict(neck=(1.34, .90), arm=(1.30, .84), fore=(1.44, .82), hand=(1.18, .92), fin1=(1.55, .86), fin2=(1.55, .84), fin3=(1.35, .82), thu=(1.22, .86), thigh=(1.10, .92), shin=(1.12, .94), spine1=(1.06, .95), spine2=(1.05, .95), chest=(1.03, .93))); J = h.J; base = {"smile": .30, "browUp": .34, "jawOpen": .035, "wide": .5}; print("height", h.V[:, 2].max().round(3), {k: J[k].round(3).tolist() for k in ("hips", "chest", "neck", "head", "armL", "foreL", "handL", "indexL1")})
    fl0 = H._face_layers
    def deep(*a): L = fl0(*a); L["wrinkle"] = np.clip(L["wrinkle"] * 1.75, -2.3, .8); return L
    H._face_layers = deep; prims, P_ = [], []; body = h.pick("body"); maps = [np.zeros((1024, 2048, 3), np.uint8) for _ in range(3)] if tex else None
    def put(k, m):
        x, y, w, q = CELLS[k]
        for a, i in zip(maps, m): a[int(y * 1024):int((y + q) * 1024), int(x * 2048):int((x + w) * 2048)] = np.asarray(Image.fromarray(i).resize((int(w * 2048), int(q * 1024)), Image.LANCZOS))
    arms = [H.BI[b] for b in H.BONES if b[:3] in ("arm", "for", "han", "thu", "ind", "mid", "rin", "pin")]; X = dict(pale=.55, circles=1., veins=.55, dirt=.22, blush=0.)
    # ---- head, neck, the bones of the shoulders
    hd = H.own_uv(H.part(h, "bust"), faces=4.5); skin = eyes_out(hd.pick("body"))
    if tex: q = H.skin(skin, 1024, tone=.46, age=88, brow=.45, hair=(.30, .29, .27), scalp="short", extra=X); paint(q, skin, 1024); put("bust", q); q = H.teeth_maps(512, age=88, dirt=.8); q = [q[0].copy(), *q[1:]]; q[0][:, 384:] = (q[0][:, 384:] * [.45, .30, .30]).astype(np.uint8); put("teeth", q); put("hair", G.hair_maps(col=(.34, .33, .31), old=(.62, .61, .58)))
    def add(m, k, V=None):
        V = H.posed(m, None, base) if V is None else V; q = lambda n: m.expr.get(n, np.zeros_like(V)); return dict(V=V, F=m.F, N=H.normals(V, m.F, m.weld), U=cell(m.UV, k), J=q("jawOpen") * .7, B=q("blinkL") + q("blinkR"), S=q("smile") * .8 + q("wide") * .2, W=wide(m.W))
    P_.append(add(H.decimate(skin, 6200), "bust")); t = hd.pick("teeth", "tongue"); P_.append(add(H.decimate(t, 900) if t.tris > 1000 else t, "teeth"))
    hl = lambda u: H.hairline(np.abs(u), "short", 72, 0) + 5 + 2.5 * np.sin(u * .35); hh = H.part(h, "head"); m, V, U = G.hair_cap(hh, base, hl, 0., .40); wp = wisps(hh.pick("body"), H.posed(hh.pick("body"), None, base), J); rt = roots(V, m.F, m, J); m.V = V; m.UV = U; m.expr = {}; m = H.decimate(m, 2400, keep=lambda q: np.zeros(len(q.V))); P_.append(add(m, "hair", m.V)); [p.__setitem__("B", p["B"] * 0) for p in P_]                      # no lids to close
    # ---- arms
    for s in "LR":
        a, b = J["arm" + s], J["fore" + s]; w = body.W[:, [i for i in arms if H.BONES[i].rstrip("123").endswith(s)]].sum(1); k = (body.V - a) @ (b - a) / mm(b - a) ** 2; Q = np.where(body.Q < 0, body.Q[:, :1], body.Q); far = body.W[:, [i for i in arms if H.BONES[i].rstrip("123").endswith(s) and not H.BONES[i].startswith("arm")]].sum(1) > .5; q = H.own_uv(body.sub((w[Q] > .5).all(1) & ((k[Q] > .30) | far[Q]).all(1)))
        if s == "L" and tex: put("arm", H.skin(q, 1024, tone=.48, age=88, extra=dict(pale=.4, veins=.75, dirt=.35)))
        q = H.decimate(q, 3000); P_.append({**add(q, "arm", q.V)})
    ft = [H.BI[b] for b in ("footL", "footR", "toeL", "toeR")]; Q = np.where(body.Q < 0, body.Q[:, :1], body.Q); q = H.own_uv(body.sub((body.V[Q][..., 2] < .17).all(1)))
    if tex: put("foot", H.skin(q, 512, tone=.5, age=88, extra=dict(pale=.4, dirt=.6)))
    q = H.decimate(q, 1100); P_.append(add(q, "foot", q.V))
    if tex: cotton(); [Image.fromarray(a).save(f"{TEX}/dadi_{q}.png") for a, q in zip(maps, "anr")]
    n0 = np.cumsum([0] + [len(p["V"]) for p in P_]); cat = lambda k: np.concatenate([p[k] for p in P_]); W = H.max4(cat("W")); o = np.argsort(-W, 1, "stable")[:, :4]; w = np.take_along_axis(W, o, 1); w /= w.sum(1, keepdims=True); w8 = np.floor(w * 255 + .5).astype(int); w8[:, 0] += 255 - w8.sum(1); o = np.where(w8 > 0, o, 0); q20 = lambda a: H._y(np.clip(a * 20, -1, 1)); U = cat("U")
    prims.append(dict(node="body", mat="dadi", idx=np.concatenate([p["F"] + k for p, k in zip(P_, n0)]), attr=dict(POSITION=H._y(cat("V")), NORMAL=H._y(cat("N")), TEXCOORD_0=np.stack([U[:, 0], 1 - U[:, 1]], -1), JOINTS_0=o.astype(np.uint8), WEIGHTS_0=w8.astype(np.uint8), _JAW=q20(cat("J")), _BLK=q20(cat("B")), _SML=q20(cat("S")), _FID=np.zeros((len(U), 2)))))
    hold = lambda b: (lambda p: wide(np.eye(len(H.BONES))[np.full(len(p), H.BI[b])])); wp = merge([wp, rt]); wp.UV = cell(wp.UV, "hair").astype(np.float32); wp.M = np.array(["dadih"] * len(wp.F)); bun = lathe([[0, -.040], [.026, -.034], [.043, -.014], [.047, .004], [.038, .024], [.018, .036], [0, .038]], 20, "dadih").rot("x", 96).mv(J["head"][0], J["head"][1] - .128, J["head"][2] + .062); bun.UV = cell(np.stack([bun.UV[:, 0] % 1, bun.UV[:, 1] % 1], 1), "hair").astype(np.float32); prims += geo_prims(merge([wp, bun]), hold("head")) + geo_prims(sockets(J), hold("head")) + geo_prims(wool(J, H.posed(skin, None, base)), hold("head"))
    cloth, hidden = ([], lambda V, N, m=0: np.zeros(len(V), bool)) if "nocloth" in sys.argv else sari(h, J, body, bun)
    for q in prims:
        if q["mat"] == "dadi": V, N = (np.stack([-0. + q["attr"][k][:, 0], -q["attr"][k][:, 2], q["attr"][k][:, 1]], 1) for k in ("POSITION", "NORMAL")); q["idx"] = q["idx"][~hidden(V, N)[q["idx"]].all(1)]
    # ---- blouse: what her body is, a little wider
    Q = np.where(body.Q < 0, body.Q[:, :1], body.Q); wa = body.W[:, arms].sum(1); ka = np.max([(body.V - J["arm" + s]) @ (J["fore" + s] - J["arm" + s]) / mm(J["fore" + s] - J["arm" + s]) ** 2 * (body.V[:, 0] * (-1 if s == "L" else 1) > 0) for s in "LR"], 0); nz = body.V[:, 2] - (J["neck"][2] - .020 - .35 * np.clip(body.V[:, 1] - J["neck"][1], 0, .2) + .25 * np.clip(np.abs(body.V[:, 0]) - .05, 0, .1)); ok = (body.V[:, 2] > J["hips"][2] + .02) & (nz < 0) & ((wa < .5) | (ka < .52)); bl = body.sub(ok[Q].all(1)); bl = H.decimate(bl, 3400, keep=lambda q: np.zeros(len(q.V))); N = H.normals(bl.V, bl.F, bl.weld); r = np.random.default_rng(3); BV = bl.V + N * (.0036 + .0014 * np.sin(bl.V[:, 2:3] * 80 + 5 * np.sin(bl.V[:, :1] * 30))); wb = bl.W; tb = cKDTree(BV); gb = Geo(BV, bl.F[~hidden(BV, N)[bl.F].all(1)], cyl(BV, J), "blouse", 70); prims += geo_prims(gb, lambda p: wide(wb[tb.query(p)[1]]))
    prims += cloth; merged = {}
    for p in prims:
        if p["mat"] in merged and set(p["attr"]) == set(merged[p["mat"]]["attr"]): q = merged[p["mat"]]; q["idx"] = np.r_[q["idx"], p["idx"] + len(q["attr"]["POSITION"])]; q["attr"] = {k: np.concatenate([q["attr"][k], p["attr"][k]]) for k in q["attr"]}
        else: merged[p["mat"]] = p
    import framehead as FH; extra = [(n, "head" if n == "frame" else "hips", [0, 0, 1.]) for n in FH.X]
    RM.write_glb(f"{out}/dadi.glb", list(merged.values()), dict(name="dadi", joints={b: [round(float(q), 5) for q in J[b]] for b in H.BONES}, height=float(h.V[:, 2].max()), eye=[round(float(x), 5) for x in (J["eyeL"] + J["eyeR"]) / 2]), skins=H.skeleton(J, extra)); print({k: len(v["idx"]) for k, v in merged.items()}, "total", sum(len(v["idx"]) for v in merged.values()))


def posing(J, pose=os.environ.get("POSE", "oOver")):
    """matrices of a pose of the game for our bones, z up"""
    import framehead as FH, tempfile; sk = H.skeleton(J, [(n, "head" if n == "frame" else "hips", [0, 0, 1.]) for n in FH.X]); d = tempfile.mkdtemp(); json.dump([dict(skel=dict(names=sk["names"], parents=[int(p) for p in sk["parents"]], local=np.asarray(sk["local"]).tolist()), frames=[dict(pose=pose)])], open(d + "/i.json", "w")); subprocess.run(["node", HERE + "/pose.mjs", d + "/i.json", d + "/o.json"], check=True, stdout=subprocess.DEVNULL); o = json.load(open(d + "/o.json"))[0]; k = [o["names"].index(b) for b in H.BONES]; M = np.array(o["frames"][0])[k].reshape(-1, 3, 4); C = np.array([[1., 0, 0], [0, 0, 1], [0, -1, 0]]); return np.concatenate([C.T @ M[:, :, :3] @ C, (M[:, :, 3] @ C)[:, :, None]], 2)


def lbs(M, W, V, inv=False):
    A = np.einsum("vb,bij->vij", W / W.sum(1, keepdims=True), M); return np.linalg.solve(A[:, :, :3], (V - A[:, :, 3])[..., None])[..., 0] if inv else np.einsum("vij,vj->vi", A[:, :, :3], V) + A[:, :, 3]


def sari(h, J, body, bun):
    """three pieces of one cloth: round the hips with folds in front, over the breast to the left shoulder, and over the head"""
    M = posing(J); WB = H.max4(body.W); VB = lbs(M, WB, body.V); one_ = lambda b, n: np.eye(len(H.BONES))[np.full(n, H.BI[b])]; vb = lbs(M, one_("head", len(bun.V)), bun.V.astype(float)); hv = VB[(WB[:, H.BI["head"]] > .6)]; CV, CF = np.r_[VB, vb], np.r_[body.F, bun.F + len(VB)]; fld = D.field(CV, CF); P, E, SK, flat, col = [], [], [], [], []; r = np.random.default_rng(8); print("posed: head top", hv[:, 2].max().round(3), "nose", hv[:, 1].max().round(3), "hands", lbs(M, one_("handR", 1), J["handR"][None])[0].round(3), flush=True)
    # ---- the waist
    zw = J["hips"][2] + .085; tr = cKDTree(body.V); m = np.abs(body.V[:, 2] - zw) < .02; m &= body.W[:, [H.BI[b] for b in H.BONES if b[:3] in ("arm", "for", "han", "thu", "ind", "mid", "rin", "pin")]].sum(1) < .1; c0 = np.array([0, body.V[m][:, 1].mean()]); an = np.arctan2(body.V[m][:, 0], body.V[m][:, 1] - c0[1]); rr = np.hypot(body.V[m][:, 0], body.V[m][:, 1] - c0[1]); o = np.argsort(an); rw = lambda f: np.interp((f + np.pi) % (2 * np.pi) - np.pi, an[o], nd.maximum_filter1d(rr[o], 5), period=2 * np.pi); near = lambda q, k=6: (lambda d, i: (WB[i] * (1 / (d + .01) ** 2)[..., None]).sum(1))(*tr.query(q, k))
    def piece(k, V, F2, nu, nv, du, dv, closeu=False, stretch_=None, **o_):
        k0 = sum(len(p) for p in P); e = np.array(D.grid(nu, nv, du, dv, closeu, k0, **o_)); 
        if stretch_ is not None: i, j = e[:, 0].astype(int) - k0, e[:, 1].astype(int) - k0; dj = (i // nu != j // nu); f = (stretch_[i % nu] + stretch_[j % nu]) / 2; e[:, 2] = np.where(dj & (i % nu == j % nu), e[:, 2] * f, np.where(dj, np.hypot(du, dv * f), e[:, 2]))
        P.append(V.reshape(-1, 3)); E.append(e); SK.append(np.stack([np.full(nu * nv, k), np.tile(np.arange(nu), nv), np.repeat(np.arange(nv), nu)], 1)); flat.append(F2.reshape(-1, 2)); return k0
    # skirt: 2.7 m of cloth on a very thin waist
    nu, nv, C_ = 132, 46, 2.70; f = np.linspace(0, 2 * np.pi, nu, endpoint=False); gz = np.exp(-(((f - .25 + np.pi) % (2 * np.pi) - np.pi) / .55) ** 2); zz = np.where(np.arange(nu) % 4 < 2, 1., -1.) * (.45 + .55 * gz); ring = lambda e, z: np.stack([(rw(f) + e) * np.sin(f), c0[1] + (rw(f) + e) * np.cos(f), np.full(nu, z)], 1); r0 = ring(.012 + .006 * zz, zw); top = lbs(M, near(r0), r0); L = top[:, 2] - .012; j = np.linspace(0, 1, nv)[:, None]; out = top - top.mean(0); out[:, 2] = 0; out /= mm(out, axis=1)[:, None]
    V = top[None] + out[None] * (.19 * j ** .75 + (.028 * gz + .014) * np.sin(np.arange(nu) * 2 * np.pi / 12 + 1.2 * np.sin(f * 3))[None] * j ** .5)[..., None]; V[..., 2] = top[None, :, 2] - L[None] * j; V += r.normal(0, .001, V.shape); dv = L.mean() / (nv - 1); ks = piece(0, V, np.stack(np.broadcast_arrays(np.arange(nu)[None] * C_ / nu, j * L.mean()), -1), nu, nv, C_ / nu, dv, True, L / L.mean(), bend=8e-4); pin = [(np.arange(nu) + ks, top)]
    # over the breast: gathered on the left shoulder
    pu, pv = 23, 44; fb = np.linspace(-.75, 1.25, pu); wb_ = np.stack([(rw(fb) + .024) * np.sin(fb), c0[1] + (rw(fb) + .024) * np.cos(fb), np.full(pu, zw - .02)], 1); b0 = lbs(M, near(wb_), wb_); sh = J["neck"] * [0, 1, 1] + np.stack([np.linspace(-.118, -.062, pu), np.linspace(-.012, .012, pu) + .006 * np.where(np.arange(pu) % 2, 1, -1), np.linspace(-.024, .004, pu)], 1); d_, i_ = tr.query(sh); sh = body.V[i_] + H.normals(body.V, body.F, body.weld)[i_] * .016 + (sh - body.V[i_]) * .5; s0 = lbs(M, near(sh), sh); t = np.linspace(0, 1, pv)[:, None, None]; V = s0[None] * (1 - t) + b0[None] * t + np.array([0, .075, 0]) * np.sin(np.pi * t); lb = mm(s0 - b0, axis=1); kb = piece(1, V, np.stack(np.broadcast_arrays(np.arange(pu)[None] * .022, t[..., 0] * lb.mean()), -1), pu, pv, .022, lb.mean() * 1.03 / (pv - 1), False, lb / lb.mean()); pin += [(np.arange(pu) + kb, s0), (np.arange(pu) + kb + pu * (pv - 1), b0)]
    # over the head
    du = .0180; qu, qv = 91, 66; hb = H.posed(body, None, None); u, w = H.face_uw(body.B); q = np.flatnonzero((np.abs(u) < 4) & (np.abs(w - 71) < 4) & (WB[:, H.BI["head"]] > .5)); hf = VB[q].mean(0) + [0, 0, .012]; ht = CV[(CV[:, 1] < hf[1] + .02) & (np.abs(CV[:, 0]) < .1) & (CV[:, 2] > hf[2] - .2)][:, 2].max() + .035; X, Y = np.meshgrid((np.arange(qu) - qu // 2) * du, -np.arange(qv) * du, indexing="xy"); V = np.stack([X, hf[1] + .004 + Y, ht + .004 * np.sin(X * 14) + .004 * np.sin(Y * 11)], -1); kq = piece(2, V, np.stack([X, Y], -1), qu, qv, du, du); hem = kq + np.arange(qu // 2 - 2, qu // 2 + 3); hp = np.array([hf + [k * du * .97, -.0018 * k * k, -.0022 * k * k] for k in range(-2, 3)]); del hb
    P0 = np.concatenate(P); wt = np.ones(len(P0)); 
    for i, _ in pin: wt[i] = 0
    def pins(t): k = min(1, t / .5); return [(i, p, 1.) for i, p in pin] + [(hem, P0[hem] * (1 - k) + hp * k, .7)]
    X = D.drape(P0, np.concatenate(E), np.concatenate(SK), fld, 4.4, pins, wt, th=.0135, skin=.0115, fric=.7, damp=1.2)
    # ---- what lies under the cloth, two fingers from its edge at least
    import bpy; from mathutils.bvhtree import BVHTree
    TR, ED, k0 = [], [], 0
    for k, (a, b, cu) in enumerate(((nu, nv, True), (pu, pv, False), (qu, qv, False))):
        g = np.arange(a * b).reshape(b, a) + k0; ed = np.r_[g[-2:].ravel()] if k == 0 else np.r_[g[:, 0], g[:, -1]] if k == 1 else np.r_[g[0], g[-1], g[:, 0], g[:, -1]]; ED.append(ed); g = np.c_[g, g[:, :1]] if cu else g; k0 += a * b; TR.append(np.r_[np.stack([g[:-1, :-1], g[:-1, 1:], g[1:, 1:]], -1).reshape(-1, 3), np.stack([g[:-1, :-1], g[1:, 1:], g[1:, :-1]], -1).reshape(-1, 3)])
    bvh = BVHTree.FromPolygons(X.tolist(), np.concatenate(TR).tolist()); te = cKDTree(X[np.concatenate(ED)])
    def hidden(V, N):
        W = near(V.astype(float), 4); W /= W.sum(1, keepdims=True); p = lbs(M, W, V.astype(float)); n = lbs(M, W, (V + N * .01).astype(float)) - p; n /= mm(n, axis=1)[:, None]; out = np.zeros(len(V), bool)
        for i in np.flatnonzero(W[:, H.BI["head"]] < .35): h_ = bvh.ray_cast((p[i] - n[i] * .012).tolist(), n[i].tolist(), .060); out[i] = h_[0] is not None and te.query(h_[0])[0] > .088
        return out
    # ---- back to the rest pose: the weights come from the body under it, evened out along the cloth
    out_, k0 = [], 0; tp = cKDTree(VB); X0 = X.copy()
    for k, (nu_, nv_, cu, bones, it) in enumerate(((nu, nv, True, ("hips", "thighL", "thighR", "shinL", "shinR", "spine1"), 90), (pu, pv, False, ("hips", "spine1", "spine2", "chest", "clavL", "neck"), 30), (qu, qv, False, ("head", "neck", "chest", "spine2", "spine1", "clavL", "clavR"), 26))):
        n = nu_ * nv_; x = X[k0:k0 + n]; e = np.concatenate([a[:, :2].astype(int) for a in E[k:k + 1]]) - k0; e = e[(np.abs(e[:, 0] - e[:, 1]) == 1) | (np.abs(e[:, 0] - e[:, 1]) == nu_)]; A = sp.csr_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)); A = sp.diags(1 / np.asarray(A.sum(1)).ravel()) @ A
        for _ in range(5): x = x + .50 * (A @ x - x); x = x - .52 * (A @ x - x)                                                                        # no paper folds
        d_, i_ = tp.query(x, 10); W = (WB[i_] * (1 / (d_ + .012) ** 2)[..., None]).sum(1); ok = np.zeros(len(H.BONES)); ok[[H.BI[b] for b in bones]] = 1; W = W * ok + 1e-6 * ok; W /= W.sum(1, keepdims=True); e = np.concatenate([a[:, :2].astype(int) for a in E[k:k + 1]]) - k0; A = sp.csr_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)); A = sp.diags(1 / np.asarray(A.sum(1)).ravel()) @ A
        for _ in range(it): W = .5 * W + .5 * (A @ W)
        W = H.max4(W); W /= W.sum(1, keepdims=True); R_ = lbs(M, W, x, True); g = np.arange(n).reshape(nv_, nu_); g = np.c_[g, g[:, :1]] if cu else g; fu = flat[k].reshape(nv_, nu_, 2); fu = np.concatenate([fu, fu[:, :1] + [C_, 0]], 1) if cu else fu; V3 = R_[g]; G_ = Geo(V3, grid_faces(*g.shape), fu / 1.3, "sari", 85); cj, ci = np.meshgrid(np.arange(g.shape[0] - 1), np.arange(g.shape[1] - 1), indexing="ij"); edge = {0: (cj >= nv_ - 3), 1: (ci < 1) | (ci > nu_ - 3), 2: (cj < 2) | (ci < 3) | (ci > nu_ - 5)}[k]; G_.M = np.where(np.tile(edge.ravel(), 2), "sari_b", "sari"); G_.M = G_.M.astype(object); w4 = cKDTree(R_); out_ += geo_prims(G_, lambda p, W=W, w4=w4: wide(W[w4.query(p)[1]])); k0 += n
    return out_, hidden


if __name__ == "__main__": main()
