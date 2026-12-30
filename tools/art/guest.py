"""python tools/art/guest.py OUTDIR [tex] [double | aaina]   Purana mehmaan: a polite man in an old suit who smiles too long -> guest.glb (skinned), texture set guest_* (head, hand, eye, teeth in one sheet)
Vertex attributes _JAW _BLK _SML (offsets x20) and _FID (eye flag) drive jaw, lids, smile and gaze in the shader, like the faces of the Frame-head."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human as H, room as RM
from kit import *
from framehead import geo_prims, wide, TEX, one
from scipy.spatial import cKDTree
from scipy import ndimage as nd
from PIL import Image
mm = np.linalg.norm
# sheet 2048 x 1024: head | hand, eye / teeth, hair
CELLS = dict(head=(0, 0, .5, 1), hand=(.5, 0, .25, .5), eye=(.75, 0, .25, .5), teeth=(.5, .5, .25, .5), hair=(.75, .5, .25, .5))


def cell(uv, k, pad=.003): x, y, w, h = CELLS[k]; u = np.clip(uv, 0, 1) * (1 - 2 * pad) + pad; return np.stack([x + u[:, 0] * w, 1 - (y + (1 - u[:, 1]) * h)], 1)


def fix(g, out):
    """turn the sheet so that it looks away from the points `out`"""
    t = g.V[g.F]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); m = t.mean(1); c = out(m) if callable(out) else np.asarray(out); return g if (n * (m - c)).sum() > 0 else g.flip()


def hair_cap(hd, base, hl=None, part=.52, lift=1.):
    """combed back and wet: the scalp lifted a few millimetres, strands run from the forehead over the crown to the neck, circling the ears"""
    m = hd.pick("body"); u, w = H.face_uw(m.B); F = m.F[(w[m.F] > -75).all(1) & (m.B[m.F][..., 1] < .125).any(1)]; at = dict(V=m.V, B=m.B, W=m.W, UV=m.UV, A=m.A, **{"e_" + k: v for k, v in m.expr.items() if k in ("jawOpen", "blinkL", "blinkR", "smile", "wide", "browUp")})
    for _ in range(2):                                                                   # finer, so that the hairline can be cut cleanly
        e = np.sort(np.r_[F[:, :2], F[:, 1:], F[:, [2, 0]]], 1); q, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.ravel() + len(at["V"]); n = len(F); a, b, c = inv[:n], inv[n:2 * n], inv[2 * n:]; at = {k: np.r_[v, (v[q[:, 0]] + v[q[:, 1]]) / 2] for k, v in at.items()}; F = np.r_[np.c_[F[:, 0], a, c], np.c_[a, F[:, 1], b], np.c_[c, b, F[:, 2]], np.c_[a, b, c]]
    u, w = H.face_uw(at["B"]); hl = H.hairline(np.abs(u), "short", 54, 1) if hl is None else hl(u); hl = hl - 12 * np.interp(np.abs(u), [82, 98, 128, 145], [0, 1, 1, 0]); ear = at["A"][:, 1] if at["A"].shape[1] > 1 else 0 * u; r = np.random.default_rng(5); ok = (w - hl > -2 + 2 * np.sin(u * .9)) & ((ear < .25) | (w > 15)); F = F[ok[F].all(1)]; k, F = np.unique(F, return_inverse=True); F = F.reshape(-1, 3); at = {n: v[k] for n, v in at.items()}
    m = H.Mesh(at["V"], F, at["UV"], at["W"], {n[2:]: v for n, v in at.items() if n[:2] == "e_"}, weld=np.unique(at["V"].round(5), axis=0, return_inverse=True)[1].ravel(), B=at["B"], A=at["A"], J=hd.J, info=hd.info); u, w = H.face_uw(m.B)
    V = H.posed(m, None, base); N = H.normals(V, m.F, m.weld); t = cKDTree(V); N = N[t.query(V, 24)[1]].mean(1); N /= mm(N, axis=1)[:, None]; c = V[np.abs(V[:, 0]) < .02].mean(0) * [0, 1, 1] - [0, -.004, .052]; e = V - c; e = e / mm(e, axis=1)[:, None]; al = np.arctan2(-e[:, 1], e[:, 2]); ac = np.arcsin(np.clip(e[:, 0], -1, 1))
    # border: distance to the edge of the cap itself, so that the ears and the neck taper too
    F = m.F; ed = np.sort(np.r_[F[:, :2], F[:, 1:], F[:, [2, 0]]], 1); wd = m.weld[ed]; wd.sort(1); k, n = np.unique(wd, axis=0, return_counts=True); bw = np.unique(k[n == 1]); b = V[np.isin(m.weld, bw)]; dist = cKDTree(b).query(V)[0]; tp = H.smooth(dist, 0, .016); st = np.interp((ac + 1.6) / 3.2 * 400, np.arange(400), nd.gaussian_filter1d(r.normal(size=400), 1.1) * 1.4)
    top = np.exp(-((al + .75) / .75) ** 2) * np.exp(-(ac / .75) ** 2); part = np.exp(-((ac - part) / .045) ** 2) * H.smooth(-al, -.3, .2); V = V + N * (-.0012 + lift * tp * (.0050 + .0095 * top - .0045 * part) + tp * .0011 * st)[:, None]
    return m, V, np.stack([np.clip((al + 1.75) / 4.3, 0, 1), (ac + 1.6) / 3.2], 1)


def hair_maps(n=512, col=(.021, .015, .012), old=None):
    from texlib import normal
    r = np.random.default_rng(9); g = lambda a, b: (lambda q: q / q.std())(nd.gaussian_filter(r.normal(size=(n, n)), (a, b), mode="wrap")); st = g(.7, 60) * .8 + g(2.2, 90) * .7 + g(6, 120) * .5; gray = np.clip((g(.8, 100) + .5 * g(5, 100) - 1.15) * .9, 0, 1)[..., None]; C = np.array(col) * np.clip(1 + .32 * st, .3, 2.2)[..., None]; C = C * (1 - gray) + np.array([.20, .19, .175] if old is None else old) * gray; u8 = lambda z: (np.clip(z, 0, 1) * 255 + .5).astype(np.uint8)
    return u8(H.to_srgb(C)), u8(normal((st * .8).astype(np.float32), .30) * .5 + .5), u8(np.stack([np.clip(.80 + .10 * st, .4, 1), np.clip(.40 - .03 * st, .28, .6), 0 * st], -1))


def suit(h, J, nk, gc, cap=.030):
    """jacket, shirt, tie, sleeves, trousers and shoes around the body of h, appended to gc. Returns the body and its search tree for the weights"""
    # ---- jacket: sections of the body, eased
    bd = h.pick("body"); arm = bd.W[:, [H.BI[b] for b in H.BONES if b[:3] in ("arm", "for", "han", "thu", "ind", "mid", "rin", "pin")]].sum(1); tv = bd.V[arm < .35]; tr = cKDTree(bd.V); hip = J["thighL"][2]; top = nk[2] + .018; hem = hip - .13; nph = 96; cy = lambda z: np.interp(z, [hem, hip, J["chest"][2], top], [J["hips"][1], J["hips"][1], J["chest"][1] + .01, nk[1]]); zs = np.linspace(hem, top, 46); an = np.arctan2(tv[:, 0], tv[:, 1]) % (2 * np.pi); Rb = np.zeros((len(zs), nph))
    for i, z in enumerate(zs):
        zz = max(z, hip + .05); m = np.abs(tv[:, 2] - zz) < .028; r = np.zeros(nph); k = (an[m] / (2 * np.pi) * nph).round().astype(int) % nph; np.maximum.at(r, k, np.hypot(tv[m, 0], tv[m, 1] - cy(zz))); v = r > 0; Rb[i] = nd.gaussian_filter1d(np.interp(np.arange(nph), np.flatnonzero(v), r[v], period=nph), 2., mode="wrap")
    Rb = nd.gaussian_filter1d(Rb, 1.3, axis=0); rn = np.random.default_rng(3); ph = np.linspace(0, 2 * np.pi, nph, endpoint=False); low = np.clip((hip + .10 - zs) / .22, 0, 1)[:, None]; waist = np.exp(-((zs - (hip + .20)) / .09) ** 2)[:, None]
    Rr = Rb + .017 + .014 * low + .006 * waist + .003 * low * np.sin(ph * 6 + 1) + .0035 * nd.gaussian_filter(rn.normal(size=Rb.shape), (1.0, 2.6), mode=("nearest", "wrap")) * 5
    # cross creases where the button pulls
    zb = hip + .175; Rr += .0045 * np.exp(-((zs[:, None] - zb) / .10) ** 2) * np.exp(-(np.minimum(ph, 2 * np.pi - ph) / .9) ** 2) * np.sin((zs[:, None] - zb) * 95 + 6 * np.minimum(ph, 2 * np.pi - ph))
    def S(z, f, R=Rr, e=0.):
        z = np.asarray(z, float); c = np.stack([np.interp(z, zs, np.arange(len(zs))), (np.asarray(f) % (2 * np.pi)) / (2 * np.pi) * nph]); r = nd.map_coordinates(np.c_[R, R[:, :1]], c, order=1, mode="nearest") + e; return np.stack([r * np.sin(f), cy(z) + r * np.cos(f), z], -1)
    axis = lambda m: np.stack([0 * m[:, 0], cy(m[:, 2]), m[:, 2]], -1)
    gap = lambda z: np.interp(z, [hem, zb - .06, zb + .015, J["chest"][2] + .02, top - .03, top], [.20, .012, .0, .26, .50, .62]); zz = np.r_[np.linspace(hem, zb, 15)[:-1], np.linspace(zb, top, 26)]; nf = 84; Fz, Ff = np.meshgrid(zz, np.linspace(0, 1, nf + 1), indexing="ij"); G_ = gap(Fz); Ff = G_ + Ff * (2 * np.pi - 2 * G_); V = S(Fz.ravel(), Ff.ravel()).reshape(*Fz.shape, 3); uv = np.stack([Ff * .17, Fz], -1) / .8
    jk = fix(Geo(V, grid_faces(*Fz.shape), uv, "suit", 70), axis); gc.append(jk); V2 = S(Fz.ravel(), Ff.ravel(), e=-.006).reshape(*Fz.shape, 3); gc.append(fix(Geo(V2, grid_faces(*Fz.shape), uv, "suit", 70), axis).flip())
    for sg in (1, -1):                                                                  # lapels with a notch, rolled edge
        z1 = np.linspace(zb + .005, top - .012, 24); f0 = gap(z1) * sg; k = (z1 - z1[0]) / (z1[-1] - z1[0]); wd = np.interp(k, [0, .25, .66, .70, .72, .80, 1], [.006, .034, .072, .076, .048, .056, .050]); r_ = mm(S(z1, f0) - axis(S(z1, f0)), axis=1); a = S(z1, f0, e=.001); b = S(z1, f0 + sg * wd / r_, e=.0075); md = S(z1, f0 + sg * wd * .5 / r_, e=.0125); a2 = S(z1, f0 - sg * .006 / r_, e=.007); T = np.stack([a, a2, md, b, S(z1, f0 + sg * wd * .97 / r_, e=.001)], 1); gc.append(fix(Geo(T, grid_faces(24, 5), np.stack([np.repeat([[0, .01, .04, .08, .085]], 24, 0), np.repeat(z1[:, None], 5, 1)], -1) / .6, "suit", 50), axis))
    fc = np.linspace(.56, 2 * np.pi - .56, 44); nw = .5 * np.ptp(bd.V[(np.abs(bd.V[:, 2] - nk[2] - .035) < .012) & (np.abs(bd.V[:, 0]) < .09)][:, 0]) + .016; bk = (.5 - .5 * np.cos(fc))[:, None]; c0 = S(np.full(44, top - .030), fc, e=.004); hi = np.stack([nw * np.sin(fc), nk[1] + .016 + nw * 1.16 * np.cos(fc), np.full(44, nk[2] + .004)], -1); hi[:, 2] += (.034 * bk[:, 0]); lo = c0 * (1 - .25 * bk) + hi * .25 * bk; dn = c0 - np.array([0, cy(top), top]); dn[:, 2] = 0; dn /= mm(dn, axis=1)[:, None]
    md = (lo + hi) / 2 + dn * .009 + [0, 0, .006]; C = np.stack([lo - [0, 0, .010], lo + dn * .005, md, hi + dn * .004, hi - dn * .004 - [0, 0, .003], hi - dn * .004 - [0, 0, .030]], 1); gc.append(fix(Geo(C, grid_faces(44, 6), np.stack([np.repeat((fc * .12)[:, None], 6, 1), np.repeat([[0, .02, .04, .06, .065, .09]], 44, 0)], -1) / .8, "suit", 60), axis))
    # shirt front, collar, tie, pocket square, buttons, pocket flaps
    z1 = np.linspace(zb - .03, top + .004, 20); f1 = np.linspace(-.85, .85, 21); A, B = np.meshgrid(z1, f1, indexing="ij"); Q = S(A.ravel(), B.ravel(), Rb, .0055).reshape(20, 21, 3); Q[..., 1] += .0015 * np.sin(A * 60 + B * 5); gc.append(fix(Geo(Q, grid_faces(20, 21), np.stack([B * .15, A], -1), "linen", 60), axis))
    nr = .5 * (np.ptp(bd.V[(np.abs(bd.V[:, 2] - nk[2] - .035) < .012) & (np.abs(bd.V[:, 0]) < .09)][:, 0])) + .005; nc = np.array([0, nk[1] + .012, nk[2] + .012]); fa = np.linspace(.16, 2 * np.pi - .16, 40); ring = lambda r, z, k=1.12, fw=.0: np.stack([nc[0] + r * np.sin(fa), nc[1] + r * k * np.cos(fa) + fw, nc[2] + z - .020 * np.cos(fa)], -1); col = np.stack([ring(nr + .003, -.012), ring(nr + .001, .030), ring(nr + .004, .037), ring(nr + .010, .030), ring(nr + .017 + .010 * np.clip(np.cos(fa), 0, 1), -.006 - .018 * np.clip(np.cos(fa), 0, 1) ** 3)], 1); gc.append(fix(Geo(col, grid_faces(40, 5), np.stack([np.repeat((fa * .07)[:, None], 5, 1), np.repeat([[0, .04, .045, .05, .09]], 40, 0)], -1), "linen", 50), lambda m: np.stack([0 * m[:, 0], 0 * m[:, 0] + nc[1], m[:, 2]], -1)))
    z1 = np.linspace(top - .012, zb - .02, 18); w1 = np.interp(np.linspace(0, 1, 18), [0, .08, .16, 1], [.017, .015, .017, .036]); xs = np.array([-1, -.92, 0, .92, 1]); T = []
    for z, w_ in zip(z1, w1): p = S(np.full(1, z), np.zeros(1), Rb, .0125)[0]; T.append(np.stack([xs * w_, p[1] + np.array([-.004, .001, .0035, .001, -.004]) - (xs * w_) ** 2 * 3 + .003 * np.exp(-((z - z1[2]) / .02) ** 2), np.full(5, z)], -1))
    gc.append(fix(Geo(np.array(T), grid_faces(18, 5), np.stack([np.repeat([xs * .036], 18, 0), np.repeat(z1[:, None], 5, 1)], -1) / .35, "tie", 45), axis)); p = S(np.array([top - .004]), np.zeros(1), Rb, .014)[0]; kn = rbox(.027, .030, .017, .006, "tie"); kv = kn.V.copy(); kn.V = np.stack([kv[:, 0] * (1 + (kv[:, 1] + .015) * 12), kv[:, 2], kv[:, 1]], -1).astype(np.float32); kn.mv(p[0], p[1] - .001, p[2] - .002); gc.append(fix(kn, p))
    for f0, z0 in ((.62, hip + .015), (-.62, hip + .015)):
        A, B = np.meshgrid(np.linspace(0, 1, 5), np.linspace(-.5, .5, 9), indexing="ij"); e_ = .0015 + .006 * np.sin(np.clip(A, .02, 1) * np.pi * .8) + .002; Q = S((z0 - A * .052 + .008 * B).ravel(), (f0 + np.sign(f0) * .25 + B * .15 / .17).ravel(), e=e_.ravel()).reshape(5, 9, 3); gc.append(fix(Geo(Q, grid_faces(5, 9), np.stack([B * .15, A * .05], -1) / .6, "suit", 40), axis))
    fs = -.62; zs_ = J["chest"][2] + .06; A, B = np.meshgrid(np.linspace(0, 1, 5), np.linspace(-.5, .5, 13), indexing="ij"); Q = S((zs_ + A * (.030 - .022 * np.abs(((B + .5) * 3) % 1 - .5) * 2)).ravel(), (fs + B * .30).ravel(), e=(.004 + .004 * np.sin(A * 3)).ravel()).reshape(5, 13, 3); gc.append(fix(Geo(Q, grid_faces(5, 13), np.stack([B * .1, A * .05], -1), "linen", 30), axis))
    for z in (zb, zb - .10): p = S(np.array([z]), np.array([.035]), e=.004)[0]; gc.append(lathe([[0, .005], [.007, .005], [.0105, .003], [.011, 0]], 14, "bakelite").rot("x", -90).mv(*p))
    # sleeves with a white cuff
    for s in "LR":
        a, b_, c = J["arm" + s], J["fore" + s], J["hand" + s]; sg = -1 if s == "L" else 1; d0 = (b_ - a) / mm(b_ - a); st = a - d0 * .050 + [-sg * .004, 0, .004]; end = c - (c - b_) / mm(c - b_) * .010; path = catmull(np.array([st, a + d0 * .08, (a + b_) / 2, b_, (b_ + c) / 2, end]), 7); n = len(path); t = np.linspace(0, 1, n); T = np.gradient(path, axis=0); T /= mm(T, axis=1)[:, None]; u = np.cross(T, [0, 1, 0]); u /= mm(u, axis=1)[:, None]; v = np.cross(T, u); k = 18; f = np.linspace(0, 2 * np.pi, k + 1)
        r = np.interp(t, [0, .035, .09, .16, .3, .5, .56, .85, 1], [cap, .052, .064, .067, .061, .054, .056, .046, .046]); wr = .0042 * np.sin(t[:, None] * 95 + 2 * np.sin(f * 2)) * (np.exp(-((t - .52) / .12) ** 2) + .25 + .6 * np.exp(-((t - .93) / .06) ** 2))[:, None] * (.5 + .5 * np.cos(f - 1)); rr = r[:, None] + wr; tb = lambda p, q, i: p[:, None] + q[..., None] * (np.cos(f)[None, :, None] * u[i][:, None] + np.sin(f)[None, :, None] * v[i][:, None]); Vs = np.r_[tb(path, rr, slice(None)), tb(path[-3:][::-1], rr[-3:][::-1] - .007, slice(-1, -4, -1))]
        g = Geo(Vs, grid_faces(n + 3, k + 1), np.stack([np.repeat((f * .055)[None], n + 3, 0), np.repeat(np.r_[t, 1, 1, 1][:, None], k + 1, 1) * .56], -1) / .8, "suit", 60); m_ = 2 * (n - 1) * k; t3 = g.V[g.F]; cn = np.cross(t3[:, 1] - t3[:, 0], t3[:, 2] - t3[:, 0]); mid = t3.mean(1); j = cKDTree(path).query(mid)[1]; g = g.flip() if (cn[:m_] * (mid - path[j])[:m_]).sum() < 0 else g; gc.append(g)
        ds = (c - b_) / mm(c - b_); pc = np.array([end - ds * .03, end + ds * .010, end + ds * .014, end + ds * .010, end - ds * .02]); rc = np.array([.037, .0375, .036, .034, .033]); ui, vi = u[-1], v[-1]; Vc = pc[:, None] + rc[:, None, None] * (np.cos(f)[None, :, None] * ui + np.sin(f)[None, :, None] * vi); gc.append(fix(Geo(Vc, grid_faces(5, k + 1), np.stack([np.repeat((f * .035)[None], 5, 0), np.repeat(np.array([[0], [.04], [.045], [.05], [.08]]), k + 1, 1)], -1), "linen", 50), pc[1]))
        for bt in range(3): q_ = path[-4] + (path[-1] - path[-4]) * (bt * .30) + v[-1] * (r[-1] + .003); gc.append(lathe([[0, .004], [.0055, .0035], [.007, 0]], 8, "bakelite").mv(*q_))
    # trousers and shoes
    for s in "LR":
        a, b_, c = J["thigh" + s], J["shin" + s], J["foot" + s]; sx = np.sign(a[0]); path = catmull(np.array([a + [-sx * .008, .0, .09], a + [0, 0, -.04], (a + b_) / 2 + [0, .008, 0], b_ + [0, .006, 0], (b_ + c) / 2 + [0, -.008, 0], c + [0, -.004, .03], c + [0, .004, -.040]]), 7); tt = np.linspace(0, 1, len(path)); r = np.interp(tt, [0, .16, .45, .62, .85, 1], [.098, .092, .072, .066, .062, .064]); k = 20; f = np.linspace(0, 2 * np.pi, k + 1)
        V = np.stack([np.stack([p[0] + q * (np.cos(f) * 1.0), p[1] + q * (np.sin(f) * (1.08 + .10 * np.exp(-((np.abs(f - np.pi / 2)) / .12) ** 2))), np.full(k + 1, p[2])], -1) + (.0045 * np.sin(p[2] * 70 + 3 * np.sin(f * 2 + p[2] * 9)) * (.3 + np.exp(-((i_ - .60) / .10) ** 2) + 1.2 * np.exp(-((i_ - .97) / .06) ** 2)))[:, None] * np.stack([np.cos(f), np.sin(f), 0 * f], -1) for p, q, i_ in zip(path, r, tt)]); gc.append(fix(Geo(V, grid_faces(len(path), k + 1), np.stack([np.repeat((f * .07)[None], len(path), 0), V[..., 2]], -1) / .8, "suit", 60), lambda m, p=path: p[cKDTree(p).query(m)[1]]))
        f_, to = J["foot" + s], J["toe" + s]; dr = to - f_; dr[2] = 0; L = mm(dr); dr /= L; sd = np.array([dr[1], -dr[0], 0]); y = np.linspace(-.062, L + .100, 20); u = (y - y[0]) / (y[-1] - y[0]); wd = .040 * np.interp(u, [0, .06, .2, .45, .68, .88, 1], [.55, .85, .95, .85, 1.08, .82, .14]); hg = np.interp(u, [0, .05, .22, .34, .5, .7, .9, 1], [.070, .088, .094, .086, .066, .047, .040, .024]); k = 15; fa = np.linspace(-.12 * np.pi, 1.12 * np.pi, k); base_ = np.array([f_[0], f_[1], 0])
        V = np.array([base_ + dr * yy + sd * (np.sign(np.cos(fa)) * np.abs(np.cos(fa)) ** .8 * w1_)[:, None] + np.array([0, 0, 1]) * (.013 + np.maximum(np.sin(fa), -.3) * (h1 - .013))[:, None] for yy, w1_, h1 in zip(y, wd, hg)]); gc.append(fix(Geo(V, grid_faces(20, k), np.stack([np.repeat(y[:, None], k, 1), np.repeat(fa[None] * .05, 20, 0)], -1) / .5, "shoeblack", 50), lambda m, b=base_, d=dr: b + ((m - b) @ d)[:, None] * d + [0, 0, .02]))
        ol = np.r_[np.stack([wd + .004, y], 1), np.stack([-wd - .004, y], 1)[::-1]]; so = np.array([base_ + sd * x + dr * yy for x, yy in ol]); cc = so.mean(0); n = len(so); Vv = np.r_[so + [0, 0, .014], so + [0, 0, .001]]; gc.append(fix(Geo(Vv, [[i, (i + 1) % n, n + i] for i in range(n)] + [[(i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], Vv[:, :2] / .5, "shoeblack", 30), lambda m, c_=cc, b=base_, d=dr: b + ((m - b) @ d)[:, None] * d))
    return bd, tr


# the men this file makes: the guest who has sat too long, Muskin's double (jacket, hood, bag, he is crying), and the one in the mirror, who does not cry
MEN = dict(guest=dict(h=dict(gender=1, age=54, weight=.50, muscle=.25, height=1.78, seed=31), tone=.46, gray=.22, skin=dict(scalp="short", extra=dict(pale=.45, circles=.75, veins=.25, blush=.35), hair=(.020, .016, .014)), hand=dict(extra=dict(pale=.45, veins=.5)), eye=dict(age=54, red=.45, milky=.12), teeth=dict(age=54, dirt=.12), base={"smile": .92, "wide": .30, "browUp": .22}),
           double=dict(h=dict(gender=1, age=27, weight=.42, muscle=.50, height=1.76, seed=215), tone=.50, gray=0., skin=dict(age=27, beard=.55, scalp="short", extra=dict(circles=.60, blush=.75, veins=.10)), hand=dict(), eye=dict(age=27, red=.95), teeth=dict(age=27, dirt=.0), base={"cry": .62, "browUp": .30, "wide": .12, "jawOpen": .03}))
MEN["aaina"] = {**MEN["double"], "skin": dict(age=27, beard=.55, scalp="short", extra=dict(circles=.42, blush=.30, veins=.06)), "eye": dict(age=27, red=.35), "base": {"browUp": .06, "wide": .05, "jawOpen": .015}}; OWN = ("double", "aaina")


def ribbon(p, up, w, mat):
    """a strap: a flat band along p, up is its width"""
    p = catmull(p, 6); s = np.r_[0, np.cumsum(mm(np.diff(p, axis=0), axis=1))]; up = np.broadcast_to(np.asarray(up, float), p.shape); V = np.stack([p + up * w * k for k in (-.5, .5)], 1); a = Geo(V, grid_faces(len(p), 2), np.stack([np.repeat(np.array([[0, w]]), len(p), 0), np.repeat(s[:, None], 2, 1)], -1) / .5, mat, 70); return merge([a, a.copy().flip()])


def streetwear(gc, J):
    """the same cut worn as a rain jacket: no tie, no cuffs, no buttons; the hood is up, a bag on both shoulders"""
    out = []; z = J["neck"][2]
    for g in gc:
        m, z0, z1 = set(map(str, g.M)), g.V[:, 2].min(), g.V[:, 2].max()
        if m & {"tie", "bakelite"} or (m == {"linen"} and z1 < 1.30) or (m == {"suit"} and z0 > 1.10 and z1 > 1.49): continue
        out.append(g.mat("denim" if z0 < .1 else "jacket") if m == {"suit"} else g.mat("tee") if m == {"linen"} else g.mat("boot"))
    bag = merge([rbox(.29, .155, .43, .055, "canvas_bag").mv(0, -.205, z - .270), rbox(.225, .055, .20, .024, "canvas_bag").mv(0, -.295, z - .350), rbox(.27, .13, .05, .022, "canvas_bag").mv(0, -.200, z - .058)]); out.append(bag)
    for s in (-1, 1): out.append(ribbon([[s * .085, -.135, z - .075], [s * .098, -.070, z - .010], [s * .108, .010, z + .004], [s * .118, .085, z - .050], [s * .126, .128, z - .130], [s * .138, .132, z - .230], [s * .158, .085, z - .330], [s * .172, -.020, z - .395], [s * .150, -.130, z - .420]], (s * .93, 0, .36), .046, "canvas_bag"))
    return out


def hood_prim():
    """the hood of the film: a real piece of cloth that fell on this head once; every second thread of it. It goes with the head, its hem stays on the shoulders"""
    q = np.load(os.environ.get("HOOD", os.path.join(os.path.dirname(os.path.abspath(__file__)), "hood.npz"))); uw = q["uvw"]; n, k = 63, 151; a, b = np.round(uw[:, 0] * (n - 1)).astype(int), np.round(uw[:, 1] * (k - 1)).astype(int); G = -np.ones((n, k), int); G[a, b] = np.arange(len(uw)); G = np.where(G < 0, G[:, ::-1], G)          # the last row is folded and sewn: its second half is its first half
    i, j = (np.unique(np.r_[np.arange(0, m, 2), m - 1]) for m in (n, k)); V = q["V"][G[np.ix_(i, j)]].astype(float); U = np.stack(np.meshgrid(i / (n - 1), j / (k - 1), indexing="ij"), -1); return Geo(V, grid_faces(len(i), len(j)), np.stack([U[..., 1] * .62, U[..., 0] * .36], -1), "hood", 80)


def tears(maps, m, V, J):
    """two wet lines from every eye down to the jaw: smooth, a little darker, thicker where they stop"""
    import cv2
    wet = np.zeros((1024, 2048), np.float32)
    for s, e in ((-1, J["eyeL"]), (1, J["eyeR"])):
        for x0, x1, z1 in ((-.002, .006, -.072), (.011, .015, -.046)):
            P = []
            for k in np.linspace(0, 1, 12):
                x, z = e[0] + s * (x0 + (x1 - x0) * k + .0012 * np.sin(k * 9)), e[2] - .0125 + (z1 + .0125) * k; d_ = np.hypot(V[:, 0] - x, V[:, 2] - z); near = d_ < max(.0045, d_.min() + .001); i = np.argmax(np.where(near, V[:, 1], -9)); P.append(cell(m.UV[i:i + 1], "head")[0])
            P = np.array(P); k = np.linspace(0, 1, len(P)); kk = np.linspace(0, 1, 60); P = np.stack([np.polyval(np.polyfit(k, P[:, i], 3), kk) for i in (0, 1)], 1); P[:, 1] += .0009 * np.sin(kk * 11 + x0 * 900); q = np.stack([P[:, 0] * 2048, (1 - P[:, 1]) * 1024], 1); cv2.polylines(wet, [np.round(q * 16).astype(np.int32)], False, 1., 3, cv2.LINE_AA, 4); cv2.circle(wet, tuple(int(v) for v in q[-1]), 4, 1., -1, cv2.LINE_AA)
    wet = cv2.GaussianBlur(wet, (0, 0), 1.1); r = maps[2].astype(np.float32); r[..., 1] = r[..., 1] * (1 - wet) + 26 * wet; maps[2][:] = r.astype(np.uint8); a = maps[0].astype(np.float32); a *= (1 - .16 * wet)[..., None]; maps[0][:] = a.astype(np.uint8)


def hood_out(J):
    h = hood_prim(); t = h.V[h.F]; return h if (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * (t.mean(1) - (J["head"] + [0, 0, .06]))).sum() > 0 else h.flip()


def under(V, hg, gap=.005):
    """whatever is under the cloth stays under it"""
    n = np.zeros_like(hg.V); t = hg.V[hg.F]; f = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); [np.add.at(n, hg.F[:, i], f) for i in range(3)]; n /= np.maximum(mm(n, axis=1, keepdims=True), 1e-12); d, k = cKDTree(hg.V).query(V); o = ((V - hg.V[k]) * n[k]).sum(1); push = np.where(d < .035, np.maximum(o + gap, 0), 0); return V - n[k] * push[:, None]


def main():
    out = sys.argv[1]; tex = "tex" in sys.argv; NAME = next((n for n in OWN if n in sys.argv), "guest"); Q = MEN[NAME]; h = H.Human(**Q["h"]); J = h.J; nk = J["neck"]; prims = []; gc = []
    # ---- head, eyes, teeth, hands: one draw call
    hd = H.own_uv(H.part(h, "head")); maps = None
    if tex: maps = [np.zeros((1024, 2048, 3), np.uint8) for _ in range(3)]
    def put(k, m):
        x, y, w, q = CELLS[k]
        for a, i in zip(maps, m): a[int(y * 1024):int((y + q) * 1024), int(x * 2048):int((x + w) * 2048)] = np.asarray(Image.fromarray(i).resize((int(w * 2048), int(q * 1024)), Image.LANCZOS))
    H.grayness = lambda *a: Q["gray"]
    if tex: put("head", H.skin(hd, 1024, tone=Q["tone"], **Q["skin"])); put("teeth", H.teeth_maps(512, **Q["teeth"])); put("eye", H.eye_maps(512, **Q["eye"])); put("hair", hair_maps())
    base = Q["base"]; P_ = []; hg = hood_out(J) if NAME in OWN else None
    drop = [n for n in ("lashes",) if n in hd.gnames]; hd = hd.drop(*drop) if drop else hd; skin = H.decimate(hd.pick("body"), 5200); rest = hd.drop("body"); eye = rest.pick("eyeL", "eyeR"); teeth = rest.drop("eyeL", "eyeR"); teeth = H.decimate(teeth, 1100) if teeth.tris > 1200 else teeth
    if tex and NAME == "double": b_ = hd.pick("body"); tears(maps, b_, H.posed(b_, None, base), J)
    def add(m, k, fl):
        V = H.posed(m, None, base); q = lambda n: m.expr.get(n, np.zeros_like(V)); return dict(V=V, F=m.F, N=H.normals(V, m.F, m.weld), U=cell(m.UV, k), J=q("jawOpen") * .7, B=q("blinkL") + q("blinkR"), S=q("smile") * .55 + q("wide") * .5, W=wide(m.W), I=np.full(len(V), fl))
    P_.append(add(skin, "head", 0.)); P_.append(add(teeth, "teeth", 0.))
    m, V, U = hair_cap(hd, base); m.V = V; m.UV = U; b0, m.expr = m.expr, {k: v for k, v in m.expr.items() if k in ("jawOpen", "blinkL", "blinkR", "smile", "wide")}; m = H.decimate(m, 2600, keep=lambda q: np.zeros(len(q.V))); d = add(m, "hair", 0.); d["V"] = m.V = under(m.V, hg) if hg is not None else m.V; d["N"] = H.normals(m.V, m.F, m.weld); P_.append(d)
    for n in ("eyeL", "eyeR"): m = eye.pick(n); m = H.decimate(m, 420) if m.tris > 460 else m; d = add(m, "eye", 1.); d["J"] = d["V"] - J[n]; t = d["V"][d["F"]]; bad = (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * (t.mean(1) - J[n])).sum() < 0; d["F"] = d["F"][:, ::-1] if bad else d["F"]; d["N"] = -d["N"] if bad else d["N"]; d["B"] *= 0; d["S"] *= 0; P_.append(d)
    for s in "LR":
        q = H.own_uv(H.part(h, "hand" + s)); 
        if s == "L" and tex: put("hand", H.skin(q, 1024, tone=Q["tone"], **Q["hand"]))
        q = H.decimate(q, 1500) if q.tris > 1600 else q; z = np.zeros_like(q.V); P_.append(dict(V=q.V, F=q.F, N=q.N, U=cell(q.UV, "hand"), J=z, B=z, S=z, W=wide(q.W), I=np.zeros(len(z))))
    if tex: [Image.fromarray(a).save(f"{TEX}/{NAME}_{q}.png") for a, q in zip(maps, "anr")]
    n0 = np.cumsum([0] + [len(p["V"]) for p in P_]); cat = lambda k: np.concatenate([p[k] for p in P_]); W = H.max4(cat("W")); o = np.argsort(-W, 1, "stable")[:, :4]; w = np.take_along_axis(W, o, 1); w /= w.sum(1, keepdims=True); w8 = np.floor(w * 255 + .5).astype(int); w8[:, 0] += 255 - w8.sum(1); o = np.where(w8 > 0, o, 0); q20 = lambda a: H._y(np.clip(a * 20, -1, 1)); U = cat("U")
    prims.append(dict(node="body", mat=NAME, idx=np.concatenate([p["F"] + k for p, k in zip(P_, n0)]), attr=dict(POSITION=H._y(cat("V")), NORMAL=H._y(cat("N")), TEXCOORD_0=np.stack([U[:, 0], 1 - U[:, 1]], -1), JOINTS_0=o.astype(np.uint8), WEIGHTS_0=w8.astype(np.uint8), _JAW=q20(cat("J")), _BLK=q20(cat("B")), _SML=q20(cat("S")), _FID=np.stack([0 * cat("I"), cat("I")], 1))))
    print("face and hands", len(prims[0]["idx"]), {k: v.round(3).tolist() for k, v in J.items() if k in ("neck", "hips", "chest", "armL", "handL", "thighL", "head")})
    bd, tr = suit(h, J, nk, gc); gc = streetwear(gc, J) if NAME in OWN else gc
    def wb(p):
        d_, k = tr.query(p, 6); w = 1 / (d_ + .004) ** 2; W = (bd.W[k] * w[..., None]).sum(1) / w.sum(1)[:, None]; return wide(W)
    prims += geo_prims(merge(gc), wb); merged = {}
    if NAME in OWN:
        def wh(p): k = np.clip((p[:, 2] - J["neck"][2] - .005) / .075, 0, 1); k = k * k * (3 - 2 * k); W = np.zeros((len(p), len(H.BONES))); W[:, H.BONES.index("head")] = k; W[:, H.BONES.index("chest")] = 1 - k; return wide(W)
        prims += geo_prims(hg, wh)
    for p in prims:
        if p["mat"] in merged and set(p["attr"]) == set(merged[p["mat"]]["attr"]): q = merged[p["mat"]]; q["idx"] = np.r_[q["idx"], p["idx"] + len(q["attr"]["POSITION"])]; q["attr"] = {k: np.concatenate([q["attr"][k], p["attr"][k]]) for k in q["attr"]}
        else: merged[p["mat"]] = p
    extra = []; import framehead as FH
    for n in FH.X: extra.append((n, "head" if n == "frame" else "hips", [0, 0, 1.]))
    RM.write_glb(f"{out}/{NAME}.glb", list(merged.values()), dict(name=NAME, joints={b: [round(float(q), 5) for q in J[b]] for b in H.BONES}, height=Q["h"]["height"], eye=[round(float(x), 5) for x in (J["eyeL"] + J["eyeR"]) / 2]), skins=H.skeleton(J, extra)); print({k: len(v["idx"]) for k, v in merged.items()}, "total", sum(len(v["idx"]) for v in merged.values()))


if __name__ == "__main__": main()
