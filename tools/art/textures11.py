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
    f(n).save(f"{OUT}/{name}_n.png", compress_level=1); f(np.stack([np.broadcast_to(o, sh), np.broadcast_to(np.clip(r, .04, 1), sh), np.broadcast_to(m, sh)], -1)).save(f"{OUT}/{name}_r.png", compress_level=1); print(" ", name, sh, a.reshape(-1, a.shape[-1]).mean(0).round(3), flush=True)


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


FT = os.environ.get("FONTS", "/tmp/claude-0/s/544605272764/scratchpad/fonts/")                # OFL fonts from npm @fontsource/*
def ft(n, size): return ImageFont.truetype(FT + dict(lime="limelight-400-normal", fell="im-fell-english-400-normal", felli="im-fell-english-400-italic", type="special-elite-400-normal", cin="cinzel-700-normal", play="playfair-display-900-normal", playi="playfair-display-700-italic", rye="rye-400-normal", playb="playfair-display-700-normal")[n] + ".ttf", int(size))


def meat():
    """wet dark muscle: strands, fat between them, thin vessels; 16 cm"""
    N = 1024; T.N = N if hasattr(T, "N") else None; f = lambda *q, **k: T.n01(*q, **k)[:N, :N]
    n = T.n01(81, 3, 60, 1.3); w = T.noise(82, 3, 40, 1.6); S = n.shape[0]; y, x = np.mgrid[0:S, 0:S].astype(np.float32) / S; st = T.n01(83, 20, 700, .9, sx=.16, sy=1.); fi = T.n01(84, 200, 1000, .6); V = T.voronoi(85, 60, warp=None) if False else None; ri = 1 - np.abs(T.noise(86, 4, 60, 1.7)) * 1.9; ve = T.smooth(ri, .80, .97); ri2 = 1 - np.abs(T.noise(87, 10, 160, 1.4)) * 1.7; v2 = T.smooth(ri2, .84, .98) * .7
    fat = T.smooth(n * .7 + st * .3, .60, .74); c = hexc("#4a0f0d") * (1 - st[..., None]) + hexc("#7a2219") * st[..., None]; c = c * (.62 + .60 * n)[..., None]; c = c * (1 - .75 * fat[..., None]) + hexc("#a9834f") * (.8 + .3 * fi)[..., None] * .75 * fat[..., None]; k = np.clip(ve + v2, 0, 1)[..., None]; c = c * (1 - .72 * k) + hexc("#1c0c16") * .72 * k; h = st * 1.6 + ve * 3 + v2 * 1.2 + fat * 2 + (fi - .5) * .3
    save("meat", c, h, np.clip(.30 + .22 * (fi - .5) + .16 * fat - .10 * ve, .10, 1), 0., 3.0)


def hide():
    """fine grained leather, scuffed; grey brown so that a tint makes every colour of it; 50 cm"""
    v = T.voronoi(91, 32000, k=2)[0]; cell = v[..., 1] - v[..., 0]; cell = cell / np.percentile(cell, 98); g = T.n01(92, 3, 80, 1.4); f = T.n01(93, 200, 1000, .5); cr = T.smooth(1 - np.abs(T.noise(94, 3, 70, 1.8)) * 2.4, .86, .99); sc = T.smooth(T.n01(95, 30, 900, .9, sx=1., sy=.12), .74, .86) * T.smooth(g, .45, .7)
    p = T.smooth(cell, .02, .42); c = hexc("#8c8074") * (.60 + .40 * p)[..., None] * (.74 + .50 * g)[..., None]; c = c * (1 - .45 * cr)[..., None]; c = c * (1 - .5 * sc[..., None]) + np.array([.74, .66, .54]) * .5 * sc[..., None]
    save("hide", c, p * 1.5 + (f - .5) * .4 - cr * 2.0 - sc * .5, np.clip(.50 + .14 * (1 - p) + .22 * sc + .10 * (g - .5), .2, .95), 0., 2.2)


