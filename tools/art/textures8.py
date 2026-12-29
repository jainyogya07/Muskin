"""python textures8.py [now.png] [only=knit,splat,plaster]   studio_art, 4 x 2 pictures of 512 x 640: portraits that were never finished, because he has not lived them yet.
0 at ten, fades into charcoal  1 at thirty, the face scraped off  2 at seventy, no eyes  3 a drawing with a grid  4 something small and curled up, in a fan of light  5 the picture of this very moment  6 a sheet of studies  7 only eyes"""
import os, sys, numpy as np, cv2
from PIL import Image
T = os.environ.get("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex"); W, H = 512, 640; r = np.random.default_rng(24); P = np.asarray(Image.open(T + "/paint_a.png").convert("RGB"), np.float32) / 255; cell = lambda i: P[i // 4 * H:(i // 4 + 1) * H, i % 4 * W:(i % 4 + 1) * W].copy()
G = lambda a, s: cv2.GaussianBlur(a.astype(np.float32), (0, 0), s); ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); Y, X = np.mgrid[0:H, 0:W].astype(np.float32); y, x = Y / H, X / W


def noise(sx, sy, seed): q = cv2.GaussianBlur(np.random.default_rng(seed).normal(size=(H, W)).astype(np.float32), (0, 0), sigmaX=sx, sigmaY=sy); return q / q.std()


weave = .5 + .25 * np.sin(X * 2 * np.pi / 3.2) + .25 * np.sin(Y * 2 * np.pi / 3.2); dirt = noise(60, 60, 1) * .5 + noise(18, 18, 2) * .25
def raw(seed): d = noise(70, 70, seed) * .5 + noise(16, 16, seed + 1) * .22; return np.array([.56, .49, .38], np.float32) * (1 + .055 * d + .05 * (weave - .5))[..., None]
def coal(L, seed, k=1.0):
    """charcoal drawing of a picture: outline and a little hatching, on the grain of the cloth"""
    L = G(L, 2.2); e = np.clip((G(L, 5) - G(L, 1.2)) * 13, 0, 1) + np.clip((G(L, 1.6) - G(L, 5)) * 5, 0, 1) * .35; gx, gy = cv2.Sobel(L, cv2.CV_32F, 1, 0, ksize=5), cv2.Sobel(L, cv2.CV_32F, 0, 1, ksize=5); m = np.hypot(gx, gy); e = np.clip(e + np.clip(m * .32 - .06, 0, 1), 0, 1)
    dark = np.clip(.30 - G(L, 7), 0, .3) / .3; h = (.5 + .5 * np.sin((X + Y * .85) * .62 + noise(9, 9, seed) * 1.4)) ** 3 * ss(noise(22, 22, seed + 3), -.7, .9) * dark * .5; grain = np.clip(.60 + .5 * noise(.8, .8, seed + 5) + .3 * weave, 0, 1); return np.clip((e * 1.05 + h) * grain * k, 0, .93)


