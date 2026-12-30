"""python maidan.py maidan OUTDIR [--quick|--mid]   the playground behind the yard wall: gate KHILAUNA GHAR, the slab where the merry-go-round stood, dry pond with a swan boat, high striker, ticket booth, slides, climbing things, old oaks.
Groups: 0 strings of bulbs, 1 park lamps, 2 moon and sky, 3 lightning, 4 striker and booth, 5 blue fire on the slab. House frame, ground z = -1.2"""
import sys, os
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np, math
from kit import *
from room import *
import nature as N, outside as O, flora as FL, playground as PG, story as ST, smalls as SM, grounds as GR
G = O.GARDEN; X0, X1, Y0, Y1 = -36.0, 12.0, 25.4, 67.0; C = np.array([-12., 45.]); PD = np.array([-25.5, 47.]); PR, PB, DEEP = 5.6, 2.6, 1.35; GX = -12.; off = PG.off
WAYS = [[(-12, 25), (-12, 37), (-12, 41.5)], [(-12, 34), (-8.4, 31.0)], [(-11, 37), (-6.4, 36.6)], [(-12.6, 35.5), (-17.4, 32.8)], [(-13, 40), (-17.2, 37.6)], [(-17, 38), (-21.8, 36.6), (-26.4, 32.0)], [(-15.5, 45.5), (-19.8, 46.6)], [(-15, 48), (-16.5, 52.6), (-19.6, 56.4), (-24, 58), (-28.6, 58.2)], [(-12, 48), (-11.4, 53), (-11, 60)], [(-9, 47), (-4.4, 48)], [(-9, 48), (-4.6, 51.6), (-1.6, 54.2)], [(-8.8, 43.6), (-4.4, 42.4), (1.4, 41.6)], [(1.4, 41.6), (1.0, 48), (2.6, 53)], [(5.8, 37), (6.4, 46), (8.6, 50)]]
PADS = [(-12, 45, 5.4), (3.6, 41.5, 3.3), (3.6, 38.6, 2.0), (3.6, 44.4, 2.0), (-4.4, 42.4, 1.75), (-4.0, 48.0, 1.5), (-20.2, 55.6, 2.2), (-17.0, 51.7, 1.2), (-29.5, 57.5, 2.0), (-11, 60.4, 1.7), (-1.5, 54.1, 1.5), (3.4, 58.2, 1.2), (-4.9, 35.9, 2.0), (-8.2, 29.8, 1.4), (-17.5, 38.2, 1.8), (-26.6, 61.6, 1.6), (9.6, 50, 1.4)]


def seg(x, y, p):
    d = np.full(np.shape(x), 1e9)
    for a, b in zip(p, p[1:]): a, b = np.array(a, float), np.array(b, float); ab = b - a; t = np.clip(((x - a[0]) * ab[0] + (y - a[1]) * ab[1]) / (ab @ ab), 0, 1); d = np.minimum(d, np.hypot(x - a[0] - ab[0] * t, y - a[1] - ab[1] * t))
    return d
def worn(x, y):
    """< 0 where feet have killed the grass"""
    d = np.full(np.shape(x), 1e9)
    for p in WAYS: d = np.minimum(d, seg(x, y, p) - .62)
    for a, b, r in PADS: d = np.minimum(d, np.hypot(x - a, y - b) - r * .86)
    return d + .34 * N.fbm2(x, y, 61, .75, 3)
edge = lambda x, y: np.minimum(np.minimum(x - X0, X1 - x), np.minimum(y - Y0, Y1 - y))
def ground(x, y):
    e = edge(x, y); w = worn(x, y); r = np.hypot(x - PD[0], y - PD[1]); z = G + .035 * N.fbm2(x, y, 3, .35, 3) + .16 * np.clip((4.5 - e) / 4.5, 0, 1) ** 1.5 * (1 + N.fbm2(x, y, 7, .3, 2)) + .03 * np.clip(w / .8, 0, 1); z = np.where((np.abs(x - GX) < 2.6) & (y < 40), G + (z - G) * .25, z); return np.where(r < 6.3, G + (z - G) * np.clip((r - 5.9) / .4, 0, 1), z)
bowl = lambda r: G - DEEP * (1 - np.clip((r - PB) / (PR - PB), 0, 1) ** 2 * (3 - 2 * np.clip((r - PB) / (PR - PB), 0, 1)))
gz = lambda x, y: float(ground(np.array([float(x)]), np.array([float(y)]))[0])


