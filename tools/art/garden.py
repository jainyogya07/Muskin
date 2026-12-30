"""Things that stand outside round the house: tools, pots, firewood, a well, a kennel nobody barks in, stones of the front garden. Metres, z up, origin on the ground, front -y"""
import os
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from kit import *
import nature as N, playground as PG, smalls as SM, story as ST
from playground import tb, bx, aim, bar, bolt, plank, lump, chain, off, RN, A
from story import surf, smin, ball, cone, pipe
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)


def _wheel(R=.19, w=.045):
    a = np.linspace(0, 2 * np.pi, 25); g = [lathe([[R - .006, -w / 2], [R, -w / 2 + .004], [R, w / 2 - .004], [R - .006, w / 2], [R - .012, w / 2 - .004], [R - .012, -w / 2 + .004], [R - .006, -w / 2]], 28, "iron").rot("y", 90), lathe([[0, -.05], [.024, -.05], [.028, -.03], [.028, .03], [.024, .05], [0, .05]], 12, "iron").rot("y", 90)]
    return merge(g + [bar([0, .02 * np.cos(t), .02 * np.sin(t)], [0, (R - .010) * np.cos(t), (R - .010) * np.sin(t)], .022, .006, "iron") for t in np.arange(8) * np.pi / 4])


def wheelbarrow(leaves=True):
    """old barrow, wheel towards -y, 1.35 m, tray of galvanised sheet"""
    w0, w1 = .24, .33; z0, z1 = .30, .56; P = lambda x, y, z: A(x, y, z); y0, y1, Y0, Y1 = -.26, .30, -.50, .44; c = [P(-w0, y0, z0), P(w0, y0, z0), P(w0, y1, z0), P(-w0, y1, z0)]; C = [P(-w1, Y0, z1), P(w1, Y0, z1), P(w1, Y1, z1 - .03), P(-w1, Y1, z1 - .03)]; g = []
    def sheet_(a, b, c_, d, n=4): q = quad(a, b, c_, d, "tin", n, 3); return [q, q.copy().flip().mv(0, 0, -.004)]
    g += sheet_(c[0], c[1], c[2], c[3])
    for i in range(4): j = (i + 1) % 4; g += sheet_(c[j], c[i], C[i], C[j])
    g.append(tb(catmull(C + [C[0]], 1) if False else np.array(C + [C[0]]), .009, "iron", 7)); R = .19
    for s in (-1, 1): g += [bar([s * .10, -.62, R + .02], [s * .23, .30, .285], .048, .034, "wood_raw"), bar([s * .23, .30, .285], [s * .29, .86, .50], .048, .034, "wood_raw"), tb([[s * .285, .82, .485], [s * .300, .98, .545]], .019, "wood_raw", 10), bar([s * .22, .26, .29], [s * .27, .34, .0], .034, .012, "iron"), bar([s * .27, .20, .015], [s * .27, .46, .015], .030, .010, "iron"), bar([s * .19, -.10, .275], [s * .26, .30, .12], .022, .008, "iron")]
    g += [_wheel(R).mv(0, -.62, R), tb([[-.10, -.62, R + .02], [.10, -.62, R + .02]], .011, "iron", 8), bar([-.26, .34, .10], [.26, .34, .10], .025, .010, "iron")]
    if leaves: r = RN(5); x, y = np.meshgrid(np.linspace(-.26, .26, 9), np.linspace(-.38, .36, 11), indexing="ij"); z = .47 + .09 * (1 - (x / .30) ** 2) * (1 - ((y + .02) / .42) ** 2) + .012 * N.fbm2(x * 9, y * 9, 4, 1., 2); g.append(Geo(np.stack([x, y, z], -1), grid_faces(9, 11), np.stack([x, y], -1) / 1.4, "litter", 180)); q = g[-1].V[g[-1].F]; g[-1] = g[-1] if np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 2].sum() > 0 else g[-1].flip()
    return merge(g)


def watering_can():
    b = lathe([[0, 0], [.095, 0], [.098, .006], [.098, .19], [.092, .196], [.092, .19], [0, .186]], 26, "tin"); g = [b, tube([[.099 * np.cos(t), .099 * np.sin(t), .03] for t in np.linspace(0, 2 * np.pi, 25)], .004, 5, "tin", caps=False)]
    g += [tb([[0, -.09, .05], [0, -.20, .13], [0, -.31, .25]], .013, "tin", 9), aim(lathe([[.012, 0], [.036, .035], [.040, .040], [0, .046]], 16, "tin"), [0, -.31, .25], [0, -.75, .55]), tb(catmull([[0, .096, .05], [0, .17, .08], [0, .17, .17], [0, .10, .20], [0, .0, .285], [0, -.085, .19]], 5), .007, "tin", 7), bar([0, -.095, .16], [0, -.225, .165], .010, .004, "tin")]; return merge(g)


