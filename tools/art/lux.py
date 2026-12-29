"""Furniture and fittings of the big living room (baithak). Same frame as props_bedroom: x width, y depth, front looks to -y, origin on the floor. Metres."""
import numpy as np
from kit import *
import props as P
from scipy import ndimage as nd
TILE.update(boucle=.42, rug_m=1.0, art_gold=1.0, marble_black=1.5, wood_dark=1.0)
rnd = np.random.default_rng
box = lambda x0, x1, y0, y1, z0, z1, mat, b=.004, grain="z": rbox(x1 - x0, y1 - y0, z1 - z0, b, mat, grain).mv((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)


def puff(sx, sy, sz, r=.06, mat="boucle", n=7, soft=.25, seed=0, sag=0.0):
    """stuffed cushion: rounded box, faces swell in the middle, a seam round the edge"""
    h = np.array([sx, sy, sz]) / 2; r = min(r, h.min() * .98); rn = rnd(seed); gs = []; T = TILE.get(mat, .5); o = rn.random(2) * 2
    t = np.linspace(-1, 1, n + 3); t = np.sign(t) * np.abs(t) ** .72
    for d in range(3):
        u, v = (d + 1) % 3, (d + 2) % 3
        for s in (-1, 1):
            A, B = np.meshgrid(t, t, indexing="ij"); p = np.zeros((*A.shape, 3)); p[..., d] = s * h[d]; p[..., u] = A * h[u]; p[..., v] = B * h[v]
            q = np.clip(p, -(h - r), h - r); e = p - q; L = np.linalg.norm(e, axis=-1, keepdims=True); V = q + e / np.maximum(L, 1e-9) * r; V[..., d] += s * soft * r * (1 - A**2) * (1 - B**2) * (1.4 if d == 2 else .8)
            if d == 2 and s > 0 and sag: V[..., 2] -= sag * np.exp(-((A / .55) ** 2 + (B / .55) ** 2))
            V += .0025 * np.sin(V[..., [1, 2, 0]] * 31 + seed); g = Geo(V, grid_faces(n + 3, n + 3), np.stack([p[..., u], p[..., v]], -1) / T + o, mat, 85); gs.append(g if s > 0 else g.flip())
    return merge(gs)


def piping(sx, sy, z, r, mat="boucle"):
    a = np.linspace(0, 2 * np.pi, 41)[:-1]; e = .28; x = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** e * sx / 2; y = np.sign(np.sin(a)) * np.abs(np.sin(a)) ** e * sy / 2; return tube(np.stack([x, y, 0 * a + z], -1)[np.r_[0:40, 0]], r, 6, mat, caps=False)


def sofa(w=3.2, d=1.02, seats=3, cloth="boucle", accent="velvet", seed=0, arms=(1, 1)):
    """low deep sofa on a brass plinth"""
    rn = rnd(seed); gs = [box(-w / 2 + .05, w / 2 - .05, -d / 2 + .07, d / 2 - .05, .03, .07, "brass_p", .003, "x"), puff(w, d, .20, .05, cloth, 9, .1, seed).mv(0, 0, .17)]; aw = .20; x0, x1 = -w / 2 + (aw if arms[0] else 0), w / 2 - (aw if arms[1] else 0); sw = (x1 - x0) / seats
    for i in range(seats):
        cx = x0 + (i + .5) * sw; gs.append(puff(sw - .012, d - .24, .19, .065, cloth, 8, .35, seed + i, .018).mv(cx, -.11, .355)); gs.append(puff(sw - .02, .20, .46, .085, cloth, 8, .5, seed + 7 + i).rot("x", -11 + rn.uniform(-1.5, 1.5)).mv(cx, d / 2 - .235, .655))
    gs.append(puff(w - .02, .17, .56, .06, cloth, 8, .15, seed + 20).mv(0, d / 2 - .085, .47))
    for s, on in ((-1, arms[0]), (1, arms[1])):
        if on: gs.append(puff(aw, d - .02, .50, .07, cloth, 7, .2, seed + 30 + s).mv(s * (w / 2 - aw / 2), -.005, .38))
    for i, (x, a) in enumerate(((x0 + .25, 14), (x1 - .25, -17))): gs.append(puff(.46, .15, .46, .07, accent if i == 0 else cloth, 7, .9, seed + 40 + i).rot("y", a * .6).rot("x", -24).rot("z", a).mv(x, .06, .66))
    return merge(gs)


def wingchair(cloth="velvet", seed=5):
    gs = []; gs += [puff(.72, .70, .20, .06, cloth, 8, .2, seed).mv(0, 0, .30), puff(.56, .60, .15, .06, cloth, 8, .5, seed + 1, .015).mv(0, -.05, .455)]
    # shell: a curved back that runs into the wings
    n, m = 34, 16; f = np.linspace(-1, 1, n); t = np.linspace(0, 1, m); F_, T_ = np.meshgrid(f, t, indexing="ij"); hgt = 1.16 - .46 * np.clip((np.abs(F_) - .48) / .52, 0, 1) ** 1.3; z = .28 + T_ * (hgt - .28); a = F_ * 1.72; rx, ry = .39 + .02 * T_, .36; bx = rx * np.sin(a); by = .02 + ry * np.cos(a) + .13 * T_ ** 1.3 * np.cos(a); by = np.where(np.abs(F_) > .7, by - .10 * (np.abs(F_) - .7) / .3 * 1.0, by)
    th = .055 * (np.sin(np.pi * np.clip(T_, .06, .94)) ** .4); dx, dy = np.sin(a), np.cos(a); tuft = .012 * np.cos(F_ * 22) * np.cos(T_ * 14) * (np.abs(F_) < .6); o_ = np.stack([bx + dx * th, by + dy * th, z], -1); i_ = np.stack([bx - dx * (th * .9 + tuft), by - dy * (th * .9 + tuft), z], -1); uv = np.stack([F_ * .7, z], -1) / TILE["velvet"]
    gs += [Geo(o_, grid_faces(n, m), uv, cloth, 80).flip(), Geo(i_, grid_faces(n, m), uv, cloth, 80)]
    top = np.stack([o_[:, -1], (o_[:, -1] + i_[:, -1]) / 2 + [0, 0, .035], i_[:, -1]], 1); gs.append(Geo(top, grid_faces(n, 3), np.stack([np.repeat(f[:, None], 3, 1), np.repeat([[0, .05, .1]], n, 0)], -1), cloth, 80)); gs[-1] = gs[-1] if np.cross(gs[-1].V[gs[-1].F[:, 1]] - gs[-1].V[gs[-1].F[:, 0]], gs[-1].V[gs[-1].F[:, 2]] - gs[-1].V[gs[-1].F[:, 0]])[:, 2].sum() > 0 else gs[-1].flip()
    for e in (0, -1): c = np.stack([o_[e], (o_[e] + i_[e]) / 2 + [0, -.035, 0], i_[e]], 1); g = Geo(c, grid_faces(m, 3), np.stack([np.repeat(t[:, None], 3, 1), np.repeat([[0, .05, .1]], m, 0)], -1), cloth, 80); gs += [g, g.copy().flip()]
    for s in (-1, 1): gs.append(puff(.13, .52, .13, .06, cloth, 7, .3, seed + 3 + s).mv(s * .335, -.10, .62))
    for x in (-.29, .29):
        for y in (-.28, .30): gs.append(lathe([[0, 0], [.012, 0], [.014, .02], [.022, .16], [.026, .21], [0, .21]], 14, "brass_p").mv(x, y, 0))
    return merge(gs).copy()


def tufted_check(g, want):
    t = g.V[g.F]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); return g if (n * (t.mean(1) - want)).sum() > 0 else g.flip()


