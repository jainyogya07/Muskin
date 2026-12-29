"""python corridor.py corridor OUTDIR [--quick|--mid]   the way inside the walls.
B: x -2.91..-2.17, y 3.9..11.2, h 2.4 (behind the hall's west wall). A: x -10.9..-2.91, y 10.1..11.2 (longer inside than the house is outside: intended).
Groups: 0,1,2 = the bulb in corridor A at three places of its swing (the game cross-fades), 3 = light through cracks from the hall, 4 = hand prints, 5 = the open yard door"""
import sys, os
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from scipy import ndimage as nd
from kit import *
from room import *
import props as P, props_bedroom as B, house as H
from bedroom import fbm

TILE.update(brick=1.75, lath=1.5, plaster=2.2, handprint=1.0, chalkcard=1.0)
BX0, BX1, BY0, BY1, HB = -2.91, -2.17, 3.9, 11.2, 2.4
AX0, AY0, AY1 = -10.9, 10.1, 11.2
SWING = .42; BULB = (-6.6, 10.65, 1.78)


def bumpy(a, b, h, mat, seed, cid, wl, amp=.018, step=.13, z0=0.0, ops=(), off=0.0):
    """rough wall from x=a to x=b in wall coordinates, displaced; ops = holes (x0, x1, z0, z1) on the grid"""
    xs = np.unique(np.round(np.r_[np.linspace(a, b, max(2, int((b - a) / step) + 1)), [q for o in ops for q in o[:2]]], 4)); zs = np.unique(np.round(np.r_[np.linspace(z0, h, max(2, int((h - z0) / step) + 1)), [q for o in ops for q in o[2:4] if z0 < q < h]], 4)); X, Z = np.meshgrid(xs, zs, indexing="ij"); f = fbm(X.shape, 1, 6, seed) * amp; f[0] = f[-1] = 0
    g = Geo(np.stack([X, Z, f], -1), grid_faces(len(xs), len(zs)), np.stack([X + off, Z], -1) / TILE[mat], mat, 80); c = g.V[g.F].mean(1); k = np.ones(len(c), bool)
    for o in ops: k &= ~((c[:, 0] > o[0]) & (c[:, 0] < o[1]) & (c[:, 1] > o[2]) & (c[:, 1] < o[3]))
    g.keep(k); return wl(g.chart(cid, lambda V: V[:, :2]))


