"""Big pieces built for this house: wardrobe, mirror, ceiling mouldings, tables, book cases. Furniture frame: front towards -y, standing on z=0. Wall things: X along the wall, Y up, Z out.
Every function returns Parts = {node: Geo} (see props_bedroom.Parts) or one Geo."""
import numpy as np
from kit import *
from kit import _pt
import props as P, props_hall as PH
from props_bedroom import Parts
RN = np.random.default_rng


def twist(h, r, turns=3., mat="mahog", n=16, m=None):
    """barley twist column: a two-start rope with a cap at both ends"""
    m = m or int(h / .022); z = np.linspace(0, h, m); t = np.linspace(0, 2 * np.pi, n + 1); q = z / h * turns * 2 * np.pi; e = np.clip(np.minimum(z, h - z) / .05, 0, 1); a = np.abs(np.cos((t[None] - q[:, None]))) ** 1.4; R = r * (1 - e[:, None] * .34 * (1 - a)); V = np.stack([R * np.cos(t), R * np.sin(t), np.repeat(z[:, None], n + 1, 1)], -1)
    g = Geo(V, grid_faces(m, n + 1), np.stack([np.repeat(t[None] * r, m, 0), np.repeat(z[:, None], n + 1, 1)], -1) / TILE.get(mat, 1), mat, 70); return g.flip() if (np.cross(g.V[1] - g.V[0], g.V[n + 1] - g.V[0]) @ g.V[0].astype(float)) < 0 else g


def column(h, r=.026, mat="mahog", turns=None):
    b = lambda s: lathe([[r * 1.7, 0], [r * 1.75, .018], [r * 1.3, .028], [r * 1.42, .042], [r * 1.05, .055], [r * 1.15, .066], [r * .92, .078]][::s] if s > 0 else [[r * 1.7, 0], [r * 1.75, .018], [r * 1.3, .028], [r * 1.42, .042], [r * 1.05, .055], [r * 1.15, .066], [r * .92, .078]], 14, mat)
    top = b(1).copy(); top.V[:, 2] = h - top.V[:, 2]; return merge([b(1), top.flip(), twist(h - .15, r, turns or (h - .15) / .30, mat).mv(0, 0, .075)])


def crown(prof, w, d, z, mat="mahog", step=.35):
    """moulding round three sides of a piece of furniture (left, front, right). prof: x out, y up"""
    p = PH.seg([[-w / 2, d / 2, z], [-w / 2, -d / 2, z], [w / 2, -d / 2, z], [w / 2, d / 2, z]], step); g = sweep(np.asarray(prof, float), p, mat, up=(0, 0, 1)); q = Geo(g.V, g.F[:4], g.UV); return g if g.V[:, 1].min() < -d / 2 - 1e-4 else sweep(np.asarray(prof, float) * [-1, 1], p, mat, up=(0, 0, 1)).flip()