def oval_table(a=.95, b=.55, h=.40):
    """black marble top with a bull nose edge on two brass drums"""
    t = np.linspace(0, 2 * np.pi, 73); e = .72; X, Y = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** e, np.sign(np.sin(t)) * np.abs(np.sin(t)) ** e; pr = [(.0, 0), (.6, 0), (.985, 0), (1.0, -.006), (1.006, -.018), (1.0, -.030), (.985, -.036), (.5, -.036), (0, -.036)]
    V = np.stack([np.stack([X * a * k, Y * b * k, np.full(73, h + z)], -1) for k, z in pr], 0); top = Geo(V, grid_faces(len(pr), 73), V[..., :2] / 1.5 + .3, "marble_black", 40); gs = [tufted_check(top, np.array([0, 0, h - .018]))]
    for x in (-a * .48, a * .48):
        r = b * .52; k = 40; gs.append(lathe([[r, .0], [r, .012], [r - .006, .016], [r - .006, h - .06], [r, h - .052], [r, h - .037]], k, "brass_p").mv(x, 0, 0))
        for i in range(26): q = 2 * np.pi * i / 26; gs.append(tube([[x + (r - .002) * np.cos(q), (r - .002) * np.sin(q), .014], [x + (r - .002) * np.cos(q), (r - .002) * np.sin(q), h - .055]], .005, 5, "brass_p", caps=False))
    return merge(gs)


