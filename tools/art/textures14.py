"""python textures14.py notes    papers of the last loops on one sheet: the chart on the nurse's board, two notes, nine envelopes with names, dial of her watch, band of the new-born"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import texlib as T, textures11 as Q, textures13 as T13
from textures13 import Sheet, paper, hexc, INK, HAND
from PIL import Image, ImageDraw
from scipy import ndimage as nd
N = 2048
# px on the sheet: x0, y0, x1, y1 (y down)
P = dict(chart=(0, 0, 900, 1250), birth_note=(910, 0, 1590, 470), truth_f=(910, 480, 1590, 1250), truth_b=(0, 1260, 680, 2030), dial=(1600, 0, 2040, 440), band=(1600, 450, 2040, 560), tag=(1600, 570, 2040, 790), plain=(1600, 800, 2040, 1250),
         **{f"env{k}": (690 + (k % 3) * 452, 1260 + (k // 3) * 262, 690 + (k % 3) * 452 + 446, 1260 + (k // 3) * 262 + 256) for k in range(9)})
def rect(n, pad=3): x0, y0, x1, y1 = P[n]; return (x0 + pad) / N, 1 - (y1 - pad) / N, (x1 - pad) / N, 1 - (y0 + pad) / N
# who slept here, on which night, and in whose hand
GUESTS = [("Farida", "ek raat", "nurse", "blue"), ("Arthur Vance", "one night only", "old", "black"), ("Kabir", "sirf ek minute", "quick", "blue"), ("Sofia Lindgren", "1 natt", "homemade", "black"), ("R. Sinha", "do raat", "clear", "blue"), ("Eleanor Marsh", "until the rain stops", "old", "blue"), ("Neha", "ek raat", "kid", "pencil"), ("Muskin", "", "kid", "red"), ("Naam?", "", "quick", "pencil")]


def chart():
    """one line for every minute. After 2:15 there is no other minute"""
    s = Sheet(900, 1250); r = np.random.default_rng(4); s.box(40, 40, 860, 1206, 2.); s.t(450, 100, "NIGHT WARD", "cin", 40, anchor="ms"); s.t(450, 138, "Labour Room 2   -   Bed No. 15", "fell", 25, anchor="ms"); s.l([(80, 158), (820, 158)], 1.2)
    X = (40, 190, 350, 520, 860); Y0 = 214; dy = 41
    for x, h in zip(X, ("TIME", "PULSE", "BREATH", "COUNT")): s.t(x + 18, Y0 - 13, h, "type", 22)
    for x in X[1:-1]: s.l([(x, 170), (x, Y0 + dy * 18)], 1.1)
    for j in range(19): s.l([(40, Y0 + j * dy), (860, Y0 + j * dy)], .9 if j else 1.8)
    rows = [("2:11", "118", "haan", ""), ("2:12", "96", "haan", ""), ("2:13", "61", "ruk ruk ke", ""), ("2:14", "28", "nahi", "Ek. Do. Teen.")] + [("2:15", "-", "nahi", "Ek. Do. Teen.")] * 14
    for j, (a, b, c, d) in enumerate(rows):
        k = max(0, j - 4) / 13; y = Y0 + dy * (j + 1) - 11; w = lambda q: r.normal(0, .8 + 3.2 * q); big = 27 + 9 * k * r.random(); ink = "blue" if j < 13 else "red" if j > 15 else "blue"
        for x, t in zip(X, (a, b, c if j < 11 else "nahi nahi" if j % 2 else "nahi", d if j < 12 else "Ek Do Teen Ek Do Teen" if j < 16 else "saans le. saans le.")): s.t(x + 16 + w(k), y + w(k), t, "nurse", big, ink, w(k) * .9, track=.4)
    y = Y0 + dy * 18 + 62; s.t(60, y - 26, "TRACE", "type", 18); pts = [(60, y + 18)]; x = 60                                       # four beats that get weaker, then the line
    for b in (1., .8, .5, .22):
        for a, c in ((26, 0), (34, -7), (42, 0), (52, 6), (60, -58), (70, 34), (77, 0), (96, 0), (108, -10), (122, 0)): pts.append((x + a, y + 18 + c * b))
        x += 128
    pts += [(x + 20, y + 18), (842, y + 18)]; s.l(pts, 2.4); s.t(70, y + 96, "Doctor ko bulaya: 2:15", "nurse", 24, "blue", .6); s.t(836, y + 96, "Sr. ______", "nurse", 24, "blue", .6, "rs"); return s


def birth_note():
    s = Sheet(680, 470); s.t(340, 214, "2:15 AM.", "nurse", 82, "blue", 1.6, "ms"); s.t(340, 318, "Tumhare janam ka waqt.", "nurse", 40, "blue", 1.2, "ms"); s.l([(150, 344), (330, 350), (526, 338)], 2., "blue"); return s


def lines(w, h, txt, font, size, y, dy, ink, seed):
    s = Sheet(w, h); r = np.random.default_rng(seed)
    for i, q in enumerate(txt.split("|")): s.t(58 + r.uniform(-5, 7), y + i * dy + r.uniform(-3, 3), q, font, size, ink, r.uniform(-.7, .9))
    return s


def envelope(k):
    w, h = 446, 256; s = Sheet(w, h); nme, how, f, ink = GUESTS[k]; f = f if f in HAND else "nurse"; r = np.random.default_rng(k); s.box(338, 24, 418, 96, 1.4, "pencil"); s.t(w * .44, 150, nme, f, (46 if len(nme) < 8 else 34) * (1.25 if f in ("quick", "kid") else 1), ink, r.uniform(-3, 3), "ms"); s.t(w * .44, 196, how, f, 22 * (1.25 if f in ("quick", "kid") else 1), ink, r.uniform(-2, 2), "ms"); s.t(20, 40, f"No. {215 if k in (7, 8) else (3, 41, 88, 17, 120, 9, 164)[k]}", "type", 17)
    if k == 8: s.l([(120, 160), (180, 120), (240, 164), (300, 122)], 3, "pencil")
    a = np.linspace(0, 2 * np.pi, 60)                                                        # the seal of the house, stamped twice as if to be sure
    for R_ in (34, 27): s.l(list(zip(376 + R_ * np.cos(a), 62 + R_ * np.sin(a))), 2.0, "red" if k % 2 else "stamp")
    s.t(376, 70, "PAID", "cin", 17, "red" if k % 2 else "stamp", -16, "ms"); return s


def notes():
    A = np.ones((N, N, 3), np.float32) * hexc("#cdbf9a"); H = np.zeros((N, N), np.float32); RO = np.full((N, N), .88, np.float32); g0 = T.n01(77, 60, 700, .7)
    jobs = dict(chart=(chart(), dict(age=.42, folds=(("y", 640),), ring=((690, 1080, 74),))), birth_note=(birth_note(), dict(age=.45, folds=(("x", 340), ("y", 236)))), truth_f=(lines(680, 770, "Owner kabhi plane mein|baitha hi nahi.|Koi owner tha hi nahi.|Ghar kabhi tha hi nahi.||2:15 pe jo paida hona tha,|wo kabhi hua hi nahi.", "nurse", 34, 130, 82, "blue", 3), dict(age=.6, folds=(("x", 340), ("y", 256), ("y", 512)))),
                truth_b=(lines(680, 770, "Bahaane bahut milenge.||Jab tak bacha ja sake,|bachte raho.||Phir se koshish kar.", "nurse", 36, 190, 82, "red", 5), dict(age=.6, folds=(("x", 340), ("y", 256), ("y", 512)))), plain=(None, dict(age=.4)), **{f"env{k}": (envelope(k), dict(age=.35 + .09 * (k % 5))) for k in range(9)})
    for n, (sh, kw) in jobs.items():
        x0, y0, x1, y1 = P[n]; w, h = x1 - x0, y1 - y0; c, hh, m = paper(w, h, 11 + (hash_(n) % 60), **kw); g = g0[:h, :w]
        if n.startswith("env"): k = int(n[3:]); c = c * hexc(("#ffffff", "#f0dcc0", "#dfe6ee", "#fff4e0", "#e8d6b8", "#f4e8ee", "#ffffff", "#ffeedc", "#dcdcd8")[k]); X, Y = np.meshgrid(np.arange(w), np.arange(h)); hh = hh + 5 * np.exp(-np.abs(np.minimum(np.minimum(X, w - X), np.minimum(Y, h - Y)) - 9.) / 2.2)
        if n == "chart": X, Y = np.meshgrid(np.arange(w), np.arange(h)); d = np.hypot((X - 610) / 1.0, (Y - 790) / 1.25); th = np.clip(1.25 - d / 58, 0, 1) * np.clip(T.n01(5, 40, 260, .8)[:h, :w] * 1.9 - .3, 0, 1); c = T.mix(c, hexc("#5a1a12"), (.55 * th)[..., None])        # a thumb that was not dry
        for ink in (sh.L if sh else ()): k = sh.ink(ink) * (np.clip(.80 + .5 * g, 0, 1) if ink != "black" else np.clip(.72 + .5 * g, 0, 1)) * (.62 if ink == "stamp" else 1); c = T.mix(c, hexc(INK[ink]) * (.85 + .3 * g[..., None]), (k * .94)[..., None]); hh = hh - .8 * k * (ink != "black")
        A[y0:y1, x0:x1] = c; H[y0:y1, x0:x1] = hh
    # the watch hangs upside down, for the one who wears it. It shows 2:15 only when it is read by somebody else
    x0, y0, x1, y1 = P["dial"]; w = 440; s = Sheet(w, w, 3); c = w / 2; an = lambda q, R_: (c + R_ * np.sin(q), c - R_ * np.cos(q))
    for k in range(60): a = k / 60 * 2 * np.pi; s.l([an(a, 206), an(a, 190 if k % 5 else 178)], 1.6 if k % 5 else 4.)
    for k in range(1, 13): x, y = an(k / 12 * 2 * np.pi, 146); s.t(x, y + 17, str(k), "playb", 46, anchor="ms")
    a = np.linspace(0, 2 * np.pi, 120); s.l([an(q, 210) for q in a], 2.2); s.l([an(q, 112) for q in a], .8); s.t(c, 160, "NIGHT WARD", "cin", 14, anchor="ms"); m = T.n01(9, 3, 40, 1.2)[:w, :w]; g = g0[:w, :w]; col = hexc("#e9e2cf") * (.92 + .10 * m[..., None]); col = T.mix(col, hexc("#a08a5e"), (np.clip(m * 1.8 - 1.1, 0, 1) * .6)[..., None]); k = s.ink("black"); A[y0:y1, x0:x1] = T.mix(col, hexc("#15120f"), (k * .95)[..., None]); RO[y0:y1, x0:x1] = .35; H[y0:y1, x0:x1] = 0
    # the band for the wrist of a new-born: only the time is on it
    x0, y0, x1, y1 = P["band"]; w, h = x1 - x0, y1 - y0; s = Sheet(w, h); s.t(26, 72, "Baby of", "type", 24); s.l([(140, 78), (268, 78)], 1.2); s.t(286, 74, "2:15 AM", "nurse", 32, "blue", 1); m = T.n01(8, 4, 90, 1.)[:h, :w]; col = hexc("#cfd6d4") * (.9 + .14 * m[..., None])
    for ink in s.L: col = T.mix(col, hexc(INK[ink]), (s.ink(ink) * .9)[..., None])
    A[y0:y1, x0:x1] = col; RO[y0:y1, x0:x1] = .42; H[y0:y1, x0:x1] = 2 * m
    # brass plate for a name; nobody engraved it
    x0, y0, x1, y1 = P["tag"]; w, h = x1 - x0, y1 - y0; b = nd.gaussian_filter1d(np.random.default_rng(2).random((h, w)).astype(np.float32), 22, axis=1); b = (b - b.mean()) / b.std(); m = T.n01(6, 4, 90, 1.)[:h, :w]; A[y0:y1, x0:x1] = hexc("#b48a4a") * (.72 + .3 * m[..., None]) * (1 + .03 * b[..., None]); H[y0:y1, x0:x1] = b * .5; RO[y0:y1, x0:x1] = .34 + .2 * m
    ME = np.zeros((N, N), np.float32); ME[y0:y1, x0:x1] = 1.; Q.save("notes", np.clip(A, 0, 1), H, RO, ME, 1.1)


def hash_(s):
    h = 7
    for c in s: h = (h * 31 + ord(c)) % 10007
    return h


def film5():
    """35 mm film for the hand: two cuts of five pictures, made from pictures of the game itself (cache/film5_*.jpg). Upper row: the bricked door twice, the cinema from a corner of its ceiling, his own back, and black. Lower row: the door open. 19 mm a picture, 4 mm of blank film at both ends"""
    C = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cache"); W, HH = 2048, 1408; h = HH // 2; k = W / 103.; r = np.random.default_rng(5); A = np.zeros((HH, W, 3), np.float32); lo, mi, hi = hexc("#0c0603"), hexc("#8a4f22"), hexc("#ffe6b4")
    pic = {q: np.asarray(Image.open(f"{C}/film5_{q}.jpg").convert("RGB"), np.float32) / 255 for q in ("brick", "above", "open", "back", "yard")}; o = pic["open"].copy(); y = np.asarray(Image.fromarray((pic["yard"] * 255).astype(np.uint8)).crop((330, 40, 630, 540)).resize((140, 322), Image.LANCZOS), np.float32) / 255; hole = o[130:452, 413:553].max(-1, keepdims=True) < .10; o[130:452, 413:553] = np.where(hole, np.clip(y * 1.5 + .05, 0, 1), o[130:452, 413:553]); pic["open"] = o
    pw, ph = 22.0 * k * .80, 22.0 * k * .0 + 21.95 * k; pw, ph = int(17.6 * k), int(23.4 * k)                                          # picture: 17.6 mm along the film, 23.4 mm across
    def toned(a, gain, dx):
        g = a @ np.array([.42, .45, .13], np.float32); g = np.clip(g * gain, 0, 1) ** .92; H0, W0 = g.shape; ch = H0; cw = int(ch * pw / ph) if False else int(min(W0, ch * 1.33)); x0 = int(np.clip((W0 - cw) / 2 + dx, 0, W0 - cw)); im = Image.fromarray((g[:, x0:x0 + cw] * 255).astype(np.uint8)).resize((ph, pw), Image.LANCZOS).rotate(90, expand=True); g = np.asarray(im, np.float32) / 255; g = g * (.93 + .14 * r.random(g.shape)); g = np.clip(nd.gaussian_filter(g, .7), 0, 1)[..., None]; return np.where(g < .5, lo + (mi - lo) * g * 2, mi + (hi - mi) * (g * 2 - 1))
    for row, seq in enumerate((("brick", "brick", "above", "back", None), ("open",) * 5)):
        y0 = row * h; A[y0:y0 + h] = hexc("#2a1508") * (.8 + .3 * T.n01(3 + row, 6, 200, 1.)[:h, :W, None] if W <= N else 1); im = Image.new("L", (W, h)); d = ImageDraw.Draw(im); ph_ = 4.75 * k
        for j in range(24):                                                                    # holes, four to a picture
            x = (j + .5) * ph_ - 1.2 * k
            for yy in (2.0 * k + .5 * k, h - 2.0 * k - 3.3 * k): d.rounded_rectangle([x, yy, x + 1.98 * k, yy + 2.8 * k], .5 * k, fill=255)
        hol = np.asarray(im.filter(__import__("PIL.ImageFilter", fromlist=["x"]).GaussianBlur(.8)), np.float32)[..., None] / 255; A[y0:y0 + h] = A[y0:y0 + h] * (1 - hol) + hexc("#e8d6ac") * hol
        for f, q in enumerate(seq):
            x = int((4 + 19 * f + .7) * k); y = y0 + (h - ph) // 2; p_ = np.tile(lo, (ph, pw, 1)) if q is None else toned(pic[q], 1.5 if q != "above" else 1.9, {"brick": 0, "open": 0, "above": 60, "back": 0}[q] + r.uniform(-3, 3)); A[y:y + ph, x:x + pw] = p_[:ph, :pw]
        for _ in range(26): x, l = r.integers(0, W - 200), r.integers(60, 700); yy = y0 + r.integers(0, h); a_ = r.uniform(.05, .28); xs = np.arange(x, min(W, x + l)); ys = np.clip((yy + np.sin(xs / 90. + x) * 3).astype(int), y0, y0 + h - 1); A[ys, xs] = A[ys, xs] * (1 - a_) + hi * a_
        for _ in range(170): x, yy, q_ = r.integers(4, W - 5), y0 + r.integers(4, h - 5), r.uniform(.6, 2.6); Y_, X_ = np.mgrid[-4:5, -4:5]; m = np.clip(q_ - np.hypot(X_, Y_), 0, 1)[..., None] * .8; A[yy - 4:yy + 5, x - 4:x + 5] = A[yy - 4:yy + 5, x - 4:x + 5] * (1 - m) + lo * m
    Q.save("film5", np.clip(A, 0, 1), np.zeros((HH, W), np.float32), .22, 0., 1.)


if __name__ == "__main__":
    for q in sys.argv[1:]: globals()[q]()