def film():
    """four strips of 35 mm film, 16 frames each, seen against light: 0 the bricked door, 1 the open door, 2 black with one white dot, 3 rooms with nobody in them"""
    from PIL import Image, ImageDraw, ImageFilter
    W, H_ = 2048, 512; im = Image.new("RGB", (W, H_), "#120a05"); d = ImageDraw.Draw(im); r = np.random.default_rng(12)
    for row in range(4):
        y0 = row * 128
        for k in range(64): x = k * 32 + 8; [d.rounded_rectangle([x, y, x + 15, y + 11], 3, fill="#c9b084") for y in (y0 + 6, y0 + 111)]
        for f in range(16):
            x = f * 128; q = Image.new("RGB", (118, 86), "#0d0704"); e = ImageDraw.Draw(q); s_ = 1 + .02 * f
            if row < 2:
                e.rectangle([0, 0, 118, 64], fill="#6b4a28"); e.rectangle([0, 64, 118, 86], fill="#3a2513"); e.rectangle([37, 10, 81, 72], fill="#24150a")
                if row == 0:
                    for j in range(9): [e.rectangle([41 + i * 10 - (j % 2) * 5, 15 + j * 6.2, 41 + i * 10 - (j % 2) * 5 + 8.6, 15 + j * 6.2 + 5], fill=("#8a5a34", "#7a4c2a", "#96643a")[(i * 3 + j * 5) % 3]) for i in range(5)]; e.rectangle([37, 10, 41, 72], fill="#24150a"); e.rectangle([77, 10, 81, 72], fill="#24150a"); e.rectangle([82, 10, 90, 72], fill="#6b4a28")
                else: e.rectangle([41, 14, 77, 72], fill="#d8c79a"); e.polygon([(41, 72), (77, 72), (92, 86), (26, 86)], fill="#a8875a"); e.ellipse([62, 20, 71, 29], fill="#fff6d8"); [e.line([(46 + i * 7, 72), (47 + i * 7 + r.normal(0, 2), 40 + r.uniform(-8, 8))], fill="#5a4424", width=2) for i in range(4)]; e.polygon([(41, 14), (30, 8), (30, 80), (41, 72)], fill="#4a2e16")
            elif row == 2: (e.ellipse([57, 41, 61, 45], fill="#f4ecd2") if f in (7,) else None)
            else:
                b = ("#54381d", "#3b2a18", "#6a4b2a")[f % 3]; e.rectangle([0, 0, 118, 86], fill=b); e.polygon([(0, 86), (118, 86), (84, 54), (34, 54)], fill="#2b1a0c"); e.rectangle([34, 16, 84, 54], fill="#7d5c36"); [e.rectangle([x_, 24, x_ + 12, 40], fill="#1c1008") for x_ in (40, 66)]; e.rectangle([54, 42, 64, 58], fill="#120a05")
            n = r.normal(0, 7, (86, 118, 1)); q = Image.fromarray(np.clip(np.asarray(q, np.float32) * (.86 + .14 * r.random()) + n, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6)); im.paste(q, (x + 5, y0 + 21))
    a = np.asarray(im, np.float32) / 255; a = a * (1 - .25 * (r.random((H_, W, 1)) > .998)); S = Image.fromarray((a * 255).astype(np.uint8)); S.save(f"{OUT}/film_a.png"); Image.fromarray(np.full((H_, W, 3), (128, 128, 255), np.uint8)).save(f"{OUT}/film_n.png"); Image.fromarray(np.full((H_, W, 3), (255, 56, 0), np.uint8)).save(f"{OUT}/film_r.png"); print("  film")


