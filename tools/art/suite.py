"""python suite.py suite OUTDIR [--quick|--mid]   the master suite on the top floor. There is no bed: a high chair for a grown man stands there. x -5..5, y 0 (double door) .. 12.5, 5.6 m high.
South of the door a short vestibule, y -3.2..-.16. Keys hang from the ceiling, one for every guest; their shoes stand along the carpet and look at him.
Groups: 0 candle stand on the left of the chair, 1 the one on the right, 2 the lamp behind the chair (it shines through the keyhole), 3 lamps at the door, 4 moon in the windows, 5 lightning."""
import sys, os
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from kit import *
import kit, room as RM
from room import *
import house as H, props as P, lux as X
from house import CORNICE
RM.ALB.update(brass_p=.35, lacquer=.02, drape=.06, leather_t=.10, ivory=.5, chrome=.4, key_iron=.12, key_brass=.32, key_iron_h=.12, key_brass_h=.32, black=.02, thread_h=.03, canvas_c=.35)
kit.TILE.update(brass_p=1.0, lacquer=1.0, drape=.9, leather_t=1.0, ivory=1.0, key_iron=.6, key_brass=.5, key_iron_h=.6, key_brass_h=.5, thread_h=1.0, canvas_c=1.0)
A = lambda *q: np.array(q, float); mm = np.linalg.norm; X0, X1, Y1, HT, WH = -5.0, 5.0, 12.5, 5.6, 1.25; DZ = .48; CY = 11.0; HS = 1.40
def box(x0, x1, y0, y1, z0, z1, mat, b=.004, grain="z", open_=""): return rbox(x1 - x0, y1 - y0, z1 - z0, b, mat, grain, open_=open_).mv((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
def plain(x0, x1, y0, y1, z0, z1, mat):
    """twelve triangles"""
    p = [[x, y, z] for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]; f = [[0, 2, 3], [0, 3, 1], [4, 5, 7], [4, 7, 6], [0, 1, 5], [0, 5, 4], [2, 6, 7], [2, 7, 3], [0, 4, 6], [0, 6, 2], [1, 3, 7], [1, 7, 5]]; return Geo(p, f, np.array(p)[:, :2] + np.array(p)[:, 2:], mat, 20)
def lean(g, H_, dx, dy): g.V = g.V + np.stack([(1 - g.V[:, 2] / H_) * dx, (1 - g.V[:, 2] / H_) * dy, 0 * g.V[:, 2]], 1).astype(np.float32); return g


def key(L=.13, seed=0, mat="key_iron"):
    """an old door key that hangs from its ring. Origin = the hook"""
    q = np.random.default_rng(seed); r = L * .165; t = np.linspace(0, 2 * np.pi, 11); g = [tube(np.stack([r * .92 * np.cos(t), 0 * t, -r + r * np.sin(t)], 1), L * .024, 4, mat, caps=False)]
    if seed % 3 == 1: g += [tube(np.stack([s * r * .95 + r * .42 * np.cos(t[::2]), 0 * t[::2], -r * 1.05 + r * .42 * np.sin(t[::2])], 1), L * .018, 4, mat, caps=False) for s in (-1, 1)]
    g.append(lathe([[L * .030, -2 * r - .001], [L * .048, -2 * r - L * .03], [L * .030, -2 * r - L * .06], [L * .028, -L * .97], [0, -L]][::-1], 6, mat)); b = L * (.15 + .05 * q.random()); z = -L * .97
    for a, h in ((0, L * .055), (L * .085, L * .045), (L * .15, L * .05))[:2 + seed % 2]: g.append(plain(L * .015, b * (1 - .25 * (a > 0) * q.random()), -L * .014, L * .014, z + a, z + a + h, mat))
    return merge(g).rot("z", q.uniform(0, 360))


def shoe(kind, s, seed=0):
    """one shoe, heel at the origin, toe to +y. s = +1 right foot, -1 left"""
    q = np.random.default_rng(seed); L, W, mat, up, hh = dict(ox=(.295, .100, "leather", 1.0, .026), brown=(.285, .098, "leather_t", 1.0, .024), boot=(.300, .106, "leather", 1.75, .032), pump=(.245, .082, "lacquer", .62, .055), child=(.165, .066, "leather_t", 1.0, .014), white=(.150, .062, "canvas_c", .95, .010), chappal=(.270, .098, "leather_t", .55, .012))[kind]
    n, m = 17, 11; u = np.linspace(0, 1, n); th = np.linspace(0, np.pi, m); hw = W / 2 * np.interp(u, [0, .05, .16, .42, .70, .88, .97, 1], [.40, .66, .78, .74, 1, .86, .50, .16]); ht = .078 * L / .29 * np.interp(u, [0, .04, .16, .40, .55, .72, .88, .97, 1], [.84 * up, up, 1.08 * up, 1.0 * up, .92, .72, .56, .40, .20]); z0 = np.interp(u, [0, .25, .42, .70, 1], [hh, hh, .5 * hh + .006, .010, .016]); cx = s * W * .10 * np.sin(np.pi * np.clip(u * 1.1, 0, 1)) - s * W * .10 * (u > .75) * (u - .75) * 2
    top = np.stack([cx[:, None] + hw[:, None] * np.cos(th), np.repeat(u[:, None] * L, m, 1), z0[:, None] + ht[:, None] * np.sin(th) ** .62], -1); uv = np.stack([np.repeat(u[:, None] * L, m, 1), np.repeat(th[None] * W / 2, n, 0)], -1) / kit.TILE.get(mat, 1); g = [Geo(top, grid_faces(n, m).reshape(-1, 3), uv, mat, 60)]
    o = np.concatenate([np.stack([cx + hw * 1.07 + .002, u * L], 1), np.stack([cx - hw * 1.07 - .002, u * L], 1)[::-1]]); z = np.r_[z0, z0[::-1]]; k = len(o); S = np.concatenate([np.c_[o, z + .003], np.c_[o, z - .010]]); f = [[i, i + k, (i + 1) % k + k] for i in range(k)] + [[i, (i + 1) % k + k, (i + 1) % k] for i in range(k)]; g.append(Geo(S, f, S[:, :2], "lacquer", 40))
    e = 5; hv = np.concatenate([np.c_[o[:e], z[:e] - .008], np.c_[o[-e:], z[-e:] - .008]]); lo = hv * [1 if kind != "pump" else .5, 1 if kind != "pump" else .6, 0]; w_ = 2 * e; g.append(Geo(np.concatenate([hv, lo]), [[i, i + w_, (i + 1) % w_ + w_] for i in range(w_)] + [[i, (i + 1) % w_ + w_, (i + 1) % w_] for i in range(w_)], np.zeros((2 * w_, 2)), "lacquer", 30))
    a, b = (1, 7) if kind != "pump" else (1, 11); a, b = (0, 14) if kind == "chappal" else (a, b); c0, c1 = 2, m - 3; pt = top[a:b + 1, c0:c1 + 1].copy(); pt[..., 2] += .0016; g.append(Geo(pt, grid_faces(b + 1 - a, c1 + 1 - c0), np.zeros((*pt.shape[:2], 2)), "black" if kind != "chappal" else "leather_t", 60)); rim = np.concatenate([pt[:, 0], pt[-1, 1:], pt[::-1, -1][1:], pt[0, ::-1][1:]]); g.append(tube(rim, .0032, 4, mat, caps=False))
    if kind in ("ox", "brown", "boot", "child", "white"): g += [tube(np.stack([top[i, 3], (top[i, 3] + top[i, m - 4]) / 2 + [0, 0, .010], top[i, m - 4]]), .0016, 4, "lacquer" if kind != "white" else mat, caps=False) for i in (8, 9, 10)]
    return merge(g)


def pair(kind, seed): q = np.random.default_rng(seed); w = .062 if kind not in ("child", "white") else .042; return merge([shoe(kind, s, seed).rot("z", q.normal(0, 1.2)).mv(s * w, q.normal(0, .003), 0) for s in (-1, 1)])


def case(w, h, d, seed, mat="leather_t"):
    """an old suitcase that lies on its back"""
    q = np.random.default_rng(seed); g = [rbox(w, h, d, .018, mat, "x", uvs=None).mv(0, 0, d / 2), rbox(w + .004, h + .004, .006, .002, "lacquer", "x").mv(0, 0, d * .62)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            for z in (.022, d - .022): g.append(rbox(.05, .05, .05, .014, "brass_p").mv(sx * (w / 2 - .020), sy * (h / 2 - .020), z + (-.001 if z < .1 else .001)))
        g.append(rbox(.032, h + .010, d + .008, .003, "leather", "y").mv(sx * w * .27, 0, d / 2)); g.append(rbox(.042, .010, .050, .002, "brass_p").mv(sx * w * .27, -h / 2 - .006, d * .62))
    g.append(tube(catmull([[-.07, -h / 2 - .004, d * .62], [-.066, -h / 2 - .036, d * .62], [0, -h / 2 - .044, d * .62], [.066, -h / 2 - .036, d * .62], [.07, -h / 2 - .004, d * .62]], 5), .0085, 7, "leather")); return merge(g)


def torchere(seed):
    """a tall candle stand, seven lights. Returns geometry and the places of the flames"""
    g = [lathe([[0, .16], [.030, .16], [.044, .20], [.030, .235], [.020, .27], [.026, .36], [.034, .42], [.026, .48], [.016, .56], [.014, 1.02], [.026, 1.05], [.036, 1.10], [.024, 1.15], [.014, 1.19], [.013, 1.52], [.030, 1.55], [.040, 1.60], [.020, 1.64], [.016, 1.70]], 18, "iron")]; fl = []
    for k in range(3): g.append(tube(catmull([[.012, 0, .24], [.085, 0, .235], [.165, 0, .15], [.205, 0, .045], [.245, 0, .012], [.262, 0, .030]], 6), np.linspace(.015, .009, 31), 8, "iron").rot("z", 120 * k + 30))
    for k in range(7):
        if k == 6: x, z, a = 0, 1.72, 0
        else: x, z, a = .245, 1.60, 60 * k; g.append(tube(catmull([[.012, 0, 1.50], [.10, 0, 1.43], [.20, 0, 1.46], [.245, 0, 1.585]], 6), np.linspace(.0095, .007, 19), 7, "iron").rot("z", a)); g.append(tube([[.10 + .038 * np.cos(t) * (1 - t / 9), 0, 1.50 + .038 * np.sin(t) * (1 - t / 9)] for t in np.linspace(-1.6, 6, 20)], np.linspace(.006, .003, 20), 5, "iron").rot("z", a))
        h = .10 + .09 * np.random.default_rng(seed * 10 + k).random(); g.append(merge([lathe([[0, 0], [.018, 0], [.030, .004], [.046, .014], [.049, .020], [.046, .019], [.028, .009], [.016, .010], [.016, .030], [0, .030]], 16, "iron"), P.candle(h, .0135, seed * 10 + k).mv(0, 0, .020)]).mv(x, 0, z).rot("z", a)); c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); fl.append([c * x, s * x, z + .020 + h + .022])
    return merge(g), fl


def crest(w, h, th=.07):
    """the head of the chair: a carved plate with a keyhole cut through it. XZ plane, bottom edge at z = 0, front to -y"""
    n = 96; a = np.linspace(0, 2 * np.pi, n + 1)[:-1]; kc = .46 * h; r = .118
    d = np.stack([np.sin(a), np.cos(a)], 1)                                                               # clockwise from the top
    kh = [];
    for x, z in d:                                                                                         # keyhole: a circle with a skirt
        t = r; ang = np.arctan2(x, -z)                                                                     # 0 = down
        if abs(ang) < 1.2: k = 2.35 * r; e = .50 * r + .22 * k; f = k / max(-z, 1e-3) if abs(x / max(-z, 1e-3)) < e / k else 1e9; s = (.50 * r) / max(abs(x) - .22 * max(-z, 1e-3), 1e-4) if abs(x) > .22 * max(-z, 0) else 1e9; t = max(r, min(f, s))
        kh.append([x * t, z * t + kc])
    kh = np.array(kh); u = np.linspace(0, 1, 400); s_ = np.linspace(-1, 1, 400)
    top = lambda x: h * (1 - .42 * np.abs(x) ** 1.5 - .13 * np.exp(-((np.abs(x) - .60) / .13) ** 2) + .10 * np.exp(-((np.abs(x) - .90) / .10) ** 2)); hw = w / 2; ou = np.concatenate([np.stack([s_ * hw, top(s_)], 1), np.stack([np.full(60, hw), np.linspace(top(1.), 0, 60)], 1)[1:], np.stack([np.linspace(hw, -hw, 200), np.zeros(200)], 1)[1:], np.stack([np.full(60, -hw), np.linspace(0, top(1.), 60)], 1)[1:-1]])
    an = np.arctan2(ou[:, 0], ou[:, 1] - kc) % (2 * np.pi); o = np.argsort(an); out = np.stack([np.interp(a, an[o], ou[o, c], period=2 * np.pi) for c in (0, 1)], 1)
    ks = np.array([0, .05, .12, .22, .36, .55, .74, .88, .95, 1.]); hz = np.array([0, .014, .020, .012, .004, .010, .004, .014, .020, 0.]) + th / 2; sw = np.sin(np.arange(n) * 2 * np.pi / 12) * .006
    P_ = np.stack([np.concatenate([kh + (out - kh) * k, np.zeros((n, 1))], 1)[:, [0, 2, 1]] for k in ks]); P_[..., 1] = -hz[:, None] - sw[None] * ((ks > .3) * (ks < .8))[:, None]; f = grid_faces(len(ks), n, closev=True); uv = P_[..., [0, 2]] / 1.2; g = [Geo(P_, f, uv, "oak_dark", 42)]
    B = P_[[0, -1]].copy(); B[..., 1] = th / 2; g.append(Geo(B, grid_faces(2, n, closev=True)[:, ::-1], B[..., [0, 2]] / 1.2, "oak_dark", 30))
    for i, fl in ((0, False), (-1, True)): q = np.stack([P_[i], B[i]]); e = Geo(q, grid_faces(2, n, closev=True), np.stack([np.repeat(np.linspace(0, 2, n)[None], 2, 0), np.repeat([[0.], [.1]], n, 1)], -1), "oak_dark", 30); g.append(e if not fl else e.flip())
    ring = np.c_[kh[:, 0], np.full(n, -th / 2 - .006), kh[:, 1]]; g.append(tube(np.r_[ring, ring[:1]], .010, 7, "brass_p", caps=False)); return merge(g), kc


def throne():
    """a child's high chair, built for him. Origin on the floor under the seat, front to -y"""
    hl = HS - .04; pf = [(.056, 0), (.062, .03), (.046, .06), (.034, .11), (.041, .18), (.060, .28), (.062, .37), (.047, .50), (.031, .64), (.028, .73), (.041, .76), (.046, .79), (.041, .82), (.029, .86), (.037, .98), (.051, 1.12), (.055, 1.22), (.047, 1.30), (.041, hl)]; bot, top = (.64, .60), (.42, .38); g = []
    for sx in (-1, 1):
        for sy in (-1, 1): g.append(lean(lathe(pf, 20, "oak_dark"), hl, sx * (bot[0] - top[0]), sy * (bot[1] - top[1])).mv(sx * top[0], sy * top[1], 0))
    at = lambda sx, sy, z: A(sx * (top[0] + (bot[0] - top[0]) * (1 - z / hl)), sy * (top[1] + (bot[1] - top[1]) * (1 - z / hl)), z); rod = lambda a, b, r=.018: tube(np.linspace(a, b, 9), r * np.array([.7, .8, .75, 1.2, 1.5, 1.2, .75, .8, .7]), 10, "oak_dark")
    for z in (.30, .86): g += [rod(at(sx, -1, z), at(sx, 1, z)) for sx in (-1, 1)] + [rod(at(-1, 1, z), at(1, 1, z))]
    zf = .88; q = at(1, -1, zf); g += [rbox(2 * q[0] + .10, .27, .036, .008, "oak_dark", "x").mv(0, q[1] - .05, zf), rod(at(-1, -1, .28), at(1, -1, .28))]
    g += [rbox(1.02, .92, .070, .012, "oak_dark", "x").mv(0, 0, HS - .01)]; ap = quad([-.47, 0, 0], [.47, 0, 0], [.47, .11, 0], [-.47, .11, 0], "trim_oak", 8, 1); ap.UV = np.stack([ap.V[:, 0] / .44, ap.V[:, 1] / .11], -1); g += [ap.copy().rot("x", 90).mv(0, -.452, HS - .150), ap.copy().rot("x", 90).rot("z", 90).mv(.502, 0, HS - .150), ap.copy().rot("x", 90).rot("z", -90).mv(-.502, 0, HS - .150)]
    g += [X.puff(.90, .80, .15, .060, "velvet", 9, .30, 3, .02).mv(0, -.01, HS + .095)]; zb, hb = HS + .02, 2.30; rake = lambda e: (setattr(e, "V", (e.V + np.stack([0 * e.V[:, 0], .10 * np.clip(e.V[:, 2] - zb, 0, 9), 0 * e.V[:, 0]], 1)).astype(np.float32)), e)[1]
    st = [(.050, 0), (.054, .06), (.040, .09), (.036, .14), (.040, .40), (.044, .46), (.036, .50), (.034, 1.10), (.040, 1.16), (.044, 1.20), (.036, 1.24), (.032, 1.90), (.044, 1.96), (.050, 2.02), (.044, 2.10), (.054, 2.20), (.056, hb), (.040, hb + .03), (.024, hb + .07), (.046, hb + .13), (.052, hb + .19), (.036, hb + .25), (.012, hb + .30), (0, hb + .33)]; bk = [lathe(st, 20, "oak_dark").mv(s * .47, .40, zb) for s in (-1, 1)]
    n, m = 31, 61; u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, m), indexing="ij"); e = np.clip(np.minimum(1 - np.abs(u), np.minimum(v, 1 - v) * 4) * 6, 0, 1) ** .5; tf = (np.abs(np.sin(np.pi * (u * 1.5 + v * 5))) * np.abs(np.sin(np.pi * (u * 1.5 - v * 5)))) ** .42; bk.append(Geo(np.stack([u * .415, .385 - e * (.030 + .045 * tf), zb + .10 + v * (hb - .22)], -1), grid_faces(n, m), np.stack([u * .415, v * hb], -1) / .8, "velvet", 85)); bk.append(quad([.43, .405, zb], [-.43, .405, zb], [-.43, .405, zb + hb], [.43, .405, zb + hb], "oak_dark", 2, 6))
    for i in range(4):
        for j in range(11):
            uu, vv = (i - 1.5) / 1.5 + (.333 if j % 2 else 0), (j + .5) / 10 - .05
            if abs(uu) < .95 and .02 < vv < .98: bk.append(lathe([[0, .010], [.008, .008], [.011, .002], [.010, -.004]], 8, "brass_p").rot("x", 90).mv(uu * .415, .352, zb + .10 + vv * (hb - .22)))
    for z in (.05, hb - .06): bk.append(rbox(.90, .062, .11, .010, "oak_dark", "x").mv(0, .40, zb + z))
    c, kc = crest(1.16, .92); bk.append(c.mv(0, .40, zb + hb - .02)); g.append(rake(merge(bk)))
    for s in (-1, 1):
        g.append(lathe([(.030, 0), (.036, .03), (.024, .05), (.020, .10), (.030, .17), (.034, .20), (.022, .26), (.026, .31), (.034, .335)], 16, "oak_dark").mv(s * .46, -.34, HS + .02)); p = catmull([[s * .46, .40, HS + .40], [s * .475, .16, HS + .385], [s * .485, -.12, HS + .365], [s * .48, -.33, HS + .385], [s * .478, -.43, HS + .395]], 6); pr = [(-.036, -.012), (.036, -.012), (.044, .004), (.034, .022), (0, .030), (-.034, .022), (-.044, .004)]; g.append(sweep(pr, p, "oak_dark", close_prof=True, caps=True))
        g.append(tube([[s * .478, -.425 - .055 * np.sin(t) * (1 - t / 11), HS + .345 + .055 * np.cos(t) * (1 - t / 11)] for t in np.linspace(0, 9, 40)], np.linspace(.024, .010, 40), 9, "oak_dark"))
        for k in range(3): g.append(key(.17 + .03 * k, 70 + k + 5 * (s > 0), "key_brass" if k == 1 else "key_iron").mv(s * .535, -.22 + .17 * k, HS + .345))
    return merge(g), [0, .40 + .10 * (hb + kc), zb + hb - .02 + kc]


