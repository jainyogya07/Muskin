"""python studio.py studio OUTDIR [--quick|--mid]   the painting room behind the small door of the hallway. North light through a sloping glass roof, easels with lives that nobody has lived yet, and at the far end something tall under a sheet.
x -9.3..-2.62, y 9.6..15.6, z 0..3.9. The door to the hallway: x -2.0, y 12.1..13.1. The big mirror stands against the west wall opposite the door; its glass is made in the game (meta mirror).
Groups: 0 the work lamp, 1 the hallway through the open door, 3 the sky, 4 the moon behind running clouds (hard), 5 lightning."""
import sys, os
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from kit import *
import kit, room as RM, human as HU
from room import *
import house as H, props as P, lux as X, nature as N
from loop4 import frame_s
from weapons import chair
RM.ALB.update(canvas_c=.42, splat=.05, studio_art=.16, lacquer=.02, brass_p=.35, leather_t=.10, metal_white=.35, pnt_w=.6, pnt_r=.12, pnt_b=.05, pnt_y=.4, pnt_k=.03, paper=.5, lay=.38, iron=.05, velvet=.03, rag=.3, bulb=.6)
kit.TILE.update(plaster_br=2.7, canvas_c=1.0, brass_p=1.0, lacquer=1.0, leather_t=1.0, lay=1.0, rag=1.0, pnt_w=1, pnt_r=1, pnt_b=1, pnt_y=1, pnt_k=1); A = lambda *q: np.array(q, float); mm = np.linalg.norm; rnd = np.random.default_rng
X0, X1, Y0, Y1, HT, YS, ZN = -9.3, -2.62, 9.6, 15.6, 3.9, 12.75, 2.30; GX0, GX1 = -8.75, -3.25; D0, D1, DH = 12.1, 13.1, 2.2; MW, MH, MY, MZ, MD = 1.50, 2.34, 12.6, .20 + 1.17, .186                # mirror: width, height, middle (y, z), distance of the glass from the wall
def box(x0, x1, y0, y1, z0, z1, mat, b=.004, grain="z", open_=""): return rbox(x1 - x0, y1 - y0, z1 - z0, b, mat, grain, open_=open_).mv((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
def bar(a, b, w, d, mat="wood_raw", up=(0, 0, 1)):
    """a squared stick between two points"""
    a, b = A(*a), A(*b); L = mm(b - a); g = rbox(w, d, L, .003, mat, "z").mv(0, 0, L / 2); z = (b - a) / L; x = np.cross(up, z); x = x / mm(x) if mm(x) > 1e-4 else A(1, 0, 0); y = np.cross(z, x); g.V = g.V @ np.stack([x, y, z]).astype(np.float32) + a.astype(np.float32); return g


def picture(w, h, cell, th=.022):
    """a stretched canvas, front to +z, middle at the origin; cell of studio_art"""
    u0, v0 = cell % 4 / 4, 1 - (cell // 4 + 1) / 2; e = .004; n, m = 7, 9; x, y = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, m), indexing="ij"); z = -.0016 * np.clip((1 - x ** 4) * (1 - y ** 4), 0, 1); g = Geo(np.stack([x * w / 2, y * h / 2, th + .0022 + z], -1), grid_faces(n, m), np.stack([u0 + (.5 + x / 2 * .985) / 4, v0 + (.5 + y / 2 * .985) / 2], -1), "studio_art", 60); b = rbox(w + e, h + e, th, .004, "canvas_c", "y", open_="-z").mv(0, 0, th / 2 - .0006); s = [rbox(w - .004, .042, .016, .002, "wood_raw", "x").mv(0, k * (h / 2 - .023), .006) for k in (-1, 1)] + [rbox(.042, h - .09, .016, .002, "wood_raw", "y").mv(k * (w / 2 - .023), 0, .006) for k in (-1, 1)] + [rbox(w - .09, .036, .014, .002, "wood_raw", "x").mv(0, 0, .006)]; bk = quad([w / 2 - .01, -h / 2 + .01, .013], [-w / 2 + .01, -h / 2 + .01, .013], [-w / 2 + .01, h / 2 - .01, .013], [w / 2 - .01, h / 2 - .01, .013], "canvas_c"); return merge([g, b, bk] + s)


def easel(w, h, cell, z0=.72, H_=1.96, tilt=11, seed=0):
    """studio easel with a picture on it. Origin on the floor under the tray, the picture looks to +y"""
    r = rnd(seed); s, c = np.sin(np.radians(tilt)), np.cos(np.radians(tilt)); at = lambda z, d=0: A(0, -z * s - d, z * c); g = []
    for k in (-1, 1): g.append(bar([k * .33, .06, 0], at(H_) + [k * .055, .0, 0], .040, .026)); g.append(rbox(.05, .07, .02, .004, "steel_b").mv(k * .33, .055, .010))
    g.append(bar([0, -.95, 0], at(H_ - .14, .02), .036, .026)); g.append(bar(at(.20, -.012), at(H_ + .16, -.012), .046, .020)); t = lambda q: q.rot("x", tilt); g += [t(rbox(.60, .024, .045, .003, "wood_raw", "x").mv(0, -.004, .46)), t(rbox(.24, .024, .045, .003, "wood_raw", "x").mv(0, -.004, 1.40))]
    g += [t(rbox(max(.46, w * .8), .092, .018, .003, "wood_raw", "x").mv(0, .046, z0 - .010)), t(rbox(max(.46, w * .8), .010, .034, .002, "wood_raw", "x").mv(0, .090, z0 - .002)), t(rbox(.10, .060, .046, .004, "wood_raw").mv(0, .034, z0 + h + .022)), t(lathe([[0, 0], [.016, 0], [.018, .004], [.018, .016], [.006, .020], [0, .020]], 12, "steel_b").rot("x", -90).mv(0, .02, z0 - .07))]
    g.append(t(picture(w, h, cell).rot("x", 90).rot("z", 180).mv(0, .024, z0 + h / 2)))
    for k in range(int(r.integers(1, 4))): L_ = r.uniform(.17, .26); g.append(t(brush(L_, seed * 7 + k, "steel_b").rot("y", 90).rot("z", r.uniform(-8, 8)).mv(r.uniform(-.15, .02), .058 + .012 * k, z0 + .006)))
    return merge(g)


def brush(L=.24, seed=0, hair=None):
    """along +z, the hair at the end"""
    q = hair or ("pnt_w", "pnt_r", "pnt_b", "pnt_y", "pnt_k")[seed % 5]; r = .0032 + .0016 * (seed % 3); return merge([lathe([[0, 0], [r * .5, .002], [r * .9, L * .2], [r * 1.25, L * .55], [r * .8, L * .74]], 7, "wood_raw" if hair or seed % 3 else "lacquer"), lathe([[r * .85, L * .74], [r * 1.0, L * .76], [r * 1.05, L * .86]], 7, "steel_b"), lathe([[r * 1.0, L * .86], [r * 1.5, L * .92], [r * .9, L * .98], [0, L]], 7, q)])


def jar(seed, n=6, h=.115, r=.036):
    q = rnd(seed); g = [lathe([[0, .004], [r * .92, .004], [r, .012], [r, h * .82], [r * .90, h * .90], [r * .93, h]], 18, "glass"), lathe([[0, 0], [r * .92, 0], [r, .010]], 18, "glass"), lathe([[0, .008], [r * .94, .008], [r * .94, h * .42], [0, h * .42]], 14, ("pnt_k", "pnt_k", "pnt_b")[seed % 3])]
    for k in range(n): a, L = q.uniform(0, 6.28), q.uniform(.20, .30); g.append(brush(L, int(q.integers(0, 99))).rot("x", q.uniform(4, 16)).rot("z", np.degrees(a)).mv(-.018 * np.sin(a) * 0 + .012 * np.cos(a), .012 * np.sin(a), .012))
    return merge(g)


def tubep(seed):
    """a tube of paint, squeezed; lies along x"""
    q = rnd(seed); m = ("pnt_w", "pnt_r", "pnt_b", "pnt_y", "pnt_k")[seed % 5]; L = q.uniform(.075, .11); n, k = 9, 13; t = np.linspace(0, 1, n)[:, None]; f = np.linspace(0, 2 * np.pi, k)[None]; ry = np.interp(t, [0, .5, 1], [.0135, .0125, .0095]); rz = np.interp(t, [0, .3, .7, 1], [.0012, .0045, .0095, .0095]) * (1 + .2 * np.sin(t * 13 + seed)); V = np.stack([np.repeat(t * L, k, 1), ry * np.cos(f), rz * np.sin(f) + rz.max() * .9], -1); return merge([Geo(V, grid_faces(n, k), np.stack([np.repeat(t, k, 1), np.repeat(f / 6.28, n, 0)], -1), "pnt_w", 50), lathe([[.0095, 0], [.006, .004], [.006, .012], [0, .012]], 10, "pnt_w").rot("y", 90).mv(L, 0, rz.max() * .9), lathe([[0, .010], [.0075, .010], [.0075, .022], [0, .022]], 10, "lacquer").rot("y", 90).mv(L, 0, rz.max() * .9), Geo(V[2:6, :7] * [1, 1.02, 1.05], grid_faces(4, 7), np.zeros((28, 2)), m, 50)])


def palette():
    a = np.linspace(0, 2 * np.pi, 49)[:-1]; o = np.stack([.20 * np.cos(a) * (1 + .10 * np.cos(a * 2)), .145 * np.sin(a) * (1 + .12 * np.cos(a - .6))], 1); c = len(o); top = np.c_[o, np.full(c, .006)]; bot = np.c_[o, np.zeros(c)]; F = [[i, (i + 1) % c, 2 * c] for i in range(c)] + [[c + i, c + (i + 1) % c, i] for i in range(c)] + [[c + (i + 1) % c, (i + 1) % c, i] for i in range(c)]; g = [Geo(np.r_[top, bot, [[0, 0, .006]]], F, np.r_[o, o, [[0, 0]]] / 1.2, "wood_raw", 40)]; q = rnd(3)
    for k in range(11): a_ = .5 + k * .42; r = q.uniform(.012, .022); s = lathe([[r, 0], [r * .8, .003], [r * .45, .006 * q.uniform(.7, 1.6)], [0, .008]], 9, ("pnt_w", "pnt_y", "pnt_r", "pnt_b", "pnt_k")[k % 5]); s.V[:, :2] *= 1 + .25 * np.sin(np.arctan2(s.V[:, 1], s.V[:, 0]) * 3 + k)[:, None]; g.append(s.mv(.150 * np.cos(a_), .105 * np.sin(a_), .006))
    return merge(g)


def rag(seed=0, w=.30):
    n = 21; a, b = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n), indexing="ij"); z = .020 + .022 * N.fbm2(a * 1.7, b * 1.7, seed, 1.0, 4) + .014 * np.abs(np.sin(a * 4 + 2 * b)); g = Geo(np.stack([a * w * .5 * (1 - .12 * b * b), b * w * .42, np.clip(z, .002, 1) * np.clip(1.6 - np.hypot(a, b), .1, 1)], -1), grid_faces(n, n), np.stack([a, b], -1) * .3, "rag", 80); return g


def lay(pose):
    """the wooden man, 32 cm. 0 his arms hang, 1 the right hand is up, 2 both palms forward, 3 the left arm points to the side. Looks to +y"""
    g = [lathe([[0, 0], [.050, 0], [.052, .004], [.050, .012], [.012, .016], [0, .016]], 22, "lay"), tube([[0, -.012, .012], [0, -.012, .15]], .0018, 6, "lay")]
    def egg(p, r, z, m="lay"): a = np.linspace(0, np.pi, 9); return lathe([[r * np.sin(t) * (1 + .10 * np.cos(t)), -z * np.cos(t)] for t in a], 12, m).mv(*p)
    def limb(a, b, r0, r1): a, b = A(*a), A(*b); L = mm(b - a); d = (b - a) / L; return tube(np.linspace(a + d * .004, b - d * .004, 7), np.array([.35, .85, 1, .95, .85, .75, .35]) * np.linspace(r0, r1, 7), 9, "lay")
    B = lambda p, r=.0055: egg(p, r, r, "lay"); hip = A(0, 0, .172); ch = A(0, -.002, .222)
    g += [egg(hip, .0205, .017), B([0, 0, .193], .009), egg(ch, .0255, .026), tube([[0, 0, .246], [0, .002, .260]], .0058, 8, "lay"), egg([0, .003, .282], .0165, .0225)]
    for s in (-1, 1):
        k, f = A(s * .0125, .004, .092), A(s * .0135, -.001, .020); g += [B([s * .0115, 0, .162]), limb([s * .0115, 0, .158], k, .0100, .0080), B(k), limb(k, f, .0080, .0060), B(f, .0045), egg([s * .0135, .010, .0205], .0062, .0045).sc(1, 1, 1)]; sh = A(s * .0315, 0, .238); g.append(B(sh, .0065)); up = (pose == 2) or (pose == 1 and s == 1)
        e, h = (sh + [s * .010, .020, -.004], sh + [s * .006, .036, .050]) if up else (sh + [s * .053, .004, .004], sh + [s * .106, .012, .010]) if pose == 3 and s == -1 else (sh + [s * .008, -.002, -.056], sh + [s * .010, .010, -.108]); g += [limb(sh, e, .0072, .0058), B(e, .0050), limb(e, h, .0058, .0045), egg(h + ([0, .002, .010] if up else [0, .002, -.010]), .0060, .0110)]
    return merge(g)


def mask(age, seed=215):
    """a plaster cast of a sleeping face: his, at ten, at thirty, at seventy. Faces +z, middle at the origin, back open"""
    h = HU.Human(gender=1, age=age, weight=.45, muscle=.45, seed=seed); hd = HU.part(h, "head").pick("body"); m = HU.decimate(hd, 4600); V = HU.posed(m, None, {"blinkL": 1, "blinkR": 1}); J = h.J; c = (J["eyeL"] + J["eyeR"]) / 2; V = V - c; F = m.F; q = V[F].mean(1); y0 = -.052 + .010 * np.sin(q[:, 0] * 60); keep = (q[:, 1] > y0) & (q[:, 2] > -.112) & (q[:, 2] < .098); F = F[keep]; V = np.stack([-V[:, 0], V[:, 2], V[:, 1]], -1); V[:, 2] += .055; g = Geo(V, F, V[:, :2], "plaster_w", 80); t = g.V[g.F]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 2].sum(); return g if n > 0 else g.flip()


