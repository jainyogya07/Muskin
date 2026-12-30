"""What the Owner wears (used by owner.py): striped trousers, black shoes, a shirt front, and a frock coat down to his knees. Its two fronts open like a double door, and the shirt is only sewn to them: behind it there is no chest.
The coat is woven like the wallpaper of the corridor, tone on tone.
    python ownsuit.py OUT [tex]   only the clothes, on him before he is enlarged, to look at (OUT/ownsuit.glb, sheet ownerc_*)"""
import sys, os, numpy as np
from people import *
import people as PP, cast as CA, tailor as T, human as H
from scipy.interpolate import LinearNDInterpolator as LI
st = T.step


def GUfix(g, axis):
    """triangles turned so that they look away from axis(places)"""
    t = g.V[g.F]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); m = t.mean(1); g.F = g.F if (n * (m - axis(m))).sum() > 0 else g.F[:, ::-1]; return g


# ---------------------------------------------------------------- what it is made of
def wallpaper(pitch=.150):
    """1 where the pattern of the corridor is. pitch: metres of cloth for one picture (three flowers)"""
    a = np.asarray(Image.open(f"{TEX}/damask_teal_a.png").convert("RGB").resize((1024, 1024), Image.LANCZOS), np.float32); d = a[..., 0] - a[..., 2]; d = nd.gaussian_filter(d, 1.2, mode="wrap"); m = np.clip((d + 14) / 26, 0, 1)
    return lambda M: nd.map_coordinates(m, [(-M[:, 1] / pitch * 1024) % 1024, (M[:, 0] / pitch * 1024) % 1024], order=1, mode="wrap")


def wool(zw, col="#1b1719", seams=True):
    """heavy black wool, the pattern in it only shows where light grazes"""
    pat = wallpaper()
    def f(p):
        k = pat(p.M); g = p.f(.0014, .0014, 3); tw = np.sin((p.M[:, 0] * .8 + p.M[:, 1]) * 2 * np.pi / .0019); C = np.asarray(C_(col))[None] * (1 + .10 * g + .05 * tw + .10 * p.n(80, 2))[:, None]; C = C * (1 + .95 * k)[:, None] * (np.array([1., .985, 1.02]) * k[:, None] + (1 - k)[:, None]); h = .00006 * k + .00004 * tw * (1 - k) + .00003 * g; r = .93 - .30 * k + .02 * g
        if seams:                                                                        # curved seams of the back, one down the middle, the seam round the waist
            x, y, z = p.V.T; u = np.clip((z - zw) / .30, 0, 1); b = p.N[:, 1] < .1; d = np.minimum(np.abs(np.abs(x) - (.046 + .075 * u ** 2)) + 9 * ~b + 9 * (z < zw) + 9 * (z > zw + .31), np.abs(z - zw) + 9 * (np.abs(x) > .25)); w = np.exp(-(d / .0011) ** 2); C = C * (1 - .55 * w)[:, None]; h = h - .0009 * w + .0004 * np.exp(-((d - .0035) / .0024) ** 2)
        C, h, r = T.common(p, C, h, r, seam=.6, hem=.0, wear=.5)
        d = st(.55 * p.n(46, 3) + .45 * p.n(12, 5) + .4 * (1 - p.ao), .55, 1.25) * .55 + .30 * st(-p.V[:, 2], -zw + .30, -zw + .55) * st(p.n(28, 8), -.3, .8); dust = np.array([.075, .066, .055]); C = C * (1 - .30 * d)[:, None] + dust * .30 * d[:, None]; return C, h, r + .05 * d      # dust of the house on it
    return f


def silk(col="#100e10"):
    def f(p): g = p.f(.0008, .05, 3); C = np.asarray(C_(col))[None] * (1 + .10 * g + .10 * p.n(40, 2))[:, None]; C, h, r = T.common(p, C, .00002 * g, np.full(len(p.V), .36), seam=.0, hem=0, wear=.5); e = np.exp(-(p.seam / .0016) ** 2); return C * (1 - .3 * e)[:, None], h - .0004 * e, r + .05 * p.n(30, 6)
    return f