def bend(q, seed, k=46):
    """push a picture about, so that nothing in it runs straight"""
    return cv2.remap(q.astype(np.float32), X + k * noise(46, 46, seed) * .55, Y + k * noise(46, 46, seed + 1) * .55, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def strokes(m, seed, amp=.16):
    """a soft mask gets the edge of a dry brush: short bent strokes in three directions, and hairs in them"""
    q = 0 * x
    for k, a in enumerate((18, -34, 74)):
        M = cv2.getRotationMatrix2D((W / 2, H / 2), a, 1.5); n = cv2.warpAffine(noise(20, 3.4, seed + k), M, (W, H), borderMode=cv2.BORDER_REFLECT); w = ss(noise(34, 34, seed + 20 + k), -.6, .9); q = np.maximum(q - 9 * (k == 0), n * w) if k else n * w
    n = bend(q, seed + 50) * .8 + noise(14, 14, seed + 2) * .45; hair = bend(noise(12, .9, seed + 7), seed + 60, 60); return ss(m + amp * n + .035 * hair, .43, .57)


def mix(a, b, m): return a * (1 - m[..., None]) + b * m[..., None]
def drawn(i, seed, wash=.55): c = cell(i); L = c.mean(-1) * 1.6; k = coal(L, seed); a = raw(seed); u = ss(noise(50, 50, seed + 9) + 1.2 * (1 - np.hypot((x - .5) / .5, (y - .45) / .55)), .1, 1.4) * wash; a = mix(a, a * np.array([.55, .40, .27]) * 1.1, u); return c, a * (1 - k * .93)[..., None]


out = np.zeros((2 * H, 4 * W, 3), np.float32); hgt = np.zeros((2 * H, 4 * W), np.float32); gl = np.full((2 * H, 4 * W), .82, np.float32)
def put(k, a, h=None, g=None): j, i = k // 4 * H, k % 4 * W; out[j:j + H, i:i + W] = a; hgt[j:j + H, i:i + W] = weave * .25 if h is None else h; gl[j:j + H, i:i + W] = .84 if g is None else g


br = lambda s: noise(14, 1.6, s) * .5 + noise(1.6, 9, s + 1) * .3
# 0: a boy of ten. His face is nearly there, the rest is lines
c, a = drawn(13, 30); m = strokes(np.clip(1.25 - np.hypot((x - .50) / .30, (y - .30) / .30), 0, 1), 31); put(0, mix(a, c * 1.25, m), weave * .25 * (1 - m) + m * (.6 + br(32)), .84 - .42 * m)
# 1: thirty. Everything is done but somebody took a knife to the face
c, a = drawn(14, 40); m = strokes(np.clip(1.5 - np.hypot((x - .5) / .52, (y - .5) / .58), 0, 1), 41); q = mix(a, c * 1.2, m); f = np.clip(1.35 - np.hypot((x - .497) / .155, (y - .365) / .155), 0, 1); fm = ss(f + .10 * noise(3, 20, 43), .32, .62); sh = np.zeros_like(q)
for k in range(5): d = 26 * (k - 2); M = np.float32([[1, .35, d], [0, 1, 9 * (k % 2)]]); sh += cv2.warpAffine(cv2.blur(q, (95, 3)), M, (W, H), borderMode=cv2.BORDER_REPLICATE) / 5
sc = sh * (1 + .16 * noise(40, 1.0, 44))[..., None]; bare = ss(noise(34, 2.4, 45), .5, 1.2) * fm; q = mix(q, sc, fm); q = mix(q, raw(46) * .82, bare * .75); put(1, q, m * (.6 + br(47)) * (1 - fm) + fm * .35 * noise(40, 1.2, 48), .84 - .40 * m)
# 2: seventy. Finished. No eyes: the cloth looks through
c, a = drawn(15, 50); m = strokes(np.clip(1.9 - np.hypot((x - .5) / .55, (y - .5) / .60), 0, 1), 51); q = mix(a, c * 1.2, m); e = 0 * x
for ex, ey in ((.4356, .3573), (.5636, .3594)): e = np.maximum(e, np.clip(1.5 - np.hypot((x - ex) / .046, (y - ey) / .023), 0, 1))
em = ss(e + .05 * noise(4, 2, 53), .42, .60); rim = np.clip(ss(e + .05 * noise(4, 2, 53), .15, .42) - em, 0, 1); q = mix(q * (1 - .45 * rim)[..., None], raw(54) * .92, em); put(2, q, m * (.6 + br(55)) * (1 - em), .84 - .42 * m * (1 - em))
# 3: only a drawing, with a grid over it
c, a = drawn(14, 60, .25); gr = np.maximum(np.exp(-((X % 64 - 32) / .8) ** 2), np.exp(-((Y % 64 - 32) / .8) ** 2)) * np.clip(.5 + .4 * noise(6, 6, 61), 0, 1); a = a * (1 - .33 * gr)[..., None]; put(3, a)
# 4: a fan of light in the dark, and in it something small and curled up. It is a drawing. It looks like something else
a = raw(70) * .5; ang = np.arctan2(x - .5, (y + .06) * H / W); rad = np.hypot(x - .5, (y + .06) * H / W); fan = ss(.62 - np.abs(ang), 0, .05) * ss(rad, .26, .30) * ss(1.12 - rad, 0, .06); sp = np.clip(.42 + .16 * noise(1.6, 1.0, 71) + .22 * noise(7, 5, 72) + .15 * noise(26, 20, 73), 0, 1); v = fan * sp * .62; blob = np.exp(-(((x - .50) / .21) ** 2 + ((y - .55) / .165) ** 2) ** 2); v = v * (1 - .88 * blob)
def ell(cx, cy, rx, ry, a_=0): u = (x - cx) * np.cos(a_) + (y - cy) * H / W * np.sin(a_); w = -(x - cx) * np.sin(a_) + (y - cy) * H / W * np.cos(a_); return np.exp(-(((u / rx) ** 2 + (w / ry) ** 2) ** 1.6))
t = np.linspace(0, 1, 14); body = np.maximum.reduce([ell(.425, .500, .060, .052, .3)] + [ell(.485 + .105 * np.sin(k * 2.7) * .9, .520 + .085 * k ** 1.2, .036 - .010 * k, .036 - .010 * k) for k in t] + [ell(.485 + .02 * k, .60 - .02 * k, .014, .014) for k in t] + [ell(.440 + .05 * k, .565 + .01 * k, .011, .010) for k in t]); v = np.maximum(v, body * (.50 + .24 * noise(2.2, 1.6, 74) + .12 * noise(8, 8, 75))); v = np.clip(v, 0, 1); a = mix(np.array([.035, .034, .036]) * (1 + .5 * weave[..., None]), np.array([.80, .77, .70]) * np.ones_like(a), v ** 1.15); put(4, a, weave * .3)
# 5: the picture of this very moment (made from a frame of the game; until then a dark room with a light in it)
now = [q for q in sys.argv[1:] if q.endswith((".png", ".jpg"))]; ONLY = [q for a_ in sys.argv if a_.startswith("only=") for q in a_[5:].split(",")]; want = lambda n_: not ONLY or n_ in ONLY
if now:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); im = Image.open(now[0]).convert("RGB"); w_, h_ = im.size; k = min(w_ / W, h_ / H); im = im.crop((int(w_ / 2 - W * k / 2), int(h_ / 2 - H * k / 2), int(w_ / 2 + W * k / 2), int(h_ / 2 + H * k / 2))).resize((W, H), Image.LANCZOS); c = np.asarray(im, np.float32) / 255; c = cv2.edgePreservingFilter((c * 255).astype(np.uint8), flags=1, sigma_s=14, sigma_r=.35).astype(np.float32) / 255; c = cv2.stylization((c * 255).astype(np.uint8), sigma_s=9, sigma_r=.30).astype(np.float32) / 255 * .5 + c * .5; c = c * [1.06, .98, .84] * (1 + .05 * br(80))[..., None]; m = strokes(np.clip(1.75 - np.hypot((x - .5) / .58, (y - .52) / .62), 0, 1), 81); put(5, mix(raw(82) * .8, c, m), m * (.6 + br(83)), .84 - .42 * m)
else: put(5, raw(80) * (.12 + .5 * np.exp(-((x - .5) / .2) ** 2 - ((y - .45) / .2) ** 2))[..., None], None)
# 6: studies on paper: eyes, a mouth, a hand that is not finished
pa = np.array([.66, .61, .50]) * (1 + .03 * noise(40, 40, 90) + .015 * noise(1, 1, 91))[..., None]; k = 0 * x
for n, (ci, x0, y0, x1, y1, px, py, sz) in enumerate(((13, .36, .31, .64, .41, .28, .16, .44), (14, .36, .31, .64, .41, .72, .30, .42), (15, .36, .31, .64, .41, .30, .45, .46), (14, .40, .40, .60, .50, .72, .56, .34), (9, .28, .14, .72, .56, .30, .78, .42), (17, .38, .40, .62, .52, .74, .82, .36))):
    s = cell(ci)[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)].mean(-1) * 1.9; w_ = int(sz * W); h_ = int(w_ * s.shape[0] / s.shape[1]); s = cv2.resize(s, (w_, h_), interpolation=cv2.INTER_CUBIC); big = np.full((H, W), float(s.mean()), np.float32); j, i = int(py * H - h_ / 2), int(px * W - w_ / 2); j = max(0, min(H - h_, j)); i = max(0, min(W - w_, i)); fy, fx = np.mgrid[0:h_, 0:w_] / [[[h_]], [[w_]]]; fade_ = ss(1.06 - np.hypot((fx - .5) / .5, (fy - .5) / .5), .0, .55); big[j:j + h_, i:i + w_] = s * fade_ + s.mean() * (1 - fade_); mask = 0 * x; mask[j:j + h_, i:i + w_] = fade_; k = np.maximum(k, ss(coal(big, 92 + n, 1.0), .22, .95) * mask * .8)
