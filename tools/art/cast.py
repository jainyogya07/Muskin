"""Who they are and what they wear. Every entry of WHO goes to people.build(). Cloth recipes come from tailor.py"""
import numpy as np, human as H, tailor as T
from people import *
mm = np.linalg.norm; C_ = T.srgb
SK = lambda age, **k: dict(age=age, **k)


def stained(look, spots=(), col=(.055, .030, .016), k=.8, mud=None, wet=0.):
    """old stains: spots (x, y, z, radius) of the resting body; mud = (height it reaches, colour); wet 0..1 darkens and shines from below"""
    def f(p):
        C, h, r = look(p); q = np.zeros(len(p.V))
        for x, y, z, ra in spots: d = mm(p.V - [x, y, z], axis=1) / ra + .30 * p.n(38, 21) + .09 * p.n(9, 22); q = np.maximum(q, np.maximum(T.step(-d, -1.08, -.45) * .85, .55 * np.exp(-((d - 1.0) / .10) ** 2)))
        q = (q * k)[:, None]; C = C * (1 - q) + np.asarray(col) * q
        if mud: z0, mc = mud; q = (T.step(z0 - p.X[:, 2] + .13 * p.n(70, 23) + .06 * p.n(19, 24), -.02, .24) * (.52 + .22 * p.n(9, 25) + .16 * p.n(33, 28)) + .75 * T.step(p.n(8.5, 26) + .9 * (z0 - p.X[:, 2]), .80, .90) * (p.X[:, 2] < z0 + .25)).clip(0, .90)[:, None]; C = C * (1 - q) + np.asarray(mc) * q; r = r - .15 * q[:, 0]
        if wet: C = C * (1 - .42 * wet * (.75 + .25 * p.n(120, 27)))[:, None]; r = r * (1 - .42 * wet)
        return C, h, r
    return f


def printed(look, pitch=.021, size=.0032, col=(.10, .24, .30), k=.75):
    """small faded diamonds, row after row: cloth of a hospital"""
    def f(p): C, h, r = look(p); x, y = p.M[:, 0] / pitch, p.M[:, 1] / pitch; row = np.floor(y); a, b = (x + .5 * (row % 2)) % 1 - .5, y % 1 - .5; q = T.step(size / pitch - np.abs(a) - np.abs(b), -.02, .05) * k * (.7 + .3 * p.n(14, 31)); C = C * (1 - q[:, None]) + np.asarray(col) * q[:, None]; return C, h, r
    return f


def flowers(look, pitch=.05, col=(.45, .10, .10), col2=(.55, .45, .25), k=.85, r_=.30):
    """a scattered print of small flowers"""
    def f(p):
        C, h, r = look(p); x, y = p.M[:, 0] / pitch, p.M[:, 1] / pitch
        for o in range(2):
            i, j = np.floor(x + .5 * o), np.floor(y + .5 * o); s = np.stack([i, j, 0 * i + o], 1); a = x + .5 * o - i - .5 - .22 * H.noise3(s, 1., 3); b = y + .5 * o - j - .5 - .22 * H.noise3(s, 1., 4); d = np.hypot(a, b); th = np.arctan2(b, a) + 3 * H.noise3(s, 1., 5); e = r_ * (.8 + .3 * H.noise3(s, 1., 6)) * (.72 + .28 * np.cos(5 * th)); q = (T.step(e - d, -.02, .04) * k)[:, None]; C = C * (1 - q) + np.asarray(col) * q; q = (T.step(.075 - d, -.01, .02) * k)[:, None]; C = C * (1 - q) + np.asarray(col2) * q
        return C, h, r
    return f


# ---------------------------------------------------------------- sets of clothes
def trousers(h, D, look, ease=1.03, part="trousers", flare=0., pocket=True, **k):
    c = T.cut(h, part).finer(2); top = c.V[:, 2].max()
    if flare: kn = h.J["shinL"][2]; g = np.clip((kn + .02 - c.V[:, 2]) / kn, 0, 1)[:, None]; ax = np.where(c.V[:, :1] < 0, h.J["footL"][:1], h.J["footR"][:1]); ay = h.J["footL"][1]; c.V[:, :2] += (c.V[:, :2] - np.c_[ax, np.full(len(ax), ay)]) * g * flare
    D.fall(c, look, ease=ease, pin=lambda V: (V[:, 2] > top - .035) * .9, bend=2e-4, **k); return c, top


def shirt(h, D, look, top, open_=.055, part="shirt", buttons="#d8d2c0", ease=1.05, tuck=True, slack=.05, strip=True):
    J = h.J; c = T.cut(h, part).finer(2); c = T.shear(c, top - .026) if tuck else c; sew = T.front(c, 0, J["neck"][2] - open_); D.fall(c, look, ease=lambda m, d: ease + slack * np.abs(d[:, 2]) * (np.abs(m[:, 0]) < .22) * tuck, sew=sew, pin=lambda V: np.where(V[:, 2] > J["neck"][2] + .012, .4, (V[:, 2] < top - .008) * .9 * tuck), bend=3e-4)
    if strip:
        s, z, q = placket(c, sew, lo=top - .004 if tuck else 0.); D.lay(s, look)
        for zz in np.arange(z[-1] - .012, z[0] + .02, -.088): p, n = on_front(s, (np.interp(zz, z, q[:, 0]), 0, zz), .0004); D.add(turned(button(), n).mv(*p), "button", buttons, like(c), .32)
    return c


class Both:
    def __init__(s, *c): s.V = np.concatenate([x.V for x in c])


def belted(D, inner, outer, z, col="#2a1a10", metal="#a58a55", h_=.034, look=None, W=None, ring=None):
    rg = ring or waist(D.h, z, .0085); cinched(D, [(inner, .0060)] + ([(outer, .0042)] if outer is not inner else []), z, h_, rg); b, at = belt(inner, z, h_, .0012, W=W or like(inner), ring=rg); D.lay(b, look or T.leather(C_(col)), 1.3); g = buckle(h_ * 1.25, h_ * 1.2).mv(*at(.0, 0, .0022)); D.add(g, "buckle", metal, like(inner), .28, 1.); return b, at


def dress(h, D, look, waist, L, wide=1.5, gather=.1, part="tee", ease=1.02, bend=2e-4, soft=50, hug=.0, pin_neck=.15, share=1., cinch=.8):
    """bodice of a tee, a skirt sewn to its waist"""
    J = h.J; top = T.shear(T.cut(h, part).finer(2), waist); sk = T.flap(top, L, wide, gather=gather, W=lambda v: D.t.skin(v, bones=("hips", "spine1", "thighL", "thighR"))); c = T.join(top, sk); D.fall(c, look, share, ease=lambda m, d: np.where(m[:, 2] < waist - .003, 1 + gather * (1 - np.abs(d[:, 2])), ease), pin=lambda V: np.where(np.abs(V[:, 2] - waist) < .009, cinch, (V[:, 2] > J["neck"][2] - .012) * pin_neck), bend=bend, soft=soft, sec=2.0); return c


