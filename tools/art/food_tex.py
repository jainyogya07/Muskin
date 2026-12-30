"""python food_tex.py   -> $TEXDIR/food_{a,n,r}.png   sheet of a home-cooked dinner, 4 x 4 cells of 512 px. Every grain of rice and every lentil is laid by itself."""
import os, sys, numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
CELLS = "rice dal gravy palak roti laddoo kheer greens slices caketop icing sponge roast papad pickle fry".split(); Q = 512
if __name__ != "__main__": sys.modules[__name__].A = .25
else:
    import texlib as T
    from textures11 import save, ft
    RN = np.random.default_rng; Y, X = np.mgrid[0:Q, 0:Q].astype(np.float32); C = lambda *c: np.array(c, np.float32); n_ = lambda s, lo, hi, b=1.3: T.n01(s, lo, hi, b)[:Q * 4:4, :Q * 4:4] if hi < 200 else T.n01(s, lo, hi, b)[:Q, :Q]; sm = T.smooth; rr = np.hypot(X - Q / 2, Y - Q / 2) / (Q / 2); mix = lambda a, b, t: a * (1 - t[..., None]) + b * t[..., None]

    class Cell:
        def __init__(s, col, rough=.5): s.a = np.zeros((Q, Q, 3), np.float32) + col; s.h = np.zeros((Q, Q), np.float32); s.r = np.full((Q, Q), rough, np.float32)
        def put(s, x, y, l, w, ang, col, rough=None, sink=.55, bend=0., k=1., flat=1., soft=.7):
            """one grain (half length l, half width w) on top of what is already there"""
            m = int(l + w + 3); x0, x1, y0, y1 = max(0, int(x) - m), min(Q, int(x) + m), max(0, int(y) - m), min(Q, int(y) + m)
            if x1 - x0 < 2 or y1 - y0 < 2: return
            u, v = X[y0:y1, x0:x1] - x, Y[y0:y1, x0:x1] - y; c, z = np.cos(ang), np.sin(ang); p, q = u * c + v * z, -u * z + v * c; q = q - bend * p * p / max(l, 1); d = np.hypot(np.clip(np.abs(p) - l, 0, None), q) / w; t = np.sqrt(np.clip(1 - d * d, 0, 1)) * flat * w; base = s.h[min(Q - 1, max(0, int(y))), min(Q - 1, max(0, int(x)))] - w * sink; H = base + t; old = s.h[y0:y1, x0:x1]; f = (d < 1) & (H > old); e = f * np.clip((1 - d) * w / soft, 0, 1); sh = (.62 + .38 * np.sqrt(np.clip(1 - d * d, 0, 1)))[..., None]
            s.a[y0:y1, x0:x1] = s.a[y0:y1, x0:x1] * (1 - e[..., None]) + np.asarray(col, np.float32) * sh * e[..., None]; s.h[y0:y1, x0:x1] = np.where(f, H, old)
            if rough is not None: s.r[y0:y1, x0:x1] = s.r[y0:y1, x0:x1] * (1 - e) + rough * e
        def leaf(s, x, y, z, col, r):
            for i in range(3): a = r.uniform(0, 6.3); s.put(x + z * .6 * np.cos(a), y + z * .6 * np.sin(a), z * .45, z * .55, a, np.asarray(col) * r.uniform(.7, 1.25), .5, .1, flat=.25)
        def tint(s, col, t): s.a = mix(s.a, np.asarray(col, np.float32), t)
        def level(s, k=24): s.h = s.h - nd.gaussian_filter(s.h, k)

    out = {}; cell = lambda f: out.__setitem__(f.__name__, f(RN(CELLS.index(f.__name__) + 3))) or f
    herb = C(.10, .22, .03)

    @cell
    def rice(r):
        c = Cell((.42, .36, .24), .55)
        for i in range(5200):
            k = r.random(); col = C(.86, .81, .69) * r.uniform(.86, 1.08) if k > .10 else C(.88, .58, .12) * r.uniform(.8, 1.05) if k > .035 else C(.80, .34, .05); c.put(r.uniform(-8, Q + 8), r.uniform(-8, Q + 8), r.uniform(9, 14), r.uniform(2.7, 3.5), r.uniform(0, 6.3), col, r.uniform(.42, .60), .75, r.normal(0, .010))
        for i in range(26): c.put(r.uniform(0, Q), r.uniform(0, Q), 8, 2.6, r.uniform(0, 6.3), C(.10, .055, .025), .6, .6)
        for i in range(16): c.leaf(r.uniform(0, Q), r.uniform(0, Q), r.uniform(5, 9), herb, r)
        c.level(14); return c

    @cell
    def dal(r):
        c = Cell((.62, .33, .035), .16); c.a *= (.80 + .40 * n_(3, 3, 60))[..., None]
        for i in range(900): c.put(r.uniform(0, Q), r.uniform(0, Q), 2, r.uniform(6, 9), r.uniform(0, 6.3), C(.74, .42, .06) * r.uniform(.8, 1.15), .18, .9, flat=.4)
        c.level(20); c.h = nd.gaussian_filter(c.h, 1.6) * .8; o = sm(n_(5, 2, 60, 1.0) * .7 + n_(6, 20, 300, .8) * .3, .50, .68); c.tint(C(.66, .20, .014), .62 * o); c.r = c.r * (1 - o) + .07 * o
        for i in range(150): c.put(r.uniform(0, Q), r.uniform(0, Q), r.uniform(4, 6), 1.8, r.uniform(0, 6.3), C(.10, .045, .015), .4, .5)
        for i in range(7): c.put(r.uniform(80, 430), r.uniform(80, 430), r.uniform(26, 40), r.uniform(6, 8), r.uniform(0, 6.3), C(.38, .025, .010), .18, .5, r.uniform(-.25, .25), flat=.7)
        for i in range(60): c.leaf(r.uniform(0, Q), r.uniform(0, Q), r.uniform(6, 12), herb, r)
        return c

    def curry(r, base, oil, cream):
        c = Cell(base, .20); a, b = n_(int(r.integers(99)), 3, 60), n_(int(r.integers(99)), 40, 400, .8); c.a *= (.70 + .50 * a + .22 * (b - .5))[..., None]; c.h = b * 3 + a * 3; o = sm(n_(int(r.integers(99)), 4, 90, 1.0) * .75 + b * .25, .50, .70); c.tint(oil, .7 * o); c.r = c.r * (1 - o) + .06 * o
        for i in range(130): q = r.uniform(2, 8); c.put(r.uniform(0, Q), r.uniform(0, Q), .1, q, 0, np.asarray(oil) * 1.25, .05, .8, flat=.25)
        t = np.linspace(0, 5.5 * np.pi, 420); R = 12 + 9.5 * t; x, y = Q / 2 + R * np.cos(t), Q / 2 + R * np.sin(t); m = np.zeros((Q, Q), np.float32); im = Image.new("L", (Q, Q)); ImageDraw.Draw(im).line([tuple(p) for p in np.c_[x, y]], fill=255, width=9); m = nd.gaussian_filter(np.asarray(im, np.float32) / 255, 2.2) * sm(n_(77, 3, 40, 1.1), .34, .52); c.tint(cream, np.clip(m * 1.3, 0, 1) * .85); c.h += m * 2.0
        for i in range(70): c.leaf(r.uniform(0, Q), r.uniform(0, Q), r.uniform(5, 10), herb, r)
        return c
    @cell
    def gravy(r): return curry(r, C(.58, .150, .030), C(.70, .24, .020), C(.84, .74, .58))
    @cell
    def palak(r): return curry(r, C(.200, .260, .045), C(.30, .34, .06), C(.80, .76, .58))

    @cell
    def roti(r):
        c = Cell((.70, .52, .30), .82); a, b = n_(11, 3, 50), n_(12, 30, 500, .9); c.a *= (.80 + .30 * a + .22 * (b - .5))[..., None]; c.h = a * 5 + b * 1.6; m = np.zeros((Q, Q), np.float32); bub = np.zeros((Q, Q), np.float32)
        for i in range(95): x, y = r.normal(Q / 2, Q * .24, 2); s = r.uniform(5, 21); d = np.hypot((X - x) * r.uniform(.8, 1.25), Y - y) / s + (b - .5) * 1.0; m = np.maximum(m, (1 - sm(d, .45, 1.15)) * r.uniform(.45, 1.)); bub = np.maximum(bub, (1 - sm(d, .2, 1.5)) * r.uniform(.3, 1.))
        c.tint(C(.24, .105, .032), .88 * m); c.tint(C(.050, .025, .012), sm(m, .84, .98) * .75); c.h += bub * 7; e = sm(rr, .84, .99); c.tint(C(.60, .42, .22), e * .5); fl = sm(n_(14, 60, 600, .7), .60, .74) * .30; c.tint(C(.90, .84, .72), fl); g = sm(n_(15, 2, 20, 1.2), .54, .66) * .5; c.r = c.r * (1 - g) + .30 * g; return c

    @cell
    def laddoo(r):
        c = Cell((.52, .20, .016), .34)
        for i in range(1500): k = r.random(); c.put(r.uniform(0, Q), r.uniform(0, Q), .1, r.uniform(9, 14.5), 0, C(.92, .47, .055) * r.uniform(.78, 1.10) if k > .03 else C(.30, .38, .06) if k > .012 else C(.82, .74, .56), r.uniform(.22, .40), .75)
        c.level(16); return c

    @cell
    def kheer(r):
        c = Cell((.84, .76, .60), .24); a = n_(21, 3, 60); c.a *= (.86 + .20 * a)[..., None]; c.h = a * 4
        for i in range(420): c.put(r.uniform(0, Q), r.uniform(0, Q), r.uniform(8, 13), 3.2, r.uniform(0, 6.3), C(.88, .82, .68), .24, .94, flat=.35)
        for i in range(90): c.put(r.uniform(0, Q), r.uniform(0, Q), r.uniform(9, 16), r.uniform(2.2, 3.4), r.uniform(0, 6.3), (C(.30, .36, .07), C(.80, .64, .40))[i % 2] * r.uniform(.8, 1.15), .5, .4)
        for i in range(60): c.put(r.uniform(0, Q), r.uniform(0, Q), r.uniform(9, 18), 1.2, r.uniform(0, 6.3), C(.70, .15, .01), .4, .4, r.uniform(-.3, .3))
        for i in range(12): c.put(r.uniform(0, Q), r.uniform(0, Q), 5, r.uniform(8, 11), r.uniform(0, 6.3), C(.17, .06, .02), .35, .4)
        c.level(20); return c

    @cell
    def greens(r):
        c = Cell((.04, .08, .012), .42)
        for i in range(46):
            x, y, s, a0 = r.uniform(0, Q), r.uniform(0, Q), r.uniform(60, 110), r.uniform(0, 6.3); u, v = X - x, Y - y; th = np.arctan2(v, u) - a0; d = np.hypot(u, v) / (s * (1 + .10 * np.sin(th * 9 + i) + .06 * np.sin(th * 23 + i * 2))); f = d < 1; ve = np.exp(-(np.abs(np.sin(th * 4.5)) * d * s / 3.2) ** 2) * (1 - d); hh = i * 1.4 + 14 * (1 - d * d) + 5 * np.sin(th * 14) * d ** 3; col = mix(np.zeros((Q, Q, 3)) + C(.20, .36, .055) * r.uniform(.75, 1.2), C(.62, .70, .34), np.clip(ve * .7 + sm(1 - d, .72, 1.) * .8, 0, 1)); w = f & (hh > c.h); c.a[w] = (col * (.72 + .28 * sm(1 - d, 0, .12))[..., None])[w]; c.h[w] = hh[w]
        c.level(26); c.a *= (.85 + .3 * n_(31, 20, 300, .9))[..., None]; return c

    @cell
    def slices(r):
        c = Cell((.3, .3, .2), .30); H = Q // 2; y, x = np.mgrid[0:H, 0:H].astype(np.float32); u, v = (x - H / 2) / (H / 2 - 3), (y - H / 2) / (H / 2 - 3); d = np.hypot(u, v); th = np.arctan2(v, u); f = n_(41, 20, 300, .9)[:H, :H]
        k = mix(np.zeros((H, H, 3), np.float32) + C(.66, .74, .40), C(.80, .84, .60), sm(np.abs(np.cos(th * 1.5)) * sm(d, .05, .5), .5, .95)); sd = sm(np.sin(th * 13 + np.sin(th * 3) * 2) * np.exp(-((d - .40) / .11) ** 2), .45, .75); k = mix(k, C(.84, .82, .56), sd); k = mix(k, C(.045, .095, .018), sm(d, .925, .955)); c.a[:H, :H] = k * (.86 + .28 * f)[..., None]; c.h[:H, :H] = sd * 4 - sm(d, .93, 1) * 5
        q = np.abs(np.sin(th * 2.5 + .4)); ch = sm(q, .30, .52) * sm(d, .22, .32) * (1 - sm(d, .72, .80)); k = mix(np.zeros((H, H, 3), np.float32) + C(.62, .085, .030), C(.46, .070, .012), ch); sd = sm(np.sin(d * 44 + th * 3) * np.sin(th * 21), .55, .8) * ch; k = mix(k, C(.80, .56, .20), sd); k = mix(k, C(.56, .035, .018), sm(d, .93, .96)); c.a[:H, H:] = k * (.86 + .28 * f)[..., None]; c.h[:H, H:] = sd * 4 - ch * 4 - sm(d, .93, 1) * 5
        q = np.abs(np.sin(th * 5)); wd = sm(q, .10, .22) * sm(d, .07, .12) * (1 - sm(d, .78, .83)); ju = .5 + .5 * np.sin(d * 30 + np.sin(th * 40) * 2.4); k = mix(np.zeros((H, H, 3), np.float32) + C(.84, .80, .56), mix(np.zeros((H, H, 3), np.float32) + C(.78, .60, .10), C(.86, .74, .26), ju), wd); k = mix(k, C(.80, .52, .030), sm(d, .92, .95)); c.a[H:, :H] = k; c.h[H:, :H] = wd * (2 + 2 * ju) - sm(d, .94, 1) * 5
        rg = .5 + .5 * np.cos(d * 6.5 * 2 * np.pi + .4 * np.sin(th)); k = mix(np.zeros((H, H, 3), np.float32) + C(.82, .74, .74), C(.44, .075, .20), sm(rg, .72, .98)); k = mix(k, C(.36, .04, .13), sm(d, .93, .97)); c.a[H:, H:] = k; c.h[H:, H:] = -sm(rg, .6, 1) * 6; c.r[:] = .22; return c

    def cream(r, s): a = n_(s, 2, 30, 1.4); st = T.n01(s + 1, 3, 200, 1.0, sx=.12, sy=1.)[:Q, :Q]; c = Cell((.86, .80, .70), .42); c.a *= (.90 + .10 * a + .06 * (st - .5))[..., None]; c.h = st * 1.0 + a * 3; return c
    @cell
    def caketop(r):
        c = cream(r, 51); s = 3; im = Image.new("L", (Q * s, Q * s)); d = ImageDraw.Draw(im); f = ft("playi", 118 * s); d.text((Q * s / 2, 226 * s), "Muskin", font=f, fill=255, anchor="mm"); d.text((Q * s / 2, 346 * s), "7", font=ft("play", 104 * s), fill=255, anchor="mm"); d.arc([120 * s, 236 * s, 392 * s, 306 * s], 20, 160, fill=255, width=6 * s); m = np.asarray(im.resize((Q, Q), Image.LANCZOS), np.float32) / 255; m = nd.gaussian_filter(m, 1.0); b = nd.gaussian_filter(m, 2.2); c.tint(C(.42, .012, .010), sm(m, .30, .62)); c.h += np.sqrt(np.clip(b, 0, 1)) * 9; c.r = c.r * (1 - m) + .10 * m
        for i in range(70): a, q = r.uniform(0, 6.3), r.uniform(.66, .90); c.put(Q / 2 + q * Q / 2 * np.cos(a), Q / 2 + q * Q / 2 * np.sin(a), 5, 2.1, r.uniform(0, 6.3), (C(.62, .04, .03), C(.05, .22, .42), C(.80, .52, .04), C(.10, .34, .09))[i % 4], .3, .3)
        return c
    @cell
    def icing(r): return cream(r, 61)
    @cell
    def sponge(r): c = Cell((.44, .24, .085), .90); b = n_(71, 30, 500, .7); p = sm(b, .60, .72); c.a *= (.9 + .3 * n_(72, 3, 60))[..., None]; c.tint(C(.17, .080, .028), p * .7); c.h = -p * 6 + b * 2; return c
    @cell
    def roast(r): a, b = n_(81, 3, 60), n_(82, 20, 400, .9); c = Cell((.36, .135, .030), .30); c.a *= (.55 + .75 * a + .5 * (b - .5))[..., None]; k = sm(a * .6 + b * .4, .54, .68); c.tint(C(.045, .020, .010), k * .75); c.h = b * 5 + a * 8; c.r = .24 + .30 * k + .15 * b; return c
    @cell
    def papad(r):
        a, b = n_(91, 6, 90, 1.1), n_(92, 40, 500, .7); c = Cell((.90, .72, .42), .62); c.a *= (.84 + .24 * a)[..., None]; bl = sm(a, .50, .74); c.h = bl * 5 + b * .6; c.tint(C(.94, .82, .56), bl * .6)
        for i in range(260): c.put(r.uniform(0, Q), r.uniform(0, Q), r.uniform(.5, 2.5), r.uniform(1.4, 2.4), r.uniform(0, 6.3), C(.06, .04, .025), .6, .6)
        c.tint(C(.42, .20, .05), sm(rr, .90, 1.) * .6); return c
    @cell
    def pickle(r):
        c = Cell((.42, .105, .014), .10); c.a *= (.7 + .6 * n_(96, 5, 90))[..., None]
        for i in range(60): c.put(r.uniform(0, Q), r.uniform(0, Q), r.uniform(8, 30), r.uniform(14, 26), r.uniform(0, 6.3), C(.50, .22, .030) * r.uniform(.6, 1.25), .14, .5, flat=.8)
        for i in range(500): c.put(r.uniform(0, Q), r.uniform(0, Q), .1, r.uniform(2, 3.4), 0, (C(.05, .025, .01), C(.60, .34, .04))[i % 2], .3, .5)
        c.level(24); return c
    @cell
    def fry(r): a, b = n_(101, 4, 70, 1.2), n_(102, 30, 500, .8); c = Cell((.80, .50, .19), .46); c.a *= (.66 + .56 * a + .4 * (b - .5))[..., None]; c.tint(C(.42, .19, .055), sm(b, .60, .74) * .6); c.h = a * 5 + b * 3; return c

    a = np.zeros((2048, 2048, 3), np.float32); h = np.zeros((2048, 2048), np.float32); ro = np.zeros((2048, 2048), np.float32)
    for i, n in enumerate(CELLS): s = (slice(i // 4 * Q, i // 4 * Q + Q), slice(i % 4 * Q, i % 4 * Q + Q)); a[s], h[s], ro[s] = out[n].a, out[n].h - out[n].h.mean(), out[n].r
    save("food", a, h, np.clip(ro, .05, .98), 0., 2.4)