def beam(p, q, w, d, seed=0, mat="wood_raw"):
    """rough sawn timber between two points: slightly twisted, chipped edges"""
    p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q - p); t = (q - p) / L; u = np.cross(t, [0, 0, 1.0]) if abs(t[2]) < .9 else np.array([1.0, 0, 0]); u /= np.linalg.norm(u); v = np.cross(t, u); n = max(3, int(L / .22)); rn = np.random.default_rng(seed); c = .06 * min(w, d)
    prof = np.array([[-w / 2 + c, -d / 2], [w / 2 - c, -d / 2], [w / 2, -d / 2 + c], [w / 2, d / 2 - c], [w / 2 - c, d / 2], [-w / 2 + c, d / 2], [-w / 2, d / 2 - c], [-w / 2, -d / 2 + c], [-w / 2 + c, -d / 2]]); s = np.linspace(0, L, n); V = np.zeros((n, 9, 3)); j = nd.gaussian_filter1d(rn.normal(0, 1, (n, 9, 2)), 1, axis=0) * .10 * min(w, d) * .5; j[:, 8] = j[:, 0]
    for i in range(n): r = prof + j[i]; V[i] = p + t * s[i] + r[:, :1] * u + r[:, 1:] * v
    per = np.r_[0, np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))]; o = rn.random(2) * 3; g = Geo(V, grid_faces(n, 9), np.stack([np.repeat(per[None], n, 0) + o[0], np.repeat(s[:, None], 9, 1) + o[1]], -1) / TILE[mat], mat, 30); e = V[n // 2].mean(0); f = V[g.F.ravel()[:0]] if False else None
    fn = np.cross(g.V[g.F[0, 1]] - g.V[g.F[0, 0]], g.V[g.F[0, 2]] - g.V[g.F[0, 0]]); 
    if fn @ (g.V[g.F[0]].mean(0) - (p + t * s[0])) < 0: g.flip()
    cap = lambda k, sg: (lambda W: Geo(np.r_[[W.mean(0)], W], np.stack([np.zeros(8, int), np.arange(1, 9), np.arange(2, 10)], -1)[:, :: sg], np.r_[[[.5, .5]], prof / TILE[mat] + .5], mat))(V[k]); return merge([g, cap(0, 1), cap(-1, -1)])


def laths(R, wl, a, b, z0, z1, seed, ops=(), mat="wood_raw"):
    """horizontal laths nailed over the studs, uneven gaps, plaster squeezed through as lumps"""
    rn = np.random.default_rng(seed); gs = []; keys = []; z = z0
    while z < z1 - .04:
        h = rn.uniform(.028, .040); seg = [(a, b)]
        for o in ops:
            if o[2] - .02 < z + h / 2 < o[3] + .02: seg = [q for s in seg for q in ((s[0], min(s[1], o[0])), (max(s[0], o[1]), s[1])) if q[1] - q[0] > .05]
        for s0, s1 in seg:
            x = s0
            while x < s1 - .02:
                e = min(s1, x + rn.uniform(.9, 1.9)); e = s1 if s1 - e < .25 else e; n = max(2, int((e - x) / .22)); t = np.linspace(x + .001, e - .001, n + 1); bow = rn.normal(0, .003) + .003 * np.sin(t * 5 + seed); tl = rn.normal(0, .0025); pr = [(-.5, 0), (-.5, .006), (-.42, .0075), (.42, .0075), (.5, .006), (.5, 0)]
                if rn.random() < .06: x = e; continue                                     # a lath fell off
                V = np.stack([np.stack([t, z + h / 2 + k * h + tl * (t - x) / (e - x), d + bow + .004], -1) for k, d in pr], 1); g = Geo(V, grid_faces(n + 1, 6), np.stack([V[..., 1] * 1.0 + rn.random(), V[..., 0] + rn.random()], -1), mat, 30); f = g.V[g.F]; nn = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); gs.append(g if nn[:, 2].sum() > 0 else g.flip())
                for q in np.arange(x + .1, e - .05, .11):
                    if rn.random() < .30: r = rn.uniform(.007, .016); k = lathe([[r, 0], [r * .9, r * .5], [r * .4, r * .85], [0, r * .9]], 7, "plaster").sc(1.9, .8, 1).rot("z", rn.uniform(-9, 9)).mv(q, z + h + .004, .004); keys.append(k)
                x = e
        z += h + rn.uniform(.006, .013)
    R.vert(wl(merge(gs)), "lath"); R.vert(wl(merge(keys)), "lath")