def shirtfront():
    """old starched linen in small pleats, gone yellow"""
    def f(p):
        x, z = p.V[:, 0], p.V[:, 2]; q = (np.abs(x) - .012) / .0092; a = q - np.floor(q); on = st(np.abs(x), .010, .013) * st(-np.abs(x), -.088, -.082); h = .0011 * on * (1 - a) ** 1.0; C = np.asarray(C_("#c9bfa4"))[None] * (1 + .03 * p.f(.0012, .04, 1) + .05 * p.n(60, 3))[:, None]; C = C * (1 - .52 * on * np.exp(-(np.minimum(a, 1 - a) / .085) ** 2))[:, None]; h = h + .00003 * p.f(.001, .03, 5)
        b = np.abs(np.abs(x) - .0015); C = C * (1 - .5 * np.exp(-((np.abs(x) - .0105) / .0008) ** 2))[:, None]; s = st(.7 * p.n(30, 7) + .5 * p.n(9, 8), .25, .95); C = C * (1 - .34 * s[:, None] * np.array([.55, .85, 1.25])); C, h, r = T.common(p, C, h, np.full(len(x), .78), seam=.4, hem=0); return C, h, r
    return f


def linen(): return T.cotton(C_("#cbc2a9"), hem=.004, dirt=.10)


# ---------------------------------------------------------------- cutting
def surface(c, side=1, big=.24):
    """depth y of the front (side 1) or back of c at (x, z), also a little beyond its edge"""
    N = H.normals(c.V, c.F, c.weld); m = (N[:, 1] * side > .15) & (np.abs(c.V[:, 0]) < big); p = c.V[m]; f = LI(p[:, [0, 2]], p[:, 1]); t = cKDTree(p[:, [0, 2]])
    def g(X, Z):
        q = np.stack([np.ravel(X), np.ravel(Z)], 1); y = f(q); b = np.isnan(y); y[b] = p[t.query(q[b])[1], 1] if b.any() else y[b]; return y.reshape(np.shape(X))
    return g


def laid_on(sf, X, Z, off, M, W, side=1, kind="patch"):
    V = np.stack([X, sf(X, Z) + side * off, Z], -1); q = T.strip_cloth(V, M, kind, W); return T.facing(q, lambda m: m - [0, .1 * side, 0])


GAP = ([0, .050, .090, .200, .270, .330, .410, .47], [.0015, .0015, .0060, .046, .066, .076, .082, .082])                  # half width of the opening over the height above the waist