def worklamp(x, y, z, tx, ty, tz):
    """three thin legs, an arm, a tin shade that looks at (tx, ty, tz). Returns the thing and the place of the bulb"""
    g = [tube([[x, y, .62], [x + .34 * np.cos(a), y + .34 * np.sin(a), .010]], .0085, 7, "steel_b") for a in (.4, 2.5, 4.6)] + [tube([[x, y, .55], [x, y, z - .02]], .0095, 9, "steel_b"), lathe([[0, 0], [.020, 0], [.020, .05], [0, .05]], 12, "steel_b").mv(x, y, 1.02), lathe([[0, 0], [.016, 0], [.018, .010], [.016, .034], [0, .034]], 12, "steel_b").mv(x, y, z - .035)]
    d = A(tx - x, ty - y, tz - z); d /= mm(d); s = lathe([[.026, -.060], [.034, -.045], [.040, .0], [.060, .040], [.125, .125], [.128, .130], [.122, .126], [.056, .040], [.036, .0], [.0, -.02]], 26, "pnt_w"); b = lathe([[0, .020], [.016, .024], [.020, .040], [.031, .066], [.030, .086], [.016, .102], [0, .106]], 14, "bulb"); u = np.cross(d, [0, 0, 1.]); u /= mm(u); w = np.cross(u, d); M = np.stack([u, w * -1, d]).astype(np.float32) if np.linalg.det(np.stack([u, w * -1, d])) > 0 else np.stack([u, w, d]).astype(np.float32); o = A(x, y, z) + d * .05
    for q in (s, b): q.V = q.V @ M + o.astype(np.float32)
    g += [s, b, tube([[x, y, z - .01], o - d * .055], .008, 7, "steel_b"), tube(catmull([o - d * .06, o - d * .13 + [0, 0, -.08], [x + .03, y + .02, 1.3], [x + .02, y + .05, .5], [x + .15, y - .10, .02], [x + .55, y - .50, .012]], 7), .0036, 6, "steel_b", caps=False)]; return merge(g), o + d * .075, d