def plank(x0, x1, y0, y1, z0, z1, mat="mahog", b=.003, grain="z"): return rbox(x1 - x0, y1 - y0, z1 - z0, b, mat, grain).mv((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)


def panel_front(w, h, lay, mat, th=.026):
    """door of a cupboard: hinge at x=0, bottom at z=0, front face at y=0 towards -y"""
    f = PH.face(w, h, lay, 0, mat, off=(.3, .1), cell=.5); b = quad([w, 0, -th], [0, 0, -th], [0, h, -th], [w, h, -th], mat, 2, 4); e = rbox(w, h, th, .003, mat, "y").mv(w / 2, h / 2, -th / 2); e.keep(np.abs(e.V[e.F][:, :, 2].mean(1) + th / 2) < th / 2 - .004); return merge([f, b, e]).rot("x", 90)


def key_plate(tassel=True):
    """brass plate with key, X across, Y up, Z out"""
    g = [lathe([[.019, 0], [.019, .002], [.013, .004], [0, .004]], 18, "brass").sc(1, 1.9, 1), tube([[0, 0, .003], [0, 0, .030]], .0026, 6, "brass")]; t = np.linspace(0, 2 * np.pi, 13); g.append(tube(np.stack([0 * t, .011 * np.cos(t), .040 + .010 * np.sin(t)], -1), .0024, 5, "brass", caps=False))
    if tassel: g += [tube(catmull([[0, -.008, .044], [.004, -.03, .040], [0, -.06, .034]], 5), .0014, 4, "velvet_r"), lathe([[0, 0], [.004, -.004], [.009, -.012], [.008, -.018], [.010, -.05], [0, -.052]][::-1], 10, "velvet_r").rot("x", -90).mv(0, -.058, .034)]
    return merge(g)


def coat(w=.44, l=1.05, mat="coat", seed=0, sleeve=.60):
    """long coat on a hanger: shoulders at z=0, hangs down. seen from both sides"""
    r = RN(seed); t = np.linspace(0, 2 * np.pi, 49); z = np.linspace(0, 1, 26); f = r.uniform(0, 6.28, 6); R = []
    for q in z:
        k = np.clip(q / .16, 0, 1); a = w / 2 * (.24 + .76 * np.sin(k * np.pi / 2)) * (1 + .14 * q); b = (.028 + .060 * k) * (1 + .5 * q); fold = 1 + q * .13 * np.sin(t * 7 + f[0]) + q * .08 * np.sin(t * 12 + f[1] + 3 * q); R.append(np.stack([a * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .8, b * np.sin(t) * fold, np.full(49, -q * l + .03 * (1 - k) - (1 - k) * 0) + (.012 * np.sin(t * 5 + f[2]) if q > .98 else 0)], -1))
    V = np.stack(R, 1); g = Geo(V, grid_faces(49, 26), np.stack([np.repeat(t[:, None] * .11, 26, 1), np.repeat(z[None] * l, 49, 0)], -1) / TILE.get(mat, .8), mat, 80); e = g.V[g.F]; n = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]); g = g if (n[:, :2] * e.mean(1)[:, :2]).sum() > 0 else g.flip(); gs = [g]
    for s in (-1, 1): p = catmull([[s * w * .40, 0, -.03], [s * w * .52, .004, -.12], [s * w * .53, .014, -.34], [s * w * .49, .030, -sleeve]], 6); k = np.linspace(0, 1, len(p)); gs.append(tube(p, .050 - .010 * k + .004 * np.sin(k * 17 + f[3]), 12, mat))
    c = Geo(np.stack([np.stack([.070 * np.cos(t[::4]) * a, -.012 + .040 * np.sin(t[::4]) * a, np.full(13, zz)], -1) for a, zz in ((1.25, -.02), (1.12, .035), (.95, .045))], 1), grid_faces(13, 3), np.stack([np.repeat(t[::4][:, None] * .07, 3, 1), np.repeat([[0, .05, .08]], 13, 0)], -1), mat, 80); gs += [c, c.copy().flip()]; hk = np.r_[[[0, 0, 0], [0, 0, .05]], np.stack([.022 * np.cos(a := np.radians(np.linspace(-90, 150, 9))), 0 * a, .075 + .022 * np.sin(a)], -1)]; gs.append(tube(hk, .0022, 5, "steel" if False else "iron")); return merge(gs)


