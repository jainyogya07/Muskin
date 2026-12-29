"""python chapel.py chapel OUTDIR [--quick|--mid]   the vault under the library: the only room the Owner cannot enter. x -4..4, y 0..11, ribbed vaults on round columns, crown 4.4 m;
south of it a stone tunnel with eleven steps up to the stone door behind the books. In the floor a clock that says 2:15: the ghosts stand on its numbers.
Groups: 0 candles in the west and the iron wheel, 1 candles in the east and on the floor, 2 candles on the altar, 3 light from the library in the tunnel, 4 moon through the round window, 5 lightning.
Nodes: stone_back (door at the top of the tunnel), blind_door (behind the altar), hand_h, hand_m (hands of the clock in the floor), wheel."""
import sys, os
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from kit import *
import kit, room as RM
from room import *
import house as H, props as P, props_hall as PH, smalls as SM, lux as X, joinery as J
kit.TILE.update(planks_d=2.0, cstone=1.6, black=1.0, crypt=2.4, cslab=2.6, tombs=1.0, iron_i=.6)
RM.ALB.update(planks_d=.05, black=.02, water_d=.02, tombs=.11, iron_i=.05)
A = lambda *q: np.array(q, float); HX, L_ = 4.0, 11.0; CX = 2.1; YS = np.linspace(0, L_, 5); ZS, RI = 2.4, 2.0; Q_ = 1.28
def pt(u): u = np.abs(u); return np.sqrt(np.maximum(Q_ ** 2 - (u + Q_ - 1) ** 2, 0)) / np.sqrt(Q_ ** 2 - (Q_ - 1) ** 2)       # pointed arch: 1 in the middle, 0 at u = 1
def arch(a, b, n=20):
    """line of a pointed arch from a to b (both on the capitals) and the normal of its plane"""
    a, b = A(*a), A(*b); u = np.sin(np.linspace(-np.pi / 2, np.pi / 2, n)); u = np.sort(np.r_[u, 0.] if n % 2 == 0 else u); return np.c_[a + (b - a) * ((u + 1) / 2)[:, None], ZS + RI * pt(u)], np.r_[-(b - a)[1], (b - a)[0], 0] / np.linalg.norm(b - a)


def web(x0, x1, y0, y1, seed=0, n=8, m=9):
    """four sheets of one bay, courses run along each barrel; old, so nothing is quite straight"""
    cx, cy, a, b = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2; g = []; s = np.linspace(0, 1, n); t = np.linspace(-1, 1, m); S, T = np.meshgrid(s, t, indexing="ij"); u = S * T; z = ZS + RI * pt(u) + .03 * (1 - S ** 2) * 0; w = np.linspace(-1, 1, 121); arc = lambda k: np.r_[0, np.cumsum(np.hypot(np.diff(w) * k, np.diff(RI * pt(w))))]
    for sg in (1, -1):
        for ax in (0, 1):
            al = np.interp(u, w, arc(a if ax == 0 else b)); x, y = (cx + u * a, cy + sg * S * b) if ax == 0 else (cx + sg * S * a, cy + u * b); V = np.stack([x, y, z], -1); V[..., 2] += .012 * np.sin(x * 7.1 + y * 3.3 + seed) * np.sin(y * 6.3 - x * 2.1) * (1 - np.abs(T) ** 6) * S * (1 - S) * 4; g.append(Geo(V, grid_faces(n, m), np.stack([(y if ax == 0 else x), al], -1) / 2.4 + [seed * .37, seed * .21], "crypt", 60))
    return merge(g)


RIB = np.array([[.03, -.095], [-.05, -.095], [-.075, -.075], [-.085, -.045], [-.125, -.038], [-.150, -.018], [-.150, .018], [-.125, .038], [-.085, .045], [-.075, .075], [-.05, .095], [.03, .095]]); TRA = RIB * [1.15, 1.6]
def column(r=.175, half=False):
    """round shaft on a square block, capital with eight curled leaves"""
    a = lathe([[r * 1.75, .16], [r * 1.75, .20], [r * 1.62, .235], [r * 1.40, .25], [r * 1.32, .275], [r * 1.45, .30], [r * 1.45, .325], [r * 1.22, .345], [r * 1.06, .36], [r, .40], [r, 1.0], [r * .985, 1.6], [r * .97, 1.98], [r * 1.12, 1.99], [r * 1.16, 2.01], [r * 1.12, 2.03], [r * .98, 2.04], [r * 1.02, 2.10], [r * 1.20, 2.20], [r * 1.55, 2.285]], 24, "cstone"); g = [a, rbox(r * 3.7, r * 3.7, .17, .018, "cstone", "x").mv(0, 0, .085)]
    t = np.linspace(0, 2 * np.pi, 9) + np.pi / 8; oc = lambda q, z: np.c_[q * np.cos(t), q * np.sin(t), np.full(9, z)]; V = np.stack([oc(r * 1.9, 2.280), oc(r * 2.06, 2.295), oc(r * 2.06, 2.335), oc(r * 2.2, 2.36), oc(r * 2.2, ZS)]); g.append(Geo(V, grid_faces(5, 9), np.stack([np.repeat((t * r * 2)[None], 5, 0), V[..., 2]], -1) / 1.6, "cstone", 30)); g.append(Geo(np.r_[[[0, 0, 2.28]], oc(r * 1.9, 2.28)], [[0, i + 1, i] for i in range(1, 9)], np.zeros((10, 2)), "cstone"))
    for k in range(8): g.append(tube(catmull([[r * .98, 0, 2.045], [r * 1.12, 0, 2.13], [r * 1.42, 0, 2.225], [r * 1.86, 0, 2.262], [r * 1.98, 0, 2.225], [r * 1.80, 0, 2.205]], 3), np.interp(np.linspace(0, 1, 16), [0, .3, .7, .9, 1], [.030, .026, .017, .020, .012]), 6, "cstone").rot("z", k * 45))
    return merge(g)


