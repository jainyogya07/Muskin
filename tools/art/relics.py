"""python tools/art/relics.py OUTDIR [names]   things of the later loops -> relics.glb. Weapons like in weapons.py: handle along +z (= +y in the game), origin = grip of the right hand, the striking side looks to +x.
garaj (hammer), garaj_chain, saans (sword), pole, ember, ash, form_torn, form, form_full, bell, cap, shoes, boot_l, boot_r, oldbook, strip. COLOR_0 = tint (sqrt) + baked occlusion"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, room as RM, human as H, weapons as WP, textures13 as T13
from kit import *
from carousel import ao, weld2
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
rn = np.random.default_rng(5); A = lambda *a: np.array(a, float); Y = H._y


def onsheet(g, n, u, v, pad=3):
    """uv 0..1 inside one picture of the relic sheet"""
    x0, y0, x1, y1 = T13.rect(n, pad); g.UV = np.stack([x0 + (x1 - x0) * np.clip(u, 0, 1), y0 + (y1 - y0) * np.clip(v, 0, 1)], -1).astype(np.float32); g.M[:] = "relic"; return g


def T3(F): return [t for f in F for t in ([[f[0], f[1], f[2]], [f[0], f[2], f[3]]] if len(f) == 4 else [f])]


def strapwind(z0, z1, a, b, turns, w=.021, th=.0016, mat="hide_t", seg=26, bend=lambda z: 0 * z):
    """a leather strap wound round a handle: slanted bands that lie a little on top of each other"""
    n = int(turns * seg); t = np.linspace(0, 1, n + 1); ph = t * turns * 2 * np.pi; zc = z0 + (z1 - z0) * t; q = np.array([-1., -.86, 0, .86, 1.]); lift = np.array([-.0004, th, th * 1.35, th, .0004]); z = zc[:, None] + q * w / 2; aa, bb = np.interp(z, *a), np.interp(z, *b); P = np.stack([bend(z) + (aa + lift) * np.cos(ph)[:, None], (bb + lift) * np.sin(ph)[:, None], z], -1); s = np.repeat((t * turns * 2 * np.pi * .019)[:, None], 5, 1); g = Geo(P, grid_faces(n + 1, 5), np.stack([np.repeat((q * w / 2)[None], n + 1, 0), s], -1) / .5, mat, 50); tr = g.V[g.F]; c = np.cross(tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0]); return g.flip() if (c[:, :2] * tr.mean(1)[:, :2]).sum() < 0 else g


def garaj():
    """hammer of the fair: forged head with carved clouds and one lightning, brass ropes, oak handle in a leather strap; a drop of the molten chain still hangs on it"""
    HZ = .545; g = []; k = 9                                                                 # head along x, half length .138
    X = A(-.138, -.1365, -.133, -.108, -.104, -.0985, -.094, .094, .0985, .104, .108, .133, .1365, .138); a = A(.047, .0510, .0535, .0545, .0530, .0475, .0465, .0465, .0475, .0530, .0545, .0535, .0510, .047); ch = .30
    def ring(x, h): c = h * ch; return np.array([[x, -h, -h + c], [x, -h, h - c], [x, -h + c, h], [x, h - c, h], [x, h, h - c], [x, h, -h + c], [x, h - c, -h], [x, -h + c, -h]])
    S = np.array([ring(x, h) for x, h in zip(X, a)]); body = []
    for i in range(len(X) - 1):
        for j in range(8):
            p, q, r_, s_ = S[i, j], S[i + 1, j], S[i + 1, (j + 1) % 8], S[i, (j + 1) % 8]; mid = 6 == i
            if mid and j % 2 == 0:                                                           # the four flat sides between the ropes: the carving. j 0 = front (-y), 2 = top, 4 = back, 6 = below
                nx, ny = 24, 10; u, v = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, ny + 1), indexing="ij"); P = (p[None, None] * (1 - u[..., None]) + q * u[..., None]) * (1 - v[..., None]) + (s_ * (1 - u[..., None]) + r_ * u[..., None]) * v[..., None]; f = Geo(P, grid_faces(nx + 1, ny + 1), np.zeros((nx + 1, ny + 1, 2)), "relic", 30); f = onsheet(f, "side" if j in (0, 4) else "top", (u if j in (0, 2) else 1 - u).ravel(), (v if j != 4 else 1 - v).ravel(), 6); n = np.cross(q - p, s_ - p); c = P.mean((0, 1)) - [0, 0, 0]; g.append((f if n @ (c * [0, 1, 1]) > 0 else f.flip()).mv(0, 0, HZ)); continue
            f = quad(p, q, r_, s_, "relic", 1, 1); n = np.cross(q - p, s_ - p); f = f if n @ ((p + r_) / 2 * [0, 1, 1]) > 0 else f.flip(); f = onsheet(f, "iron", (f.V[:, 0] + .14) / .56 + .5 * (j % 2), (f.V[:, 1 if j % 4 in (2, 3) else 2] + .06) / .12); f.crease = 24; g.append(f.mv(0, 0, HZ))
    for sx, n in ((-1, "face0"), (1, "face1")):                                              # striking faces, a little domed and beaten
        t = np.linspace(0, 1, 9); ph = np.linspace(0, 2 * np.pi, 41); o = S[0 if sx < 0 else -1]; oc = np.r_[o, o[:1]]; pr = np.stack([np.interp(ph, np.linspace(0, 2 * np.pi, 9), oc[:, k_]) for k_ in range(3)], -1); P = np.stack([np.repeat((sx * (.138 + .0035 * (1 - t ** 2)))[:, None], 41, 1), t[:, None] * pr[None, :, 1], t[:, None] * pr[None, :, 2]], -1); f = Geo(P, grid_faces(9, 41), np.zeros((9, 41, 2)), "relic", 40); f = onsheet(f, n, (P[..., 1] / .1 + .5).ravel(), (P[..., 2] / .1 + .5).ravel(), 4); tr = f.V[f.F]; f = f if (np.cross(tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0])[:, 0].sum() * sx) > 0 else f.flip(); g.append(f.mv(0, 0, HZ))
    for x in (-.0985, .0985):                                                                # brass rope round the neck
        c = ring(0, .0515); p = np.array([c[j] * (1 - t) + c[(j + 1) % 8] * t for j in range(8) for t in np.linspace(0, 1, 5)[:-1]]); p = np.r_[p, p[:1]]; p[:, 0] = x; f = tube(p, .0062, 10, "relic", closed=True, caps=False); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; u = u / u[-1]; nv = len(f.V) // len(p); f = onsheet(f, "rope", np.repeat(u, nv) if nv * len(p) == len(f.V) else (np.arctan2(f.V[:, 2], f.V[:, 1]) / 2 / np.pi + .5), np.tile(np.linspace(0, 1, nv), len(p)) if nv * len(p) == len(f.V) else .5 + 0 * f.V[:, 0]); g.append(f.mv(0, 0, HZ))
    # handle
    zz = A(-.215, -.205, -.17, -.05, .10, .30, .44, .62); ha = A(.0165, .0205, .0185, .0170, .0175, .0165, .0190, .0185); hb = ha * .80; z = np.linspace(-.215, .600, 44); bend = lambda q: .005 * np.sin((q + .2) * 5.); f = np.linspace(0, 2 * np.pi, 19)[:-1]; aa, bb = np.interp(z, zz, ha), np.interp(z, zz, hb); g.append(WP.loft(np.stack([np.stack([bend(z[i]) + aa[i] * np.cos(f), bb[i] * np.sin(f), np.full(18, z[i])], 1) for i in range(44)]), "oak_dark", .55))
    g.append(rbox(.040, .034, .012, .003, "oak_dark").mv(bend(.6), 0, .594)); g.append(rbox(.006, .040, .008, .001, "iron").mv(bend(.6), 0, .601))                       # the wedge
    g.append(strapwind(-.185, .175, (zz, ha), (zz, hb), 17.5, .0245, bend=bend))
    for zc in (-.187, .180): p = np.linspace(0, 6 * np.pi, 72); g.append(tube(np.stack([bend(zc) + (np.interp(zc, zz, ha) + .0024) * np.cos(p), (np.interp(zc, zz, hb) + .0024) * np.sin(p), zc + (p / 6 / np.pi - .5) * .0075], 1), .00125, 5, "thread", caps=False))
    for sy in (-1, 1):                                                                       # iron straps that hold the head
        zs = np.linspace(.310, .505, 9); w = np.interp(zs, [.31, .33, .505], [.004, .010, .0125]); y = sy * (np.interp(zs, zz, hb) + .0012); V = np.concatenate([np.stack([bend(zs) - w, y, zs], 1), np.stack([bend(zs) + w, y, zs], 1), np.stack([bend(zs) + w, y + sy * .0028, zs], 1), np.stack([bend(zs) - w, y + sy * .0028, zs], 1)]); m = 9; F = T3([[a_ * m + i, b_ * m + i, b_ * m + i + 1, a_ * m + i + 1] for a_, b_ in ((1, 2), (2, 3), (3, 0)) for i in range(8)] + [[0, m, 2 * m, 3 * m]]); q = Geo(V, F, V[:, [0, 2]] / .6, "iron", 30); q = q if sy < 0 else q.flip(); tr = q.V[q.F]; n = np.cross(tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0]); q = q if n[:, 1].sum() * sy > 0 else q.flip(); g.append(q)
        for zq in (.335, .400, .465): g.append(lathe([[0, 0], [.0048, 0], [.0044, .0016], [.0024, .0030], [0, .0034]][::1], 12, "brass").rot("x", 90 * -sy).mv(bend(zq), sy * (np.interp(zq, zz, hb) + .0036), zq))
    g.append(lathe([[.0205, .476], [.0235, .478], [.0245, .484], [.0235, .490], [.026, .494], [.0275, .4985]], 26, "brass").sc(1, .92, 1).mv(bend(.485), 0, 0))
    g.append(lathe([[0, -.246], [.010, -.245], [.0175, -.239], [.0215, -.229], [.0225, -.216], [.0205, -.206], [.0215, -.202], [.0205, -.198], [.0170, -.1965]], 26, "brass").mv(bend(-.2), 0, 0)); a_ = np.linspace(0, 2 * np.pi, 25); g.append(tube(np.stack([.0125 * np.cos(a_), 0 * a_, -.2560 + .0125 * np.sin(a_)], 1), .0022, 8, "iron", closed=True, caps=False)); g[-1].mv(bend(-.2), 0, 0)
    # what lightning left of the chain: one and a half links, run together, with drops
    lk = lambda t0, t1, n: np.array([[.0115 * np.cos(q), 0, .0205 * np.sign(np.sin(q)) * abs(np.sin(q)) ** .8] for q in np.linspace(t0, t1, n)]); l1 = tube(lk(.2, 2 * np.pi - .5, 22), np.r_[.0062, .0050, np.full(17, .0043), .0050, .0066, .0030], 9, "relic"); onsheet(l1, "iron", l1.V[:, 0] * 8 + .3, l1.V[:, 2] * 8 + .4); l2 = tube(lk(-.4, 3.0, 16), np.r_[.0075, .0055, np.full(12, .0043), .0052, .0020], 9, "relic"); onsheet(l2, "iron", l2.V[:, 0] * 8 + .6, l2.V[:, 2] * 8 + .4)
    g += [l1.rot("y", 14).mv(.098, -.0545, HZ - .070), l2.rot("z", 90).rot("x", 10).mv(.103, -.050, HZ - .101)]
    for x, y, z in ((.108, -.0535, HZ - .064), (.090, -.0540, HZ - .060)): d = lathe([[0, -.013], [.0022, -.0115], [.0034, -.0075], [.0024, -.002], [.0010, .004], [0, .007]], 9, "relic"); g.append(onsheet(d, "iron", d.V[:, 0] * 8 + .3, d.V[:, 2] * 8 + .4).mv(x, y, z))
    # a ribbon of the fair, bleached
    t = np.linspace(0, 1, 15); rb = lambda s, L, k_: np.stack([bend(-.2) + s * .010 + s * (.030 * t + .012 * np.sin(t * 5 + k_)), -.010 - .022 * t + .006 * np.sin(t * 7 + k_), -.262 - L * t], 1)
    for s, L, k_ in ((-1, .125, 0.), (1, .095, 1.8)): c = rb(s, L, k_); tw = .5 * np.sin(t * 4 + k_) + s * .3; d = np.stack([np.cos(tw), np.sin(tw), 0 * tw], 1) * .0085; V = np.stack([c - d, c, c + d], 1); q = Geo(V, grid_faces(15, 3), np.stack([np.repeat(A(0, .0085, .017)[None], 15, 0), np.repeat((t * L)[:, None], 3, 1)], -1) / .6, "ribbon", 60); g += [q, q.copy().flip()]
    kn = lathe([[0, -.007], [.006, -.005], [.0085, 0], [.006, .005], [0, .007]], 10, "ribbon").rot("y", 90).mv(bend(-.2), -.006, -.262); g.append(kn); return merge(g)


def garaj_chain():
    """the chain that holds the hammer on the machine until the third bell: round the head and the handle, with a lock"""
    import playground as PG
    q = np.linspace(0, 1, 90); sq = lambda a, h: np.stack([h * np.sign(np.cos(a)) * abs(np.cos(a)) ** .55, h * np.sign(np.sin(a)) * abs(np.sin(a)) ** .55], -1); s = sq(q * 2 * np.pi * 3, .066); p = np.c_[np.interp(q, [0, 1], [-.070, .070]), s[:, 0], .545 + s[:, 1]]; g = [PG._links(p, .030, .0040)]; g.append(PG._links(np.stack([.029 * np.cos(q * 25), .027 * np.sin(q * 25), .20 + .26 * q], 1), .030, .0038)); lk = merge([rbox(.052, .020, .046, .005, "brass"), tube(catmull([[-.017, 0, .020], [-.017, 0, .045], [0, 0, .060], [.017, 0, .045], [.017, 0, .020]], 4), .0042, 7, "iron"), lathe([[0, 0], [.004, 0], [.004, .001], [0, .001]], 8, "iron").rot("x", 90).mv(0, -.0105, 0)]); g.append(lk.mv(.02, -.042, .27)); return merge(g)


def saans():
    """the sword: a pole of steel beaten flat, a piece of a golden frame for the guard, red thread round the hand, and the blue coal of the Furnace-head in the pommel"""
    g = []; Z0, Z1 = .150, 1.060; n = 60; z = np.r_[np.linspace(Z0, Z0 + .06, 6)[:-1], np.linspace(Z0 + .06, Z1 - .11, 34)[:-1], Z1 - .11 + .11 * (1 - np.cos(np.linspace(0, np.pi / 2, 12)))]; t = (z - Z0) / (Z1 - Z0); hw = np.interp(t, [0, .05, .10, .5, .88, .95, .985, 1], [.0238, .0246, .0250, .0215, .0165, .0115, .0055, .0006]); th = np.interp(t, [0, .06, .5, .9, 1], [.0052, .0048, .0040, .0028, .0006]); fl = np.interp(t, [0, .035, .06, .76, .84, 1], [0, 0, 1, 1, 0, 0])
    q = A(-1, -.80, -.30, -.22, 0, .22, .30, .80, 1.); m = len(q)                                # across: edge, bevel, flat, groove, flat, bevel, edge
    for sy, nme in ((-1, "blade_f"), (1, "blade_b")):
        dy = np.stack([0 * z + .00025, th * .62, th, th - .0011 * fl, th - .0017 * fl, th - .0011 * fl, th, th * .62, 0 * z + .00025], 1); P = np.stack([q[None] * hw[:, None], sy * dy, np.repeat(z[:, None], m, 1)], -1); f = Geo(P, grid_faces(len(z), m), np.zeros((len(z), m, 2)), "relic", 16); u = np.repeat(((z - Z0) / .92)[:, None], m, 1); f = onsheet(f, nme, u.ravel(), (.5 + .5 * (P[..., 0] / .025 * (-1 if sy < 0 else 1))).ravel(), 2); tr = f.V[f.F]; nn = np.cross(tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0]); g.append(f if nn[:, 1].sum() * sy > 0 else f.flip())
    # the last turn of the pole above the guard: still round, still twisted, and beaten flat into the blade in one go
    zz = np.linspace(.078, .176, 34); ph = np.linspace(0, 2 * np.pi, 49); k = np.clip((zz - .098) / .070, 0, 1); k = (k * k * (3 - 2 * k))[:, None]; r = .0165 + .0017 * np.abs(np.sin(ph[None] * 4 + zz[:, None] * 90)) * (1 - k); c_, s_ = np.cos(ph)[None], np.sin(ph)[None]; hw_ = np.interp(zz, z, hw)[:, None] + .0004; th_ = np.interp(zz, z, th)[:, None] + .0005; bx = hw_ * np.sign(c_) * abs(c_) ** .9; by = np.sign(s_) * th_ * np.interp(abs(bx) / hw_, [0, .30, .80, 1], [1, 1, .62, .0]); P = np.stack([r * c_ * (1 - k) + bx * k, r * s_ * (1 - k) + by * k, np.repeat(zz[:, None], 49, 1)], -1); P[-1, :, :2] *= .93
    f = Geo(P, grid_faces(34, 49), np.zeros((34, 49, 2)), "relic", 38); f = onsheet(f, "skin", np.repeat(ph[None] / 2 / np.pi, 34, 0).ravel(), np.repeat((zz[:, None] - .078) / .14, 49, 1).ravel()); tr = f.V[f.F]; g.append(f if (np.cross(tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0])[:, :2] * tr.mean(1)[:, :2]).sum() > 0 else f.flip())
    # guard: the cross piece of the golden frame: moulding with beads, both ends broken out of their joint, wood shows
    pr = A((.0150, -.0165), (.0155, -.0105), (.0120, -.0085), (.0135, -.0045), (.0160, 0), (.0135, .0045), (.0120, .0085), (.0155, .0105), (.0150, .0165)); xs = np.linspace(-.098, .098, 33); drop = -.014 * (xs / .098) ** 2; wd = 1 + .16 * (xs / .098) ** 2
    for sy in (-1, 1): P = np.stack([np.repeat(xs[:, None], 9, 1), sy * pr[None, :, 0] * np.ones((33, 1)) * wd[:, None], .075 + drop[:, None] + pr[None, :, 1] * wd[:, None]], -1); f = Geo(P, grid_faces(33, 9), np.stack([np.repeat(np.linspace(0, 1, 9)[None] * .24 + .02, 33, 0), np.repeat(xs[:, None], 9, 1) / .24], -1), "carve_gold", 28); tr = f.V[f.F]; g.append(f if np.cross(tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0])[:, 1].sum() * sy > 0 else f.flip())
    for s in (-1, 1): P = np.stack([np.stack([xs, sy_ * pr[0 if s < 0 else -1, 0] * wd, .075 + drop + s * .0165 * wd], 1) for sy_ in (-1, 1)], 1); f = Geo(P, grid_faces(33, 2), P[..., :2] / .2, "cart_gold", 40); tr = f.V[f.F]; g.append(f if np.cross(tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0])[:, 2].sum() * s > 0 else f.flip())
    for s in (-1, 1):                                                                        # the broken ends
        e = quad([0, -.0168, -.0185], [0, .0168, -.0185], [0, .0168, .0185], [0, -.0168, .0185], "oak_h", 1, 1); g.append((e if s > 0 else e.flip()).mv(s * .0975, 0, .061))
        for k_ in range(34): L = rn.uniform(.004, .030) * rn.uniform(.5, 1); w = rn.uniform(.0014, .0034); y, zq = rn.uniform(-.0145, .0145), rn.uniform(-.016, .016); V = A((0, -w, -w * .7), (0, w, -w * .7), (0, w, w * .7), (0, -w, w * .7), (L, rn.uniform(-.0015, .0015), rn.uniform(-.0015, .0015))); q_ = Geo(V, [[0, 4, 1], [1, 4, 2], [2, 4, 3], [3, 4, 0]], np.stack([V[:, 1] + y, V[:, 0]], 1) / .35, "oak_h", 20); q_ = q_ if s > 0 else q_.sc(-1, 1, 1).flip(); g.append(q_.mv(s * .0965, y, .061 + zq))
        g += [lathe([[0, -.0040], [.0052, -.0026], [.0060, 0], [.0052, .0026], [0, .0040]], 12, "brass").rot("x", 90).mv(s * x, sy_ * .0165, .075 - .014 * (x / .098) ** 2) for x in (.030, .052, .074) for sy_ in (-1, 1)]
    for sy in (-1, 1): g += [lathe([[0, .0095], [.0050, .0090], [.0095, .0062], [.0112, .0020], [.0112, 0]][::-1], 20, "garnet").rot("x", 90 if sy < 0 else -90).mv(0, sy * .0175, .075), tube(np.stack([.0125 * np.cos(ph), 0 * ph + sy * .0180, .075 + .0125 * np.sin(ph)], 1), .0021, 7, "brass", closed=True, caps=False)] + [lathe([[0, -.0020], [.0021, 0], [0, .0020]], 7, "brass").mv(.0165 * np.cos(a), sy * .0168, .075 + .0165 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 13)[:-1]]
    # grip: leather below, red thread (the one from her) round it, brass rings
    za = A(-.125, -.10, -.04, .02, .058); ga = A(.0125, .0150, .0165, .0152, .0145); g.append(lathe(list(zip(ga * .97, za)), 22, "hide_k").sc(1, .86, 1)); p = np.linspace(0, 1, 40 * 22 + 1); a = p * 34 * 2 * np.pi; zq = -.118 + p * .170; ra = np.interp(zq, za, ga) + .0008; cd = tube(np.stack([ra * np.cos(a), .86 * ra * np.sin(a), zq], 1), .00262, 6, "knit_red", caps=False); cd.UV = np.stack([cd.UV[:, 0] / max(cd.UV[:, 0].max(), 1e-6) * 2 / 14, cd.UV[:, 1] / max(cd.UV[:, 1].max(), 1e-6) * 34 * .1 / .0055 / 18], -1).astype(np.float32); g.append(cd); r2 = ra[::3] + .0024; g.append(tube(np.stack([r2 * np.cos(-a[::3] * .2), .86 * r2 * np.sin(-a[::3] * .2), zq[::3]], 1), .0013, 5, "thread", caps=False))
    for zc, r_ in ((.0585, .0175), (-.1265, .0158)): g.append(lathe([[r_ * .8, -.0052], [r_, -.0045], [r_ * 1.12, 0], [r_, .0045], [r_ * .8, .0052]], 24, "brass").mv(0, 0, zc))
    # pommel: the coal in four claws of brass
    co = coal(.0225, 3).sc(1, .94, 1.08).mv(0, 0, -.158); g.append(co)
    for k_ in range(4): a = k_ * np.pi / 2 + .5; d = A(np.cos(a), np.sin(a), 0); g.append(tube(catmull([d * .013 + [0, 0, -.129], d * .0225 + [0, 0, -.137], d * .0268 + [0, 0, -.155], d * .0215 + [0, 0, -.174], d * .0125 + [0, 0, -.180]], 5), np.interp(np.linspace(0, 1, 21), [0, .2, .8, 1], [.0034, .0031, .0024, .0008]), 8, "brass"))
    g.append(lathe([[.006, -.136], [.0135, -.1345], [.0145, -.1300], [.0135, -.1270]], 20, "brass")); return merge(g)


def coal(r, seed, sub=4):
    """a lump of coal, broken faces, uv from three sides so that no seam is seen"""
    import bmesh
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1.); V = np.array([v.co for v in b.verts]); F = np.array([[v.index for v in f.verts] for f in b.faces]); b.free(); q = np.random.default_rng(seed); d = np.ones(len(V))
    for _ in range(26): n = unit(q.normal(size=3)); h = q.uniform(.74, 1.0); s = V @ n; d = np.minimum(d, np.where(s > .05, h / np.maximum(s, .05), 9))       # cut by planes: broken faces
    P = V * d[:, None]; P *= 1 + .020 * np.sin(P @ (q.normal(size=3) * 9))[:, None] + .012 * np.sin(P @ (q.normal(size=3) * 23))[:, None]; P *= r; Fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); ax = np.abs(Fn).argmax(1); T_ = P[F]; uv = np.zeros((len(F), 3, 2)); 
    for k in range(3): m = ax == k; o = [i for i in range(3) if i != k]; uv[m] = T_[m][..., o] / (2.5 * r) + .5
    g = Geo(T_.reshape(-1, 3), np.arange(len(F) * 3).reshape(-1, 3), uv.reshape(-1, 2), "relic", 34); return onsheet(g, "coal", uv[..., 0].ravel(), uv[..., 1].ravel(), 8)


def ember():
    """what he took out of his chest, about a fist"""
    return coal(.050, 9, 5).sc(1.12, 1, .92).mv(0, 0, .040)


def ash():
    """the heap he becomes: ash with small dead coals. Rings instead of a square grid, so that the edge runs out softly"""
    import nature as NA
    m, n = 30, 81; t = np.linspace(0, 1, m) ** 1.15; a = np.linspace(0, 2 * np.pi, n); ca, sa = np.cos(a), np.sin(a); rim = .92 + .26 * NA.fbm2(ca * 1.6 + 5, sa * 1.6, 3, 1.2, 3) + .07 * NA.fbm2(ca * 9, sa * 9, 5, 1.2, 3); r = t[:, None] * rim[None]; x, y = r * ca, r * sa
    h = .115 * np.exp(-(r / .34) ** 2) + .046 * np.exp(-(r / .60) ** 2) + (.016 * NA.fbm2(x * 7, y * 7, 9, 1, 3) + .006 * NA.fbm2(x * 21, y * 21, 11, 1, 2)) * np.clip((1 - t[:, None]) / .25, 0, 1); h = h * np.clip((1 - t[:, None]) / .12, 0, 1) ** .6 - .0015 * t[:, None]; h[0] = h[0].mean()
    f = Geo(np.stack([x * .42, y * .36, h], -1), grid_faces(m, n), np.zeros((m, n, 2)), "relic", 179); tr = f.V[f.F]; f = f if np.cross(tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0])[:, 2].sum() > 0 else f.flip(); g = [onsheet(f, "ash", (x / 2.6 + .5).ravel(), (y / 2.6 + .5).ravel(), 6)]
    for k in range(9): a, q = rn.uniform(0, 7), rn.uniform(.10, .28); g.append(coal(rn.uniform(.010, .024), 20 + k, 2).rot("z", rn.uniform(0, 360)).mv(np.cos(a) * q, np.sin(a) * q * .85, .012 + .05 * np.exp(-(q / .2) ** 2)))
    return merge(g)


def pole():
    """the middle of the Carousel, 1.28 m of bright twisted steel, a flange with torn bolts at one end"""
    zz = np.linspace(-.64, .62, 190); ph = np.linspace(0, 2 * np.pi, 37); r = .0195 + .0030 * np.abs(np.sin(ph[None] * 3 + zz[:, None] * 17)) ** .8; P = np.stack([r * np.cos(ph), r * np.sin(ph), np.repeat(zz[:, None], 37, 1)], -1); f = Geo(P, grid_faces(190, 37), np.zeros((190, 37, 2)), "relic", 50); f = onsheet(f, "skin", np.repeat(ph[None] / 2 / np.pi, 190, 0).ravel(), np.abs(((zz[:, None] * 2.6) % 2) - 1).repeat(37, 1).ravel()); tr = f.V[f.F]; f = f if (np.cross(tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0])[:, :2] * tr.mean(1)[:, :2]).sum() > 0 else f.flip(); g = [f]
    g += [lathe([[.019, .600], [.0245, .604], [.0255, .612], [.0245, .620], [.028, .624], [.029, .632], [.024, .640], [.012, .645], [0, .646]], 28, "brass"), lathe([[0, -.655], [.046, -.655], [.048, -.652], [.048, -.644], [.046, -.641], [.030, -.639], [.026, -.630], [.0245, -.612], [.020, -.608]], 32, "steel_k")]
    for k in range(4): a = k * np.pi / 2 + .4; L = rn.uniform(.010, .030); g += [tube([[.037 * np.cos(a), .037 * np.sin(a), -.655 - L], [.037 * np.cos(a), .037 * np.sin(a), -.63]], .0036, 8, "iron"), lathe([[0, 0], [.0072, 0], [.0072, .005], [.0050, .006], [0, .006]], 6, "iron").mv(.037 * np.cos(a), .037 * np.sin(a), -.641)]
    return merge(g)


# ------------------------------------------------------------------ papers, shoes, small things
def page(n, w, h, seed, curl=.010, u0=0., v0=0., u1=1., v1=1., mask=None, nx=26, ny=36):
    """a sheet that was folded and opened again; lies in the xy plane, top to +y. Both sides"""
    u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny), indexing="ij"); q = np.random.default_rng(seed); f = lambda t, c: np.abs(t - c); z = curl * (.9 * f(u, .5) + .7 * (f(v, .333) - .5 * f(v, .667)) + .35 * np.sin(u * 5 + v * 3 + q.uniform(0, 6)) * .3 + .8 * (u * v) ** 3 + .5 * ((1 - u) * (1 - v)) ** 4); z -= z.min(); x0, y0, x1, y1 = T13.forect(n); U = np.stack([x0 + (x1 - x0) * (u0 + (u1 - u0) * u), y0 + (y1 - y0) * (v0 + (v1 - v0) * v)], -1); P = np.stack([(u - .5) * w, (v - .5) * h, z], -1)
    if mask is not None: P, U = mask(P, U, u, v)
    F = grid_faces(nx, ny); a = Geo(P, F, U, "forms", 70); a = a if np.cross(a.V[a.F[0, 1]] - a.V[a.F[0, 0]], a.V[a.F[0, 2]] - a.V[a.F[0, 0]])[2] > 0 else a.flip(); bx = T13.forect("back"); b = a.copy().flip(); t = (b.V[:, :2] - a.V[:, :2].min(0)) / np.ptp(a.V[:, :2], axis=0); b.UV = np.stack([bx[0] + (bx[2] - bx[0]) * (1 - t[:, 0]), bx[1] + (bx[3] - bx[1]) * t[:, 1]], -1).astype(np.float32); b.V = b.V - [0, 0, .00025]; return merge([a, b])


def form(): return page("empty", .210, .297, 3)
def form_full(): return page("full", .210, .297, 5, .007)
def drawing(): return page("drawing", .210, .200, 8, .012, nx=28, ny=26)


def form_torn():
    """the piece from the belly of the Carousel: only the time can be read"""
    q = np.random.default_rng(12); e = lambda n, a: np.cumsum(q.normal(0, a, n)) * .6 + q.normal(0, a * .8, n)
    nx, ny = 60, 22; top, bot, rt = e(nx, .010), e(nx, .013), e(ny, .010); top -= top.mean(); bot -= np.linspace(bot[0], bot[-1] - .10, nx)
    def m(P, U, u, v):
        v_ = v * (1 + top[:, None]) + (1 - v) * bot[:, None] * -1; u_ = u * (1 + rt[None] - .06 * v); w = np.stack([(u_ - .5) * .196, (v_ - .5) * .0386, P[..., 2] * .8 + .004 * np.sin(u * 7)], -1); x0, y0, x1, y1 = T13.forect("empty"); a, b = .03 + .92 * u_, 1 - (.415 - .130 * v_); return w, np.stack([x0 + (x1 - x0) * a, y0 + (y1 - y0) * b], -1)
    return page("empty", .196, .0386, 9, .010, mask=m, nx=nx, ny=ny)


def oldbook():
    """the book of the old man, open: the left side is full, the right side is empty"""
    w, h = .165, .235; g = []; t = np.linspace(0, 1, 26); zf = lambda t, H: H * (1 - np.exp(-t / .07)) * (1 - .30 * t ** 2) + .003
    for s, H, n in ((-1, .024, "written"), (1, .034, "back")):
        x = s * (.003 + t * w); z = zf(t, H); v = np.linspace(0, 1, 5); P = np.stack([np.repeat(x[:, None], 5, 1), np.repeat(((v - .5) * h)[None], 26, 0), np.repeat(z[:, None], 5, 1)], -1); x0, y0, x1, y1 = T13.forect(n, 8 if n == "written" else 4); uu = 1 - t if s < 0 else t; k = (0, 1) if n == "written" else (.52, .98); vk = (0, 1) if n == "written" else (.36, .64); U = np.stack([np.repeat((x0 + (x1 - x0) * (k[0] + (k[1] - k[0]) * uu))[:, None], 5, 1), np.repeat((y0 + (y1 - y0) * (vk[0] + (vk[1] - vk[0]) * v))[None], 26, 0)], -1); f = Geo(P, grid_faces(26, 5), U, "forms", 60); g.append(f if np.cross(f.V[f.F[0, 1]] - f.V[f.F[0, 0]], f.V[f.F[0, 2]] - f.V[f.F[0, 0]])[2] > 0 else f.flip())
        for yy, sy in ((-h / 2, -1), (h / 2, 1)):                                           # edges of the leaves
            P = np.stack([np.stack([x, 0 * x + yy, 0 * x + .004], 1), np.stack([x, 0 * x + yy, z], 1)], 1); f = Geo(P, grid_faces(26, 2), P[..., [0, 2]] / .3, "paper", 60); tr = f.V[f.F]; g.append(f if np.cross(tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0])[:, 1].sum() * sy > 0 else f.flip())
        e = quad([x[-1], -h / 2, .004], [x[-1], h / 2, .004], [x[-1], h / 2, z[-1]], [x[-1], -h / 2, z[-1]], "paper", 1, 1); g.append(e if s > 0 else e.flip()); g.append(rbox(w + .012, h + .014, .0042, .0016, "hide_t").rot("y", 0).mv(s * (w / 2 + .008), 0, .0021))
        for k_ in (5, 11, 18): zz = zf(t, H) + .0009 + .0006 * k_ / 10; P = np.stack([np.stack([s * (.003 + t[-9:] * (w + .0015 * (k_ % 3))), 0 * t[-9:] + y_, zz[-9:] + .0016 * np.linspace(0, 1, 9) ** 2 * (k_ % 4)], 1) for y_ in (-h / 2 + .001, h / 2 - .001)], 1); f = Geo(P, grid_faces(9, 2), P[..., :2] / .3, "paper", 60); f = f if np.cross(f.V[f.F[0, 1]] - f.V[f.F[0, 0]], f.V[f.F[0, 2]] - f.V[f.F[0, 0]])[2] > 0 else f.flip(); f.V[:, 2] -= .0011 * k_ / 10; g += [f.copy().flip()]
    g.append(rbox(.020, h + .014, .005, .002, "hide_t").mv(0, 0, .0022)); rb = catmull([[.012, h / 2 - .004, .026], [.010, 0, .021], [.006, -h / 2 + .01, .022], [.010, -h / 2 - .016, .008], [.022, -h / 2 - .052, .001]], 6); g.append(ribbon(rb, .0045, "ribbon")); return merge(g)


def ribbon(p, w, mat, up=(0, 0, 1)):
    p = np.asarray(p, float); d = np.gradient(p, axis=0); s = np.cross(d, up); s /= np.linalg.norm(s, axis=1, keepdims=True) + 1e-9; V = np.stack([p - s * w, p + s * w], 1); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; f = Geo(V, grid_faces(len(p), 2), np.stack([np.repeat(A(0, 2 * w)[None], len(p), 0), np.repeat(l[:, None], 2, 1)], -1) / .6, mat, 60); return merge([f, f.copy().flip()])


def bell():
    """bell of the red cycle, torn off with its clamp"""
    g = [lathe([[.0300, .0100], [.0312, .0112], [.0305, .0165], [.0275, .0235], [.0215, .0290], [.0130, .0322], [.0050, .0332], [0, .0333]], 40, "silver_p"), lathe([[.0275, .0118], [.0285, .0095], [.0300, .0100]], 40, "silver_p"), lathe([[0, .0000], [.0265, .0000], [.0280, .0012], [.0282, .0085], [.0262, .0100], [0, .0102]], 40, "enamel_r"), lathe([[0, .0325], [.0052, .0325], [.0056, .0345], [.0040, .0372], [0, .0380]], 14, "brass")]
    g += [tube(catmull([[.012, -.020, .005], [.022, -.030, .006], [.036, -.036, .008], [.046, -.033, .010]], 5), np.interp(np.linspace(0, 1, 16), [0, .8, 1], [.0024, .0028, .0036]), 8, "steel_k"), lathe([[0, -.002], [.0075, -.0015], [.0080, .0008], [.0060, .0024], [0, .0028]], 14, "steel_k").mv(.049, -.032, .0105)]
    a = np.linspace(-2.6, 2.6, 26); c = np.stack([.0135 * np.sin(a), 0 * a, -.0150 + .0135 * np.cos(a)], 1); V = np.stack([c + [0, y, 0] for y in (-.006, .006)], 1); f = Geo(V, grid_faces(26, 2), V[..., :2] / .4, "steel_k", 50); f2 = f.copy().flip(); f2.V = f2.V * [.90, 1, .90] + [0, 0, -.0015]; g += [f, f.copy().flip(), rbox(.010, .010, .005, .001, "steel_k").mv(0, 0, -.001), tube([[-.010, 0, -.030], [.012, 0, -.032]], .0016, 7, "iron")]; return merge(g)


def cap():
    import story as ST
    return ST.party_hat(seed=0)


_SH = {}
def shoe(k, s=1., side=0):
    """leather shoe of the MakeHuman set with rounder geometry. side 0 left, 1 right; heel at the origin, toe to +y"""
    import mh, bmesh
    if not _SH:
        B = mh.Body(1., 35., height=.6); d = B.wear("shoes_shoes01"); l = mh.loose(d["F"], len(d["V"])); parts = []
        for p in range(l.max() + 1):
            f = l == p; V = d["V"][np.unique(d["F"][f])]
            if np.ptp(V[:, 1]) > .2: parts.append((V[:, 0].mean(), f))
        parts.sort(key=lambda q: -q[0])                                                     # +x = left foot (looks to -y)
        for i, (_, f) in enumerate(parts[:2]):
            F, U = d["F"][f], d["U"][f]; u, inv = np.unique(F, return_inverse=True); inv = inv.reshape(-1, 4); me = bpy.data.meshes.new("s"); q = [tuple(dict.fromkeys(x)) for x in inv.tolist()]; me.from_pydata(d["V"][u].tolist(), [], q); uv = me.uv_layers.new(name="u"); k_ = 0
            for fi, x in enumerate(inv.tolist()):
                seen = {}
                for c, vi in enumerate(x): seen.setdefault(vi, U[fi, c])
                for vi in dict.fromkeys(x): uv.data[k_].uv = d["UV"][seen[vi]]; k_ += 1
            me.update(); o = bpy.data.objects.new("s", me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = 1; m.uv_smooth = "PRESERVE_BOUNDARIES"; e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); T_ = np.array([t.loops for t in e.loop_triangles]); vi = np.array([x.vertex_index for x in e.loops]); co = np.array([v.co for v in e.vertices]); uvs = np.array([x.uv for x in e.uv_layers[0].data]); Vv = co[vi]; Vv = Vv * [-1, -1, 1]                   # toe to +y
            lo, hi = Vv.min(0), Vv.max(0); Vv = Vv - [(lo[0] + hi[0]) / 2, lo[1], lo[2]]; bpy.data.objects.remove(o); _SH[i] = (Vv, T_, uvs)
    V, F, U = _SH[side]; return Geo(V * s, F, U, "shoe_" + k, 60)


def boot_l(): return shoe("k", 1.02, 0)
def boot_r(): return shoe("k", 1.02, 1)
def shoes(): return merge([shoe("b", .56, 0).rot("z", 12).mv(-.055, 0, 0), shoe("b", .56, 1).rot("x", 86).rot("z", -64).mv(.085, .015, .034)])


def key_fly():
    """his keys: teeth, rain, knives"""
    import suite as SU
    g = SU.key(.13, 1); g.V -= (g.V.min(0) + g.V.max(0)) / 2; return g


def shards():
    """the axe breaks like glass: 15 pieces that fit together. dict axe_s0 ..."""
    import bmesh
    g = WP.axe(); mats = list(dict.fromkeys(g.M.tolist())) + ["shard"]; b0 = bmesh.new(); vs = [b0.verts.new(v) for v in g.V.astype(float)]; b0.verts.ensure_lookup_table(); uvl = b0.loops.layers.uv.new("u")
    for f, m in zip(g.F, g.M):
        try: q = b0.faces.new([vs[i] for i in f])
        except ValueError: continue
        q.material_index = mats.index(m)
        for lp, i in zip(q.loops, f): lp[uvl].uv = g.UV[i]
    bmesh.ops.remove_doubles(b0, verts=b0.verts, dist=1e-6); q = np.random.default_rng(4); C = np.r_[np.stack([q.uniform(-.008, .008, 8), q.uniform(-.006, .006, 8), np.linspace(-.17, .42, 8) + q.uniform(-.02, .02, 8)], 1), np.stack([A(-.03, .01, .05, .09, .115, .07, .10), q.uniform(-.004, .004, 7), A(.50, .52, .475, .53, .49, .445, .435)], 1)]; out = {}
    for i, c in enumerate(C):
        b = b0.copy()
        for j, e in enumerate(C):
            if i == j: continue
            n = e - c; mid = (c + e) / 2; tw = np.cross(n, q.normal(size=3)) * 0; geom = b.verts[:] + b.edges[:] + b.faces[:]
            if not geom: break
            r = bmesh.ops.bisect_plane(b, geom=geom, dist=1e-6, plane_co=mid, plane_no=n + tw, clear_outer=True); ed = [x for x in r["geom_cut"] if isinstance(x, bmesh.types.BMEdge)]
            if ed:
                try: r = bmesh.ops.edgenet_fill(b, edges=ed, mat_nr=len(mats) - 1)
                except Exception: pass
        bmesh.ops.triangulate(b, faces=b.faces[:]); b.verts.index_update(); ul = b.loops.layers.uv.active; V, F, U, M = [], [], [], []
        for f in b.faces:
            k = len(V)
            for lp in f.loops: V.append(tuple(lp.vert.co)); U.append(tuple(lp[ul].uv))
            F.append([k, k + 1, k + 2]); M.append(mats[f.material_index])
        b.free()
        if not F: continue
        s = Geo(np.array(V), F, np.array(U), "iron", 32); s.M = np.array(M, dtype=object); out[f"axe_s{len(out)}"] = s
    return out


def strip():
    """a cut of the old film, a little rolled, to hold against the light; the last picture (node strip_eye) is black with one white dot"""
    t = np.linspace(0, 1, 40); L = .230; w = .035; x = (t - .5) * L; z = .012 * (2 * t - 1) ** 2 + .004 * np.sin(t * 5); P = np.stack([np.stack([x, 0 * x + y, z], 1) for y in (-w / 2, w / 2)], 1); f = Geo(P, grid_faces(40, 2), np.stack([np.repeat(A(0, 1)[None], 40, 0), np.repeat((t * L / .19)[:, None], 2, 1)], -1), "film", 60); return f if np.cross(f.V[f.F[0, 1]] - f.V[f.F[0, 0]], f.V[f.F[0, 2]] - f.V[f.F[0, 0]])[2] > 0 else f.flip()


L_ = dict(garaj=garaj, garaj_chain=garaj_chain, saans=saans, ember=ember, ash=ash, pole=pole, form=form, form_full=form_full, form_torn=form_torn, drawing=drawing, oldbook=oldbook, bell=bell, cap=cap, shoes=shoes, boot_l=boot_l, boot_r=boot_r, key_fly=key_fly, strip=strip, shards=shards)


def build(names, out):
    import time
    PR = []; W = []; E = {}
    for i, n in enumerate(names):
        t0 = time.time(); g = L_[n]()
        if isinstance(g, dict): E.update(g); continue
        E[n] = g
    names = list(E)
    for i, n in enumerate(names):
        t0 = time.time(); g = E[n]; g.crease = np.broadcast_to(g.crease, (len(g.F),)); g.L = np.zeros((len(g.V), 2), np.float32); lo, hi = g.V.min(0), g.V.max(0); print(f"{n:12s} {g.tris:6d} tris {(hi - lo).round(3)} {time.time() - t0:.1f}s", flush=True)
        for m in dict.fromkeys(g.M.tolist()): q = g.copy(); q.crease = np.broadcast_to(q.crease, (len(q.F),)); q.keep(g.M == m); c = np.ones((len(q.V), 3)); W.append((n, m, weld2(q, c, None)))
    off = {n: A(3. * i, 0, 3.) for i, n in enumerate(names)}; P = np.concatenate([w["P"] + off[n] + w["N"] * 1e-4 for n, _, w in W]); k = np.cumsum([0] + [len(w["P"]) for *_, w in W]); F = np.concatenate([w["F"] + a for (*_, w), a in zip(W, k)]); O = np.clip(ao(P, F, 48), 0, 1) ** .9
    for (n, m, w), a in zip(W, k): PR.append(dict(node=n, mat=m, attr=dict(POSITION=Y(w["P"]), NORMAL=Y(w["N"]), TEXCOORD_0=np.stack([w["UV"][:, 0], 1 - w["UV"][:, 1]], -1), COLOR_0=(np.c_[np.sqrt(np.clip(w["C"], 0, 1)), O[a:a + len(w["P"])]] * 255 + .5).astype(np.uint8)), idx=w["F"]))
    RM.write_glb(out, PR, dict(name="relics", baked=1)); print("total", sum(len(p["idx"]) for p in PR))


if __name__ == "__main__": os.makedirs(sys.argv[1], exist_ok=True); build(sys.argv[2:] or list(L_), sys.argv[1] + "/relics.glb")