def cap(h, D, hair, look, c0, tilt=-27, high=.062, up=.0):
    """a starched nurse's cap over the hair: a folded band, high in front and low behind, closed above. c0: middle of its lower edge"""
    n = 72; f = np.linspace(0, 2 * np.pi, n, endpoint=False) + np.pi; fr = .5 + .5 * np.cos(f); hh = high * (.36 + .64 * fr ** 1.1); a = np.radians(tilt); R = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); q = (hair - c0) @ R; m = (q[:, 2] > -.012) & (q[:, 2] < .016) & (np.hypot(q[:, 0], q[:, 1]) < .112) & (hair[:, 1] > h.J['head'][1] - .098); an = np.arctan2(q[m, 0], q[m, 1]); k = np.round(an / (2 * np.pi) * n).astype(int) % n; g = np.zeros(n); np.maximum.at(g, k, np.hypot(q[m, 0], q[m, 1])); ok = g > .03; g = np.interp(np.arange(n), np.flatnonzero(ok), g[ok], period=n); g = nd.gaussian_filter1d(nd.maximum_filter1d(g, 9, mode="wrap"), 5, mode="wrap") + .0022; g = np.interp((f % (2 * np.pi)) / (2 * np.pi) * n, np.arange(n + 1), np.r_[g, g[0]]); dome = q[(np.hypot(q[:, 0], q[:, 1]) < .06)][:, 2].max() + .007; tz = lambda k_: np.maximum(hh * .84, dome * (1 - k_ ** 2 * .5))
    row = lambda e, z, s=1.: np.stack([(g * s + e) * np.sin(f), (g * s + e) * np.cos(f), z], 1); V = [row(-.003, 0 * f - .001), row(0, 0 * f), row(.0025, hh * .30), row(.0055, hh * .65), row(.0095, hh - .0008), row(.0088, hh + .0008), row(.0060, hh - .0006), row(.0015, hh * .86)] + [row(0, tz(s) - .0, s) for s in (.90, .74, .55, .33, .02)]; V = np.stack(V); v = np.r_[0, np.cumsum(mm(np.diff(V, axis=0), axis=2).mean(1))]; C = 2 * np.pi * g.mean(); W = np.zeros((V.shape[0] * (n + 1), len(H.BONES))); W[:, H.BI["head"]] = 1; V = V @ R.T + c0; M = np.stack(np.broadcast_arrays(np.linspace(0, C, n + 1)[None], v[:, None]), -1); mid = c0 + R @ np.array([0, 0, .012]); c = T.facing(T.strip_cloth(V, M, "patch", lambda q_: W, closed=True), lambda m_: np.broadcast_to(mid, m_.shape)); c.top = v[5]; D.lay(c, look, 1.); return c


def wound(c, h, R=.047, r=.0175, turns=1.7, dome=.020, n=52, k=9, at=(0, -.103, .064), ax=(0, -.98, .16), box=(.03, .60, .02, .235), seed=2, puff=0.):
    """the flat knot of the model taken off and a wound one put there: a twisted rope of hair, strands along it"""
    P = np.zeros((c.weld.max() + 1, 3)); P[c.weld] = c.V; l = T.connected_components(sp.coo_matrix((np.ones(3 * len(c.F)), (c.fw.ravel(), np.roll(c.fw, 1, 1).ravel())), shape=(len(P),) * 2), False)[1]; z = h.J["head"]; back = [i for i in np.unique(l) if P[l == i][:, 1].mean() < z[1] - .075 and (l == i).sum() > 40]; q = np.isin(l[c.weld][c.F[:, 0]], back)
    if not q.any(): return c
    a, b = c.sub(~q), c.sub(q); m = z + np.asarray(at, float); o_ = a.V - (z + [0, -.015, .060]); a.V = a.V + o_ / mm(o_, axis=1)[:, None] * (puff * H.smooth(a.V[:, 2], z[2] + .035, z[2] + .115))[:, None]; ax = np.asarray(ax, float); ax = ax / mm(ax); e1 = np.array([1., 0, 0]) - ax * ax[0]; e1 /= mm(e1); e2 = np.cross(ax, e1); G = np.random.default_rng(seed)
    t = np.linspace(0, 1, n); an = 2 * np.pi * turns * t + .8; rr = (R - r * .7) * (1 - .86 * t ** .9); ce = m + np.outer(np.cos(an) * rr, e1) + np.outer(np.sin(an) * rr, e2) + np.outer(dome * (1 - (rr / R) ** 1.6) - .004 + .0012 * np.sin(an * 1.7), ax); w = r * (.45 + .55 * np.clip(t / .12, 0, 1) ** .6) * (1 - .22 * t); tg = np.gradient(ce, axis=0); tg /= mm(tg, axis=1)[:, None]; n1 = ax - tg * (tg @ ax)[:, None]; n1 /= mm(n1, axis=1)[:, None]; n2 = np.cross(tg, n1); f = np.linspace(0, 2 * np.pi, k + 1); V = ce[:, None] + w[:, None, None] * (np.cos(f)[None, :, None] * n1[:, None] * .86 + np.sin(f)[None, :, None] * n2[:, None]); V[-1] = V[-1].mean(0); V = np.where(np.arange(k + 1)[None, :, None] == k, V[:, :1], V); s = np.r_[0, np.cumsum(mm(np.diff(ce, axis=0), axis=1))]; tri = lambda x: np.abs((x % 2) - 1); x0, x1, y0, y1 = box; U = np.stack([x0 + (x1 - x0) * tri(f[None] / (2 * np.pi) * .9 + s[:, None] * 3.2), y0 + (y1 - y0) * np.broadcast_to(tri(s / .075)[:, None], V.shape[:2])], -1)
    W = np.zeros(len(H.BONES)); W[H.BI["head"]] = 1; g = T.strip_cloth(V, U, "hair", lambda q_: np.tile(W, (len(q_), 1))); f_ = g.V[g.F]; ctr = np.repeat(ce, k + 1, 0)[g.F].mean(1); g.F = g.F if (np.cross(f_[:, 1] - f_[:, 0], f_[:, 2] - f_[:, 0]) * (f_.mean(1) - ctr)).sum() > 0 else g.F[:, ::-1]; g.U = g.M; o = T.join(a, g); o.tex = c.tex; o.weld = np.unique(np.r_[a.weld, g.weld + a.weld.max() + 1], return_inverse=True)[1]; o.own = np.r_[np.zeros(len(a.V)), np.ones(len(g.V))]; return o


# ---------------------------------------------------------------- the people
def nurse(h, D):
    J = h.J; wz = J["hips"][2] + .105; white = T.cotton(C_("#c3c4bb"), dirt=.30, thread=C_("#8d8d84"), hem=.024); old = stained(white, [(.09, .15, .86, .055), (-.05, .16, .70, .075), (.02, .15, .60, .04), (-.12, .1, .52, .06)], mud=(.50, (.050, .040, .030)))
    pk = (-.125, -.040, J["chest"][2] + .025, J["chest"][2] + .122, 1, .0009); pl = (-.0165, .0165, wz, 9, 1, .0009); zs = lambda q: q
    top = T.shear(T.cut(h, "tee").finer(2), wz); sk = T.flap(top, .575, 1.42, gather=.10, W=lambda v: D.t.skin(v, bones=("hips", "spine1", "thighL", "thighR"))); sl = [T.sleeve(top, s, .062, .006, W=lambda v, s=s: D.t.skin(v, bones=("arm" + s, "fore" + s))) for s in "LR"]; c = T.join(top, sk, *sl); D.fall(c, T.relief(old, [pk, pl, (pk[0] - .001, pk[1] + .001, pk[3] - .020, pk[3] + .001, 1, .0006)]), ease=lambda m, d: np.where(m[:, 2] < wz - .003, 1 + .10 * (1 - np.abs(d[:, 2])), 1.015), pin=lambda V: np.where(np.abs(V[:, 2] - wz) < .009, .8, (V[:, 2] > J["neck"][2] - .012) * .15), bend=2e-4, soft=50, sec=2.0)
    k = T.collar(c, .016, .050, .020, .012, W=like(c)); D.fall(k, white, 1.1, ease=1.0, sec=1.5, grav=9., pin=lambda V: np.where(V[:, 2] > V[:, 2].max() - .016, .8, .10), bend=1e-5, gap=.001, soft=2)
    # apron: a flat cloth hanging from the belt
    g, ct = girth(c, wz - .004); f = np.linspace(-1.15, 1.15, 68); r = g(f) + .008; top = np.stack([ct[0] + r * np.sin(f), ct[1] + r * np.cos(f), np.full(68, wz)], 1); t = np.linspace(0, 1, 64)[:, None, None]; d = np.stack([np.sin(f), np.cos(f), 0 * f], 1); V = top[None] + d[None] * .11 * t ** .8 + np.array([0, .03, 0]) * t - np.array([0, 0, .47]) * t; u = np.r_[0, np.cumsum(mm(np.diff(top, axis=0), axis=1))]; M = np.stack(np.broadcast_arrays(u[None], -t[..., 0] * .47), -1); ap = T.facing(T.strip_cloth(V, M, "cotton", lambda q: D.t.skin(q, bones=("hips", "thighL", "thighR"))), lambda m: m * [0, 0, 1] + ct); smear = [(.10, .22, .70, .050), (.12, .2, .63, .045), (-.11, .22, .72, .045), (-.08, .22, .64, .04), (.0, .24, .50, .09)]
    D.fall(ap, stained(T.cotton(C_("#cfcfc6"), dirt=.28, hem=.020, thread=C_("#8d8d84")), smear, (.050, .022, .012), .72), 1.1, ease=1.0, sec=1.8, pin=lambda V: (V[:, 2] > wz - .010) * .95, bend=2e-4, soft=50)
    rg = waist(h, wz + .002, .0075); cinched(D, [(c, .0055), (ap, .0028)], wz + .002, .042, rg); b, at = belt(c, wz + .002, .042, .0012, W=like(c), ring=rg); D.lay(b, T.cotton(C_("#b9bab1"), hem=.006, dirt=.2), 1.2); D.add(buckle(.046, .048).mv(*at(0, 0, .0022)), "buckle", "#8f8c84", like(c), .26, 1.)
    for zz in np.linspace(J["neck"][2] - .052, wz + .055, 5): p, n = on_front(c, (0, 0, zz), .0010); D.add(turned(button(.0062), n).mv(*p), "button", "#b5b3a8", like(c), .3)
    hr = hair_piece(h, "rehmanpolanski_hair_bun_brown"); cap(h, D, hr.V, band_(T.cotton(C_("#cbccc4"), dirt=.18, hem=.0)), np.array([0, J["head"][1] - .040, J["head"][2] + .118]), tilt=22, high=.054)
    D.lay(shoes(h, "shoes01"), T.photo(1.5, (.95, .93, .87), .55, .40, 1., .16, dirt=.5), .8)


