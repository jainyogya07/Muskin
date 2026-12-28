"""python tools/art/weapons.py OUTDIR   axe, brass hook, chain link, golden cross, hall chair -> weapons.glb. Handles run along +z here (= +y in the game), origin = right hand grip. Axe edge looks to +x."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import room as RM, human as H
from kit import *
rn = np.random.default_rng(3)


def loft(S, mat, uv=.3, crease=35):
    """rounded sections (n, k, 3)"""
    S = np.asarray(S, float); n, k = S.shape[:2]; S = np.concatenate([S, S[:, :1]], 1); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S.mean(1), axis=0), axis=1))]; a = np.linspace(0, .22, k + 1); g = Geo(S, grid_faces(n, k + 1), np.stack([np.repeat(a[None], n, 0), np.repeat(l[:, None], k + 1, 1)], -1) / uv, mat, crease); t = g.V[g.F]; c = S.reshape(-1, 3).mean(0); cn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); ax = S.mean(1)[np.clip((g.F[:, 0] // (k + 1)), 0, n - 1)]
    return g.flip() if (cn * (t.mean(1) - ax)).sum() < 0 else g


def axe():
    z = np.linspace(-.20, .545, 46); f = np.linspace(0, 2 * np.pi, 19)[:-1]; bend = .012 * np.sin((z + .2) / .745 * np.pi * 1.3) - .004; a = np.interp(z, [-.20, -.185, -.15, -.05, .1, .4, .545], [.016, .022, .0205, .0165, .0155, .0165, .0175]); b = a * .70; S = np.stack([np.stack([bend[i] + a[i] * np.cos(f), b[i] * np.sin(f), np.full(18, z[i])], 1) for i in range(46)]); S += rn.normal(size=(46, 18, 1)) * .0002; gs = [loft(S, "wood_raw", .42)]
    for zz, s in ((-.20, -1), (.545, 1)): i = 0 if s < 0 else -1; c = S[i].mean(0) + [0, 0, s * .003]; V = np.r_[S[i], [c]]; gs.append(Geo(V, [[j, (j + 1) % 18, 18] if s > 0 else [(j + 1) % 18, j, 18] for j in range(18)], V[:, :2] / .3, "wood_raw", 40))
    x = np.array([-.052, -.049, -.040, -.018, .004, .024, .046, .070, .092, .108]); t = np.array([.013, .0165, .0175, .0185, .0190, .0170, .0105, .0072, .0052, .0040]); lo = np.array([-.026, -.029, -.031, -.030, -.030, -.031, -.038, -.052, -.068, -.080]); hi = np.array([.024, .027, .029, .030, .030, .030, .033, .039, .045, .050]); hz = .50; ph = np.linspace(0, 2 * np.pi, 29)[:-1]; ex = lambda c: np.sign(c) * np.abs(c) ** .42
    sec = lambda x_, t_, l_, h_, bow=0: np.stack([x_ + bow * (1 - ((np.sin(ph) * .5 * (h_ - l_) + (h_ + l_) / 2) / .07) ** 2), t_ * ex(np.cos(ph)), hz + (h_ + l_) / 2 + (h_ - l_) / 2 * ex(np.sin(ph))], 1); S = [sec(x[i], t[i], lo[i], hi[i], .002 * max(0, x[i] - .04) / .06 * 6) for i in range(len(x))]; S = np.array(S); S[..., 1] += np.random.default_rng(1).normal(size=S.shape[:2]) * .00035; gs.append(loft(S, "iron", .22, 28)); c = S[0].mean(0); gs.append(Geo(np.r_[S[0], [c]], [[(j + 1) % 28, j, 28] for j in range(28)], S[0][:, 1:].tolist() + [[0, .5]], "iron", 30))
    E = [S[-1], sec(.121, .0024, -.086, .054, .013), sec(.1285, .00035, -.089, .056, .013)]; g = loft(E, "steel", .22, 20); gs.append(g); gs.append(Geo(np.r_[E[-1], [E[-1].mean(0)]], [[j, (j + 1) % 28, 28] for j in range(28)], np.zeros((29, 2)), "steel", 30))
    # wire round the old crack, the wedge, and the letter M cut with a knife
    k = np.linspace(0, 9 * 2 * np.pi, 9 * 14); zz = .235 + k / (2 * np.pi) * .0026; aa = np.interp(zz, z, a) + .0008; bx = np.interp(zz, z, bend); gs.append(tube(np.stack([bx + aa * np.cos(k), aa * .70 * np.sin(k), zz], 1), .0011, 5, "iron")); gs.append(rbox(.004, .018, .006, .001, "iron").mv(.002, 0, .546))
    pts = [(-.0104, 0), (-.0104, .040), (0, .015), (.0104, .040), (.0104, 0)]; zc = .080
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        p = np.array([[x0 + (x1 - x0) * q, 0, zc + z0 + (z1 - z0) * q] for q in np.linspace(0, 1, 6)]); A = np.interp(p[:, 2], z, a); B = np.interp(p[:, 2], z, bend); p[:, 1] = -A * .70 * np.sqrt(np.maximum(1 - (p[:, 0] / A) ** 2, .02)) - .0003; p[:, 0] += B; d = p[-1] - p[0]; d /= np.linalg.norm(d); w = np.cross(d, [0, -1, 0]) * .0017; V = np.concatenate([p - w, p + w]); g = Geo(V, [[i, i + 1, 6 + i] for i in range(5)] + [[i + 1, 7 + i, 6 + i] for i in range(5)], V[:, [0, 2]], "paper", 60); gs += [g, g.copy().flip()]
    return merge(gs)


def hook():
    a = np.radians(np.linspace(90, -165, 34)); R = .078; c = np.array([0, 0, -.185]); arc = np.stack([R * np.cos(a), 0 * a, R * np.sin(a)], 1); arc[:, 0] -= 0; p = np.r_[[[0, 0, 0], [0, 0, -.03], [0, 0, -.06], [.0, 0, -.085]], c + arc[2:] * np.linspace(1, 1.12, 32)[:, None]]; p = catmull(p, 3); n = len(p); t = np.linspace(0, 1, n); r = np.interp(t, [0, .12, .2, .6, .88, 1], [.0095, .0090, .0105, .0118, .0065, .0006]); g = [tube(p, r, 14, "brass", caps=False), lathe([[.0, .012], [.016, .010], [.020, 0], [.017, -.014], [.012, -.020], [.010, -.03]], 18, "brass")]
    return merge(g)


def link(): a = np.linspace(0, 2 * np.pi, 15)[:-1]; return tube(np.r_[np.stack([.0095 * np.cos(a), 0 * a, .0185 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .85], 1), [[.0095, 0, 0]]], .0032, 6, "brass", caps=False)


def cross():
    g = [rbox(.026, .016, .26, .004, "cart_gold").mv(0, 0, -.03), rbox(.15, .016, .026, .004, "cart_gold").mv(0, 0, .035)]
    for x, z in ((0, .106), (-.08, .035), (.08, .035), (0, -.166)): g.append(lathe([[0, -.016], [.011, -.011], [.015, 0], [.011, .011], [0, .016]], 14, "brass").mv(x, 0, z))
    g.append(lathe([[0, -.004], [.013, 0], [.010, .010], [0, .013]], 14, "garnet").rot("x", 90).mv(0, -.006, .035)); return merge(g)


def chair():
    """high backed hall chair, seat .47 m, looks to +y"""
    g = []; leg = lambda x, y, z1, tilt=0: sweep_leg(x, y, z1, tilt)
    def sweep_leg(x, y, z1, tilt): p = np.array([[x + tilt * .03, y, 0], [x + tilt * .012, y, z1 * .35], [x, y, z1 * .7], [x, y, z1]]); return tube(catmull(p, 6), np.interp(np.linspace(0, 1, 19), [0, .06, .14, .5, .9, 1], [.022, .026, .015, .019, .026, .026]), 12, "oak_dark")
    for sx in (-1, 1): g.append(sweep_leg(sx * .215, .205, .44, sx)); g.append(rbox(.042, .042, 1.22, .008, "oak_dark").rot("x", 0).mv(sx * .205, -.21, .61)); g.append(lathe([[0, 0], [.018, .004], [.026, .022], [.018, .042], [.008, .05], [0, .062]], 14, "oak_dark").mv(sx * .205, -.21, 1.22)); g.append(rbox(.026, .38, .030, .005, "oak_dark").mv(sx * .21, 0, .17))
    g += [rbox(.44, .026, .03, .005, "oak_dark").mv(0, 0, .17), rbox(.48, .036, .075, .006, "oak_dark").mv(0, .205, .415), rbox(.40, .034, .07, .006, "oak_dark").mv(0, -.21, .415), rbox(.034, .40, .07, .006, "oak_dark").mv(-.215, 0, .415), rbox(.034, .40, .07, .006, "oak_dark").mv(.215, 0, .415), rbox(.40, .034, .13, .012, "oak_dark").mv(0, -.21, 1.13), rbox(.38, .03, .06, .008, "oak_dark").mv(0, -.21, .60)]
    nx = 12; x, y = np.meshgrid(np.linspace(-1, 1, nx + 1), np.linspace(-1, 1, nx + 1), indexing="ij"); e = np.maximum(np.abs(x), np.abs(y)); z = .455 + .042 * np.clip(1 - e**4, 0, 1) ** .5; g.append(Geo(np.stack([x * .225, y * .215, z], -1), grid_faces(nx + 1, nx + 1), np.stack([x * .225, y * .215], -1) / .4, "leather", 60))
    x, z = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(-1, 1, 13), indexing="ij"); e = np.maximum(np.abs(x), np.abs(z)); d = .018 + .028 * np.clip(1 - e**4, 0, 1) ** .5; b = Geo(np.stack([x * .18, -.21 + d, .85 + z * .21], -1), grid_faces(9, 13), np.stack([x * .18, z * .21], -1) / .4, "leather", 60); b = b.flip() if np.cross(b.V[b.F[0, 1]] - b.V[b.F[0, 0]], b.V[b.F[0, 2]] - b.V[b.F[0, 0]])[1] < 0 else b; g.append(b); g.append(rbox(.36, .012, .42, .003, "leather").mv(0, -.215, .85)); return merge(g)


def static(g, node):
    w = RM.weld(g); names = sorted(set(g.M)); mi = np.array([names.index(m) for m in g.M]); out = []
    for i, m in enumerate(names): u, inv = np.unique(w["F"][mi == i], return_inverse=True); out.append(dict(node=node, mat=m, attr=dict(POSITION=H._y(w["P"][u]), NORMAL=H._y(w["N"][u]), TEXCOORD_0=np.stack([w["UV"][u, 0], 1 - w["UV"][u, 1]], -1)), idx=inv.reshape(-1, 3)))
    return out


if __name__ == "__main__":
    P = []
    for n, f in dict(axe=axe, hook=hook, link=link, cross=cross, chair=chair).items(): g = f(); print(n, g.tris); P += static(g, n)
    RM.write_glb(sys.argv[1] + "/weapons.glb", P, dict(name="weapons"))
