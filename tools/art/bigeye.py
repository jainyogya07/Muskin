"""python tools/art/bigeye.py OUTDIR [tex]   An eye as big as a window: lids of an old man under cracked powder, lashes, and a wet ball whose pupil is a keyhole -> bigeye.glb
Opening of the lids = 1 m wide, middle of the ball at 0, looks to +y. Nodes lids, ball. Attribute _LID: (angle to closed, way outwards, way sideways, share of the lid) of every place of the lids; src/actors/bigeye.js turns them round the ball."""
import bpy, sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human as H, room as RM, tailor as T
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw
from texlib import normal as nmap

TEX = os.environ.get("TEXDIR", "tex"); st = H.smooth; S0 = 2048; IR = .27; SCL = np.radians(62)               # iris edge in the picture of the ball, angle at its rim
u8 = lambda z: (np.clip(z, 0, 1) * 255 + .5).astype(np.uint8)


def lids():
    """the skin round his left eye, cut out and refined twice; mm from the middle of the ball, x to his left cheek -> mesh, ball radius"""
    h = H.Human(gender=1, age=68, weight=.42, muscle=.3, height=1.78, seed=41); e = H._eye(h, "L"); c, r = e.info["centre"], e.info["r"]; m = h.pick("body"); q = m.Q; cen = np.stack([m.V[np.where(q < 0, q[:, :1], q)][:, k] for k in range(4)]).mean(0) - c; cen *= 1e3
    k = (cen[:, 1] > -9) & (np.abs(cen[:, 0] + 3) < 27) & (cen[:, 2] > -27) & (cen[:, 2] < 25); m = m.sub(k); m = H.subdivide(m, 2); m.V = (m.V - c) * 1e3; m.V[:, 0] *= -1; m.Q = np.where(m.Q[:, 3:] < 0, np.c_[m.Q[:, [2, 1, 0]], m.Q[:, 3]], m.Q[:, ::-1]); m.D = m.expr["blinkL"] * [-1e3, 1e3, 1e3]; return m, r * 1e3, h


def flatten(V, R):
    """nose and brow come forward less, so that the eye can stand close behind a window"""
    y0 = R + 1.5; f = np.maximum(V[..., 1] - y0, 0); V = V.copy(); V[..., 1] -= f * .55; return V


class Field:
    """front view of the lids: a picture of mm places, the opening, distance to its edge"""
    def __init__(s, m, R, S):
        V, F = m.V, m.F; s.S = S; lo, hi = V[:, [0, 2]].min(0) - .3, V[:, [0, 2]].max(0) + .3; w = (hi - lo).max(); mid = (lo + hi) / 2; s.o = mid - w / 2; s.w = w; s.mm = w / S; uv = (V[:, [0, 2]] - s.o) / w; s.uv = uv
        n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); g = n[:, 1] > 0; far = np.linalg.norm(V[F].mean(1), axis=1) > R * .98; f = np.flatnonzero(g & far); f = f[np.argsort(V[F[f]].mean(1)[:, 1])]; im = Image.new("L", (S, S)); d = ImageDraw.Draw(im)
        for t in F[f]: d.polygon([(uv[i, 0] * S, (1 - uv[i, 1]) * S) for i in t], fill=255)
        cover = nd.binary_closing(np.asarray(im) > 127, iterations=2); lab, k = nd.label(~cover); yy, xx = np.mgrid[0:S, 0:S]; mx, my = (0 - s.o[0]) / w * S, (1 - (0 - s.o[1]) / w) * S; near = lab[int(my) - 6:int(my) + 6, int(mx) - 6:int(mx) + 6]; near = near[near > 0]; s.open = lab == (np.bincount(near).argmax() if len(near) else 1); s.out = nd.distance_transform_edt(~s.open) * s.mm; s.ins = nd.distance_transform_edt(s.open) * s.mm
        fi, b, _ = T.raster(F[f], uv, S, S); s.f = f[fi]; s.b = b; s.P = (V[F[s.f]] * b[..., None]).sum(-2); s.X = s.o[0] + (xx + .5) * s.mm; s.Z = s.o[1] + w - (yy + .5) * s.mm

    def edge(s, n=60):
        """upper and lower rim of the opening from corner to corner: x, z, depth"""
        c = np.flatnonzero(s.open.any(0)); x = np.linspace(c[0] + 2, c[-1] - 2, n).astype(int); up = np.array([np.flatnonzero(s.open[:, i])[0] for i in x]); lo = np.array([np.flatnonzero(s.open[:, i])[-1] for i in x]); at = lambda r, d: np.stack([s.X[0, x], s.P[np.clip(r + d, 0, s.S - 1), x][:, 1], s.Z[r, 0]], 1); return at(up, -6), at(lo, 6)