def teaset():
    """pot, cup, sugar bowl, on a silver tray; steam comes from the game"""
    tray = lathe([[0, .004], [.19, .004], [.205, .012], [.212, .016], [.208, .010], [.19, 0], [0, 0]], 48, "silver"); pot = lathe([[0, .0], [.045, 0], [.05, .008], [.075, .03], [.085, .06], [.078, .095], [.055, .118], [.045, .124], [.045, .130], [.03, .140], [.010, .146], [.012, .158], [.006, .166], [0, .167]], 32, "porcelain")
    sp = tube(catmull([[.075, 0, .045], [.105, 0, .06], [.118, 0, .09], [.138, 0, .118]], 5), np.linspace(.013, .007, 16), 9, "porcelain"); hd = tube(catmull([[-.07, 0, .10], [-.115, 0, .11], [-.125, 0, .075], [-.082, 0, .045]], 5), .006, 7, "porcelain")
    cup = merge([lathe([[0, 0], [.028, 0], [.030, .004], [.036, .014], [.044, .042], [.047, .060], [.045, .060], [.041, .042], [.032, .014], [0, .010]], 28, "porcelain"), tube(catmull([[.044, 0, .048], [.066, 0, .046], [.062, 0, .024], [.038, 0, .020]], 5), .003, 6, "porcelain"), lathe([[0, .0], [.045, -.002], [.072, .010], [.070, .012], [.045, .001], [0, .003]], 32, "porcelain").mv(0, 0, -.006), lathe([[0, .050], [.044, .050]], 24, "tea")])
    return merge([tray, merge([pot, sp, hd]).rot("z", 150).mv(-.05, .06, .006)]), cup