def signs():
    """2048 sheet for the cinema and the upper hall: four posters (from public domain paintings), door hangers, glass signs, enamel plates, seat numbers, tickets -> signs.json (u0 v0 u1 v1)"""
    N = 2048; a = np.zeros((N, N, 3), np.float32) + .06; h = np.zeros((N, N), np.float32); ro = np.full((N, N), .75, np.float32); me = np.zeros((N, N), np.float32); reg = {}; g1, g2, g3 = T.n01(71, 100, 1000, .6), T.n01(72, 3, 200, 1.4), T.n01(73, 300, 1000, .4); arts = {k: Image.open(f"{OUT}/art{k}_a.png").convert("RGB") for k in (1, 2)}; r = np.random.default_rng(8)
    def put(n, x, y, c, hh=None, rr=.75, mm=0.):
        H_, W_ = c.shape[:2]; a[y:y + H_, x:x + W_] = c; h[y:y + H_, x:x + W_] = 0 if hh is None else hh; ro[y:y + H_, x:x + W_] = rr; me[y:y + H_, x:x + W_] = mm; reg[n] = [round((x + 1) / N, 5), round(1 - (y + H_ - 1) / N, 5), round((x + W_ - 1) / N, 5), round(1 - (y + 1) / N, 5)]
    def text(d, xy, t, f, fill, sp=0, shadow=None):
        w = sum(d.textlength(c, font=f) + sp for c in t) - sp; x = xy[0] - w / 2
        for c in t:
            if shadow: d.text((x + shadow[0], xy[1] + shadow[0]), c, font=f, fill=shadow[1], anchor="lm")
            d.text((x, xy[1]), c, font=f, fill=fill, anchor="lm"); x += d.textlength(c, font=f) + sp
        return w
    fit = lambda d, t, n, size, W, sp=0: next(ft(n, q) for q in np.arange(size, 5, -1) if sum(d.textlength(c, font=ft(n, q)) + sp for c in t) < W)
    def poster(k, box, pal, title, tag, over=None, crop=.5, tc="#efe2bd", mix=.35):
        W_, H_, s = 480, 720, 2; b = arts[k].crop([int(v) for v in box]); f = max(W_ * s / b.width, H_ * s / b.height); b = b.resize((int(b.width * f) + 1, int(b.height * f) + 1), Image.LANCZOS); ox = int((b.width - W_ * s) * crop); b = b.crop((ox, 0, ox + W_ * s, H_ * s)); q = np.asarray(b, np.float32) / 255; l = q @ np.array([.3, .59, .11]); lo, hi = np.percentile(l, [2, 98.5]); l = np.clip((l - lo) / (hi - lo + 1e-6), 0, 1) ** .85; c0, c1, c2 = [hexc(z) for z in pal]; g = np.where(l[..., None] < .5, c0 + (c1 - c0) * l[..., None] * 2, c1 + (c2 - c1) * (l[..., None] * 2 - 1)); q = g * (1 - mix) + q * mix
        y = np.linspace(0, 1, H_ * s)[:, None, None]; q = q * (1 - .80 * T.smooth(1 - y, .66, 1.0)) * (1 - .92 * T.smooth(y, .70, .93)); im = Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); cx = W_ * s // 2
        if over: over(im, d, s)
        d = ImageDraw.Draw(im); text(d, (cx, 44 * s), "THE OWNER PRESENTS", ft("cin", 15 * s), tc, 5 * s); yy = 92 * s
        for t in title: f = fit(d, t, "lime", 70 * s, 420 * s, 2 * s); hh = f.size; text(d, (cx, yy + hh * .5), t, f, tc, 2 * s, (3 * s, "#120805")); yy += hh * 1.02
        f = fit(d, tag, "playi", 25 * s, 410 * s); text(d, (cx, 596 * s), tag, f, tc); text(d, (cx, 640 * s), "NOW SHOWING  ·  EVERY NIGHT  ·  2:15", ft("cin", 15 * s), "#d8a24a", 2 * s); [text(d, (cx, (664 + 13 * i) * s), t, fit(d, t, "fell", 10.5 * s, 420 * s, s), "#a89a7c", s) for i, t in enumerate(("A PICTURE IN ONE REEL.  NO INTERVAL.  NO EXIT DURING THE PERFORMANCE.", "THE MANAGEMENT KEEPS ANYTHING LEFT ON THE SEATS."))]
        q = np.asarray(im.resize((W_, H_), Image.LANCZOS), np.float32) / 255; X, Y = np.meshgrid(np.arange(W_), np.arange(H_)); e = np.minimum(np.minimum(X, W_ - 1 - X), np.minimum(Y, H_ - 1 - Y)); q = np.where((e < 15)[..., None], hexc("#cdbd95") * .9, q); q = np.where(((e >= 15) & (e < 17))[..., None], hexc("#2a1a10"), q); o = r.integers(0, 900, 2); n1, n2, n3 = (np.roll(z, o, (0, 1))[:H_, :W_] for z in (g1, g2, g3))
        cr = sum(np.exp(-((Z - z) / 1.6) ** 2) for Z, z in ((X, W_ * .5 + 2), (Y, H_ * .333), (Y, H_ * .666))); q = q * (.80 + .34 * n2 + .12 * (n1 - .5))[..., None] * (1 - .10 * (n3[..., None] - .5)); wr = np.clip(cr * T.smooth(n1, .42, .7) * .9 + T.smooth(9 - e, 0, 9) * T.smooth(n1, .5, .8), 0, 1)[..., None]; q = q * (1 - wr) + np.array([.62, .57, .46]) * wr; st = T.smooth(n2, .64, .82)[..., None]; q = q * (1 - .35 * st) + np.array([.24, .16, .08]) * .35 * st
        return q, .9 * cr + n1 * .22, np.clip(.52 + .3 * (n1 - .5) + .25 * wr[..., 0], .2, 1)
    def chair(im, d, s):
        c, y = 240 * s, 560 * s; k = "#0a0403"; w = 62 * s; d.polygon([(c - w, y - 250 * s), (c - w * .8, y - 290 * s), (c - w * .3, y - 312 * s), (c, y - 330 * s), (c + w * .3, y - 312 * s), (c + w * .8, y - 290 * s), (c + w, y - 250 * s), (c + w * .92, y - 96 * s), (c - w * .92, y - 96 * s)], fill=k); d.polygon([(c - w * 1.25, y - 100 * s), (c + w * 1.25, y - 100 * s), (c + w * 1.15, y - 70 * s), (c - w * 1.15, y - 70 * s)], fill=k)
        for q in (-1, 1): d.polygon([(c + q * w * 1.12, y - 72 * s), (c + q * w * .92, y - 72 * s), (c + q * w * 1.02, y), (c + q * w * 1.12, y)], fill=k); d.rectangle([c + min(q * w * 1.05, q * w * 1.22), y - 170 * s, c + max(q * w * 1.05, q * w * 1.22), y - 96 * s], fill=k)
    def clockeye(im, d, s):
        c, y, R = 330 * s, 268 * s, 62 * s; d.ellipse([c - R, y - R, c + R, y + R], outline="#f0dc9a", width=4 * s); [d.line([c + R * .82 * np.sin(t), y - R * .82 * np.cos(t), c + R * .94 * np.sin(t), y - R * .94 * np.cos(t)], fill="#f0dc9a", width=3 * s) for t in np.arange(12) * np.pi / 6]
        for t, l, w in ((np.radians(67.5), .50, 6), (np.radians(90), .74, 4)): d.line([c, y, c + R * l * np.sin(t), y - R * l * np.cos(t)], fill="#f0dc9a", width=w * s)
    def swing(im, d, s):
        x, y = 240 * s, 420 * s; k = "#060404"
        for q in (-1, 1): d.line([x + q * 16 * s + 22 * s, 0, x + q * 34 * s, y], fill=k, width=3 * s)
        d.polygon([(x - 44 * s, y + 3 * s), (x + 44 * s, y - 5 * s), (x + 44 * s, y + 6 * s), (x - 44 * s, y + 14 * s)], fill=k)
    for i, (q, rh, rr) in enumerate((poster(2, (0, 0, 476, 645), ("#0d0304", "#7c1711", "#e8b05a"), ("THE", "GOOD CHAIR"), "She only sat down for a minute.", None, .5), poster(2, (942, 0, 1398, 566), ("#050a10", "#29505a", "#e6d493"), ("THE LAST", "GUEST"), "There is always room for one more.", clockeye, .5), poster(1, (782, 0, 1356, 640) if False else (0, 0, 535, 665), ("#04040a", "#2d2f63", "#e9d9b0"), ("GOOD", "NIGHT"), "Nobody in this picture ever wakes.", None, .5, mix=.55), poster(1, (783, 1247, 1410, 1708), ("#0a0608", "#6d2f2a", "#eeb86a"), ("THE EMPTY", "SWING"), "It moves when nobody is looking.", swing, .5))): put(f"poster{i}", 16 + i * 508, 12, q, rh, rr)
    def plate(W_, H_, bg, lines, fg, font_="cin", rough=.25, edge=True, metal=0., sp=2, worn=1., s=3):
        im = Image.new("RGB", (W_ * s, H_ * s), bg); d = ImageDraw.Draw(im); m = Image.new("L", im.size, 0); dm = ImageDraw.Draw(m)
        if edge: d.rounded_rectangle([5 * s, 5 * s, (W_ - 5) * s, (H_ - 5) * s], 8 * s, outline=fg, width=max(1, int(1.6 * s)))
        y = 0; tot = sum(q for _, q in lines); y = (H_ * s - tot * s * 1.12) / 2
        for t, q in lines: f = fit(d, t, font_, q * s, (W_ - 22) * s, sp * s); text(d, (W_ * s / 2, y + q * s * .56), t, f, fg, sp * s); text(dm, (W_ * s / 2, y + q * s * .56), t, f, 255, sp * s); y += q * s * 1.12
        q = np.asarray(im.resize((W_, H_), Image.LANCZOS), np.float32) / 255; m = np.asarray(m.resize((W_, H_), Image.LANCZOS), np.float32) / 255; o = r.integers(0, 900, 2); n1, n2 = (np.roll(z, o, (0, 1))[:H_, :W_] for z in (g1, g2)); q = q * (.82 + .30 * n2 + .08 * (n1 - .5))[..., None]; X, Y = np.meshgrid(np.arange(W_), np.arange(H_)); e = np.minimum(np.minimum(X, W_ - 1 - X), np.minimum(Y, H_ - 1 - Y)); ch = np.clip(T.smooth(n1 * .6 + n2 * .4, .66, .72) + T.smooth(6 - e, 0, 6) * T.smooth(n1, .55, .75), 0, 1) * worn; q = q * (1 - ch[..., None]) + np.array([.085, .045, .025]) * ch[..., None]; return q, m * .5 - ch * 1.0 + n1 * .15, np.clip(rough + .12 * (n2 - .5) + .55 * ch, .06, 1), metal * (1 - ch)
    y = 752
    for i, (t, bg) in enumerate(((("DO", "NOT", "DISTURB"), "#7a1410"), (("PLEASE", "BE", "SEATED"), "#1d3a2c"))):
        q, m, rr, _ = plate(200, 520, bg, [("", 190)] + [(z, 44) for z in t] + [("", 60)], "#e9dcb4", "play", .55, True, 0, 1, .35); put(f"hang{i}", 16 + i * 216, y, q, m, rr)
    q, m, rr, _ = plate(1000, 190, "#e4d6ac", [("CINEMA", 150)], "#8c1210", "lime", .12, True, 0, 34, .12); put("cinema", 452, y, q, m, rr)
    for i, (n, t, w, bg, fg) in enumerate((("fuses", (("DANGER", 46), ("FUSES", 40)), 300, "#d9c98c", "#7a100c"), ("private", (("PRIVATE", 52),), 300, "#14233a", "#e6dfc8"), ("exit", (("NO EXIT", 60),), 300, "#7a100c", "#e6dfc8"), ("way", (("BACK SOON", 40), ("The Projectionist", 30)), 300, "#cdbd95", "#2a1a10"))): q, m, rr, _ = plate(w, 120, bg, list(t), fg, "cin" if n != "way" else "fell", worn=.30); put(n, 452 + i * 316, y + 206, q, m, rr)
    q, m, rr, _ = plate(560, 380, "#cbb98c", [("ADMISSION", 62), ("Stalls ........ one year", 36), ("Circle ........ ten years", 36), ("Children .... their names", 36), ("Return tickets are not sold.", 30)], "#33170e", "fell", .8, True, 0, 1, .4); put("price", 452, y + 342, q, m, rr)
    q, m, rr, _ = plate(340, 150, "#b8442f", [("ADMIT ONE", 44), ("No 215", 40)], "#2a0d08", "rye", .85, True, 0, 1, .3); put("ticket", 1028, y + 342, q, m, rr)
    for i, t in enumerate("ABCDE"): q, m, rr, mt = plate(64, 64, "#8a6a2c", [(t, 44)], "#1a1007", "cin", .30, False, .9, 0, .3); put(f"row{t}", 1384 + i * 72, y + 342, q, m, rr, mt)
    for i in range(16): q, m, rr, mt = plate(64, 48, "#8a6a2c", [(str(i + 1), 34)], "#1a1007", "cin", .30, True, .9, 0, .3); put(f"seat{i + 1}", 1384 + i % 8 * 72, y + 420 + i // 8 * 56, q, m, rr, mt)
    for i, t in enumerate(("2", "1", "5")): q, m, rr, mt = plate(110, 130, "#8a6a2c", [(t, 100)], "#150c05", "play", .28, True, .9, 0, .3); put(f"no{i}", 1028 + i * 118, y + 504, q, m, rr, mt)
    q, m, rr, _ = plate(520, 300, "#c8b78c", [("PROGRAMME", 44), ("1. You arrive.", 32), ("2. You sleep.", 32), ("3. You sit down.", 32), ("4. (the reel is burnt here)", 30)], "#2b1a10", "type", .85, False, 0, 0, .5); put("programme", 16, 1500, q, m, rr)
    save("signs", a, h, ro, me, 3.0); json.dump(reg, open(HERE + "/signs.json", "w"), separators=(",", ":")); print(len(reg), "signs")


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