class Shut:
    """the same with closed lids: here the skin lies flat, so this is the picture that is painted. d = way from the line where the lids meet"""
    def __init__(s, m, C, F, seam, S):
        s.S = S; lo, hi = C[:, [0, 2]].min(0) - .3, C[:, [0, 2]].max(0) + .3; w = (hi - lo).max(); mid = (lo + hi) / 2; s.o = mid - w / 2; s.w = w; s.mm = w / S; s.uv = (C[:, [0, 2]] - s.o) / w; F = F[np.argsort(C[F].mean(1)[:, 1])]; fi, b, _ = T.raster(F, s.uv, S, S); s.P = (C[F[fi]] * b[..., None]).sum(-2); yy, xx = np.mgrid[0:S, 0:S]; s.X = s.o[0] + (xx + .5) * s.mm; s.Z = s.o[1] + w - (yy + .5) * s.mm
        s.seam = seam[np.argsort(seam[:, 0])]; s.out = cKDTree(seam[:, [0, 2]]).query(np.stack([s.X.ravel(), s.Z.ravel()], 1), workers=-1)[0]; s.zs = np.interp(s.X.ravel(), s.seam[:, 0], nd.gaussian_filter1d(s.seam[:, 2], 6))


def cells(P, mm, seed, jit=.9):
    """distance to the edges of irregular cells of about mm size, number of the cell, for flat places (n, 2)"""
    r = np.random.default_rng(seed); lo, hi = P.min(0) - 2 * mm, P.max(0) + 2 * mm; g = np.stack(np.meshgrid(np.arange(lo[0], hi[0], mm), np.arange(lo[1], hi[1], mm), indexing="ij"), -1).reshape(-1, 2); g = g + r.uniform(-.5, .5, g.shape) * mm * jit; t = cKDTree(g); d, i = t.query(P, 2, workers=-1); a, b = g[i[:, 0]], g[i[:, 1]]; e = b - a; L = np.linalg.norm(e, axis=1); return np.abs(((P - (a + b) / 2) * e).sum(1) / L), i[:, 0], d[:, 0]