def remote(): return merge([rbox(.044, .165, .016, .006, "plastic").mv(0, 0, .010)] + [lathe([[0, .0012], [.0042, .0010], [.0046, 0]], 10, "rubber").mv(-.012 + .012 * (i % 3), .055 - .017 * (i // 3), .018) for i in range(18)] + [lathe([[0, .0014], [.006, .0012], [.0066, 0]], 12, "taillamp").mv(.0, .072, .018)])


def crystal_chandelier(R=.95, tiers=3, drop=2.3, chain=1.2, broken=0.0, seed=1, bulb="bulb1"):
    """Empire basket: brass rings with candles, strings of cut glass from the crown to the big ring and a bowl below. origin on the ceiling"""
    gs, cr, pts = [], [], []; rn = rnd(seed); z0 = -chain; K = min(1, R / .95 + .02)
    for i in range(int(chain / .05)): z = -.03 - i * .05; t = np.linspace(0, 2 * np.pi, 11); l = np.stack([.013 * np.cos(t), 0 * t, .032 * np.sin(t)], -1); gs.append(tube((l if i % 2 else l[:, [1, 0, 2]]) + [0, 0, z], .0036, 5, "brass_p", caps=False))
    gs.append(lathe([[0, 0], [.11, 0], [.115, -.012], [.07, -.035], [.02, -.05], [0, -.05]], 28, "brass_p")); rr = [R * k for k in (1.0, .68, .38)][:tiers]; zz = [z0 - drop * k for k in (.58, .36, .17)][:tiers]
    ring = lambda r, z, h=.045: lathe([[r - .008, z], [r, z - .004], [r + .006, z + h * .3], [r + .004, z + h * .7], [r, z + h], [r - .008, z + h], [r - .008, z]], 72, "brass_p")
    gs += [ring(r, z) for r, z in zip(rr, zz)] + [ring(R * .22, z0 - .02, .06), tube([[0, 0, z0 + .05], [0, 0, z0 - drop * .62]], .010, 8, "brass_p")]
    def gem(p, s, k=1.6, seg=6): g = lathe([[0, -k * s], [s, -.05 * s], [s * .6, .55 * s], [0, .8 * s]], seg, "crystal").rot("z", rn.uniform(0, 60)); g.crease = 5; return g.mv(*p)
    def strand(a, b, n, sag, s=.011):
        for i in range(n):
            if rn.random() < broken: continue
            t = (i + .5) / n; p = a * (1 - t) + b * t; p = p - np.array([0, 0, sag * 4 * t * (1 - t)]); cr.append(gem(p, s * (1 + .25 * np.sin(i * 1.7)), 1.1, 5))
    crown = lambda a: np.array([R * .22 * np.cos(a), R * .22 * np.sin(a), z0 - .01])
    for i in range(int(28 * K)): a = 2 * np.pi * i / int(28 * K); strand(crown(a), np.array([rr[0] * np.cos(a), rr[0] * np.sin(a), zz[0] + .04]), int(15 * K**.5), .10 * R)
    for r, z, n, s in [(r, z, int(52 * K * r / R) + 6, .017) for r, z in zip(rr, zz)]:
        for i in range(n):
            a = 2 * np.pi * i / n
            if rn.random() < broken: continue
            cr.append(gem((r * np.cos(a), r * np.sin(a), z - .035), s)); cr.append(gem((r * np.cos(a), r * np.sin(a), z - .085), s * .8))
    zb = zz[0] - drop * .30
    for i in range(int(22 * K)): a = 2 * np.pi * i / int(22 * K); strand(np.array([rr[0] * .98 * np.cos(a), rr[0] * .98 * np.sin(a), zz[0] - .01]), np.array([.05 * np.cos(a), .05 * np.sin(a), zb]), int(11 * K**.5), .12 * R)
    cr.append(gem((0, 0, zb - .06), .055, 1.5, 8)); k = 0
    for r, z, n in zip(rr, zz, [max(4, int(q * K)) for q in (12, 8, 5)]):
        for i in range(n):
            a = 2 * np.pi * (i + .5) / n; c = np.array([r * np.cos(a), r * np.sin(a), z + .045]); gs.append(lathe([[0, 0], [.022, .004], [.030, .014], [.026, .013], [.010, .008], [.010, .02], [0, .02]], 12, "brass_p").mv(*c)); k += 1
            if rn.random() < broken * .7: continue
            gs.append(lathe([[0, 0], [.010, 0], [.010, .085], [0, .087]], 10, "wax").mv(*(c + [0, 0, .015]))); gs.append(lathe([[0, 0], [.006, .004], [.011, .022], [.008, .042], [.002, .062], [0, .064]], 8, bulb).mv(*(c + [0, 0, .10]))); pts.append(c + [0, 0, .13])
    return merge(gs), merge(cr), np.array(pts)


def piano():
    """black grand, 1.52 wide, 2.1 long, keys at -y. Nodes: body, lid (hinge on the straight left side), keys_w keys_b"""
    out = np.array([[-.76, -.62], [.76, -.62], [.76, -.10], [.755, .10], [.70, .34], [.56, .54], [.38, .72], [.26, .95], [.18, 1.20], [.02, 1.40], [-.22, 1.48], [-.50, 1.47], [-.68, 1.38], [-.76, 1.15]]); c = catmull(np.r_[out[2:], out[:0]], 6); c = np.r_[c, [[-.76, -.10]], [[-.76, -.62]], [[.76, -.62]]][:, :2]; n = len(c); gs = []
    def slab(z0, z1, poly, mat, b=.006):
        m = len(poly); ce = poly.mean(0); V = []; ins = poly + (ce - poly) / np.linalg.norm(ce - poly, axis=1)[:, None] * b
        rg = [np.c_[ins, np.full(m, z0)], np.c_[poly, np.full(m, z0 + b)], np.c_[poly, np.full(m, z1 - b)], np.c_[ins, np.full(m, z1)]]; V = np.array(rg)[:, np.r_[0:m, 0]]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V[1], axis=0), axis=1))]
        g = Geo(V, grid_faces(4, m + 1), np.stack([np.repeat(L[None], 4, 0), V[..., 2]], -1), mat, 40); t = g.V[g.F]; nn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); g = g if (nn[:, :2] * (t.mean(1)[:, :2] - ce)).sum() > 0 else g.flip()
        import mapbox_earcut as ec
        f = np.asarray(ec.triangulate_float64(ins.astype(np.float64), np.array([m], np.uint32))).reshape(-1, 3); e = ins[f]; p_, q_ = e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]; ar = p_[:, 0] * q_[:, 1] - p_[:, 1] * q_[:, 0]; f = np.where(ar[:, None] > 0, f, f[:, ::-1]); return merge([g, Geo(np.c_[ins, np.full(m, z1)], f, ins, mat), Geo(np.c_[ins, np.full(m, z0)], f[:, ::-1], ins, mat)])
    back = c[c[:, 1] > -.30]; back = np.r_[back, [[-.76, -.28]], [[.76, -.28]]]; gs.append(slab(.66, .80, c, "lacquer")); rim = back; ce = rim.mean(0); m = len(rim); q = np.r_[0:m, 0]; inn = rim + (ce - rim) / np.linalg.norm(ce - rim, axis=1)[:, None] * .035
    V = np.array([np.c_[rim, np.full(m, .80)], np.c_[rim, np.full(m, .995)], np.c_[rim * .5 + inn * .5, np.full(m, 1.0)], np.c_[inn, np.full(m, .995)], np.c_[inn, np.full(m, .80)]])[:, q]; g = Geo(V, grid_faces(5, m + 1), V[..., [0, 2]], "lacquer", 50); t = g.V[g.F[:2 * m]]; nn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); gs.append(g if (nn[:, :2] * (t.mean(1)[:, :2] - ce)).sum() > 0 else g.flip())
    gs.append(slab(.86, .875, inn * .995 + ce * .005, "brass_p", .001)); gs += [tube([[x, -.18, .885], [-.70 + (x + .70) * .55, 1.30 - .95 * max(0, x + .3), .885]], .0016, 3, "silver", caps=False) for x in np.linspace(-.68, .68, 46)]
    gs += [box(-.76, -.665, -.62, -.28, .80, .93, "lacquer"), box(.665, .76, -.62, -.28, .80, .93, "lacquer"), box(-.67, .67, -.335, -.30, .80, .97, "lacquer"), box(-.67, .67, -.622, -.585, .77, .815, "lacquer")]
    gs += [box(-.36, .36, -.20, -.18, 1.0, 1.24, "lacquer").rot("x", 0)]
    for x, y in ((-.60, -.30), (.60, -.30), (-.25, 1.10)): gs.append(lathe([[0, 0], [.03, 0], [.03, .04], [.022, .05], [.026, .10], [.045, .45], [.055, .56], [.04, .58], [.06, .62], [.06, .67], [0, .67]], 18, "lacquer").mv(x, y, 0))
    gs += [box(-.10, .10, -.20, -.14, .10, .66, "lacquer")] + [rbox(.035, .16, .012, .005, "brass_p").mv(x, -.24, .07) for x in (-.06, 0, .06)]
    kw = [rbox(.0225, .145, .02, .003, "ivory").mv(-.598 + i * .02345, -.505, .835) for i in range(52)]; kb = [rbox(.0125, .095, .014, .003, "lacquer").mv(-.598 + (i + .5) * .02345, -.478, .850) for i in range(51) if (i % 7) not in (1, 4)]
    lid = slab(0, .022, back, "lacquer").mv(0, 0, 1.002); stick = tube([[.70, .20, 1.0], [.38, .22, 1.56]], .008, 7, "lacquer")
    bench = merge([puff(.90, .36, .09, .035, "leather_t", 7, .25).mv(0, -1.12, .47), box(-.45, .45, -1.29, -.95, .38, .43, "lacquer")] + [box(x - .022, x + .022, y - .022, y + .022, 0, .39, "lacquer") for x in (-.40, .40) for y in (-1.26, -.98)])
    return merge(gs + [bench]), stick, lid, [-.76, 0, 1.002], kw, merge(kb)


