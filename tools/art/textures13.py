"""python textures13.py relic | forms    sheets for the things of the story.
relic: carved hammer head, blade of the sword, cold coal and its ash. Alpha of the colour = where it can burn blue (0..1).  forms: the paper of the hospital"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import texlib as T, ornament as O, textures11 as Q
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd
N = 2048; OUT = os.environ.get("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
hexc = lambda s: (np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)]) / 255).astype(np.float32)
# places on the sheet in px: x0, y0, x1, y1 (y down)
R = dict(blade_f=(0, 0, 2048, 200), blade_b=(0, 200, 2048, 400), side=(0, 400, 1120, 880), top=(1120, 400, 2048, 880), face0=(0, 880, 480, 1360), face1=(480, 880, 960, 1360), rope=(960, 880, 2048, 1000), iron=(960, 1000, 2048, 1360), coal=(0, 1360, 688, 2048), ash=(688, 1360, 1376, 2048), skin=(1376, 1360, 2048, 2048))


def rect(n, pad=3):
    """uv box of a piece, v up"""
    x0, y0, x1, y1 = R[n]; return (x0 + pad) / N, 1 - (y1 - pad) / N, (x1 - pad) / N, 1 - (y0 + pad) / N


def text(s, size, font, w, h, xy=None, anchor="mm", up=3, track=0):
    im = Image.new("L", (w * up, h * up)); d = ImageDraw.Draw(im); f = Q.ft(font, size * up); x, y = xy or (w / 2, h / 2)
    if track:
        W = sum(d.textlength(c, font=f) + track * up for c in s) - track * up; cx = x * up - W / 2
        for c in s: d.text((cx, y * up), c, 255, font=f, anchor="lm"); cx += d.textlength(c, font=f) + track * up
    else: d.text((x * up, y * up), s, 255, font=f, anchor=anchor)
    return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255


def line(p, w, h, width, up=3):
    im = Image.new("L", (w * up, h * up)); ImageDraw.Draw(im).line([(x * up, y * up) for x, y in p], 255, max(1, int(round(width * up))), joint="curve"); return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255


def storm(w, h, seed, full=True):
    """the picture on the hammer: a drum in the middle, thunder clouds in curls, rain, and one lightning that breaks through everything. Returns relief 0..1 and the cut lines that burn"""
    r = np.random.default_rng(seed); K = O.Relief(w, h); c = np.array([w / 2, h / 2]); u = h / 480
    for sx in (-1, 1):                                                                     # clouds: scrolls that grow out of each other, both sides
        P = lambda x, y: (c[0] + sx * x * u, c[1] + y * u); lobe = lambda x, y, q: [K.bead(*P(x + q * .84 * np.cos(b), y + q * .84 * np.sin(b)), q * .37 * u, .50) for b in np.linspace(0, 2 * np.pi, 9)[:-1] + x]; S = lambda x, y, q, a, t, d: (lobe(x, y, q), K.scroll(*P(x, y), q * .86 * u, a if sx > 0 else np.pi - a, t, d * sx, 9 * u, 1.1, leaves=0, ros=False), K.bead(*P(x, y), q * .15 * u, 1.05))
        for x, y, q, a, t, d in ((178, -118, 78, .3, 1.55, -1), (300, -52, 88, -.9, 1.6, 1), (196, 62, 74, .9, 1.5, 1), (318, 122, 80, 2.6, 1.55, -1), (430, -138, 62, 1.4, 1.4, 1), (446, 44, 70, -2.2, 1.5, -1), (112, -196, 46, 2.2, 1.4, 1), (240, -196, 40, .4, 1.4, -1), (118, 178, 48, -1.2, 1.4, -1), (420, 176, 50, 2.0, 1.4, 1), (522, -40, 48, .2, 1.4, 1), (520, 128, 44, 1.2, 1.4, -1), (352, -204, 38, 1.0, 1.4, 1), (232, 196, 40, .0, 1.4, 1)) if full else ((150, -96, 84, .3, 1.5, -1), (236, 60, 92, -.9, 1.55, 1), (350, -88, 74, 1.9, 1.5, -1), (118, 150, 58, -1.2, 1.4, -1), (268, -170, 50, .6, 1.4, 1), (350, 130, 62, 2.2, 1.4, -1), (416, 10, 52, .4, 1.4, 1), (120, -200, 38, 2.0, 1.3, 1), (238, 196, 38, .4, 1.3, -1), (420, -190, 44, 1.6, 1.3, -1)): S(x, y, q, a, t, d)
        for _ in range(26): x, y = r.uniform(70, w / u / 2 - 30), r.uniform(-215, 215); K.bead(*P(x, y), r.uniform(3, 6) * u, .5, .55, 1.9)      # rain
    for k in range(3): a = np.linspace(0, 2 * np.pi, 160); q = (92, 74, 30)[k] * u; K.stem(np.stack([c[0] + q * np.cos(a), c[1] + q * np.sin(a)], 1), (8, 5, 5)[k] * u, (8, 5, 5)[k] * u, 1.1)
    for k in range(16): a = k * np.pi / 8; K.leaf([(c[0] + np.cos(a) * q * u, c[1] + np.sin(a) * q * u) for q in (34, 50, 70)], 11 * u, .8, 2)
    K.bead(*c, 19 * u, 1.25); cut = np.zeros((h, w), np.float32)
    for sx in (-1, 1):                                                                     # the lightning: starts at the drum, forks to the edges
        p = np.array([c[0] + sx * 62 * u, c[1] - sx * 26 * u]); d0 = 0. if sx > 0 else np.pi; w0 = 9 * u
        def bolt(p, a, L, wd, dep):
            nonlocal cut
            pts = [p.copy()]
            while L > 0:
                s = r.uniform(26, 62) * u; b = a + r.choice([-1, 1]) * r.uniform(.35, .85); p = p + s * np.array([np.cos(b), np.sin(b)]); p[1] = np.clip(p[1], h * .06, h * .94); pts.append(p.copy()); L -= s
                if dep and r.random() < .34: bolt(p.copy(), a + r.choice([-1, 1]) * r.uniform(.5, .95), L * .55, wd * .55, dep - 1)
            
            for i in range(len(pts) - 1): cut = np.maximum(cut, line(pts[i:i + 2], w, h, max(2.2 * u, wd * (1 - .75 * i / len(pts)))))
        bolt(p, d0, w * .52, w0, 2)
    for q, wd in ((83, 3.2), (40, 2.6)): a = np.linspace(0, 2 * np.pi, 120); cut = np.maximum(cut, .85 * line(list(zip(c[0] + q * u * np.cos(a), c[1] + q * u * np.sin(a))), w, h, wd * u))
    b = line([(3 * u, 3 * u), (w - 3 * u, 3 * u), (w - 3 * u, h - 3 * u), (3 * u, h - 3 * u), (3 * u, 3 * u)], w, h, 13 * u); e = nd.distance_transform_edt(1 - (b > .5)); fr = np.exp(-((e - 0) / (5 * u)) ** 2)
    return np.clip(np.maximum(K.H * .8, fr * .7), 0, 1.2), np.clip(cut * 1.1, 0, 1), K.M


def relic():
    r = np.random.default_rng(11); A = np.zeros((N, N, 3), np.float32); H = np.zeros((N, N), np.float32); RO = np.full((N, N), .5, np.float32); ME = np.zeros((N, N), np.float32); G = np.zeros((N, N), np.float32); AO = np.ones((N, N), np.float32); g = T.n01(1, 300, 1000, .4); mid = T.n01(2, 12, 160, 1.3); big = T.n01(3, 2, 20, 1.6)
    def put(n, a, h, ro, me, gl=0., ao=1.): x0, y0, x1, y1 = R[n]; s = np.s_[y0:y1, x0:x1]; A[s] = a; H[s] = h; RO[s] = ro; ME[s] = me; G[s] = gl; AO[s] = ao
    sub = lambda q, n: q[R[n][1]:R[n][3], R[n][0]:R[n][2]]; iron, worn, rust, bright = map(hexc, ("#35322f", "#8b8680", "#3f2a1f", "#c9cbce"))
    # --- hammer: forged iron, black in the depth, rubbed bright where hands and chains went
    pits = np.clip(T.n01(4, 60, 500, .8) - .62, 0, 1) * 3; dents = np.zeros((N, N), np.float32); D, _, _ = T.voronoi(5, 1100); f1 = D[..., 0] if D.ndim == 3 else D; f1 = f1 / f1.max(); dents = T.smooth(f1, 0, .55)
    for n, s in (("side", 5), ("top", 9)):
        x0, y0, x1, y1 = R[n]; w, h = x1 - x0, y1 - y0; rel, cut, M = storm(w, h, s, n == "side"); rel = nd.gaussian_filter(rel, .8); up = np.clip(rel - nd.gaussian_filter(rel, 9) * .75, 0, 1); hh = rel * 15 - 9 * nd.gaussian_filter(cut, 1.1) - 2.5 * sub(pits, n) + sub(g, n) * .28 + 2.6 * sub(dents, n); rub = np.clip(up * 1.7 + (sub(mid, n) - .5) * .7, 0, 1) * (1 - cut); occ = np.clip(1 - .62 * np.clip(nd.gaussian_filter(rel, 7) - rel, 0, 1) * 1.6 - .25 * cut, .25, 1); ru = np.clip((sub(big, n) - .50) * 2.2 + (sub(mid, n) - .5) * 1.4, 0, 1) * np.clip(1 - rel * 1.3, 0, 1) * .55
        a = iron * (.55 + .35 * sub(mid, n)[..., None]); a = T.mix(a, worn * (.75 + .3 * sub(g, n)[..., None]), (rub * .8)[..., None]); a = T.mix(a, rust * (.7 + .6 * sub(g, n)[..., None]), ru[..., None]); a = a * occ[..., None]; put(n, a, hh, np.clip(.62 - .30 * rub + .25 * ru, .2, 1), np.clip(.9 - .7 * ru, 0, 1), np.clip(nd.gaussian_filter(cut, 1.0) * 1.25, 0, 1) + .16 * np.clip(nd.gaussian_filter(cut, 7), 0, 1), occ)
    for n, s in (("face0", 21), ("face1", 22)):                                             # striking faces: bright, dented, one hairline crack
        w = 480; y, x = np.mgrid[0:w, 0:w] / w - .5; q = np.random.default_rng(s); hh = sub(dents, n) * 1.2 + sub(g, n) * .4; dk = np.zeros((w, w), np.float32)
        for _ in range(46): cx, cy, rr = q.normal(0, .17), q.normal(0, .17), q.uniform(.012, .06); d = np.hypot((x - cx) * q.uniform(.7, 1.3), y - cy) / rr; hh = hh - 5 * np.exp(-d ** 2) * q.uniform(.3, 1) + 1.6 * np.exp(-((d - 1.35) / .35) ** 2); dk = np.maximum(dk, np.exp(-d ** 4) * q.uniform(.1, .5))
        edge = T.smooth(np.maximum(abs(x), abs(y)), .34, .5); a = T.mix(bright * .72, iron * .8, np.clip(edge * .9 + dk * .5 + (sub(mid, n) - .5) * .7, 0, 1)[..., None]); sc = np.clip(nd.gaussian_filter1d(q.random((w, w)).astype(np.float32), 26, axis=1) - .5, 0, 1) * 9; put(n, a * (1 - .25 * sc[..., None]), hh - sc * .8, np.clip(.30 + .35 * edge + .25 * dk + .2 * sc, .2, 1), .95)
    x0, y0, x1, y1 = R["rope"]; w, h = x1 - x0, y1 - y0; y, x = np.mgrid[0:h, 0:w]; ph = (x / 34 + (y / h) * 1.2) % 1; ro = np.sqrt(np.clip(1 - (2 * ph - 1) ** 2, 0, 1)) * np.sqrt(np.clip(1 - (2 * y / h - 1) ** 2, 0, 1)); br = hexc("#a87c3c"); a = br * (.35 + .75 * ro[..., None]) * (.8 + .4 * sub(mid, "rope")[..., None]); put("rope", a, ro * 16, .48 - .2 * ro, .95, 0, .4 + .6 * ro)
    n = "iron"; ru = np.clip((sub(big, n) - .5) * 2.4 + (sub(mid, n) - .5), 0, 1) * .7; put(n, T.mix(iron * (.75 + .5 * sub(mid, n)[..., None]), rust * (.7 + .6 * sub(g, n)[..., None]), ru[..., None]), 6 * sub(dents, n) - 3 * sub(pits, n) + sub(g, n), .52 + .3 * ru, .92 - .7 * ru)
    # --- sword: the pole of the Carousel, beaten flat. A heartbeat runs down the groove, the word near the hand
    for n, s in (("blade_f", 1), ("blade_b", 2)):
        w, h = 2048, 200; y, x = np.mgrid[0:h, 0:w].astype(np.float32); v = (y - h / 2) / (h / 2); fold = T.noise(40 + s, 3, 90, 1.5, 1, 5)[:h, :w]; fold = (fold - fold.mean()) / fold.std(); dam = .5 + .5 * np.sin(fold * 5.2 + v * 7); brush = nd.gaussian_filter1d(np.random.default_rng(s).random((h, w)).astype(np.float32), 34, axis=1); brush = (brush - brush.mean()) / brush.std(); fl = 1 - T.smooth(abs(v), .20, .27); fl = fl * T.smooth(x, 60, 110) * (1 - T.smooth(x, 1500, 1720)); b = np.random.default_rng(5); X = 470.; pts = [(0, h / 2), (X, h / 2)]
        while X < 1990:                                                                    # the trace: rest, small wave, the beat, small wave
            k = 1 - .45 * (X / 2048); q = [(26, 0), (34, -5), (42, 0), (52, 0), (57, 7), (66, -40), (76, 26), (83, 0), (98, 0), (112, -9), (126, 0)]; pts += [(X + a, h / 2 + c * k * .82) for a, c in q]; X += 168 + b.uniform(-6, 6)
        tr = line(pts + [(2048, h / 2)], w, h, 2.6); word = text("SAANS" if s == 1 else "2:15", 62 if s == 1 else 54, "cin", w, h, (270, h / 2 + 1), track=13); vine = np.zeros((h, w), np.float32)
        for sg in (-1, 1): t = np.linspace(0, 1, 260); vine = np.maximum(vine, line(list(zip(84 + t * 372, h / 2 + sg * (49 + 5 * np.sin(t * 40)))), w, h, 2.0)); vine = np.maximum(vine, line(list(zip(84 + t * 372, h / 2 + sg * (49 - 5 * np.sin(t * 40)))), w, h, 1.4))
        tr = tr * T.smooth(x, 452, 480); cut = np.clip(np.maximum(tr, np.maximum(word, vine * .8)), 0, 1); heat = np.exp(-(nd.distance_transform_edt(cut < .4) / 13.) ** 2)
        nick = np.zeros(w, np.float32)
        for _ in range(9): nick += np.exp(-((np.arange(w) - b.uniform(300, 1900)) / b.uniform(3, 8)) ** 2) * b.uniform(.3, 1)
        hh = -4.5 * fl * (1 - (v / .27) ** 2).clip(0, 1) + .35 * brush + .5 * dam - 8 * nd.gaussian_filter(cut, .9); a = bright * (.80 + .10 * dam[..., None]) * (1 + .022 * brush[..., None]); a = T.mix(a, hexc("#6f7f9d"), (.42 * heat)[..., None]); a = T.mix(a, hexc("#8a7358"), (.18 * np.exp(-((nd.distance_transform_edt(cut < .4) - 17) / 9.) ** 2))[..., None]); a = a * (1 - .75 * cut[..., None]) * (1 - .22 * fl[..., None] * (1 - cut[..., None])); edge = T.smooth(abs(v), .74, .80); a = T.mix(a, bright * 1.12, (edge * .8)[..., None])
        put(n, a, hh, np.clip(.24 + .05 * dam + .03 * brush + .4 * cut - .06 * edge + .12 * fl, .1, 1), 1. - .3 * cut, np.clip(cut + .20 * nd.gaussian_filter(cut, 5), 0, 1))
    # --- coal with fire in its cracks, ash
    w = 688; D, _, P = T.voronoi(31, 190, k=2); x0, y0, x1, y1 = R["coal"]; D = np.asarray(D); d = (D[..., 1] - D[..., 0])[y0:y1, x0:x1]; d = d / np.percentile(d, 95); wob = (sub(mid, "coal") - .5) * .16; cr = 1 - T.smooth(d + wob, .01, .11); cr2 = 1 - T.smooth(np.abs(T.n01(33, 6, 90, 1.1)[y0:y1, x0:x1] - .5), .0, .022); fire = np.clip(cr + .55 * cr2 * T.smooth(sub(big, "coal"), .45, .6), 0, 1); hh = 16 * T.smooth(d + wob, .0, .7) + 5 * sub(mid, "coal") + sub(g, "coal") * 1.6; a = hexc("#141312") * (.6 + .9 * sub(mid, "coal")[..., None]) + .02 * sub(g, "coal")[..., None]; a = T.mix(a, hexc("#6a6662"), (np.clip(T.n01(35, 8, 200, 1.)[y0:y1, x0:x1] - .60, 0, 1) * 2.2 * (1 - fire))[..., None]); put("coal", a, hh, .82 - .25 * sub(mid, "coal"), 0., fire)
    a = hexc("#6b6762") * (.55 + .75 * sub(mid, "ash")[..., None]) * (.86 + .28 * sub(g, "ash")[..., None]); a = T.mix(a, hexc("#262322"), (np.clip(T.n01(37, 90, 900, .5)[R["ash"][1]:R["ash"][3], R["ash"][0]:R["ash"][2]] - .63, 0, 1) * 3.4)[..., None].clip(0, 1)); put("ash", a, 6 * sub(mid, "ash") + .9 * sub(g, "ash"), .97, 0.)
    a = hexc("#9a9ca0") * (.86 + .2 * sub(mid, "skin")[..., None]); b = nd.gaussian_filter1d(np.random.default_rng(8).random((688, 672)).astype(np.float32), 30, axis=0); b = (b - b.mean()) / b.std(); put("skin", a * (1 + .03 * b[..., None]), .5 * b + sub(dents, "skin"), .22 + .05 * b, 1.)
    nn = T.normal(H, 1.0); Q.save("relic", np.dstack([np.clip(A, 0, 1), np.clip(G, 0, 1)]), None, np.clip(RO, .06, 1), np.clip(ME, 0, 1), 1, AO, nn)


# ------------------------------------------------------------------ papers
FO = dict(empty=(0, 0, 1000, 1414), full=(1024, 0, 2024, 1414), back=(0, 1430, 700, 2048), drawing=(716, 1430, 1366, 2048), written=(1382, 1430, 2048, 2048))
def forect(n, pad=3): x0, y0, x1, y1 = FO[n]; return (x0 + pad) / N, 1 - (y1 - pad) / N, (x1 - pad) / N, 1 - (y0 + pad) / N
HAND = dict(nurse="homemade-apple-400-normal", kid="caveat-600-normal", old="la-belle-aurore-400-normal", quick="reenie-beanie-400-normal", clear="kalam-400-normal")


class Sheet:
    """ink on paper: one layer per kind of ink, drawn three times too large"""
    def __init__(s, w, h, up=2): s.w, s.h, s.up, s.L = w, h, up, {}
    def lay(s, c): return s.L.setdefault(c, Image.new("L", (s.w * s.up, s.h * s.up)))
    def f(s, font, size): return ImageFont.truetype(Q.FT + HAND[font] + ".ttf", int(size * s.up)) if font in HAND else Q.ft(font, size * s.up)
    def t(s, x, y, txt, font, size, ink="black", rot=0., anchor="ls", track=0.):
        L = s.lay(ink); f = s.f(font, size); u = s.up; tmp = Image.new("L", L.size); d = ImageDraw.Draw(tmp)
        if track:
            for c in txt: d.text((x * u, y * u), c, 255, font=f, anchor=anchor); x += d.textlength(c, font=f) / u + track
        else: d.text((x * u, y * u), txt, 255, font=f, anchor=anchor)
        if rot: tmp = tmp.rotate(rot, center=(x * u, y * u), resample=Image.BICUBIC)
        L.paste(255, mask=tmp)
    def l(s, p, w=1.5, ink="black"): ImageDraw.Draw(s.lay(ink)).line([(x * s.up, y * s.up) for x, y in p], 255, max(1, int(w * s.up)), joint="curve")
    def box(s, x0, y0, x1, y1, w=1.5, ink="black"): s.l([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], w, ink)
    def ink(s, c): return np.asarray(s.L[c].resize((s.w, s.h), Image.LANCZOS), np.float32) / 255 if c in s.L else np.zeros((s.h, s.w), np.float32)


INK = dict(black="#1d1a18", blue="#1b2c78", red="#a01a14", pencil="#5a5652", green="#2c6a34", yellow="#d8a51e", sky="#3f78b8", brown="#6a4020", skin="#c98a5c", stamp="#6a2a6e")


def paper(w, h, seed, age=.5, folds=(), ring=()):
    """old paper: colour, height"""
    f = lambda k, a, b, c: T.n01(seed * 10 + k, a, b, c)[:h, :w]; g, m, b, fib = f(1, 300, 1000, .3), f(2, 14, 160, 1.2), f(3, 2, 16, 1.6), f(4, 60, 500, .9); y, x = np.mgrid[0:h, 0:w].astype(np.float32); ed = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)); c = hexc("#ddd2b2") * (.94 + .05 * g + .05 * m)[..., None]; dk = age * (np.clip(b * 1.3 - .45, 0, 1) * .45 + .55 * np.exp(-ed / (60 + 60 * m)) + .35 * np.clip(fib - .72, 0, 1) * 2.5); c = T.mix(c, hexc("#9c7b4a"), np.clip(dk, 0, .8)[..., None]); hh = g * .5 + m * 1.2
    for cx, cy, r in ring: d = np.hypot(x - cx, (y - cy) * 1.03) + (m - .5) * 9; q = np.exp(-((d - r) / 5.) ** 2) * .55 + (d < r) * .10; c = T.mix(c, hexc("#7a5228"), np.clip(q * (.5 + b), 0, .7)[..., None])
    for ax, p in folds: d = (x if ax == "x" else y) - p + (m - .5) * 5; hh = hh + 9 * np.exp(-(np.abs(d) / 5.)); wear = np.exp(-(d / 2.6) ** 2) * np.clip(fib * 2 - .5, 0, 1); c = T.mix(c, hexc("#efe6cc"), (.75 * wear)[..., None]); c = c * (1 - .10 * np.exp(-((d - 6) / 9.) ** 2))[..., None]
    return c, hh, m


def birth(full):
    """the page of the hospital. full: the name is there, he breathes"""
    s = Sheet(1000, 1414); B = "type"; k = 0; s.box(46, 46, 954, 1368, 2.2); s.box(54, 54, 946, 1360, .9); s.t(500, 128, "DISTRICT MATERNITY HOSPITAL", "cin", 40, anchor="ms"); s.t(500, 168, "Night Ward  -  Labour Room 2", "fell", 26, anchor="ms"); s.l([(120, 190), (880, 190)], 1.2); s.t(500, 246, "RECORD OF BIRTH", "playb", 44, anchor="ms"); s.t(86, 290, "Form 215", B, 20); s.t(914, 290, "Bed No. 15", B, 20, anchor="rs")
    y = 372
    for lab, val, x1 in (("Name of child", "Muskin" if full else "", 560), ("Time of birth", "2:15 AM", 560), ("Father", "", 560), ("Mother", "", 560), ("Weight", "2.1 kg", 250)):
        s.t(92, y, lab, "fell", 30); s.l([(330, y + 6), (916 if x1 > 300 else 560, y + 6)], 1.1)
        if val and lab != "Time of birth": s.t(352, y - 4, val, "nurse", 50 if lab == "Name of child" else 30, "blue", 1.2)
        if lab == "Time of birth":
            s.t(352, y - 4, val, "nurse", 36, "blue", .8)
            if full: s.l([(344, y - 14), (420, y - 19), (500, y - 13), (556, y - 20)], 2.4, "blue"); s.t(610, y - 6, "2:16 AM", "nurse", 40, "blue", 1.5)
        if lab in ("Father", "Mother"): s.t(352, y - 4, "S. M. ---" if lab == "Father" else "R. ------", "nurse", 32, "smear", .6)
        y += 84
    s.box(86, 800, 914, 1004, 1.3); s.t(104, 838, "FIRST CRY", B, 26)
    for j, q in enumerate(("Yes", "No")): x = 380 + j * 190; s.box(x, 812, x + 32, 844, 1.8); s.t(x + 46, 840, q, "fell", 30)
    if full: s.l([(384, 826), (394, 842), (424, 800)], 4.2, "blue")
    s.t(104, 896, "Breathing", "fell", 28); s.l([(330, 902), (890, 902)], 1.)
    if full: s.t(346, 894, "haan. apne aap.", "nurse", 34, "blue", .8)
    s.t(104, 954, "Count", "fell", 28); r = np.random.default_rng(3); x = 250                          # one, two, three: she kept counting
    for g_ in range(15 if not full else 15):
        for j in range(3): s.l([(x + j * 10 + r.uniform(-2, 2), 930 + r.uniform(-4, 4)), (x + j * 10 + r.uniform(-3, 3), 962 + r.uniform(-4, 5))], 2.2, "blue")
        x += 43
    s.t(92, 1062, "Remarks", "fell", 30)
    for j in range(3): s.l([(240 if j == 0 else 92, 1068 + j * 52), (914, 1068 + j * 52)], 1.)
    if full: s.t(500, 1286, "Haar maanne ke bahaane bahut the.", "nurse", 34, "blue", .7, "ms"); s.t(500, 1338, "Saans ek hi thi.", "nurse", 40, "blue", .9, "ms")
    else: s.t(252, 1058, "teen minute.", "nurse", 32, "blue", .6)
    s.t(560, 1230, "Nurse on duty", "fell", 26); s.l([(730, 1234), (914, 1234)], 1.); t = np.linspace(0, 1, 60); s.l(list(zip(742 + 150 * t, 1220 + 16 * np.sin(t * 21) * (1 - t) - 8 * t)), 2.4, "blue"); a = np.linspace(0, 2 * np.pi, 80)
    for R_ in (82, 66): s.l(list(zip(196 + R_ * np.cos(a), 1220 + R_ * np.sin(a))), 2.6, "stamp")
    s.t(196, 1214, "NIGHT", "cin", 26, "stamp", -14, "ms"); s.t(196, 1244, "WARD", "cin", 24, "stamp", -14, "ms"); return s


def drawing():
    """crayon: a house, a tree with a swing, mother and father, a boy on a red cycle. One of them has no face"""
    w, h = 650, 618; s = Sheet(w, h); r = np.random.default_rng(6); wob = lambda p, a=2.2: [(x + r.normal(0, a), y + r.normal(0, a)) for x, y in p]
    def L(p, c, wd=6, n=2):
        for _ in range(n): q = np.array(p, float); t = np.linspace(0, 1, 6); q = [tuple(a * (1 - k) + b * k) for a, b in zip(q, q[1:]) for k in t]; s.l(wob(q, 1.5), wd * r.uniform(.6, 1), c)
    hatch = lambda x0, y0, x1, y1, c, st=9: [L([(x0, y), (x1, y + r.uniform(-4, 4))], c, 6, 1) for y in np.arange(y0, y1, st)]
    circ = lambda x, y, R_, n=24: [(x + R_ * np.cos(a), y + R_ * np.sin(a)) for a in np.linspace(0, 2 * np.pi, n)]
    hatch(20, 540, 630, 590, "green", 8); L([(60, 540), (60, 300), (260, 300), (260, 540)], "brown", 7); L([(40, 304), (160, 190), (280, 304), (40, 304)], "red", 8); hatch(90, 270, 230, 300, "red"); L([(130, 540), (130, 430), (186, 430), (186, 540)], "brown", 6)
    for x in (82, 206): L([(x, 340), (x + 38, 340), (x + 38, 384), (x, 384), (x, 340)], "sky", 5); hatch(x + 6, 346, x + 32, 380, "yellow", 8)
    L(circ(560, 90, 44), "yellow", 9); [L([(560 + 56 * np.cos(a), 90 + 56 * np.sin(a)), (560 + 84 * np.cos(a), 90 + 84 * np.sin(a))], "yellow", 7, 1) for a in np.linspace(0, 2 * np.pi, 11)[:-1]]
    def man(x, y, H, c, face=True, skirt=False):
        L(circ(x, y - H * .86, H * .13), "skin" if face else "pencil", 6); L([(x, y - H * .72), (x, y - H * .34)], c, 9); L([(x - H * .2, y - H * .52), (x, y - H * .64), (x + H * .2, y - H * .52)], c, 6); L([(x - H * .1, y), (x, y - H * .34), (x + H * .1, y)], c, 7)
        if skirt: L([(x - H * .17, y - H * .16), (x, y - H * .5), (x + H * .17, y - H * .16), (x - H * .17, y - H * .16)], c, 7, 3)
        if face: s.l(circ(x - H * .045, y - H * .88, 3), 5, "black"); s.l(circ(x + H * .045, y - H * .88, 3), 5, "black"); s.l([(x - H * .06, y - H * .82), (x, y - H * .79), (x + H * .06, y - H * .82)], 4, "red")
    man(340, 552, 150, "sky"); man(424, 552, 140, "red", True, True); man(300, 556, 92, "pencil", False); L(circ(528, 536, 26), "red", 6); L(circ(596, 536, 26), "red", 6); L([(528, 536), (552, 498), (586, 498), (596, 536)], "red", 7); L([(552, 498), (566, 536), (586, 498)], "red", 6); L([(584, 500), (588, 478), (606, 476)], "black", 5); man(560, 506, 92, "green")
    s.t(318, 596, "PAPA", "kid", 30, "black", 2); s.t(404, 594, "MAA", "kid", 32, "black", -3); s.t(552, 604, "MAIN", "kid", 30, "black", 2); s.t(262, 598, "?", "kid", 38, "pencil"); s.t(44, 60, "MERA GHAR", "kid", 52, "red", 2); return s


def written():
    """a page out of the book of the old man"""
    s = Sheet(666, 618); tx = "Pehli raat: darwaza band. Wo hansa.|Doosri raat: phir 2:15. Tasveer ne saans li.|Teesri raat: jhoola. Usne mera naam pucha.|Chauthi raat: bulbul chup. Dadi ne oon di.|Paanchvi: ghanti teen baar. Bijli.|Chhathi: aag ko naam chahiye tha.|Saatvi: axe tooti. Main gira.|Aathvi raat: -|Main wo hoon jo ye sab yaad karke hansega.|Aage ke panne khaali hain. Jaan boojh ke.|Jaldi mat karna, gadhe.".split("|"); y = 66
    for i, q in enumerate(tx): s.t(44 + (i % 3) * 3, y, q, "old", 29, "blue" if i < 8 else "black", .5 - .1 * i); y += 50
    return s


def forms():
    A = np.ones((N, N, 3), np.float32) * hexc("#cabd98"); H = np.zeros((N, N), np.float32); RO = np.full((N, N), .88, np.float32)
    for n, sh, kw in (("empty", birth(False), dict(age=.75, folds=(("x", 500), ("y", 470), ("y", 940)), ring=((760, 1150, 90),))), ("full", birth(True), dict(age=.28, folds=(("x", 500), ("y", 470), ("y", 940)))), ("back", None, dict(age=.8, folds=(("x", 350), ("y", 208), ("y", 412)))), ("drawing", drawing(), dict(age=.55, folds=(("x", 325), ("y", 309)))), ("written", written(), dict(age=.5))):
        x0, y0, x1, y1 = FO[n]; w, h = x1 - x0, y1 - y0; c, hh, m = paper(w, h, len(n) + 3, **kw); g = T.n01(77, 60, 700, .7)[:h, :w]; rough = 0
        if sh:
            for ink in sh.L:
                k = sh.ink(ink)
                if ink == "smear": k = np.clip(nd.gaussian_filter(k, (2.4, 9)) * 1.5 + .25 * nd.gaussian_filter(k, (9, 22)), 0, 1) * .75; c = T.mix(c, hexc(INK["blue"]), k[..., None]); continue
                wax = n == "drawing" and ink != "black"; k = k * (np.clip(g * 2.6 - .62, 0, 1) if wax else np.clip(.80 + .5 * g, 0, 1) if ink != "black" else np.clip(.72 + .5 * g, 0, 1)) * (.62 if ink == "stamp" else 1); c = T.mix(c, hexc(INK[ink]) * (.85 + .3 * g[..., None]), (k * .94)[..., None]); hh = hh + (3. * k if wax else -.8 * k if ink != "black" else 0); rough = rough + (.25 * k if wax else 0)
        A[y0:y1, x0:x1] = c; H[y0:y1, x0:x1] = hh; RO[y0:y1, x0:x1] = .90 - rough
    Q.save("forms", np.clip(A, 0, 1), H, RO, 0., 1.1)


def spread(a, mask, n=40):
    """colours run over the edge of the islands so that no seam shows"""
    ix = nd.distance_transform_edt(~mask, return_distances=False, return_indices=True); return a[tuple(ix)]


def shoes():
    """leather shoes from the MakeHuman set (CC0): worn, dusty in the folds, mud on the sole"""
    P = os.environ.get("MHDATA", "/tmp/claude-0/s/544605272764/scratchpad/dl/ara/x/package/assets/") + "textures/"; f = lambda q: np.asarray(Image.open(P + q).convert("RGB"), np.float32) / 255
    nn = f("outfit_shoes01_normal.jpg"); ok = nd.binary_erosion((np.abs(nn[..., 0] - .5) < .22) & (np.abs(nn[..., 1] - .5) < .22), iterations=1); nn = spread(nn, ok)
    for n, q, dust in (("shoe_b", "outfit_shoes01.jpg", .25), ("shoe_k", "outfit_shoes04.jpg", .6)):
        a = f(q); m = nd.binary_erosion(a.max(-1) > (.03 if n == "shoe_b" else .045), iterations=2); a = spread(a, m); l = a.mean(-1); g, mid, big = T.n01(61, 200, 500, .4, )[:1024, :1024], T.n01(62, 10, 200, 1.1)[:1024, :1024], T.n01(63, 2, 24, 1.5)[:1024, :1024]; y = np.mgrid[0:1024, 0:1024][0]; sole = y < 316
        hl = nd.gaussian_filter(l, 12) - l; crease = np.clip(hl * 9, 0, 1); d = np.clip(dust * (mid * 1.5 - .5 + crease * .6), 0, 1) * .8; mud = np.where(sole, .75, 0) * np.clip(mid * 2 - .4, 0, 1); a = a * 1.05; a = T.mix(a, hexc("#7d6c55"), (d * .6)[..., None]); a = T.mix(a, hexc("#4a3a2a") * (.7 + .6 * g[..., None]), mud[..., None]); sc = np.clip(T.n01(64, 80, 500, .7)[:1024, :1024] - .72, 0, 1) * 3; a = T.mix(a, hexc("#a08464") if n == "shoe_b" else hexc("#5c5650"), (sc * .5)[..., None])
        Q.save(n, np.clip(a, 0, 1), None, np.clip(.42 + .35 * d + .4 * mud + .15 * sc - .10 * (1 - mid), .2, 1), 0., 1, np.clip(1 - .8 * crease, .3, 1), nn)


if __name__ == "__main__":
    for q in sys.argv[1:]: globals()[q]()
