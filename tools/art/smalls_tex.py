"""python smalls_tex.py : one 4096 sheet (material 'smalls') for all the small things of the house. 8 x 8 cells of 512 px: real surfaces (0.2 m wide) and little pictures. Cell names in CELLS, used by smalls.py"""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd
S = "/tmp/claude-0/s/544605272764/scratchpad"; TEX = S + "/tex/"; C = 512; N = 4096
CELLS = """brass brass_d gilt silver copper iron steel lead
porc_w porc_b porc_r porc_g ivory bake_k bake_b lac_k
mahog walnut ebony oak leath_r leath_g leath_b leath_k
paper paper_o card pages linen felt straw cork
wax bread apple pear orange cheese ham cake
en_w en_c en_g pnt_r pnt_y pnt_b rubber lac_r
spines1 spines2 spines3 covers photos news letter music
dial cards labels map bells clock1 clock2 radio""".split()
lin = lambda c: np.where(c <= .04045, c / 12.92, ((np.clip(c, 0, 1) + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-9, None) ** (1 / 2.4) - .055)
hexc = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32); rn = np.random.default_rng(5)
F = "/usr/share/fonts/truetype/"


def font(kind, s):
    import subprocess
    f = subprocess.run(["fc-match", "-f", "%{file}", kind], capture_output=True, text=True).stdout; return ImageFont.truetype(f, s)
SERIF, SERB, SERI, HAND = "Caladea", "Caladea:bold", "Caladea:italic", "FreeSerif:italic"
def fb(q, sd, m="wrap"): n = nd.gaussian_filter(np.random.default_rng(sd).normal(size=(C, C)), q, mode=m); return (n / n.std()).astype(np.float32)
def flat(c): return np.ones((C, C, 3), np.float32) * hexc(c)
def crop(name, x=300, y=300, s=512): return [np.asarray(Image.open(f"{TEX}{name}_{k}.png").convert("RGB").crop((x, y, x + s, y + s)).resize((C, C), Image.LANCZOS), np.float32) / 255 for k in "anr"]
def pack(a, r=.5, m=0., h=None, k=1., o=1.):
    n = np.zeros((C, C, 3), np.float32) + [.5, .5, 1]
    if h is not None: dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5 * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5 * k; n = np.stack([-dx, dy, np.ones_like(h)], -1); n = n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5
    f = lambda q: np.broadcast_to(np.asarray(q, np.float32), (C, C)); return a, n, np.stack([f(o), f(r), f(m)], -1)