lean = lambda t, seed: .025 * N.fbm2(np.asarray(t, float), np.asarray(t, float) * 0 + 9 * seed, seed + 3, .25, 2)
def wall(a, b, h, seed, mat="plaster_o^brick", gaps=(), glass=True, cap=True):
    """boundary wall from a to b (its front looks to the left of a->b): plaster that has let go of the brick, cement cap with broken bottles. gaps: (from, to) along it"""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; n = np.array([-d[1], d[0]]); r = np.random.default_rng(seed); out = []; sh = []
    cuts = [0.] + [q for g in gaps for q in g] + [L]
    for s0, s1 in zip(cuts[::2], cuts[1::2]):
        if s1 - s0 < .05: continue
        m = max(2, int((s1 - s0) / .50)); t = np.linspace(s0, s1, m + 1); top = h + .06 * N.fbm2(t, t * 0 + 4, 4, .5, 2); zs = np.array([-.35, .10, .30, .60, 1.0, 1.4, 1.8, 2.15, 2.38, 1e9]); c = a + d * t[:, None]; le = lean(t, seed); f = np.stack([np.c_[c + n * .115 + n * le[:, None] * (min(z, h) / h), np.full(m + 1, G) + np.minimum(z, top)] for z in zs], 1); q = Geo(f, grid_faces(m + 1, len(zs)), np.stack([np.repeat(t[:, None], len(zs), 1) + seed * .37, f[..., 2] - G], -1) / TILE["plaster_o"], mat, 60); w = q.V[q.F]; k = np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0]); q = q if k[:, :2].sum(0) @ n > 0 else q.flip(); out.append(q)
        if cap: pr = [(.115, 0.), (.165, .0), (.170, .05), (.07, .10), (-.07, .10), (-.17, .05), (-.165, 0), (-.115, 0)]; V = np.stack([np.c_[c + n * o, G + top + z] for o, z in pr], 1); q = Geo(V, grid_faces(m + 1, len(pr)), np.stack([np.repeat(t[:, None], len(pr), 1), np.repeat(np.cumsum([0, .05, .05, .11, .14, .11, .05, .05])[None], m + 1, 0)], -1) / 1.6, "con_w", 40); w = q.V[q.F]; q = q if np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0])[:, 2].sum() > 0 else q.flip(); out.append(q)
        for e, sg in ((0, -1), (m, 1)):
            if cap and (s0 if e == 0 else L - s1) > .01: p = c[e]; out.append(PG.bx(.26, .30, h + .1, "brick", .01).rot("z", np.degrees(np.arctan2(d[1], d[0]))).mv(p[0] - sg * d[0] * .12, p[1] - sg * d[1] * .12, G + h / 2))
        if glass and cap:
            k = int((s1 - s0) * 4.2); q = r.uniform(s0, s1, k); p = a + d * q[:, None] + n * r.uniform(-.07, .07, k)[:, None]; hh = r.uniform(.03, .10, k); ww = r.uniform(.015, .035, k); an = r.uniform(0, 3.14, k); u = np.stack([np.cos(an), np.sin(an)], 1) * ww[:, None]; z = G + np.interp(q, t, top) + .085; V = np.stack([np.c_[p - u, z], np.c_[p + u, z], np.c_[p + u * r.uniform(-1, 1, k)[:, None], z + hh]], 1).reshape(-1, 3); F = np.arange(3 * k).reshape(-1, 3); sh.append(Geo(np.r_[V, V], np.r_[F, F[:, ::-1] + 3 * k], np.zeros((6 * k, 2)), "bottle_g", 10))
    return merge(out), (merge(sh) if sh else None)
def onwall(g, a, b, h, seed, t, z, dz=.007):
    """lays a picture (wall frame, centred) on the skin of the wall a->b: t metres along it, z metres above the ground"""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; n = np.array([-d[1], d[0]]); u, w = g.V[:, 0].astype(float), g.V[:, 1].astype(float); zz = z + w; k = np.interp(zz, np.minimum([-.35, .10, .30, .60, 1.0, 1.4, 1.8, 2.15, 2.38, 9], h), np.minimum([-.35, .10, .30, .60, 1.0, 1.4, 1.8, 2.15, 2.38, 9], h) / h); m = max(2, int(L / .5)); ts = np.linspace(0, L, m + 1); le = np.interp(t - u if False else t + u, ts, lean(ts, seed)); P = a + d * (t + u)[:, None] + n * (.115 + le * k + dz)[:, None]
    q = g.copy(); q.V = np.c_[P, G + zz].astype(np.float32); f = q.V[q.F]; return q if np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])[:, :2].sum(0) @ n > 0 else _mirror(q)
def _mirror(q): u = q.UV[:, 0]; q = q.flip(); q.UV[:, 0] = u.min() + u.max() - u; return q
WS = dict(south=((X0, Y0), (X1, Y0), 4), west=((X0, Y1), (X0, Y0), 5), north=((X1, Y1), (X0, Y1), 6), east=((X1, Y0), (X1, Y1), 7), outside=((X1, Y0), (X0, Y0), 14))


def gate(rn, dead=False):
    """the park gate: brick piers, two wings with half a sun each, an arch with the name. dict piers, arch, bulbs, leaves {node: (geo, hinge)}"""
    pi, lv = [], {}
    for s in (-1, 1):
        x = GX + s * 2.02; pi += [fine(PG.bx(.62, .62, 3.0, "brick", .012), .5).mv(x, Y0, G + 1.4), PG.bx(.76, .76, .12, "con_w", .02).mv(x, Y0, G + 2.95), PG.bx(.66, .66, .08, "con_w", .02).mv(x, Y0, G + 3.05), PG.off(lathe(np.stack([.20 * np.sin(np.linspace(0, np.pi, 11)), .20 - .20 * np.cos(np.linspace(0, np.pi, 11))], 1), 18, "con_w")).mv(x, Y0, G + 3.07)]
        gl = PG.sun_gate(1.68, 2.0); o = [GX + s * 1.70, Y0, G + .05]; gl = gl if s < 0 else gl.sc(-1, 1, 1); lv["gate_l" if s < 0 else "gate_r"] = (gl.mv(*o), o)
    t = np.linspace(0, np.pi, 17); ar = [PG.tb(np.stack([GX - (1.95 + k) * np.cos(t), 0 * t + Y0, G + 3.02 + (.95 + k) * np.sin(t)], 1), .022, "pl_b", 8) for k in (0, .24)] + [PG.bar([GX - 1.95 * np.cos(q), Y0, G + 3.02 + .95 * np.sin(q)], [GX - 2.19 * np.cos(q + .09 * (-1) ** i), Y0, G + 3.02 + 1.19 * np.sin(q + .09 * (-1) ** i)], .016, .010, "pl_b") for i, q in enumerate(np.linspace(.08, np.pi - .08, 22))]
    ar += [PG.up(PG.pic("toys", 1.72, .80, 4, 3)).mv(GX, Y0 - .045, G + 3.52), PG.up(PG.pic("toys", 1.72, .80, 4, 3)).rot("z", 180).mv(GX, Y0 + .045, G + 3.52), PG.bx(1.76, .075, .84, "pw_w", .006, "x").mv(GX, Y0, G + 3.52)] + [PG.bar([GX + s * .7, Y0, G + 3.94], [GX + s * .62, Y0, G + 4.10], .03, .02, "iron") for s in (-1, 1)]; gb = []
    for i, q in enumerate(np.linspace(.06, np.pi - .06, 19)):
        for sd in (-1, 1): k_, l_ = PG.bulb([GX - 2.07 * np.cos(q), Y0 + sd * .03, G + 3.02 + 1.07 * np.sin(q)], [0, sd, 0], PG.BULB[i % 5] if not dead and rn.random() > .24 else "fbulb_d"); ar.append(k_); gb.append(l_)
    return dict(piers=merge(pi), arch=merge(ar), bulbs=merge(gb), leaves=lv)