def stool():
    return merge([puff(.42, .40, .10, .045, "leather_t", 7, .3).mv(0, 0, .72), puff(.42, .07, .30, .032, "leather_t", 7, .3).rot("x", -8).mv(0, .19, .90)] + [tube([[sx * .16, sy * .15, .68], [sx * .21, sy * .20, 0]], .011, 8, "steel_b") for sx in (-1, 1) for sy in (-1, 1)] + [tube([[.19, .18, .24], [-.19, .18, .24], [-.19, -.18, .24], [.19, -.18, .24], [.19, .18, .24]], .007, 6, "brass_p", caps=False)])


def bottle(seed, h=.30):
    r = rnd(seed); a = r.uniform(.030, .044); s = r.uniform(.55, .72); m = ("bottle_g", "bottle_a", "bottle_c")[seed % 3]; return merge([lathe([[0, 0], [a, 0], [a, h * s], [a * .8, h * (s + .08)], [.014, h * (s + .16)], [.013, h * .96], [.016, h * .965], [.016, h], [0, h]], 16, m), lathe([[a + .0006, h * .16], [a + .0006, h * s * .82]], 16, "paper")])


def goblet(): return lathe([[0, 0], [.032, 0], [.030, .003], [.005, .008], [.004, .075], [.018, .088], [.033, .115], [.036, .15], [.030, .19], [.029, .19], [.034, .15], [.030, .115], [.012, .094], [0, .092]], 16, "crystal")