def card(cell, w, h, nx, ny, mat, k=6):
    x0, y0 = (cell % nx) / nx, 1 - (cell // nx + 1) / ny; g = quad([-w / 2, -h / 2, 0], [w / 2, -h / 2, 0], [w / 2, h / 2, 0], [-w / 2, h / 2, 0], mat, 3, 3); g.UV = np.stack([x0 + (g.V[:, 0] / w + .5) / nx, y0 + (g.V[:, 1] / h + .5) / ny], -1); return g


def plank_door(w, h):
    rn = np.random.default_rng(6); gs = []; n = 6
    for i in range(n): a = i * w / n; gs.append(fine(rbox(w / n - .004, h - rn.uniform(0, .01), .045, .004, "wood_raw", "y"), .25).mv(a + w / n / 2, h / 2, rn.normal(0, .0015)))
    for y in (.25, 1.05, h - .25): gs.append(fine(rbox(w - .06, .13, .03, .004, "wood_raw", "x"), .25).mv(w / 2, y, .036))
    gs.append(beam([.10, .33, .036], [w - .10, .98, .036], .11, .03, 3)); gs.append(tube([[.09, 1.13, .056], [.09, 1.15, .085], [.09, 1.27, .085], [.09, 1.29, .056]], .008, 7, "iron")); gs.append(rbox(.16, .05, .022, .003, "iron").mv(.10, 1.42, .055))
    for y in (.25, h - .25): gs.append(rbox(w * .7, .05, .006, .001, "iron", "x").mv(w - w * .35, y, .055))
    return merge(gs)


def corridor():
    R = Room("corridor", 2048); rn = np.random.default_rng(31); lb, la = BY1 - BY0, BX0 - AX0
    e = lambda y: BY1 - y
    BE = Wall([BX1, BY1, 0], [0, -1, 0], [-1, 0, 0]); BW = Wall([BX0, BY0, 0], [0, 1, 0], [1, 0, 0]); BS = Wall([BX1, BY0, 0], [-1, 0, 0], [0, 1, 0]); BN = Wall([BX0, BY1, 0], [1, 0, 0], [0, -1, 0])
    AN = Wall([AX0, AY1, 0], [1, 0, 0], [0, -1, 0]); AS = Wall([BX0, AY0, 0], [-1, 0, 0], [0, 1, 0]); AW = Wall([AX0, AY0, 0], [0, 1, 0], [1, 0, 0])
    pan, big = (e(4.85), e(4.05), 0, 2.0), (e(11.04), e(9.80), .34, 2.64); peep = e(7.6)
    # east side of B = back of the hall wall: dark boards behind, studs, laths
    R.lmap(bumpy(0, lb, HB, "plaster", 1, 0, BE, .012, ops=[pan, (big[0], big[1], .34, HB)])); st = [x for x in np.arange(.06, lb, .42) if not any(o[0] - .06 < x < o[1] + .06 for o in (pan, big))]
    ops = [(o[0] - .07, o[1] + .07, o[2] - .07, 9) for o in (pan, big)]; laths(R, BE, 0, lb, .03, HB - .02, 4, ops + [(peep - .035, peep + .035, 1.51, 1.59)])
    gs = [beam([x, 0, .030], [x + rn.normal(0, .01), HB, .030], .055, .055, i) for i, x in enumerate(st)]
    for o, sill in ((pan, 0), (big, 1)):
        for x in (o[0] - .035, o[1] + .035): gs.append(beam([x, 0, .028], [x, HB, .028], .07, .07, int(x * 100)))
        gs.append(beam([o[0] - .07, min(o[3] + .035, HB - .03), .028], [o[1] + .07, min(o[3] + .035, HB - .03), .028], .07, .07, 9)); 
        if sill: gs.append(beam([o[0] - .02, .31, .0], [o[1] + .02, .31, .0], .10, .06, 12))
    R.vert(BE(merge(gs)), "timber")
    for o in (pan, (big[0], big[1], .34, HB)):                                             # thickness of the wall: 27 cm of brick
        fc = lambda g, want: (lambda t: g if np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]).sum(0) @ np.array(want) > 0 else g.flip())(g.V[g.F])
        for x, w_ in ((o[0], [1, 0, 0]), (o[1], [-1, 0, 0])): g = quad([x, o[2], -.27], [x, o[2], 0], [x, o[3], 0], [x, o[3], -.27], "brick", 2, 8); g.UV = np.stack([g.V[:, 2], g.V[:, 1]], -1) / 1.75; R.vert(BE(fc(g, w_)))
        for y, w_ in ((o[2], [0, 1, 0]), (o[3], [0, -1, 0])): g = quad([o[0], y, 0], [o[1], y, 0], [o[1], y, -.27], [o[0], y, -.27], "wood_raw", 6, 2); R.vert(BE(fc(g, w_)))
    rag = lambda x, w, l, s: (lambda q: Geo(np.stack([x + (q[0] - .5) * w * (1 - .5 * q[1] ** 2) + .02 * np.sin(q[1] * 7 + s), 2.30 - q[1] * l, .012 + .02 * np.sin(q[0] * 9 + s) * q[1] + .03 * q[1] ** 2], -1), grid_faces(8, 16), q.transpose(1, 2, 0) * [w, l] / 1.0, "linen", 80))(np.array(np.meshgrid(np.linspace(0, 1, 8), np.linspace(0, 1, 16), indexing="ij")))
    R.vert(BE(merge([rag(big[0] + .10, .20, .85, 1), rag(big[0] + .30, .16, .42, 3), rag(big[1] - .12, .24, 1.15, 5)])), "rag")
    # peep hole: worn ring and a picture plane that the game fills
    R.vert(BE(lathe([[.0135, -.02], [.0135, .034], [.017, .039], [.026, .040], [.034, .034], [.036, .020]], 18, "wood_raw").mv(peep, 1.55, 0)), "timber"); R.vert(BE(lathe([[0, 0], [.0135, 0]], 18, "canvas").mv(peep, 1.55, .022)), "peep", BE(Geo([[peep, 1.55, .022]], [[0, 0, 0]], [[0, 0]])).V[0])
    # west and end walls of B: brick with plaster rests
    R.lmap(bumpy(0, AY0 - BY0, HB, "brick", 5, 1, BW, .022)); R.lmap(bumpy(0, BX1 - BX0, HB, "brick", 6, 2, BS, .015)); R.lmap(bumpy(0, BX1 - BX0, HB, "brick", 7, 3, BN, .015, off=.8))
    # corridor A: brick north, lath and plaster south
    R.lmap(bumpy(0, la, HB, "brick", 8, 4, AN, .026, off=1.3)); R.lmap(bumpy(0, la, HB, "lath", 9, 5, AS, .014, off=.4)); do = (.08, 1.02, 0, 2.05); R.lmap(bumpy(0, AY1 - AY0, HB, "brick", 10, 6, AW, .012, ops=[do]))
    R.vert(AS(merge([beam([x, 0, .025], [x + rn.normal(0, .012), HB, .025], .09, .06, 40 + i) for i, x in enumerate(np.arange(.10, la, 1.12))] + [beam([.0, 1.22, .028], [la * .55, 1.25, .028], .06, .05, 60)])), "timber")
    # floor: boards with gaps; ceiling: joists and boards
    def boards(x0, x1, y0, y1, along, z, c, seed, w=.17, up=True):
        r2 = np.random.default_rng(seed); gs = []; a0, a1, b0, b1 = (x0, x1, y0, y1) if along == "x" else (y0, y1, x0, x1); b = b0
        while b < b1 - .01:
            e_ = min(b1, b + w * r2.uniform(.85, 1.15)); a = a0
            while a < a1 - .01:
                f = min(a1, a + r2.uniform(1.3, 2.4)); f = a1 if a1 - f < .5 else f; h = z + r2.normal(0, .003); m = max(2, int((f - a) / .5)); A = np.linspace(a + .002, f - .002, m + 1); pr = [(b + .003, -.02), (b + .003, -.002), (b + .008, 0), ((b + e_) / 2, -.0015), (e_ - .008, 0), (e_ - .003, -.002), (e_ - .003, -.02)]
                V = np.stack([np.stack([A, np.full(m + 1, q), np.full(m + 1, h + (d if up else -d))], -1) for q, d in pr], 1); uv = np.stack([V[..., 1] + r2.random() * 3, V[..., 0] + r2.random() * 3], -1) / 1.0
                if along != "x": V = V[..., [1, 0, 2]]
                g = Geo(V, grid_faces(m + 1, 7), uv, "wood_raw", 35); t = g.V[g.F]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 2].sum(); gs.append(g if (n > 0) == up else g.flip()); a = f
            b = e_
        g = merge(gs); lo = np.array([x0, y0]); R.lmap(g.chart(c, lambda V: V[:, :2] - lo))
    boards(BX0, BX1, BY0, BY1, "y", 0, 7, 1); boards(AX0, BX0, AY0, AY1, "x", 0, 8, 2, .21); boards(BX0, BX1, BY0, BY1, "y", HB, 9, 3, .15, False); boards(AX0, BX0, AY0, AY1, "x", HB, 10, 4, .19, False)
    for x0, x1, y0, y1 in ((BX0 - .3, BX1 + .2, BY0 - .2, BY1 + .2), (AX0 - .05, BX0 - .3, AY0 - .2, AY1 + .2)):                      # what one sees through the joints: earth below, dark above
        R.vert(quad([x0, y0, -.03], [x1, y0, -.03], [x1, y1, -.03], [x0, y1, -.03], "black")); R.vert(quad([x1, y0, HB + .03], [x0, y0, HB + .03], [x0, y1, HB + .03], [x1, y1, HB + .03], "black"))
    R.vert(merge([beam([x, AY0, HB - .05], [x + rn.normal(0, .02), AY1, HB - .05], .07, .10, 80 + i) for i, x in enumerate(np.arange(AX0 + .5, BX0, .86)) if abs(x - BULB[0]) > .2] + [beam([BX0, y, HB - .04], [BX1, y, HB - .04], .06, .08, 100 + i) for i, y in enumerate(np.arange(BY0 + .4, BY1, .8))]), "timber")
    # yard door, hinge north, opens outwards
    R.vert(AW(P.reveal(do[0], do[1], do[3], .18, "wood_raw", sill=True))); d = plank_door(do[1] - do[0] - .012, do[3] - .03); hp = [do[1] - .004, .018, -.05]; R.vert(AW(d.mv(do[0] + .006, .018, -.05)), "door_yard", AW(Geo([hp], [[0, 0, 0]], [[0, 0]])).V[0])
    # bulb on its cord, chair, things of children
    bx, by, bz = BULB; bl = [tube([[0, 0, 0], [0, 0, -(HB - bz) + .06]], .0032, 6, "plastic"), lathe([[0, .075], [.012, .075], [.019, .06], [.021, .02], [.016, .0], [0, .0]][::-1], 14, "bakelite").mv(0, 0, -(HB - bz) + .0)]; gl = lathe([[0, -.075], [.014, -.072], [.027, -.055], [.031, -.036], [.026, -.016], [.014, .002], [.013, .010]], 18, "bulb").mv(0, 0, -(HB - bz) + .0)
    R.vert(merge(bl).mv(bx, by, HB), "bulb", [bx, by, HB]); R.vert(gl.mv(bx, by, HB), "bulb_glass", [bx, by, HB]); R.vert(fine(B.chair()["chair"], .16).rot("z", -96).mv(-8.25, 10.82, 0), "chair", [-8.25, 10.82, 0])
    pr = []; hp = []                                                                       # hand prints: low, along the way the children went
    for i, y in enumerate(np.arange(4.95, 9.7, .30)): c = card(rn.integers(6), .21, .21, 3, 2, "handprint"); hp.append(BW(c.rot("z", rn.normal(0, 22)).mv(y - BY0 + rn.normal(0, .05), rn.uniform(.62, 1.05), .030)))
    for i, x in enumerate(np.arange(.5, 5.6, .46)): c = card(rn.integers(6), .22, .22, 3, 2, "handprint"); hp.append((AN if i % 2 else AS)((c.rot("z", rn.normal(0, 25)).mv(la - x if i % 2 else x, rn.uniform(.55, 1.0), .036 if i % 2 else .024))))
    R.vert(merge(hp), "prints")
    for wl, cell, x, y, w, a in ((BW, 0, 2.35, 1.02, .52, -2), (BW, 5, 3.45, 1.30, .36, 3), (BW, 4, 1.15, 1.22, .40, 1), (AN, 1, 5.9, 1.05, .56, 2), (AN, 2, 4.75, .92, .56, -3), (AN, 3, 3.5, 1.10, .60, 2), (AN, 6, 2.0, 1.42, .44, 4), (BN, 7, .37, 1.12, .50, -2)): pr.append(wl(card(cell, w, w, 4, 2, "chalkcard").rot("z", a).mv(x, y, .032)))
    R.vert(merge(pr), "chalk")
    n, m = 40, 30; u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, m), indexing="ij"); r = np.sqrt((u / 1.0) ** 2 + (v / 1.0) ** 2); f = fbm((n, m), 1.5, 7, 77, True); z = np.clip(.10 * np.exp(-((r - .72) / .20) ** 2) + .022 + .035 * f, .004, None) * np.clip(1.25 - r, 0, 1) ** .5; nest = Geo(np.stack([u * .52 + .02 * f, v * .36, z], -1), grid_faces(n, m), np.stack([u * .52, v * .36], -1) / 1.4, "quilt", 80); R.vert(nest.mv(-3.55, 10.75, .004), "nest")
    small = [lathe([[0, 0], [.028, .0], [.036, .06], [.038, .075], [.034, .073], [.027, .008], [0, .008]], 16, "porcelain").mv(-3.95, 10.95, .003), P.candle(.05, .016, 3).mv(-3.95, 10.62, .003)] + [lathe([[.009 * np.sin(t), -.009 * np.cos(t)] for t in np.linspace(0.001, np.pi - .001, 9)], 12, "silver").mv(x, y, .012) for x, y in ((-3.85, 10.86), (-3.80, 10.83))]
    small += [rbox(.09, .045, .035, .006, "metal_red").mv(-4.12, 10.80, .035)] + [lathe([[0, -.006], [.013, -.006], [.013, .006], [0, .006]], 12, "iron").rot("x", 90).mv(-4.12 + a, 10.80 + b, .015) for a in (-.028, .028) for b in (-.024, .024)]; R.vert(merge(small), "nest")
    cr = []
    for i in range(130): y = rn.uniform(BY0 + .1, BY1 - .1); r_ = rn.uniform(.004, .016) * (1 if rn.random() < .8 else 1.9); x = BX1 - .05 - rn.exponential(.06) if i % 3 else BX0 + .05 + rn.exponential(.05); p = [(x, y), (rn.uniform(AX0 + .3, BX0), AY0 + .05 + rn.exponential(.06))][i % 2]; cr.append(rbox(r_ * 2.4, r_ * 1.7, r_, r_ * .3, "plaster").rot("x", rn.uniform(-25, 25)).rot("z", rn.uniform(0, 360)).mv(np.clip(p[0], AX0 + .1, BX1 - .04), np.clip(p[1], BY0 + .04, AY1 - .04), r_ * .4))
    R.vert(merge(cr), "nest")
    # light
    for g, s in enumerate((-1, 0, 1)): R.light("point", [bx + s * SWING, by + s * .05, bz + .05 - (0 if s else .035)], 13, g, r=.03, **({} if s == 0 else {}))
    for x, z0, z1 in ((e(5.45), .5, 1.9), (e(6.62), .9, 2.1), (e(8.55), .4, 1.6), (e(9.30), 1.0, 2.2)): p = BE(Geo([[x, (z0 + z1) / 2, .055]], [[0, 0, 0]], [[0, 0]])).V[0]; R.light("area", p, 1.1, 3, dir=[-1, .08, -.18], size=(.010, z1 - z0) if False else (z1 - z0, .010))
    R.light("area", [-2.0, 10.42, 1.5], 9, 3, dir=[-1, 0, -.1], size=(1.1, 2.1))
    for y in (5.2, 6.4, 7.7, 9.0): R.light("point", [BX0 + .16, y, .85], .55, 4, r=.10, extra=1)
    for x in (-3.8, -5.4, -7.2): R.light("point", [x, 10.65, .8], .6, 4, r=.14, extra=1)
    R.light("point", [BX0 + .16, 7.0, .85], 2.2, 4, r=.10); R.light("area", [AX0 - .5, 10.65, 1.3], 55, 5, dir=[1, 0, -.15], size=(1.0, 1.9))
    bx_ = lambda x0, y0, x1, y1, z1=HB, z0=0, **q: dict(b=[x0, y0, x1, y1], z=[z0, z1], **q); g_ = .02                    # a little wider than it looks: r .30 player in 74 cm
    col = [bx_(BX0 - .5, BY0 - .3, BX0 - g_, AY0 - .0), bx_(BX0 - .5, BY0 - .3, BX1 + .2, BY0), bx_(BX1 + .0, BY0, BX1 + .27, 4.05), bx_(BX1, 4.85, BX1 + .27, 9.80), bx_(BX1, 9.80, BX1 + .27, 11.04, .34, id="sill"), bx_(BX1, 11.04, BX1 + .27, BY1 + .3), bx_(AX0 - .3, AY1, BX1 + .3, AY1 + .3), bx_(AX0 - .3, AY0 - .3, BX0 - .3, AY0), bx_(AX0 - .3, AY0 - .3, AX0, AY1 + .3, id="door_yard"), dict(c=[-8.25, 10.86, .22], z=[0, .95], id="chair")]
    R.meta.update(box=[AX0, BY0, 0, BX1, BY1, HB], col=col, floor=[dict(b=[BX0, BY0, BX1 + .27, BY1], z=0, m="wood"), dict(b=[AX0 - .2, AY0, BX0, AY1], z=0, m="wood")], bulb=[bx, by, HB, bz], swing=SWING,
                  pt=dict(**{"in": [-2.55, 4.45, 0, 0]}, peep=[-2.60, 7.6, 0, 90], peep_eye=[BX1 - .03, 7.6, 1.55, 90], frame_back=[-2.55, 10.42, 0, 90], chair=[-8.25, 10.82, .45, 90], yard_door=[-10.3, 10.65, 0, 270], guest=[-9.4, 10.65, 0, 90], bulb=[bx, by, bz, 0]))
    return R


if __name__ == "__main__":
    import dressing as DM
    H.main(lambda n: DM.corridor(corridor()))