def oculus_wall(W, cx, cz, r, w, z1, mat="crypt"):
    """wall 0..w, 0..z1 with a round hole"""
    a, b = 1.05, .92; g = [quad([0, 0, 0], [w, 0, 0], [w, cz - b, 0], [0, cz - b, 0], mat, 8, 3), quad([0, cz + b, 0], [w, cz + b, 0], [w, z1, 0], [0, z1, 0], mat, 8, 1), quad([0, cz - b, 0], [cx - a, cz - b, 0], [cx - a, cz + b, 0], [0, cz + b, 0], mat, 3, 2), quad([cx + a, cz - b, 0], [w, cz - b, 0], [w, cz + b, 0], [cx + a, cz + b, 0], mat, 3, 2)]
    t = np.linspace(0, 2 * np.pi, 41); c, s = np.cos(t), np.sin(t); k = np.minimum(a / np.maximum(np.abs(c), 1e-6), b / np.maximum(np.abs(s), 1e-6)); inn, out = np.c_[cx + r * c, cz + r * s, 0 * t], np.c_[cx + k * c, cz + k * s, 0 * t]; g.append(Geo(np.stack([inn, (inn + out) / 2, out]), grid_faces(3, 41), np.zeros((3, 41, 2)), mat)); e = merge(g); e.UV = e.V[:, :2] / 2.4; return e


def cluster(r, n, spread, seed, h=(.04, .24)):
    """candles that stand in their own wax. returns (geometry, tips)"""
    g, f = [], []; pts = []
    while len(pts) < n:
        p = r.normal(0, spread, 2)
        if all(np.hypot(*(p - q)) > .034 for q in pts) or r.random() < .02: pts.append(p)
    for i, p in enumerate(pts):
        k = r.uniform(*h) * (1 - .4 * min(1, np.hypot(*p) / (spread * 2.2))); q = r.uniform(.011, .019); g.append(PH.candle(max(.03, k), q, seed * 17 + i, 8).mv(*p, .004)); f.append([p[0], p[1], max(.03, k) + .024]); t = np.linspace(0, 2 * np.pi, 11); w = q * r.uniform(1.6, 2.6) * (1 + .22 * np.sin(t * 3 + i)); w[-1] = w[0]; g.append(Geo(np.r_[[[p[0], p[1], .010]], np.c_[p[0] + w * np.cos(t) * .6, p[1] + w * np.sin(t) * .6, np.full(11, .008)], np.c_[p[0] + w * np.cos(t), p[1] + w * np.sin(t), np.zeros(11)]], [[0, j, j + 1] for j in range(1, 11)] + [[j, j + 11, j + 12] for j in range(1, 11)] + [[j, j + 12, j + 1] for j in range(1, 11)], np.zeros((23, 2)), "wax", 80))
    return merge(g), f


def pew(w=1.9):
    """a bench out of old planks, back to the wall (+y), front to -y"""
    g = [rbox(w, .36, .045, .010, "planks_d", "x").mv(0, 0, .435), rbox(w, .035, .34, .008, "planks_d", "x").rot("x", -8).mv(0, .195, .72), rbox(w - .1, .025, .10, .005, "planks_d", "x").mv(0, -.12, .365)]
    for x in (-w / 2 + .10, 0, w / 2 - .10): g.append(rbox(.05, .33, .42, .008, "planks_d", "z").mv(x, .01, .21)); g.append(rbox(.05, .045, .52, .008, "planks_d", "z").rot("x", -8).mv(x, .165, .66))
    return merge(g)