def coat_cloth(h, D, zw, L=.535):
    """the pattern: a wide long-sleeved body cut open in front and at the waist, two skirts sewn to it. Marks the places of the front edges"""
    J = h.J; c = T.cut(h, "longtee").finer(2); N = H.normals(c.V, c.F, c.weld); arm = c.W[:, T.ARM].sum(1); c.V = c.V + N * (.0125 * (1 - arm) + .0045 * arm)[:, None] * np.clip(1.15 - .9 * np.clip(-N[:, 2:], 0, 1) * (np.abs(c.V[:, 0:1]) > .14), .25, 1.); x, y, z = c.V.T
    pad = np.exp(-((np.abs(x) - .185) / .050) ** 2) * np.clip(N[:, 2] * 1.4, 0, 1) * (z > J["armL"][2] - .05); c.V = c.V + np.stack([np.sign(x) * .012 * pad, 0 * pad, .014 * pad], 1); c = T.slice_(c, np.where(c.W[:, T.ARM].sum(1) > .5, 1., c.V[:, 2] - zw)); e_ = np.unique(c.rim()); on = np.isin(c.weld, e_) & (np.abs(c.V[:, 2] - zw) < .004) & (np.abs(c.V[:, 0]) < .24); c.V[on, 2] = zw; gap = lambda z: np.interp(z - zw, *GAP); halves = []
    for s in (1, -1):
        g = np.where(c.V[:, 1] > .030, gap(c.V[:, 2]), 0.); q = T.slice_(c, s * c.V[:, 0] - g); f = (q.V[:, 1] > .030) & (np.abs(q.V[:, 0]) < .0060) & (q.V[:, 2] < zw + .062); q.V[f, 0] = s * .0015; halves.append(q)
    up = T.join(*halves); r = np.unique(up.rim()); P = np.zeros((up.weld.max() + 1, 3)); P[up.weld] = up.V; r = r[(np.abs(P[r, 2] - zw) < 1e-6) & (np.abs(P[r, 0]) < .24)]; R = P[r]; ay = (R[:, 1].min() + R[:, 1].max()) / 2; a = np.arctan2(R[:, 0], -(R[:, 1] - ay)); o = np.argsort(a); R = R[o]; a = a[o]; mid = int(np.argmin(np.abs(a))); s = np.r_[0, np.cumsum(mm(np.diff(R, axis=0), axis=1))]; print("  waist", len(R), "places", round(s[-1], 3), "m; back seam at x", round(float(R[mid, 0]), 5), "ends", np.round(R[[0, -1], 0], 4), flush=True)
    d = R - [0, ay, 0]; d[:, 2] = 0; d /= mm(d, axis=1)[:, None]; t = np.linspace(0, 1, 74); fl = .050 + .030 * np.abs(np.sin(a)) + .055 * np.clip(np.cos(a), 0, 1) ** 2; hem = L * (1 - .015 * np.cos(a)); V = R[None] + d[None] * fl[None, :, None] * t[:, None, None] + np.array([0, 0, -1.]) * (hem[None] * t[:, None])[..., None]; cf = np.clip((np.abs(a) - 2.6) / .5, 0, 1); V[..., 0] += np.sign(a) * cf * .018 * t[:, None] ** 1.5          # the fronts go apart a little further down
    M = np.stack([(s - s[mid])[None] * (1 + .30 * t[:, None]), -np.broadcast_to(t[:, None] * L, V.shape[:2])], -1); lo = V[..., 2] < zw - .215; W = lambda v: D.t.skin(v, bones=("hips", "spine1", "thighL", "thighR")); sk = []
    for q, sg, e in ((slice(0, mid + 1), -1, -1), (slice(mid, None), 1, 0)): v = V[:, q].copy(); v[lo[:, mid], e, 0] += sg * .0015; k = T.strip_cloth(v, M[:, q], "wool", W); sk.append(T.facing(k, lambda m: np.stack([0 * m[:, 0], 0 * m[:, 1] + ay, m[:, 2]], 1)))
    f = up.V[up.F]; n = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); up.F = up.F if (n * (f.mean(1) - [0, ay, 0]) * (np.abs(f.mean(1)[:, :1]) < .12)).sum() > 0 else up.F[:, ::-1]; cl = T.join(up, *sk); cl.kind = "wool"; cl.gap = gap
    P = np.zeros((cl.weld.max() + 1, 3)); P[cl.weld] = cl.V; r = np.unique(cl.rim()); q = P[r]; cl.edge = {s: r[(q[:, 0] * s > 0) & (np.abs(np.abs(q[:, 0]) - gap(q[:, 2])) < .004) & (q[:, 1] > .03) & (q[:, 2] > zw + .058) & (q[:, 2] < J["neck"][2] - .015)] for s in (1, -1)}; cl.rest = P; return cl


def lapel(cl, s, zw, zn):
    """silk, turned back over the front edge, with a pointed tip"""
    P = np.zeros((cl.weld.max() + 1, 3)); P[cl.weld] = cl.V; e = cl.edge[s]; e = e[np.argsort(cl.rest[e, 2])]; q = P[e]; z = np.linspace(max(q[:, 2].min(), zw + .062), min(q[:, 2].max(), zn - .020), 34); zq = np.maximum.accumulate(q[:, 2] + np.arange(len(q)) * 1e-7); x = np.interp(z, zq, nd.gaussian_filter1d(q[:, 0], 9, mode="nearest")); k = (z - z[0]) / (z[-1] - z[0])
    w = np.interp(k, [0, .10, .34, .60, .645, .66, .72, 1.], [.004, .020, .058, .084, .088, .052, .056, .046]); up = np.interp(k, [0, .30, .60, .645, .66, 1], [0, .004, .026, .030, .004, .0]); u = np.array([-.05, 0, .10, .28, .50, .74, .93, 1.0]); X = x[:, None] + s * w[:, None] * u[None]; Z = z[:, None] + up[:, None] * np.clip(u, 0, 1)[None] ** 1.8; off = np.array([-.0045, .0014, .0052, .0068, .0062, .0044, .0030, .0010])[None] * (.35 + .65 * st(k, 0, .22))[:, None]; off[:, 0] = -.0045
    c = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(z)))]; M = np.stack([w[:, None] * u[None], np.broadcast_to(c[:, None], X.shape)], -1); q = laid_on(surface(cl), X, Z, off, M, like(cl)); q.kind = "patch"; return q