def paint_lids(fd, seed=5):
    S = fd.S; P = fd.P.reshape(-1, 3); X, Z = fd.X.ravel(), fd.Z.ravel(); d = fd.out.ravel(); r = np.random.default_rng(seed); n = lambda mm, k: H.noise3(np.stack([X, 0 * X, Z], 1), mm, k + seed * 13); Q = np.stack([X, Z], 1)
    xl, xr = fd.seam[[0, -1], 0]; zl, zr = fd.seam[[0, -1], 2]; up = Z > fd.zs
    # what the old skin does: folds that follow the opening, crow's feet, crossing lines, pores
    wob = 1.1 * n(9, 1) + .45 * n(3.2, 2); h = np.zeros(S * S, np.float32); wet = np.zeros((S, S), bool); wet[-S // 14:, :S // 14] = True; wet = wet.ravel()                                        # lower left corner: flesh for the inside of the lids
    for k, (d0, dp, w) in enumerate(((2.6, .40, .36), (4.4, .62, .42), (6.3, .95, .55), (8.6, .70, .60), (11.2, .95, .75), (14.2, .55, .7), (17.2, .5, .8))): a = dp * (.55 + .45 * st(n(14, 20 + k), -.6, .7)) * np.where(up, .55, 1.); h -= a * np.exp(-((d + wob * (.7 + .12 * k) - d0) / w) ** 2)
    for sx, x0, z0 in ((1, xr, zr), (-1, xl, zl)):
        dx, dz = (X - x0) * sx, Z - z0; rr = np.hypot(dx, dz); an = np.arctan2(dz, np.maximum(dx, 1e-3)); m = st(rr, 1.5, 6) * st(-rr, -17, -7) * (dx > 0) * st(-np.abs(an), -1.25, -.75)
        for j, a0 in enumerate(np.linspace(-.95, .95, 8) + r.normal(0, .05, 8)): h -= (.8 if sx > 0 else .35) * m * (.6 + .4 * np.sin(j * 2.1)) * np.exp(-((an - a0 + .05 * n(6, 40 + j)) * rr / (.42 + .03 * rr)) ** 2)
    fine = np.clip(1 - np.abs(n(1.5, 5)) * 2.2, 0, 1) + np.clip(1 - np.abs(n(1.1, 6)) * 2.2, 0, 1); h -= .16 * fine * st(d, 1.2, 3.); e1, _, c1_ = cells(Q, .92, 3); h -= .30 * np.exp(-(c1_ / .17) ** 2) * st(d, 4, 9) * (.4 + .6 * st(n(6, 9), -.5, .6)); e2, id2, _ = cells(Q, .62, 4); h += .05 * st(e2, 0, .12)
    # skin: tired, thin, blue veins under it, red towards the rim
    M = .30 + .10 * n(12, 10) + .07 * n(4, 11) + (.62 + .25 * n(5, 18)) * st(-d, -10, -1.5); Hb = .34 + .13 * n(9, 12) + .10 * n(2.4, 13) + (.30 + .20 * n(1.7, 17)) * st(-d, -2.6, -.4) + .20 * st(-d, -13, -3); v = np.clip(1 - np.abs(n(7.5, 14) + .25 * n(2.6, 15)) * 9, 0, 1) * st(d, 2, 5); Hb += .28 * v * (n(18, 16) > -.2); C = H.skin_rgb(M, Hb); C *= 1 - v[:, None] * np.array([.30, .16, .02]) * .8
    # powder: it has dried and burst like old paint; where it fell off the skin shows
    e, idc, _ = cells(Q + np.stack([.55 * n(2.2, 30), .55 * n(2.2, 31)], 1), 5.6, 8); eb, _, _ = cells(Q + np.stack([.3 * n(1.4, 32), .3 * n(1.4, 33)], 1), 2.6, 9); some = st(n(11, 34), -.35, .35); cr = np.exp(-(e / .085) ** 2) * (.45 + .55 * some) + .55 * np.exp(-(eb / .055) ** 2) * some; lost = (np.random.default_rng(6).random(idc.max() + 1)[idc] < .07) & (e > .10); lost = nd.gaussian_filter(lost.reshape(S, S).astype(np.float32), 1.5).ravel(); pw = st(d + .9 * n(1.6, 38), 1.0, 3.4) * (1 - lost) * (.78 + .22 * st(n(1.0, 35), -.9, .4)); PW = np.array([.52, .470, .390]) * (1 + .05 * n(16, 36) + .04 * n(2.0, 37))[:, None]; PW = PW * (1 - .62 * np.clip(-h, 0, 1.2)[:, None] * np.array([.7, .95, 1.1])); C = C * (1 - .86 * pw[:, None]) + PW * .86 * pw[:, None]; C = C * (1 - np.clip(cr * st(d, 1.2, 3), 0, 1)[:, None] * np.array([.80, .88, .90])); h += .16 * pw - .55 * cr * st(d, 2, 4); h += .10 * pw * np.exp(-((e - .22) / .12) ** 2)
    # the wet rim, the roots of the lashes, rheum in the corner
    rim = st(-d, -1.25, -.55); C = C * (1 - rim[:, None]) + np.array([.235, .070, .056]) * (1 + .26 * n(1.6, 41) + .16 * n(.6, 42) - .35 * np.clip(1 - np.abs(n(2.4, 43)) * 7, 0, 1))[:, None] * rim[:, None]; root = np.exp(-((d - 1.35) / .30) ** 2); C *= 1 - .45 * root[:, None] * (.5 + .5 * st(n(.55, 43), -.2, .5))[:, None]; ro = np.where(rim > .3, .13, .56 + .10 * pw + .06 * n(3, 44)); ro = ro * (1 - .5 * st(-d, -3.4, -2.2)); y = fd.P[::8, ::8, 1]; y = nd.gaussian_filter(nd.median_filter(y, int(1.5 / fd.mm / 8) | 1), 2); hol = nd.zoom(np.clip((nd.gaussian_filter(y, 1.6 / fd.mm / 8) - y) * .55, -.25, 1.), 8, order=1).ravel(); ao = np.clip(1 - .75 * np.clip(hol, 0, 1) - .10 * np.clip(-h, 0, 1), .15, 1); C = C * (1 - .55 * (1 - ao))[:, None]
    wn = n(1.3, 50); C = np.where(wet[:, None], np.array([.40, .105, .080]) * (1 + .14 * wn + .10 * n(.5, 51))[:, None], C); h = np.where(wet, .10 * wn, h); ro = np.where(wet, .12, ro); ao = np.where(wet, .9, ao); g = h.reshape(S, S).astype(np.float32); N = nmap(nd.gaussian_filter(g, .5) / fd.mm, 1.); return u8(H.to_srgb(C)).reshape(S, S, 3), u8(N * .5 + .5), u8(np.stack([ao, np.clip(ro, .08, 1), 0 * ao], -1)).reshape(S, S, 3)


def keyhole(x, y):
    """signed distance to the pupil, iris radius = 1"""
    a = np.hypot(x, y - .15) - .205; t = np.clip((.10 - y) / .58, 0, 1); w = .070 + .105 * t; b = np.maximum((np.abs(x) - w) * .97, np.maximum(-.46 - y, y - .12)); return np.minimum(a, b)


def paint_ball(S=2048, seed=9):
    """seen from the front, iris edge at IR: amber round the keyhole, yellow white, a net of veins"""
    r = np.random.default_rng(seed); y, x = (np.mgrid[0:S, 0:S] + .5) / S - .5; y = -y; rr = np.hypot(x, y); q = rr / IR; ph = np.arctan2(y, x); X, Y = x / IR, y / IR; sd = keyhole(X, Y); t = np.clip(sd / np.maximum(sd + np.maximum(1 - q, 0), 1e-4), 0, 1)
    def nz(f, s, a=1.): g = nd.gaussian_filter(r.normal(0, 1, (48, f)), (s, a), mode="wrap"); z = nd.map_coordinates(g / g.std(), [t * 40 + 3, ((ph + .10 * np.sin(3 * ph) * t) / (2 * np.pi) + .5) * f], order=1, mode="grid-wrap"); return z
    fib = 1.2 * nz(150, 9) + 1.3 * nz(330, 12) + 1.0 * nz(620, 14) + .5 * nz(1200, 16, .8); fib /= fib[q < 1].std(); ridge = 1 - np.abs(nz(120, 6)) * 1.3; cry = .55 * st(nz(64, 6, 1.0), .7, 2.0) * st(t, .20, .40) * st(-t, -.80, -.56); col = np.exp(-((t - .30 - .03 * nz(40, 20)) / .10) ** 2); v = np.clip(.44 + .20 * fib + .14 * ridge - .42 * cry + .16 * col, 0, 1)[..., None]
    dark, mid_, lit = np.array([.050, .018, .006]), np.array([.30, .135, .030]), np.array([.80, .50, .15]); I = dark * (1 - v) ** 2 + mid_ * 2 * v * (1 - v) + lit * v * v; I = I * (1 - .55 * st(-t, -.26, -.04)[..., None] * np.array([.7, 1., 1.])) + np.array([.12, .02, .006]) * st(-t, -.24, -.06)[..., None] * .5; I = I * (1 - .90 * st(q, .84, 1.0)[..., None]); I *= (1 - .85 * st(-sd, -.030, -.004))[..., None]; pu = st(-sd, -.006, .006)[..., None]; I = I * (1 - pu) + .0010 * pu
    # veins: trunks from both corners, they fork towards the iris
    K = 2; big = Image.new("F", (S * K // 2, S * K // 2), 0.); D = ImageDraw.Draw(big); s_ = big.size[0]; stack = []
    for _ in range(140): a0 = r.normal(0, .60) + (np.pi if r.random() < .5 else 0); rs = r.uniform(.415, .50); stack.append((.5 + rs * np.cos(a0), .5 + rs * np.sin(a0), a0 + np.pi + r.normal(0, .5), r.uniform(1.8, 11.5) * s_ / 2048, r.uniform(.5, 1.)))
    while stack:
        px, py, an, w, a = stack.pop(); turn = 0
        for i in range(400):
            turn = turn * .72 + r.normal(0, .085); an += turn; home = np.arctan2(.5 - py, .5 - px); an += .09 * np.sin(home - an); qx, qy = px + .0034 * np.cos(an), py + .0034 * np.sin(an); D.line([(px * s_, py * s_), (qx * s_, qy * s_)], fill=float(a), width=max(1, int(round(w)))); px, py = qx, qy; w *= .988; a *= .997; k = np.hypot(px - .5, py - .5) / IR
            if k < 1.06 + .42 * (1 - min(a, 1)) or w < .30 * s_ / 2048 or not (0 < px < 1 and 0 < py < 1): break
            if r.random() < .055: b = r.choice([-1, 1]) * r.uniform(.40, 1.0); stack.append((px, py, an + b, w * .66, a * .88)); an -= b * .3
    ve = np.asarray(big.resize((S, S), Image.LANCZOS), np.float32); soft = nd.gaussian_filter(ve, S / 170); bl = nd.gaussian_filter(r.normal(0, 1, (S, S)), S / 26); bl /= bl.std(); W = np.array([.60, .50, .345]) * (1 + .05 * bl[..., None]); pk = np.clip(.10 + .90 * st(np.abs(x), .27, .50) + .10 * bl, 0, 1)[..., None]; W = W * (1 - pk * np.array([.16, .50, .56])); W = W * (1 - np.clip(soft * 1.3, 0, 1)[..., None] * np.array([.10, .38, .42])); W = W * (1 - np.clip(ve, 0, 1)[..., None] * np.array([.62, .98, .98])); blot = st(nd.gaussian_filter(r.normal(0, 1, (S, S)), S / 40) * S / 40 * 3.5, 1.35, 2.1) * st(np.abs(x), .34, .42); W = W * (1 - blot[..., None] * np.array([.45, .85, .85]) * .8)
    lm = st(q, .95, 1.07)[..., None]; C = I * (1 - lm) + W * lm; C *= (1 - .34 * np.exp(-((q - 1.05) / .07) ** 2))[..., None]; arc = np.exp(-((q - .93) / .05) ** 2)[..., None] * .22; C = C * (1 - arc) + np.array([.34, .35, .33]) * arc
    H_ = np.where(q < 1, (1 - pu[..., 0]) * .010 * S * (.10 * fib + .22 * ridge - .75 * cry + .4 * col) * .12, nd.gaussian_filter(ve, 1.2) * 1.8 + .5 * nd.gaussian_filter(bl, 6)); N = nmap(nd.gaussian_filter(H_, .7).astype(np.float32), 1.); R = np.where(q < 1.02, .30, .22 + .05 * np.clip(bl, -1, 1)); A = np.clip(st(sd, -.02, .03) * .4 + .6, 0, 1); return u8(H.to_srgb(C)), u8(N * .5 + .5), u8(np.stack([A, R, 0 * R], -1))


def lashes(fd, r):
    """tapered, bent hairs from both rims -> V, F, N, root index (n,) of each place, roots"""
    V, F, N, G, root = [], [], [], [], []; n0 = 0
    for up, e, cnt, L0 in ((1, fd.edge(200)[0], 62, 8.2), (0, fd.edge(200)[1], 34, 4.6)):
        tip = np.cumsum(r.random(cnt) < .34)                                                                            # wet: they stick together in little bundles
        for i in range(cnt):
            t = (i + .5 + r.uniform(-.75, .75)) / cnt; k = int(np.clip(t * 199, 3, 196)); p = e[k] + [0, .2, .5 if up else -.5]; s = (t - .5) * 2; L = L0 * (.62 + .38 * np.sin(np.pi * np.clip(t, .08, .95))) * r.uniform(.45, 1.15); mates = np.flatnonzero(tip == tip[i]); side = s * .75 + .62 * ((mates.mean() + .5) / cnt - t) * np.ptp(e[:, 0]) / L + r.normal(0, .10); u = np.linspace(0, 1, 7)[:, None]; z = (.05 + 1.05 * u) if up else (-.35 - .40 * u); c = p + L * np.concatenate([side * u * (.6 + .4 * u), u * (1 - .28 * u) * .92, z * u * (1 if up else .75)], 1); tan = np.gradient(c, axis=0); tan /= np.linalg.norm(tan, axis=1, keepdims=True); a = np.cross(tan, [1., 0, 0]); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(tan, a); w = .060 * (1 - u ** 1.5 * .92) * r.uniform(.8, 1.2)
            an = np.arange(4) * np.pi / 2; ring = (a[:, None] * np.cos(an)[None, :, None] + b[:, None] * np.sin(an)[None, :, None]); V.append((c[:, None] + ring * w[:, None]).reshape(-1, 3)); N.append(ring.reshape(-1, 3)); q = np.arange(6 * 4).reshape(6, 4); q2 = np.roll(q, -1, 1); F.append(np.concatenate([np.stack([q, q2, q2 + 4], -1).reshape(-1, 3), np.stack([q, q2 + 4, q + 4], -1).reshape(-1, 3)]) + n0); G.append(np.full(28, len(root))); root.append(p); n0 += 28
    return np.concatenate(V), np.concatenate(F), np.concatenate(N), np.concatenate(G), np.array(root)


if __name__ == "__main__":
    out = sys.argv[1]; tex = "tex" in sys.argv; m, R, h = lids(); m.V = flatten(m.V, R); f0 = Field(m, R, 768); xs = f0.X[0, np.flatnonzero(f0.open.any(0))[[0, -1]]]; zs = f0.Z[np.flatnonzero(f0.open.any(1))[[0, -1]], 0]; k = 1 / np.ptp(xs)
    V, F, N = m.V, m.F, m.N; C = V + m.D; tr = cKDTree(V); rims = f0.edge(260); seam = np.concatenate([e + m.D[tr.query(e)[1]] for e in rims]); inner = m.A[:, 5] > .5; fi = inner[F].all(1); fd = Shut(m, C, F[~fi], seam, S0 if tex else 512); print("ball", round(R, 2), "mm, opening", np.round(xs, 1), np.round(zs, 1), "mm, scale", round(k * 1e3, 1), "| picture", round(fd.mm, 4), "mm per texel; inside of the lids", int(fi.sum()), "of", len(F), "triangles")
    if tex:
        a, n, r = paint_lids(fd); [Image.fromarray(q).save(f"{TEX}/bigeye_{c}.png") for q, c in ((a, "a"), (n, "n"), (r, "r"))]; a, n, r = paint_ball(); [Image.fromarray(q).save(f"{TEX}/bigball_{c}.png") for q, c in ((a, "a"), (n, "n"), (r, "r"))]
    pol = lambda P: (np.arctan2(P[:, 2], P[:, 1]), np.hypot(P[:, 1], P[:, 2])); a0, r0 = pol(V); a1, r1 = pol(C); L = np.linalg.norm(m.D, axis=1); w = st(L, .02 * L.max(), .25 * L.max()); r1 = np.where(L > .05 * L.max(), np.maximum(r1, R + .75), r1); LID = np.stack([np.where(L > 1e-4, a1 - a0, 0), np.where(L > 1e-4, r1 - r0, 0) * k, m.D[:, 0] * k, w * np.sign(m.D[:, 2])], 1)
    # skin outside, flesh inside: a triangle belongs to one of them, so places on the border come twice
    fl = lambda P: np.stack([.004 + .062 * (P[:, 0] - V[:, 0].min()) / np.ptp(V[:, 0]), .996 - .062 * (P[:, 2] - V[:, 2].min()) / np.ptp(V[:, 2])], 1); uo, uinv = np.unique(F[~fi], return_inverse=True); vi, vinv = np.unique(F[fi], return_inverse=True); LV = np.concatenate([V[uo], V[vi]]); LN = np.concatenate([N[uo], N[vi]]); LU = np.concatenate([np.stack([fd.uv[uo, 0], 1 - fd.uv[uo, 1]], 1), fl(V[vi])]); LL = np.concatenate([LID[uo], LID[vi]]); LF = np.concatenate([uinv.reshape(-1, 3), vinv.reshape(-1, 3) + len(uo)])
    U_, W_ = np.meshgrid(np.linspace(0, np.pi, 11), np.linspace(0, 2 * np.pi, 17), indexing="ij"); nb = H.noise3(np.stack([np.sin(U_) * np.cos(W_), np.cos(U_), np.sin(U_) * np.sin(W_)], -1).reshape(-1, 3), .55, 3).reshape(U_.shape); cr_ = np.stack([np.sin(U_) * np.cos(W_) * 1.25, np.cos(U_) * .62, np.sin(U_) * np.sin(W_) * .85], -1) * (1 + .10 * nb[..., None]); e0 = rims[0][3]; cx = e0[0] - .25; cpos = np.array([cx, np.sqrt(max(R ** 2 - cx ** 2 - e0[2] ** 2, 1)) - .30, (rims[0][6][2] + rims[1][6][2]) / 2]); cv = cr_.reshape(-1, 3) + cpos; q = np.arange(len(cv)).reshape(U_.shape); a, b, c, d = q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel(); cf = np.concatenate([np.stack([a, d, c], 1), np.stack([a, c, b], 1)]); cn = H.normals(cv, cf, None); s_ = np.sign((cn * (cv - cpos)).sum()); cf = cf if s_ > 0 else cf[:, ::-1]; cn = cn * s_
    o = len(LV); prims = [dict(node="lids", mat="bigeye", idx=np.concatenate([LF, cf + o]), attr=dict(POSITION=H._y(np.concatenate([LV, cv]) * k).astype(np.float32), NORMAL=H._y(np.concatenate([LN, cn])).astype(np.float32), TEXCOORD_0=np.concatenate([LU, np.stack([.035 + .012 * cr_[..., 0].ravel(), .965 + .012 * cr_[..., 2].ravel()], 1)]).astype(np.float32), _LID=np.concatenate([LL, np.zeros((len(cv), 4))]).astype(np.float32)))]
    # lashes: _ROOT, so that they can also turn round where they grow
    lv, lf, ln, lg, root = lashes(f0, np.random.default_rng(3)); i = tr.query(root)[1][lg]; prims.append(dict(node="lashes", mat="biglash", idx=lf, attr=dict(POSITION=H._y(lv * k).astype(np.float32), NORMAL=H._y(ln).astype(np.float32), TEXCOORD_0=np.zeros((len(lv), 2), np.float32), _LID=LID[i].astype(np.float32), _ROOT=H._y(root[lg] * k).astype(np.float32))))
    # the ball: finer towards the front, with the bulge of the cornea
    seg = 72; ti = np.arcsin(min(6.1 / R, .6)); th = np.r_[np.linspace(0, 1.15, 14) * ti, np.linspace(1.15 * ti, np.radians(104), 13)[1:]]; ph = np.linspace(0, 2 * np.pi, seg + 1); T_, P_ = np.meshgrid(th, ph, indexing="ij"); bul = 1 + .055 * np.clip(1 - (th / (1.15 * ti)) ** 2, 0, 1); B = R * bul[:, None, None] * np.stack([np.sin(T_) * np.cos(P_), np.cos(T_), np.sin(T_) * np.sin(P_)], -1); ru = np.where(th <= ti, th / ti * IR, IR + (th - ti) / (SCL - ti) * (.49 - IR)).clip(0, .497); BU = np.stack([.5 + ru[:, None] * np.cos(P_), .5 - ru[:, None] * np.sin(P_)], -1); q = np.arange(len(th) * (seg + 1)).reshape(len(th), -1); a, b, c, d = q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel(); BF = np.concatenate([np.stack([a, d, c], 1), np.stack([a, c, b], 1)]); BV = B.reshape(-1, 3); wl = q.copy(); wl[:, -1] = wl[:, 0]; wl[0] = 0; ar = np.linalg.norm(np.cross(BV[BF[:, 1]] - BV[BF[:, 0]], BV[BF[:, 2]] - BV[BF[:, 0]]), axis=1); BF = BF[ar > 1e-6]; BN = H.normals(BV, BF, np.unique(wl, return_inverse=True)[1].ravel()); s = 1 if (BN * BV).sum() > 0 else -1; BF = BF if s > 0 else BF[:, ::-1]; BN = BN * s
    prims.append(dict(node="ball", mat="bigball", idx=BF, attr=dict(POSITION=H._y(BV * k).astype(np.float32), NORMAL=H._y(BN).astype(np.float32), TEXCOORD_0=BU.reshape(-1, 2).astype(np.float32))))
    RM.write_glb(f"{out}/bigeye.glb", prims, dict(name="bigeye", r=round(R * k, 4), iris=round(float(6.1 * k), 4), open=[round(float(v * k), 4) for v in (*xs, *zs[::-1])], size=[round(float(v), 4) for v in np.r_[V[:, [0, 2]].min(0), V[:, [0, 2]].max(0)] * k], front=round(float(V[:, 1].max() * k), 4))); print("lids", len(F), "+ lashes", len(lf), "+ ball", len(BF), "triangles")