def tool(k="spade", L=1.02):
    """garden tools, blade down at the origin, handle up along +z"""
    g = [tb([[0, 0, .24], [0, .004, L * .6], [0, 0, L]], .0165, "wood_raw", 10)]
    if k == "spade": u, w = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(0, 1, 7), indexing="ij"); V = np.stack([u * .092 * (1 - .10 * (1 - w)), .012 - .030 * (1 - u * u) * (.4 + .6 * w), .015 * np.abs(u) ** 2 + w * .27], -1); q = Geo(V, grid_faces(7, 7), V[..., [0, 2]] / .6, "iron", 60); g += [q, q.copy().flip().mv(0, .0025, 0), tb([[0, -.012, .20], [0, -.004, .30], [0, 0, .42]], .019, "iron", 9), tb([[-.055, 0, L + .07], [.055, 0, L + .07]], .014, "wood_raw", 9)] + [tb([[s * .004, 0, L - .01], [s * .050, 0, L + .065]], .007, "iron", 6) for s in (-1, 1)]
    elif k == "fork": g += [tb(catmull([[x, 0, .0], [x, -.018, .12], [x * .95, -.012, .22], [x * .45, 0, .275]], 4), .0062, "iron", 6) for x in (-.075, -.025, .025, .075)] + [tb([[-.05, -.004, .262], [.05, -.004, .262]], .009, "iron", 7), tb([[0, 0, .25], [0, 0, .40]], .019, "iron", 9), tb([[-.055, 0, L + .07], [.055, 0, L + .07]], .014, "wood_raw", 9)] + [tb([[s * .004, 0, L - .01], [s * .050, 0, L + .065]], .007, "iron", 6) for s in (-1, 1)]
    elif k == "rake": g = [tb([[0, 0, .02], [0, .005, .8], [0, 0, 1.50]], .0145, "wood_raw", 10), bar([-.19, 0, .02], [.19, 0, .02], .022, .012, "iron")] + [tb([[x, 0, .02], [x, -.035, .012], [x, -.070, -.018]], .0045, "iron", 5) for x in np.linspace(-.18, .18, 11)]
    elif k == "axe": pass
    return merge(g)


def pot(r=.12, m="clay", soil=True):
    h = r * 1.75; g = [lathe([[0, .004], [r * .62, .0], [r * .66, .005], [r * .94, h * .76], [r * 1.06, h * .77], [r * 1.09, h * .80], [r * 1.09, h * .99], [r * 1.06, h], [r * .95, h], [r * .92, h * .94], [r * .88, h * .82]], 24, m)]
    if soil: g.append(lathe([[0, h * .87], [r * .5, h * .885], [r * .91, h * .84]], 18, "mud")); g[-1] = g[-1] if (np.cross(g[-1].V[g[-1].F][:, 1] - g[-1].V[g[-1].F][:, 0], g[-1].V[g[-1].F][:, 2] - g[-1].V[g[-1].F][:, 0])[:, 2].sum() > 0) else g[-1].flip()
    return merge(g)


def pots(seed=0):
    """stack that has fallen over, one still holds a dead plant"""
    r = RN(seed); g = [pot(.13).mv(0, 0, 0), pot(.105, soil=False).rot("x", 84).rot("z", 40).mv(.30, -.10, .115), pot(.16).mv(-.36, .06, 0), pot(.09, soil=False).rot("x", 180).mv(-.08, -.32, .158)]; s = [pot(.11, soil=False).mv(.02, .34, .07 * i) for i in range(5)]; s = merge(s).rot("x", -3); g.append(s); sh = pot(.13, soil=False); c = sh.V[sh.F].mean(1); g.append(sh.copy().keep((c[:, 0] > .02) & (c[:, 2] < .16 + .04 * np.sin(c[:, 1] * 60))).rot("y", 70).mv(.22, -.42, .02))
    import flora as FL; g.append(FL.weeds(np.array([[-.36, .06, .24], [0, 0, .20]]), FL.DRY, seed + 2, (.4, .55), 3, 1, .12, .3)); return merge(g)


def ladder(h=3.2, w=.42, lean=0., broken=(6,)):
    g = [bar([s * w / 2, 0, 0], [s * w / 2 * .82, 0, h], .062, .030, "wood_raw") for s in (-1, 1)]; n = int(h / .30)
    for i in range(1, n):
        z = i * h / n; k = 1 - .18 * z / h
        if i in broken: g.append(tb([[-w / 2 * k, 0, z], [-.02, .01, z - .07]], .015, "wood_raw", 8)); continue
        g.append(tb([[-w / 2 * k - .02, 0, z], [w / 2 * k + .02, 0, z]], .0155, "wood_raw", 8))
    return merge(g).rot("x", -lean)


def _end(c, d, r, seed):
    """sawn end of a log"""
    d = unit(d); u = unit(np.cross(d, [0.01, 0.02, 1.])); w = np.cross(d, u); a = np.linspace(0, 2 * np.pi, 12)[:-1]; e = 1 + .06 * np.sin(a * 3 + seed); V = np.r_[[np.array(c) + (u * np.cos(t) + w * np.sin(t)) * r * k for t, k in zip(a, e)], [np.array(c) + d * .004]]; g = Geo(V, [[i, (i + 1) % 11, 11] for i in range(11)], np.r_[np.stack([np.cos(a), np.sin(a)], 1) * .38 + .5, [[.5, .5]]], "stumptop", 30); q = V[g.F[0]]; return g if np.cross(q[1] - q[0], q[2] - q[0]) @ d > 0 else g.flip()