def make(name):
    R = Room(name, 2048); v = R.vert; rn = np.random.default_rng(12); W_, E_, S_, N_ = Wall([-HX, 0, 0], [0, 1, 0], [1, 0, 0]), Wall([HX, L_, 0], [0, -1, 0], [-1, 0, 0]), Wall([HX, 0, 0], [-1, 0, 0], [0, 1, 0]), Wall([-HX, L_, 0], [1, 0, 0], [0, -1, 0]); FL = []; sm = []; col = []; flc = lambda g, c: g.chart(c, lambda V: V[:, :2])
    b_ = lambda x0, y0, x1, y1, z1=3., z0=0, **q: dict(b=[round(float(e), 3) for e in (x0, y0, x1, y1)], z=[z0, z1], **q); mid = [(a + b) / 2 for a, b in zip(YS, YS[1:])]; ZT = ZS + RI + .05
    # ---- floor and walls
    R.lmap(flc(quad([-HX, 0, 0], [HX, 0, 0], [HX, L_, 0], [-HX, L_, 0], "cslab", 8, 11), 0)); nw, nb, ns = .56, 1.30, 1.72
    for k, (Wl, sd) in enumerate(((W_, 1), (E_, -1))):
        for i, m in enumerate(mid): c = m if sd > 0 else L_ - m; x0 = c - 1.375; g = J.wall_arch(2.75, 0, ZT, 1.375 - nw / 2, 1.375 + nw / 2, nb, ns, "crypt").mv(x0, 0, 0); g.UV = g.V[:, :2] / 2.4 + [k * .43, k * .17]; R.lmap(Wl(g.chart(1 + k, lambda V: V[:, :2])))
    tw, tsp = .65, 1.46; g = J.wall_arch(8., 0, ZT, 4 - tw, 4 + tw, 0, tsp, "crypt"); g.UV = g.V[:, :2] / 2.4 + [.2, .6]; R.lmap(S_(g.chart(3, lambda V: V[:, :2]))); oz, orr = 3.36, .60; R.lmap(N_(oculus_wall(N_, 4., oz, orr, 8., ZT).chart(4, lambda V: V[:, :2])))
    # ---- vaults, ribs, columns
    xs = [(-HX, -CX), (-CX, CX), (CX, HX)]; k = 0
    for a, b in xs:
        for c, d in zip(YS, YS[1:]):
            v(web(a, b, c, d, k), "vault"); k += 1
            for p, q in (((a, c), (b, d)), ((a, d), (b, c))): l, n = arch(p, q, 22); v(fine(sweep(RIB, l, "cstone", up=n), .5), "vault")
            v(lathe([[.0, -.20], [.07, -.195], [.12, -.17], [.13, -.13], [.09, -.10], [.09, -.02]], 14, "cstone").mv((a + b) / 2, (c + d) / 2, ZS + RI), "vault") if b - a > 2 else None
        for y in YS[1:-1]: l, n = arch((a, y), (b, y), 20); v(fine(sweep(TRA, l, "cstone", up=n), .5), "vault")
    for x in (-CX, CX):
        for c, d in zip(YS, YS[1:]): l, n = arch((x, c), (x, d), 20); v(fine(sweep(TRA, l, "cstone", up=n), .5), "vault")
    cl = fine(column(), .35)
    for x in (-CX, CX):
        for y in YS[1:-1]: v(cl.copy().rot("z", 0).mv(x, y, 0), "columns"); col.append(dict(c=[x, round(float(y), 3), .25], z=[0, 3]))
        for y in (0, L_): v(cl.copy().mv(x, y, 0), "columns"); col.append(dict(c=[x, round(float(y), 3), .25], z=[0, 3]))
    rs = fine(column(.135), .35); [v(rs.copy().mv(x, y, 0), "columns") for x in (-HX, HX) for y in YS]
    # ---- niches full of candles
    for k, (Wl, sd) in enumerate(((W_, 1), (E_, -1))):
        for i, m in enumerate(mid):
            c = m if sd > 0 else L_ - m; r_ = nw / 2; D = -.30; t = np.linspace(0, np.pi, 11); ol = np.array([[c + r_, nb], [c + r_, nb + .2]] + [[c + r_ * np.cos(q), ns + r_ * np.sin(q)] for q in t] + [[c - r_, nb + .2], [c - r_, nb]]); V = np.stack([np.c_[ol, np.zeros(len(ol))], np.c_[ol, np.full(len(ol), D * .5)], np.c_[ol, np.full(len(ol), D)]]); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ol, axis=0), axis=1))]; g = [Geo(V, grid_faces(3, len(ol)), np.stack([np.repeat(s_[None], 3, 0), V[..., 2]], -1) / 1.6, "cstone", 40), quad([c - r_, nb, 0], [c + r_, nb, 0], [c + r_, nb, D], [c - r_, nb, D], "cstone", 3, 2)]; bk = Geo(np.c_[np.r_[[[c, ns]], ol], np.full(len(ol) + 1, D)], [[0, j, j % len(ol) + 1] for j in range(1, len(ol) + 1)], np.r_[[[c, ns]], ol] / 1.6, "cstone"); g += [bk, sweep(np.array([[0, 0], [.03, .02], [.05, .02], [.07, .035], [.10, .035], [.11, 0]]), np.c_[ol, np.zeros(len(ol))], "cstone", up=(0, 0, 1)), rbox(nw + .26, .07, .42, .012, "cstone", "x").mv(c, nb - .035, -.09)]; v(fine(Wl(merge(g)), .3), "niches")
            cg, f = cluster(rn, 7, .075, 40 + k * 10 + i); cg.sc(1.0, .62, 1); f = [[a, b * .62, z] for a, b, z in f]; o = Wl(Geo([[c, nb, -.13]], [[0, 0, 0]], [[0, 0]])).V[0]; T_ = lambda p: [o[0] + p[1] * (1 if sd > 0 else -1), o[1] + p[0], o[2] + p[2]]; cg.V = np.stack([o[0] + cg.V[:, 1] * (1 if sd > 0 else -1), o[1] + cg.V[:, 0], o[2] + cg.V[:, 2]], 1).astype(np.float32); cg.F = np.asarray(cg.F)[:, ::-1] if sd > 0 else cg.F; v(cg, "candles"); FL += [[round(float(q), 3) for q in T_(p)] + [k] for p in f[:4]]; R.light("point", A(*o) + A(sd * .10, 0, .26), 5.5, k, r=.07)
            for s in (-1, 1): L2 = rn.uniform(.10, .32); v(Wl(PH.drip(L2, .010, int(rn.integers(999))).rot("x", -90).mv(c + s * rn.uniform(.02, .2), nb - .001, .125)), "candles")
    # ---- the clock in the floor
    C = (0., 4.35); ann = lambda r0, r1, z, m, n=72: Geo(np.stack([np.c_[C[0] + q * np.cos(np.linspace(0, 2 * np.pi, n + 1)), C[1] + q * np.sin(np.linspace(0, 2 * np.pi, n + 1)), np.full(n + 1, z)] for q in (r0, r1)]), grid_faces(2, n + 1), np.stack([np.repeat(np.linspace(0, 2 * np.pi, n + 1)[None], 2, 0) * r0, np.repeat([[r0], [r1]], n + 1, 1)], -1) / 1.6, m).flip()
    g = [ann(1.92, 2.02, .004, "iron_i"), ann(1.48, 1.52, .004, "iron_i"), ann(.16, .22, .004, "iron_i", 28)]
    for k in range(12):
        a = np.radians(90 - 30 * k); d, e = A(np.cos(a), np.sin(a)), A(-np.sin(a), np.cos(a)); w = .055 if k % 3 else .10; q = [A(*C) + d * 1.56 - e * w, A(*C) + d * 1.88 - e * w * 1.25, A(*C) + d * 1.88 + e * w * 1.25, A(*C) + d * 1.56 + e * w]; g.append(quad(*[[*p, .0045] for p in q], "iron_i", 2, 1))
    v(merge(g), "clock")
    for nm, ln, w, deg in (("hand_h", 1.02, .075, 67.5), ("hand_m", 1.40, .052, 90.)): q = Geo([[-w * .5, -.22, .006], [w * .5, -.22, .006], [w, ln * .62, .006], [0, ln, .006], [-w, ln * .62, .006]], [[0, 1, 2], [0, 2, 4], [4, 2, 3]], np.zeros((5, 2)), "iron_i").rot("z", -deg).mv(*C, 0 if nm == "hand_h" else .0015); v(q, nm, [*C, 0])
    # ---- names in the floor
    for k, (x, y, a) in enumerate(((-2.92, 1.40, 90), (-2.92, 4.12, 90), (-2.92, 6.90, 90), (2.92, 1.40, -90), (2.92, 4.12, -90), (0, 7.55, 0))):
        c, r = k % 3, k // 3; u0, u1, v0, v1 = c * 683 / 2048 + .001, (c * 683 + 681) / 2048, 1 - (r * 1024 + 1022) / 2048, 1 - (r * 1024 + 2) / 2048; w, h, t = .92, 1.38, .022; n, m = 6, 9; U, V = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing="ij"); s = Geo(np.stack([(U - .5) * w, (V - .5) * h, np.full_like(U, t)], -1), grid_faces(n, m), np.stack([u0 + U * (u1 - u0), v0 + V * (v1 - v0)], -1), "tombs"); p = [[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]]; e = [quad([*p[i], 0], [*p[(i + 1) % 4], 0], [*p[(i + 1) % 4], t], [*p[i], t], "cstone", 4, 1) for i in range(4)]; tl = {1: 1.4, 5: 0}.get(k, 0); v(merge([s.flip() if False else s, *e]).rot("y", tl).rot("z", a).mv(x, y, .003), "tombs")
    # ---- altar
    st = [(1.95, 8.85, 0, .16), (1.55, 9.25, .16, .32)]
    for w, y, z0, z1 in st: v(fine(rbox(2 * w, L_ - y, z1 - z0, .014, "cstone", "x", open_="-z").mv(0, (y + L_) / 2, (z0 + z1) / 2), .3), "altar")
    ay = 9.98; az = .32; g = [rbox(2.10, .70, .16, .014, "cstone", "x").mv(0, ay, az + .08), rbox(1.86, .54, .62, .010, "cstone", "x").mv(0, ay, az + .46), rbox(2.22, .80, .13, .016, "cstone", "x").mv(0, ay, az + .865), rbox(2.10, .70, .05, .012, "cstone", "x").mv(0, ay, az + .775)]; WA = Wall([-1.05, ay - .27, az + .16], [1, 0, 0], [0, -1, 0])
    for i in range(5): x = .30 + i * .3625; t = np.linspace(0, np.pi, 9); ol = [[x + .12, 0, 0], [x + .12, .34, 0]] + [[x + .12 * np.cos(q), .36 + .15 * np.sin(q), 0] for q in t] + [[x - .12, .34, 0], [x - .12, 0, 0]]; g.append(WA(sweep(np.array([[0, .0], [.010, .024], [.028, .030], [.040, .022], [.046, 0]]), ol, "cstone", up=(0, 0, 1)))); g.append(WA(Geo(np.r_[[[x, .2, .002]], np.array(ol) + [0, 0, .002]], [[0, j, j + 1] for j in range(1, len(ol))], np.zeros((len(ol) + 1, 2)), "cstone")) if False else WA(rbox(.05, .05, .02, .006, "cstone").mv(x, .25, .008)))
    v(fine(merge(g), .25), "altar"); zt = az + .93; slots = []
    for i, x in enumerate((-.62, 0, .62)): v(lathe([[.0, .003], [.090, .003], [.105, .006], [.112, .014], [.128, .016], [.140, .010], [.146, 0]], 30, "iron_i").mv(x, ay - .03, zt), "altar"); slots.append([x, ay - .03, round(zt + .006, 3), 0])
    for i, (x, y, n) in enumerate(((-.99, ay + .20, 9), (.99, ay + .20, 9), (-.31, ay + .27, 4), (.31, ay + .27, 4))): cg, f = cluster(rn, n, .055, 90 + i); v(cg.mv(x, y, zt), "candles"); FL += [[round(x + a, 3), round(y + b, 3), round(zt + c, 3), 2] for a, b, c in f[:6]]; R.light("point", [x, y - .03, zt + .25], 5 if n > 5 else 2.4, 2, r=.06)
    # ---- a door that leads nowhere, and the round window over it
    dw, dh, sp = .54, 2.5, 1.55; arc = [[4 + dw, .32]] + [[4 + dw, z] for z in (.9, 1.3)] + [[4 + dw * np.cos(t), sp + dw * np.sin(t)] for t in np.linspace(0, np.pi, 15)] + [[4 - dw, z] for z in (1.3, .9)] + [[4 - dw, .32]]; v(fine(N_(sweep(np.array([[-.02, 0], [0, .05], [.04, .07], [.07, .05], [.10, .07], [.16, .07], [.18, .0]]), np.c_[np.array(arc), np.zeros(len(arc))], "cstone", up=(0, 0, 1))), .3), "altar")
    k = np.array(arc)[1:-1]; pl = np.r_[[[4 + dw, .32]], k, [[4 - dw, .32]]]; V = np.r_[[[4, 1.2, .012]], np.c_[pl, np.full(len(pl), .012)]]; g = [Geo(V, [[0, i, i % len(pl) + 1] for i in range(1, len(pl) + 1)], V[:, :2] / 1.6 + [.3, .1], "cstone")]; g += [quad([4 - .006, .32, .0135], [4 + .006, .32, .0135], [4 + .006, sp + dw, .0135], [4 - .006, sp + dw, .0135], "black"), *[J.PH.carve("plate", .20, .62, .03, 10, 24, "carve_white", base=.004, skirt=.008).mv(4 + s * .27, 1.30, .013) for s in (-1, 1)]]
    a = np.linspace(-np.pi * .86, np.pi * .86, 19) + np.pi / 2; kh = np.r_[np.c_[4 + .040 * np.cos(a), 1.02 + .040 * np.sin(a)], [[4 - .038, .90], [4 + .038, .90]]]; g.append(Geo(np.r_[[[4, 1.0, .0150]], np.c_[kh, np.full(len(kh), .0150)]], [[0, i, i % len(kh) + 1] for i in range(1, len(kh) + 1)], np.zeros((len(kh) + 1, 2)), "black")); v(fine(N_(merge(g)), .25), "blind_door")
    t = np.linspace(0, 2 * np.pi, 41); dp = [(0., 0., 1.), (.45, .10, 1.04), (1.15, .46, 1.12), (1.9, 1.0, 1.2)]; V = np.stack([np.c_[4 + orr * k * np.cos(t), oz + dz + orr * k * np.sin(t), np.full(41, -d)] for d, dz, k in dp]); v(fine(N_(Geo(V, grid_faces(4, 41), np.stack([np.repeat((t * orr)[None], 4, 0), np.repeat(np.array([[q[0]] for q in dp]), 41, 1)], -1) / 1.6, "cstone", 40)), .5), "oculus")
    ring = lambda cx, cz, r, th, n=24, d=-.10: tube(np.c_[cx + r * np.cos(np.linspace(0, 2 * np.pi, n + 1)), cz + r * np.sin(np.linspace(0, 2 * np.pi, n + 1)), np.full(n + 1, d)][:-1], th, 7, "cstone", closed=True, caps=False)
    g = [ring(4, oz, orr - .02, .055, 40), ring(4, oz, .125, .026, 18)] + [ring(4 + .355 * np.cos(q), oz + .355 * np.sin(q), .195, .026, 18) for q in np.arange(6) * np.pi / 3 + np.pi / 6]; v(fine(N_(merge(g)), .2), "oculus"); v(N_(sweep(np.array([[0, 0], [.03, .03], [.07, .045], [.11, .04], [.15, .05], [.18, 0]]), np.c_[4 + orr * np.cos(t), oz + orr * np.sin(t), 0 * t], "cstone", up=(0, 0, 1))), "oculus")
    for x in np.linspace(-.5, .5, 5): v(N_(tube([[4 + x, oz + .1, -1.0], [4 + x, oz + 1.3, -1.0]], .012, 6, "iron")), "oculus")
    # ---- roots
    def root(p, d, l, r0, seed, dep=0):
        q = np.random.default_rng(seed); n = 13; P_ = [A(*p)]; dd = A(*d) / np.linalg.norm(d)
        for i in range(n): dd = dd + q.normal(0, .22, 3) + [0, 0, -.16]; dd /= np.linalg.norm(dd); P_.append(P_[-1] + dd * l / n)
        g = [tube(np.array(P_), np.linspace(r0, r0 * .12, n + 1), 5 if r0 > .009 else 4, "bark", caps=False)]
        if dep < 2: g += [root(P_[int(q.integers(3, n - 2))], dd + q.normal(0, .8, 3), l * q.uniform(.35, .6), r0 * .45, seed * 7 + j, dep + 1) for j in range(3 if dep == 0 else 1)]
        return merge(g)
    for i in range(9): a = rn.uniform(-2.8, -.3); v(root([orr * .82 * np.cos(a), L_ + .25, oz + orr * .82 * np.sin(a)], [rn.normal(0, .5), -1, -.2], rn.uniform(.7, 1.7), rn.uniform(.012, .026), 100 + i), "roots")
    for i, (x, y) in enumerate(((-.9, 9.2), (.5, 8.7), (-3.1, 9.9), (3.2, 7.2), (-1.4, 6.6))): v(root([x, y, ZS + RI * .86], [rn.normal(0, .4), rn.normal(0, .4), -1], rn.uniform(.5, 1.1), .013, 140 + i), "roots")
    # ---- tunnel
    n = 11; rise, run = .18, .28; f = lambda y: np.interp(y, [-n * run, 0], [n * rise, 0]); ys = np.r_[0, -.25, -np.arange(1, 9) * .40 - .1, -4.3]; t = np.linspace(0, np.pi, 11); sec = np.r_[[[tw, 0], [tw, .7]], np.c_[tw * np.cos(t), tsp + tw * np.sin(t)], [[-tw, .7], [-tw, 0]]]; s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(sec, axis=0), axis=1))]; V = np.stack([np.c_[sec[:, 0], np.full(len(sec), y), sec[:, 1] + f(y) - (sec[:, 1] == 0) * .25] for y in ys]); v(fine(Geo(V, grid_faces(len(ys), len(sec)), np.stack([np.repeat(ys[:, None], len(sec), 1), np.repeat(s_[None], len(ys), 0)], -1) / 2.4, "crypt", 40), .5), "tunnel")
    for i in range(n): y, z = -i * run, (i + 1) * rise; g = rbox(2 * tw + .1, run + .03, rise + .02, .016, "cstone", "x").mv(0, y - run / 2 + .015, z - rise / 2 - .01); g.V[:, 2] -= .012 * np.exp(-(g.V[:, 0] / .28) ** 2) * (g.V[:, 2] > z - .03); v(fine(g, .3), "tunnel")
    v(quad([tw, -4.3, n * rise], [-tw, -4.3, n * rise], [-tw, -n * run, n * rise], [tw, -n * run, n * rise], "cslab", 3, 3), "tunnel"); q = V[-1]; c0 = [[0, -4.3, n * rise + 1.]]; v(Geo(np.r_[c0, q], [[0, i, i + 1] for i in range(1, len(q))], np.r_[c0, q][:, [0, 2]] / 1.6, "cstone").flip(), "stone_back", [tw, -4.3, n * rise]); [v(rbox(1.24, .02, .07, .006, "iron", "x").mv(0, -4.28, n * rise + z), "stone_back") for z in (.5, 1.35)]
    ol = [[4 + tw, 0, 0], [4 + tw, .8, 0]] + [[4 + tw * np.cos(q), tsp + tw * np.sin(q), 0] for q in np.linspace(0, np.pi, 15)] + [[4 - tw, .8, 0], [4 - tw, 0, 0]]; v(fine(S_(sweep(np.array([[-.03, -.06], [-.02, .03], [.02, .06], [.06, .05], [.08, .075], [.14, .075], [.16, .05], [.20, .05], [.21, 0]]), ol, "cstone", up=(0, 0, 1))), .3), "tunnel")
    # ---- benches, what people left on them, basin, wheel, candles on the floor
    pw = fine(pew(), .3); its = []
    for s in (-1, 1):
        for i, m in enumerate(mid[:3]): v(pw.copy().rot("z", 90 * -s).mv(s * 3.70, m, 0), "benches"); col.append(b_(min(s * 3.42, s * 4), m - .97, max(s * 3.42, s * 4), m + .97, .9))
    sz = .46; sm += [SM.top_hat().rot("z", 20).mv(-3.66, .92, sz), SM.boots().rot("z", 85).mv(-3.30, 1.70, 0), SM.cane().rot("x", 11).rot("z", 90).mv(-3.42, 2.1, 0), SM.ball_toy(.075).mv(-3.62, 4.6, sz + .075), SM.spinning_top().rot("x", 78).mv(-3.60, 4.34, sz + .03), SM.drum().rot("z", 30).mv(-3.40, 3.55, 0), SM.letters(3).rot("z", 70).mv(3.66, 1.1, sz), SM.pocket_watch().rot("z", 40).mv(3.62, 1.36, sz), SM.perfume(2).mv(3.70, 1.75, sz), SM.photo(.13, .17, 5).rot("z", 70).mv(3.72, 4.3, sz), SM.bird_cage().rot("z", 20).mv(3.30, 5.32, 0), SM.stack(3, 71).rot("z", 80).mv(3.68, 3.62, sz), SM.music_box().rot("z", 100).mv(-3.66, 6.7, sz), SM.pills().mv(3.66, 6.4, sz), SM.newspaper().rot("z", 84).mv(3.68, 7.1, sz)]; v(PH.umbrella(2).rot("x", 12).rot("z", 90).mv(-3.36, 1.10, .02), "benches")
    t = np.linspace(0, 2 * np.pi, 9) + np.pi / 8; oc = lambda q, z: np.c_[q * np.cos(t), q * np.sin(t), np.full(9, z)]; pr = [(.24, 0), (.24, .08), (.19, .12), (.13, .18), (.12, .52), (.18, .62), (.32, .74), (.36, .78), (.36, .92), (.30, .93), (.27, .86), (.22, .80)]; V = np.stack([oc(*q) for q in pr]); bx, by = 1.42, 1.02; v(fine(Geo(V, grid_faces(len(pr), 9), np.stack([np.repeat((t * .3)[None], len(pr), 0), np.repeat(np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(pr), axis=0).T))][:, None], 9, 1)], -1) / 1.6, "cstone", 30), .2).flip().mv(bx, by, 0), "basin"); v(Geo(np.r_[[[0, 0, .872]], oc(.275, .872)], [[0, i, i + 1] for i in range(1, 9)], np.r_[[[0, 0]], oc(.275, 0)[:, :2]], "water_d").mv(bx, by, 0), "water"); col.append(dict(c=[bx, by, .34], z=[0, 1.]))
    g, f = J.wheel(.62, 8, .92, 9); wy = mid[1]; v(g.mv(0, wy, ZS + RI - .12), "wheel"); FL += [[round(a, 3), round(wy + b, 3), round(ZS + RI - .12 + c, 3), 0] for a, b, c in f]; [R.light("point", [.62 * np.cos(q), wy + .62 * np.sin(q), ZS + RI - .92 + .06], 4.6, 0, r=.06) for q in (0, np.pi / 2, np.pi, 3 * np.pi / 2)]
    for i, (x, y, n_) in enumerate(((-1.72, 2.98, 6), (1.70, 2.44, 5), (-1.74, 5.28, 5), (1.72, 5.80, 7), (-1.70, 8.02, 6), (1.68, 8.46, 6), (-1.30, 9.05, 5), (1.34, 9.10, 5), (-.52, .30, 3))): z = .16 if y > 8.85 else 0; cg, f = cluster(rn, n_, .075, 120 + i, (.03, .16)); v(cg.mv(x, y, z), "candles"); FL += [[round(x + a, 3), round(y + b, 3), round(z + c, 3), 1 if y < 8.6 else 2] for a, b, c in f[:3]]; R.light("point", [x, y, z + .20], 2.8, 1 if y < 8.6 else 2, r=.06); col.append(dict(c=[x, y, .14], z=[z, z + .3]))
    # ---- damp, webs, crumbs, a piece of the vault that came down
    for i in range(16): q = rn.uniform(.05, .17); g = rbox(q * 1.5, q, q * .8, q * .22, "crypt", "x"); g.V += (.10 * q * np.sin(g.V @ A(31, 17, 23) + i)[:, None] * g.V / (np.linalg.norm(g.V, axis=1, keepdims=True) + 1e-6)).astype(np.float32); d = abs(rn.normal(0, .35)); a = rn.uniform(0, 6.28); v(g.rot("z", rn.uniform(0, 360)).rot("x", rn.uniform(-20, 20)).mv(3.25 + d * np.cos(a) * .8, 9.75 + d * np.sin(a), q * .38 + (.10 if d < .16 else 0)), "rubble")
    col.append(dict(c=[3.25, 9.75, .5], z=[0, .4])); p = np.c_[rn.uniform(-3.8, 3.8, 200), rn.uniform(.2, 10.8, 200)]; v(PH.crumbs(p, 21, mat="cstone"), "rubble"); ws = [PH.web([s * 3.9, y, 3.4], [-s * 1.0, .2, .1], [0, 0, -.9]) for s, y in ((-1, .15), (1, .2), (-1, 10.7), (1, 5.4))] + [PH.web([-1.2, 8.25, 4.0], [1.6, .4, .1], [0, 0, -.7], "drape", .1)]; v(merge(ws), "webs"); v(merge(sm), "smalls")
    # ---- light
    R.light("area", [0, -4.2, n * rise + 1.0], 26, 3, dir=[0, 1, -.42], size=(1.0, 1.7)); R.light("area", [0, L_ + 1.85, oz + 1.05], 300, 4, dir=[0, -1, -.55], size=(1.1, .9)); R.light("area", [.1, L_ + 1.85, oz + 1.05], 300, 5, dir=[-.06, -1, -.40], size=(1.1, .9))
    R.block += [quad([-HX - 1, -5, ZT + .02], [HX + 1, -5, ZT + .02], [HX + 1, L_ + .02, ZT + .02], [-HX - 1, L_ + .02, ZT + .02], "black")]
    col += [b_(-HX - .3, 0, -HX + .02, L_), b_(HX - .02, 0, HX + .3, L_), b_(-HX, L_ - .02, HX, L_ + .3), b_(-HX, -.3, -tw + .02, .02), b_(tw - .02, -.3, HX, .02), b_(-tw - .3, -4.4, -tw + .04, 0, 5), b_(tw - .04, -4.4, tw + .3, 0, 5), b_(-tw, -4.6, tw, -4.26, 5), b_(-1.12, ay - .42, 1.12, ay + .42, 1.3)]
    R.meta.update(col=col, floor=[dict(b=[-HX, 0, HX, L_], z=0, m="stone"), dict(b=[-1.95, 8.85, 1.95, L_], z=.16, m="stone"), dict(b=[-1.55, 9.25, 1.55, L_], z=.32, m="stone"), dict(b=[-tw, -n * run, tw, 0], z0=n * rise, z1=0, ax="y", m="stone"), dict(b=[-tw, -4.3, tw, -n * run], z=n * rise, m="stone")],
        pt=dict(start=[0, -3.7, n * rise, 0], foot=[0, .6, 0, 0], clock=[*C, 0, 0], altar=[0, 9.0, .16, 0], slot0=slots[0], slot1=slots[1], slot2=slots[2], blind=[0, L_, 1.0, 180], oculus=[0, L_, oz, 180], basin=[bx, by, .872, 0], **{f"h{k}": [round(C[0] + 1.72 * np.sin(np.radians(30 * k)), 3), round(C[1] + 1.72 * np.cos(np.radians(30 * k)), 3), 0, (180 + 30 * k) % 360] for k in range(1, 13)}),
        flames=FL, eye=[0, 3.0, 1.6], box=[-HX, -4.3, 0, HX, L_, ZS + RI], colors=[[1, .56, .24], [1, .56, .24], [1, .56, .24], [1, .60, .30], [.40, .54, .95], [.78, .86, 1]], levels=[1, 1, 1, .6, .8, 0],
        probe_at=[[a, b, h] for a in (-3.0, -1.1, 1.1, 3.0) for b in (1.2, 3.6, 6.0, 8.2) for h in (.5, 1.6, 2.8)] + [[a, 9.4, 1.6] for a in (-1.2, 0, 1.2)] + [[0, -1.5, 2.2], [0, -3.6, 3.2]])
    return R


if __name__ == "__main__": H.main(make)