def almirah(w=.95, d=.52, h=2.30, mat="mahog", gold=True, coats=True):
    """wardrobe with twisted columns, two panelled doors on hinges (nodes almirah_l, almirah_r) and something hanging in it"""
    g = []; z0, z1 = .20, h - .27; W, D = w / 2, d / 2
    for x in (-W + .06, W - .06):
        for y in (-D + .06, D - .06): g.append(lathe([[.028, 0], [.045, .018], [.050, .040], [.042, .066], [.030, .078], [.036, .092]], 16, mat).mv(x, y, 0))
    g += [plank(-W, W, -D, D, .088, .112, mat, grain="x"), plank(-W + .012, W - .012, -D + .012, D, .112, z0, mat, grain="x"), crown([[0, 0], [.012, 0], [.014, .010], [.006, .018], [.004, .030], [0, .034]], w - .024, d - .012, .110, mat).mv(0, .006, 0)]
    for s in (-1, 1):                                                            # sides with two raised panels, inside plain
        f = PH.face(d - .02, z1 - z0, [(.06, .07, d - .08, .62), (.06, .70, d - .08, z1 - z0 - .07)], 0, mat, off=(s * .2, .5), cell=.6).rot("x", 90); g.append((f.rot("z", 90).mv(W - .012, -D + .01, z0) if s > 0 else f.rot("z", -90).mv(-W + .012, D - .01, z0))); i = quad([-s * 0 + s * (W - .032), -D + .02, z0], [s * (W - .032), D - .02, z0], [s * (W - .032), D - .02, z1], [s * (W - .032), -D + .02, z1], mat, 2, 4); g.append(i.flip() if s > 0 else i)
    g += [quad([-W + .03, D - .02, z0], [W - .03, D - .02, z0], [W - .03, D - .02, z1], [-W + .03, D - .02, z1], mat, 3, 4), quad([W - .012, D, .11], [-W + .012, D, .11], [-W + .012, D, z1 + .05], [W - .012, D, z1 + .05], mat, 2, 4), quad([-W + .03, -D + .02, z0 + .002], [W - .03, -D + .02, z0 + .002], [W - .03, D - .02, z0 + .002], [-W + .03, D - .02, z0 + .002], mat, 2, 2)]
    st = .070
    for s in (-1, 1): x = s * (W - .012 - st / 2); g += [plank(x - st / 2, x + st / 2, -D + .012, -D + .044, z0, z1, mat), column(z1 - z0 - .02, .021, mat, (z1 - z0) / .26 * -s).mv(x, -D - .006, z0 + .008), plank(x - st / 2 - .004, x + st / 2 + .004, -D - .044, -D + .02, z0 - .030, z0 + .010, mat, grain="x"), plank(x - st / 2 - .004, x + st / 2 + .004, -D - .044, -D + .02, z1 - .016, z1 + .012, mat, grain="x")]
    g += [plank(-W + .012, W - .012, -D + .012, D, z1, z1 + .11, mat, grain="x"), crown([[0, 0], [.006, .004], [.010, .014], [.022, .030], [.028, .050], [.050, .068], [.056, .074], [.058, .090], [.054, .096], [0, .098]], w - .024, d - .012, z1 + .075, mat).mv(0, .006, 0), plank(-W + .02, W - .02, -D + .02, D, z1 + .11, z1 + .165, mat, grain="x")]
    dw = (w - .024 - 2 * st) / 2 - .002; dh = z1 - z0 - .012; lay = [(.055, .07, dw - .055, .46), (.055, .53, dw - .055, dh - .07)]; o = {}; parts = {}
    for n, s in (("almirah_l", -1), ("almirah_r", 1)):
        e = panel_front(dw, dh, lay, mat); e = e if s < 0 else _mirx(e, dw); hz = 1.02 - z0; hinge = [lathe([[0, 0], [.006, .001], [.006, .058], [0, .060]], 8, "brass").mv(.0 if s < 0 else dw, -.004, z) for z in (.14, dh - .20)]; kx = dw - .030 if s < 0 else .030; k = [key_plate(s > 0).rot("x", 90).mv(kx, 0, hz)]
        if gold: c = PH.carve("rose", .12, .12, .014, 30, 30, "carve_gold", base=.0, skirt=.003).rot("x", 90).mv(dw / 2, -.004, dh - .07 - .10); k.append(c)
        x0 = s * (dw + .002) if s < 0 else .002; parts[n] = merge([e] + hinge + k).mv(x0, -D + .030, z0 + .006); o[n] = [(-dw - .002) if s < 0 else dw + .002, -D + .030, z0 + .006]
    if gold:
        c = PH.carve("crest", w * .62, w * .31, .030, 34, 18, "carve_gold", base=.004, skirt=.03, flare=.02).rot("x", 90).mv(0, -D - .010, h - .075 + w * .10); g.append(c)
        L_ = w - .16; ah = .058; _, v0, _, v1 = PH.rbx("rin"); nx = int(L_ / .016); U, Vv = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, 5), indexing="ij"); k = L_ / (ah * 4); Hh = PH.hreg("rin", 5.); zz = Hh[((1 - Vv) * 511).astype(int), (np.mod(U * k, 1) * 2047).astype(int)] * .008 * np.sin(np.pi * Vv) ** .3; g.append(Geo(np.stack([(U - .5) * L_, -zz - .002, Vv * ah], -1), grid_faces(nx + 1, 5), np.stack([U * k, v0 + (v1 - v0) * Vv], -1), "carve_gold", 70).mv(0, -D + .011, z1 + .012))
    g.append(tube([[-W + .03, .03, z1 - .10], [W - .03, .03, z1 - .10]], .011, 8, "brass")); inn = []
    if coats: inn = [coat(.34, 1.15, "coat", 1).rot("z", 82).mv(-.26, .045, z1 - .20), coat(.33, 1.0, "suit", 2).rot("z", 97).mv(-.10, .045, z1 - .20), coat(.34, 1.22, "velvet_g", 3).rot("z", 86).mv(.09, .045, z1 - .20)]
    parts["almirah"] = merge(g + inn); return Parts(parts, o, h=h)