def plant(h=2.4, seed=0, dead=False, leaves=260):
    """olive tree in a stone pot"""
    r = rnd(seed); pot = lathe([[0, 0], [.20, 0], [.23, .02], [.27, .28], [.275, .40], [.265, .42], [.24, .41], [.23, .36], [0, .36]], 36, "marble_black"); gs = [pot, lathe([[0, .375], [.24, .365]], 20, "bark")]; tips = []
    def br(p, d, l, rad, lv):
        q = [p]; 
        for i in range(5): d = d + r.normal(size=3) * .16 + [0, 0, .05]; d /= np.linalg.norm(d); q.append(q[-1] + d * l / 5)
        gs.append(tube(np.array(q), np.linspace(rad, rad * .55, 6), 7 if lv < 2 else 5, "bark", caps=False))
        if lv == 3: tips.extend(q[2:]); return
        for k in range(3 if lv else 4): e = d + r.normal(size=3) * .62; e /= np.linalg.norm(e); br(q[-1 - (k % 2)], e, l * .62, rad * .55, lv + 1)
    br(np.array([0, 0, .36]), np.array([.05, .02, 1.]), h * .36, .032, 0); tips = np.array(tips); m = "stem_dead" if dead else "leaf_cut"
    for i in range(leaves // (7 if dead else 1)):
        p = tips[r.integers(len(tips))] + r.normal(size=3) * .035; d = r.normal(size=3) + [0, 0, .2]; d /= np.linalg.norm(d); s = np.cross(d, r.normal(size=3)); s /= np.linalg.norm(s); l, w = r.uniform(.05, .085), r.uniform(.009, .015); n = np.cross(d, s) * .006; gs.append(Geo([p, p + d * l * .5 + s * w - n, p + d * l * .5 - s * w - n, p + d * l], [[0, 1, 2], [1, 3, 2]], [[0, 0], [1, .5], [0, .5], [1, 1]], m, 80))
    if dead:
        for i in range(60): a, q = r.uniform(0, 6.28), r.uniform(.25, .7); x, y = q * np.cos(a), q * np.sin(a); t = r.uniform(0, 6.28); u = np.array([np.cos(t), np.sin(t), 0]) * .03; w = np.array([-u[1], u[0], 0]) * .35; c = np.array([x, y, .004]); gs.append(Geo([c - u, c + w, c - w, c + u + [0, 0, .008]], [[0, 2, 1], [1, 2, 3]], [[0, 0], [1, .5], [0, .5], [1, 1]], "stem_dead", 80))
    return merge(gs)


def curtain(w, h, folds=9, amp=.055, seed=0, mat="drape", torn=0.0):
    """hanging cloth in XY (X along the wall, Y up), front +Z"""
    r = rnd(seed); n, m = folds * 10 + 1, 22; u = np.linspace(0, 1, n); v = np.linspace(0, 1, m); U, V = np.meshgrid(u, v, indexing="ij"); ph = np.cumsum(1 + .35 * np.interp(u, np.linspace(0, 1, folds + 2), r.normal(size=folds + 2))); ph = ph / ph[-1] * folds * 2 * np.pi; Ph = np.repeat(ph[:, None], m, 1)
    k = .55 + .45 * (1 - V); Z = amp * k * np.sin(Ph) + amp * .35 * np.sin(Ph * .5 + 2 * V) * (1 - V); X = U * w + amp * .4 * np.cos(Ph) * k; Y = V * h; Y = np.where(V < .03, .012 + .01 * np.sin(Ph * .5), Y)
    f = grid_faces(n, m); L = np.r_[0, np.cumsum(np.hypot(np.diff(X[:, -1]), np.diff(Z[:, -1])))]; uv = np.stack([np.repeat(L[:, None], m, 1), Y], -1) / .9; g = Geo(np.stack([X, Y, Z + amp], -1), f, uv, mat, 80)
    if torn: c = g.V[g.F].mean(1); e = h * torn * (.5 + .5 * np.sin(c[:, 0] * 9 + seed) * np.sin(c[:, 0] * 23)); g.keep(c[:, 1] > e)
    return g


def cloth(ob, w, d, nx, ny, seed=0, g=.0022, m=(.05, .07), folds=9, mat="sheet", floor=.010):
    """dust sheet over ob(X, Y) = height of what is under it (0 = nothing). A sagging skin that is held up by the things below and falls to the floor just outside them"""
    r = rnd(seed); x, y = np.linspace(-w / 2, w / 2, nx), np.linspace(-d / 2, d / 2, ny); X, Y = np.meshgrid(x, y, indexing="ij"); H_ = ob(X, Y).astype(float); foot = H_ > .02; dx, dy = x[1] - x[0], y[1] - y[0]
    D = nd.distance_transform_edt(~foot, sampling=(dx, dy)); a = np.arctan2(Y / d, X / w); ph = a * folds + 1.3 * np.sin(a * 3 + seed) + .8 * np.sin(a * 5 + 2 * seed); M = m[0] + m[1] * (.5 + .5 * np.sin(ph)) ** 1.4; out = D > M; Z = np.where(foot, H_, 0); Z = nd.grey_dilation(Z, size=(3, 3)); Z[out] = 0; kx, ky = dy * dy / (dx * dx + dy * dy) / 2, dx * dx / (dx * dx + dy * dy) / 2
    for i in range(700): A = (np.roll(Z, 1, 0) + np.roll(Z, -1, 0)) * kx + (np.roll(Z, 1, 1) + np.roll(Z, -1, 1)) * ky - g; Z = np.maximum(H_ + .006, A); Z[out] = 0
    Z = np.where(out, Z, nd.gaussian_filter(Z, .55)); wr = nd.gaussian_filter(r.normal(size=Z.shape), 1.6) * .020 + nd.gaussian_filter(r.normal(size=Z.shape), (5, 1.2)) * .020; Z = np.where(out, 0, Z + wr * np.clip(Z * 4, 0, 1)); hem = out & (D < M + .10); Z = np.where(out, floor + .010 * (1 + np.sin(ph * 2.3)) * hem, np.maximum(Z, floor))
    e = grid_faces(nx, ny); keep = (~out | (D < M + .07 + .03 * np.sin(ph * .7))).ravel(); G = Geo(np.stack([X, Y, Z], -1), e, np.stack([X, Y + Z * .8], -1) / 1.1, mat, 80); G.keep(keep[e].all(1)); return G


def sofa_sheet():
    def ob(X, Y):
        in_ = (np.abs(X) < 1.15) & (np.abs(Y) < .51); h = np.where(in_, .46, 0.); h = np.where(in_ & (np.abs(X) > .95), .63, h); return np.where(in_ & (Y > .30), .80 - .03 * np.cos(X * 5), h)
    return cloth(ob, 2.72, 1.42, 92, 54, 3)


def seated_sheet():
    """somebody sits under it"""
    def ob(X, Y):
        h = np.zeros_like(X)
        def ball(x, y, z, r, k=1.):
            nonlocal h
            q = 1 - ((X - x) ** 2 + (Y - y) ** 2) / r**2; h = np.maximum(h, np.where(q > 0, z + r * k * np.sqrt(np.maximum(q, 0)), 0))
        def cap(a, b, r):
            for t in np.linspace(0, 1, 14): p = np.array(a) * (1 - t) + np.array(b) * t; ball(*p, r)
        ball(0, .06, 1.24, .095, 1.25); ball(0, .02, 1.20, .085); cap((0, .14, 1.02), (0, .16, .80), .15); cap((-.19, .13, 1.02), (.19, .13, 1.02), .075)
        for s in (-1, 1): cap((s * .23, .10, .96), (s * .31, -.02, .74), .05); cap((s * .31, -.02, .72), (s * .30, -.28, .70), .042); ball(s * .30, -.33, .69, .045); cap((s * .10, .05, .54), (s * .13, -.42, .56), .075); cap((s * .13, -.44, .54), (s * .13, -.50, .14), .055); ball(s * .13, -.58, .06, .06)
        a = (np.abs(X) < .37) & (np.abs(X) > .27) & (Y > -.36) & (Y < .2); h = np.maximum(h, a * .67); q = np.hypot(X / .43, (Y - .06) / .40); b = (q < 1) & (q > .80) & (Y > .05); return np.maximum(h, b * (1.02 - .30 * np.clip(np.abs(X) - .2, 0, 1)))
    return cloth(ob, 1.12, 1.45, 72, 88, 8, .0016, (.03, .05), 8)