def cuffs(cl, h):
    """a finger's width of linen looks out of the sleeves"""
    l, P = T.loops(cl); o_ = []
    for s in "LR":
        b = h.J["hand" + s]; o = min((q for q in l if len(q) > 12), key=lambda q: mm(P[q].mean(0) - b)); R = P[o]; ctr = R.mean(0); n = b - h.J["fore" + s]; n /= mm(n); f = np.unwrap(np.arctan2(*np.moveaxis((R - ctr) @ np.linalg.svd(R - ctr, full_matrices=False)[2][:2].T, 1, 0))); R = R[::-1] if f[-1] < f[0] else R; R = nd.gaussian_filter1d(R, 2, axis=0, mode="wrap"); d = R - ctr; rows = [ctr + d * k + n * e for k, e in ((.70, -.030), (.80, -.012), (.845, .004), (.855, .0145), (.838, .0165), (.76, .013), (.70, -.004))]
        V = np.array(rows); V = np.concatenate([V, V[:, :1]], 1); u = np.r_[0, np.cumsum(mm(np.diff(V[2], axis=0), axis=1))]; v = np.r_[0, np.cumsum(mm(np.diff(V, axis=0), axis=2).mean(1))]; c = T.strip_cloth(V, np.stack([np.broadcast_to(u[None], V.shape[:2]), np.broadcast_to(v[:, None], V.shape[:2])], -1), "patch", like(cl)); o_.append(T.facing(c, lambda m, a=ctr, n=n: a + np.outer((m - a) @ n, n)))
    return o_


def dress(h, D):
    """-> cloth of the coat (its V are the places at rest), height of the waist"""
    J = h.J; zw = J["spine2"][2] - .012; tr, top = CA.trousers(h, D, T.stripes(C_("#1a191b"), C_("#4a4744"), .0095, .11, .90, dirt=.10), 1.035); D.lay(shoes(h, "shoes04"), T.photo(.55, (1., .97, .95), 1.15, .20), .7)
    cl = coat_cloth(h, D, zw); sew = np.r_[T.front(cl, zw + .028, zw + .056, half=.02), T.front(cl, zw - .20, zw + .004, gap=.006, half=.03)]; zn = J["neck"][2]; W0 = cl.W[cl.one][:, T.ARM].sum(1)
    pin = lambda V: np.maximum.reduce([.55 * (V[:, 2] > zn - .045) * (W0 < .5), .30 * np.exp(-((np.abs(V[:, 0]) - .175) / .06) ** 2) * (V[:, 2] > J["armL"][2] + .025), .10 * (np.abs(V[:, 2] - zw) < .010), .22 * ((np.abs(np.abs(V[:, 0]) - cl.gap(V[:, 2])) < .012) & (V[:, 1] > .03) & (V[:, 2] > zw + .05) & (np.abs(V[:, 0]) < .10))])
    D.fall(cl, wool(zw), ease=1.0, sew=sew, pin=pin, bend=3e-5, soft=14, sec=1.7, th=.005, gap=.0, even=3)
    # the shirt, two halves, like laid on a drum
    b = D.t.body; sf = surface(b, 1, .20); lin = linen(); Wb = lambda v: D.t.skin(v, bones=("spine1", "spine2", "chest", "neck"))
    co = surface(cl)
    for s in (1, -1):
        z = np.linspace(zw - .055, zn - .012, 48); u = np.r_[0, np.linspace(.08, 1, 13)]; wide_ = np.clip(cl.gap(z) + .034, .044, .112); X = s * (.0004 + u[None] * wide_[:, None]); Z = np.broadcast_to(z[:, None], X.shape); Y = sf(X, Z); Y = np.maximum(Y, nd.maximum_filter1d(Y, 7, axis=1, mode="nearest") - .004); Y = nd.gaussian_filter(Y, (2.2, 1.4), mode="nearest") + .0060
        hid = np.abs(X) > cl.gap(Z) + .002; Y = np.where(hid, np.minimum(Y, co(X, Z) - .0075), Y); D.lay(laid_on(lambda a, b_: Y, X, Z, 0., np.stack([X, Z], -1), Wb), shirtfront(), .9)
    for s in (1, -1): D.lay(lapel(cl, s, zw, zn), silk(), 1.1)
    for c in cuffs(cl, h): D.lay(c, lin, .8)
    # what looks out of the breast pocket, and its edge
    sc_ = surface(cl); u, v = np.meshgrid(np.linspace(0, 1, 25), np.linspace(0, 1, 5)); fold = .030 - .017 * np.abs(((u * 3) % 1) - .5) * 2; X = -.146 + .058 * u; Z = zw + .214 + v * fold + .006 * u; Y = sc_(X, Z) + .0036 + .0026 * np.sin(v * 3) + .0010 * np.sin(u * 19); g = GUfix(Geo(np.stack([X, Y, Z], -1), grid_faces(5, 25), np.zeros((5, 25, 2)), "hanky", 40), lambda m: m - [0, 1, 0]); D.add(g, "hanky", "#b9af96", like(cl), .85)
    X, Z = np.meshgrid(np.linspace(-.152, -.082, 9), np.linspace(0, 1, 4)); D.lay(laid_on(sc_, X, zw + .204 + .017 * Z + .006 * (X + .152) / .07, np.array([0, .0042, .0046, .0010])[:, None], np.stack([X, .017 * Z], -1), like(cl)), wool(zw, seams=False), 1.)
    for s in (1, -1):                                                                    # flaps on the hips
        X, Z = np.meshgrid(s * np.linspace(.080, .162, 9), np.linspace(0, 1, 5)); D.lay(laid_on(sc_, X, zw - .052 - .046 * Z - .008 * (np.abs(X) - .08) / .08, np.array([.0008, .0045, .0066, .0074, .0070])[:, None], np.stack([X, -.05 * Z], -1), like(cl)), wool(zw, seams=False), 1.)
    bk = surface(cl, -1)
    for s in (1, -1): y = float(bk(np.array([s * .046]), np.array([zw]))[0]); D.add(turned(button(.0085), np.array([0, -1., 0])).mv(s * .046, y - .0035, zw - .004), "button", "#141114", like(cl), .35)
    for z in (zw + .165, zw + .245, zw + .325): y = float(sf(np.array([0.]), np.array([z]))[0]); D.add(turned(button(.0050, "stud"), np.array([0, 1., 0])).mv(-.004, y + .0100, z), "stud", "#a5803c", Wb, .25, 1.)
    return cl, zw