def _mirx(g, w): g = g.copy(); g.V[:, 0] = w - g.V[:, 0]; return g.flip()


def gilt_mirror(w=.60, h=.92, style=0, seed=3):
    """carved gold frame with old glass; node mirror_glass"""
    return Parts(dict(mirror=PH.frame(w, h, style, step=.014, seed=seed), mirror_glass=quad([-w / 2 - .004, -h / 2 - .004, .020], [w / 2 + .004, -h / 2 - .004, .020], [w / 2 + .004, h / 2 + .004, .020], [-w / 2 - .004, h / 2 + .004, .020], "mirror", 3, 4)))


def ceiling(x0, y0, x1, y1, z, field="cp_white", mat="plaster_n", border=.42, w=.11, d=.045):
    """plaster frame on the ceiling with a papered field in it. returns (moulding Geo, field quad, border quads) facing down"""
    a, b, c, e = x0 + border, y0 + border, x1 - border, y1 - border; pr = np.array([[0, 0], [.004, .012], [.012, .016], [.020, .014], [.028, .022], [.045, .040], [.062, .045], [.078, .040], [.090, .022], [.098, .014], [.106, .012], [.110, 0]]) * [w / .11, d / .045]; p = PH.seg([[a, b, z], [c, b, z], [c, e, z], [a, e, z], [a, b, z]], .4)[:-1]; m = sweep(pr * [1, -1], p, mat, up=(0, 0, 1), closed=True); k = m.V[m.F]; n = np.cross(k[:, 1] - k[:, 0], k[:, 2] - k[:, 0]).sum(0); m = m if n[2] < 0 else m.flip()
    dn = lambda u0, v0, u1, v1, mt, nx=4, ny=4: quad([u1, v0, z], [u0, v0, z], [u0, v1, z], [u1, v1, z], mt, nx, ny); return m, dn(a, b, c, e, field), [dn(x0, y0, x1, b, mat, 4, 1), dn(x0, e, x1, y1, mat, 4, 1), dn(x0, b, a, e, mat, 1, 4), dn(c, b, x1, e, mat, 1, 4)]


def dial(r, z=0.0, t=(2, 15), mat="iron"):
    """white enamel dial with hands, faces +Z. returns (dial, hands)"""
    f = lathe([[r, z], [r * .88, z], [r * .66, z], [r * .40, z], [r * .16, z], [0, z]], 48, "clockface"); f.UV = f.V[:, :2] / (2 * r) + .5; hs = []
    for a, l, w, k in ((t[0] * 30 + t[1] / 2, .54, .060, .003), (t[1] * 6, .82, .042, .006)): h = Geo([[-w * r / 2, -.12 * r, k], [w * r / 2, -.12 * r, k], [w * r * .75, l * r * .70, k], [0, l * r, k], [-w * r * .75, l * r * .70, k]], [[0, 1, 2], [0, 2, 4], [4, 2, 3]], np.zeros((5, 2)), mat); hs.append(h.rot("z", -a).mv(0, 0, z))
    return f, merge(hs + [lathe([[.055 * r, z], [.05 * r, z + .010], [0, z + .012]], 12, mat)])