def firewood(L=2.2, h=1.15, seed=0, roof=True):
    """stacked logs between four posts, a sheet of tin on top. Ends look to -y"""
    r = RN(seed); g = []; y = 0; z = .10; row = 0; D = .42
    while z < h:
        x = -L / 2 + .10 + (row % 2) * .06; dz = .150
        while x < L / 2 - .10:
            q = r.uniform(.055, .082); k = r.uniform(-.03, .03, 2); top = z + q < h + .06 * np.sin(x * 3)
            if top:
                p0, p1 = [x, -D / 2 + k[0], z + r.normal(0, .008)], [x + r.normal(0, .012), D / 2 + k[1], z + r.normal(0, .008)]; g.append(tube([p0, p1], q, 9, "bark", uvs=.5, caps=False)); g.append(_end(p0, [0, -1, 0], q, x * 9)); g.append(_end(p1, [0, 1, 0], q, x * 7)) if row % 3 == 0 else None
            x += q * 2 + .012
        z += dz * .92; row += 1
    g += [bar([s * (L / 2 + .02), e * .20, -.1], [s * (L / 2 + .02), e * .20, h + (.34 if e < 0 else .20)], .07, .07, "wood_raw") for s in (-1, 1) for e in (-1, 1)] + [bar([-L / 2, e * .18, .04], [L / 2, e * .18, .04], .07, .05, "wood_raw") for e in (-1, 1)]
    if roof: n = 65; x = np.linspace(-L / 2 - .22, L / 2 + .22, n); zz = .010 * np.sin(np.arange(n) * np.pi / 2); y = np.linspace(-.50, .46, 5); V = np.stack([np.c_[x, np.full(n, q), h + .345 - .145 * (q + .5) + zz + .012 * np.sin(x * 2.1 + i)] for i, q in enumerate(y)], 1); q = Geo(V, grid_faces(n, 5), np.stack([V[..., 0], V[..., 1]], -1), "tin", 70); w = q.V[q.F]; q = q if np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0])[:, 2].sum() > 0 else q.flip(); g += [q, q.copy().flip().mv(0, 0, -.003), lump(.10, .06, 3, "mrock" if False else "cslab").mv(-.5, -.05, h + .29), lump(.12, .07, 5, "cslab").mv(.62, .05, h + .27)]
    return merge(g)


def drum(m="metal_red", seed=0):
    h, r = .87, .29; p = [[0, .012], [r - .02, .012], [r - .015, 0], [r, .004], [r, .28], [r + .010, .29], [r + .010, .305], [r, .315], [r, .565], [r + .010, .575], [r + .010, .59], [r, .60], [r, h - .004], [r - .015, h], [r - .02, h - .014], [0, h - .014]]; g = lathe(p, 32, m); g = PG.lump and g; return merge([g, lathe([[0, 0], [.030, 0], [.030, .016], [0, .018]], 12, "iron").mv(.17, .06, h - .014)])


def tin_bath():
    u = np.linspace(0, 2 * np.pi, 37); pr = [(.0, .0), (.62, .0), (.70, .03), (.90, .36), (.95, .385), (.97, .38), (.955, .37), (.88, .345), (.69, .04), (.60, .012), (.0, .012)]; V = np.array([[[.56 * k * np.cos(t) * (1 + .05 * np.cos(t)), .33 * k * np.sin(t), z + .05 * (z > .3) * np.cos(t)] for k, z in pr] for t in u]); g = Geo(V, grid_faces(37, len(pr)), np.stack([np.repeat(u[:, None] * .45, len(pr), 1), np.repeat(np.cumsum([0, .3, .05, .35, .04, .02, .02, .04, .33, .06, .3])[None], 37, 0)], -1), "tin", 60); q = g.V[g.F]; f = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); g = g if f[np.argmin(q.mean(1)[:, 2])][2] < 0 else g.flip()
    return merge([g] + [tb(catmull([[s * .545, -.09, .33], [s * .62, -.06, .33], [s * .62, .06, .33], [s * .545, .09, .33]], 4), .007, "iron", 6) for s in (-1, 1)])


def well(R=.78, h=.86):
    """stone well with a little roof, winch, rope and bucket; black water 3 m down"""
    r = RN(8); g = []; n = 14
    for k in range(4):
        for i in range(n): a = (i + .5 * (k % 2)) * 2 * np.pi / n; s = rbox(.24, 2 * np.pi * (R + .06) / n - .018, h / 4 - .014 + r.normal(0, .006), .022, "cstone", "y"); s.UV = s.UV + r.random(2); g.append(off(s).rot("y", r.normal(0, 1.5)).rot("z", np.degrees(a) + r.normal(0, 1.5)).mv((R + .02 + r.normal(0, .010)) * np.cos(a), (R + .02 + r.normal(0, .010)) * np.sin(a), h * (k + .5) / 4))
    for i in range(12): a = (i + .3) * np.pi / 6; s = rbox(.34, 2 * np.pi * (R + .02) / 12 - .010, .085, .02, "cslab", "y"); s.UV = s.UV + r.random(2); g.append(off(s).rot("z", np.degrees(a)).mv((R + .02) * np.cos(a), (R + .02) * np.sin(a), h + .040 + r.normal(0, .004)))
    a = np.linspace(0, 2 * np.pi, 29); V = np.array([[[(R - .10) * np.cos(t), (R - .10) * np.sin(t), z] for z in (h, .3, -.6, -1.6, -2.8)] for t in a]); q = Geo(V, grid_faces(29, 5), np.stack([np.repeat(a[:, None] * R, 5, 1), V[..., 2]], -1) / TILE["crypt"], "crypt", 60); w = q.V[q.F]; f = np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0]); q = q if (f[:, :2] * w.mean(1)[:, :2]).sum() < 0 else q.flip(); g += [q, lathe([[0, -2.75], [R, -2.75]], 28, "black")]
    H_ = 2.02
    for s in (-1, 1): g += [bar([s * (R + .02), 0, h - .1], [s * (R + .02), 0, H_], .11, .11, "wood_raw"), bar([s * (R + .02), -.46, H_ - .06], [s * (R + .02), 0, H_ + .30], .07, .06, "wood_raw"), bar([s * (R + .02), .46, H_ - .06], [s * (R + .02), 0, H_ + .30], .07, .06, "wood_raw"), bar([s * (R + .02), -.42, H_ - .03], [s * (R + .02), .42, H_ - .03], .06, .05, "wood_raw")]
    for sd in (-1, 1):
        x = -R - .20; i = 0
        while x < R + .18: w = r.uniform(.12, .17); ok = r.random() > .10; g += [plank([x + w / 2, sd * .02, H_ + .335], [x + w / 2 + r.normal(0, .004), sd * (.60 + r.normal(0, .015)), H_ - .155], w - .008, .018, "wood_raw", nrm=(0, sd * .7, .7))] if ok else []; x += w
    g += [tb([[-R - .10, 0, 1.52], [R + .22, 0, 1.52]], .016, "iron", 8), tb([[-R + .12, 0, 1.52], [R - .12, 0, 1.52]], .068, "wood_raw", 14), tb(catmull([[R + .22, 0, 1.52], [R + .24, .02, 1.52], [R + .245, .20, 1.62], [R + .27, .21, 1.62], [R + .42, .21, 1.62]], 4), .012, "iron", 7)]
    g += [tube([[-.30 + .024 * k / 12, .075 * np.sin(k * np.pi / 6), 1.52 + .075 * np.cos(k * np.pi / 6)] for k in range(12 * 10)], .010, 5, "rope", caps=False), tb([[-.05, .076, 1.52], [-.04, .06, 1.22]], .010, "rope", 6, False)]; b = lathe([[0, .0], [.105, 0], [.112, .006], [.140, .25], [.146, .255], [.146, .262], [.136, .262], [.108, .012], [0, .010]], 22, "tin"); hn = tb([[.138 * np.cos(t), 0, .25 + .19 * np.sin(t)] for t in np.linspace(0, np.pi, 13)], .005, "iron", 5); g.append(merge([b, hn]).rot("y", 9).mv(-.02, .05, .80)); return merge(g)