TREES = [(0, -31.4, 36.2, 5, 1.0), (0, -33.2, 55.0, 2, 1.05), (0, -21.8, 63.6, 3, 1.1), (1, -4.0, 63.8, 7, 1.0), (0, 8.2, 62.6, 9, 1.15), (0, 8.6, 34.4, 11, 1.0), (1, -29.6, 27.8, 4, .95), (1, 1.2, 28.6, 13, .95)]
def make(name):
    R = Room(name, 1024); rn = np.random.default_rng(21); v = lambda g, n="static", o=None: R.vert(g, n, o) if o is not None else R.vert(g, n)
    def at(g, x, y, yaw=0., z=None, dz=0.): return g.rot("z", yaw).mv(x, y, (gz(x, y) if z is None else z) + dz)
    def org(o, x, y, yaw, z=None): a = np.radians(yaw); return [x + o[0] * np.cos(a) - o[1] * np.sin(a), y + o[0] * np.sin(a) + o[1] * np.cos(a), (gz(x, y) if z is None else z) + o[2]]
    # ---- ground: old lawn with bald patches, trodden earth, leaves along the walls; the pond is cut out
    g = N.terrain(X0 - 1, X1 + 1, Y0 - .6, Y1 + 1, .46, ground, "wild", hole=lambda x, y: np.hypot(x - PD[0], y - PD[1]) < 5.5); TR_ = [(q[1], q[2]) for q in TREES]
    def shade(x, y): e = edge(x, y); t = np.full(np.shape(x), -9.); [np.maximum(t, 1.0 - np.hypot(x - a, y - b) / 3.6, out=t) for a, b in TR_]; return np.maximum(t, .75 - e / 3.4) + .55 * N.fbm2(x, y, 71, .35, 3)
    kw = lambda x, y: np.clip(.62 - worn(x, y) / .62, 0, 1); far_ = lambda x, y: np.clip((worn(x, y) - .45) / .8, 0, 1); kl = lambda x, y: np.clip(shade(x, y) * 1.3, 0, .92) * far_(x, y); km = lambda x, y: np.clip(-shade(x, y) / .25, 0, 1) * far_(x, y) * np.clip(.30 + .55 * N.fbm2(x, y, 73, .22, 2), 0, .75)
    x, y = g.V[:, 0], g.V[:, 1]; tw, tl = kw(x, y)[g.F].max(1), kl(x, y)[g.F].max(1); g.M = np.where(tw > 0, "wild~trail", np.where(tl > 0, "wild~litter", "wild~mud_d")).astype(object); R.mixf["ground"] = lambda P, N_, m: (kw if m.endswith("trail") else kl if m.endswith("litter") else km)(P[:, 0].astype(float), P[:, 1].astype(float)); v(g, "ground")
    a = np.linspace(0, 2 * np.pi, 57); rr = np.array([0, .45, 1.0, 1.6, 2.2, 2.7, 3.2, 3.7, 4.2, 4.7, 5.15, 5.5, 5.95]); V = np.array([[[PD[0] + q * np.cos(t), PD[1] + q * np.sin(t), 0] for q in rr] for t in a]); V[..., 2] = bowl(np.hypot(V[..., 0] - PD[0], V[..., 1] - PD[1])) + .05 * N.fbm2(V[..., 0], V[..., 1], 12, .6, 3) * (np.hypot(V[..., 0] - PD[0], V[..., 1] - PD[1]) < 5.2) - .03 * (np.hypot(V[..., 0] - PD[0], V[..., 1] - PD[1]) > 5.6); V[-1] = V[0]; q = Geo(V, grid_faces(57, 13), V[..., :2] / TILE["mudcrack"], "mudcrack", 180); w = q.V[q.F]; q = q if np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0])[:, 2].sum() > 0 else q.flip(); v(q, "pond"); pz = lambda x, y: float(bowl(np.array([np.hypot(x - PD[0], y - PD[1])]))[0]) + .05 * float(N.fbm2(np.array([float(x)]), np.array([float(y)]), 12, .6, 3)[0])
    st = []; n = 40; ST_A = 0.
    for i in range(n):
        t = 2 * np.pi * (i + .5) / n; dd = (t - ST_A + np.pi) % (2 * np.pi) - np.pi
        if abs(dd) < .15 or i in (13, 14, 27): continue
        st.append(off(rbox(.52, .87 + rn.normal(0, .02), .26, .03, "cslab", "y")).rot("x", rn.normal(0, 1.5)).rot("y", rn.normal(0, 2)).rot("z", np.degrees(t)).mv(PD[0] + 5.68 * np.cos(t), PD[1] + 5.68 * np.sin(t), G - .045 + rn.normal(0, .014)))
    for i, (x, y) in enumerate(((-24.0, 51.4), (-25.9, 50.9))): st.append(off(rbox(.52, .87, .24, .03, "cslab", "y")).rot("x", 14).rot("y", -18 + 30 * i).rot("z", 70 + 60 * i).mv(x, y, pz(x, y) + .07))
    for i in range(6): x = PD[0] + 5.55 - .43 * i; st.append(off(rbox(.46, 1.75, .30, .02, "cslab", "y")).rot("y", rn.normal(0, 1)).mv(x, PD[1], G - .02 - .215 * i - .13))
    st += [Geo(*(lambda q: (q[0], q[1], q[2] / .6))(PG._ring([(.44, .05), (.36, .05), (.36, -.12)], 26)), "iron", 40).mv(PD[0], PD[1], pz(*PD)), lathe([[0, 0], [.36, 0]], 26, "black").mv(PD[0], PD[1], pz(*PD) + .012)] + [PG.bar([PD[0] - np.sqrt(.36 ** 2 - q * q), PD[1] + q, pz(*PD) + .04], [PD[0] + np.sqrt(.36 ** 2 - q * q), PD[1] + q, pz(*PD) + .04], .022, .022, "iron") for q in np.linspace(-.29, .29, 7)]; v(merge(st), "pond")
    v(PG.swan().rot("x", -9).rot("y", 13).rot("z", 118).mv(-27.0, 48.6, pz(-27.0, 48.6) + .02), "pond"); rl = np.random.default_rng(8); t = rl.uniform(0, 6.28, 40); q = 4.2 * np.sqrt(rl.random(40)); P = np.stack([PD[0] + q * np.cos(t), PD[1] + q * np.sin(t)], 1); P = P[(np.hypot(P[:, 0] + 27.0, P[:, 1] - 48.6) > 1.6) & ((P[:, 0] < -23) | (abs(P[:, 1] - 47) > 1.1)) & (np.hypot(P[:, 0] - PD[0], P[:, 1] - PD[1]) > .6)][:26]; v(PG.lotus(np.c_[P, [pz(x, y) for x, y in P]], 3), "pond")
    co = []
    for i in range(46): t, q = rl.uniform(0, 6.28), .5 + abs(rl.normal(0, .9)); x, y = PD[0] + q * np.cos(t), PD[1] + q * np.sin(t); co.append(SM.sw(lathe([[0, 0], [.0115, 0], [.0115, .0018], [0, .0018]], 9, "smalls"), ("silver", "brass", "copper")[i % 3]).rot("x", rl.normal(0, 14)).mv(x, y, pz(x, y) + .006))
    co += [PG.paper_boat().rot("y", 18).rot("z", 40 + 70 * i).mv(x, y, pz(x, y) + .01) for i, (x, y) in enumerate(((-24.4, 46.0), (-26.2, 45.2), (-23.9, 48.0)))]; v(merge(co), "pond")
    # ---- walk of concrete slabs, hopscotch on the long one
    y = Y0 - .3; pv = []
    while y < 38.6:
        L = 3.05 if 30.2 < y < 31.2 else 1.18
        if y > 37.5: L = .9
        hop = L > 2; pv.append(fine(off(rbox(1.62, L - .03, .14, .016, "cslab" if not hop else "con_w", "y")), .5).rot("x", 0 if hop else rn.normal(0, .5)).rot("y", 0 if hop else rn.normal(0, .8)).mv(GX + (0 if hop else rn.normal(0, .02)), y + L / 2, G - .045 + (0 if hop else rn.normal(0, .010))))
        if hop: pv.append(PG.chalk("hop", 1.02, 2.84, 4, 8).mv(GX, y + L / 2, G + .029))
        y += L
    v(merge(pv), "south")
    # ---- walls, gate with an arch
    sgl = []
    def W_(k, **o): a, b, sd = WS[k]; w, g_ = wall(a, b, 2.55, sd, **o); v(w, "wall"); sgl.append(g_) if g_ is not None else None
    W_("south", gaps=((GX - 2.15 - X0, GX + 2.15 - X0),)); W_("outside", gaps=((X1 - GX - 2.15, X1 - GX + 2.15),), cap=False, glass=False); W_("west"); W_("north"); W_("east"); v(merge(sgl), "wall")
    def art(k, n, w, t, z, h=None, tilt=0.): a, b, sd = WS[k]; g_ = PG.wart(n, w, h, max(2, int(w / .4)), max(2, int((h or PG.pic_h(n, w, PG.WA)) / .35))); return onwall(g_.rot("z", tilt), a, b, 2.55, sd, t, z)
    v(merge([art("west", "mural", 8.8, Y1 - 47.0, 1.28), art("south", "letters", 2.1, -19.9 - X0, 1.36), art("south", "height", .48, GX - 3.0 - X0, 1.55, 1.92), art("south", "hands", 1.05, GX - 4.5 - X0, .86), art("south", "missing", .50, GX + 3.1 - X0, 1.50, tilt=2), art("south", "missing", .50, GX + 3.75 - X0, 1.44, tilt=-3), art("outside", "mela", .84, X1 - GX - 3.2, 1.42, tilt=-1.5), art("outside", "missing", .50, X1 - GX + 3.0, 1.42, tilt=3), art("north", "mela", .84, X1 + 6.9, 1.45, tilt=1.5), art("east", "hands", 1.2, 44.6 - Y0, .8), art("north", "missing", .50, X1 + 15.4, 1.40, tilt=-2)]), "wall")
    zz_of = lambda P: P[:, 2].astype(float) - G; al_of = lambda P: P[:, 0].astype(float) + P[:, 1].astype(float); sm_ = lambda a, lo, hi: (lambda t: t * t * (3 - 2 * t))(np.clip((a - lo) / (hi - lo), 0, 1)); R.mixf["wall"] = lambda P, N_, m: np.clip(.10 + .74 * sm_(N.fbm2(al_of(P), zz_of(P) * 1.5, 91, .16, 3) + .55 * np.exp(-np.maximum(zz_of(P), 0) / .30) + .22 * sm_(zz_of(P), 2.15, 2.5), .34, .74), 0, 1); R.dirtf["wall"] = lambda P, N_, m: np.clip(.95 * np.exp(-np.maximum(zz_of(P) - .02, 0) / .30) + .62 * np.clip((zz_of(P) - 1.25) / 1.3, 0, 1) ** 1.6 + .30 * N.fbm2(al_of(P), zz_of(P), 93, .5, 2) + .10, 0, 1)
    q = gate(rn); v(q["piers"], "wall"); v(q["arch"], "wall"); v(q["bulbs"], "bulbs"); [v(g_, k, o) for k, (g_, o) in q["leaves"].items()]
    # ---- the slab of the merry-go-round
    v(PG.foundation().mv(C[0], C[1], G), "slab")
    # ---- fair: booth, striker, speaker, signs, lamps
    bo = PG.booth(); bp = (-7.0, 29.9, -78.); v(at(PG.on4(merge([bo["booth"], bo["bulbs"]])), *bp), "fair"); v(at(bo["booth_door"], *bp), "booth_door", org(PG.O["booth_door"], *bp))
    sk = PG.striker(); sp = (-4.3, 36.6, -66.); v(at(sk["tower"], *sp), "fair"); v(at(PG.on4(sk["bulbs"]), *sp), "fair"); [v(at(sk[k], *sp), k, org(PG.O[k], *sp)) for k in ("puck", "pad", "gong")]; v(at(sk["mallet"], *sp), "mallet", org((-1.02, -.16, .02), *sp))
    v(at(PG.speaker(), -9.2, 37.8, 200), "fair"); v(at(PG.arrows(), -10.2, 34.2, 0), "fair"); v(at(PG.board("rules"), -14.9, 29.4, 14), "south"); v(at(PG.board("pond", .74, None, .78, -4), -19.0, 44.3, 84), "west")
    LP = [(-14.7, 27.6, 165, 0), (-9.3, 40.0, -60, 1.5), (-18.9, 42.0, 60, -2), (-6.2, 54.2, -40, 0), (-17.6, 54.4, 40, 3), (-22.6, 33.8, 20, 0), (-31.0, 43.2, -120, 2.5)]; lp = []
    for i, (x, y, yaw, le) in enumerate(LP): p_, b_ = PG.lamp(3.7, "lamp4", le); v(at(p_, x, y, yaw), "lamps"); v(at(b_, x, y, yaw), "lamps"); q = np.array([[0, -.55, 3.60]]); a_ = np.radians(yaw); lp.append([x + .55 * np.sin(a_), y - .55 * np.cos(a_), gz(x, y) + 3.58])
    v(at(PG.penguin(1), -9.1, 31.6, -34), "fair"); v(at(PG.penguin(2), -18.6, 45.2, 118), "west"); v(at(PG.pump(), -21.6, 28.6, 200), "south"); v(at(PG.kulfi_cart().rot("y", 1.2), -7.3, 33.7, 78), "fair")
    v(PG.balloon("lac_r", 1.5, 3).mv(-11.02, 26.55, gz(-11, 26.5) + 1.52), "balloon", [-11.02, 26.55, gz(-11, 26.5) + .02]); v(merge([PG.balloon(c, .5, i, t_).rot("x", 176 - 20 * i).rot("z", 90 * i).mv(x, y, gz(x, y) + .13) for i, (c, x, y, t_) in enumerate((("pnt_y", -7.0, 34.7, .8), ("lac_r", -8.6, 34.4, 1.), ("en_g", -10.6, 47.8, .9)))]), "fair")
    # ---- strings of bulbs from pole to pole round the slab, from the gate and to the booth
    PO = [(C[0] + 8.3 * np.cos(np.radians(k)), C[1] + 8.3 * np.sin(np.radians(k))) for k in (28, 88, 148, 212, 272 - 14, 328)]; po = []; H_ = 3.95
    for i, (x, y) in enumerate(PO): le = rn.normal(0, .05, 2); po.append([x + le[0], y + le[1], gz(x, y) + H_]); v(merge([PG.tb([[x, y, gz(x, y) - .3], po[-1]], .032, "pl_w", 9), PG.lump(.17, .08, i).mv(x, y, gz(x, y)), PG.tb([po[-1], np.array(po[-1]) + [0, 0, .06]], .012, "iron", 6)]), "bulbs")
    top = lambda a: np.array(a) + [0, 0, .02]; LI = [(po[i], po[(i + 1) % 6], .62, 15) for i in range(6)] + [([GX - 2.02, Y0, G + 3.3], po[4], .8, 24), ([GX + 2.02, Y0, G + 3.3], org((0, -.08, 3.1), *bp), .35, 9), (org((0, -.08, 3.1), *bp), org((0, -.1, 5.25), *sp), .5, 14), (org((0, -.1, 5.25), *sp), po[5], .5, 12)]; bl = []
    for i, (a_, b_, sg, n) in enumerate(LI): w_, l_ = PG.bulbs(top(a_), top(b_), sg, n, i, .24); v(w_, "bulbs"); v(l_, "bulbs"); a_, b_ = np.array(a_), np.array(b_); bl += [(a_ + (b_ - a_) * q - [0, 0, 4 * sg * q * (1 - q) + .06]).tolist() for q in (.25, .75)]
    # ---- things to play on
    v(at(PG.slide(), -20.2, 57.2, 39.5), "slide", [-20.2, 57.2, gz(-20.2, 57.2)]); v(at(PG.dome(), -29.5, 57.5, 12), "dome", [-29.5, 57.5, gz(-29.5, 57.5)]); v(at(PG.monkey(), -26.6, 62.4, 12), "west"); v(at(PG.rocket(), -11.0, 61.0, -6), "north"); v(at(PG.haathi(), 2.0, 57.2, -46.), "haathi"); v(at(PG.sandpit(), -19.6, 32.2, 30), "south"); v(at(PG.pipes(), -28.4, 30.4, 40), "south"); v(at(PG.tyres(7, .66), -22.9, 37.4, -8, dz=-.02), "south")
    ss = PG.seesaw(); q = (-4.0, 48.2, 64.); v(at(ss["base"], *q), "east"); v(at(ss["see_plank"], *q), "see_plank", org(PG.O["see_plank"], *q)); ck = PG.chakkar(); q = (-4.4, 42.4, 15.); v(at(ck["base"], *q), "east"); v(at(ck["chakkar"], *q), "chakkar", org((0, 0, 0), *q))
    for k, x, y, yaw in (("ghoda", -16.4, 36.6, 72.), ("batakh", -17.7, 38.3, 60.), ("machhli", -19.0, 40.0, 48.)): v(at(PG.rider(k), x, y, yaw), "r_" + k, [x, y, gz(x, y)])
    sw, xs = PG.swingset(4); q = (3.6, 41.5, 90., gz(3.6, 41.5)); v(at(sw["frame"], *q), "swingframe"); [v(at(sw[f"swing_{i}"], *q), f"swing_{i}", org((x, 0, PG.O["swing_z"]), *q)) for i, x in enumerate(xs)]
    BN = [(-16.5, 40.9, 132, 0, 0), (-7.5, 40.7, -133, 0, 1), (-7.2, 50.0, -45, 1, 1), (-17.0, 49.6, 46, 0, 2)]
    for i, (x, y, yaw, k, sd) in enumerate(BN): v(at(PG.bench(k, sd), x, y, yaw), f"bench_{i}", [x, y, gz(x, y)])
    # ---- lost things
    v(at(PG.ball_(), 8.9, 48.6, 40), "east"); v(PG.bat().rot("x", -12).rot("z", -90).mv(11.62, 49.2, gz(11.6, 49.2) - .0), "east"); v(PG.chalk("stumps", .60, 1.2, 2, 3).rot("x", 90).rot("z", -90).mv(X1 - .165, 50.0, gz(11.8, 50) + .62), "east"); v(at(PG.marbles(), -13.6, 41.6, 0, dz=.004), "east"); import suite as SU
    v(at(SU.shoe("child", 1, 3), -21.6, 50.9, 70, z=None), "west"); v(at(PG.paper_boat(), -13.9, 33.2, 60, dz=.01), "south"); v(at(ST.party_hat(seed=1).rot("x", 78), -10.2, 47.9, 30, z=G + .27), "slab")
    # ---- trees, one with the tyre, one with the kite
    lf, tr = [], []; TR = TREES
    for l, x, y, sd, s in TR: b, q = FL.oak(l, sd, s, .15); tr.append(b.mv(x, y, gz(x, y) - .05)); lf.append(q.mv(x, y, gz(x, y) - .05))
    b = tr[0]; q = b.V - [-31.4, 36.2, gz(-31.4, 36.2)]; r_ = np.hypot(q[:, 0], q[:, 1]); a_ = np.degrees(np.arctan2(q[:, 1], q[:, 0])); k = (r_ > 1.5) & (r_ < 2.8) & (q[:, 2] > 2.9) & (q[:, 2] < 4.4); print("  limb candidates", k.sum()); hp = b.V[k][np.argmin(np.abs(a_[k] - 0) + 4 * np.abs(q[k][:, 2] - 3.6))] if k.any() else np.array([-29.4, 36.2, G + 3.5]); Lr = hp[2] - gz(hp[0], hp[1]) - 1.05; v(PG.tyre_swing(max(1.2, Lr - .0) - .30).mv(*hp), "tyre_swing", hp.tolist())
    for sd, x, y, h, r in ((3, -32.6, 40.8, 8.5, .30), (8, 9.4, 55.4, 9.5, .32), (14, -14.6, 64.6, 9., .30)): b, t_ = FL.dead(sd, h, r); tr.append(b.mv(x, y, gz(x, y) - .05)); lf.append(t_.mv(x, y, gz(x, y) - .05))
    v(merge([PG.kite(1.3).rot("x", 62).rot("z", 140).mv(-31.4, 41.7, G + 4.4)]), "west")
    for i, (x, y) in enumerate(((-34.4, 31.6), (-34.6, 40.4), (-34.4, 60.6), (-31.0, 65.2), (-25.4, 65.4), (-18.2, 65.6), (-8.0, 65.6), (2.0, 65.4), (10.6, 65.0), (10.4, 58.8), (10.8, 45.6), (10.6, 39.2), (10.4, 29.4), (5.4, 27.0), (-3.0, 27.0), (-17.8, 26.8), (-23.6, 27.2), (-33.4, 27.4), (-1.6, 61.4), (-24.4, 60.0), (-34.4, 42.0), (6.6, 65.2), (-15.6, 60.4))): b, q = FL.bush(0 if i % 3 else 1, i, 1.0 + .7 * rn.random()); tr.append(b.mv(x, y, gz(x, y) - .04)); lf.append(q.mv(x, y, gz(x, y) - .04))
    v(merge(tr), "trees"); v(merge(lf), "leaf"); fa, fl_ = [], []
    for i in range(30):
        t = i / 30 * 2 * np.pi + rn.normal(0, .05); x, y = -12 + rn.uniform(33, 40) * np.cos(t), 46 + rn.uniform(30, 36) * np.sin(t)
        if y < 24: continue
        b, q = FL.pine(2, i, rn.uniform(.9, 1.35)) if i % 3 else FL.oak(2, i, rn.uniform(1.0, 1.3)); fa.append(b.mv(x, y, G - .2)); fl_.append(q.mv(x, y, G - .2))
    v(merge(fa), "far"); v(merge(fl_), "far"); so = []
    for k, x, y, s, yaw in ((0, -31.8, 49.6, .55, 40), (1, -19.4, 50.6, .8, 10), (2, -20.6, 42.0, .7, 80), (1, -31.0, 42.4, .9, 200), (0, 10.0, 60.6, .6, 120), (2, -6.2, 58.8, .55, 20), (1, 6.8, 48.0, .5, 60), (0, -34.0, 34.6, .5, 10), (2, -24.0, 53.4, .6, 140), (1, -3.6, 31.6, .55, 220)): so.append(FL.stone(k, 1, s, yaw).mv(x, y, gz(x, y) - .06))
    v(merge(so), "west")
    # ---- grass: high along the walls and round every post, thin in the open, none where people walk
    p = np.stack([rn.uniform(X0 + .3, X1 - .3, 17000), rn.uniform(Y0 + .4, Y1 - .3, 17000)], 1); w = worn(p[:, 0], p[:, 1]); e = edge(p[:, 0], p[:, 1]); q = np.hypot(p[:, 0] - PD[0], p[:, 1] - PD[1]); ob = [(-20.2, 57.2, .5), (-7.0, 29.9, .85), (-4.3, 36.6, .9), (-28.4, 30.4, 1.4), (-19.6, 32.2, 1.75), (2.0, 57.2, 1.7), (-12, 45, 3.4)]; k = (w > .10) & (q > 6.15) & (N.fbm2(p[:, 0], p[:, 1], 81, .33, 3) + .9 * np.exp(-e / 2.2) + .5 * np.exp(-w / .5) > rn.uniform(-.75, .85, len(p))) & ~((np.abs(p[:, 0] - GX) < .95) & (p[:, 1] < 38.8))
    for a_, b_, r_ in ob: k &= np.hypot(p[:, 0] - a_, p[:, 1] - b_) > r_
    p = p[k]; p = p[~((p[:, 0] < -32.4) & (np.abs(p[:, 1] - 47.) < 5.0) & (rn.random(len(p)) < .72))]; m = FL.meadow(p, ground(p[:, 0], p[:, 1]), 5, .45, .42, .05); print("  clumps", len(p), len(m.F))
    c_ = m.V[m.F].mean(1); [v(m.copy().keep(j), n_) for n_, j in (("grass_w", c_[:, 0] < -20), ("grass_s", (c_[:, 0] >= -20) & (c_[:, 1] < 44)), ("grass_n", (c_[:, 0] >= -20) & (c_[:, 1] >= 44)))]
    t = rl.uniform(0, 6.28, 150); q = rl.uniform(5.75, 6.25, 150); P = np.stack([PD[0] + q * np.cos(t), PD[1] + q * np.sin(t)], 1); P = P[(P[:, 0] < -20.5) | (abs(P[:, 1] - 47) > 1.2)]; t2 = rl.uniform(0, 6.28, 70); q2 = rl.uniform(3.2, 5.0, 70); P2 = np.stack([PD[0] + q2 * np.cos(t2), PD[1] + q2 * np.sin(t2)], 1); P2 = P2[(abs(P2[:, 1] - 47) > 1.2) | (P2[:, 0] < -25)]; v(merge([FL.weeds(np.c_[P, ground(P[:, 0], P[:, 1])], FL.TALL + FL.MIXED, 7, (.5, .95), 3, 2), FL.weeds(np.c_[P2, [pz(x, y) for x, y in P2]], FL.DRY + FL.TALL[:2], 9, (.5, 1.0), 3, 1)]), "grass_w")
    # ---- light and data
    for p_ in bl: R.light("point", p_, 26, 0, r=.05)
    for q in (.2, .5, .8): R.light("point", [GX - 2.05 * np.cos(q * np.pi), Y0 + .25, G + 3.02 + 1.0 * np.sin(q * np.pi)], 18, 0, r=.05)
    for p_ in lp: R.light("point", p_, 60, 1, r=.05)
    R.light("world", None, .22, 2); R.light("sun", [0, 0, 60], .55, 2, dir=O.MOON.tolist(), angle=.12); R.light("sun", [0, 0, 60], 6.0, 3, dir=O.STORM.tolist(), angle=.05); R.light("world", None, .25, 3)
    [R.light("point", org(o, *sp), w_, 4, r=.06) for o, w_ in (((0, -.55, 4.98), 40), ((0, -.42, 3.4), 24), ((0, -.42, 1.8), 24))]; R.light("point", org((0, -.10, 2.0), *bp), 14, 4, r=.03); R.light("point", org((0, -.95, 2.1), *bp), 22, 4, r=.05); R.light("point", [C[0], C[1], G + 1.0], 130, 5, r=.12)
    R.block += [O.box(-18, 18, -1.6, 15.8, G, O.EAVES), O.box(-36, 12, 25.0, 25.28, G, G + 1.8)]; b_ = lambda x0, y0, x1, y1, z1=3., **k: dict(b=[round(float(q), 3) for q in (x0, y0, x1, y1)], z=[G - 1.6, z1], **k); c_ = lambda x, y, r, h=2.2, **k: dict(c=[float(x), float(y), r], z=[G - 1.6, G + h], **k); sg = lambda a, b, t_, h=2.2, **k: dict(s=[float(q) for q in (*a, *b)], t=t_, z=[G - 1.6, G + h], **k); loc = lambda o, q: org((*o, 0), *q)[:2]
    q_sl = (-20.2, 57.2, 39.5); q_ha = (2.0, 57.2, -46.); q_mb = (-26.6, 62.4, 12); q_se = (-4.0, 48.2, 64.); q_sw = (3.6, 41.5, 90.)
    col = [b_(X0 - .5, Y0 - .5, GX - 1.72, Y0 + .2), b_(GX + 1.72, Y0 - .5, X1 + .5, Y0 + .2), b_(X0 - .5, Y0, X0 + .2, Y1), b_(X1 - .2, Y0, X1 + .5, Y1), b_(X0, Y1 - .2, X1, Y1 + .5), sg((GX - 1.7, Y0), (GX, Y0), .1, 2.2, id="gate_l"), sg((GX, Y0), (GX + 1.7, Y0), .1, 2.2, id="gate_r"),
        sg(loc((0, -.5), bp), loc((0, .5), bp), 1.35, 3), sg(loc((-.42, .05), sp), loc((.42, .05), sp), .85, 3), c_(*loc((0, -.80), sp), .24, .5), c_(*loc((1.12, -.2), sp), .16, 1.3), sg(loc((0, -4.5), q_sl), loc((0, -1.2), q_sl), .55, 1.2, id="slide"), sg(loc((0, -1.2), q_sl), loc((0, 1.9), q_sl), .75, 3, id="slide_2"), sg(loc((0, -.4), q_ha), loc((0, 2.4), q_ha), 1.7, 3), sg(loc((0, -3.8), q_ha), loc((0, -.6), q_ha), .85, 1.6), c_(-11, 61, .95, 3)] + [c_(-11 + 1.25 * np.cos(np.radians(t - 6)), 61 + 1.25 * np.sin(np.radians(t - 6)), .22, 1.2) for t in (45, 135, 225, 315)]
    col += [c_(-29.5 + 1.95 * np.cos(np.radians(k * 36 + 12)), 57.5 + 1.95 * np.sin(np.radians(k * 36 + 12)), .16, .9, id="dome") for k in range(10)] + [c_(*loc((s * 1.75, e_ * .33), q_mb), .10) for s in (-1, 1) for e_ in (-1, 1)] + [sg(loc((0, -1.7), q_se), loc((0, 1.7), q_se), .30, .8), c_(-4.4, 42.4, 1.24, 1.0, id="chakkar"), sg((-29.1, 29.8), (-27.7, 31.0), 2.3, 2.3), sg((-24.8, 37.7), (-21.0, 37.1), .30, .5)] + [c_(x, y, .34, 1.1, id="r_" + k) for k, x, y in (("ghoda", -16.4, 36.6), ("batakh", -17.7, 38.3), ("machhli", -19.0, 40.0))] + [c_(*loc((x, e_ * .95), q_sw), .10) for x in (-3.7, 0, 3.7) for e_ in (-1, 1)]
    col += [sg(loc((-.62, .02), b[:3]), loc((.62, .02), b[:3]), .55, .9, id=f"bench_{i}") for i, b in enumerate(BN)] + [c_(x, y, .12, 4) for x, y, *_ in LP] + [c_(x, y, .06, 4) for x, y in PO] + [c_(-9.1, 31.6, .36, 1.1), c_(-18.6, 45.2, .36, 1.1), b_(-22.5, 27.7, -20.7, 29.5, G + .12), c_(-21.6, 28.6, .2, 1.4), sg((-7.43, 33.1), (-7.17, 34.3), .8, 1.1), c_(-9.2, 37.8, .09, 4), c_(-10.2, 34.2, .10), sg(loc((-.45, .03), (-14.9, 29.4, 14)), loc((.45, .03), (-14.9, 29.4, 14)), .12), sg(loc((-.4, .03), (-19.0, 44.3, 84)), loc((.4, .03), (-19.0, 44.3, 84)), .12), c_(-27.0, 48.6, 1.0, 1.)] + [c_(x, y, .42 * s, 4) for _, x, y, _, s in TR] + [c_(x, y, .34, 4) for x, y in ((-32.6, 40.8), (9.4, 55.4), (-14.6, 64.6))] + [c_(x, y, .62 * s + .15, 1.) for k, x, y, s, _ in ((0, -31.8, 49.6, .9, 0), (1, -19.4, 50.6, .8, 0), (2, -20.6, 42.0, .7, 0), (1, -31.0, 42.4, .9, 0))]
    disc = lambda x, y, r, z, m: dict(b=[x - r, y - r, x + r, y + r], bowl=[x, y, 0., r], z0=z, z1=z, m=m); px, py = PD.tolist()
    R.meta.update(col=col, peel=.30, floor=[dict(b=[X0, Y0 - .4, X1, Y1], z=G, m="grass", hole=[px, py, PR]), dict(b=[px - PR, py - PR, px + PR, py + PR], bowl=[px, py, PB, PR], z0=G - DEEP, z1=G, m="mud"), dict(b=[GX - .8, Y0 - .5, GX + .8, 38.4], z=G + .025, m="stone"), disc(C[0], C[1], 3.22, G + .20, "stone"), disc(-19.6, 32.2, 1.62, G + .22, "sand"), disc(-4.4, 42.4, 1.2, G + .285, "metal"), disc(px, py, .40, G - DEEP + .05, "metal")] + [disc(a_, b_, r_ * .8, G + .002, "gravel") for a_, b_, r_ in PADS[1:]],
        pt=dict(gate=[GX, Y0 - 1.6, G, 0], start=[GX, Y0 + 1.6, G, 0], slab=[C[0], C[1], G + .2, 0], pond=[px, py, G - DEEP, 0], striker=org((0, -1.75, 0), *sp) + [math.degrees(math.atan2(np.sin(np.radians(-sp[2])), np.cos(np.radians(-sp[2]))))], pad=org((0, -.82, .42), *sp) + [0], bell=org(tuple(PG.O["gong"]), *sp) + [0], mallet=org((-1.02, -.16, .5), *sp) + [0], booth=org((0, -1.2, 0), *bp) + [0], swing=[3.6, 41.5, G + .5, 90], slide=[-20.2, 57.2, G, 0], dome=[-29.5, 57.5, G, 0], rocket=[-11, 61, G, 0], haathi=[2.0, 57.2, G, 0], speaker=[-9.2, 37.8, G + 3.3, 0], tyre=[float(hp[0]), float(hp[1]), float(hp[2]), 0], stumps=[X1 - .3, 50, G + .6, 90]), eye=[C[0], C[1] - 6, .6], cap=[1, 1, 1, .15, 1, 1], levels=[0, .8, 1, 0, 0, 0], probe_at=[[x, y, G + h] for x, y in ((-12, 27), (-12, 31), (-12, 36), (-12, 40), (-15.5, 45), (-8.5, 45), (-12, 49), (-12, 45), (-7, 34), (-6.6, 37), (-9, 30.5), (-18, 35), (-22, 34), (-25, 37), (-19, 46), (-22.5, 46), (-25.5, 45), (-26, 49), (-30, 47), (-24, 54), (-18, 53), (-21, 52), (-27, 58), (-31, 61), (-12, 57), (-9, 55), (-4, 52), (-3, 55), (3, 53), (0, 47), (-1, 43), (1.5, 39), (6, 44), (7, 50), (0, 33), (5, 31), (-30, 34), (-14, 60), (-7, 61), (5, 60), (-20, 30), (-9, 33), (-32.5, 47), (-30, 40)) for h in (.4, 1.6)])
    return R


if __name__ == "__main__":
    import house as H
    H.main(make)