def longcase(mat="mahog", tm=(2, 15), h=2.28):
    """longcase clock: bracket feet, panelled plinth, waist with a glass door (pendulum and weights behind it), hood with twisted columns and swan necks. nodes clock_case, clock_glass, pendulum (hangs from its origin)"""
    g = []; bw, bd, bh = .47, .27, .50; ww, wd, wz1 = .355, .215, 1.60; hw, hd, hz1 = .45, .26, 2.06
    for x in (-1, 1): g += [plank(x * bw / 2 - .05 * (x > 0), x * bw / 2 + .05 * (x < 0), -bd / 2, bd / 2 - .02, 0, .085, mat, .006, "x")]
    g += [plank(-bw / 2 + .012, bw / 2 - .012, -bd / 2 + .012, bd / 2, .06, bh, mat), crown([[0, 0], [.012, 0], [.014, .012], [.006, .022], [.002, .034], [0, .036]], bw - .024, bd - .012, .083, mat).mv(0, .006, 0), PH.face(bw - .03, bh - .15, [(.055, .055, bw - .085, bh - .205)], 0, mat, off=(.3, .2)).rot("x", 90).mv(-bw / 2 + .015, -bd / 2 + .0105, .125), crown([[0, 0], [.010, .003], [.010, .012], [-.004, .030], [-.020, .040], [-.040, .046], [-.055, .050]], bw - .010, bd - .002, bh - .006, mat).mv(0, .002, 0)]
    f0 = -wd / 2 + .010; o = (-.105, .105, .72, 1.42); wz0 = bh + .03                                                                              # waist: four sides, window in the front
    for s in (-1, 1): g += [plank(s * ww / 2 - (.014 if s > 0 else 0), s * ww / 2 + (.014 if s < 0 else 0), -wd / 2 + .010, bd / 2, wz0, wz1, mat), twist(wz1 - wz0 - .14, .013, 4.5 * s, mat).mv(s * (ww / 2 - .004), -wd / 2 + .004, wz0 + .07)] + [lathe([[.017, 0], [.018, .008], [.013, .016], [.017, .026], [.016, .034]], 12, mat).mv(s * (ww / 2 - .004), -wd / 2 + .004, z) for z in (wz0 + .036, wz1 - .072)]
    g += [plank(-ww / 2 + .008, o[0], f0 - .012, f0 + .010, wz0, wz1, mat), plank(o[1], ww / 2 - .008, f0 - .012, f0 + .010, wz0, wz1, mat), plank(o[0], o[1], f0 - .012, f0 + .010, wz0, o[2], mat, grain="x"), plank(o[0], o[1], f0 - .012, f0 + .010, o[3], wz1, mat, grain="x"), quad([-ww / 2 + .004, .095, wz0], [ww / 2 - .004, .095, wz0], [ww / 2 - .004, .095, wz1], [-ww / 2 + .004, .095, wz1], mat, 2, 5), quad([o[0] - .03, .095, o[2] - .001], [o[0] - .03, f0, o[2] - .001], [o[1] + .03, f0, o[2] - .001], [o[1] + .03, .095, o[2] - .001], mat).flip()]
    q = np.array([[o[0], 0, o[2]], [o[1], 0, o[2]], [o[1], 0, o[3]], [o[0], 0, o[3]]]) + [0, f0 - .012, 0]; b = sweep(np.array([[-.004, -.006], [-.002, .006], [.006, .009], [.014, .006], [.016, 0]]), np.c_[q[:, 0], q[:, 2], 0 * q[:, 0]], "brass", up=(0, 0, 1), closed=True); b = b if (np.cross(b.V[b.F[:, 1]] - b.V[b.F[:, 0]], b.V[b.F[:, 2]] - b.V[b.F[:, 0]]).sum(0)[2]) > 0 else b.flip(); g.append(b.rot("x", 90).mv(0, f0 - .012, 0)); gl = quad([o[0], f0 - .010, o[2]], [o[1], f0 - .010, o[2]], [o[1], f0 - .010, o[3]], [o[0], f0 - .010, o[3]], "glass"); g += [key_plate(False).rot("x", 90).sc(.7).mv(o[1] + .022, f0 - .012, 1.07)]
    for x, zz in ((-.055, 1.20), (.055, 1.30)): g += [lathe([[0, 0], [.004, .002], [.022, .012], [.024, .020], [.024, .16], [.020, .172], [.004, .178], [0, .180]], 18, "brass").mv(x, .035, zz - .28), tube([[x, .035, zz - .10], [x, .035, 1.60]], .0014, 4, "brass")]
    pd = merge([tube([[0, 0, 0], [0, 0, -.66]], .0032, 6, "brass"), lathe([[.060, -.004], [.060, .0], [.050, .009], [.012, .014], [0, .014]], 28, "brass").rot("x", 90).mv(0, -.004, -.70), lathe([[0, -.004], [.060, -.004]], 28, "brass").rot("x", 90).mv(0, -.004, -.70)])
    g += [crown([[0, 0], [.006, .004], [.010, .016], [.030, .036], [.046, .048], [.050, .056], [.050, .066], [0, .068]], ww - .010, wd - .002, wz1 - .012, mat).mv(0, .002, 0), plank(-hw / 2, hw / 2, -hd / 2 - .006, bd / 2, wz1 + .050, wz1 + .068, mat, grain="x")]                       # moulding under the hood
    z0 = wz1 + .066; dz = z0 + .215; r = .135; y0 = -hd / 2 + .024                                                                              # hood: sides, front with a round hole = ring + square, columns
    for s in (-1, 1): g += [plank(s * (hw / 2 - .035) - .010, s * (hw / 2 - .035) + .010, -hd / 2 + .03, bd / 2, z0, hz1, mat), column(hz1 - z0 - .012, .0135, mat, 3.5 * s).mv(s * (hw / 2 - .030), -hd / 2 + .010, z0 + .002)]
    t = np.linspace(0, 2 * np.pi, 49); k = np.maximum(np.abs(np.cos(t)), np.abs(np.sin(t))); a = hw / 2 - .045; ring = np.stack([np.stack([(r + .010) * np.cos(t), (r + .010) * np.sin(t)], -1), np.stack([a * np.cos(t) / k, (dz - z0) * np.sin(t) / k], -1)], 1); fr = Geo(np.concatenate([ring, np.zeros((49, 2, 1))], -1), grid_faces(49, 2), ring[..., ::-1] / 1.2, mat, 30); fr = fr if np.cross(fr.V[fr.F[0, 1]] - fr.V[fr.F[0, 0]], fr.V[fr.F[0, 2]] - fr.V[fr.F[0, 0]])[2] > 0 else fr.flip(); g.append(fr.rot("x", 90).mv(0, y0, dz)); f, hs = dial(r, 0.0, tm); g += [f.rot("x", 90).mv(0, y0 + .012, dz), hs.rot("x", 90).mv(0, y0 + .012, dz), lathe([[r - .002, -.014], [r + .002, .004], [r + .010, .008], [r + .018, .004], [r + .020, 0]], 48, "brass").rot("x", 90).mv(0, y0, dz)]
    g += [plank(-a, a, y0 - .001, y0 + .02, 2 * dz - z0 - .002, hz1, mat, grain="x"), crown([[0, 0], [.006, .003], [.010, .014], [.026, .030], [.034, .040], [.036, .050], [0, .052]], hw - .010, hd + .006, hz1 - .010, mat).mv(0, -.002, 0), plank(-hw / 2 + .01, hw / 2 - .01, -hd / 2, bd / 2, hz1 + .03, hz1 + .042, mat, grain="x")]
    for s in (-1, 1):                                                                                                                       # swan neck pediment with gold rosettes
        x = np.linspace(0, 1, 15); p = np.stack([s * (hw / 2 + .012 - x * (hw / 2 - .040)), 0 * x - hd / 2 + .004, hz1 + .042 + .130 * (3 * x ** 2 - 2 * x ** 3)], -1); low = p.copy(); low[:, 2] = hz1 + .040; w = Geo(np.stack([low, p], 1), grid_faces(15, 2), np.stack([p[:, None, 0].repeat(2, 1), np.stack([low[:, 2], p[:, 2]], 1)], -1) / 1.2, mat, 40); w = w if np.cross(w.V[w.F[0, 1]] - w.V[w.F[0, 0]], w.V[w.F[1, 2]] - w.V[w.F[0, 0]])[1] < 0 else w.flip(); g += [w, w.copy().flip().mv(0, .016, 0), tube(p + [0, -.004, .004], .010, 8, mat), PH.carve("rose", .062, .062, .010, 12, 12, "carve_gold", skirt=.004).rot("x", 90).mv(s * .040, -hd / 2 - .006, hz1 + .172 - .004)]
    fin = lathe([[0, 0], [.022, 0], [.024, .008], [.012, .018], [.010, .030], [.022, .044], [.026, .060], [.020, .076], [.008, .088], [.006, .102], [.0025, .125], [0, .128]], 16, "brass"); g += [plank(-.022, .022, -hd / 2 + .0, -hd / 2 + .03, hz1 + .04, hz1 + .105, mat), fin.copy().mv(0, -hd / 2 + .015, hz1 + .105)] + [fin.copy().sc(.85).mv(s * (hw / 2 - .02), -hd / 2 + .02, hz1 + .042 + .0) for s in (-1, 1)]
    return Parts(dict(clock_case=merge(g), clock_glass=gl, pendulum=pd.mv(0, .000, 1.62)), dict(pendulum=[0, 0, 1.62]), h=h)