def kennel(chain_=True):
    """a dog house, the chain lies in the grass, the collar is closed and empty"""
    W, D, H = .44, .50, .62; g = [bx(2 * W, 2 * D, .05, "wood_raw", .004, "x").mv(0, 0, .06)]; r = RN(2); top = lambda x: H + (W - abs(x)) * .62
    for i in range(8):
        x = -W + (i + .5) * W / 4; w = W / 4 - .005; hole = abs(x) < .23
        g.append(plank([x, -D, .05 if not hole else .50 - .10 * (x / .23) ** 2], [x, -D, top(x)], w, .018, "pw_g", nrm=(0, -1, 0))); g.append(plank([x, D, .05], [x, D, top(x)], w, .018, "pw_g", nrm=(0, 1, 0)))
    for s in (-1, 1):
        for i in range(5): z = .05 + (H - .05) * (i + .5) / 5; g.append(plank([s * W, -D, z], [s * W, D, z], (H - .05) / 5 - .005, .018, "pw_g", nrm=(s, 0, 0)))
        for i in range(5): k0, k1 = i / 5, (i + 1) / 5; x0, x1 = s * (W + .10) * (1 - k0), s * (W + .10) * (1 - k1); z0, z1 = [H - .02 + (W + .10 - abs(x)) * .62 for x in (x0, x1)]; g.append(plank([(x0 + x1) / 2, -D - .09, (z0 + z1) / 2 + .022], [(x0 + x1) / 2, D + .09, (z0 + z1) / 2 + .022], np.hypot(x1 - x0, z1 - z0) + .012, .016, "wood_raw", nrm=(s * .53, 0, .85)))
    g += [bar([s * W, e * D, .0], [s * W, e * D, H], .045, .045, "wood_raw") for s in (-1, 1) for e in (-1, 1)] + [bx(2 * W - .06, 2 * D - .06, .012, "litter", .002).mv(0, 0, .092), bolt([.30, -D - .012, .40], [0, -1, 0], .014, .02)]
    if chain_:
        p = catmull([[.30, -D - .03, .39], [.36, -D - .10, .10], [.48, -D - .32, .012], [.30, -D - .62, .012], [-.05, -D - .72, .012], [-.12, -D - 1.02, .012], [.18, -D - 1.22, .012]], 14); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.arange(.0, d[-1], .034); q = np.stack([np.interp(t, d, p[:, k]) for k in range(3)], 1)
        for i in range(len(q) - 1): e = unit(q[i + 1] - q[i]); n = unit(np.cross(e, [0, 0, 1.])) if i % 2 else A(0, 0, 1); a = np.linspace(0, 2 * np.pi, 9); c = (q[i] + q[i + 1]) / 2; g.append(tube([c + e * .023 * np.cos(b) + n * .010 * np.sin(b) for b in a], .0032, 4, "iron", caps=False))
        a = np.linspace(0, 2 * np.pi, 25); c = A(.26, -D - 1.30, .016); V = np.array([[[c[0] + (.075 + .004 * o) * np.cos(b), c[1] + (.070 + .004 * o) * np.sin(b), z] for o, z in ((1, 0), (1, .026), (0, .026), (0, 0), (1, 0))] for b in a]); k = Geo(V, grid_faces(25, 5), np.stack([np.repeat(a[:, None] * .1, 5, 1), np.repeat([[0, .03, .04, .07, .08]], 25, 0)], -1), "leather", 40); w = k.V[k.F]; f = np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0]); o_ = w.mean(1)[:, :2] - c[:2]; out = np.hypot(*o_.T) > .078; k = k if (f[out][:, :2] * o_[out]).sum() > 0 else k.flip(); g += [k, bx(.022, .010, .030, "tin", .002).mv(c[0] + .08, c[1], .030)]
    g.append(lathe([[0, 0], [.10, 0], [.115, .004], [.092, .060], [.086, .062], [.078, .020], [0, .016]], 22, "tin").rot("x", 4).mv(-.42, -D - .42, .008)); return merge(g)


