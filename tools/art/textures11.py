"""python textures11.py NAME…   sheets for the new rooms: books (old spines), cinema, …"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import scipy.ndimage as nd
import texlib as T

OUT = os.environ.get("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex"); HERE = os.path.dirname(os.path.abspath(__file__))
F_ = "/usr/share/fonts/truetype/"; hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def font(size, bold=False, italic=False):
    for p in ("liberation/LiberationSerif-" + ("BoldItalic" if bold and italic else "Bold" if bold else "Italic" if italic else "Regular") + ".ttf", "dejavu/DejaVuSerif" + ("-Bold" if bold else "") + ".ttf"):
        if os.path.exists(F_ + p): return ImageFont.truetype(F_ + p, size)
    return ImageFont.load_default(size)


def save(name, a, h=None, r=.6, m=0., k=10., o=1., n=None):
    f = lambda q: Image.fromarray((np.clip(q, 0, 1) * 255 + .5).astype(np.uint8)); sh = a.shape[:2]; f(a).save(f"{OUT}/{name}_a.png", compress_level=1)
    if n is None: n = T.normal(h, k)
    if n.min() < -.01: n = n * .5 + .5
    f(n).save(f"{OUT}/{name}_n.png", compress_level=1); f(np.stack([np.broadcast_to(o, sh), np.broadcast_to(np.clip(r, .04, 1), sh), np.broadcast_to(m, sh)], -1)).save(f"{OUT}/{name}_r.png", compress_level=1); print(" ", name, sh, a.reshape(-1, 3).mean(0).round(3), flush=True)


TITLES = """THE HOUSE|NIGHT|BREATH|OF KEYS|2:15|SLEEP|THE GUEST BOOK|ON DOORS|A HISTORY OF WAITING|THE HEART|COMFORT|THE OWNER|ON CHAIRS|LULLABIES|LETTERS TO MOTHER|SEVEN CLOCKS|THE ROOM BELOW|MASKS|RAIN|ROADS|THE SWING|SMALL SHOES|THE FRAME|FIRE|MIRRORS|THE WELL|WOLVES|STARS|THE LONG HALL|TEETH|LANTERNS|NO ONE CAME|TWO KNOCKS|HE WAITED|THE LAST GUEST|DO NOT SIT|THE THIRD CALL|WINTER|SALT|BONES|THE CRADLE|HOW TO LEAVE|ATLAS|HERBAL|LAW|SERMONS|PSALMS|TRAVELS|POEMS|THE SEA|PLAGUE|BIRDS|MOTHS|IRON|WOOL|THE DEEP|WAKE UP|NAMES|THE OTHER BOY|FEVER|ORCHARD|ANATOMY I|ANATOMY II|ANATOMY III""".split("|")
SKIN = "#4a2416 #3a1a12 #5a2f1a #2a1610 #6b4526 #7a5836 #4d1217 #641c1a #1f2c22 #26352a #18222e #20283a #15120f #3d3324 #8a7350 #57391f #30201a #43301c #5c1f14 #24201c".split()
GOLD = hexc("#c39a4a")


def books():
    """2048 sheet: 4 shelves of 512 px with old spines (books.json: x0 y0 x1 y1 in 0..1 with v up, and thickness for a 24 cm book), right column: page edges, boards"""
    N = 2048; r = np.random.default_rng(215); a = np.zeros((N, N, 3), np.float32) + .1; h = np.zeros((N, N), np.float32); ro = np.full((N, N), .5, np.float32); me = np.zeros((N, N), np.float32); reg = []; W = 1792
    grain = T.n01(3, 60, 1000, .7); big = T.n01(4, 4, 160, 1.3); fine_ = T.n01(5, 300, 1000, .5); ti = list(TITLES); r.shuffle(ti); k = 0
    for row in range(4):
        x = 0; y0 = row * 512
        while x < W - 34:
            w = int(np.clip(r.normal(66, 17), 38, 118)); w = min(w, W - x);
            if W - (x + w) < 34: w = W - x
            s = 2; im = Image.new("L", (w * s, 512 * s), 0); d = ImageDraw.Draw(im); lab = Image.new("L", (w * s, 512 * s), 0); dl = ImageDraw.Draw(lab); style = r.choice(5, p=[.44, .22, .14, .12, .08]); base = hexc(str(r.choice(SKIN))); X, Y = np.meshgrid((np.arange(w) + .5) / w * 2 - 1, np.arange(512) + .5)
            if style == 3: base = hexc(str(r.choice(["#6d6553", "#7d745e", "#565044", "#4b5548", "#6b4b43"])))                                  # cloth
            if style == 4: base = hexc(str(r.choice(["#a08d66", "#b09d78", "#9a8a6c"])))                                                       # vellum
            H = 26 * np.sqrt(np.clip(1 - (X * .96) ** 2, 0, 1)); bands = []; gold = lambda y, t=3: d.rectangle([3 * s, int(y * s), (w - 3) * s, int((y + t) * s)], fill=235)
            if style in (0, 1): bands = [84, 168, 252, 336, 420] if style == 0 else [104, 208, 312, 416]
            for b in bands:
                H += 9 * np.exp(-((Y - b) / 6.5) ** 2); gold(b - 14, 2.4); gold(b + 12, 2.4)
            if style in (2, 3): [gold(q, 2.4) for q in (34, 42, 470, 478)]
            gold(12, 2); gold(498, 2)
            if style in (0, 1):                                                                # small tool in every field
                fs = [(p + q) // 2 for p, q in zip([0] + bands, bands + [512])]; g = str(r.choice(list("❦✤✿❖✥❧✾⚜"))); f = ImageFont.truetype(F_ + "dejavu/DejaVuSans.ttf", int(min(w * .62, 46) * s))
                for i, c in enumerate(fs):
                    if i in (1, 3) and w > 46: continue
                    d.text((w * s / 2, c * s), g, font=f, fill=225, anchor="mm")
            t = ti[k % len(ti)] if r.random() < .84 else ""; k += 1; cy = 126 if style == 0 else 156 if style == 1 else 0
            if t:
                if style in (0, 1) and w > 46:
                    hh = 36 if style == 0 else 46; dl.rectangle([4 * s, (cy - hh) * s, (w - 4) * s, (cy + hh) * s], fill=255); ws = t.split(); q = 30
                    while q > 8 and (max(d.textlength(z, font=font(int(q * s), True)) for z in ws) > (w - 14) * s or len(ws) * q * 1.05 > hh * 2 - 8): q -= 1
                    [d.text((w * s / 2, (cy + (i - (len(ws) - 1) / 2) * q * 1.05) * s), z, font=font(int(q * s), True), fill=245, anchor="mm") for i, z in enumerate(ws)]; d.rectangle([7 * s, (cy - hh + 3) * s, (w - 7) * s, (cy + hh - 3) * s], outline=200, width=s)
                else:
                    q = min(44, int(w * .56)); f = font(q * s, True)
                    while d.textlength(t, font=f) > 330 * s: q -= 1; f = font(q * s, True)
                    st = Image.new("L", (360 * s, int(q * 1.5) * s), 0); ImageDraw.Draw(st).text((180 * s, q * .75 * s), t, font=f, fill=240, anchor="mm"); st = st.rotate(90, expand=True); im.paste(st, (int(w * s / 2 - st.width / 2), int(256 * s - st.height / 2)), st)
            gl = np.asarray(im.resize((w, 512), Image.LANCZOS), np.float32) / 255; lb = np.asarray(lab.resize((w, 512), Image.LANCZOS), np.float32) / 255; ys, xs = slice(y0, y0 + 512), slice(x, x + w); sh = r.integers(0, 900, 2); gr = np.roll(grain, sh, (0, 1))[ys, xs]; bg = np.roll(big, sh, (0, 1))[ys, xs]; fg = np.roll(fine_, sh, (0, 1))[ys, xs]
            c = base[None, None] * (.72 + .5 * bg + .26 * (gr - .5))[..., None]; lc = hexc(str(r.choice(["#5a120f", "#16110d", "#1c2a1c", "#3c0f0f"]))); c = c * (1 - lb[..., None]) + lc * (.8 + .4 * bg)[..., None] * lb[..., None]; H = H + 1.2 * lb + (gr - .5) * (1.6 if style != 3 else .5) + (fg - .5) * (1.6 if style == 3 else .3)
            rub = np.clip(np.abs(X) ** 7 * .9 + T.smooth(np.maximum(10 - Y, Y - 502), 0, 10) * .9 + sum((np.exp(-((Y - b) / 5) ** 2) * .55 for b in bands), 0 * Y), 0, 1) * T.smooth(gr * .55 + fg * .45, .34, .66); c = c * (1 - .55 * rub[..., None]) + np.array([.46, .33, .21]) * .55 * rub[..., None]           # worn to the raw leather on every edge
            wear = T.smooth(gr * .6 + fg * .4 + .18 * bg, .30, .52); gk = gl * wear * (1 - .5 * rub); c = c * (1 - gk[..., None]) + GOLD * (.75 + .5 * bg)[..., None] * gk[..., None]; c *= (1 - .50 * np.abs(X) ** 5)[..., None]; c = c * (1 - .16 * T.smooth(bg, .55, .8)[..., None])
            a[ys, xs] = c; h[ys, xs] = H - .8 * gl; ro[ys, xs] = np.clip(.50 + .22 * (gr - .5) + .18 * rub + (.22 if style == 3 else 0) - .16 * gk, .2, .95); me[ys, xs] = .85 * gk; reg.append([x / N, 1 - (y0 + 512) / N, (x + w) / N, 1 - y0 / N, round(w / 512 * .24, 4), int(style)]); x += w
    X = np.arange(256)[None] * np.ones((512, 1)); pg = T.n01(9, 500, 1000, .4)[:512, :256]; ln = np.repeat(np.random.default_rng(1).random((1, 256)), 512, 0); c = hexc("#b8a47c") * (.72 + .36 * ln + .18 * (pg - .5))[..., None]; c = c * (.72 + .28 * T.n01(10, 3, 100, 1.4)[:512, :256])[..., None]; a[0:512, 1792:] = c; h[0:512, 1792:] = ln * 5; ro[0:512, 1792:] = .92       # page edges: lines run along v
    for i in range(12):                                                                       # boards
        yy, xx = 512 + 128 * (i // 2), 1792 + 128 * (i % 2); g = grain[yy:yy + 128, xx:xx + 128]; b = big[yy:yy + 128, xx:xx + 128]; a[yy:yy + 128, xx:xx + 128] = hexc(SKIN[(i * 7 + 2) % len(SKIN)]) * (.7 + .5 * b + .3 * (g - .5))[..., None]; h[yy:yy + 128, xx:xx + 128] = g * 1.8; ro[yy:yy + 128, xx:xx + 128] = .55 + .2 * (g - .5)
    a[1280:2048, 1792:] = hexc("#33200f") * (.7 + .6 * big[1280:2048, 1792:])[..., None]
    # two printed pages
    for j in range(2):
        im = Image.new("L", (512, 736), 0); d = ImageDraw.Draw(im); q = np.random.default_rng(j + 5); y = 60
        if j: d.ellipse([140, 70, 372, 302], outline=200, width=5); [d.line([256, 186, 256 + 104 * np.cos(t), 186 + 104 * np.sin(t)], fill=150, width=2) for t in np.arange(12) * np.pi / 6]; y = 340
        while y < 690:
            x, x1 = 56 + (26 if q.random() < .12 else 0), 456 if q.random() < .86 else q.uniform(160, 400)
            while x < x1: w = q.uniform(12, 52); d.rectangle([x, y, min(x + w, x1), y + 7], fill=int(q.uniform(120, 190))); x += w + 9
            y += 17
        t = np.asarray(im.resize((256, 368), Image.LANCZOS), np.float32) / 255; y0 = 1290 + 378 * j; b = big[y0:y0 + 368, 1792:]; X = np.arange(256)[None] / 255.; c = hexc("#a3916c") * (.80 + .30 * b + .10 * (fine_[y0:y0 + 368, 1792:] - .5))[..., None] * (1 - .35 * np.exp(-X * 9) - .22 * np.exp(-(1 - X) * 16))[..., None]; a[y0:y0 + 368, 1792:] = c * (1 - .80 * t[..., None]); h[y0:y0 + 368, 1792:] = 0; ro[y0:y0 + 368, 1792:] = .93; me[y0:y0 + 368, 1792:] = 0
    save("books", a, h, ro, me, 3.0); json.dump(dict(spines=[[round(float(q), 5) if i < 5 else int(q) for i, q in enumerate(z)] for z in reg]), open(HERE + "/books.json", "w")); print(len(reg), "spines")


DL = "/tmp/claude-0/s/544605272764/scratchpad/dl/enviro/x/package/asset/"                      # rock_05, sandstone_cracks: Poly Haven, CC0 (npm aframe-enviropacks)


def rock(n, size=2048):
    f = lambda k: np.asarray(Image.open(f"{DL}{n}_2k_jpg/{n}_{k}_2k.jpg").convert("RGB").resize((size, size), Image.LANCZOS), np.float32) / 255
    a = f("diff"); l = a.mean(-1); d = nd.gaussian_filter(l, 40, mode="wrap"); hi = l / d; h = np.asarray(Image.open(f"{DL}{n}_2k_jpg/{n}_disp_2k.jpg").convert("L").resize((size, size), Image.LANCZOS), np.float32) / 255 if os.path.exists(f"{DL}{n}_2k_jpg/{n}_disp_2k.jpg") else l
    return np.clip(hi, .3, 2.2), a / l[..., None], h - nd.gaussian_filter(h, 60, mode="wrap")


def masonry(seed, rows, lens, joint, rnd_, bulge, pal, mortar, wob=11., deep=1.0, N=2048):
    """old stones in courses: every stone gets its own piece of a scanned rock. rows = heights in px (fill N), lens = (min, max) length in px"""
    r = np.random.default_rng(seed); y, x = np.mgrid[0:N, 0:N].astype(np.float32); wx, wy = (T.noise(seed + k, 3, 60, 1.6) for k in (1, 2)); wx, wy = ((q - q.mean()) / q.std() for q in (wx, wy)); X, Y = (x + wx * wob) % N, (y + wy * wob * .8) % N; e = np.r_[0, np.cumsum(rows)]; e = e * N / e[-1]; ri = np.clip(np.searchsorted(e, Y, "right") - 1, 0, len(rows) - 1)
    D = np.full((N, N), -99., np.float32); ID = np.zeros((N, N), int); n = 0; U, V = np.zeros((N, N), np.float32), np.zeros((N, N), np.float32)
    for i in range(len(rows)):
        m = ri == i; L = []
        while sum(L) < N - lens[0]: L.append(r.uniform(*lens))
        L = np.array(L) * N / sum(L); o = r.uniform(0, N); b = np.r_[0, np.cumsum(L)]; q = (X[m] - o) % N; k = np.clip(np.searchsorted(b, q, "right") - 1, 0, len(L) - 1); hw, hh = L[k] / 2 - joint, (e[i + 1] - e[i]) / 2 - joint; cx, cy = q - (b[k] + b[k + 1]) / 2, Y[m] - (e[i] + e[i + 1]) / 2; rr = np.minimum(rnd_ * (.7 + .6 * r.random(len(L)))[k], np.minimum(hw, hh) * .9); a, c = np.abs(cx) - (hw - rr), np.abs(cy) - (hh - rr); D[m] = -(np.hypot(np.maximum(a, 0), np.maximum(c, 0)) + np.minimum(np.maximum(a, c), 0) - rr); ID[m] = n + k; U[m], V[m] = cx / np.maximum(hw, 1), cy / np.maximum(hh, 1); n += len(L)
    A1, C1, H1 = rock("rock_05"); A2, C2, H2 = rock("sandstone_cracks"); ox, oy, w = r.integers(0, N, n), r.integers(0, N, n), r.random(n); iy, ix = (y.astype(int) + oy[ID]) % N, (x.astype(int) + ox[ID]) % N; pick = (w < .62)[ID]; lum = np.where(pick, A1[iy, ix], A2[iy, ix]); chroma = np.where(pick[..., None], C1[iy, ix], C2[iy, ix]); hh = np.where(pick, H1[iy, ix], H2[iy, ix] * .8)
    st = T.smooth(D, -1., 9.); tilt = (r.normal(0, 1, n)[ID] * U + r.normal(0, 1, n)[ID] * V) * 5; h = st * (bulge * np.clip(D / 46, 0, 1) ** .55 + 10 + 7 * r.random(n)[ID] + tilt) + hh * (30 * st + 6) * deep; g = T.n01(seed + 5, 200, 1000, .5); big = T.n01(seed + 6, 2, 40, 1.5); mid = T.n01(seed + 7, 10, 200, 1.2); h = h + (1 - st) * (g * 2.2 + mid * 5)
    pal = np.array([hexc(q) for q in pal]); base = pal[r.integers(0, len(pal), n)] * r.uniform(.80, 1.18, (n, 1)); c = base[ID] * (lum ** 1.15)[..., None] * (1 + (chroma - 1) * .30); mo = hexc(mortar) * (.80 + .30 * g + .35 * (mid - .5))[..., None]; c = c * st[..., None] + mo * (1 - st[..., None]); ao = np.clip(1 - .40 * np.exp(-np.maximum(D, 0) / 6) - .22 * (1 - st), .25, 1); c = c * ao[..., None]
    return c, h, st, D, ID, dict(g=g, big=big, mid=mid, y=y, x=x, ao=ao, r=r, l=np.clip(lum - 1, -.6, .6))


def crypt():
    """coursed rubble of the vault under the library, 2.4 m"""
    r = np.random.default_rng(8); rows = r.uniform(150, 285, 9); c, h, st, D, ID, q = masonry(8, rows, (230, 560), 7, 34, 26, ["#66635a", "#5c5a53", "#6d685c", "#52524e", "#625a4e", "#575652", "#706a5d"], "#5f584a"); big, mid, g = q["big"], q["mid"], q["g"]
    salt = T.smooth(big * .55 + mid * .45, .60, .78) * (.35 + .65 * g); c = c * (1 - .50 * salt[..., None]) + np.array([.52, .50, .45]) * .50 * salt[..., None]; damp = T.smooth(T.n01(31, 2, 90, 1.5) + .16 * q["l"] + .10 * (g - .5) - .10 * (1 - st), .54, .74); c = c * (1 - .42 * damp[..., None]); soot = T.smooth(T.n01(33, 2, 90, 1.5) + .12 * q["l"], .60, .9); c = c * (1 - .35 * soot[..., None]); mos = T.smooth(mid * .6 + big * .4, .62, .74) * np.exp(-np.maximum(D, 0) / 16) * damp; c = c * (1 - .6 * mos[..., None]) + np.array([.10, .125, .055]) * .6 * mos[..., None]
    save("crypt", c, h, np.clip(.90 + .08 * (g - .5) - .16 * damp + .06 * (1 - st), .5, 1), 0., 2.1, q["ao"])


def cstone():
    """dressed stone of the ribs, columns and the altar: old, smoked by candles, chisel marks; 1.6 m"""
    N = 2048; A1, C1, H1 = rock("rock_05"); A2, C2, H2 = rock("sandstone_cracks"); g = T.n01(61, 200, 1000, .5); mid = T.n01(63, 10, 200, 1.2); big = T.n01(62, 2, 60, 1.5); m = T.smooth(T.n01(64, 2, 50, 1.5) + .12 * (g - .5), .42, .60); y, x = np.mgrid[0:N, 0:N].astype(np.float32); l = A1 * (1 - m) + A2 * m; ch = np.sin((x * 9 + y * 5) / N * 2 * np.pi * 12 + (mid - .5) * 16) * T.smooth(T.n01(65, 2, 30, 1.6), .45, .7)
    c = (hexc("#5b564c") * (1 - m[..., None]) + hexc("#4c4942") * m[..., None]) * (l ** .85 * (.78 + .44 * big))[..., None] * (1 + (C1 - 1) * .18); st = T.smooth(T.noise(66, 2, 200, 1.4, 1.0, .16) * .5 + .5 if False else T.n01(66, 2, 200, 1.6, sx=.3, sy=1.0), .54, .86); c = c * (1 - .30 * st[..., None]); pale = T.smooth(mid * .5 + big * .5, .62, .80); c = c * (1 - .30 * pale[..., None]) + np.array([.40, .385, .34]) * .30 * pale[..., None]
    save("cstone", c, H1 * 22 * (1 - m) + H2 * 20 * m + ch * .8 + g * 1.2, np.clip(.84 + .12 * (g - .5) - .12 * st, .4, 1), 0., 2.6)


def cslab():
    """floor flags of the vault, worn hollow by many feet, 2.6 m"""
    r = np.random.default_rng(9); rows = r.uniform(400, 640, 4); c, h, st, D, ID, q = masonry(9, rows, (430, 900), 6, 20, 5, ["#5d5a53", "#53514c", "#66615a", "#4b4b48", "#5a5348"], "#3b352b", wob=5., deep=.42); big, mid, g = q["big"], q["mid"], q["g"]
    worn = T.smooth(big, .40, .75) * st; c = c * (1 + .14 * worn[..., None]); damp = T.smooth(T.n01(41, 2, 90, 1.5) + .18 * q["l"] + .10 * (g - .5), .50, .72); c = c * (1 - .38 * damp[..., None]); dirt = np.exp(-np.maximum(D, 0) / 26) * T.smooth(mid, .4, .7); c = c * (1 - .45 * dirt[..., None]); wax = np.zeros_like(big)
    save("cslab", c, h, np.clip(.80 - .20 * worn - .30 * damp + .12 * (g - .5) + .2 * (1 - st), .2, 1), 0., 1.9, q["ao"])


NAMES = [("ELEANOR", "MARSH", "CAME IN FROM THE RAIN", "umbrella"), ("ARTHUR", "VANCE", "ONLY FOR ONE NIGHT", "key"), ("SOFIA", "LINDGREN", "SHE DID NOT WAKE UP", "moon"), ("THE CHILDREN", "", "THEY WERE ONLY PLAYING", "swing"), ("HENRY", "COLE", "HE LIKED THE CHAIR", "chair"), ("MUSKIN", "", "", "door")]


def tombs():
    """six ledger stones, 2048 x 2048: three across, two down (u 1/3, v 1/2 each): name, a line, a sign, 2:15. The last one waits for its date"""
    W, H = 682, 1024; A1, C1, H1 = rock("rock_05"); g = T.n01(51, 200, 1000, .5); big = T.n01(52, 2, 40, 1.5); mid = T.n01(53, 10, 200, 1.2); a = np.zeros((2048, 2048, 3), np.float32); h = np.zeros((2048, 2048), np.float32); s = 2
    for k, (n1, n2, line, sign) in enumerate(NAMES):
        im = Image.new("L", (W * s, H * s), 0); d = ImageDraw.Draw(im); cx = W * s / 2; w_ = 7 * s; d.rectangle([44 * s, 44 * s, (W - 44) * s, (H - 44) * s], outline=255, width=w_); d.rectangle([60 * s, 60 * s, (W - 60) * s, (H - 60) * s], outline=170, width=3 * s); q = 92
        while max(d.textlength(t, font=font(q * s, True)) for t in (n1, n2)) > (W - 170) * s: q -= 2
        y = 470; [d.text((cx, (y + i * q * 1.12) * s), t, font=font(q * s, True), fill=255, anchor="mm") for i, t in enumerate([t for t in (n1, n2) if t])]; y += (q * 1.12 if n2 else 0) + 96; ws = line.split(); L = [""]
        for w in ws: L = L[:-1] + [(L[-1] + " " + w).strip()] if len(L[-1]) + len(w) < 16 else L + [w]
        [d.text((cx, (y + i * 52) * s), t, font=font(40 * s), fill=230, anchor="mm") for i, t in enumerate(L)]; d.text((cx, (H - 130) * s), "2 : 15" if sign != "door" else "2 :", font=font(74 * s, True), fill=255, anchor="mm"); c = (cx, 230 * s); R = 92 * s; w = 9 * s
        if sign == "umbrella": d.pieslice([c[0] - R, c[1] - R, c[0] + R, c[1] + R], 180, 360, fill=235); [d.pieslice([c[0] - R + i * R * 2 / 3, c[1] - 16 * s, c[0] - R + (i + 1) * R * 2 / 3, c[1] + 18 * s], 180, 360, fill=0) for i in range(3)]; d.line([c[0], c[1] - 10 * s, c[0], c[1] + R], fill=235, width=w); d.arc([c[0], c[1] + R - 30 * s, c[0] + 44 * s, c[1] + R + 26 * s], 0, 180, fill=235, width=w)
        if sign == "key": d.ellipse([c[0] - 38 * s, c[1] - R, c[0] + 38 * s, c[1] - R + 76 * s], outline=240, width=int(w * 1.4)); d.line([c[0], c[1] - R + 76 * s, c[0], c[1] + R], fill=240, width=int(w * 1.4)); [d.rectangle([c[0], c[1] + z * s, c[0] + 44 * s, c[1] + (z + 18) * s], fill=240) for z in (38, 70)]
        if sign == "moon": m = Image.new("L", im.size, 0); q_ = ImageDraw.Draw(m); q_.ellipse([c[0] - R * .85, c[1] - R * .85, c[0] + R * .85, c[1] + R * .85], fill=235); q_.ellipse([c[0] - R * .35, c[1] - R * .95, c[0] + R * 1.25, c[1] + R * .65], fill=0); im = Image.fromarray(np.maximum(np.asarray(im), np.asarray(m))); d = ImageDraw.Draw(im)
        if sign == "swing": d.line([c[0] - R, c[1] - R, c[0] + R, c[1] - R], fill=240, width=int(w * 1.5)); [d.line([c[0] + z * s, c[1] - R, c[0] + (z + 16) * s, c[1] + 52 * s], fill=240, width=w) for z in (-46, 34)]; d.rectangle([c[0] - 48 * s, c[1] + 48 * s, c[0] + 68 * s, c[1] + 64 * s], fill=240)
        if sign == "chair": d.rectangle([c[0] - 42 * s, c[1] - R, c[0] - 28 * s, c[1] + R], fill=240); d.rectangle([c[0] - 42 * s, c[1] + 4 * s, c[0] + 46 * s, c[1] + 20 * s], fill=240); d.rectangle([c[0] + 32 * s, c[1] + 4 * s, c[0] + 46 * s, c[1] + R], fill=240); [d.rectangle([c[0] - 42 * s, c[1] + z * s, c[0] - 28 * s + 0 * s, c[1] + (z + 9) * s], fill=240) for z in (-80, -50)]
        if sign == "door": d.pieslice([c[0] - 58 * s, c[1] - R, c[0] + 58 * s, c[1] - R + 116 * s], 180, 360, outline=240, width=w); d.line([c[0] - 53 * s, c[1] - R + 58 * s, c[0] - 53 * s, c[1] + R, c[0] + 53 * s, c[1] + R, c[0] + 53 * s, c[1] - R + 58 * s], fill=240, width=w); d.ellipse([c[0] - 14 * s, c[1] - 14 * s, c[0] + 14 * s, c[1] + 14 * s], fill=240); d.polygon([(c[0], c[1]), (c[0] - 18 * s, c[1] + 46 * s), (c[0] + 18 * s, c[1] + 46 * s)], fill=240)
        t = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255; ys, xs = slice(k // 3 * H, k // 3 * H + H), slice(k % 3 * 683, k % 3 * 683 + W); r = np.random.default_rng(k); o = r.integers(0, 2048, 2); ro = np.roll(A1, o, (0, 1))[:H, :W]; hr = np.roll(H1, o, (0, 1))[:H, :W]; b = np.roll(big, o, (0, 1))[:H, :W]; gg = np.roll(g, o, (0, 1))[:H, :W]; m = np.roll(mid, o, (0, 1))[:H, :W]; Y, X = np.mgrid[0:H, 0:W]; e = np.minimum(np.minimum(X, W - 1 - X), np.minimum(Y, H - 1 - Y)).astype(np.float32); foot = np.exp(-(((X - W / 2) / 190) ** 2 + ((Y - 560) / 260) ** 2)) * (.55 if k != 5 else .05)
        cut = np.maximum(nd.gaussian_filter(t, 1.0), .6 * nd.gaussian_filter(t, 2.4)) * (1 - foot * T.smooth(m, .30, .62)); c_ = hexc(["#67635a", "#5c5a55", "#6d675c", "#605a4f", "#575651", "#716c62"][k]) * (ro ** .8 * (.86 + .28 * b))[..., None]; c_ = c_ * (1 - .60 * nd.gaussian_filter(cut, 1.2)[..., None]) * (.45 + .55 * T.smooth(e, 0, 14))[..., None] * (1 - .25 * T.smooth(b, .55, .85))[..., None]; a[ys, xs] = c_ * (1 + .16 * foot)[..., None]; h[ys, xs] = T.smooth(e, 0, 12) * 14 + hr * 12 - cut * 11 - foot * 6
    save("tombs", a, h, np.clip(.74 + .14 * (g - .5) - .24 * T.smooth(big, .5, .8), .2, 1), 0., 3.0)


if __name__ == "__main__":
    for n in sys.argv[1:]: globals()[n]()
