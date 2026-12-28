"""python tools/art/paint.py [quick]   20 old oil paintings of people who never were -> atlas paint_{a,n,r}.png (4 x 5 cells of 512 x 640) and src/data/paint.json (eyes).
Cells 0..12 the family, 13 14 15 Muskin at 10, 30 and 70, 16 an empty chair, 17 the neighbour of the big frame, 18 old woman, 19 the frame with nobody in it."""
import sys, os, json, numpy as np
from scipy import ndimage as nd
sys.path.insert(0, "/tmp/claude-0/s/544605272764/scratchpad/work/F1"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("THREADS", "4")
import rend as R, human as H
from PIL import Image
CW, CH = 512, 640; Q = "quick" in sys.argv; ONLY = [int(x) for a in sys.argv if a.startswith("only=") for x in a[5:].split(",")]; OUT = TEX = "/tmp/claude-0/s/544605272764/scratchpad/tex"
# gender age seed tone cloth-colour collar expression
WHO = [(1, 52, 11, .45, "suit", {}), (0, 46, 12, .35, "dress", {"smile": .15}), (1, 34, 13, .55, "suit", {"frown": .3}), (0, 24, 14, .4, "dress", {}), (1, 68, 15, .5, "suit", {"browDown": .4}), (0, 31, 16, .5, "dress", {"cry": .25}), (1, 27, 17, .4, "suit", {"smile": .35}),
       (0, 12, 18, .45, "dress", {}), (1, 9, 19, .5, "suit", {"wide": .3}), (0, 58, 20, .5, "dress", {"frown": .4}), (1, 41, 21, .6, "suit", {}), (0, 38, 22, .42, "dress", {"smile": .4}), (1, 80, 23, .45, "suit", {"sneer": .3}),
       (1, 10, 215, .5, "suit", {"smile": .2}), (1, 30, 215, .5, "suit", {}), (1, 70, 215, .5, "suit", {"browDown": .2}), None, (1, 47, 31, .5, "suit", {"smile": .75, "wide": .4}), (0, 79, 32, .45, "dress", {"smile": .3}), None]

if ONLY: OUT = "/tmp/claude-0/s/544605272764/scratchpad/work/lead/part%d" % ONLY[0]; os.makedirs(OUT, exist_ok=True)


def noise(h, w, s, seed): x = nd.gaussian_filter(np.random.default_rng(seed).normal(size=(h, w)), s, mode="wrap"); return x / x.std()


def hair(hd, gender, age, seed):
    """scalp pushed out into a combed mass"""
    u, w = H.face_uw(hd.B)[:2]; line = H.hairline(np.abs(u), "short", age, gender); k = np.clip((w - line) / 14, 0, 1) * (hd.G[0] >= 0); f = hd.sub((k[np.where(hd.Q < 0, hd.Q[:, :1], hd.Q)] > .02).all(1)); u, w = H.face_uw(f.B)[:2]; k = np.clip((w - H.hairline(np.abs(u), "short", age, gender)) / 22, 0, 1)
    s = np.sin(np.arctan2(f.V[:, 0], f.V[:, 2] - f.V[:, 2].mean() + .2) * 95 + f.V[:, 1] * 40 + seed); t = (.012 if gender else .024) * k ** .6 * (1 + .10 * s); f.V = f.V + f.N * t[:, None]
    if not gender: b = np.exp(-((f.V[:, 1] - f.V[:, 1].min()) / .05) ** 2); f.V += f.N * (b * .03 * k)[:, None]
    f.G[:] = 0; f.gnames = ["hairmass"]; f.weld = np.arange(len(f.V)); return f


def clothes(h, kind, seed):
    """body with a painted-on front: lapels, shirt, tie or collar with a brooch. Returns mesh and its colour map"""
    t = H.subdivide(H.part(h, "torso").pick("body"), 1); n = h.J["neck"]; s = h.info["scale"]; t.V = t.V + t.N * (.016 if kind == "suit" else .010) * s; back = t.V[:, 1] < n[1] - .03 * s; t.UV = np.stack([.5 + t.V[:, 0] / (.7 * s), (t.V[:, 2] - n[2]) / (.7 * s) + .85], 1); t.UV[back, 0] = np.where(t.V[back, 0] > 0, .97, .03); t.gnames = ["cloth"] + t.gnames[1:]; t.G[:] = 0
    M = 1024; y, x = np.mgrid[:M, :M]; X = (x / M - .5) * .7; D = ((y / M) - .15) * .7; w = .004 * noise(M, M, 30, seed); ax = np.abs(X + w); e = lambda d, k=.0012: np.clip(.5 - d / k, 0, 1); q = 1 + .10 * noise(M, M, 2, seed + 1) + .10 * noise(M, M, 24, seed + 2); c = np.ones((M, M, 3)) * np.array([(.030, .027, .031), (.040, .030, .022), (.022, .030, .033)][seed % 3] if kind == "suit" else [(.075, .020, .022), (.022, .034, .055), (.034, .040, .024), (.045, .030, .050)][seed % 4])
    def put(m, col): c[:] = c * (1 - m[..., None]) + np.array(col) * m[..., None]
    if kind == "suit":
        v = .105 * (1 - D / .235); put(e(ax - v) * (D > -.09), (.46, .42, .33)); c *= (1 - .5 * np.exp(-((ax - v) / .006) ** 2) * (ax > v - .002) * (D < .24))[..., None]
        lap = np.exp(-((ax - v - .030 - .028 * np.exp(-((D - .06) / .035) ** 2)) / .0022) ** 2) * (D < .23) * (D > -.02); c *= (1 - .7 * lap)[..., None]; col = e(np.abs(D - .008 - ax * .55) - .016) * e(ax - .085) * (ax > .008); put(col, (.60, .56, .46)); c *= (1 - .45 * np.exp(-((D - .028 - ax * .55) / .003) ** 2) * (ax < .085))[..., None]
        put(e(ax - (.011 + .045 * np.clip(D - .02, 0, 1) - .0 * D)) * (D > .012) * (D < .235), [(.13, .016, .013), (.02, .03, .07), (.05, .045, .02)][seed % 3]); put(e(ax - .017 + .2 * np.abs(D - .022)) * (np.abs(D - .022) < .019), [(.16, .02, .016), (.025, .036, .08), (.06, .052, .024)][seed % 3])
        for k in (.25, .33): put(e(np.hypot(X, D - k) - .008), (.10, .08, .05))
    else:
        lace = .012 * np.abs(np.sin(np.arctan2(X, D + .10) * 22)); r = np.hypot(X, D + .055); put(e(r - .150 - lace), (.44, .40, .31)); c *= (1 - .35 * np.exp(-((r - .118) / .003) ** 2))[..., None]; c *= (1 - .3 * (r < .15) * (np.sin(np.arctan2(X, D + .10) * 44) > .6))[..., None]; put(e(np.hypot(X, (D - .055) * .8) - .013), (.40, .27, .09)); put(e(np.hypot(X, (D - .055) * .8) - .008), (.20, .03, .03))
        c *= (1 - .25 * (np.sin(X * 260) > .3) * (D > .14))[..., None]
    c = np.clip(c * q[..., None], 0, 1) ** (1 / 2.2); return t, (c, np.ones((8, 8, 3)) * [.5, .5, 1], np.ones((8, 8, 3)) * [1, .82, 0])


def kuwahara(a, r):
    best = None; out = np.zeros_like(a); l = a.mean(-1); o = r // 2 + 1
    for sy in (-o, o):
        for sx in (-o, o):
            m = nd.uniform_filter(l, r + 1, origin=(0, 0)); v = nd.uniform_filter(l * l, r + 1) - m * m; v = nd.shift(v, (sy, sx), order=0, mode="nearest"); c = np.stack([nd.shift(nd.uniform_filter(a[..., i], r + 1), (sy, sx), order=0, mode="nearest") for i in range(3)], -1)
            k = np.maximum(v, 1e-5) ** -3.0; out += c * k[..., None]; best = k if best is None else best + k
    return out / best[..., None]


def cracks(h, w, seed, cell=17):
    r = np.random.default_rng(seed); p = r.random((int(h * w / cell**2), 2)) * [h, w]; from scipy.spatial import cKDTree
    y, x = np.mgrid[:h, :w]; q = np.stack([y + 5 * noise(h, w, 9, seed + 1), x + 5 * noise(h, w, 9, seed + 2)], -1); d, _ = cKDTree(p).query(q.reshape(-1, 2), 2); d = (d[:, 1] - d[:, 0]).reshape(h, w); return np.exp(-(d / .55) ** 2) * np.clip(noise(h, w, 40, seed + 3) * .5 + .55, 0, 1)


def main():
    R.start(.02); T = H.teeth_maps(512); A = np.zeros((CH * 5, CW * 4, 3), np.float32); N = np.zeros_like(A); O = np.zeros_like(A); S2 = np.zeros((CH * 5 // 2, CW * 2, 3), np.float32); eyes = []; R.PL.update(cloth=((.018, .017, .020), .8), shirt=((.42, .38, .30), .8), tie=((.12, .015, .012), .6), hairmass=((.018, .012, .008), .45), wall=((.045, .038, .026), .9), chair=((.10, .045, .02), .4))
    for i, p in enumerate(WHO):
        if ONLY and i not in ONLY: eyes.append(None); continue
        R.clear(); R._mat.clear(); bg = [((.050, .042, .028), .9), ((.030, .042, .036), .9), ((.060, .034, .024), .9)][i % 3]; R.PL["wall"] = bg
        if p:
            g, age, seed, tone, cl, ex = p; h = H.Human(gender=g, age=age, seed=seed, weight=.45 + .1 * (seed % 3)); hd = H.own_uv(H.part(h, "head")); maps = H.skin(hd, 512 if Q else 1024, tone=tone, scalp="short" if age < 74 or not g else None, extra=dict(pale=.25, circles=.5)); R.PL["hairmass"] = ((.018, .012, .008) if age < 48 else (.16, .15, .14) if age > 62 else (.06, .05, .045), .5)
            hd = H.subdivide(hd, 1); hd.V = H.posed(hd, None, ex); me = [(hd.V, hd.F)]; mp = dict(skin=maps, eye=H.eye_maps(512, age=age), teeth=T); fo = R.add(hd.drop("lashes"), mp, tag=f"p{i}"); fo.name = "face"
            if not (g and age > 74): hr = hair(hd.pick("body"), g, age, seed); R.add(hr); me.append((hr.V, hr.F))
            ct, cm = clothes(h, cl, seed); R.add(ct, dict(cloth=cm), tag=f"c{i}"); me.append((ct.V, ct.F)); e = (h.J["eyeL"] + h.J["eyeR"]) / 2; s = h.info["scale"]
        else:
            e = np.array([0, .1, 1.6]); s = 1.
            import kit, props
        rn = np.random.default_rng(i + 5); a = np.radians(rn.choice([-1, 1]) * rn.uniform(8, 24)); t = e + np.array([0, 0, -.085 * s]); R.portrait_light(e + [0, 0, -.02], 1.15, .92, side=1 if a > 0 else -1); fov = 21; cam = t + np.array([np.sin(a), np.cos(a), .03]) * 1.62 * s
        b = t - np.array([np.sin(a), np.cos(a), 0]) * .8; w = H.Mesh(np.array([[-3, 0, -3], [3, 0, -3], [3, 0, 3], [-3, 0, 3.]]) @ np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]) + b, [[0, 1, 2, 3]], np.zeros((4, 2)), np.ones((4, 56)) / 56, gnames=("wall",)); R.add(w)
        im = R.shot(tuple(cam), tuple(t), fov, (CW, CH), 12 if Q else 40, .15); c = np.asarray(im, np.float32) / 255
        def px(P):                                                           # projection of a point into the cell, 0..1
            f = (t - cam) / np.linalg.norm(t - cam); rt = np.cross(f, [0, 0, 1]); rt /= np.linalg.norm(rt); up = np.cross(rt, f); d = P - cam; k = np.tan(np.radians(fov) / 2); z = d @ f; return [.5 + (d @ rt) / z / (2 * k) * (CH / CW), .5 - (d @ up) / z / (2 * k)]
        if p: f_ = (cam - e) / np.linalg.norm(cam - e); eyes.append([[round(float(q), 4) for q in px(h.J[k] + f_ * .011 * s)] for k in ("eyeR", "eyeL")] + [round(.0125 * s / (2 * np.tan(np.radians(fov) / 2) * 1.55 * s), 4)])
        else: eyes.append(None)
        def strokes(c, k_):
            c = np.clip(kuwahara(c, k_), 0, 1); h_, w_ = c.shape[:2]; f = h_ / CH; br = noise(h_, w_, (1.0, 3.2), i * 3 + 1) * .5 + noise(h_, w_, (3.0, 1.0), i * 3 + 2) * .5; y, x = np.mgrid[:h_, :w_]; v = ((x / w_ - .5) ** 2 * 1.2 + (y / h_ - .46) ** 2) * 2.2; c = c * (1 - .72 * np.clip(v, 0, 1))[..., None]; c = c * (1 + .045 * br[..., None]); c = c ** 1.03 * [1.04, .95, .77]
            return c, br
        c, br = strokes(c, 4); k = cracks(CH, CW, i * 7 + 3); mud = np.clip(noise(CH, CW, 50, i + 90) * .5 + .3, 0, 1)[..., None] * .18; age_ = (1 - mud) * (1 - .55 * k[..., None]); c = c * age_; hh = br * .35 - k * 2.2 + nd.gaussian_filter(c.mean(-1), 1) * 3; gy, gx = np.gradient(hh); n = np.stack([-gx, gy, np.ones_like(gx) * 1.6], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); mask = np.zeros((CH, CW))
        if p:
            from PIL import ImageDraw
            mi = Image.new("L", (CW, CH)); dw = ImageDraw.Draw(mi)
            for V_, F_ in me:
                f = (t - cam) / np.linalg.norm(t - cam); rt = np.cross(f, [0, 0, 1]); rt /= np.linalg.norm(rt); up = np.cross(rt, f); d = V_ - cam; kk = np.tan(np.radians(fov) / 2); z = d @ f; P2 = np.stack([(.5 + (d @ rt) / z / (2 * kk) * (CH / CW)) * CW, (.5 - (d @ up) / z / (2 * kk)) * CH], 1)
                for tr in P2[F_].reshape(-1, 6): dw.polygon(tr.tolist(), fill=255)
            mask = nd.gaussian_filter(np.asarray(mi, np.float32) / 255, 3)
            # the same picture screaming, half size
            for o_ in [o for o in R.bpy.data.objects if o.type == "MESH" and o.name.startswith("face")]: R.bpy.data.objects.remove(o_)
            hd.V = H.posed(hd, None, {"scream": 1.0, "jawOpen": .55, "browUp": .8, "wide": .8}); fo = R.add(hd.drop("lashes"), mp, tag=f"p{i}"); im2 = R.shot(tuple(cam), tuple(t), fov, (CW // 2, CH // 2), 12 if Q else 40, .15); c2, _ = strokes(np.asarray(im2, np.float32) / 255, 3); c2 = c2 * age_[::2, ::2]
        else: c2 = c[::2, ::2]
        S2[i // 4 * CH // 2:(i // 4 + 1) * CH // 2, i % 4 * CW // 2:(i % 4 + 1) * CW // 2] = c2
        cy, cx = i // 4 * CH, i % 4 * CW; A[cy:cy + CH, cx:cx + CW] = c; N[cy:cy + CH, cx:cx + CW] = n * .5 + .5; O[cy:cy + CH, cx:cx + CW] = np.stack([1 - .5 * k, np.clip(.34 + .07 * br + .3 * k + .8 * mud[..., 0], .12, .95), mask], -1); print(i, p and p[:3], eyes[-1], flush=True)
    for a, q in ((A, "_a"), (N, "_n"), (O, "_r"), (S2, "2_a")): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(f"{OUT}/paint{q}.png")
    json.dump(eyes, open(OUT + "/eyes.json", "w"), default=float); im = Image.new("RGB", (2048, 1600)); [im.paste(Image.open(f"{OUT}/paint{q}_a.png").resize((1024, 1600)), (k * 1024, 0)) for k, q in enumerate(("", "2"))]; im.save("/tmp/claude-0/s/544605272764/scratchpad/work/lead/paint.jpg", quality=88)



def combine():
    """python tools/art/paint.py combine 0 1   puts the parts together"""
    W = "/tmp/claude-0/s/544605272764/scratchpad/work/lead"; ps = [f"{W}/part{x}" for x in sys.argv[2:]]; eyes = [None] * 20
    for p in ps: eyes = [b or a for a, b in zip(eyes, json.load(open(p + "/eyes.json")))]
    for q in ("_a", "_n", "_r", "2_a"): Image.fromarray(np.max([np.asarray(Image.open(f"{p}/paint{q}.png")) for p in ps], 0)).save(f"{TEX}/paint{q}.png")
    json.dump(dict(cols=4, rows=5, eyes=eyes), open("/home/user/Muskin/src/data/paint.json", "w"))


combine() if "combine" in sys.argv else main()