# ---- stones of the front garden --------------------------------------------------------------------------------------------------------------------------
def urn(h=.86, m="stonecut", seed=0, plant=True):
    k = h / .86; p = [[0, 0], [.20, 0], [.20, .07], [.17, .08], [.165, .11], [.10, .15], [.075, .20], [.085, .225], [.075, .25], [.11, .29], [.20, .36], [.262, .47], [.285, .56], [.270, .62], [.245, .655], [.26, .675], [.325, .70], [.345, .722], [.340, .745], [.30, .75], [.24, .735], [.22, .69]]; g = [lathe([[a * k, b * k] for a, b in p], 32, m), bx(.42 * k, .42 * k, .09, m, .01).mv(0, 0, -.02)]
    for i in range(16): t = i * np.pi / 8; g.append(tb(catmull([[(q + .006) * k * np.cos(t), (q + .006) * k * np.sin(t), z * k] for q, z in ((.13, .30), (.215, .37), (.270, .47), (.288, .55))], 3), .013 * k, m, 6))
    for s in (-1, 1): g.append(tb(catmull([[s * q * k, 0, z * k] for q, z in ((.262, .60), (.355, .60), (.390, .54), (.355, .48), (.275, .47))], 4), .018 * k, m, 8))
    g.append(lathe([[0, .70 * k], [.225 * k, .685 * k]], 20, "mud")); q = g[-1]; w = q.V[q.F]; g[-1] = q if np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0])[:, 2].sum() > 0 else q.flip()
    if plant: import flora as FL; r = RN(seed); P = np.c_[r.normal(0, .08 * k, (9, 2)), np.full(9, .68 * k)]; g.append(FL.weeds(P, FL.DRY + FL.MIXED, seed, (.45, .8), 3, 2, .22, .25))
    return merge(g)


def sundial(h=1.02):
    """the shadow would always fall on a quarter past two"""
    g = [bx(.46, .46, .09, "stonecut", .014).mv(0, 0, .035), bx(.36, .36, .07, "stonecut", .014).mv(0, 0, .11), lathe([[.15, .14], [.155, .17], [.12, .20], [.105, .25], [.125, .40], [.130, .52], [.10, .70], [.085, .78], [.11, .82], [.15, .85], [.16, .88]], 28, "stonecut"), rbox(.44, .44, .07, .016, "stonecut").mv(0, 0, .915), lathe([[0, .950], [.165, .950], [.170, .954], [.170, .960], [.164, .963], [0, .963]], 36, "brass")]; r = .125
    for i in range(24): t = i * np.pi / 12; g.append(bar([r * np.cos(t), r * np.sin(t), .9636], [(r + (.026 if i % 6 == 0 else .014)) * np.cos(t), (r + (.026 if i % 6 == 0 else .014)) * np.sin(t), .9636], .0032, .0012, "iron"))
    V = np.array([[0, -.10, .964], [0, .055, .964], [0, .055, .085 + .964], [0, .035, .090 + .964]]); g += [Geo(np.r_[V + [.0022, 0, 0], V - [.0022, 0, 0]], [[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 3, 7], [0, 7, 4], [3, 2, 6], [3, 6, 7], [1, 5, 6], [1, 6, 2]], np.r_[V[:, 1:], V[:, 1:]] / .5, "brass", 20)]; return merge(g)


def stone_bench(L=1.42):
    g = [off(rbox(L, .46, .085, .022, "stonecut", "x")).mv(0, 0, .43)]
    for s in (-1, 1): p = [(-.17, 0), (.17, 0), (.17, .05), (.11, .09), (.075, .16), (.080, .24), (.12, .32), (.17, .36), (.17, .39), (-.17, .39), (-.17, .36), (-.12, .32), (-.080, .24), (-.075, .16), (-.11, .09), (-.17, .05)]; q = np.array(p); x0, x1 = s * L * .33 - .055, s * L * .33 + .055; n = len(q); V = np.r_[np.c_[np.full(n, x0), q], np.c_[np.full(n, x1), q]]; F = [[i, (i + 1) % n, n + (i + 1) % n] for i in range(n)] + [[i, n + (i + 1) % n, n + i] for i in range(n)]; per = np.r_[0, np.cumsum(np.hypot(*np.diff(np.r_[q, q[:1]], axis=0).T))]; k = Geo(V, F, np.r_[np.c_[per[:-1], np.zeros(n)], np.c_[per[:-1], np.full(n, .11)]] / 1.6, "stonecut", 40); w = k.V[k.F]; f = np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0]); k = k if (f[:, 1:] * (w.mean(1)[:, 1:] - [0, .2])).sum() > 0 else k.flip(); from scipy.spatial import Delaunay; g.append(k); g += [_plate(q, x, "stonecut", sd) for x, sd in ((x0, -1), (x1, 1))]
    return merge(g)


def _plate(q, x, m, sd):
    """flat side of a cut stone: polygon (y, z) in the plane x"""
    import bpy                                                                              # brings mathutils
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    t = tessellate_polygon([[Vector((a, b, 0)) for a, b in q]]); g = Geo(np.c_[np.full(len(q), x), q], [list(k) for k in t], q / 1.6 + x, m, 20); w = g.V[g.F]; return g if np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0])[:, 0].sum() * sd > 0 else g.flip()