def rack(w, h, nx, ny, seed=0):
    """pigeonholes for keys and for what a night costs. Wall frame, origin at the lower left corner"""
    q = np.random.default_rng(seed); d = .17; g = [quad([0, 0, .012], [w, 0, .012], [w, h, .012], [0, h, .012], "oak_dark", nx, ny)]; dx, dy = w / nx, h / ny
    g += [plain(i * dx - .007, i * dx + .007, 0, h, .012, d - .008, "oak_dark") for i in range(1, nx)] + [box(0, w, j * dy - .008, j * dy + .008, .012, d, "oak_dark", .003, "x") for j in range(1, ny)] + [box(-.06, 0, -.06, h + .06, 0, d + .03, "oak_dark", .006, "y"), box(w, w + .06, -.06, h + .06, 0, d + .03, "oak_dark", .006, "y"), box(-.06, w + .06, -.08, 0, 0, d + .05, "oak_dark", .008, "x"), box(-.08, w + .08, h, h + .07, 0, d + .06, "oak_dark", .008, "x")]
    g.append(sweep([(0, 0), (.05, .01), (.07, .04), (.11, .06), (.12, .10), (0, .10)], [[-.08, h + .07, d], [w + .08, h + .07, d]], "oak_dark", up=(0, 1, 0), caps=True)); g.append(quad([-.08, h + .17, 0], [w + .08, h + .17, 0], [w + .08, h + .17, d + .12], [-.08, h + .17, d + .12], "oak_dark").flip())
    for i in range(nx):
        for j in range(ny):
            x, y = (i + .5) * dx, j * dy; g.append(lathe([[0, .0035], [.013, .003], [.0145, 0]], 10, "ivory").mv(x, y + .001 if j else y - .030, d + .001 if j else d + .051)); k = q.random()
            if k < .56: g.append(key(.13 + .04 * q.random(), int(q.integers(0, 999)), "key_brass" if q.random() < .3 else "key_iron").rot("x", -90).mv(x + .03 * q.normal(), y + dy - .035, .085))
            elif k < .86:
                for e in range(1 + int(q.integers(0, 3))): a = q.uniform(8, 22); g.append(plain(-.085, .085, 0, .125, 0, .0018, "paper").rot("z", q.normal(0, 4)).rot("x", -a).mv(x + .012 * q.normal(), y + .010, .050 + .022 * e))
    return merge(g)