def door(P, W, zw, J, opens):
    """how much of a place belongs to the fronts that open: weight of the door bone (above the waist), of the tail bone (below). opens: places that may (coat, shirt, lapels)"""
    x, y, z = P.T; f = np.degrees(np.arctan2(np.abs(x), y - .012)); a = 1 - st(f, 48, 80); top = 1 - st(z, J["armL"][2] - .10, J["armL"][2] + .045); arm = W[:, T.ARM].sum(1); d = a * top * np.clip(1 - 2.5 * arm, 0, 1) * opens; k = st(-z, -(zw + .010), -(zw - .11)); return d * (1 - k), d * k


if __name__ == "__main__":
    import room as RM
    out = sys.argv[1]; tex = "tex" in sys.argv; h = H.Human(gender=1, age=54, weight=.50, muscle=.25, height=1.78, seed=31); D = Dress(h, "ownStand", .010); cl, zw = dress(h, D); cs, lk, sh = zip(*D.p); low, cm, pal = T.sheet(list(cs), list(lk), 2048 if tex else 512, 16000, list(sh), D.col, bodies=[(D.t.VB, D.t.body.F)], spp=20 if tex else 1)
    if tex: [Image.fromarray(a).save(f"{TEX}/ownerc_{q}.png") for a, q in zip(cm, "anr")]
    V, F, N, U = [low.V], [low.F], [low.N], [low.UV]; n = len(low.V)
    for g, nm, _ in D.g: q = RM.weld(g); V.append(q["P"]); F.append(q["F"] + n); N.append(q["N"]); U.append(np.tile(pal[nm], (len(q["P"]), 1))); n += len(q["P"])
    V, F, N, U = map(np.concatenate, (V, F, N, U)); RM.write_glb(f"{out}/ownsuit.glb", [dict(node="suit", mat="ownerc", idx=F, attr=dict(POSITION=H._y(V), NORMAL=H._y(N), TEXCOORD_0=np.stack([U[:, 0], 1 - U[:, 1]], -1).astype(np.float32)))], dict(name="ownsuit")); print("ownsuit", len(F), "triangles, waist", round(zw, 3))