def bird_bath():
    g = [bx(.40, .40, .08, "stonecut", .014).mv(0, 0, .03), lathe([[.17, .07], [.175, .10], [.13, .14], [.09, .20], [.075, .40], [.080, .56], [.12, .64], [.20, .69], [.33, .735], [.375, .775], [.380, .800], [.355, .805], [.31, .775], [.20, .745], [0, .735]], 34, "stonecut"), lathe([[0, .772], [.30, .772]], 28, "water_d")]; q = g[-1]; w = q.V[q.F]; g[-1] = q if np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0])[:, 2].sum() > 0 else q.flip(); return merge(g)


def lantern_post(h=2.75, m="lamp4"):
    """cast iron garden lamp with six panes -> (post, bulb)"""
    g = [lathe([[.0, 0], [.19, 0], [.19, .06], [.15, .09], [.14, .30], [.155, .33], [.12, .40], [.075, .48], [.070, .56], [.090, .60], [.060, .66], [.048, 1.2], [.042, h - .55], [.062, h - .53], [.062, h - .50], [.040, h - .47], [.055, h - .42], [.10, h - .40], [.105, h - .385]], 20, "iron")]
    for i in range(8): t = i * np.pi / 4; g.append(tb([[.145 * np.cos(t), .145 * np.sin(t), .09], [.137 * np.cos(t), .137 * np.sin(t), .30]], .011, "iron", 6))
    a = np.arange(7) * np.pi / 3; r0, r1, z0, z1 = .085, .145, h - .38, h - .06; pt = lambda r, z, i: [r * np.cos(a[i]), r * np.sin(a[i]), z]; gl = []
    for i in range(6): g += [bar(pt(r0, z0, i), pt(r1, z1, i), .012, .012, "iron"), bar(pt(r0, z0, i), pt(r0, z0, i + 1), .014, .014, "iron"), bar(pt(r1, z1, i), pt(r1, z1, i + 1), .018, .018, "iron")]; V = np.array([pt(r1 + .02, z1, i), pt(r1 + .02, z1, i + 1), pt(.04, h + .07, i + 1), pt(.04, h + .07, i)]); q = Geo(V, [[0, 1, 2], [0, 2, 3]], [[0, 0], [.3, 0], [.2, .3], [.1, .3]], "iron", 20); g += [q, q.copy().flip()]
    g += [lathe([[.045, h + .065], [.05, h + .08], [.03, h + .10], [.012, h + .16], [0, h + .18]], 14, "iron"), tb([[-.20, 0, h - .56], [.20, 0, h - .56]], .013, "iron", 8)] + [ball_iron.mv(s * .21, 0, h - .56) for s in (-1, 1) for ball_iron in [lathe([[0, -.022], [.016, -.015], [.022, 0], [.016, .015], [0, .022]], 12, "iron")]]
    return merge(g), lathe([[0, 0], [.022, .012], [.034, .05], [.026, .09], [.014, .11], [0, .112]], 14, m).mv(0, 0, h - .36)


def rose_arch(w=1.5, h=2.35, d=.62, seed=0):
    """iron arch with a climber that has died on it -> (iron, stems, leaves)"""
    import flora as FL; r = RN(seed); g = []; t = np.linspace(0, np.pi, 15); P_ = lambda y: np.array([[-w / 2, y, 0], [-w / 2, y, h - w / 2]] + [[-w / 2 * np.cos(q), y, h - w / 2 + w / 2 * np.sin(q)] for q in t[1:-1]] + [[w / 2, y, h - w / 2], [w / 2, y, 0]])
    for s in (-1, 1): g.append(tb(P_(s * d / 2), .014, "iron", 8))
    p = P_(0); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    for q in np.arange(.25, L[-1] - .1, .30): c = np.array([np.interp(q, L, p[:, k]) for k in range(3)]); g.append(tb([c + [0, -d / 2, 0], c + [0, d / 2, 0]], .007, "iron", 6))
    for q in np.arange(.25, L[-1] - .55, .30): c, e = (np.array([np.interp(v, L, p[:, k]) for k in range(3)]) for v in (q, q + .30)); s = 1 if int(q / .3) % 2 else -1; g.append(tb([c + [0, -s * d / 2, 0], e + [0, s * d / 2, 0]], .005, "iron", 5))
    st, P, D = [], [], []
    for i in range(7):
        a, b = sorted(r.uniform(0, L[-1], 2)); a = 0 if i < 4 else a; b = max(b, a + 1.2); q = np.linspace(a, min(b, L[-1]), 16) if i % 2 else np.linspace(L[-1] - a, max(0, L[-1] - b), 16); y = np.cumsum(r.normal(0, .07, 16)); y = np.clip(y, -d / 2, d / 2); c = np.array([[np.interp(v, L, p[:, k]) for k in range(3)] for v in q]) + np.c_[r.normal(0, .025, 16), y, r.normal(0, .02, 16)]; cc = catmull(c, 3); st.append(tube(cc, list(np.linspace(.013, .005, len(cc))), 6, "bark")); P.append(c); D.append(np.gradient(c, axis=0))
    P = np.concatenate(P); n = np.stack([P[:, 0], 0 * P[:, 0], P[:, 2] - (h - w / 2)], 1); n[P[:, 2] < h - w / 2, 2] = 0; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-6; lf = FL.skin(P, n, 1., 120, seed + 3, (.22, .40), .06, .8); return merge(g), merge(st), lf