def make(name):
    R = Room(name, 2048); v = R.vert; rn = np.random.default_rng(5); W_, E_, S_, N_ = Wall([X0, 0, 0], [0, 1, 0], [1, 0, 0]), Wall([X1, Y1, 0], [0, -1, 0], [-1, 0, 0]), Wall([X1, 0, 0], [-1, 0, 0], [0, 1, 0]), Wall([X0, Y1, 0], [1, 0, 0], [0, -1, 0]); fl = lambda g, c: g.chart(c, lambda V: V[:, :2])
    dw, dh = .95, 2.75; do = (5 - dw, 5 + dw, 0, dh); wn = [(2.5, 4.1), (6.3, 7.9)]; wz = (.46, 4.30); k = .155; fh = HT - .24
    # ---- shell
    g = quad([X0, 0, 0], [X1, 0, 0], [X1, Y1, 0], [X0, Y1, 0], "oak_floor", 10, 12); R.lmap(fl(g, 0)); H.coffers(R, X0, X1, 0, Y1, HT, 5, 6)
    H.field(R, W_, 1, Y1, WH, fh, [(a, b, *wz) for a, b in wn], "damask_red"); H.field(R, E_, 2, Y1, WH, fh, [], "damask_red", off=.6); H.field(R, S_, 3, 10, WH, fh, [do], "damask_red", off=.3); H.field(R, N_, 4, 10, WH, fh, [], "damask_cream", off=.2)
    e = lambda y: Y1 - y
    for i, (a, b) in enumerate(((0, wn[0][0] - k), (wn[0][1] + k, wn[1][0] - k), (wn[1][1] + k, Y1))): H.wainscot(R, W_, 1, a, b, h=WH, seed=i)
    for a, b in wn: g = quad([a - k, 0, .02], [b + k, 0, .02], [b + k, wz[0], .02], [a - k, wz[0], .02], "oak_dark", 3, 1); R.lmap(W_(g.chart(1, lambda V: V[:, :2])))
    H.wainscot(R, E_, 2, 0, Y1, h=WH, seed=9); H.wainscot(R, S_, 3, 0, do[0] - k, h=WH, seed=3); H.wainscot(R, S_, 3, do[1] + k, 10, h=WH, seed=4); H.wainscot(R, N_, 4, 0, 10, h=WH, seed=5)
    for Wl, ln in ((W_, Y1), (E_, Y1), (S_, 10), (N_, 10)): n = max(2, int(ln / .5)); v(Wl(sweep(CORNICE, [[q, fh, 0] for q in np.linspace(0, ln, n + 1)], "oak_dark", up=(0, 1, 0)))); t = quad([0, fh - .40, .031], [ln, fh - .40, .031], [ln, fh - .30, .031], [0, fh - .30, .031], "trim_oak", n, 1); t.UV = np.stack([t.V[:, 0] / .40, (t.V[:, 1] - fh + .40) / .10], -1); v(Wl(t))
    # ---- vestibule and the double door
    v(fine(S_(P.casing(do[0], do[1], dh)), .3)); v(fine(S_(P.reveal(do[0], do[1], dh, .16, sill=True)), .3)); vx, vy, vz = 1.30, -3.2, 3.0
    for q, m in ((quad([-vx, vy, 0], [vx, vy, 0], [vx, -.16, 0], [-vx, -.16, 0], "oak_floor", 3, 4), 0), (quad([-vx, vy, 0], [-vx, -.16, 0], [-vx, -.16, vz], [-vx, vy, vz], "damask_teal", 4, 4), 0), (quad([vx, -.16, 0], [vx, vy, 0], [vx, vy, vz], [vx, -.16, vz], "damask_teal", 4, 4), 0), (quad([vx, vy, 0], [-vx, vy, 0], [-vx, vy, vz], [vx, vy, vz], "damask_teal", 3, 4), 0), (quad([-vx, vy, vz], [-vx, -.16, vz], [vx, -.16, vz], [vx, vy, vz], "oak_dark", 3, 4), 0), (quad([-vx, -.16, 0], [-dw, -.16, 0], [-dw, -.16, vz], [-vx, -.16, vz], "damask_teal", 1, 4), 0), (quad([dw, -.16, 0], [vx, -.16, 0], [vx, -.16, vz], [dw, -.16, vz], "damask_teal", 1, 4), 0), (quad([-dw, -.16, dh], [dw, -.16, dh], [dw, -.16, vz], [-dw, -.16, vz], "damask_teal", 2, 1), 0)): v(fine(q, .4), "vestibule")
    for a, b in ((A(-vx, vy, 0), A(-vx, -.16, 0)), (A(vx, -.16, 0), A(vx, vy, 0))): Wl = Wall(a, (b - a) / mm(b - a), [1 if a[0] < 0 else -1, 0, 0]); v(fine(Wl(sweep([(0, 0), (.018, 0), (.018, .15), (.010, .18), (0, .18)][::-1], [[0, 0, 0], [mm(b - a), 0, 0]], "oak_dark", up=(0, 1, 0))), .4), "vestibule")
    for s, nm in ((-1, "door_in_l"), (1, "door_in_r")):
        lw, lh = dw - .003, dh - .008; lay = [(.13, .24, lw - .13, 1.00), (.13, 1.20, lw - .13, 2.02), (.13, 2.16, lw - .13, lh - .15)]; g = P.door_leaf(lw, lh, lay, .05, handle="right", off=(s * .3 + .6, .2)).mv(0, .006, 0); g = g if s < 0 else g.sc(-1, 1, 1)
        v(fine(Wall([s * dw, -.08, 0], [1, 0, 0], [0, 1, 0])(g).flip(), .3), nm, [s * dw, -.08, 0])
    # ---- windows: deep reveals, glazing bars, heavy curtains nearly shut
    for i, (a, b) in enumerate(wn):
        z0, z1 = wz; d = -.38; g = [quad([a, z0, d], [a, z0, 0], [a, z1, 0], [a, z1, d], "oak_dark", 1, 6).flip(), quad([b, z0, 0], [b, z0, d], [b, z1, d], [b, z1, 0], "oak_dark", 1, 6).flip(), quad([a, z1, 0], [b, z1, 0], [b, z1, d], [a, z1, d], "oak_dark", 3, 1), box(a - .05, b + .05, z0 - .04, z0, d, .07, "oak_dark", .008, "x")]
        bar = lambda x0, x1, y0, y1, t=.045: box(x0, x1, y0, y1, d + .06, d + .06 + t, "oak_dark", .006, "y"); g += [bar(a, a + .06, z0, z1), bar(b - .06, b, z0, z1), bar(a, b, z0, z0 + .07), bar(a, b, z1 - .06, z1), bar((a + b) / 2 - .035, (a + b) / 2 + .035, z0, z1, .06)] + [bar(a, b, y - .013, y + .013, .03) for y in np.linspace(z0, z1, 6)[1:-1]] + [bar(x - .012, x + .012, z0, z1, .03) for x in (a * .75 + b * .25, a * .25 + b * .75)]
        v(fine(W_(merge(g)), .5)); v(W_(quad([a, z0, d + .08], [b, z0, d + .08], [b, z1, d + .08], [a, z1, d + .08], "glass", 2, 4)), "panes"); v(fine(W_(P.casing(a, b, z1)).keep(np.ones(len(W_(P.casing(a, b, z1)).F), bool)), .4)); zt = z1 + .26
        for j, (x, w) in enumerate(((a - .30, 1.02), (b + .30 - .98, .98))): v(W_(X.curtain(w, zt - .03, 8, .060, 20 + i * 2 + j, "drape").mv(x, .012, .10)), "curtains")
        v(fine(W_(merge([box(a - .42, b + .42, zt - .10, zt + .16, .02, .30, "velvet", .02, "x"), sweep([(0, 0), (.02, .006), (.034, .03), (.05, .042), (.05, .06), (0, .06)], [[a - .43, zt + .16, .30], [b + .43, zt + .16, .30]], "oak_dark", up=(0, 1, 0), caps=True)])), .4), "curtains")
    # ---- dais and carpet
    st = [(9.05, 3.05), (9.42, 2.72), (9.79, 2.39)]
    for i, (y, w) in enumerate(st): v(fine(box(-w, w, y, Y1 - .03, i * .16, (i + 1) * .16, "oak_dark", .012, "x", ""), .28), "dais")
    pth = [[.32, .010], [st[0][0] - .012, .010]];
    for i, (y, w) in enumerate(st): pth += [[y - .010, .012 + i * .16], [y - .010, (i + 1) * .16 + .004], [y + .012, (i + 1) * .16 + .012]] + ([[st[i + 1][0] - .012, (i + 1) * .16 + .012]] if i < 2 else [[CY + .2, (i + 1) * .16 + .012]])
    pth = np.array(pth); out = [pth[0]];
    for a, b in zip(pth[:-1], pth[1:]): n = max(1, int(mm(b - a) / .25)); out += [a + (b - a) * j / n for j in range(1, n + 1)]
    pth = np.array(out); L = np.r_[0, np.cumsum(mm(np.diff(pth, axis=0), axis=1))]; xs = np.linspace(-.8, .8, 9); V = np.stack([np.repeat(xs[:, None], len(pth), 1), np.repeat(pth[None, :, 0], 9, 0), np.repeat(pth[None, :, 1], 9, 0)], -1); v(Geo(V, grid_faces(9, len(pth)), np.stack([(V[..., 0] + .8) / 1.6, np.repeat(L[None], 9, 0) / 1.6], -1), "runner", 35), "carpet")
    # ---- the chair, his table, the candles
    t, kh = throne(); v(fine(t, .16).mv(0, CY, DZ), "throne"); tb = (-1.12, CY - .30); v(fine(merge([P.turned_leg(.90, .040).mv(0, 0, 0), lathe([[0, .90], [.215, .90], [.225, .908], [.225, .922], [.215, .930], [0, .930]], 34, "oak_dark"), lathe([[0, .02], [.17, .02], [.185, .010], [.19, 0]], 26, "oak_dark"), P.plate(.15).mv(0, 0, .930)]), .2).mv(*tb, DZ), "table")
    notes = merge([Geo([[-.075, -.033, 0], [.075, -.033, 0], [.075, .033, .0], [-.075, .033, .0]], [[0, 1, 2], [0, 2, 3]], [[0, 0], [1, 0], [1, 1], [0, 1]], "paper").rot("z", rn.normal(0, .7)).mv(0, 0, .0012 * i) for i in range(9)] + [plain(-.075, .075, -.033, .033, 0, .0095, "paper")]); v(notes.mv(tb[0], tb[1], DZ + .952), "table"); FL = []
    for s, grp in ((-1, 0), (1, 1)): g, f = torchere(3 + s); x, y = s * 1.95, 9.96; v(fine(g, .3).mv(x, y, DZ), "torchere"); FL += [[round(x + a, 3), round(y + b, 3), round(DZ + c, 3), grp] for a, b, c in f]
    # ---- everybody's shoes. The last place on the right is free
    kinds = ["ox", "pump", "brown", "boot", "chappal", "ox", "child", "pump", "white", "boot", "brown", "ox", "chappal"]; ys = np.linspace(1.75, 8.05, 13)
    for s in (-1, 1):
        for i, y in enumerate(ys):
            if s > 0 and i == 12: continue
            v(pair(kinds[(i * 5 + (3 if s > 0 else 0)) % 13], i * 2 + (s > 0)).mv(s * 1.10, y, .001), "shoes")
    v(fine(box(1.10 - .085, 1.10 + .085, 8.42, 8.47, 0, .006, "brass_p", .001), .1), "shoes")
    # ---- their luggage
    for x, y, r, (w, h, d), z, m in ((-4.45, 5.20, 84, (.72, .46, .20), 0, "leather_t"), (-4.42, 5.24, 97, (.60, .40, .17), .20, "leather"), (-4.47, 5.16, 88, (.52, .34, .15), .37, "leather_t"), (-4.05, 4.72, 12, (.66, .44, .19), 0, "leather"), (-4.40, 8.75, 92, (.76, .48, .22), 0, "leather"), (-4.45, 8.70, 80, (.64, .42, .18), .22, "leather_t"), (4.35, 1.20, -88, (.74, .46, .21), 0, "leather_t"), (4.40, 1.16, -96, (.58, .40, .16), .21, "leather"), (4.36, 1.22, -84, (.46, .32, .14), .37, "leather_t"), (4.42, 2.10, -92, (.70, .46, .20), 0, "leather"), (-4.45, 1.05, 91, (.68, .45, .20), 0, "leather_t"), (-4.42, 1.10, 99, (.55, .38, .16), .20, "leather")): v(fine(case(w, h, d, int(w * 1000) + int(z * 100), m), .2).rot("z", r).mv(x, y, z + .001), "luggage")
    # ---- the wall of keys, and the keys over our heads
    v(E_(rack(4.5, 2.36, 15, 8, 4).mv(e(9.35), 1.42, .035)), "rack"); K = []; n = 0
    while n < 230:
        x, y = rn.uniform(-3.9, 3.9), rn.uniform(2.6, 11.6)
        if abs(x) < .95 and y > 9.9: continue
        lo = 2.62 + .55 * rn.random() ** .7 + .16 * max(0, abs(x) - 1.2) + (.7 if abs(x) < 1.6 and y > 8.8 else 0); l = rn.uniform(.11, .21); K.append(merge([key(l, n, "key_brass_h" if rn.random() < .30 else "key_iron_h"), Geo([[-.0011, 0, 0], [.0011, 0, 0], [0, .0016, 0], [-.0011, 0, HT - .22 - lo], [.0011, 0, HT - .22 - lo], [0, .0016, HT - .22 - lo]], [[0, 1, 4], [0, 4, 3], [1, 2, 5], [1, 5, 4], [2, 0, 3], [2, 3, 5]], np.zeros((6, 2)), "thread_h", 80)]).mv(x, y, lo)); n += 1
    v(merge(K), "keys"); sc = P.sconce(5); sl = [S_(sc.copy().mv(x, 1.95, 0)) for x in (5 - 2.6, 5 + 2.6)]; [v(q) for q in sl]; FL += [[s * 2.6, .150, 2.195, 3] for s in (-1, 1)]; v(Wall([-vx, vy, 0], [0, 1, 0], [1, 0, 0])(sc.copy().mv(1.55, 1.95, 0)), "vestibule"); FL.append([-vx + .150, vy + 1.55, 2.195, 3])
    # ---- light
    for s, grp in ((-1, 0), (1, 1)): R.light("point", [s * 1.95, 9.96, DZ + 1.92], 62, grp, r=.16)
    R.light("point", [0, 12.18, DZ + kh[2] - .55], 44, 2, r=.05); R.light("point", [-vx + .30, vy + 1.55, 2.20], 9, 3, r=.05)
    for s in (-1, 1): R.light("point", [s * 2.6, .30, 2.20], 24, 3, r=.05)
    for a, b in wn: R.light("area", [X0 - .30, (a + b) / 2, 2.5], 70, 4, dir=[1, 0, -.42], size=(1.5, 3.4)); R.light("area", [X0 - .30, (a + b) / 2, 2.5], 70, 5, dir=[1, .12, -.10], size=(1.5, 3.4))
    R.block += [quad([X0 - .6, -4, HT + .05], [X1 + .6, -4, HT + .05], [X1 + .6, Y1 + .6, HT + .05], [X0 - .6, Y1 + .6, HT + .05], "black")]
    b_ = lambda x0, y0, x1, y1, z1=3, z0=0, **q: dict(b=[x0, y0, x1, y1], z=[z0, z1], **q); R.meta.update(col=[b_(X0 - .3, 0, X0 + .03, Y1), b_(X1 - .03, 0, X1 + .3, Y1), b_(X0, Y1 - .03, X1, Y1 + .3), b_(X0 - .3, -.16, -dw, .03), b_(dw, -.16, X1 + .3, .03), b_(-vx - .3, vy, -vx + .02, -.16), b_(vx - .02, vy, vx + .3, -.16), b_(-vx, vy - .3, vx, vy + .02), b_(-3.05, 8.95, 3.05, Y1, 3), b_(X1 - .36, e(9.35) - 0 if False else 9.35 - 4.6, X1, 9.45, 3), *[b_(s * 1.10 - .16, 1.7, s * 1.10 + .16, 8.40, .2) for s in (-1, 1)], b_(X0, 4.45, X0 + 1.35, 5.65, .7), b_(X0, 8.35, X0 + .90, 9.15, .7), b_(X0, .65, X0 + .90, 1.50, .6), b_(X1 - .95, .75, X1, 2.55, .7)],
        floor=[dict(b=[X0, 0, X1, Y1], z=0, m="wood"), dict(b=[-.8, .3, .8, 9.0], z=.001, m="carpet"), dict(b=[-vx, vy, vx, 0], z=0, m="wood")], pt=dict(start=[0, -2.3, 0, 0], door=[0, .0, 0, 0], stand=[0, 6.9, 0, 0], throne=[0, CY, DZ, 180], seat=[0, CY - .02, DZ + HS + .19, 180], table=[tb[0], tb[1], DZ + .96, 0], notes=[tb[0], tb[1], DZ + .966, 0], keyhole=[0, CY + kh[1], DZ + kh[2], 0], shadow=[0, Y1 - .035, 0, 180], mine=[1.10, 8.05, 0, 0], plate=[1.10, 8.445, .007, 0], rack=[X1 - .2, 7.1, 2.6, 90], win0=[X0 - .30, 3.3, 2.38, 270], win1=[X0 - .30, 7.1, 2.38, 270]),
        flames=FL, eye=[0, 4.5, 1.7], box=[X0, vy, 0, X1, Y1, HT], colors=[[1, .56, .24], [1, .56, .24], [1, .30, .10], [1, .58, .28], [.36, .50, .92], [.74, .84, 1]], levels=[1, 1, 1, .8, .6, 0], probe_at=[[a, b, h] for a in (-3.4, -1.1, 1.1, 3.4) for b in (1.2, 4.2, 7.2) for h in (.6, 1.7, 3.2)] + [[a, b, h] for a in (-1.2, 0, 1.2) for b in (10.0, 11.0) for h in (1.2, 2.3, 3.3)] + [[0, -1.6, 1.2]])
    return R


if __name__ == "__main__":
    import dressing as DM
    H.main(lambda n: DM.suite(make(n)))
