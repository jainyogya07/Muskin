"""TEXDIR=... python fair_tex.py pl con mudcrack fair chalk    surfaces of the playground
pl_r/y/b/g/w: paint on steel, coat over coat, chipped down to the rust (1 m) · con_b/p/y/w: painted concrete that peels (1.6 m) · mudcrack: bottom of the dry pond (2.4 m)
fair: boards, signs, awning cloth, kite -> fair.json (u0 v0 u1 v1) · chalk: drawings and folk ornaments with alpha -> chalk.json"""
from textures11 import *
from kit import catmull
N = 2048; sm = T.smooth; L_ = lambda c: (c @ np.array([.30, .59, .11], np.float32))[..., None]


def pl():
    big, mid, fine, tiny = T.n01(401, 2, 16, 1.2), T.n01(402, 6, 160, 1.35), T.n01(403, 60, 700, .8), T.n01(404, 400, 1000, .4); v = mid * .62 + big * .38 + (fine - .5) * .12; chip = sm(v, .668, .682); ring = sm(v, .636, .650); prim = sm(v, .653, .667)
    d = T.voronoi(405, 2600, k=2)[0]; cr = sm(-(d[..., 1] - d[..., 0]) * N, -2.2, -.5) * sm(T.n01(406, 2, 24, 1.3), .50, .66) * (1 - ring); scr = sm(T.n01(407, 2, 700, .75, 1.0, .035), .80, .84) * (1 - chip) * sm(big, .35, .6); spot = sm(T.n01(408, 90, 420, .5), .800, .830) * (1 - chip)
    bleed = np.clip(nd.gaussian_filter1d(nd.gaussian_filter(chip + .8 * spot, 5, mode="wrap"), 70, axis=0, mode="wrap") * 1.5 + nd.gaussian_filter(chip, 14, mode="wrap") * .7, 0, 1) * (.5 + .8 * mid)
    ru = T.n01(409, 20, 500, .9); rust = np.stack([.13 + .30 * ru ** 1.6, .055 + .115 * ru ** 1.9, .028 + .030 * ru], -1) * (.75 + .5 * fine)[..., None]; pr = np.array([.33, .15, .11], np.float32) * (.85 + .3 * fine)[..., None]; dirt = (.74 + .42 * big) * (.93 + .14 * fine); mud = np.clip(T.n01(410, 4, 200, 1.15) * 1.6 - .55, 0, 1) * .7
    h = (1 - chip) * 2.2 + (1 - ring) * 1.6 + (1 - prim) * 1.0 - cr * 1.8 - scr * 1.3 + chip * (ru * 3.4 + fine * 1.6) + (tiny - .5) * .5 + mid * 1.2 - spot * 1.0; ro = np.clip(.44 + .20 * (mid - .5) + .22 * mud + .10 * (fine - .5), .2, 1) * (1 - chip) + chip * .93; ro = ro * (1 - scr) + .42 * scr; ro = np.clip(ro + .20 * bleed, .2, .97)
    for k, c, u in (("r", "#8e1712", "#2f5d7d"), ("y", "#c08a14", "#2c6b46"), ("b", "#174f80", "#b58c26"), ("g", "#22633c", "#8f2a1c"), ("w", "#c3bba6", "#4f7f92")):
        c, u = hexc(c), hexc(u); a = c * dirt[..., None]; fade = np.clip(T.n01(411, 2, 80, 1.3) * 1.8 - .6, 0, 1)[..., None]; a = a + (L_(a) * .75 + a * .25 + .055 - a) * fade * .55; a = a * (1 - .55 * cr[..., None]); a = a + (u * (.8 + .4 * mid)[..., None] - a) * ring[..., None]; a = a + (pr - a) * prim[..., None]; a = a * (1 - bleed[..., None] * .75) + a * np.array([.85, .44, .22]) * bleed[..., None] * .75; a = a * (1 - .30 * mud[..., None]) + np.array([.10, .085, .06]) * .30 * mud[..., None]
        a = a + (np.array([.42, .41, .39]) * (.8 + .4 * fine)[..., None] - a) * (scr * .75)[..., None]; a = a + (rust - a) * np.maximum(chip, spot)[..., None]; save("pl_" + k, a, h, ro, scr * .8 * (1 - chip), 1.5)


def con():
    big, mid, fine, tiny = T.n01(421, 2, 14, 1.2), T.n01(422, 5, 120, 1.3), T.n01(423, 60, 700, .8), T.n01(424, 400, 1000, .4); v = mid * .42 + big * .58 + (fine - .5) * .13; off = np.maximum(sm(v, .612, .624), sm(T.n01(441, 30, 300, 1.0), .725, .745) * sm(big, .40, .55)); thin = sm(v, .555, .620) * (1 - off); d = T.voronoi(425, 420, k=2)[0]; e = (d[..., 1] - d[..., 0]) * N; cr = sm(-e, -2.4, -.6) * sm(T.n01(426, 2, 14, 1.2), .52, .62); pore = sm(T.n01(427, 120, 700, .3), .78, .84)
    run = np.clip(T.n01(428, 3, 400, .95, .07, 1.0) * 2.4 - 1.05, 0, 1) * (.35 + .9 * mid); moss = np.clip(T.n01(429, 6, 400, 1.0) * 2.6 - 1.35, 0, 1) * sm(big, .30, .80) * (.5 + .8 * fine)
    h = (1 - off) * 3.4 - thin * .9 - cr * 3.6 - pore * off * 2.4 + off * fine * 2.2 + (1 - off) * (mid * 1.6 + (tiny - .5) * .5) + moss * fine * 3.0; ro = np.clip(.62 + .16 * (mid - .5) + .28 * off + .2 * moss, .3, .97); cem = np.array([.52, .50, .455], np.float32) * (.62 + .42 * fine + .55 * (T.n01(430, 8, 300, 1.2) - .25))[..., None] * (1 - .45 * pore[..., None])
    for k, c in (("b", "#4f7187"), ("p", "#a8595f"), ("y", "#b88a35"), ("w", "#b9b09a")):
        c = hexc(c); a = c * ((.80 + .34 * mid) * (.94 + .12 * fine))[..., None]; a = a + (L_(a) * .6 + .10 - a) * (thin * .55)[..., None]; a = a + (cem - a) * off[..., None]; a = a * (1 - .60 * cr[..., None]); a = a * (1 - .52 * run[..., None]) + np.array([.055, .058, .042]) * .52 * run[..., None]; a = a * (1 - .55 * moss[..., None]) + np.array([.085, .105, .040]) * (.6 + .9 * fine)[..., None] * .55 * moss[..., None]; save("con_" + k, a, h, ro, 0., 1.7)


def mudcrack():
    """bottom of a pond that dried out: plates of 10-20 cm with curled rims, broken once more by hair cracks, pale dust, dead algae (2.4 m)"""
    w = T.noise(431, 3, 60, 1.6) * 9; w2 = T.noise(432, 3, 60, 1.6) * 9; ii = np.arange(N); yy, xx = np.meshgrid(ii, ii, indexing="ij"); warp = lambda q: nd.map_coordinates(q, [yy + w, xx + w2], order=1, mode="grid-wrap")
    d, i, _ = T.voronoi(433, 340, k=2); e = warp(d[..., 1] - d[..., 0]) * N; idn = nd.map_coordinates(i[..., 0].astype(np.float32), [yy + w, xx + w2], order=0, mode="grid-wrap").astype(int); d2 = T.voronoi(434, 1900, k=2)[0]; e2 = warp(d2[..., 1] - d2[..., 0]) * N; big, mid, fine, tiny = T.n01(435, 2, 14, 1.2), T.n01(436, 6, 200, 1.3), T.n01(437, 60, 800, .8), T.n01(438, 500, 1000, .3)
    r = np.random.default_rng(439); tone = r.uniform(.88, 1.10, 500)[idn % 500]; wide = 4 + 8 * big + 2 * (fine - .5); c1 = 1 - sm(e, wide * .35, wide); y_, x_ = np.ogrid[-13:14, -13:14]; bl = nd.binary_opening(np.pad(c1 > .5, 40, mode='wrap'), x_ ** 2 + y_ ** 2 <= 150); c1 = c1 * (1 - np.clip(nd.gaussian_filter(nd.binary_dilation(bl, iterations=5).astype(np.float32), 3) * 1.3, 0, 1)[40:-40, 40:-40]); c2 = (1 - sm(e2, .6, 2.8)) * sm(mid + .4 * (big - .5), .44, .60); curl = np.exp(-np.clip(e - wide, 0, 400) / 13)
    h = (1 - c1) * (13 + 7 * curl + 3 * (mid - .5)) - c2 * 2.6 + (fine - .5) * 1.8 + (tiny - .5) * .8
    a = np.array([.400, .340, .262], np.float32) * (tone * (.80 + .40 * mid) * (.90 + .2 * fine))[..., None]; pale = sm(mid * .5 + big * .5, .46, .70) * (.45 + .55 * curl); a = a + (np.array([.60, .54, .44]) - a) * (pale * .60)[..., None]; alg = sm(T.n01(440, 3, 90, 1.3), .62, .78); a = a + (np.array([.17, .18, .085]) * (.7 + .6 * fine)[..., None] - a) * (alg * .50)[..., None]; a = a * (1 - .50 * c2[..., None]); a = a * (1 - .74 * c1[..., None])
    save("mudcrack", a, h, np.clip(.93 - .12 * alg - .1 * c1, .3, .98), 0., 1.25, o=np.clip(1 - .7 * c1 - .15 * c2, 0, 1))