# ---- what grows, for every place outside -----------------------------------------------------------------------------------------------------------------
def soil(R, node, g, trail=None, litter=None, mud=None):
    """the ground: neglected lawn, and by functions of (x, y) -> 0..1 trodden earth, brown litter or mud shine through. Every triangle wears one pair; near trodden earth the others keep away"""
    x, y = g.V[:, 0].astype(float), g.V[:, 1].astype(float); z = lambda *a: np.zeros(np.shape(a[0])); T_ = trail or z; away = lambda x, y: np.clip(1 - T_(x, y) * 3, 0, 1); L_ = (lambda x, y: np.clip(litter(x, y), 0, .94) * away(x, y)) if litter else z; M_ = (lambda x, y: np.clip(mud(x, y), 0, .8) * away(x, y) * np.clip(1 - 4 * L_(x, y), 0, 1)) if mud else z
    tt, tl = T_(x, y)[g.F].max(1), L_(x, y)[g.F].max(1); g.M = np.where(tt > 0, "wild~trail", np.where(tl > 0, "wild~litter", "wild~mud_d")).astype(object); R.mixf[node] = lambda P, n, m: np.clip((T_ if m.endswith("trail") else L_ if m.endswith("litter") else M_)(P[:, 0].astype(float), P[:, 1].astype(float)), 0, 1); return g


def weather(R, node, base=0., k=.5, mats=("stonecut", "limestone", "cslab", "cstone", "ashlar", "con_w", "tin", "clay")):
    """stones that stand in the rain: green at the foot, dark where water hangs below a rim"""
    R.dirtf[node] = lambda P, n, m: np.clip(k * (.30 + .85 * N.fbm2(P[:, 0].astype(float) + P[:, 1], P[:, 2].astype(float) * 1.3, 77, 1.3, 3)) + .55 * k * np.clip(-n[:, 2], 0, 1) + .75 * np.exp(-np.maximum(P[:, 2].astype(float) - base - .02, 0) / .16), 0, .9) if m in mats else np.zeros(len(P))


def beyond(R, z, x0, x1, y0, y1, hole, step=4.2, node="beyond"):
    """ground on the other side of the walls, only there so that far trees do not hang in the air"""
    g = N.terrain(x0, x1, y0, y1, step, lambda x, y: z + .22 * N.fbm2(x, y, 5, .08, 2), "wild", hole=hole); R.vert(g, node)


def creeper(W, x0, x1, y0, y1, seed=0, dens=9., size=(.26, .50), mask=None, cover=.9, stems=6, off=.03):
    """ivy on a wall (W: X along, Y up, Z out): thick below and at the edges of its own patches, single runners above -> (leaves, stems)"""
    r = RN(seed); n = int((x1 - x0) * (y1 - y0) * dens); x, y = r.uniform(x0, x1, n), r.uniform(y0, y1, n); k = N.fbm2(x, y * .5, seed, .45, 3) + cover - 1.3 * (y - y0) / max(y1 - y0, .1); ok = k > .15; ok = ok & mask(x, y) if mask else ok; x, y, k = x[ok], y[ok], k[ok]; n = len(x); s = r.uniform(*size, n) * (.75 + .5 * np.clip(k, 0, 1)); a = r.normal(0, .75, n); tl = r.uniform(.10, .60, n)
    d = np.stack([np.sin(a) * np.cos(tl), np.cos(a) * np.cos(tl), np.sin(tl)], 1); e = np.stack([np.cos(a), -np.sin(a), r.normal(0, .35, n)], 1); e -= d * (e * d).sum(1)[:, None]; e /= np.linalg.norm(e, axis=1)[:, None]; P = np.stack([x, y, off + r.uniform(0, .10, n) * np.clip(k + .3, .2, 1)], 1) - d * s[:, None] * .5; X = e * s[:, None] * .5; D = d * s[:, None]; u = np.array([(.01, .54, .49, .98), (.51, .50, .99, .975), (.53, .01, .96, .48), (.015, .01, .47, .44)])[r.integers(0, 4, n)]
    V = np.stack([P - X, P + X, P + X + D, P - X + D], 1).reshape(-1, 3); U = np.stack([u[:, [0, 1]], u[:, [2, 1]], u[:, [2, 3]], u[:, [0, 3]]], 1).reshape(-1, 2); g = Geo(V, (np.arange(n)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3), U, "lf_bush", 180); nn = np.array([0, 0, 1.]) * .85 + d * .45; g.N = np.repeat(nn / np.linalg.norm(nn, axis=1)[:, None], 4, 0).astype(np.float32); st = []
    for i in range(stems):
        if not n: break
        q = r.integers(0, n); c = np.array([x[q] + r.normal(0, .2), y0 - .1]); p = []
        while c[1] < y0 + (y1 - y0) * r.uniform(.4, .8) and len(p) < 40 and (mask is None or np.all(mask(np.full(1, c[0]), np.full(1, c[1] + .12)))): p.append([c[0], c[1], off + .012]); c = c + [r.normal(0, .10), r.uniform(.10, .26)]
        if len(p) > 3: c_ = catmull(np.array(p), 2); st.append(tube(c_, list(np.linspace(.022, .006, len(c_))), 5, "bark", caps=False))
    out = W(g); out.N = (g.N[:, :1] * np.asarray(W.x) + g.N[:, 1:2] * W.up + g.N[:, 2:] * np.asarray(W.n)).astype(np.float32); return out, (W(merge(st)) if st else None)


def grove(spots, seed=0, base=0., lod=2):
    """trees far away: spots = [(x, y)] -> (trunks, leaves)"""
    import flora as FL; r = RN(seed); a, b = [], []
    for i, (x, y) in enumerate(spots): t, l = (FL.pine if i % 3 else FL.oak)(lod, seed * 31 + i, r.uniform(.9, 1.35)); a.append(t.mv(x, y, base)); b.append(l.mv(x, y, base))
    return merge(a), merge(b)