def band_(look):
    """the thin dark line round the cap"""
    def f(p): C, h, r = look(p); q = np.exp(-((p.M[:, 1] - p.cloth.top + .0125) / .0030) ** 8)[:, None] * .9; return C * (1 - q) + np.array([.05, .012, .014]) * q, h, r
    return f


def papa(h, D):
    tr, top = trousers(h, D, T.twill(C_("#3b3732"), C_("#57514a"))); sh = shirt(h, D, T.check(C_("#b7c1c8"), C_("#5b7a94"), C_("#8a3a2c"), .030), top); belted(D, tr, sh, top - .016); D.lay(shoes(h, "shoes04"), T.photo(1.0, (1., .95, .88), 1.05, .38), .7)


def gown(h, D):
    J = h.J; look = stained(printed(T.cotton(C_("#b4c0c2"), dirt=.25, hem=.016, slub=.07)), [(.03, .16, .74, .07)], (.075, .028, .018), .45, mud=(.42, (.042, .032, .022)), wet=.35); tee = T.cut(h, "tee").finer(2); z = tee.V[:, 2].min(); sk = T.flap(tee, z - .27, 1.22, W=lambda v: D.t.skin(v, bones=("hips", "thighL", "thighR", "shinL", "shinR"))); c = T.join(tee, sk); ax = J["chest"][1]
    arm = c.W[:, T.ARM].sum(1); k = np.clip((J["neck"][2] - .06 - c.V[:, 2]) / .20, 0, 1) * (1 - arm); c.V[:, :2] = c.V[:, :2] + (c.V[:, :2] - [0, ax]) * (.16 * k)[:, None]                                # cut wide
    D.fall(c, look, ease=lambda m, d: 1.02 + .10 * (1 - np.abs(d[:, 2])) * (m[:, 2] < J["neck"][2] - .08), pin=lambda V: (V[:, 2] > J["neck"][2] - .010) * .25, bend=3e-4, soft=40, sec=2.4)


def wristband(h, D):
    """what a hospital puts round the wrist of a mother"""
    a, b = h.J["foreL"], h.J["handL"]; d = (b - a) / mm(b - a); c = b - d * .012; B = h.pick("body"); q = B.V - c; t = q @ d; m = (np.abs(t) < .006) & (mm(q, axis=1) < .06); x = np.cross(d, [0, 0, 1.]); x /= mm(x); y = np.cross(d, x); n = 40; f = np.linspace(0, 2 * np.pi, n + 1); an = np.arctan2(q[m] @ y, q[m] @ x) % (2 * np.pi); r = mm(q[m] - np.outer(t[m], d), axis=1); k = np.argsort(an); r = np.interp(f, an[k], nd.gaussian_filter1d(r[k], 1, mode="wrap"), period=2 * np.pi) + .0022; r[-1] = r[0]; w = .0105; ring = lambda e, s: c + d * s + (r + e)[:, None] * (np.cos(f)[:, None] * x + np.sin(f)[:, None] * y); V = np.stack([ring(0, -w), ring(.0006, -w), ring(.0006, w), ring(0, w)]); up = np.argmax([(np.cos(t_) * x + np.sin(t_) * y) @ np.array([-.4, .5, .75]) for t_ in f]); u = ((f - f[up] + np.pi) % (2 * np.pi)) / (2 * np.pi); u = np.clip((u - .5) / .62 + .5, 0, 1); U = np.stack(np.broadcast_arrays(1 - u[None], np.array([.74, .75, .98, .99])[:, None]), -1); g = T.strip_cloth(V, U, "band"); g = T.facing(g, lambda m_: c + np.outer((m_ - c) @ d, d)); z = np.zeros_like(g.V); W = np.zeros((len(g.V), len(H.BONES))); W[:, H.BI["foreL"]] = 1
    return [dict(V=g.V, F=g.F, N=H.normals(g.V, g.F, g.weld), U=cell(g.M, "print"), J=z, B=z, S=z, W=wide(W), I=np.zeros(len(z)))]