def txt(d, xy, t, f, fill, sp=0, shadow=None):
    w = sum(d.textlength(c, font=f) + sp for c in t) - sp; x = xy[0] - w / 2
    for c in t:
        if shadow: d.text((x + shadow[0], xy[1] + shadow[0]), c, font=f, fill=shadow[1], anchor="lm")
        d.text((x, xy[1]), c, font=f, fill=fill, anchor="lm"); x += d.textlength(c, font=f) + sp
fit = lambda d, t, n, size, W, sp=0: next(ft(n, q) for q in np.arange(size, 5, -1) if sum(d.textlength(c, font=ft(n, q)) + sp for c in t) < W)


def fair():
    Q = 4096; a = np.zeros((Q, Q, 3), np.float32) + .08; h = np.zeros((Q, Q), np.float32); ro = np.full((Q, Q), .8, np.float32); me = np.zeros((Q, Q), np.float32); reg = {}; big, mid, fine = (T.n01(s, *q) for s, q in ((451, (2, 20, 1.2)), (452, (6, 220, 1.3)), (453, (100, 900, .7)))); grain = T.n01(454, 2, 700, .95, .05, 1.); r = np.random.default_rng(45)
    def put(n, x, y, im, wood=0, worn=.5, under="#6a5238", rough=.62, cloth=False, bolts=0):
        """im: picture at its final size; wood: 0 sheet metal, 1 boards lying, 2 boards standing"""
        c = np.asarray(im.convert("RGB"), np.float32) / 255; H_, W_ = c.shape[:2]; o = r.integers(0, 2000, 2); iy, ix = (o[0] + np.arange(H_)) % 2048, (o[1] + np.arange(W_)) % 2048; s = np.ix_(iy, ix); b, m, f = big[s], mid[s], fine[s]; X, Y = np.meshgrid(np.arange(W_), np.arange(H_)); e = np.minimum(np.minimum(X, W_ - 1 - X), np.minimum(Y, H_ - 1 - Y)).astype(np.float32)
        v = m * .6 + b * .4 + .16 * np.exp(-e / 14) + (f - .5) * .12; off = sm(v, .74 - .20 * worn, .765 - .20 * worn) * (not cloth); half = sm(v, .70 - .20 * worn, .74 - .20 * worn); g = np.zeros((H_, W_), np.float32); hh = np.zeros((H_, W_), np.float32); mt = np.zeros((H_, W_), np.float32); c = c * ((.76 + .38 * b) * (.94 + .12 * f))[..., None]; c = c + (L_(c) * .7 + .06 - c) * (.30 * sm(m, .45, .8))[..., None]
        if wood:
            g = (grain[s] if wood == 1 else grain[np.ix_(ix, iy)].T) ; und = hexc(under) * (.52 + .75 * g + .25 * (f - .5))[..., None]; pw = 118 if wood == 1 else 128; pos = (Y if wood == 1 else X) % pw; gap = np.exp(-(np.minimum(pos, pw - pos) / 1.6) ** 2); hh += g * 1.6 * (.35 + .65 * off) - gap * 7; c = c * (1 - .06 * (g[..., None] - .5)); rr = rough
        else: ru = m * .5 + f * .5; und = np.stack([.13 + .26 * ru, .055 + .10 * ru, .03 + .03 * ru], -1); hh += off * f * 2.5; gap = 0; rr = rough - .18
        c = c + (und - c) * off[..., None]; c = c * (1 - .7 * np.asarray(gap)[..., None]) if wood else c; run = nd.gaussian_filter1d(nd.gaussian_filter(off, 3), 34, axis=0) * (0 if wood else 1); c = c * (1 - .5 * run[..., None]) + c * np.array([.8, .42, .22]) * .5 * run[..., None]; hh += (1 - off) * 2.0 + (1 - half) * .6 + (f - .5) * .4
        for k in range(bolts):
            for bx, by in ((16 + (W_ - 32) * k / max(1, bolts - 1), 15), (16 + (W_ - 32) * k / max(1, bolts - 1), H_ - 16)): q = np.hypot(X - bx, Y - by); w = sm(-q, -8, -6); c = c * (1 - w[..., None]) + np.array([.16, .10, .07]) * w[..., None]; hh += w * 5 * np.sqrt(np.clip(1 - (q / 8) ** 2, 0, 1)); c = c * (1 - .4 * np.exp(-(q / 14) ** 2)[..., None])
        if cloth: th = np.sin(X * np.pi / 1.7) * np.sin(Y * np.pi / 1.7); hh = th * .7 + m * 1.2; off = off * 0; rr = .92
        a[y:y + H_, x:x + W_] = c; h[y:y + H_, x:x + W_] = hh - hh.mean(); ro[y:y + H_, x:x + W_] = np.clip(rr + .18 * (m - .5) + .25 * off, .12, .98); me[y:y + H_, x:x + W_] = mt; reg[n] = [round((x + 1.5) / Q, 5), round(1 - (y + H_ - 1.5) / Q, 5), round((x + W_ - 1.5) / Q, 5), round(1 - (y + 1.5) / Q, 5)]
    # the tower: 100 lines, the higher the further away from this house
    W_, H_ = 480, 3840; im = Image.new("RGB", (W_, H_), "#ddcda0"); d = ImageDraw.Draw(im); top, bot = 150, H_ - 60; band = ["#2f6d4a", "#5d7f3c", "#a68f2b", "#c0752a", "#b5432a", "#8c1712"]
    for k in range(6): y1 = bot - (bot - top) * k / 6; y0 = bot - (bot - top) * (k + 1) / 6; d.rectangle([0, y0, 64, y1], fill=band[k]); d.rectangle([W_ - 64, y0, W_, y1], fill=band[k])
    d.rectangle([W_ / 2 - 43, top - 40, W_ / 2 + 43, bot + 20], fill="#1c1410"); d.rectangle([W_ / 2 - 50, top - 47, W_ / 2 + 50, bot + 27], outline="#8c1712", width=6)
    for k in range(101):
        y = bot - (bot - top) * k / 100; L = 74 if k % 10 == 0 else 46 if k % 5 == 0 else 24
        for s in (-1, 1): x = W_ / 2 + s * 54; d.line([x, y, x + s * (L if s < 0 else min(L, 30)), y], fill="#2a1710", width=6 if k % 10 == 0 else 3)
        if k % 10 == 0 and k: d.text((W_ / 2 - 112, y - 42), str(k), font=ft("rye", 60), fill="#8c1712", anchor="mm")
    for k, t in ((4, "SOYA HUA"), (20, "THAKA HUA"), (38, "MEHMAAN"), (56, "BHAGODA"), (74, "BAHADUR"), (92, "AZAAD")):
        y = bot - (bot - top) * k / 100 - 95
        q = Image.new("L", (560, 100), 0); f = fit(ImageDraw.Draw(q), t, "rye", 80, 540, 6); txt(ImageDraw.Draw(q), (280, 50), t, f, 255, 6); q = q.rotate(90, expand=True); im.paste(Image.new("RGB", q.size, "#1b1b3c"), (int(W_ / 2 + 132 - 50), int(y - 280)), q)
    star = lambda d, x, y, R, c, n=5, k=.42, r0=0: d.polygon([(x + (R if i % 2 == 0 else R * k) * np.sin(i * np.pi / n + r0), y - (R if i % 2 == 0 else R * k) * np.cos(i * np.pi / n + r0)) for i in range(2 * n)], fill=c)
    star(d, W_ / 2, 62, 50, "#b8860f"); d.rectangle([0, 0, W_ - 1, H_ - 1], outline="#8c1712", width=12); put("strike", 0, 8, im, 2, .18)
    # arched head board (cut to shape in the model)
    im = Image.new("RGB", (1500, 640), "#8c1712"); d = ImageDraw.Draw(im); d.rectangle([22, 22, 1478, 618], outline="#e2b84a", width=9); [star(d, x, y, 34, "#e2b84a") for x, y in ((120, 520), (1380, 520), (750, 92))]
    for i, (t, y, s) in enumerate((("TAAKAT", 235, 235), ("AAZMAO", 452, 235))): txt(d, (750, y), t, fit(d, t, "rye", s, 1120, 16), "#f2ddb0", 16, (9, "#2a0705"))
    put("head", 500, 8, im, 0, .34)
    im = Image.new("RGB", (1500, 330), "#e0cf9e"); d = ImageDraw.Draw(im); d.rectangle([12, 12, 1487, 317], outline="#1d4d78", width=10); txt(d, (750, 118), "TEEN BAAR BAJAO", fit(d, "TEEN BAAR BAJAO", "rye", 130, 1380, 6), "#1d4d78", 6); txt(d, (750, 236), "INAAM  PAO", fit(d, "INAAM  PAO", "rye", 110, 1200, 14), "#8c1712", 14); put("base", 500, 660, im, 1, .26)
    im = Image.new("RGB", (1700, 330), "#1d4d78"); d = ImageDraw.Draw(im); d.rectangle([16, 16, 1683, 313], outline="#e2b84a", width=10); txt(d, (850, 168), "TICKET", ft("rye", 230), "#f0dcab", 70, (9, "#0b1a28")); [star(d, x, 165, 70, "#e2b84a") for x in (140, 1560)]; put("booth", 2020, 8, im, 0, .40)
    def board(W_, H_, bg, fg, lines, font_="rye", head=None, wood=1, edge=True, worn=.5, rule="#8c1712"):
        im = Image.new("RGB", (W_, H_), bg); d = ImageDraw.Draw(im); y = 0
        if edge: d.rectangle([12, 12, W_ - 13, H_ - 13], outline=rule, width=8)
        tot = sum(s * 1.25 for _, s, *_ in lines); y = (H_ - tot) / 2
        for t, s, *o in lines: f = fit(d, t, o[1] if len(o) > 1 else font_, s, W_ - 76, 3); txt(d, (W_ / 2, y + s * .62), t, f, o[0] if o else fg, 3); y += s * 1.25
        return im
    put("price", 2020, 360, board(780, 560, "#ddcda0", "#2a1710", [("DAAM", 104, "#8c1712"), ("Jhoola ..... 1 saans", 60, "#2a1710", "fell"), ("Ghoda ...... 1 naam", 60, "#2a1710", "fell"), ("Ghar wapas ..... —", 60, "#2a1710", "fell"), ("Udhaar band hai", 48, "#8c1712", "felli")]), 1, .3)
    put("rules", 2820, 360, board(900, 1180, "#24513a", "#eadcb2", [("MAIDAN KE NIYAM", 96, "#e2b84a"), ("1.  Baari baari khelo.", 68, "#eadcb2", "fell"), ("2.  Raat 2:15 tak hi khelna hai.", 68, "#eadcb2", "fell"), ("3.  Khilaune wapas rakho.", 68, "#eadcb2", "fell"), ("4.  Chautha jhoola kisi aur ka hai.", 68, "#eadcb2", "fell"), ("5.  Music baje to bhaago mat.", 68, "#eadcb2", "fell"), ("6.  Ghar koi nahi jaata.", 68, "#c86a4e", "fell"), ("—  Management", 54, "#e2b84a", "felli")], rule="#e2b84a"), 1, .30)
    im = board(780, 560, "#d9c691", "#2a1710", [("", 190), ("TALAAB GEHRA HAI", 84, "#8c1712"), ("Bachche akele na aayein", 56, "#2a1710", "fell")]); d = ImageDraw.Draw(im); [d.line([(x, 175 + 16 * np.sin((x + 50 * k) / 26) + 34 * k) for x in range(220, 562, 6)], fill="#1d4d78", width=9) for k in range(2)]; d.ellipse([352, 62, 428, 138], fill="#1b1410"); d.line([390, 138, 300, 80], fill="#1b1410", width=24); d.line([390, 138, 480, 80], fill="#1b1410", width=24); put("pond", 2020, 940, im, 0, .28)
    for i, (t, bg, fg) in enumerate((("JHOOLE", "#8c1712", "#eadcb2"), ("TALAAB", "#1d4d78", "#eadcb2"), ("GHODE", "#b7801a", "#241208"), ("GHAR", "#ddcda0", "#241208"), ("2:15", "#24513a", "#eadcb2"))):
        im = Image.new("RGB", (900, 200), bg); d = ImageDraw.Draw(im); txt(d, (430, 102), t, fit(d, t, "rye", 140, 640, 14), fg, 14); put(f"arrow{i}", 500, 1010 + i * 212, im, 1, .34)
    im = Image.new("RGB", (900, 420), "#b7801a"); d = ImageDraw.Draw(im); d.rectangle([14, 14, 885, 405], outline="#7a120e", width=9); txt(d, (450, 128), "KHILAUNA GHAR", fit(d, "KHILAUNA GHAR", "rye", 130, 800, 6), "#7a120e", 6); txt(d, (450, 268), "Bade ho gaye? Phir bhi aao.", ft("felli", 66), "#241208"); put("toys", 1420, 1520, im, 1, .3) if False else put("toys", 500, 2090, im, 1, .3)
    # cloth: awning stripes, kite, flag; coin plate; elephant's saddle cloth
    im = Image.new("RGB", (768, 768), "#d8cbaa"); d = ImageDraw.Draw(im); [d.rectangle([k * 192, 0, k * 192 + 95, 768], fill="#8c1712") for k in range(4)]; put("awning", 1420, 1010 - 10, im.crop((0, 0, 590, 500)) if False else im.resize((590, 500)), 0, 0, cloth=True)
    im = Image.new("RGB", (560, 560), "#5a2377"); d = ImageDraw.Draw(im); d.polygon([(0, 0), (560, 0), (0, 560)], fill="#c79a1a"); d.ellipse([190, 190, 370, 370], fill="#a81d18"); d.ellipse([232, 232, 328, 328], fill="#e5d6a8"); d.line([0, 560, 560, 0], fill="#241208", width=5); put("kite", 2700, 2560, im, 0, 0, cloth=True)
    im = Image.new("RGB", (900, 900), "#8c1712"); d = ImageDraw.Draw(im); [d.rectangle([30 + 26 * k, 30 + 26 * k, 869 - 26 * k, 869 - 26 * k], outline=c, width=14) for k, c in enumerate(("#e2b84a", "#1f6b52", "#e2b84a", "#e5d6a8"))]
    for i in range(8): t = i * np.pi / 4; star(d, 450 + 205 * np.sin(t), 450 - 205 * np.cos(t), 62, "#e2b84a", 4, .45, t); d.ellipse([450 + 135 * np.sin(t + .39) - 20, 450 - 135 * np.cos(t + .39) - 20, 450 + 135 * np.sin(t + .39) + 20, 450 - 135 * np.cos(t + .39) + 20], fill="#1f6b52")
    star(d, 450, 450, 96, "#e5d6a8", 8, .55); d.ellipse([408, 408, 492, 492], fill="#1d4d78"); put("saddle", 2600, 1560, im, 0, .5)
    im = Image.new("RGB", (560, 420), "#3a3630"); d = ImageDraw.Draw(im); txt(d, (280, 110), "EK SAANS", ft("rye", 76), "#d9c691", 4); d.rounded_rectangle([200, 190, 360, 216], 8, fill="#080706"); txt(d, (280, 300), "YAHAN PHOONKO", fit(d, "YAHAN PHOONKO", "cin", 52, 500, 2), "#d9c691", 2); put("coin", 2020, 1540, im, 0, .22)
    # plain painted boards for fences, stalls, see-saw and benches: red, blue, yellow, green, raw
    for i, c in enumerate(("#7d1c15", "#214d72", "#ad7c1c", "#28583f", "#8a7a62", "#c9bda0")): put(f"wood{i}", 500 + (i % 3) * 720, 2560 + (i // 3) * 520, Image.new("RGB", (700, 500), c), 1, .62 if i < 4 else .3)
    save("fair", a, h, ro, me, 2.2); json.dump(reg, open(HERE + "/fair.json", "w"), separators=(",", ":")); print(len(reg), "boards")


def chalk():
    """white and coloured drawings with alpha"""
    Q = 2048; im = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); reg = {}; r = np.random.default_rng(46); s = 2; big = Image.new("RGBA", (Q * s, Q * s), (0, 0, 0, 0)); d = ImageDraw.Draw(big); W, Y_, R_, B_, G_, P_ = "#e9e4d8", "#e0b03a", "#c23a28", "#3b78a8", "#4e8f4a", "#c9788a"; K = "#0c0907"
    def ln(p, c=W, w=9, j=3., n=9):
        p = np.array(p, float); q = []
        for a, b in zip(p, p[1:]): m = max(2, int(np.hypot(*(b - a)) / 26)); q += [a + (b - a) * t for t in np.linspace(0, 1, m)[:-1]]
        q = np.array(q + [p[-1]]); q[1:-1] += r.normal(0, j, (len(q) - 2, 2)); d.line([tuple(x * s) for x in q], fill=c, width=int(w * s), joint="curve")
    ci = lambda x, y, a, b=None, c=W, w=8, t0=0, t1=6.35: ln([(x + a * np.cos(t), y + (b or a) * np.sin(t)) for t in np.linspace(t0, t1, 26)], c, w, 1.6)
    def reg_(n, x0, y0, x1, y1): reg[n] = [round(x0 / Q, 5), round(1 - y1 / Q, 5), round(x1 / Q, 5), round(1 - y0 / Q, 5)]
    # hopscotch 2 1 5
    x0, y0, w = 20, 20, 150
    for k, (cols, t) in enumerate((((1,), "1"), ((1,), "2"), ((0.5, 1.5), "34"), ((1,), "5"), ((0.5, 1.5), "67"), ((1,), "8"))):
        y = y0 + 1200 - (k + 1) * 195
        for q, n in zip(cols, t): x = x0 + q * w; ln([(x, y), (x + w, y + 4), (x + w - 3, y + 193), (x + 2, y + 190), (x, y)], W, 8); d.text(((x + w / 2) * s, (y + 96) * s), n, font=ft("felli", 130 * s), fill=W, anchor="mm")
    ln([(x0 + 60, y0 + 30 + 0), (x0 + 400, y0 + 26)], R_, 10); d.text(((x0 + 225) * s, (y0 + 1250) * s), "2:15 SE PEHLE", font=ft("felli", 58 * s), fill=W, anchor="mm"); reg_("hop", 20, 20, 480, 1300)
    # stumps on the wall
    x, y = 520, 40
    for k in range(3): ln([(x + 70 + k * 85, y + 90), (x + 66 + k * 86, y + 640)], W, 15, 2.2)
    for k in range(2): ln([(x + 66 + k * 85, y + 78), (x + 160 + k * 85, y + 76)], W, 11, 1.4)
    ln([(x + 10, y + 644), (x + 310, y + 648)], W, 9); d.text(((x + 160) * s, (y + 30) * s), "OUT", font=ft("felli", 74 * s), fill=R_, anchor="mm"); reg_("stumps", 520, 40, 850, 700)
    # a family in front of the house; one has no face, one is scratched out
    x, y = 870, 40; ln([(x + 60, y + 520), (x + 60, y + 250), (x + 260, y + 110), (x + 460, y + 250), (x + 460, y + 520), (x + 60, y + 520)], W, 9); [ln([(x + a, y + b), (x + a + 70, y + b), (x + a + 70, y + b + 70), (x + a, y + b + 70), (x + a, y + b)], Y_, 8) for a, b in ((110, 290), (340, 290))]; ln([(x + 215, y + 520), (x + 215, y + 390), (x + 305, y + 390), (x + 305, y + 520)], W, 8); ci(x + 640, y + 110, 52, None, Y_, 9); [ln([(x + 640 + 68 * np.cos(t), y + 110 + 68 * np.sin(t)), (x + 640 + 104 * np.cos(t), y + 110 + 104 * np.sin(t))], Y_, 7) for t in np.arange(9) * .7]
    for k, (px, h_, c) in enumerate(((530, 190, B_), (610, 170, P_), (690, 105, R_), (760, 150, W))):
        b = y + 560; ci(x + px, b - h_, 25, None, c, 8); ln([(x + px, b - h_ + 25), (x + px, b - h_ * .36)], c, 8); ln([(x + px - 38, b - h_ * .52 - 14), (x + px, b - h_ * .64), (x + px + 38, b - h_ * .52 - 14)], c, 7); ln([(x + px - 26, b), (x + px, b - h_ * .36), (x + px + 26, b)], c, 7)
        if k < 3: [d.ellipse([(x + px + q * 9 - 3) * s, (b - h_ - 8) * s, (x + px + q * 9 + 3) * s, (b - h_ - 2) * s], fill=c) for q in (-1, 1)]; ci(x + px, b - h_ + 2, 12, 9, c, 5, .3, 2.8)
        else: [ln([(x + px - 44 + r.uniform(-12, 12), b - h_ - 40 + q * 15), (x + px + 44 + r.uniform(-12, 12), b - h_ - 25 + q * 15)], K, 10, 5) for q in range(12)]
    d.text(((x + 690) * s, (y + 600) * s), "MAIN", font=ft("felli", 42 * s), fill=R_, anchor="mm"); reg_("family", 870, 20, 1720, 680)
    # tally marks, arrow, words
    x, y = 520, 740
    for k in range(27): g = k // 5; q = k % 5; ln([(x + 20 + g * 110 % 550 + q * 17, y + 20 + g // 5 * 120), (x + 24 + g * 110 % 550 + q * 17, y + 105 + g // 5 * 120)] if q < 4 else [(x + 10 + g * 110 % 550, y + 90 + g // 5 * 120), (x + 92 + g * 110 % 550, y + 34 + g // 5 * 120)], W, 7, 2)
    reg_("tally", 520, 740, 1080, 990); d.text((1110 * s, 860 * s), "MUSKIN  7", font=ft("felli", 150 * s), fill=W, anchor="lm"); ln([(1110, 950), (1400, 940), (1720, 956)], R_, 9); reg_("name", 1090, 760, 1760, 980)
    d.text((530 * s, 1080 * s), "yahan mat rukna", font=ft("felli", 110 * s), fill=W, anchor="lm"); reg_("words", 510, 1005, 1280, 1150)
    # painted ornaments of the elephant: brow, eye open, eye shut, toe nails are geometry
    cx, cy = 260, 1690
    for R, c in ((235, Y_), (205, R_), (172, W), (140, G_), (104, Y_), (62, R_), (28, W)): d.polygon([((cx + R * (1 + .10 * np.cos(8 * t)) * np.cos(t)) * s, (cy + R * 1.18 * (1 + .10 * np.cos(8 * t)) * np.sin(t)) * s) for t in np.linspace(0, 6.284, 120)], fill=c)
    for t in np.arange(16) * np.pi / 8: d.ellipse([(cx + 188 * np.cos(t) - 10) * s, (cy + 222 * np.sin(t) - 10) * s, (cx + 188 * np.cos(t) + 10) * s, (cy + 222 * np.sin(t) + 10) * s], fill=W)
    reg_("brow", 0, 1390, 520, 1995)
    def eye(x, y, shut):
        a, b = 170, 92; t = np.linspace(0, np.pi, 40); up = [(x - a * np.cos(q), y - b * np.sin(q)) for q in t]; lo = [(x + a * np.cos(q), y + b * .62 * np.sin(q)) for q in t]; d.polygon([(p * s, q * s) for p, q in up + lo], fill="#e6dfcb" if not shut else "#40596b"); d.line([(p * s, q * s) for p, q in up + up[-1:]], fill=K, width=17 * s); d.line([(p * s, q * s) for p, q in lo], fill=K, width=11 * s); d.line([(x + a) * s, y * s, (x + a + 62) * s, (y - 26) * s], fill=K, width=14 * s)
        if not shut: d.ellipse([(x - 58) * s, (y - 74) * s, (x + 58) * s, (y + 44) * s], fill="#6b3a16"); d.ellipse([(x - 34) * s, (y - 50) * s, (x + 34) * s, (y + 20) * s], fill=K); d.ellipse([(x + 6) * s, (y - 46) * s, (x + 30) * s, (y - 22) * s], fill=W)
        else: [d.line([(x + q * 34) * s, (y + 46 - abs(q) * 6) * s, (x + q * 42) * s, (y + 84 - abs(q) * 8) * s], fill=K, width=10 * s) for q in range(-3, 4)]
        d.line([(p * s, (q - 46) * s) for p, q in up[4:-4]], fill=Y_, width=11 * s)
    eye(780, 1330, 0); reg_("eye", 590, 1170, 1030, 1420); eye(1240, 1330, 1); reg_("eyeshut", 1050, 1170, 1490, 1440)
    # leaf and dot border for trunk, ears, legs (strip) ; rocket number ; wheel of colours for the roundabout ; skull-like smile for the pipe mouth
    for k in range(12): x, y = 560 + k * 118, 1560; d.ellipse([(x - 44) * s, (y - 24) * s, (x + 44) * s, (y + 24) * s], fill=(Y_, R_, W, G_)[k % 4]); d.ellipse([(x + 52) * s, (y - 7) * s, (x + 66) * s, (y + 7) * s], fill=W)
    ln([(540, 1505), (1960, 1505)], Y_, 12, .6); ln([(540, 1615), (1960, 1615)], Y_, 12, .6); reg_("border", 540, 1490, 1960, 1630)
    d.text((740 * s, 1790 * s), "215", font=ft("rye", 230 * s), fill=W, anchor="mm"); reg_("n215", 540, 1660, 940, 1910)
    for k in range(9): t0, x, y = k * np.pi / 9, 1230, 1690; ln([(x - 260 * np.cos(t0), y + 220 * np.sin(t0) + 10), (x - 260 * np.cos(t0 + .02) * .86, y + 220 * np.sin(t0 + .02) * .72 + 10)], K, 13, 1)
    ln([(1230 - 262 * np.cos(t), 1700 + 222 * np.sin(t)) for t in np.linspace(0, np.pi, 24)], K, 20, 1); ln([(1230 - 226 * np.cos(t), 1700 + 158 * np.sin(t)) for t in np.linspace(0, np.pi, 24)], K, 12, 1); reg_("grin", 940, 1670, 1520, 1950)
    d.text((1740 * s, 1790 * s), "UPAR\nMAT\nDEKHO", font=ft("felli", 74 * s), fill=W, anchor="mm", align="center"); reg_("upar", 1540, 1660, 1960, 1930)
    a = np.asarray(big.resize((Q, Q), Image.LANCZOS), np.float32) / 255; al = a[..., 3]; c = a[..., :3]; i = nd.distance_transform_edt(al < .3, return_distances=False, return_indices=True); c = c[tuple(i)]; f, m, b = T.n01(461, 150, 900, .5), T.n01(462, 6, 200, 1.2), T.n01(463, 2, 14, 1.2); al = al * sm(f * .55 + m * .45 + .25 * (b - .5), .36, .52); al = np.clip(al, 0, 1) * .93; c = c * (.72 + .5 * m)[..., None]
    q = np.concatenate([c, al[..., None]], -1); Image.fromarray((np.clip(q, 0, 1) * 255 + .5).astype(np.uint8)).save(f"{OUT}/chalk_a.png", compress_level=1); Image.new("RGB", (16, 16), (128, 128, 255)).save(f"{OUT}/chalk_n.png"); Image.new("RGB", (16, 16), (255, 226, 0)).save(f"{OUT}/chalk_r.png"); json.dump(reg, open(HERE + "/chalk.json", "w"), separators=(",", ":")); print(len(reg), "drawings")


def pw():
    """pw_r/y/b/g/w: painted boards out of doors, grain runs along v (1 m): paint lifts along the grain, grey wood below"""
    g1, g2 = T.n01(471, 2, 900, .80, .035, 1.0), T.n01(472, 6, 1000, .55, .02, 1.0); big, mid, fine, tiny = T.n01(473, 2, 14, 1.2), T.n01(474, 4, 70, 1.5, .30, 1.0), T.n01(475, 60, 800, .8), T.n01(476, 400, 1000, .4)
    v = mid * .62 + big * .28 + g1 * .10 + (fine - .5) * .07; off = sm(v, .590, .602); under = sm(v, .562, .572) * (1 - off); crk = sm(T.n01(477, 30, 1000, .75, .03, 1.0), .72, .80) * (1 - off); gr = sm(g2, .52, .74); knot = np.zeros((N, N), np.float32); r = np.random.default_rng(478); Y, X = np.mgrid[:N, :N].astype(np.float32)
    for _ in range(7): cx, cy, q = r.integers(0, N), r.integers(0, N), r.uniform(14, 30); dx = (X - cx + N / 2) % N - N / 2; dy = (Y - cy + N / 2) % N - N / 2; knot = np.maximum(knot, np.exp(-(dx ** 2 + (dy / 1.5) ** 2) / q ** 2))
    wood = np.stack([.30 + .17 * g1, .262 + .150 * g1, .215 + .125 * g1], -1) * (.70 + .40 * big + .16 * (fine - .5))[..., None] * (1 - .55 * gr[..., None]) * (1 - .6 * knot[..., None]); h = (1 - off) * 2.4 - crk * 2.4 - gr * 2.6 * (.3 + .7 * off) + knot * 1.5 + (tiny - .5) * .5 - under * .8; dirt = (.76 + .36 * big) * (.94 + .12 * fine); ro = np.clip(.46 + .18 * (mid - .5) + .10 * (fine - .5), .2, 1) * (1 - off) + off * .90
    for k, c, u in (("r", "#8c1c15", "#c9bfa6"), ("y", "#b98618", "#7d2a1c"), ("b", "#1c5078", "#c9bfa6"), ("g", "#28603f", "#c2a24a"), ("w", "#c9c0aa", "#5c7f8a")):
        c, u = hexc(c), hexc(u); a = c * dirt[..., None]; fade = np.clip(T.n01(479, 2, 80, 1.3) * 1.8 - .6, 0, 1)[..., None]; a = a + (L_(a) * .7 + a * .3 + .05 - a) * fade * .5; a = a + (u * (.8 + .4 * mid)[..., None] - a) * under[..., None]; a = a * (1 - .62 * crk[..., None]); a = a + (wood - a) * off[..., None]; save("pw_" + k, a, h, ro, 0., 1.5)


def chute():
    """sheet steel of the slide: u across (0..1 = .74 m with both sides), v along (2 m). Trousers keep the middle bright, rust and paint sit at the sides"""
    big, mid, fine, tiny = T.n01(481, 2, 14, 1.2), T.n01(482, 5, 200, 1.2), T.n01(483, 60, 800, .8), T.n01(484, 400, 1000, .4); u, v = T.uv(); x = np.abs(u - .5) * 2; scr = sm(T.n01(485, 3, 1000, .55, .006, 1.0), .60, .74); scr2 = sm(T.n01(486, 3, 1000, .5, .05, 1.0), .72, .80); use = 1 - sm(x + .22 * (mid - .5), .30, .58); q = mid * .6 + big * .4 + .16 * (x - .45) + (fine - .5) * .14; ru = sm(q, .56, .60) * (1 - .82 * use); film_ = np.clip(1.5 * sm(q, .44, .60) * (1 - .55 * use), 0, 1); seam = np.exp(-((v - .02) * N / 3.) ** 2)
    st = np.array([.50, .495, .48]) * (.70 + .24 * mid + .16 * scr)[..., None]; rust = np.stack([.13 + .28 * fine, .06 + .11 * fine, .03 + .03 * fine], -1); a = st * (1 - .45 * film_[..., None]) + np.array([.24, .13, .07]) * .45 * film_[..., None]; a = a + (rust - a) * ru[..., None]; pt = sm(x + .10 * (mid - .5), .70, .74) * sm(1 - q, .40, .46); a = a + (hexc("#a83a22") * (.6 + .6 * mid)[..., None] - a) * pt[..., None]; a = a * (1 - .6 * seam[..., None])
    h = ru * fine * 3. - scr * .5 - scr2 * .8 + (T.noise(487, 2, 9, 1.2)) * 9. - seam * 5 + pt * 1.4 + tiny * .3; ro = np.clip(.26 + .16 * (mid - .5) + .34 * film_ + .10 * scr - .10 * use, .12, 1) * (1 - ru) + ru * .92; ro = ro * (1 - pt) + .5 * pt; save("chute", a, h, ro, np.clip(1 - ru - pt - .35 * film_, 0, 1) * .95, 1.4)


def rope():
    """three strands laid round each other; one turn and one lay length per tile"""
    u, v = T.uv(); p = (u * 3 + v * 1) % 1.; k = np.sin(np.pi * p) ** .6; th = np.sin(2 * np.pi * (u * 3 + v * 1) * 1 + 2 * np.pi * v * 26) * .5 + .5; f, m = T.n01(491, 80, 900, .6), T.n01(492, 2, 40, 1.2); a = np.array([.36, .285, .185]) * ((.32 + .68 * k) * (.80 + .20 * th) * (.75 + .5 * f) * (.75 + .5 * m))[..., None]; save("rope", a, k * 60 + th * 3 * k + f * 3, .92, 0., 1.0, o=np.clip(.3 + .7 * k, 0, 1))


def wallart():
    """what people painted and pasted on the playground's walls, with alpha -> wallart.json. mural: nine children hold hands, the middle one was never painted"""
    QW, QH, s = 4096, 2048, 2; big = Image.new("RGBA", (QW * s, QH * s), (0, 0, 0, 0)); d = ImageDraw.Draw(big); reg = {}; r = np.random.default_rng(47); K = "#241812"; F = lambda n, z: ft(n, int(z * s))
    P = lambda p: [(float(x) * s, float(y) * s) for x, y in p]
    def poly(p, c, o=K, w=5): d.polygon(P(p), fill=c); d.line(P(list(p) + [p[0], p[1]]), fill=o, width=int(w * s), joint="curve") if o else None
    def ell(x, y, a, b, c, o=K, w=5): d.ellipse([(x - a) * s, (y - b) * s, (x + a) * s, (y + b) * s], fill=c, outline=o, width=int(w * s) if o else 0)
    def line(p, c=K, w=5): d.line(P(p), fill=c, width=int(w * s), joint="curve"); [d.ellipse([(x - w / 2) * s, (y - w / 2) * s, (x + w / 2) * s, (y + w / 2) * s], fill=c) for x, y in (p[0], p[-1])]
    def text(x, y, t, n, z, c, o=None, ow=0, anc="mm"): d.text((x * s, y * s), t, font=F(n, z), fill=c, anchor=anc, stroke_width=int(ow * s), stroke_fill=o)
    def cell(n, x0, y0, x1, y1): reg[n] = [round((x0 + 1) / QW, 5), round(1 - (y1 - 1) / QH, 5), round((x1 - 1) / QW, 5), round(1 - (y0 + 1) / QH, 5)]
    curve = lambda p, n=10: catmull([[a, b, 0] for a, b in p], n)[:, :2]
    # ---- the mural: 9.2 x 2.3 m
    top = curve([(40, 330), (420, 150), (900, 70), (1500, 95), (2060, 48), (2700, 92), (3300, 60), (3760, 170), (4056, 360)], 14); base = curve([(4060, 1000), (3000, 1012), (2000, 1000), (1000, 1014), (36, 1002)], 14); d.polygon(P(np.r_[top, base]), fill="#8fb3bd")
    for (hx, hw, hh, c) in ((700, 900, 330, "#7f9f73"), (3300, 1000, 380, "#7a9a6c"), (2000, 1500, 230, "#6d9160")): d.polygon(P([(max(40, min(4056, hx + hw * q)), 860 - hh * np.cos(q * np.pi / 2) ** 1.3) for q in np.linspace(-1, 1, 40)] + [(min(4056, hx + hw), 1000), (max(40, hx - hw), 1000)]), fill=c)
    d.polygon(P(np.r_[curve([(38, 850), (1000, 820), (2050, 838), (3100, 815), (4058, 856)], 12), base]), fill="#5d8347")
    for k in range(150): x = r.uniform(70, 4030); y = r.uniform(870, 990); [line([(x, y), (x + q * 7 + r.normal(0, 2), y - r.uniform(16, 30))], "#3f6631", 4) for q in (-1, 0, 1)]
    for k in range(46): x = r.uniform(70, 4030); y = r.uniform(880, 985); c = ("#c84b3a", "#e8d9b0", "#d9a531", "#b86aa0")[k % 4]; [ell(x + 9 * np.cos(q), y + 9 * np.sin(q), 6, 6, c, None) for q in np.arange(5) * 1.2566]; ell(x, y, 5, 5, "#e9c64a", None)
    cx, cy = 560, 330
    for q in np.arange(18) * np.pi / 9: poly([(cx + 128 * np.cos(q - .11), cy + 128 * np.sin(q - .11)), (cx + 205 * np.cos(q), cy + 205 * np.sin(q)), (cx + 128 * np.cos(q + .11), cy + 128 * np.sin(q + .11))], "#d8762a", None)
    ell(cx, cy, 122, 122, "#e6b43c"); [(ell(cx + q * 42, cy - 18, 20, 26, "#f0ead8"), ell(cx + q * 42 + 9, cy - 12, 9, 12, K, None)) for q in (-1, 1)]; line(curve([(cx - 62, cy + 34), (cx - 30, cy + 66), (cx + 30, cy + 66), (cx + 62, cy + 34)]), K, 6); [ell(cx + q * 74, cy + 26, 17, 12, "#cf6a3a", None) for q in (-1, 1)]
    for x, y, k in ((1130, 235, 1.), (3010, 205, 1.15), (2680, 300, .7)): [ell(x + a * k, y + b * k, 62 * k, 40 * k, "#d9dccf", None) for a, b in ((-70, 10), (0, -16), (70, 8), (30, 18), (-30, 20))]
    for x, h in ((250, 430), (3890, 470)):
        poly([(x - 26, 900), (x - 17, 900 - h * .5), (x + 17, 900 - h * .5), (x + 28, 900)], "#6b4a2e"); [ell(x + a, 900 - h * .62 + b, 92, 78, "#3f6f3a", None) for a, b in ((-70, 0), (70, 6), (0, -70), (-34, -52), (40, -48), (0, 16))]; [ell(x + r.uniform(-120, 120), 900 - h * .62 + r.uniform(-110, 50), 12, 12, "#b8352a", None) for _ in range(12)]
    # this house, right on the wall: many dark windows, one lit, someone in it
    x, y = 3480, 760; poly([(x - 210, y), (x - 210, y - 230), (x + 210, y - 230), (x + 210, y)], "#d6c9a8"); poly([(x - 240, y - 228), (x - 150, y - 340), (x + 150, y - 340), (x + 240, y - 228)], "#8f2f24"); poly([(x - 62, y), (x - 62, y - 330), (x, y - 420), (x + 62, y - 330), (x + 62, y)], "#cdbf9c"); poly([(x - 26, y), (x - 26, y - 82), (x, y - 100), (x + 26, y - 82), (x + 26, y)], "#4a2a1a")
    for a in (-168, -108, 108, 168):
        for b in (-80, -180): on = a == -108 and b == -180; poly([(x + a - 19, y + b + 30), (x + a - 19, y + b - 30), (x + a + 19, y + b - 30), (x + a + 19, y + b + 30)], "#f0c24a" if on else "#2c3440"); (ell(x + a, y + b - 4, 8, 10, K, None), poly([(x + a - 13, y + b + 29), (x + a - 9, y + b + 7), (x + a + 9, y + b + 7), (x + a + 13, y + b + 29)], K, None)) if on else line([(x + a, y + b - 28), (x + a, y + b + 28)], "#d6c9a8", 3)
    poly([(x - 19, y - 250), (x - 19, y - 312), (x + 19, y - 312), (x + 19, y - 250)], "#2c3440")
    # an empty swing
    x = 800; [line([(x + q, 880), (x + q * .72, 560)], "#a33a2a", 11) for q in (-120, 120)]; line([(x - 92, 562), (x + 92, 562)], "#a33a2a", 12); [line([(x + q, 565), (x + q - 26, 770)], K, 4) for q in (-36, 36)]; line([(x - 74, 772), (x + 22, 768)], "#6b4a2e", 13)
    mask = Image.new("L", big.size, 0); md = ImageDraw.Draw(mask)
    def child(x, by, H, skin, hair, style, dress, c1, c2, look, smile, void=False):
        """painted the way sign painters paint children: round head, stiff clothes, arms to both sides"""
        g = lambda a, b: (x + a * H, by - b * H)
        if void:
            sh = [("p", [g(-.31, .43), g(-.10, .70), g(.10, .70), g(.31, .43), g(.27, .40), g(.12, .56), g(.14, .36), g(.10, .0), g(.02, .0), g(0, .30), g(-.02, 0), g(-.10, 0), g(-.14, .36), g(-.12, .56), g(-.27, .40)]), ("e", (*g(0, .85), .135 * H, .15 * H))]
            for k, q in sh: md.polygon(P(q), fill=255) if k == "p" else md.ellipse([(q[0] - q[2]) * s, (q[1] - q[3]) * s, (q[0] + q[2]) * s, (q[1] + q[3]) * s], fill=255)
            return
        for q in (-1, 1):                                                                            # legs, socks, shoes, arms
            line([g(q * .065, .36), g(q * .070, .06)], K, .072 * H + 9); line([g(q * .065, .36), g(q * .070, .06)], skin, .072 * H); line([g(q * .070, .13), g(q * .070, .05)], "#e6e0d0", .074 * H); ell(*g(q * .082, .022), .062 * H, .030 * H, "#2a1a14")
            line([g(q * .10, .66), g(q * .21, .55), g(q * .312, .425)], K, .062 * H + 9); line([g(q * .10, .66), g(q * .21, .55), g(q * .312, .425)], skin, .062 * H); line([g(q * .09, .665), g(q * .175, .59)], K, .092 * H + 9); line([g(q * .09, .665), g(q * .175, .59)], c1, .092 * H)
        if dress == "frock": poly([g(-.095, .70), g(-.085, .50), g(-.20, .27), g(.20, .27), g(.085, .50), g(.095, .70)], c1); [line([g(q * .035, .50), g(q * .085, .28)], K, 3) for q in (-2, -1, 0, 1, 2)]; poly([g(-.090, .525), g(-.088, .485), g(.088, .485), g(.090, .525)], c2); [ell(*g(q * .055, .33 + .05 * (k % 2)), 5, 5, c2, None) for k, q in enumerate((-2.6, -1.4, -.1, 1.2, 2.5))]
        elif dress == "kurta": poly([g(-.105, .70), g(-.125, .28), g(.125, .28), g(.105, .70)], c1); line([g(0, .69), g(0, .52)], c2, 7); [ell(*g(0, .66 - .05 * k), 4, 4, K, None) for k in range(3)]
        else: poly([g(-.105, .70), g(-.108, .42), g(.108, .42), g(.105, .70)], c1); poly([g(-.112, .44), g(-.130, .25), g(-.012, .25), g(0, .34), g(.012, .25), g(.130, .25), g(.112, .44)], c2); line([g(0, .70), g(0, .45)], K, 3); [poly([g(q * .01, .70), g(q * .07, .715), g(q * .055, .65)], "#e6e0d0", K, 3) for q in (-1, 1)]; poly([g(-.012, .69), g(.012, .69), g(.018, .56), g(0, .535), g(-.018, .56)], "#8c1712", K, 3) if dress == "uniform" else None
        line([g(0, .74), g(0, .69)], skin, .07 * H); hx, hy = g(0, .85); a, b = .125 * H, .138 * H
        if style == "plaits": ell(hx, hy - .020 * H, a * 1.10, b * 1.06, hair); [(line([(hx + q * a * 1.0, hy + b * .2), (hx + q * a * 1.38, hy + b * .75), (hx + q * a * 1.30, hy + b * 1.35)], hair, .050 * H), poly([(hx + q * a * 1.34 - 22, hy + b * .72 - 12), (hx + q * a * 1.34 + 22, hy + b * .72 + 12), (hx + q * a * 1.34 + 22, hy + b * .72 - 12), (hx + q * a * 1.34 - 22, hy + b * .72 + 12)], c2, K, 3)) for q in (-1, 1)]
        elif style == "long": poly([(hx - a * 1.22, hy + b * 1.25), (hx - a * 1.18, hy - b * .3), (hx - a * .6, hy - b * 1.12), (hx + a * .6, hy - b * 1.12), (hx + a * 1.18, hy - b * .3), (hx + a * 1.22, hy + b * 1.25)], hair)
        [ell(hx + q * a * .98, hy + b * .10, 11, 15, skin, K, 4) for q in (-1, 1)]; ell(hx, hy, a, b, skin)
        cap = [(hx + a * 1.02 * np.cos(t), hy - b * 1.03 * np.sin(t)) for t in np.linspace(-.05, np.pi + .05, 26)]; poly(cap + [(hx - a * .72, hy - b * .36), (hx - a * .25, hy - b * .52), (hx + a * .1, hy - b * .40), (hx + a * .55, hy - b * .55), (hx + a * .85, hy - b * .30)], hair, hair, 3)
        if style == "cap": poly([(hx - a * 1.05, hy - b * .42), (hx - a * .9, hy - b * 1.12), (hx + a * .9, hy - b * 1.12), (hx + a * 1.05, hy - b * .42)], c2); poly([(hx + look * a * .2, hy - b * .44), (hx + look * a * 1.55, hy - b * .30), (hx + look * a * 1.5, hy - b * .20), (hx + look * a * .1, hy - b * .30)], c2)
        for q in (-1, 1): ell(hx + q * a * .42, hy + b * .05, 13, 17, "#f2ecdc", K, 3); ell(hx + q * a * .42 + look * 7, hy + b * .07, 6.5, 9, K, None); line([(hx + q * a * .42 - 13, hy - b * .22), (hx + q * a * .42 + 13, hy - b * .24)], K, 4); ell(hx + q * a * .60, hy + b * .40, 12, 8, "#c96a4a", None)
        line([(hx + look * 3, hy + b * .16), (hx + look * 8, hy + b * .30), (hx, hy + b * .32)], K, 3); w = a * smile; m = curve([(hx - w, hy + b * .46), (hx - w * .4, hy + b * .64), (hx + w * .4, hy + b * .64), (hx + w, hy + b * .46)]); line(m, K, 4)
        if smile > .55: d.polygon(P(np.r_[m, [(hx + w * .4, hy + b * .54), (hx - w * .4, hy + b * .54)]]), fill="#f2ecdc"); line(np.r_[m, [(hx + w * .4, hy + b * .54), (hx - w * .4, hy + b * .54)], m[:1]], K, 3); [line([(hx + w * q, hy + b * .50), (hx + w * q, hy + b * .63)], K, 2) for q in np.linspace(-.7, .7, 7)]
    S1, S2, S3 = "#a86f48", "#8a5836", "#c48e63"; H = 432; sp = .624 * H; mid_ = 2050
    kids = ((-4, S1, "#1d1512", "plaits", "frock", "#b63f34", "#e6d9b0", .40), (-3, S3, "#2b1a10", "short", "uniform", "#dcd6c4", "#33506e", .46), (-2, S2, "#1a1210", "long", "frock", "#3e7f8c", "#e2b84a", .38), (-1, S1, "#1d1512", "cap", "shorts", "#d6a02e", "#a8372a", .82), (0,), (1, S3, "#1d1512", "plaits", "frock", "#c97f9a", "#f0e6cf", .84), (2, S1, "#1a1210", "short", "kurta", "#e0d6bd", "#c0752a", .42), (3, S2, "#1d1512", "short", "uniform", "#dcd6c4", "#5b3a2a", .36), (4, S3, "#3a2415", "long", "frock", "#5d7f3c", "#e6d9b0", .44))
    for q in kids:
        if q[0] == 0: child(mid_, 930, H, 0, 0, 0, 0, 0, 0, 0, 0, True)
        else: child(mid_ + q[0] * sp, 930 + 6 * (q[0] % 2), H, q[1], q[2], q[3], q[4], q[5], q[6], -np.sign(q[0]), q[7])
    big.paste((0, 0, 0, 0), (0, 0), mask); text(mid_, 205, "HUM  SAB  EK  HAIN", "rye", 176, "#a8231a", "#efe3c4", 9); text(3010, 962, "banaya: bachchon ne, 2:15", "felli", 44, "#efe3c4"); cell("mural", 0, 0, 4096, 1024)
    # ---- letters for beginners, painted straight on the wall
    x0, y0 = 0, 1024; d.rectangle([(x0 + 14) * s, (y0 + 14) * s, (x0 + 1186) * s, (y0 + 786) * s], fill="#d9d2ba", outline="#2f5d7d", width=14 * s); text(x0 + 600, y0 + 72, "AAO SEEKHEIN", "rye", 72, "#2f5d7d")
    for k, (l, w) in enumerate((("A", "AKELA"), ("B", "BAND"), ("C", "CHAABI"), ("D", "DARWAZA"), ("E", "EK AUR"), ("G", "GHAR"), ("J", "JHOOLA"), ("K", "KAL"), ("M", "MEHMAAN"), ("R", "RUKO"), ("S", "SAANS"), ("T", "TUM"))):
        x, y = x0 + 50 + (k % 4) * 278, y0 + 130 + (k // 4) * 212; c = ("#a8231a", "#2f6d4a", "#c0752a", "#33506e")[(k + k // 4) % 4]; d.rectangle([x * s, y * s, (x + 262) * s, (y + 198) * s], outline="#8f8568", width=4 * s); text(x + 131, y + 78, l, "play", 128, c); text(x + 131, y + 168, w, "type", 40, K)
    cell("letters", x0, y0, x0 + 1200, y0 + 800)
    # ---- panel of the ice cart
    x0, y0 = 1200, 1024; d.rectangle([x0 * s, y0 * s, (x0 + 1024) * s, (y0 + 512) * s], fill="#d9a531"); d.rectangle([(x0 + 18) * s, (y0 + 18) * s, (x0 + 1006) * s, (y0 + 494) * s], outline="#8c1712", width=12 * s); text(x0 + 520, y0 + 128, "THANDI", "rye", 150, "#8c1712", "#f2e6c8", 6); text(x0 + 520, y0 + 292, "KULFI", "rye", 190, "#174f80", "#f2e6c8", 7); text(x0 + 520, y0 + 430, "GOLA  2 rs   ·   YAAD  1 rs", "type", 48, "#3a1a10")
    for q in (-1, 1): x, y = x0 + 512 + q * 420, y0 + 250; poly([(x - 48, y - 130), (x + 48, y - 130), (x + 30, y + 92), (x - 30, y + 92)], "#efe0b8"); line([(x, y + 94), (x, y + 178)], "#a5763f", 13); [ell(x + r.uniform(-26, 26), y + r.uniform(-110, 60), 5, 5, "#5d7f3c", None) for _ in range(9)]
    cell("kulfi", x0, y0, x0 + 1024, y0 + 512)
    # ---- drinking water
    x0, y0 = 1200, 1536; d.rectangle([x0 * s, y0 * s, (x0 + 512) * s, (y0 + 256) * s], fill="#1f5d86"); d.rectangle([(x0 + 10) * s, (y0 + 10) * s, (x0 + 502) * s, (y0 + 246) * s], outline="#e6e0d0", width=6 * s); text(x0 + 256, y0 + 82, "PEENE KA", "rye", 66, "#e6e0d0"); text(x0 + 256, y0 + 168, "PAANI", "rye", 92, "#e6e0d0"); text(x0 + 270, y0 + 128, "mat peena", "felli", 118, "#a8231a"); cell("paani", x0, y0, x0 + 512, y0 + 256)
    x0, y0 = 1712, 1536; text(x0 + 256, y0 + 150, "USE", "rye", 176, "#f0e8d2", "#1b1b1b", 5); text(x0 + 256, y0 + 322, "ME", "rye", 200, "#f0e8d2", "#1b1b1b", 5); text(x0 + 256, y0 + 456, "main bhookha hoon", "felli", 58, "#d9a531"); cell("useme", x0, y0, x0 + 512, y0 + 512)
    # ---- a lost child
    x0, y0 = 2224, 1024; d.rectangle([x0 * s, y0 * s, (x0 + 512) * s, (y0 + 720) * s], fill="#d8cfb4"); text(x0 + 256, y0 + 62, "GUMSHUDA", "play", 74, "#8c1712"); line([(x0 + 40, y0 + 112), (x0 + 472, y0 + 112)], K, 4); d.rectangle([(x0 + 116) * s, (y0 + 134) * s, (x0 + 396) * s, (y0 + 470) * s], fill="#8f8a7a", outline=K, width=4 * s); X, Y = x0 + 256, y0 + 300
    poly([(X - 118, y0 + 468), (X - 92, y0 + 392), (X - 34, y0 + 372), (X + 34, y0 + 372), (X + 92, y0 + 392), (X + 118, y0 + 468)], "#3c3a36", None); ell(X, Y, 62, 78, "#c9c2ae", None); d.pieslice([(X - 68) * s, (Y - 92) * s, (X + 68) * s, (Y + 52) * s], 180, 360, fill="#26231f")
    for k in range(60): q = r.normal(0, 1, 2) * [30, 34]; line([(X + q[0] - 30, Y + q[1] + 8), (X + q[0] + 34, Y + q[1] - 6 + r.normal(0, 5))], ("#c9c2ae", "#a39c8a", "#8a8474")[k % 3], 5)
    for k, t in enumerate(("Umar 7 saal. Laal cycle.", "Aakhri baar jhoole par", "dekha gaya: 2:15", "Mile to darwaza mat kholna.")): text(x0 + 256, y0 + 512 + k * 48, t, "type", 32, "#8c1712" if k == 3 else K)
    cell("missing", x0, y0, x0 + 512, y0 + 720)
    # ---- poster of the fair
    x0, y0 = 2736, 1024; d.rectangle([x0 * s, y0 * s, (x0 + 640) * s, (y0 + 900) * s], fill="#8c1712"); d.rectangle([(x0 + 20) * s, (y0 + 20) * s, (x0 + 620) * s, (y0 + 880) * s], outline="#e2b84a", width=8 * s); text(x0 + 320, y0 + 104, "AAJ RAAT", "rye", 104, "#f2ddb0"); text(x0 + 320, y0 + 236, "MELA", "rye", 178, "#e2b84a", "#2a0705", 5); X, Y = x0 + 320, y0 + 660
    poly([(X - 230, Y - 180), (X, Y - 310), (X + 230, Y - 180)], "#e2b84a"); [poly([(X - 230 + k * 92, Y - 180), (X - 230 + k * 92 + 46, Y - 180), (X, Y - 310)], "#f2ddb0", None) for k in range(5)]; line([(X, Y - 180), (X, Y + 70)], "#e2b84a", 14); poly([(X - 230, Y + 70), (X + 230, Y + 70), (X + 200, Y + 112), (X - 200, Y + 112)], "#e2b84a")
    for q in (-150, -55, 60, 150): x, y = X + q, Y - 20 + 16 * np.sin(q); line([(x, Y - 180), (x, Y + 70)], "#f2ddb0", 5); ell(x, y, 34, 18, "#f2ddb0", None); poly([(x + 20, y - 8), (x + 34, y - 48), (x + 58, y - 34), (x + 38, y - 24), (x + 34, y + 2)], "#f2ddb0", None); [line([(x + a, y + 10), (x + a + b, y + 46)], "#f2ddb0", 7) for a, b in ((-22, -10), (-14, 6), (16, 14), (24, 0))]
    text(x0 + 320, y0 + 836, "2:15 BAJE. BACHCHE AKELE AAYEIN.", "type", 28, "#f2ddb0"); cell("mela", x0, y0, x0 + 640, y0 + 900)
    # ---- how tall are you? a scale 0.6 .. 2.6 m: 1024 px = 2.0 m
    x0, y0 = 3376, 1024; d.rectangle([(x0 + 60) * s, y0 * s, (x0 + 130) * s, (y0 + 1024) * s], fill="#d9a531", outline=K, width=4 * s)
    for k in range(41): y = y0 + 1024 - k * 25.6; line([(x0 + 60, y), (x0 + (112 if k % 2 == 0 else 88), y)], K, 4 if k % 2 == 0 else 2); text(x0 + 32, y, str(60 + 5 * k), "type", 26, K) if k % 4 == 0 else None
    for k, (cm, t) in enumerate(((98, "3 saal"), (109, "5 saal"), (118, "7 saal"), (119, "7 saal"), (118, "7 saal"), (241, "?"))): y = y0 + 1024 - (cm - 60) * 5.12 + (k == 4) * 14 - (k == 3) * 12; line([(x0 + 130, y), (x0 + 168, y)], "#a8231a", 5); text(x0 + 172, y, t, "felli", 30 if k < 5 else 60, "#a8231a", None, 0, "lm")
    cell("height", x0, y0, x0 + 256, y0 + 1024)
    # ---- small hands in wet paint, and one that is not small
    x0, y0 = 3632, 1024
    def hand(x, y, u, a, c):
        R = lambda p, q: (x + (p * np.cos(a) - q * np.sin(a)) * u, y + (p * np.sin(a) + q * np.cos(a)) * u)
        d.polygon(P([R(.46 * np.cos(t), .50 * np.sin(t)) for t in np.linspace(0, 6.28, 30)]), fill=c)
        for k, (ang, l) in enumerate(((-2.65, .62), (-2.02, .92), (-1.62, 1.05), (-1.25, .96), (-.88, .74))): line([R(.36 * np.cos(ang), .36 * np.sin(ang)), R((.36 + l) * np.cos(ang), (.36 + l) * np.sin(ang))], c, .20 * u)
    for k in range(9): hand(x0 + 70 + (k % 4) * 100 + r.normal(0, 10), y0 + 90 + (k // 4) * 120, 40, r.normal(0, .3), ("#a8231a", "#174f80", "#d9a531", "#2f6d4a")[k % 4])
    hand(x0 + 370, y0 + 345, 84, .2, "#5a120d"); cell("hands", x0, y0, x0 + 464, y0 + 464)
    # ---- age: paint fades, flakes off with the plaster; paper tears and runs
    im = np.asarray(big.resize((QW, QH), Image.LANCZOS), np.float32) / 255; a, al = im[..., :3], im[..., 3]; tl = lambda q: np.tile(q, (1, 2)); b, m, f, st = (tl(T.n01(k_, *q)) for k_, q in ((481, (2, 16, 1.2)), (482, (6, 200, 1.3)), (483, (60, 900, .8)), (484, (2, 120, 1.15, .10, 1.))))
    c = a * ((.78 + .34 * b) * (.94 + .12 * f))[..., None]; c = c + (L_(c) * .75 + .13 - c) * (.18 + .34 * sm(m, .4, .8))[..., None]; c = c * (1 - .30 * np.clip(st * 2.2 - 1.15, 0, 1))[..., None]; v = m * .58 + b * .42 + (f - .5) * .14; wear = np.zeros((QH, QW), np.float32) + .30
    def area(n, w): u0, v0, u1, v1 = reg[n]; return (slice(max(0, round((1 - v1) * QH) - 2), round((1 - v0) * QH) + 3), slice(max(0, round(u0 * QW) - 2), round(u1 * QW) + 3)), w
    for n, w in (("letters", .25), ("kulfi", .22), ("paani", .30), ("useme", .20), ("missing", .06), ("mela", .16), ("height", .26), ("hands", .22)): k_, w = area(n, w); wear[k_] = w
    al = al * (1 - sm(v, .80 - .5 * wear, .815 - .5 * wear)) * (1 - .10 * f)
    for n in ("missing", "mela"):                                                                  # torn corner, damp lower edge
        k_, _ = area(n, 0); hh, ww = al[k_].shape; yy, xx = np.mgrid[0:hh, 0:ww]; cor = (ww - xx) * (.8 if n == "mela" else 1.3) + yy * (1.1 if n == "mela" else 3.) if n == "mela" else xx * 1.2 + (hh - yy) * 1.0; lim = 210 if n == "mela" else 120; al[k_] *= sm(cor + 60 * (m[k_] - .5) + 14 * (f[k_] - .5), lim - 2, lim + 2); c[k_] *= (1 - .35 * sm(yy / hh + .3 * (m[k_] - .5), .72, 1.))[..., None]; al[k_] *= sm(np.minimum(np.minimum(xx, ww - xx), np.minimum(yy, hh - yy)).astype(np.float32) - 5 * m[k_], 1, 3)
    for _ in range(5): w_ = al[..., None]; c = np.where(w_ > .02, c, nd.uniform_filter(c * w_, (9, 9, 1)) / np.maximum(nd.uniform_filter(w_, (9, 9, 1)), 1e-3))     # colour runs on under the clear parts: no dark seams
    q8 = lambda q: (np.clip(q, 0, 1) * 255 + .5).astype(np.uint8); Image.fromarray(np.dstack([q8(c), q8(al)])).save(f"{OUT}/wallart_a.png", compress_level=1); h = np.clip(al, 0, 1) * 1.6 + (f - .5) * .8 + m * 1.2; Image.fromarray(q8(T.normal(h, 1.) if False else np.dstack([.5 - (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .16, .5 + (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .16, np.ones_like(h)]))).save(f"{OUT}/wallart_n.png", compress_level=1); Image.fromarray(np.dstack([np.full_like(h, 1) * 255, q8(.74 + .2 * (m - .5)), 0 * h]).astype(np.uint8)).save(f"{OUT}/wallart_r.png", compress_level=1)
    json.dump(reg, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "wallart.json"), "w")); print("  wallart", reg.keys())


def peelb():
    """order in which plaster falls off a wall or grass gives way to mud: patches with torn edges, 2.4 m; equal area for every step (peel_a is for paper: strips)"""
    f = T.n01(501, 2, 11, 1.15) * .66 + T.n01(502, 8, 90, 1.35) * .27 + (T.n01(503, 60, 500, 1.0) - .5) * .10; d = T.voronoi(504, 260, k=2)[0]; e = (d[..., 1] - d[..., 0]) * 16; f = f - .035 * sm(-e, -.35, 0) * sm(T.n01(505, 3, 40, 1.2), .4, .6); r = np.argsort(np.argsort(f.ravel())).reshape(N, N) / (N * N); r = nd.gaussian_filter(r, .8, mode="wrap"); Image.fromarray((np.stack([r] * 3, -1) * 255 + .5).astype(np.uint8)).save(f"{OUT}/peelb_a.png", compress_level=1); print("  peelb")


if __name__ == "__main__":
    for n in sys.argv[1:]: globals()[n]()