def metal(c, dark, r0, r1, amt, sd, m=1.): t = np.clip(fb(9, sd) * .35 + fb(2, sd + 1) * .2 + amt, 0, 1)[..., None]; a = flat(c) * (1 - t) + flat(dark) * t; s = np.abs(fb(1.0, sd + 2)); return pack(a * (1 + .03 * fb(1, sd + 3))[..., None], np.clip(r0 + (r1 - r0) * t[..., 0] + .03 * fb(3, sd + 4), .06, 1), m * (1 - .3 * t[..., 0]), fb(1.5, sd + 5) * .15 + fb(20, sd + 6) * .8, .6)
def glaze(a, r=.13, sd=1, craze=.10): d = cells(sd, 160); l = np.clip(1 - d / 1.4, 0, 1); return pack(a * (1 - craze * l)[..., None] * (1 + .02 * fb(30, sd))[..., None], r + .05 * l, 0, fb(24, sd + 3) * 1.2 - l * .3, .7)
def cells(sd, n):
    from scipy.spatial import cKDTree
    p = np.random.default_rng(sd).random((n, 2)); p = (p[:, None] + [[i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]).reshape(-1, 2) * C; y, x = np.mgrid[0:C, 0:C]; d, _ = cKDTree(p).query(np.stack([x, y], -1).reshape(-1, 2), k=2); return (d[:, 1] - d[:, 0]).reshape(C, C).astype(np.float32)
def leather(c, sd, r=.42): d = cells(sd, 5200); g = np.clip(d / 3.2, 0, 1); w = np.clip(fb(26, sd + 1) * .3, 0, 1); a = flat(c) * (.72 + .28 * g + .05 * fb(14, sd))[..., None] * (1 + .45 * w)[..., None]; return pack(a, r + .12 * (1 - g) + .1 * w, 0, nd.gaussian_filter(g, .8) * 2.2, .8)
def wood(n, x=200, y=200): a, nn, r = crop(n, x, y, 420); return a, nn, r
def print2(c, bg, fg, thr=.5):
    """transfer print on china, cut out of a museum silk"""
    q = np.load(f"{S}/dl/sim/cells/{c}.npy").mean(-1); q = np.asarray(Image.fromarray(q).resize((C, C), Image.LANCZOS)); q = q - nd.gaussian_filter(q, 40, mode="wrap"); m = np.clip(nd.gaussian_filter(q, .8, mode="wrap") / q.std() * .8 + thr, 0, 1)[..., None]; return flat(bg) * (1 - m) + flat(fg) * m


def pic(draw, bg="#d8c9a4", rough=.85, age=.5, sd=3, metal_=None):
    im = Image.new("RGB", (C, C), bg); D = ImageDraw.Draw(im); draw(im, D); a = np.asarray(im, np.float32) / 255; t = np.clip(fb(40, sd) * .3 + .25, 0, 1)[..., None] * age; a = a * (1 - .35 * t) * (1 - t * (1 - np.array([1, .93, .78], np.float32))); return pack(a * (1 + .02 * fb(1, sd + 1))[..., None], rough, 0, fb(1.2, sd + 2) * .25 + fb(8, sd + 3) * .5, .6)


def spines(sd):
    r = np.random.default_rng(sd); a = np.zeros((C, C, 3), np.float32); h = np.zeros((C, C), np.float32); ro = np.full((C, C), .5, np.float32); me = np.zeros((C, C), np.float32); W = C // 8; TI = ["THE HOUSE", "ANATOMIA", "CLOCKS", "DREAMS", "ATLAS", "HYMNS", "WINTER", "THE GUEST", "OPTICKS", "HISTORIA", "SLEEP", "MIRRORS", "FAUNA", "LETTERS", "TIDES", "THE CHILD", "ORCHARDS", "MEMORY", "VOL. II", "VOL. VII", "ARCHITECT", "THE SWING", "FIRE", "POEMS"]
    for i in range(8):
        c = r.choice(["#4a1512", "#1d3226", "#2a1c12", "#1b2436", "#5a3a1c", "#3a2a1a", "#6b5230", "#30121c", "#1a1a18", "#54472e"]); g = r.choice(["#c9a04a", "#b98f3c", "#d8c08a"]); L = leather(c, sd * 9 + i, .46); x = np.linspace(-1, 1, W); rnd = np.sqrt(np.clip(1 - (x * .96) ** 2, 0, 1)); im = Image.new("L", (C, W), 0); D = ImageDraw.Draw(im); n = r.integers(4, 7); bands = [(k + .5 + r.uniform(-.05, .05)) * C / (n + 1) + C / (2 * (n + 1)) for k in range(n)]
        for b in bands: D.rectangle([b - 9, 5, b - 7, W - 6], fill=220); D.rectangle([b + 7, 5, b + 9, W - 6], fill=220)
        for b in (12, C - 14): D.rectangle([b, 3, b + 3, W - 4], fill=255); D.rectangle([b + 7, 3, b + 8, W - 4], fill=180)
        t = r.choice(TI); f = font(SERB, 27 if len(t) < 8 else 21); w = D.textlength(t, font=f); m0 = (bands[0] + bands[1]) / 2; D.text((m0 - w / 2 if w < bands[1] - bands[0] - 20 else bands[0] + 14, W / 2 - 17), t, font=f, fill=255)
        for k in range(1, n - 1): q = (bands[k] + bands[k + 1]) / 2; D.ellipse([q - 8, W / 2 - 8, q + 8, W / 2 + 8], outline=230, width=2); D.line([q - 15, W / 2, q + 15, W / 2], fill=200, width=2); D.line([q, W / 2 - 15, q, W / 2 + 15], fill=200, width=2)
        G = np.rot90(np.asarray(im, np.float32), -1) / 255; G = G * np.clip(.75 + .4 * nd.gaussian_filter(r.normal(size=G.shape), 3) * 3, 0, 1); bump = sum(np.exp(-((np.arange(C) - b) / 5.5) ** 2) for b in bands)[:, None]; sl = slice(i * W, (i + 1) * W); wear = np.clip(np.abs(np.linspace(-1, 1, C))[:, None] ** 12 * .7 + .25 * bump * rnd, 0, 1)[..., None]
        a[:, sl] = (L[0][:, :W] * (1 - .5 * wear) + .5 * wear * hexc("#8a6a48")) * (1 - G[..., None]) + hexc(g) * G[..., None]; h[:, sl] = rnd * 14 + bump * 7 * rnd + G * .8; ro[:, sl] = .52 - .16 * G; me[:, sl] = G * .8; a[:, sl] *= (.35 + .65 * rnd)[None, :, None]
    return pack(a, ro, me, h, .5)


def covers(im, D):
    for i, (c, t, s) in enumerate((("#3c100f", "HOUSE\nRULES", "for guests"), ("#16281f", "THE\nCAROUSEL", "a tale"), ("#1a2030", "NIGHT\nHOURS", "II"), ("#3a2814", "MUSKIN", "his book"))):
        x, y = i % 2 * 256, i // 2 * 256; D.rectangle([x, y, x + 255, y + 255], fill=c); [D.rectangle([x + k, y + k, x + 255 - k, y + 255 - k], outline="#b98f3c", width=w) for k, w in ((12, 3), (20, 1))]; D.multiline_text((x + 128, y + 100), t, font=font(SERB, 38), fill="#c9a04a", anchor="mm", align="center"); D.text((x + 128, y + 196), s, font=font(SERI, 24), fill="#b98f3c", anchor="mm"); D.line([x + 90, y + 160, x + 166, y + 160], fill="#b98f3c", width=2)


def photos(im, D):
    """family pictures of a house where nobody has a face: old plates, the heads moved during the exposure"""
    r = np.random.default_rng(8)
    for i in range(4):
        x, y = i % 2 * 256, i // 2 * 256; b = Image.new("L", (256, 256), 96); d = ImageDraw.Draw(b); d.rectangle([0, 176, 256, 256], fill=70); d.rectangle([20, 10, 236, 150], fill=112); d.rectangle([70, 0, 186, 180], fill=126)
        P = [[(128, 1.)], [(86, .95), (170, 1.02)], [(66, .9), (128, 1.), (190, .82)], [(100, 1.), (164, .60)]][i]
        for px, s in P: d.polygon([(px - 40 * s, 256), (px - 34 * s, 150 - 10 * s), (px - 14 * s, 128), (px + 14 * s, 128), (px + 34 * s, 150 - 10 * s), (px + 40 * s, 256)], fill=int(r.integers(22, 60))); d.polygon([(px - 9 * s, 129), (px + 9 * s, 129), (px, 168)], fill=196)
        b = b.filter(ImageFilter.GaussianBlur(1.6)); q = np.asarray(b, np.float32); yy, xx = np.mgrid[0:256, 0:256]
        for px, s in P:
            for k in range(7): e = np.exp(-(((xx - px - (k - 3) * 3.4 * s) / (15 * s)) ** 2 + ((yy - 104 + (k % 3)) / (20 * s)) ** 2) ** 2); q = q * (1 - e * .22) + 176 * e * .22
            hair = np.exp(-(((xx - px) / (19 * s)) ** 2 + ((yy - 88) / (12 * s)) ** 2) ** 2); q = q * (1 - hair * .75) + 34 * hair * .75
        q = q * (1 - .55 * ((xx - 128) ** 2 + (yy - 128) ** 2) / 181 ** 2) + r.normal(0, 5, q.shape); q = np.clip(q, 0, 255) / 255; o = (np.stack([q * .93 + .05, q * .80 + .035, q * .60 + .02], -1) * 255).astype(np.uint8); im.paste(Image.fromarray(o), (x, y)); D.rectangle([x, y, x + 255, y + 255], outline="#c9b88e", width=7)


def news(im, D):
    D.text((256, 34), "THE EVENING LANTERN", font=font(SERB, 39), fill="#1a1612", anchor="mm"); D.line([14, 60, 498, 60], fill="#1a1612", width=3); D.text((256, 74), "Wednesday  -  Price one penny  -  Late edition", font=font(SERI, 16), fill="#1a1612", anchor="mm"); D.line([14, 88, 498, 88], fill="#1a1612", width=1)
    D.text((256, 116), "HOUSE BURNS AT 2:15 AM", font=font(SERB, 34), fill="#14100c", anchor="mm"); D.text((256, 146), "Family of four not found. Swing still moving.", font=font(SERI, 20), fill="#1a1612", anchor="mm"); D.rectangle([180, 166, 332, 270], fill="#8f8468", outline="#2a241c"); D.polygon([(200, 262), (200, 214), (228, 190), (256, 212), (284, 186), (314, 216), (314, 262)], fill="#2a251e")
    [D.rectangle([x, 226, x + 9, 242], fill="#b8ab86") for x in (212, 236, 262, 290)]; r = np.random.default_rng(3); f = font(SERIF, 11); W = "the house on the hill was seen by nobody that night and the bell rang once more while the doctor waited for a boy who never came down again to answer his name".split()
    for c, (x0, y0) in enumerate(((16, 166), (346, 166), (16, 286), (182, 286), (346, 286))):
        y = y0
        while y < (274 if c < 2 and y0 < 200 else 500):
            x = x0
            while x < x0 + 138: w = W[r.integers(len(W))]; D.text((x, y), w, font=f, fill="#2a241c"); x += D.textlength(w + " ", font=f)
            y += 12.5
        D.rectangle([x0 + 150, y0, x0 + 170, 505], fill="#d8c9a4")


def letter(im, D):
    f = font(HAND, 26); y = 36
    for l in ("My dear boy,", "", "you asked me why the clock", "in the hall always says the", "same thing. I told you it was", "broken. It is not broken.", "It is waiting.", "", "Do not open the door for me.", "I am already inside.", "", "                    your mother"): D.text((40, y), l, font=f, fill="#1c2238"); y += 38


def music(im, D):
    r = np.random.default_rng(2); D.text((256, 28), "Lullaby for the Swing", font=font(SERI, 27), fill="#1a1612", anchor="mm")
    for s in range(7):
        y = 66 + s * 62; [D.line([24, y + 8 * k, 488, y + 8 * k], fill="#3a332a", width=1) for k in range(5)]; x = 60
        while x < 476: h = r.integers(-1, 9); yy = y + h * 4; D.ellipse([x - 5, yy - 4, x + 5, yy + 4], fill="#14100c"); D.line([x + 5, yy, x + 5, yy - 26], fill="#14100c", width=2); x += r.integers(16, 34)
        [D.line([q, y, q, y + 32], fill="#3a332a", width=2) for q in (24, 178, 334, 488)]


def dial(im, D):
    """telephone dial, seen from above"""
    D.rectangle([0, 0, C, C], fill="#0b0b0c"); D.ellipse([14, 14, 498, 498], fill="#151516", outline="#3a3a3c", width=3); f = font("Carlito:bold", 40)
    for i in range(10): a = np.radians(62 - i * 30); x, y = 256 + 176 * np.cos(a), 256 - 176 * np.sin(a); D.ellipse([x - 39, y - 39, x + 39, y + 39], fill="#e4dcc6", outline="#8a7a56", width=3); D.text((x, y), str((i + 1) % 10), font=f, fill="#141210", anchor="mm")
    D.ellipse([146, 146, 366, 366], fill="#d9cfb2", outline="#8a6a34", width=8); D.text((256, 236), "2 1 5", font=font(SERB, 58), fill="#1a1612", anchor="mm"); D.text((256, 292), "HOUSE", font=font(SERB, 24), fill="#7a1410", anchor="mm")


def cards(im, D):
    for i, (t, c, s) in enumerate((("K", "#8c1512", "\u2665"), ("Q", "#141210", "\u2660"), ("J", "#8c1512", "\u2666"), ("A", "#141210", "\u2663"), ("2", "#8c1512", "\u2665"), ("1", "#141210", "\u2660"), ("5", "#8c1512", "\u2666"), ("*", "#141210", ""))):
        x, y = i % 4 * 128, i // 4 * 256; D.rounded_rectangle([x + 3, y + 3, x + 124, y + 252], 12, fill="#e6dcc0" if i < 7 else "#5a1214", outline="#8a7a56", width=2)
        if i == 7: [D.line([x + 8 + k * 8, y + 8, x + 8 + k * 8, y + 248], fill="#b98f3c") for k in range(15)]; [D.line([x + 8, y + 8 + k * 8, x + 120, y + 8 + k * 8], fill="#b98f3c") for k in range(31)]; continue
        D.text((x + 22, y + 26), t, font=font(SERB, 34), fill=c, anchor="mm"); D.text((x + 22, y + 56), s, font=font("DejaVu Sans", 28), fill=c, anchor="mm"); D.text((x + 64, y + 132), s, font=font("DejaVu Sans", 78), fill=c, anchor="mm"); D.text((x + 104, y + 228), t, font=font(SERB, 34), fill=c, anchor="mm")


def labels(im, D):
    for i, (t, s, c) in enumerate((("LAUDANUM", "Poison", "#d8c9a4"), ("PORT", "1874", "#cdbb8e"), ("ETHER", "keep cold", "#e0d6ba"), ("BRANDY", "Fine old", "#c9b27a"), ("COUGH SYRUP", "for children", "#d8c9a4"), ("EAU DE NUIT", "Paris", "#e6dcc4"), ("CLARET", "1891", "#cdbb8e"), ("LAMP OIL", "best", "#d2c398"), ("SLEEP", "1 spoon", "#e0d6ba"), ("INK", "black", "#c9bd98"), ("ROSE WATER", "", "#e6d4c4"), ("TURPENTINE", "danger", "#d8c290"), ("TEA", "Darjeeling", "#c8b482"), ("SUGAR", "", "#e2d8bc"), ("MATCHES", "15 left", "#b9572e"), ("SALT", "", "#e2dcc8"))):
        x, y = i % 4 * 128, i // 4 * 128; D.rectangle([x, y, x + 127, y + 127], fill=c); D.rectangle([x + 6, y + 6, x + 121, y + 121], outline="#4a3a24", width=2); D.rectangle([x + 10, y + 10, x + 117, y + 117], outline="#4a3a24"); f = font(SERB, 26 if len(t) < 7 else 17 if len(t) < 11 else 14); D.text((x + 64, y + 52), t, font=f, fill="#1c1410", anchor="mm"); D.text((x + 64, y + 86), s, font=font(SERI, 17), fill="#5a1410", anchor="mm")


def map_(im, D):
    r = np.random.default_rng(4); f = fb(34, 12); a = np.where(f[..., None] > .25, hexc("#b9a878"), hexc("#a9b3a0")); im.paste(Image.fromarray((a * 255).astype(np.uint8))); e = np.abs(f - .25) < .025; q = np.asarray(im).copy(); q[e] = (60, 48, 34); im.paste(Image.fromarray(q)); [D.line([0, k * 64, C, k * 64], fill="#8a7c58") for k in range(8)]; [D.line([k * 64, 0, k * 64, C], fill="#8a7c58") for k in range(8)]


def bells(im, D):
    for i, t in enumerate(("BED ROOM", "DINING ROOM", "LIBRARY", "THE SUITE", "NURSERY", "STUDIO", "CHAPEL", "OWNER")): y = i * 64; D.rectangle([0, y, C, y + 63], fill="#16120e"); D.rectangle([6, y + 6, C - 7, y + 57], outline="#b98f3c", width=2); D.text((256, y + 32), t, font=font(SERB, 36), fill="#d2ab55", anchor="mm")


def clock(im, D, roman=True, c="#e2d8bc"):
    D.rectangle([0, 0, C, C], fill="#1c140c"); D.ellipse([4, 4, 508, 508], fill=c, outline="#6a5430", width=8); R = ["XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
    for i in range(60): a = np.radians(90 - i * 6); r0, r1 = 236, 222 if i % 5 else 212; D.line([256 + r0 * np.cos(a), 256 - r0 * np.sin(a), 256 + r1 * np.cos(a), 256 - r1 * np.sin(a)], fill="#1a1410", width=2 if i % 5 else 6)
    for i in range(12):
        t = R[i] if roman else str(i or 12); f = font(SERB, 50); q = Image.new("L", (140, 80), 0); d = ImageDraw.Draw(q); d.text((70, 40), t, font=f, fill=255, anchor="mm"); q = q.rotate(-i * 30 if roman else 0, expand=True, resample=Image.BICUBIC); a = np.radians(90 - i * 30); im.paste((24, 18, 14), (int(256 + 176 * np.cos(a) - q.width / 2), int(256 - 176 * np.sin(a) - q.height / 2)), q)
    D.text((256, 340), "Muskin & Sons" if roman else "Asleep", font=font(SERI, 24), fill="#3a2a18", anchor="mm")


def radio(im, D):
    D.rectangle([0, 0, C, C], fill="#2a1a08"); D.rectangle([10, 10, 501, 501], fill="#d9b873"); f = font("Carlito:bold", 23)
    for k, l in enumerate((("Moscow", "Tangier", "Oslo", "Home"), ("Paris", "Lahore", "Vienna", "2:15"), ("Athens", "Delhi", "Rome", "Upstairs"), ("London", "Cairo", "Lisbon", "Behind you"))):
        y = 60 + k * 120; D.line([26, y + 34, 486, y + 34], fill="#5a3208", width=3); [D.line([26 + q * 11.5, y + 34, 26 + q * 11.5, y + (24 if q % 5 else 14)], fill="#5a3208", width=2) for q in range(41)]; [D.text((70 + i * 122, y - 6), t, font=f, fill="#6a1408" if i == 3 else "#3a2008", anchor="mm") for i, t in enumerate(l)]


def fruit(c1, c2, sd, r=.35, pit=0.): t = np.clip(fb(30, sd) * .35 + .5 + .10 * fb(2, sd + 1), 0, 1)[..., None]; a = flat(c1) * (1 - t) + flat(c2) * t; sp = np.clip(fb(1.6, sd + 2) - 2.2, 0, 1)[..., None]; h = -np.clip(fb(2.4, sd + 3) - .4, 0, 2) * pit; return pack(np.clip(a + sp * .25, 0, 1), r, 0, h, 1.)
def enamel(c, sd): d = np.clip(fb(9, sd) * .6 + fb(3, sd + 1) * .3 - 1.75, 0, 1); m = (d > 0).astype(np.float32); m = nd.gaussian_filter(m, .7); a = flat(c) * (1 + .02 * fb(20, sd))[..., None]; a = a * (1 - m[..., None]) + flat("#1c1210") * m[..., None]; ru = np.clip(nd.gaussian_filter(m, 5) * 1.6 - m, 0, 1)[..., None] * .5; a = a * (1 - ru) + flat("#7a4420") * ru; return pack(a, .20 + .5 * m, 0, -m * 1.4 + fb(20, sd + 4) * .8, .8)
def stripes(c, d): x = np.random.default_rng(3).normal(size=(C, 1)); x = nd.gaussian_filter1d(x, .8, axis=0) * 1.4; return pack(flat(c) * (1 - .16 * np.clip(x + .1 * fb(12, 4), -1, 1.6))[..., None], .8, 0, np.broadcast_to(x, (C, C)) * .9, .8)
def weave_(c, p, k=2., sd=3): y, x = np.mgrid[0:C, 0:C] / C * np.pi * p; a, b = np.sin(x), np.sin(y); h = np.where(a * b > 0, np.abs(a) ** .6, np.abs(b) ** .6).astype(np.float32); return pack(flat(c) * (.62 + .38 * h + .08 * fb(6, sd))[..., None], .82, 0, h * k, 1.)


def make():
    import textures9 as T9
    G = dict(brass=metal("#d1a04c", "#8a5f24", .18, .36, .22, 11), brass_d=metal("#8f6a34", "#3b2a14", .32, .6, .5, 21, .85), silver=metal("#d2cdc2", "#6a5c46", .16, .38, .18, 31), steel=metal("#8e9092", "#4c4844", .26, .5, .25, 41), lead=metal("#5e5f60", "#38383a", .5, .7, .5, 51, .7), iron=metal("#2e2b28", "#4a2f1e", .55, .8, .28, 61, .5),
             porc_w=glaze(flat("#e4dfd2"), .12, 1), porc_b=glaze(print2("4190B354079F2", "#e2dfd6", "#1f3a78"), .11, 2), porc_r=glaze(print2("8DFA665E43022", "#e6dccd", "#8c2f2c", .35), .12, 3), porc_g=glaze(flat("#39584a"), .13, 4, .25), ivory=glaze(flat("#dccfae"), .24, 5, .22), bake_k=pack(flat("#0c0b0b") * (1 + .3 * fb(16, 6))[..., None], .20 + .03 * fb(6, 7), 0, fb(18, 8) * .6, .6), bake_b=pack(flat("#3a1c0e") * (1 + .28 * nd.gaussian_filter(np.random.default_rng(9).normal(size=(C, C)), (3, 40), mode="wrap") * 12)[..., None].clip(.4, 1.8), .22, 0, fb(18, 8) * .6, .6), lac_k=glaze(flat("#08080a"), .07, 6, 0), lac_r=glaze(flat("#5e0f0d"), .09, 7, .15),
             mahog=wood("mahog"), walnut=wood("walnut"), ebony=wood("ebony"), oak=wood("oak_dark"), leath_r=leather("#5e1a14", 1), leath_g=leather("#1f3a2a", 2), leath_b=leather("#5a3820", 3), leath_k=leather("#14110f", 4), paper=pack(flat("#d9ccab") * (1 + .025 * fb(2, 1) + .04 * fb(40, 2))[..., None], .9, 0, fb(1.2, 3), .3), paper_o=pack(flat("#b9a374") * (1 + .04 * fb(2, 4) + .12 * fb(30, 5))[..., None], .92, 0, fb(1.2, 6) + fb(9, 7), .4), card=pack(flat("#e8e2d2") * (1 + .015 * fb(2, 8))[..., None], .85, 0, fb(1.2, 9), .2), pages=stripes("#cdbd96", 0), linen=weave_("#d8d1c0", 96), felt=pack(flat("#1f4a34") * (1 + .10 * fb(1, 10) + .06 * fb(9, 11))[..., None], .97, 0, fb(1.1, 12), .8), straw=weave_("#a3824a", 26, 5.), cork=pack(flat("#9a7448") * (1 + .20 * fb(3, 13) + .1 * fb(1, 14))[..., None], .9, 0, fb(2, 15), .8),
             wax=pack(flat("#d8c79c") * (1 + .04 * fb(20, 16))[..., None], .38, 0, fb(10, 17) * 1.4, .7), bread=pack((flat("#a8662c") * (1 - (t := np.clip(fb(22, 18) * .4 + .4, 0, 1)[..., None])) + flat("#d9a862") * t) * (1 + .10 * fb(2, 19))[..., None], .78, 0, fb(5, 20) * 1.6 + fb(1.5, 21) * .5, .9), apple=fruit("#7a1410", "#b8702a", 22, .26), pear=fruit("#8a8a34", "#a88a30", 25, .38), orange=fruit("#c06414", "#b8560c", 28, .36, 1.6), cheese=pack(flat("#cfa648") * (1 + .03 * fb(12, 30))[..., None], .45, 0, -np.clip(fb(9, 31) - 1.4, 0, 1) * 9, 1.), ham=pack(flat("#a8483c") * (1 + .12 * fb(10, 32))[..., None], .35, 0, fb(4, 33), .8), cake=pack(flat("#3a2010") * (1 + .12 * fb(2, 34))[..., None], .7, 0, fb(2, 35) * 1.6, 1.),
             en_w=enamel("#dcd9d0", 40), en_c=enamel("#d2c49e", 45), en_g=enamel("#2f4a3e", 50), pnt_r=enamel("#7a1612", 55), pnt_y=enamel("#b98a22", 60), pnt_b=enamel("#23406a", 65), rubber=pack(flat("#0d0d0d") * (1 + .1 * fb(3, 70))[..., None], .82, 0, fb(1.4, 71), .5),
             spines1=spines(1), spines2=spines(2), spines3=spines(3), covers=pic(covers, "#2a1c12", .5, .4, 4), photos=pic(photos, "#8a7a5a", .34, .3, 5), news=pic(news, sd=6), letter=pic(letter, "#ddd0ae", sd=7), music=pic(music, "#dcd0b0", sd=8), dial=pic(dial, rough=.25, age=.1, sd=9), cards=pic(cards, "#1a1410", .4, .3, 10), labels=pic(labels, sd=11), map=pic(map_, rough=.5, sd=12), bells=pic(bells, rough=.35, age=.1, sd=13), clock1=pic(lambda i, d: clock(i, d), rough=.3, age=.7, sd=14), clock2=pic(lambda i, d: clock(i, d, False, "#e8e4d8"), rough=.3, age=.4, sd=15), radio=pic(radio, rough=.2, age=.2, sd=16))
    for k, n in (("gilt", "gilt"), ("copper", "copper")): G[k] = crop(n)
    A = [np.zeros((N, N, 3), np.float32) for _ in range(3)]
    for i, k in enumerate(CELLS):
        y, x = i // 8 * C, i % 8 * C
        for q in range(3): A[q][y:y + C, x:x + C] = np.clip(G[k][q], 0, 1)
    for q, k in zip(A, "anr"): Image.fromarray((q * 255 + .5).astype(np.uint8)).save(f"{TEX}smalls_{k}.png", compress_level=2)
    print("smalls", len(CELLS), "cells")


if __name__ == "__main__": make()