def cellar_hatch(w=1.5, d=1.25):
    """two slanting plank doors against the house wall (wall at y = 0, the hatch comes out to -y), an iron bar and a lock"""
    h0, h1 = .28, .80; g = [];
    for s in (-1, 1): V = np.array([[s * w / 2, 0, -.05], [s * w / 2, -d, -.05], [s * w / 2, -d, h0], [s * w / 2, 0, h1]]); q = [off(rbox(.20, d, h0 + .1, .02, "ashlar", "y")).mv(s * (w / 2 + .10), -d / 2, h0 / 2 - .05), Geo(np.r_[V + [s * .02, 0, 0], V + [s * .20, 0, 0]], [[0, 1, 2], [0, 2, 3], [4, 5, 6], [4, 6, 7], [3, 2, 6], [3, 6, 7], [1, 5, 6], [1, 6, 2]], np.r_[V[:, 1:], V[:, 1:]] / 1.8, "ashlar", 20)]; g += [q[0], q[1], q[1].copy().flip()]
    g.append(off(rbox(w + .40, .20, h0 + .08, .02, "ashlar", "x")).mv(0, -d - .02, h0 / 2 - .04)); L = np.hypot(d, h1 - h0); a = np.degrees(np.arctan2(h1 - h0, d)); r = RN(3); door = []
    for s in (-1, 1):
        for i in range(5): x = s * (.012 + (i + .5) * (w / 2 - .014) / 5); door.append(bx((w / 2 - .014) / 5 - .006, L, .032, "wood_raw", .004, "y").mv(x, -L / 2, .02 + r.normal(0, .001)))
        for y in (-.22, -L + .24): door += [bx(w / 2 - .08, .055, .010, "iron", .002, "x").mv(s * w / 4, y, .041)] + [bolt([s * q, y, .046], [0, 0, 1], .010, .008) for q in (.10, .32, .60)]
        door.append(tb([[s * .07, -L + .42, .045], [s * .07, -L + .44, .085], [s * .07, -L + .56, .085], [s * .07, -L + .58, .045]], .008, "iron", 6))
    door += [bx(.62, .045, .014, "iron", .003, "x").mv(0, -L * .52, .05), bx(.070, .085, .030, "brass", .006).mv(.02, -L * .52 - .055, .06), tb([[-.002, -L * .52 - .02, .06], [-.002, -L * .52 + .01, .075], [.042, -L * .52 + .01, .075], [.042, -L * .52 - .02, .06]], .006, "iron", 6)]; g.append(merge(door).rot("x", a).mv(0, 0, h1 - .0)); return merge(g)


def dustbin(lid=True, seed=0):
    n = 24; a = np.linspace(0, 2 * np.pi, n * 2 + 1); R_ = lambda z, i: (.205 + .045 * z / .62) * (1 + (.016 if i % 2 else 0)); V = np.array([[[R_(z, i) * np.cos(t), R_(z, i) * np.sin(t), z] for z in (.0, .05, .55, .60)] for i, t in enumerate(a)]); g = [Geo(V, grid_faces(n * 2 + 1, 4), np.stack([np.repeat(a[:, None] * .23, 4, 1), V[..., 2]], -1), "tin", 25)]; w = g[0].V[g[0].F]; f = np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0]); g[0] = g[0] if (f[:, :2] * w.mean(1)[:, :2]).sum() > 0 else g[0].flip(); g += [g[0].copy().flip(), lathe([[0, .02], [.21, .02]], 24, "tin"), tube([[.252 * np.cos(t), .252 * np.sin(t), .60] for t in np.linspace(0, 6.2832, 25)], .008, 6, "tin", caps=False)]
    for s in (-1, 1): g.append(tb([[s * .245, -.06, .46], [s * .29, -.055, .46], [s * .29, .055, .46], [s * .245, .06, .46]], .007, "tin", 6))
    l = merge([lathe([[.262, -.025], [.266, 0], [.262, .012], [.20, .045], [.10, .070], [0, .076]], 28, "tin"), tb([[-.05, 0, .070], [-.045, 0, .115], [.045, 0, .115], [.05, 0, .070]], .007, "tin", 6)]); g.append(l.rot("x", 8).mv(.02, .0, .615) if lid else l.rot("x", 101).rot("z", 24).mv(.42, .16, .26)); return merge(g)


def leaf_heap(R_=.9, h=.34, seed=0):
    a, k = np.linspace(0, 2 * np.pi, 25), np.linspace(0, 1, 8); T_, K = np.meshgrid(a, k, indexing="ij"); X, Y = R_ * K * np.cos(T_), R_ * K * np.sin(T_) * .85; Z = h * (1 - K ** 1.6) ** 1.2 + .035 * N.fbm2(X * 3 + seed, Y * 3, seed + 1, 1., 3) * (1 - K ** 3) - .03 * K; V = np.stack([X, Y, Z], -1); V[-1] = V[0]; g = Geo(V, grid_faces(25, 8), V[..., :2] / 1.2, "leaves_m", 180); w = g.V[g.F]; return g if np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0])[:, 2].sum() > 0 else g.flip()


def _show(f): return lambda: merge([q for q in (f() if isinstance(f(), (tuple, list)) else [f()]) if q is not None])
SHEET = dict(cellar_hatch=cellar_hatch, dustbin=dustbin, dustbin_b=lambda: dustbin(False), leaf_heap=leaf_heap, wheelbarrow=wheelbarrow, watering_can=watering_can, spade=tool, fork=lambda: tool("fork"), rake=lambda: tool("rake"), pots=pots, ladder=ladder, firewood=firewood, drum=drum, tin_bath=tin_bath, well=well, kennel=kennel, urn=urn, sundial=sundial, stone_bench=stone_bench, bird_bath=bird_bath, lantern_post=_show(lantern_post), rose_arch=_show(rose_arch))