def key_board(n=(5, 2), w=.44, h=.34, left=99, seed=2):
    """every room of the house has its key (wall): board with a gilt bead, hooks, keys with ivory tags. left = how many keys still hang there"""
    r = RN(seed); g = [rbox(w, h, .018, .004, "mahog", "x").mv(0, 0, .009)]; q = np.array([[-w / 2 + .012, -h / 2 + .012, .018], [w / 2 - .012, -h / 2 + .012, .018], [w / 2 - .012, h / 2 - .012, .018], [-w / 2 + .012, h / 2 - .012, .018]]); a = np.linspace(0, np.pi, 6); g.append(sweep(np.c_[-.004 * np.cos(a), .004 * np.sin(a)], q, "gilt", up=(0, 0, 1), closed=True)); k = 0
    for j in range(n[1]):
        for i in range(n[0]):
            x, y = (i - (n[0] - 1) / 2) * w * .175, h / 2 - .055 - j * h * .44; g.append(tube(catmull([[x, y, .018], [x, y, .034], [x, y + .010, .040]], 4), .0022, 6, "brass")); k += 1
            if k > left: continue
            tl = r.uniform(-7, 7); t = np.linspace(0, 2 * np.pi, 13); m = ("brass", "iron", "brass", "silver")[r.integers(4)]; ky = [tube(np.stack([.011 * np.cos(t), .013 * np.sin(t) - .010, 0 * t], -1), .0022, 5, m, caps=False), tube([[0, -.022, 0], [0, -.072, 0]], .0026, 6, m), rbox(.013, .013, .0025, .0005, m).mv(.0075, -.063, 0), rbox(.008, .004, .0025, .0005, m).mv(.0055, -.050, 0), lathe([[.0045, -.026], [.0045, -.022]], 8, m).rot("x", -90).mv(0, -.048, 0), tube([[.006, -.018, 0], [.016, -.034, .003]], .0008, 3, "iron"), lathe([[.011, 0], [.011, .002], [0, .002]], 12, "ivory").sc(1, 1.35, 1).mv(.018, -.046, .002)]
            g.append(merge(ky).rot("z", tl).mv(x, y + .001, .036))
    return merge(g)


def door_mat(w=1.15, d=.50): t = [quad([-w / 2, -d / 2, .014], [w / 2, -d / 2, .014], [w / 2, d / 2, .014], [-w / 2, d / 2, .014], "carpet_w", 10, 5), sweep(np.array([[0, .014], [.004, .012], [.006, 0]]), PH.seg([[w / 2, -d / 2, 0], [w / 2, d / 2, 0], [-w / 2, d / 2, 0], [-w / 2, -d / 2, 0], [w / 2, -d / 2, 0]], .2)[:-1], "iron", up=(0, 0, 1), closed=True)]; return merge(t)