def make(name):
    R = Room(name, 1024); r = rnd(12); v = lambda g, n="static", o=None: R.vert(g, n, o) if o is not None else R.vert(g, n); L_, W_ = X1 - X0, Y1 - Y0; PL = "plaster_br"
    Ww, We, Ws, Wn = Wall([X0, Y0, 0], [0, 1, 0], [1, 0, 0]), Wall([X1, Y1, 0], [0, -1, 0], [-1, 0, 0]), Wall([X1, Y0, 0], [-1, 0, 0], [0, 1, 0]), Wall([X0, Y1, 0], [1, 0, 0], [0, -1, 0])
    R.lmap(quad([X0, Y0, 0], [X1, Y0, 0], [X1, Y1, 0], [X0, Y1, 0], "oak_floor", 14, 12).chart(0, lambda V: V[:, :2]))
    # ---- walls. The two side walls follow the roof
    ht = lambda y: np.interp(y, [Y0, YS, Y1], [HT, HT, ZN])
    def side(W, ln, hole, c):
        xs = np.unique(np.r_[np.linspace(0, ln, 13), (YS - Y0) if W is Ww else (Y1 - YS), *(hole[:2] if hole else [])]); gs = []
        for a, b in zip(xs, xs[1:]):
            y = lambda q: Y0 + q if W is Ww else Y1 - q; lo = hole[2] if hole and hole[0] - 1e-6 <= a and b <= hole[1] + 1e-6 else 0
            for k in range(8): t0, t1 = k / 8, (k + 1) / 8; z = lambda x, t: lo + (ht(y(x)) - lo) * t; V = A([a, z(a, t0), 0], [b, z(b, t0), 0], [b, z(b, t1), 0], [a, z(a, t1), 0]); gs.append(Geo(V, [[0, 1, 2], [0, 2, 3]], V[:, :2] / 2.7, PL, 60))
        R.lmap(W(merge(gs)).chart(c, lambda V: V[:, [1, 2]]))
    side(Ww, W_, None, 1); side(We, W_, (Y1 - D1, Y1 - D0, DH), 2)
    R.lmap(Ws(quad([0, 0, 0], [L_, 0, 0], [L_, HT, 0], [0, HT, 0], PL, 12, 8)).chart(3, lambda V: V[:, [0, 2]])); a, b = GX0 - X0, GX1 - X0; n0, n1 = .94, 2.14
    for i, (p, q, s, t) in enumerate(((0, a, 0, ZN), (b, L_, 0, ZN), (a, b, 0, n0), (a, b, n1, ZN))): R.lmap(Wn(quad([p, s, 0], [q, s, 0], [q, t, 0], [p, t, 0], PL, max(1, int((q - p) / .5)), max(1, int((t - s) / .5)))).chart(4, lambda V: V[:, [0, 2]]))
    R.lmap(quad([X0, YS, HT], [X1, YS, HT], [X1, Y0, HT], [X0, Y0, HT], "plaster", 12, 6).chart(5, lambda V: V[:, :2]))
    sl = lambda x, t, d=0.: A(x, YS + (Y1 - YS) * t - d * .483, HT + (ZN - HT) * t - d * .876)                                  # a point of the slope, d under it
    def plate(x0, x1, t0, t1, c): Q = [sl(x0, t1), sl(x1, t1), sl(x1, t0), sl(x0, t0)]; R.lmap(quad(*Q, "plaster", max(1, int((x1 - x0) / .5)), max(1, int((t1 - t0) * 3.3 / .5))).chart(c, lambda V: V[:, [0, 1]]))
    plate(X0, GX0, 0, 1, 6); plate(GX1, X1, 0, 1, 7); plate(GX0, GX1, 0, .07, 8); plate(GX0, GX1, .95, 1, 9)
    # ---- the glass roof and the window under it: old iron, putty, some panes patched
    ir = []; xs = np.linspace(GX0, GX1, 9)
    def rod(a, b, w, d, mat, up=(0, 0, 1)):                                                      # twelve triangles, long pieces are cut for the light
        a, b = A(*a), A(*b); L = mm(b - a); z = (b - a) / L; x = np.cross(up, z); x /= mm(x); y = np.cross(z, x); n = max(2, int(L / .45) + 1); o = [(-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)]; V = np.array([[a + z * L * t + x * p * w / 2 + y * q * d / 2 for p, q in o] for t in np.linspace(0, 1, n)]); return Geo(V, grid_faces(n, 5), np.stack([np.repeat(np.array([[0, w, w + d, 2 * w + d, 2 * w + 2 * d]]), n, 0), np.repeat(np.linspace(0, L, n)[:, None], 5, 1)], -1) / .6, mat, 30).flip()
    for i, x in enumerate(xs): w = .030 if i % 2 == 0 else .018; ir.append(rod(sl(x, .06, .02), sl(x, .96, .02), w, .055, "iron", up=(1, 0, 0))); ir.append(rod([x, Y1 - .02, n0], [x, Y1 - .02, n1], w, .045, "iron", up=(1, 0, 0)))
    for t in (.07, .36, .66, .95): ir.append(rod(sl(GX0, t, .015), sl(GX1, t, .015), .022 if .1 < t < .9 else .05, .045, "iron"))
    for z in (n0 + .01, (n0 + n1) / 2 + .1, n1 - .01): ir.append(rod([GX0, Y1 - .02, z], [GX1, Y1 - .02, z], .020 if n0 + .1 < z < n1 - .1 else .045, .045, "iron"))
    v(merge(ir), "bars"); g_ = quad(sl(GX0, .95, -.012), sl(GX1, .95, -.012), sl(GX1, .07, -.012), sl(GX0, .07, -.012), "glass", 1, 1); g_.UV = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], np.float32); v(g_, "glass_roof"); v(quad([GX0, Y1 + .012, n0], [GX1, Y1 + .012, n0], [GX1, Y1 + .012, n1], [GX0, Y1 + .012, n1], "glass", 1, 1).flip(), "glass_wall")
    v(fine(Wn(rbox(b - a + .16, .035, .24, .006, "paint_w", "x").mv((a + b) / 2, n0 - .012, .10)), .3)); 
    for y in (YS, 11.05): v(fine(rbox(L_, .17, .20, .012, "oak_dark", "x").mv((X0 + X1) / 2, y, HT - .09), .35))
    sk = [(0, .10), (.014, .10), (.020, .09), (.020, 0)]
    for W, ln, cut in ((Ww, W_, []), (Ws, L_, []), (Wn, L_, []), (We, W_, [(Y1 - D1 - .10, Y1 - D0 + .10)])):
        e = [0] + [q for c in cut for q in c] + [ln]; [v(fine(W(sweep(sk[::-1], [[p, 0, 0], [q, 0, 0]], "paint_w", up=(0, 1, 0))), .35)) for p, q in zip(e[::2], e[1::2])]
    # ---- the door: thick wall, a lining, a leaf that opens into the room
    o = A(-1.90 - .10, D0 + .003, .006); c0, c1 = Y1 - D1, Y1 - D0; cs = P.casing(c0, c1, DH, "paint_w"); cs.M[cs.M == "trim_oak"] = "paint_w"; v(fine(We(cs), .4)); v(fine(merge([quad([X1, D0, 0], [-2.05, D0, 0], [-2.05, D0, DH], [X1, D0, DH], "oak_dark", 3, 8), quad([-2.05, D1, 0], [X1, D1, 0], [X1, D1, DH], [-2.05, D1, DH], "oak_dark", 3, 8), quad([X1, D0, DH], [-2.05, D0, DH], [-2.05, D1, DH], [X1, D1, DH], "oak_dark", 3, 5)]), .4)); f = quad([X1, D0, .0012], [-1.90, D0, .0012], [-1.90, D1, .0012], [X1, D1, .0012], "oak_dark", 3, 5); v(f)
    leaf = Wall([-1.90, D0, 0], [0, 1, 0], [1, 0, 0])(P.door_leaf(D1 - D0 - .006, DH - .010, P.two_panel(D1 - D0, DH), handle="right", off=(1.1, .3)).mv(.003, .006, -.10)); v(fine(leaf, .28), "door_st", o); R.alt["door_st"] = 7
    # ---- the easels, in a half circle: his lives
    def put(g, x, y, yaw, n="static", z=0): v(fine(g.rot("z", -yaw).mv(x, y, z), .30), n); return x, y
    put(easel(.62, .775, 0, .80, 1.86, 11, 1), -7.75, 14.20, 152, "easels"); put(easel(.86, 1.075, 1, .66, 2.02, 10, 2), -5.95, 14.62, 176, "easels"); put(easel(.86, 1.075, 2, .66, 2.02, 10, 3), -4.05, 14.10, 212, "easels"); put(easel(.74, .925, 5, .74, 1.92, 10, 4), -7.35, 10.62, 34, "easels")
    put(easel(.50, .625, 3, .95, 1.78, 12, 5), -3.35, 11.05, 292, "easels")
    lean = lambda w, h, c, x, y, yaw, t=9: v(fine(picture(w, h, c).mv(0, h / 2, 0).rot("x", 90 - t).rot("z", 180 - yaw).mv(x, y, .004), .3), "easels")
    lean(1.04, 1.30, 4, -5.35, Y0 + .235, 0); lean(.62, .775, 7, -6.35, Y0 + .16, 4, 10); v(fine(Ws(picture(.62, .775, 7).mv(1.05, 1.95, .004)), .3), "easels")
    for k, (w, h, d) in enumerate(((.9, 1.15, .10), (.8, 1.0, .16), (1.0, .8, .23), (.6, .8, .29))): v(fine(picture(w, h, (3, 6, 7, 3)[k]).rot("y", 180).mv(0, h / 2, 0).rot("x", 82 + k).rot("z", 90).mv(X1 - d - .06, 14.55 + .05 * k, .004), .35), "racks")                                                     # with their faces to the wall
    # studies pinned to the walls, a line with sheets that dry
    def sheet(W, x, y, c, rot, w=.27, curl=.02, seed=0):
        q = rnd(seed); u0, v0 = c % 4 / 4, 1 - (c // 4 + 1) / 2; h = w * 1.25; a, b = np.meshgrid(np.linspace(0, 1, 7), np.linspace(0, 1, 8), indexing="ij"); z = .002 + curl * ((1 - b) ** 2 * (.5 + .5 * np.sin(a * 5 + seed)) + .25 * (np.abs(a - .5) * 2) ** 3); g = Geo(np.stack([(a - .5) * w, (b - 1) * h, z], -1), grid_faces(7, 8), np.stack([u0 + (.02 + .96 * a) / 4, v0 + (.02 + .96 * b) / 2], -1), "studio_art", 80); bk = g.copy().flip().mat("paper"); bk.V[:, 2] -= .0006; v(W(merge([g, bk, lathe([[0, .006], [.004, .005], [.0045, .002], [.002, 0]], 7, "wood_raw").mv(0, -.012, .002)]).rot("z", rot).mv(x, y, 0)), "papers")
    for k, (x, y, c, t, w) in enumerate(((3.0, 1.96, 6, 2, .30), (3.36, 1.90, 3, -4, .26), (3.70, 2.02, 6, 3, .22), (3.12, 1.50, 3, 5, .24), (3.46, 1.46, 6, -2, .30))): sheet(Ws, x, y, c, t, w, .028, k)
    for k, (x, y, c, t, w) in enumerate(((.62, 1.98, 6, -3, .28), (.98, 1.92, 3, 4, .24), (1.02, 1.52, 6, 2, .22), (5.05, 2.05, 6, 3, .30), (5.42, 1.98, 3, -5, .24))): sheet(Ww, x, y, c, t, w, .028, 10 + k)
    ln = catmull([[-8.6, 11.05, 2.72], [-6.6, 11.06, 2.56], [-4.6, 11.05, 2.70]], 14); v(tube(ln, .0016, 4, "wood_raw", caps=False), "papers")
    for k, (t, c) in enumerate(((.18, 6), (.36, 3), (.52, 6), (.70, 7), (.85, 3))): p = ln[int(t * (len(ln) - 1))]; W = Wall([p[0], p[1], p[2]], [-1, 0, 0], [0, 1, 0]); sheet(W, 0, .01, c, r.uniform(-3, 3), .30, .05, 20 + k); v(rbox(.012, .012, .062, .002, "wood_raw").mv(p[0] + .06, p[1], p[2] - .012), "papers")
    # ---- three plaster faces, asleep: at ten, thirty, seventy
    for k, a_ in enumerate((10, 30, 70)): g = mask(a_); g = g.rot("z", (-4, 2, 5)[k]); v(We(g.mv(Y1 - 11.62 + k * .34, 1.88 - .02 * k, .0)), "masks")
    # ---- the table with his things
    tx, ty, tw, tl, th = X1 - .42, 10.38, .62, 1.30, .84; tb = [rbox(tw, tl, .034, .004, "wood_raw", "y").mv(tx, ty, th - .017), rbox(tw - .10, tl - .10, .09, .003, "wood_raw", "y").mv(tx, ty, th - .08), rbox(tw - .06, tl - .06, .022, .003, "wood_raw", "y").mv(tx, ty, .20)] + [rbox(.055, .055, th - .034, .004, "wood_raw").mv(tx + sx * (tw / 2 - .05), ty + sy * (tl / 2 - .05), (th - .034) / 2) for sx in (-1, 1) for sy in (-1, 1)]; v(fine(merge(tb), .22), "table")
    v(quad([tx - tw / 2 + .01, ty - tl / 2 + .01, th + .0008], [tx + tw / 2 - .01, ty - tl / 2 + .01, th + .0008], [tx + tw / 2 - .01, ty + tl / 2 - .01, th + .0008], [tx - tw / 2 + .01, ty + tl / 2 - .01, th + .0008], "splat", 3, 5, uvs=1.1), "splats"); d = lambda g, x, y, z=th, n="things": v(g.mv(tx + x, ty + y, z), n)
    d(jar(1, 7), .14, .48); d(jar(2, 5, .10, .032), .20, .36); d(jar(4, 6, .13, .040), .02, .52); d(palette().rot("z", 25), -.10, .10); d(rag(3, .26).rot("z", 40), .12, -.14); [d(tubep(k).rot("z", r.uniform(0, 360)), -.20 + .07 * (k % 5) + r.uniform(-.02, .02), -.32 - .10 * (k // 5) + r.uniform(-.02, .02)) for k in range(12)]
    d(lathe([[0, 0], [.075, 0], [.085, .01], [.085, .13], [.080, .14], [.078, .13], [.078, .015], [0, .012]], 24, "pnt_w"), .10, -.50)
    for k in range(5): d(rbox(.30 - .02 * k, .22, .030 + .006 * (k % 2), .003, ("lacquer", "pnt_r", "canvas_c", "pnt_b", "lacquer")[k], "x").rot("z", 7 * np.sin(k * 3.)), .02, -.28, .211 + .020 + .036 * k)
    # rolled canvases in a crate
    cx, cy = -8.85, 10.05; v(fine(merge([rbox(.40, .012, .42, .002, "wood_raw", "x").mv(cx, cy + s * .19, .22) for s in (-1, 1)] + [rbox(.012, .37, .42, .002, "wood_raw", "y").mv(cx + s * .19, cy, .22) for s in (-1, 1)] + [rbox(.38, .37, .012, .002, "wood_raw").mv(cx, cy, .02)]), .25), "table")
    for k in range(9): a_, L = r.uniform(0, 6.28), r.uniform(.8, 1.35); g = lathe([[.024, 0], [.028, 0], [.028, L], [.022, L], [.022, L - .05], [0, L - .05]], 11, "canvas_c").rot("x", r.uniform(3, 9)).rot("z", np.degrees(a_)); v(g.mv(cx + .10 * np.cos(k * 2.4), cy + .10 * np.sin(k * 2.4), .03), "table")
    # ---- where they had to sit: a low platform, a chair, a cloth behind it
    px, py = -4.05, 10.38; v(fine(box(px - .72, px + .72, py - .62, py + .62, 0, .17, "oak_dark", .006, "x"), .3), "podium"); v(fine(chair().rot("z", 24).mv(px - .02, py - .02, .17), .2), "podium"); cu = X.curtain(1.72, 2.30, 8, .050, 5, "velvet"); v(fine(Ws(cu.mv(X1 - px - .86, .20, .02)), .3), "podium"); v(tube([[px - .98, Y0 + .10, 2.52], [px + .98, Y0 + .10, 2.52]], .013, 9, "oak_dark"), "podium")
    # ---- the wooden man on a high stool beside the mirror
    sx, sy = -8.80, 14.02; st = [rbox(.30, .30, .030, .010, "wood_raw").mv(sx, sy, .785)] + [bar([sx + a * .16, sy + b * .16, 0], [sx + a * .11, sy + b * .11, .775], .030, .030) for a in (-1, 1) for b in (-1, 1)] + [bar([sx - .14, sy + b * .14, .30], [sx + .14, sy + b * .14, .30], .020, .020) for b in (-1, 1)] + [bar([sx + a * .135, sy - .13, .42], [sx + a * .135, sy + .13, .42], .020, .020) for a in (-1, 1)]; v(fine(merge(st), .22), "table")
    for k in range(4): v(lay(k).rot("z", -84).mv(sx, sy, .80), f"lay_{k}"); R.alt[f"lay_{k}"] = k
    # ---- the big mirror
    v(fine(Ww(frame_s(MW, MH).mv(MY - Y0, 0, MD - .0255)), .4), "mirror_frame"); nb = 6; bw = (MW + .04) / nb
    v(merge([Ww(quad([MY - Y0 - MW / 2 - .02 + i * bw + .002, MZ - MH / 2 - .02, MD - .012 - .002 * (i % 3)], [MY - Y0 - MW / 2 - .02 + (i + 1) * bw - .002, MZ - MH / 2 - .02, MD - .012 - .002 * (i % 3)], [MY - Y0 - MW / 2 - .02 + (i + 1) * bw - .002, MZ + MH / 2 + .02, MD - .012 - .002 * (i % 3)], [MY - Y0 - MW / 2 - .02 + i * bw + .002, MZ + MH / 2 + .02, MD - .012 - .002 * (i % 3)], "wood_raw", 2, 9, off=(i * .37, i * .13))) for i in range(nb)] + [Ww(quad([MY - Y0 - MW / 2 - .03, MZ - MH / 2 - .03, MD - .018], [MY - Y0 + MW / 2 + .03, MZ - MH / 2 - .03, MD - .018], [MY - Y0 + MW / 2 + .03, MZ + MH / 2 + .03, MD - .018], [MY - Y0 - MW / 2 - .03, MZ + MH / 2 + .03, MD - .018], "black"))]), "mirror_back")
    # ---- lamp, paint on the floor
    lx, ly, lz = -8.30, 10.30, 1.98; g, lb, ld = worklamp(lx, ly, lz, -7.0, 12.1, .9); v(g, "lamp")
    for k, (x, y, s, t) in enumerate(((-7.6, 13.9, 1.5, 10), (-5.9, 14.1, 1.7, 130), (-4.2, 13.6, 1.6, 230), (-7.2, 11.1, 1.4, 300), (-3.7, 11.2, 1.1, 70), (-5.9, 12.2, 1.9, 200))): c, q = np.cos(np.radians(t)), np.sin(np.radians(t)); Q = [[x + (a_ * c - b_ * q) * s / 2, y + (a_ * q + b_ * c) * s / 2, .0016 + .0003 * k] for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; g = quad(*Q, "splat", 4, 4); uv = np.array([[i, j] for i in np.linspace(0, 1, 5) for j in np.linspace(0, 1, 5)]); g.UV = (uv if len(g.UV) == 25 else g.UV / s); v(g, "splats")
    # ---- light
    R.light("point", list(lb), 30, 0, r=.032); R.light("area", [-1.93, 12.6, 1.35], 15, 1, dir=[-1, 0, -.12], size=(.95, 1.9)); sc = sl((GX0 + GX1) / 2, .5, -.06); R.light("area", list(sc), 85, 3, dir=[0, -.483, -.876], size=(GX1 - GX0, 2.9)); R.light("area", [(GX0 + GX1) / 2, Y1 + .05, (n0 + n1) / 2], 30, 3, dir=[0, -1, -.05], size=(GX1 - GX0, n1 - n0), extra=1)
    R.light("sun", [0, 30, 40], 2.6, 4, dir=[-.36, -.66, -.66], angle=.012); R.light("sun", [0, 30, 40], 7.0, 5, dir=[.30, -.55, -.78], angle=.03); R.light("area", list(sc), 60, 5, dir=[0, -.483, -.876], size=(GX1 - GX0, 2.9), extra=1)
    # the sky must come in only through the glass
    z = 6.0; R.block += [quad([X0 - .02, Y0 - 1, HT + .02], [X1 + 3, Y0 - 1, HT + .02], [X1 + 3, YS, HT + .02], [X0 - .02, YS, HT + .02], "limestone"), quad([X0 - 3, Y0 - .02, -1], [X1 + 3, Y0 - .02, -1], [X1 + 3, Y0 - .02, z], [X0 - 3, Y0 - .02, z], "limestone"), quad([X0 - .02, Y0 - 1, -1], [X0 - .02, Y1 + 2, -1], [X0 - .02, Y1 + 2, z], [X0 - .02, Y0 - 1, z], "limestone"), quad([X1 + .02, Y0 - 1, DH + .02], [X1 + .02, Y1 + 2, DH + .02], [X1 + .02, Y1 + 2, z], [X1 + .02, Y0 - 1, z], "limestone")]
    b_ = lambda x0, y0, x1, y1, z1=3.5, **k: dict(b=[x0, y0, x1, y1], z=[0, z1], **k)
    R.meta.update(col=[b_(X0 - .4, Y0 - .3, X0 + .02, Y1 + .3), b_(X0 - .3, Y0 - .4, X1 + .3, Y0 + .02), b_(X0 - .3, Y1 - .02, X1 + .3, Y1 + .4), b_(X1 - .02, Y0 - .3, -1.9, D0), b_(X1 - .02, D1, -1.9, Y1 + .3), b_(-2.05, D0, -1.95, D1, 2.2, id="door_st"), b_(X0, MY - 1.0, X0 + .30, MY + 1.0, 3, id="mirror"),
                       dict(c=[-7.75, 14.25, .42], z=[0, 2]), dict(c=[-5.95, 14.75, .48], z=[0, 2]), dict(c=[-4.0, 14.25, .48], z=[0, 2]), dict(c=[-7.42, 10.52, .44], z=[0, 2]), dict(c=[-3.25, 11.05, .34], z=[0, 2]), b_(tx - tw / 2, ty - tl / 2, X1, ty + tl / 2, .9), b_(px - .72, py - .62, px + .72, py + .62, .5), dict(c=[sx, sy, .22], z=[0, 1.1]), dict(c=[lx, ly, .20], z=[0, 2.1]), b_(-9.1, 9.8, -8.6, 10.3, 1.4), b_(-6.75, Y0, -4.75, Y0 + .30, 1.3), b_(X1 - .45, 13.95, X1, 15.3, 1.2)],
                  floor=[dict(b=[X0, Y0, X1, Y1], z=0, m="wood"), dict(b=[X1, D0, -1.9, D1], z=0, m="wood")], pt=dict(door=[-2.0, 12.6, 1.1, 270], enter=[-3.1, 12.6, 0, 270], mirror=[X0 + MD, MY, MZ, 90], stand=[-7.45, 12.6, 0, 270], sheet=[X0 + .3, MY, 2.0, 270], chair=[px, py, .64, 24], lamp=[lx, ly, lz, 0], easel_10=[-7.75, 14.05, 1.2, 0], easel_30=[-5.95, 14.45, 1.25, 0], easel_70=[-4.12, 13.95, 1.25, 0], easel_now=[-7.27, 10.75, 1.25, 0], masks=[X1 - .05, 11.3, 1.86, 90], lay=[sx, sy, .95, 90]),
                  mirror=dict(c=[X0 + MD, MY, MZ], w=MW, h=MH, n=[1, 0, 0]), eye=[-6.2, 12.6, 1.5], box=[X0, Y0, 0, X1, Y1, 3.5], levels=[1, 0, 0, 1, .5, 0], colors=[[1, .64, .34], [1, .58, .28], None, [.50, .66, .98], [.58, .74, 1], [.76, .86, 1]])
    return R


if __name__ == "__main__":
    import dressing as DM
    H.main(lambda n: DM.studio(make(n)))