put(6, pa * (1 - k * .9)[..., None], noise(1, 1, 99) * .05, .9)
# 7: a canvas on which somebody has only painted the eyes
a = raw(100); a = mix(a, a * np.array([.62, .50, .38]), ss(noise(60, 60, 101) + .6, 0, 1.6) * .5); c = cell(17) * 1.25; m = strokes(np.clip(1.45 - np.hypot((x - .50) / .155, (y - .358) / .040), 0, 1), 102, .08); put(7, mix(a, c, m), weave * .25 * (1 - m) + m * (.7 + br(103)), .84 - .5 * m)
hh = hgt * .55; gy, gx = np.gradient(hh); n = np.stack([-gx, gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); im = lambda q: Image.fromarray((np.clip(q, 0, 1) * 255 + .5).astype(np.uint8)); im(out).save(T + "/studio_art_a.png"); im(n * .5 + .5).save(T + "/studio_art_n.png"); im(np.stack([np.ones_like(gl), gl, 0 * gl], -1)).save(T + "/studio_art_r.png"); print("studio_art", out.mean((0, 1)))


# ---- red wool, stocking stitch: 14 stitches x 18 rows per tile
def knit(name, col, S=1024, cols=14, rows=18, seed=5):
    j, i = np.mgrid[0:S, 0:S].astype(np.float32) / S; q = np.random.default_rng(seed); nz = lambda s, k: cv2.GaussianBlur(np.pad(np.random.default_rng(k).normal(size=(S, S)).astype(np.float32), 200, mode="wrap"), (0, 0), sigmaX=s, sigmaY=s)[200:-200, 200:-200]; N_ = lambda s, k: (lambda a: a / a.std())(nz(s, k))
    u = i * cols + .10 * np.sin(j * 2 * np.pi * 2 + 1) * .6; v = j * rows; h = np.zeros((S, S), np.float32); tw = np.zeros((S, S), np.float32); c = np.floor(u); fu = u - c
    for dr in (-1, 0, 1):                                                                      # a stitch is a V; the next row comes out of its middle
        r = np.floor(v) + dr; fv = v - r
        for sgn in (-1, 1):
            ax, ay, bx, by = .5 + sgn * .06, -.22, .5 + sgn * .34, 1.10; wx, wy = (bx - ax), (by - ay) * 1.0; px, py = fu - ax, fv - ay; t = np.clip((px * wx + py * wy) / (wx * wx + wy * wy), 0, 1); d = np.hypot(px - t * wx, (py - t * wy) * .8); R = .235 * (1 - .25 * np.abs(t * 2 - 1) ** 3); e = np.sqrt(np.clip(1 - (d / R) ** 2, 0, 1)) * (.62 + .38 * np.sin(np.pi * np.clip(t, .02, .98)) ** .6); up = e > h; h = np.where(up, e, h); tw = np.where(up, np.sin((t * 5.5 + (px * wy - py * wx) * 9 * sgn) * 2 * np.pi) * .5 + .5, tw)
    fz = N_(1.0, seed + 1) * .6 + N_(2.6, seed + 2) * .5; H_ = h * (1 + .05 * fz) + .10 * tw * (h > .1); base = np.array(col, np.float32); a = base * (.20 + .95 * h ** .8)[..., None] * (1 + .10 * (tw - .5) + .10 * fz * .6 + .06 * N_(60, seed + 4))[..., None]; hair = np.clip(np.abs(N_(.8, seed + 7)) - 2.0, 0, 1) * h; a = a + hair[..., None] * np.array([.20, .10, .09])
    g = H_ * 15; gy = (np.roll(g, -1, 0) - np.roll(g, 1, 0)) / 2; gx = (np.roll(g, -1, 1) - np.roll(g, 1, 1)) / 2; n = np.stack([-gx, gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); im(a).save(f"{T}/{name}_a.png"); im(n * .5 + .5).save(f"{T}/{name}_n.png"); im(np.stack([np.clip(.35 + .75 * h, 0, 1), np.full_like(h, .93), 0 * h], -1)).save(f"{T}/{name}_r.png"); print(name, a.mean((0, 1)))


if want("knit"): knit("knit_red", (.60, .035, .030))


# ---- paint that has fallen on the floor for years. RGBA
def splat(S=1024, seed=31):
    q = np.random.default_rng(seed); C = np.zeros((S, S, 3), np.float32); A_ = np.zeros((S, S), np.float32); Hh = np.zeros((S, S), np.float32); yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); COL = [(.62, .58, .50), (.60, .55, .47), (.30, .19, .06), (.20, .075, .035), (.03, .05, .10), (.02, .02, .022), (.26, .022, .02), (.13, .15, .11), (.42, .34, .24)]
    nz = lambda s, k: (lambda a: a / a.std())(cv2.GaussianBlur(np.random.default_rng(k).normal(size=(S, S)).astype(np.float32), (0, 0), s)); fade_ = np.clip((1 - np.hypot((xx - S / 2) / (S / 2), (yy - S / 2) / (S / 2))) / .25, 0, 1)
    def blob(cx, cy, r, col, st=1., an=0., al=1.):
        R = int(r * max(st, 1) * 1.8) + 3; x0, x1, y0, y1 = max(0, int(cx - R)), min(S, int(cx + R)), max(0, int(cy - R)), min(S, int(cy + R));
        if x1 <= x0 or y1 <= y0: return
        X_, Y_ = xx[y0:y1, x0:x1] - cx, yy[y0:y1, x0:x1] - cy; u, v = X_ * np.cos(an) + Y_ * np.sin(an), -X_ * np.sin(an) + Y_ * np.cos(an); t = np.arctan2(v, u); k = q.uniform(0, 6.28, 3); rr = r * (1 + .10 * np.sin(3 * t + k[0]) + .08 * np.sin(5 * t + k[1]) + .05 * np.sin(9 * t + k[2])); d = np.hypot(u / st, v) / rr; m = np.clip((1 - d) * r / 1.6 + .5, 0, 1) * al; a = A_[y0:y1, x0:x1]; c = C[y0:y1, x0:x1]; c[:] = c * (1 - m[..., None]) + np.array(col) * m[..., None]; a[:] = np.maximum(a * (1 - m) + m, a); h = Hh[y0:y1, x0:x1]; h[:] = np.where(m > .4, np.clip(1 - d ** 6, 0, 1) * min(r / 14, 1), h)
    for _ in range(46):                                                                         # a brush is shaken: a row of drops that get smaller
        x0, y0 = q.uniform(.1, .9, 2) * S; a = q.uniform(0, 6.28); c = COL[q.integers(len(COL))]; n = int(q.integers(4, 22)); L = q.uniform(60, 330)
        for k in range(n): t = k / n; blob(x0 + np.cos(a) * L * t + q.normal(0, 9), y0 + np.sin(a) * L * t + q.normal(0, 9), max(1.1, q.uniform(1.4, 9) * (1 - .7 * t)), c, 1 + 1.6 * q.random() * t, a)
    for _ in range(420): blob(*(q.uniform(.04, .96, 2) * S), q.gamma(1.6, 1.3) + .7, COL[q.integers(len(COL))])
    for _ in range(9): blob(*(q.uniform(.2, .8, 2) * S), q.uniform(12, 30), COL[q.integers(len(COL))], q.uniform(1, 1.7), q.uniform(0, 6))
    sm = np.zeros((S, S, 3), np.float32); sa = np.zeros((S, S), np.float32)                       # and somebody has wiped with the shoe
    for _ in range(7): x0, y0 = q.uniform(.25, .75, 2) * S; a = q.uniform(0, 6.28); u, v = (xx - x0) * np.cos(a) + (yy - y0) * np.sin(a), -(xx - x0) * np.sin(a) + (yy - y0) * np.cos(a); m = np.exp(-(u / 95) ** 4) * np.exp(-(v / 26) ** 2) * np.clip(.35 + .4 * nz(1.2, 900 + _)[0:1] * 0 + .4 * np.sin(v * 1.7 + 3 * np.sin(u * .01)), 0, 1) * .38; c = np.array(COL[q.integers(len(COL))]); sm = np.where((m > sa)[..., None], c, sm); sa = np.maximum(sa, m)
    al = np.maximum(A_, sa * (1 - A_)); C = np.where((A_ > .02)[..., None], C, sm); al = al * fade_ * np.clip(1.15 - .22 * np.abs(nz(5, 77)), .25, 1); far = cv2.dilate(C, np.ones((9, 9))); C = np.where((al > .03)[..., None], C, far); C = C ** (1 / 2.2); hh = cv2.GaussianBlur(Hh, (0, 0), 1.2) * 5; gy, gx = np.gradient(hh); n = np.stack([-gx, gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    Image.fromarray((np.clip(np.dstack([C, al]), 0, 1) * 255 + .5).astype(np.uint8), "RGBA").save(f"{T}/splat_a.png"); im(n * .5 + .5).save(f"{T}/splat_n.png"); im(np.stack([np.ones_like(al), np.where(A_ > .5, .42, .8), 0 * al], -1)).save(f"{T}/splat_r.png"); print("splat", al.mean())


if want("splat"): splat()


# ---- white plaster on brick, a good part of it has come down. 2.7 m, 10 x 2 bricks of the brick set
def plasterbrick(S=2048, seed=44):
    L = lambda n, k: np.asarray(Image.open(f"{T}/{n}_{k}.png").convert("RGB").resize((S, S), Image.LANCZOS), np.float32) / 255; B2 = lambda n, k: np.tile(np.asarray(Image.open(f"{T}/{n}_{k}.png").convert("RGB").resize((S // 2, S // 2), Image.LANCZOS), np.float32) / 255, (2, 2, 1)); W_ = lambda s, k: (lambda a: a / a.std())(cv2.GaussianBlur(np.pad(np.random.default_rng(k).normal(size=(S, S)).astype(np.float32), 700, mode="wrap"), (0, 0), s)[700:-700, 700:-700])
    f = W_(150, seed) * 1.0 + W_(52, seed + 1) * .42 + W_(17, seed + 2) * .20 + W_(6, seed + 3) * .09 + W_(2.2, seed + 4) * .035; e = (f - .78) / .05; m = np.clip(e, 0, 1); m = m * m * (3 - 2 * m)                                      # 1 = bare brick
    lip = np.exp(-((e + .55) / .55) ** 2); sh = np.exp(-((e - 1.4) / 1.3) ** 2) * (e > .2); cr = np.exp(-(np.abs(W_(60, seed + 7) + .30 * W_(14, seed + 8)) / .010) ** 2) * np.clip(W_(120, seed + 9) + .3, 0, 1)
    p, b = L("plaster", "a"), B2("brick", "a"); tone = (1 + .05 * W_(90, seed + 5))[..., None]; stain = np.clip(W_(170, seed + 6) - .5, 0, 1.4)[..., None]; p = p * 1.02 * tone * (1 - stain * np.array([.12, .17, .26])) * (1 - .55 * cr)[..., None]; p = p * (1 - .10 * lip)[..., None] + .05 * lip[..., None]; wash = np.clip(.42 + .30 * W_(40, seed + 10), 0, .85)[..., None]; b = b * (1 - wash * .55) + np.array([.62, .58, .52]) * wash * .55 * (.6 + .8 * b.mean(-1, keepdims=True)); b = b * (1 - .62 * sh)[..., None]; a = p * (1 - m[..., None]) + b * m[..., None]
    n = (L("plaster", "n") * 2 - 1) * (1 - m[..., None]) + (B2("brick", "n") * 2 - 1) * m[..., None]; h = (1 - m) * 11 - 2.2 * cr + .9 * lip; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2; n[..., 0] -= gx * .9; n[..., 1] += gy * .9; n[..., 2] = np.maximum(n[..., 2], .2); n /= np.linalg.norm(n, axis=-1, keepdims=True); r_ = L("plaster", "r") * (1 - m[..., None]) + B2("brick", "r") * m[..., None]; r_[..., 0] *= 1 - .5 * sh; r_[..., 2] = 0
    im(a).save(f"{T}/plaster_br_a.png"); im(n * .5 + .5).save(f"{T}/plaster_br_n.png"); im(r_).save(f"{T}/plaster_br_r.png"); print("plaster_br", a.mean((0, 1)), "bare", m.mean())


if want("plaster"): plasterbrick()