def band_print():
    from PIL import ImageDraw, ImageFont; im = Image.new("RGB", (512, 512), (214, 214, 208)); d = ImageDraw.Draw(im); F = ImageFont.truetype(next(p for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf") if os.path.exists(p)), 44); d.text((22, 10), "NAAM: MAA", (40, 44, 70), F); d.text((22, 66), "2:15  BED 7", (40, 44, 70), F); d.line([(0, 124), (512, 124)], (120, 150, 170), 3); a = np.asarray(im); f = np.zeros_like(a); f[...] = (128, 128, 255); o = np.zeros_like(a); o[...] = (255, 96, 0); return a, f, o


# ---- everybody else
def nothing(h, D): pass


def one(b): return lambda V: np.eye(len(H.BONES))[np.full(len(V), H.BI[b])]


def halfpants(h, D, look, z=None, flare=.55, ease=1.05):
    """what every boy wore: wide, down to the knee"""
    c = T.cut(h, "trousers").finer(2); top = c.V[:, 2].max(); kn = h.J["shinL"][2] if z is None else z; c = T.shear(c, kn); hp = h.J["thighL"][2]; g = np.clip((hp - c.V[:, 2]) / (hp - kn), 0, 1)[:, None]; ax = np.where(c.V[:, :1] < 0, h.J["shinL"][:1], h.J["shinR"][:1]); ay = h.J["shinL"][1]; c.V[:, :2] += (c.V[:, :2] - np.c_[ax, np.full(len(ax), ay)]) * g * flare; D.fall(c, look, ease=ease, pin=lambda V: (V[:, 2] > top - .03) * .9, bend=2e-4); return c, top


def tee(h, D, look, ease=1.05, part="tee", neck=.2, bend=2e-4, sleeves=0., **k):
    J = h.J; c = T.cut(h, part).finer(2); c = T.join(c, *[T.sleeve(c, s, sleeves, .004, W=lambda v, s=s: D.t.skin(v, bones=("arm" + s, "fore" + s))) for s in "LR"]) if sleeves else c; return D.fall(c, look, ease=ease, pin=lambda V: (V[:, 2] > J["neck"][2] - .010) * neck, bend=bend, **k)


def striped(look, bands, pitch, z0=0.):
    """broad stripes across: bands = (from, to, colour) in parts of the pitch"""
    def f(p):
        C, h, r = look(p); q = ((p.V[:, 2] - z0) / pitch) % 1
        for a, b, c in bands: k = (T.step(q, a - .01, a + .01) * T.step(-q, -b - .01, -b + .01) * .92)[:, None]; C = C * (1 - k) + np.asarray(C_(c)) * k
        return C, h, r
    return f


def bordered(look, col="#6d1220", gold="#a07a2c", w=.045):
    """the woven border of a sari"""
    def f(p):
        C, h, r = look(p); e = p.hem; k = T.step(-e, -w - .0006, -w + .0006)[:, None]; C = C * (1 - .95 * k) + np.asarray(C_(col)) * .95 * k; u = p.M[:, 1]
        for a, b in ((.004, .0065), (w - .010, w - .006), (w * .42, w * .46)): q = (T.step(e, a - .0004, a + .0004) * T.step(-e, -b - .0004, -b + .0004))[:, None]; C = C * (1 - q) + np.asarray(C_(gold)) * q; r = r - .35 * q[:, 0]
        m = np.abs(((u / .021) % 1) - .5) * 2; d = np.abs(e - w * .66) / (w * .11); q = (T.step(1 - m * .9 - d, .0, .12) * k[:, 0])[:, None]; C = C * (1 - q) + np.asarray(C_(gold)) * q; return C, h, r - .30 * q[:, 0]
    return f


def boodha(h, D):
    """Muskin, forty years later. the red sweater is finished"""
    J = h.J; tr, top = trousers(h, D, T.twill(C_("#47443f"), C_("#625d55")), 1.05); sh = shirt(h, D, T.cotton(C_("#b8b29d"), dirt=.18), top, open_=.040, strip=False)
    sw = tee(h, D, T.knit(C_("#7a0f0f"), worn=.75), 1.09, "longtee", .25, 5e-4, th=.0065, gap=.006, soft=30); under(D, sh, [sw]); D.lay(shoes(h, "shoes01"), T.photo(1., (1., .92, .84), 1.05, .42, dirt=.3), .7)


def boy9(h, D):
    b, top = halfpants(h, D, T.twill(C_("#3c3a30"), C_("#5a5646"), dirt=.35)); t = tee(h, D, striped(T.cotton(C_("#8f8a78"), dirt=.45, hem=.014), [(.0, .38, "#33505c")], .062), 1.06); under(D, b, [t]); D.lay(shoes(h, "shoes04"), T.photo(1.3, (1., .9, .78), .9, .55, dirt=.7), .6)


def girl8(h, D):
    J = h.J; w = J["hips"][2] + .075; hem = J["shinL"][2] - .055; white = T.cotton(C_("#c4bfae"), dirt=.35, hem=.010); c = dress(h, D, flowers(T.cotton(C_("#a98a46"), dirt=.35, hem=.018), .036, (.36, .07, .06), (.50, .42, .22)), w, w - hem, 1.95, .28, ease=1.05); k = T.collar(c, .010, .034, .006, .010, W=like(c)); D.fall(k, white, 1.1, ease=1., sec=1.4, grav=9., pin=lambda V: np.where(V[:, 2] > V[:, 2].max() - .011, .8, .10), bend=1e-5, gap=.001, soft=2)
    rg = waist(h, w, .0070); cinched(D, [(c, .003)], w, .022, rg); b, at = belt(c, w, .022, .0012, W=like(c), ring=rg); D.lay(b, T.cotton(C_("#7c2a22"), hem=.004, dirt=.2), 1.1); D.lay(shoes(h, "shoes03"), T.photo(1., (1., .97, .92), 1., .40, .6, dirt=.4), .7)


def boy6(h, D):
    b, top = halfpants(h, D, T.twill(C_("#2a3440"), C_("#4a5866"), dirt=.35)); s = shirt(h, D, T.check(C_("#a9a08c"), C_("#5d6a48"), C_("#7a3b28"), .024, dirt=.35), top, .035, tuck=False, buttons="#c9c2ac"); under(D, b, [s])


def girl10(h, D):
    J = h.J; tr, top = trousers(h, D, T.cotton(C_("#a7a08c"), dirt=.35), 1.10); t = T.cut(h, "tee").finer(2); z = t.V[:, 2].min(); L = z - (J["shinL"][2] - .02); sk = T.flap(t, L, 1.32, W=lambda v: D.t.skin(v, bones=("hips", "thighL", "thighR", "shinL", "shinR"))); sl = [T.sleeve(t, s, .10, .004, W=lambda v, s=s: D.t.skin(v, bones=("arm" + s, "fore" + s))) for s in "LR"]
    c = T.join(t, sk, *sl); D.fall(c, flowers(T.cotton(C_("#7b3a30"), dirt=.30, hem=.020), .055, (.42, .33, .20), (.20, .05, .04), .8, .20), ease=1.05, pin=lambda V: (V[:, 2] > J["neck"][2] - .010) * .2, bend=2e-4, sec=2.); under(D, tr, [c]); D.lay(shoes(h, "shoes03"), T.photo(1., (1., .9, .8), 1., .45, .8, dirt=.4), .7)


def chhota(h, D):
    """seven years old, on the red cycle"""
    b, top = halfpants(h, D, T.twill(C_("#2d4058"), C_("#5d738c"))); t = tee(h, D, striped(T.cotton(C_("#c2b48a"), hem=.014), [(.0, .16, "#7d2018"), (.30, .36, "#7d2018")], .115, .02), 1.06); under(D, b, [t]); D.lay(shoes(h, "shoes04"), T.photo(1.6, (.98, .96, .9), .7, .45, 1., .10), .6)


def lady50(h, D):
    """1950s: the good dress, for one evening"""
    J = h.J; w = J["hips"][2] + .10; hem = J["shinL"][2] - .17; c = dress(h, D, flowers(T.cotton(C_("#2c4a48"), dirt=.30, hem=.030), .085, (.50, .30, .26), (.46, .38, .20), .85, .33), w, w - hem, 2.35, .30, ease=1.03, bend=1.5e-4); k = T.collar(c, .012, .060, .020, .030, W=like(c)); D.fall(k, T.cotton(C_("#b9b4a4"), dirt=.35, hem=.012), 1.1, ease=1., sec=1.5, grav=9., pin=lambda V: np.where(V[:, 2] > V[:, 2].max() - .013, .8, .10), bend=1e-5, gap=.001, soft=2)
    rg = waist(h, w, .0075); cinched(D, [(c, .003)], w, .036, rg); b, at = belt(c, w, .036, .0012, W=like(c), ring=rg); D.lay(b, T.leather(C_("#141210")), 1.2); D.add(buckle(.040, .042).mv(*at(0, 0, .0022)), "buckle", "#a08c5a", like(c), .28, 1.); D.lay(shoes(h, "shoes04"), T.photo(1., (1., .95, .9), 1.05, .30), .6)
    z0 = J["neck"][2] + .030; g, ct = girth(h.pick("body"), z0, .010, 96, .10)
    for a in np.linspace(0, 2 * np.pi, 46, endpoint=False): P = ct * [1, 1, 0] + np.array([np.sin(a), np.cos(a), 0]) * (g(a) + .0025) + [0, 0, z0 - .016 * np.cos(a)]; D.add(ball(.0037, 6, 5).mv(*P), "pearl", "#c9bfa6", one("neck"), .22)


def man70(h, D):
    """1970s: everything wide"""
    tr, top = trousers(h, D, T.twill(C_("#4a2f1c"), C_("#6d4a2e"), dirt=.25), 1.03, flare=1.05); sh = shirt(h, D, T.stripes(C_("#b08a4c"), C_("#5b2a14"), .021, .5, dirt=.25), top, .115, buttons="#3a2416"); belted(D, tr, sh, top - .016, "#20130b", "#b09a5e", .046); D.lay(shoes(h, "shoes01"), T.photo(1., (1., .85, .7), 1., .36), .7)


def boy90(h, D):
    """1990s: one minute, he said"""
    j = T.cut(h, "jeans").finer(2); top = j.V[:, 2].max(); D.fall(j, T.twill(C_("#22303f"), C_("#8494a3"), dirt=.25), ease=1.05, pin=lambda V: (V[:, 2] > top - .035) * .9, bend=3e-4); t = tee(h, D, T.cotton(C_("#a9a496"), dirt=.3), 1.04); jk = T.cut(h, "jacket").finer(1); D.fall(jk, T.twill(C_("#39506a"), C_("#a9b6c2"), dirt=.30, wear=.7), 1.1, ease=1.03, pin=lambda V: (V[:, 2] > h.J["neck"][2] - .02) * .5, bend=8e-4, th=.006, gap=.006, soft=20); under(D, t, [jk]); under(D, j, [jk]); D.lay(shoes(h, "shoes03"), T.photo(1.2, (.95, .95, 1.), .9, .5, 1., .05, dirt=.4), .7)


def sari_maa(h, D, bl_="#5e1420", silk_="#b07a24", bd_="#6d1220", beads=True):
    """at the table, in the evening, everything clean"""
    J = h.J; w = J["hips"][2] + .085; red = T.cotton(C_(bl_), hem=.010); silk = T.cotton(C_(silk_), slub=.05, hem=0.); bl = T.shear(T.cut(h, "tee").finer(2), w - .055); top_ = T.shear(T.cut(h, "tee").finer(2), w); bl = T.join(bl, *[T.sleeve(bl, s, .055, .002, W=lambda v, s=s: D.t.skin(v, bones=("arm" + s, "fore" + s))) for s in "LR"]); D.fall(bl, bordered(red, bl_, w=.022), ease=1.0, pin=lambda V: np.where(V[:, 2] > J["neck"][2] - .010, .2, (V[:, 2] < w + .01) * .8), bend=2e-4)
    sk = T.flap(top_, w - .035, 1.36, gather=.06, W=lambda v: D.t.skin(v, bones=("hips", "thighL", "thighR", "shinL", "shinR"))); D.fall(sk, bordered(silk, bd_), ease=1.0, sec=2.2, pin=lambda V: (V[:, 2] > w - .012) * .95, bend=2e-4, soft=50)
    # over the breast to the left shoulder and down the back
    cz, nz = J["chest"][2], J["neck"][2]; way = np.array([[.150, -.045, w + .030], [.125, .075, w + .040], [.050, .135, w + .085], [-.020, .150, cz - .015], [-.070, .125, cz + .070], [-.098, .065, nz - .022], [-.106, -.005, nz + .008], [-.106, -.075, nz - .030], [-.100, -.120, cz + .055], [-.095, -.140, cz - .06], [-.090, -.150, w + .06], [-.088, -.160, w - .10]]); hw = np.array([.105, .115, .135, .125, .092, .062, .052, .056, .066, .080, .095, .105]); s = np.r_[0, np.cumsum(mm(np.diff(way, axis=0), axis=1))]; n = 150; u = np.linspace(0, s[-1], n); from scipy.interpolate import PchipInterpolator as PI; C = PI(s, way)(u); hw = PI(s, hw)(u); tg = np.gradient(C, axis=0); tg /= mm(tg, axis=1)[:, None]; e = np.stack([tg[:, 2], 0 * u, -tg[:, 0]], 1); over = np.clip((u - s[4]) / (s[5] - s[4]), 0, 1)[:, None]; e = e / np.maximum(mm(e, axis=1), 1e-6)[:, None]; e = e * (1 - over) + np.array([1., 0, 0]) * over; e /= mm(e, axis=1)[:, None]; e[0:1] = e[1:2]; m = 34; x = np.linspace(-1, 1, m); body = cKDTree(np.r_[bl.V, h.pick("body").V]); src = np.r_[bl.V, h.pick("body").V]; nb = np.r_[H.normals(bl.V, bl.F, bl.weld), H.normals(h.pick("body").V, h.pick("body").F, h.pick("body").weld)]; V = C[:, None] + e[:, None] * (hw[:, None] * x[None])[..., None]
    for _ in range(3): d, i = body.query(V.reshape(-1, 3), 6); nn = nb[i].mean(1); nn /= np.maximum(mm(nn, axis=1), 1e-6)[:, None]; h_ = ((V.reshape(-1, 3) - src[i].mean(1)) * nn).sum(1); V = (V.reshape(-1, 3) + nn * np.clip(.011 - h_, 0, .05)[:, None]).reshape(V.shape); V = nd.gaussian_filter(V, (1.5, 1.2, 0), mode="nearest")
    V = V + (np.cross(tg, e)[:, None] * (.0045 * np.cos(np.pi * 5 * (x[None] + 1)) * np.clip(1.6 - hw[:, None] / .075, .15, 1))[..., None]); lu = np.r_[0, np.cumsum(mm(np.diff(V[:, m // 2], axis=0), axis=1))]; lx = np.r_[0, np.cumsum(np.full(m - 1, 1.))] / (m - 1) - .5; M = np.stack([lx[None] * (2 * hw[:, None]) * 1.10, np.broadcast_to(lu[:, None], (n, m))], -1); pl = T.facing(T.strip_cloth(V, M, "cotton", lambda q: D.t.skin(q, bones=("hips", "spine1", "spine2", "chest"))), lambda q: q * [0, 0, 1] + [0, -.01, 0]); sh_ = way[6]; D.fall(pl, bordered(silk, bd_), 1.2, ease=1.04, sec=2.2, pin=lambda V: np.maximum(np.exp(-(mm(V - sh_, axis=1) / .055) ** 4) * .9, (V[:, 0] > .13) * .8), bend=1.5e-4, gap=.004, soft=6)
    # gold and glass
    for s_ in "LR":
        for k, (col, off) in enumerate((("#7d0f16", .020), ("#a8791f", .027), ("#7d0f16", .034), ("#a8791f", .041))): D.add(bangle(h, s_, off), "bangle" + str(k % 2), col, one("fore" + s_), .22, .0 if k % 2 == 0 else 1.)
        sg = -1 if s_ == "L" else 1; b0 = h.pick("body"); e_ = b0.V[(b0.A[:, 1] > .6) & (b0.V[:, 0] * sg > .02)]; ear = e_[e_[:, 2].argmin()] + [sg * .0035, .001, .0050]; D.add(ball(.0046, 8, 6).mv(*ear), "gold", "#b98a2e", one("head"), .22, 1.); D.add(lathe([(.0004, .0), (.0052, -.004), (.0066, -.011), (.0062, -.0125), (.0002, -.012)], 10).mv(*(ear + [0, 0, -.005])), "gold", "#b98a2e", one("head"), .22, 1.)
    b_ = bl.V[(np.abs(bl.V[:, 0]) < .02) & (bl.V[:, 1] > .02)]
    if not beads: return
    for t_ in np.linspace(-1, 1, 41): x_ = t_ * .068; zz = nz - .012 - .098 * (1 - abs(t_) ** 1.7); P, n_ = on_front(bl, (x_, 0, zz), .0022); D.add(ball(.0023, 5, 4).mv(*P), "bead", "#0d0a0a", like(bl), .30)
    P, n_ = on_front(bl, (0, 0, nz - .114), .0030); D.add(ball(.0068, 8, 6).sc(1, .35, 1).mv(*P), "gold", "#b98a2e", like(bl), .22, 1.)


def bangle(h, s, off, wire=.0015, n=28, k=6):
    a, b = h.J["fore" + s], h.J["hand" + s]; d = (b - a) / mm(b - a); c = b - d * off; B = h.pick("body"); q = B.V - c; t = q @ d; m = (np.abs(t) < .008) & (mm(q, axis=1) < .06); c = c + (q[m] - np.outer(t[m], d)).mean(0); w = B.V[m] - c; r = mm(w - np.outer(w @ d, d), axis=1).max() + .0028; x = np.cross(d, [0, 0, 1.]); x /= mm(x); y = np.cross(d, x); f = np.linspace(0, 2 * np.pi, n, endpoint=False); return tube(c + np.array([0, 0, -.0018]) + r * (np.cos(f)[:, None] * x + np.sin(f)[:, None] * y), wire, k, "gold", closed=True)


def rainproof(col, wet=.75, inner=None, **k):
    """waxed cotton that has stood in the rain: streaks run down, folds shine, drops hang on it"""
    def f(p):
        C = np.asarray(col)[None] * (1 + .05 * p.f(.0014, .05, 1) + .05 * p.f(.05, .0014, 2) + .16 * p.n(70, 4) + .10 * p.n(16, 5))[:, None]; h = .00005 * (p.f(.0011, .03, 5) + p.f(.03, .0011, 6)); C, h, r = T.common(p, C, h, np.full(len(p.V), .60), **k)
        run = T.step(p.f(.011, .17, 9) + .35 * p.n(45, 10), .10, .65) * wet; C = C * (1 - .38 * run)[:, None]; r = r - .17 * run - .08 * wet; d = T.step(p.n(4.6, 11) + .35 * p.n(60, 12), .62, .80) * wet; return C, h + .00022 * d, np.clip(r - .24 * d, .10, 1)
    return f


def hood(c, zn, L=.215, stand=.030, rows=9, W=None, front=2.35):
    """a hood that lies on the back: up out of the neck seam, over, down between the shoulders and back up again with its open rim"""
    P = max((q[1][q[0]] for q in [T.ring(c, lambda P: -len(P))]), key=len); P = P[P[:, 2] > zn]; ctr = np.r_[(P[:, :2].min(0) + P[:, :2].max(0)) / 2, 0]; an = np.arctan2(P[:, 0] - ctr[0], -(P[:, 1] - ctr[1])); m = np.abs(an) < front; P, an = P[m], an[m]; k = np.argsort(an); P, an = P[k], an[k]; n = 84; q = np.linspace(an[0], an[-1], n); R = np.stack([np.interp(q, an, P[:, i]) for i in range(3)], 1); R = nd.gaussian_filter1d(R, 3.0, axis=0, mode="nearest"); u = np.r_[0, np.cumsum(mm(np.diff(R, axis=0), axis=1))]; C = u[-1]; d = (R - ctr) * [1, 1, 0]; d /= mm(d, axis=1)[:, None]      # the edge of the jacket that goes round the neck, from one side of the opening to the other
    e = np.minimum(u - u[0], u[-1] - u) / (C / 2); b = H.smooth(e, .16, .86); z = np.array([0, 0, 1.]); back = np.array([0, -1., 0]); d = d * (1 - .55 * b)[:, None] + back * (.55 * b)[:, None]; d /= mm(d, axis=1)[:, None]; w = 1 + .16 * np.sin(np.linspace(-1, 1, n) * 11) * (1 - b) * .5; st = stand * (.45 + .55 * H.smooth(e, 0, .22)); La = (.036 + (L - .036) * b ** 1.35) * w; Lb = La * (.78 + .10 * b) + .012; puff = .012 + .046 * b
    q = lambda out, up: R + d * np.asarray(out)[:, None] + z * np.asarray(up)[:, None]; V = [q(0 * st - .002, 0 * st), q(0 * st + .003, st * .6), q(0 * st + .010, st * 1.02), q(0 * st + .021, st * 1.12)]; sl = .10 + .30 * b
    for t in np.linspace(.10, 1, rows): V.append(q(.028 + La * t * sl + .006 * np.sin(np.pi * t), st * (1 - t) * 1.0 - La * t))
    lo = V[-1]; V.append(lo + d * (puff * .55)[:, None] - z * .008)
    for t in np.linspace(.12, 1, rows): V.append(lo + d * (puff * (1. - .30 * t) + .020 * np.sin(np.pi * t) * b - Lb * t * sl * .72)[:, None] + z * (Lb * t)[:, None])
    r = V[-1]; V.append(r - d * .010 - z * .004); V = np.array(V); g = np.random.default_rng(4); nz = nd.gaussian_filter(g.normal(size=V.shape[:2]), (2.2, 5.)); nz /= np.abs(nz).max(); amp = np.r_[0, 0, .15, .4, np.full(len(V) - 4, 1.)][:, None]; V = V + d[None] * (nz * amp * .0095)[..., None]
    v = np.r_[0, np.cumsum(mm(np.diff(V, axis=0), axis=2).mean(1))]; return T.strip_cloth(V, np.stack([np.broadcast_to(u, V.shape[:2]), np.broadcast_to(-v[:, None], V.shape[:2])], -1), "cotton", W or like(c))


WET = [(-12, 74, -20, 46, 8), (-3, 76, -8, 38, -6), (9, 76, 12, 50, 7), (20, 73, 30, 44, -8), (30, 68, 44, 36, 6), (-26, 70, -38, 40, -7)]      # locks the rain has stuck to his forehead


def muskin(h, D):
    """as he came in out of the rain: the wet jacket whose sleeves one sees all night"""
    J = h.J; j = T.cut(h, "jeans").finer(2); top = j.V[:, 2].max(); D.fall(j, stained(T.twill(C_("#1a202b"), C_("#46505e"), dirt=.25), (), mud=(.26, (.035, .026, .018)), wet=.7), ease=1.05, pin=lambda V: (V[:, 2] > top - .035) * .9, bend=3e-4)
    t = tee(h, D, stained(T.cotton(C_("#74736a"), dirt=.22, hem=.016), (), wet=.45), 1.05); navy = rainproof(C_("#1c2638"), dirt=.18, wear=.6, hem=.020, thread=C_("#33415a")); jk = T.cut(h, "jacket").finer(1); D.fall(jk, navy, 1.2, ease=1.045, pin=lambda V: (V[:, 2] > J["neck"][2] - .02) * .5, bend=7e-4, th=.006, gap=.006, soft=20)
    hd = hood(jk, J["neck"][2] - .045); D.lay(hd, navy, .9); under(D, t, [jk]); under(D, j, [jk]); D.lay(shoes(h, "shoes03"), T.photo(1.0, (.62, .60, .58), 1.0, .40, 1., .02, dirt=.5), .7)
    g_ = np.concatenate([t.V, jk.V])
    for s, L in ((-1, .098), (1, .130)):                                                                  # the cord of the hood
        e = hd.V[np.argmin(mm(hd.V - (np.array([s * .055, .12, J["neck"][2] + .01])), axis=1))]; pts = []
        for q in np.linspace(0, L, 10): x, z = e[0] + s * -.004 + .003 * np.sin(q * 60 + s), e[2] - q; m = (np.abs(g_[:, 0] - x) < .012) & (np.abs(g_[:, 2] - z) < .012); pts.append([x, max(g_[m][:, 1].max() if m.any() else e[1], e[1] - .02) + .004, z])
        pts = nd.gaussian_filter1d(np.array(pts), 1.0, axis=0, mode="nearest"); D.add(tube(pts, .0021, 5, "cord"), "cord", "#8d8a80", like(t), .7); D.add(tube(np.array([pts[-1], pts[-1] - [0, 0, .011]]), .0030, 6, "tip"), "tip", "#9a958a", like(t), .3, 1.)


SOFT = {"head/head-oval": .6, "chin/chin-width": -.5, "chin/chin-jaw-drop": -.4, "mouth/mouth-lowerlip-volume": .45, "mouth/mouth-upperlip-volume": .45, "nose/nose-scale-horiz": -.4, "eyes/eye-scale": .4}      # his mother's face
WHO = dict(
    nurse=dict(sway=(1.0, .42), h=dict(gender=0, age=44, weight=.36, muscle=.42, height=1.79, seed=71), tone=.30, faceless=True, pose="nStand", skin=dict(age=30, brow=0., beard=0., scalp="short", extra=dict(pale=.75, veins=.07, circles=0.)), hand=dict(extra=dict(pale=.75, veins=.16)), stockings=(196, 193, 182), channels=dict(J=dict(jawOpen=1.), S=dict(smile=1.)), dress=nurse, hair=[dict(name="rehmanpolanski_hair_bun_brown", tex="bun", cut=wound)]),
    papa=dict(h=dict(gender=1, age=41, weight=.56, muscle=.42, height=1.74, seed=215, vary=1.25), tone=.52, gray=.06, skin=dict(age=41, beard=.30, scalp="short", extra=dict(circles=.35, blush=.0)), hand=dict(), eye=dict(age=41, red=.15), teeth=dict(age=41, dirt=.05), base={"smile": .30, "wide": .05}, dress=papa, hair=[dict(name="short04")], fur=[lambda m, V, N: moustache(m, V, N, 950, half=25.5, thick=1.35, L=.0088, wid=.00028), lambda m, V, N: brows(m, V, N, 460, 1.05, wid=.00024)]),
    maa=dict(sway=(.95, .18, .0), h=dict(gender=0, age=31, weight=.44, muscle=.38, height=1.64, seed=627, cup=.45, targets=SOFT), tone=.44, pose="mGlass", skin=dict(age=31, scalp="short", extra=dict(pale=.62, circles=.95, veins=.18, wet=.55, dirt=.10, blush=.2)), hand=dict(extra=dict(pale=.55, veins=.35, wet=.5, dirt=.25)), eye=dict(age=31, red=.85), teeth=dict(age=31, dirt=.05), base={"browUp": .30, "cry": .35, "wide": .20}, scream=.013, channels=dict(J=dict(jawOpen=1.1, browUp=.4, wide=.95), S=dict(smile=.45, wide=.2)), fur=[lambda m, V, N: brows(m, V, N, 380, .8), lambda m, V, N: loose(m, V, N, [(-16, 70, -58, -46, -10), (-30, 66, -30, -20, -14), (6, 72, 52, -66, 16), (24, 68, 66, -30, 8), (38, 62, 40, 6, 10), (-44, 56, -76, -70, -6), (-6, 74, 12, 10, 9), (52, 50, 80, -78, 4)])], dress=gown, sew=wristband, print=band_print, hair=[dict(name="long01", tex="long", swing=.45, down=True, tips=.16, fall=lambda h, c, body: dict(ease=1.0, sec=1.6, pin=lambda V: np.clip((V[:, 2] - h.J["neck"][2] - .02) / .05, 0, 1), bend=3e-5, gap=.004, even=0, soft=0, th=.0025, skin=.005))]),
    boodha=dict(h=dict(gender=1, age=74, weight=.44, muscle=.26, height=1.69, seed=215), tone=.50, gray=.93, skin=dict(age=74, beard=.55, scalp="short", extra=dict(circles=.35, blush=.0)), hand=dict(), eye=dict(age=74, red=.35), teeth=dict(age=74, dirt=.35), base={"smileL": .22, "wide": .0}, channels=dict(J=dict(jawOpen=.75), S=dict(smile=.7)), dress=boodha, haircol=(.42, .40, .37), hairold=.9, hair=[dict(name="short04")], fur=[lambda m, V, N: beard(m, V, N, 1000, .010), lambda m, V, N: moustache(m, V, N, 520, half=27, thick=1.5, L=.0100, wid=.00032), lambda m, V, N: brows(m, V, N, 420, 1.35, 1.25, wid=.00026)]),
    boy9=dict(h=dict(gender=1, age=9, weight=.42, muscle=.40, height=1.30, seed=311), tone=.56, skin=dict(age=9, brow=.9, scalp="short", extra=dict(pale=.42, circles=.65, dirt=.35)), hand=dict(extra=dict(pale=.40, dirt=.55)), eye=dict(age=9, red=.25), teeth=dict(age=9, dirt=.1), base={"smile": .10, "browUp": .15}, dress=boy9, hair=[dict(name="culturalibre_hair_05", tex="bob", like=True, cut=combed)], fur=[lambda m, V, N: brows(m, V, N, 240, .7, .75)]),
    girl8=dict(sway=(.72, .30, .22), h=dict(gender=0, age=8, weight=.40, muscle=.38, height=1.24, seed=322), tone=.42, skin=dict(age=8, brow=.8, scalp="short", extra=dict(pale=.45, circles=.65, dirt=.25)), hand=dict(extra=dict(pale=.40, dirt=.40)), eye=dict(age=8, red=.25), teeth=dict(age=8, dirt=.1), base={"smile": .12, "browUp": .10}, dress=girl8, hair=[dict(name="elvs_double_mh_braid", tex="braid", raw=True, swing=.35)], fur=[lambda m, V, N: brows(m, V, N, 200, .55, .7)]),
    boy6=dict(h=dict(gender=1, age=6, weight=.46, muscle=.38, height=1.12, seed=333), tone=.62, skin=dict(age=6, brow=.85, scalp="short", extra=dict(pale=.40, circles=.60, dirt=.40)), hand=dict(extra=dict(pale=.35, dirt=.55)), eye=dict(age=6, red=.25), teeth=dict(age=6, dirt=.1), base={"browUp": .35, "wide": .15}, dress=boy6, hair=[dict(name="culturalibre_hair_02", tex="k6")], fur=[lambda m, V, N: brows(m, V, N, 180, .6, .7)]),
    girl10=dict(sway=(.80, .36, .28), h=dict(gender=0, age=10, weight=.40, muscle=.38, height=1.36, seed=344), tone=.50, skin=dict(age=10, brow=.8, scalp="short", extra=dict(pale=.45, circles=.70, dirt=.25)), hand=dict(extra=dict(pale=.40, dirt=.40)), eye=dict(age=10, red=.25), teeth=dict(age=10, dirt=.1), base={"smileL": .15}, dress=girl10, hair=[dict(name="toigo_blunt_bob_with_bangs", tex="bob", down=True)], fur=[lambda m, V, N: brows(m, V, N, 200, .55, .75)]),
    chhota=dict(h=dict(gender=1, age=7, weight=.42, muscle=.40, height=1.19, seed=215), tone=.44, skin=dict(age=7, brow=.95, scalp="short", extra=dict(blush=.15)), hand=dict(), eye=dict(age=7, red=.05), teeth=dict(age=7, dirt=.0), base={"smile": .25, "wide": .10}, dress=chhota, hair=[dict(name="short02", tex="k7")], fur=[lambda m, V, N: brows(m, V, N, 220, .7, .75)]),
    lady50=dict(sway=(1.0, .33, .20), h=dict(gender=0, age=38, weight=.45, muscle=.38, height=1.65, seed=411), tone=.28, skin=dict(age=42, brow=.7, scalp="short", extra=dict(pale=.88, circles=.85, veins=.25)), hand=dict(extra=dict(pale=.8, veins=.2)), eye=dict(age=42, red=.6, milky=.5), teeth=dict(age=50, dirt=.4), base={"smile": .55, "wide": .30}, channels=dict(J=dict(jawOpen=.95), S=dict(smile=1.0, sneer=.12, wide=.5)), dress=lady50, hair=[dict(name="toigo_curled_under_bob", tex="bob", down=True)], fur=[lambda m, V, N: brows(m, V, N, 240, .5, .8)]),
    man70=dict(h=dict(gender=1, age=35, weight=.48, muscle=.45, height=1.78, seed=422), tone=.62, skin=dict(age=38, beard=.45, scalp="short", extra=dict(pale=.80, circles=.85, veins=.2)), hand=dict(extra=dict(pale=.7, veins=.2)), eye=dict(age=38, red=.6, milky=.5), teeth=dict(age=45, dirt=.45), base={"smile": .55, "wide": .30}, channels=dict(J=dict(jawOpen=.95), S=dict(smile=1.0, sneer=.12, wide=.5)), dress=man70, hair=[dict(name="afro01", tex="afro", flat=True)], fur=[lambda m, V, N: moustache(m, V, N, 950, half=30, thick=1.7, L=.0110, wid=.00030), lambda m, V, N: brows(m, V, N, 460, 1.15, wid=.00024)]),
    boy90=dict(h=dict(gender=1, age=22, weight=.40, muscle=.42, height=1.76, seed=433), tone=.50, skin=dict(age=24, beard=.2, scalp="short", extra=dict(pale=.85, circles=.85, veins=.25)), hand=dict(extra=dict(pale=.75, veins=.2)), eye=dict(age=24, red=.6, milky=.5), teeth=dict(age=26, dirt=.3), base={"smile": .55, "wide": .30}, channels=dict(J=dict(jawOpen=.95), S=dict(smile=1.0, sneer=.12, wide=.5)), dress=boy90, hair=[dict(name="culturalibre_hair_02", tex="k6")], fur=[lambda m, V, N: brows(m, V, N, 420, .9)]),
    dadit=dict(h=dict(gender=0, age=84, weight=.22, muscle=.30, height=1.56, seed=407, firm=.12, cup=.3, targets={"cheek/cheek-volume": -.45, "cheek/cheek-bones": .55, "cheek/cheek-inner": -.3, "head/head-fat": -.45, "chin/chin-prognathism": .25, "mouth/mouth-scale-depth": -.35, "neck/neck-scale-horiz": -.45, "nose/nose-hump": .4, "nose/nose-point": -.3, "measure/measure-shoulder-dist": -.35}), tone=.44, gray=.95, pose="gSit", skin=dict(age=84, scalp="short", extra=dict(blush=.12)), hand=dict(), eye=dict(age=84, red=.12), teeth=dict(age=80, dirt=.25), base={"smile": .60, "wide": -.10}, channels=dict(J=dict(jawOpen=.75), S=dict(smile=.5)), dress=lambda h, D: sari_maa(h, D, "#6e1f1c", "#cbbf9f", "#7a1d1c", beads=False), hair=[dict(name="rehmanpolanski_hair_bun_brown", tex="bun", cut=wound)], fur=[lambda m, V, N: brows(m, V, N, 240, .8)]),
    maat=dict(h=dict(gender=0, age=31, weight=.44, muscle=.38, height=1.64, seed=627, cup=.45, targets=SOFT), tone=.44, pose="gSit", skin=dict(age=31, scalp="short", extra=dict(blush=.2)), hand=dict(), eye=dict(age=31, red=.05), teeth=dict(age=28, dirt=.0), base={"smile": .55, "wide": .10}, channels=dict(J=dict(jawOpen=.75), S=dict(smile=.6)), marks=[(0, 22, 3.6, 3.6, (.30, .010, .016), .42), (0, 76, 2.6, 19, (.36, .012, .010), .8)], dress=sari_maa, hair=[dict(name="long01", tex="long", swing=.45, down=True, tips=.16, fall=lambda h, c, body: dict(ease=1.0, sec=1.6, pin=lambda V: np.clip((V[:, 2] - h.J["neck"][2] - .02) / .05, 0, 1), bend=3e-5, gap=.004, even=0, soft=0, th=.0025, skin=.005))], fur=[lambda m, V, N: brows(m, V, N, 380, .8)]),
    # the hero himself: as he meets himself on the stairs (he has been crying), and the one in the mirror (he has not)
    double=dict(h=dict(gender=1, age=27, weight=.42, muscle=.50, height=1.76, seed=215), tone=.50, skin=dict(age=27, beard=.55, scalp="short", extra=dict(circles=.60, blush=.35, veins=.08, wet=.55, dirt=.12)), hand=dict(extra=dict(wet=.4, dirt=.2)), eye=dict(age=27, red=.95), teeth=dict(age=27, dirt=.05), base={"browUp": .55, "cry": .75, "wide": .10}, channels=dict(J=dict(jawOpen=.95, cry=.25), S=dict(smile=.55, wide=.4)), dress=muskin, hair=[dict(name="short01")], fur=[lambda m, V, N: brows(m, V, N, 460, 1.0, wid=.00024), lambda m, V, N: loose(m, V, N, WET, hairs=8, width=.0042)]),
    aaina=dict(h=dict(gender=1, age=27, weight=.42, muscle=.50, height=1.76, seed=215), tone=.50, skin=dict(age=27, beard=.55, scalp="short", extra=dict(circles=.45, blush=.25, veins=.06, wet=.35)), hand=dict(extra=dict(wet=.4, dirt=.2)), eye=dict(age=27, red=.30), teeth=dict(age=27, dirt=.05), base={"wide": .05}, channels=dict(J=dict(jawOpen=.95), S=dict(smile=1.0, wide=.45)), dress=muskin, clothes="double", hair=[dict(name="short01")], fur=[lambda m, V, N: brows(m, V, N, 460, 1.0, wid=.00024), lambda m, V, N: loose(m, V, N, WET, hairs=8, width=.0042)]),
    # the names on the envelopes: only their heads are left, in the fire (src/actors/heads.js)
    farida=dict(h=dict(gender=0, age=46, weight=.52, muscle=.36, height=1.60, seed=64, targets={"head/head-oval": .6, "chin/chin-width": -.5, "mouth/mouth-lowerlip-volume": .35, "mouth/mouth-upperlip-volume": .35, "eyes/eye-scale": .5}), tone=.50, gray=.18, skin=dict(age=48, brow=.8, scalp="short", extra=dict(circles=.55, dirt=.55, wet=.35)), eye=dict(age=46, red=.7), teeth=dict(age=48, dirt=.25), base={"browUp": .15}, scream=.010, channels=dict(J=dict(jawOpen=1.1, browUp=.5, wide=.85), S=dict(smile=.45)), dress=nothing, hands=False, limbs=False, hair=[dict(name="toigo_curled_under_bob", tex="bob", down=True)], fur=[lambda m, V, N: brows(m, V, N, 340, .75)]),
    arthur=dict(h=dict(gender=1, age=63, weight=.60, muscle=.38, height=1.77, seed=522), tone=.16, gray=.80, skin=dict(age=64, brow=1.1, beard=.35, scalp="short", extra=dict(circles=.55, dirt=.55, wet=.35, blush=.5)), eye=dict(age=64, red=.7, color="blue"), teeth=dict(age=64, dirt=.45), base={"browUp": .15}, scream=.010, channels=dict(J=dict(jawOpen=1.1, browUp=.5, wide=.85), S=dict(smile=.45)), dress=nothing, hands=False, limbs=False, haircol=(.40, .37, .33), hairold=.8, hair=[dict(name="short04")], fur=[lambda m, V, N: moustache(m, V, N, 900, half=31, thick=1.9, L=.0140, wid=.00034), lambda m, V, N: brows(m, V, N, 420, 1.4, 1.35, wid=.00026)]),
    kabir=dict(h=dict(gender=1, age=27, weight=.42, muscle=.46, height=1.75, seed=533), tone=.60, skin=dict(age=28, beard=.7, scalp="short", extra=dict(circles=.45, dirt=.55, wet=.35)), eye=dict(age=27, red=.7), teeth=dict(age=27, dirt=.15), base={"browUp": .15}, scream=.012, channels=dict(J=dict(jawOpen=1.1, browUp=.5, wide=.85), S=dict(smile=.45)), dress=nothing, hands=False, limbs=False, hair=[dict(name="culturalibre_hair_05", tex="bob", like=True, cut=combed)], fur=[lambda m, V, N: beard(m, V, N, 1200, .013), lambda m, V, N: moustache(m, V, N, 700, half=27, thick=1.4, L=.0100, wid=.00030), lambda m, V, N: brows(m, V, N, 460, 1.1, wid=.00024)]),
)
