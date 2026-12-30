"""python tools/art/tales.py OUTDIR [names]   small things of the last loops -> tales.glb (createThings(ctx, s, 'tales')). COLOR_0 = tint (sqrt) + baked occlusion.
glasses (Farida), clipboard, fob + fob_h + fob_min + fob_s (watch of the nurse), strip5 + strip_eye + strip_open (two cuts of film, five pictures each; the last one looks back), cyc_* (red cycle, five parts with their pivots),
doorkey, hat_0..2, teddy, env_0..8, env_heap, note215, truth (two sides), band (wrist of a new-born), framebit (piece of the golden frame)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, room as RM, human as H, relics as RL, story as ST, smalls as SM, textures14 as T14, playground as PG
from kit import *
from carousel import ao, weld2
A = lambda *a: np.array(a, float); Y = H._y; ORG = {}


def onnote(g, n, u, v, pad=3):
    x0, y0, x1, y1 = T14.rect(n, pad); g.UV = np.stack([x0 + (x1 - x0) * np.clip(np.ravel(u), 0, 1), y0 + (y1 - y0) * np.clip(np.ravel(v), 0, 1)], -1).astype(np.float32); g.M[:] = "notes"; return g


def up_(g, ax=2, s=1): t = g.V[g.F]; return g if np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, ax].sum() * s > 0 else g.flip()


def leaf(front, back, w, h, seed=0, curl=.010, tear=0., nx=26, ny=34, gap=.0003):
    """a sheet of paper with two different sides; lies in xy, top to +y"""
    r = np.random.default_rng(seed); u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny), indexing="ij"); f = lambda t, c: np.abs(t - c); z = curl * (.8 * f(u, .5) + .6 * f(v, .5) + .35 * np.sin(u * 5 + v * 3 + r.uniform(0, 6)) * .3 + .9 * (u * v) ** 3 + .6 * ((1 - u) * (1 - v)) ** 4); z -= z.min()
    x, y = (u - .5) * w, (v - .5) * h
    if tear: e = np.cumsum(r.normal(0, tear, nx)); y = y + np.where(v > .97, (e - e.mean())[:, None], 0); e = np.cumsum(r.normal(0, tear, ny)); x = x + np.where(u > .97, (e - e.mean())[None], 0)
    P = np.stack([x, y, z], -1); a = up_(onnote(Geo(P, grid_faces(nx, ny), np.zeros((nx, ny, 2)), "notes", 70), front, u, v)); b = up_(onnote(Geo(P - [0, 0, gap], grid_faces(nx, ny), np.zeros((nx, ny, 2)), "notes", 70), back, 1 - u, v), 2, -1); return merge([a, b])


# ------------------------------------------------------------------ her glasses
def glasses(lens=True):
    """horn-rimmed, a little cat-eyed, the left arm mended with thread. Front looks to -y, origin between the eyes on the bridge; arms go back to +y"""
    g = []; W, HH = .0268, .0212; cx = .0345; m = "leath_k"; n = 40; a = np.linspace(0, 2 * np.pi, n + 1)
    def rim(s):
        c, q = np.cos(a), np.sin(a); x = W * np.sign(c) * np.abs(c) ** .82; z = HH * np.sign(q) * np.abs(q) ** .86; lift = np.clip(x / W, 0, 1) * np.clip(z / HH, 0, 1); x = x + .0045 * lift; z = z + .0040 * lift - .0015; y = .0030 * (x / W) ** 2 + .0045 * np.clip(x / W, 0, 1); return np.stack([s * (cx + x), y, z], 1)
    for s in (-1, 1):
        p = rim(s); c = p[:-1].mean(0); o = p - c; o /= np.linalg.norm(o, axis=1)[:, None]; pr = [(-.0008, -.0022), (.0022, -.0026), (.0034, -.0008), (.0032, .0014), (.0012, .0022), (-.0010, .0018)]; pr = pr + pr[:1]; V = np.stack([p + o * d + A(0, 1, 0) * e for d, e in pr], 1); thick = .74 + .36 * np.clip(p[:, 2] / HH, 0, 1)[:, None]; V = p[:, None] + (V - p[:, None]) * thick[:, :, None]
        f = Geo(V, grid_faces(n + 1, 7), np.stack([np.repeat(a[:, None], 7, 1) / 6.3 * .16, np.repeat(np.linspace(0, .016, 7)[None], n + 1, 0)], -1) / .3, "acetate", 45); t = f.V[f.F]; f = f if ((np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])) * (t.mean(1) - np.repeat((V.mean(1))[:-1], 12, 0)[:len(t)])).sum() > 0 else f.flip(); g.append(f)
        if lens:
            k = 7; q = np.linspace(0, 1, k)[:, None, None]; P = c + (p[None] - c) * q; P[..., 1] -= .0022 * (1 - q[..., 0] ** 2); L_ = Geo(P, grid_faces(k, n + 1), np.zeros((k, n + 1, 2)), "lens_e", 179); g.append(up_(L_, 1, -1))
        # hinge and arm: along the temple, then down behind the ear
        h0 = A(s * (cx + W + .0055), .0050, .0135); ar = catmull([h0 + A(0, -.0012, 0), h0 + A(s * .0024, .010, -.0003), h0 + A(s * .0020, .055, -.0010), h0 + A(-s * .0010, .092, -.0020), h0 + A(-s * .0035, .114, -.0120), h0 + A(-s * .0050, .128, -.0290)], 6); hh = np.interp(np.linspace(0, 1, len(ar)), [0, .06, .5, .8, 1], [.0052, .0046, .0030, .0030, .0040]); f = np.linspace(0, 2 * np.pi, 11); d = np.gradient(ar, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; sd = A(s, 0, 0) - d * (d @ A(s, 0, 0))[:, None]; sd /= np.linalg.norm(sd, axis=1)[:, None]; upv = np.cross(d, sd); V = ar[:, None] + sd[:, None] * (.0014 * np.cos(f))[None, :, None] + upv[:, None] * (hh[:, None] * np.sin(f)[None])[..., None]; q = Geo(V, grid_faces(len(ar), 11), np.stack([np.repeat(np.linspace(0, .5, len(ar))[:, None], 11, 1), np.repeat(f[None] / 60, len(ar), 0)], -1), "acetate", 50); t = q.V[q.F]; q = q if (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * (t.mean(1) - ar[np.repeat(np.arange(len(ar) - 1), 20)[:len(t)]])).sum() > 0 else q.flip(); g.append(q)
        g += [rbox(.0044, .0052, .0082, .0008, "brass").mv(*(h0 + A(-s * .0008, .0018, 0))), lathe([[0, 0], [.0011, 0], [.0010, .0006], [0, .0008]], 10, "brass").rot("x", 90).mv(*(h0 + A(-s * .0022, -.0052, .0014))), lathe([[0, 0], [.0011, 0], [.0010, .0006], [0, .0008]], 10, "brass").rot("x", 90).mv(*(h0 + A(-s * .0022, -.0052, -.0018)))]
        g.append(tube(catmull([[s * .0092, .0012, .0002], [s * .0076, .0052, -.0030], [s * .0082, .0080, -.0082]], 5), [.0009] * 10 + [.0009], 6, "brass")); pad = lathe([[0, -.0045], [.0016, -.0036], [.0021, 0], [.0016, .0036], [0, .0045]], 10, "lens_e").sc(.55, 1, 1).rot("z", 28 * s).mv(s * .0080, .0088, -.0086); g.append(pad)
        if s < 0: t = np.linspace(0, 7 * 2 * np.pi, 90); b = h0 + A(s * .0024, .012, -.0004); g.append(tube(np.stack([b[0] + .0021 * np.cos(t), b[1] + np.linspace(-.003, .005, 90), b[2] + .0050 * np.sin(t)], 1), .00042, 4, "knit_red", caps=False))
    br = catmull([[-.0096, .0010, .0058], [-.0050, -.0010, .0084], [0, -.0016, .0090], [.0050, -.0010, .0084], [.0096, .0010, .0058]], 5); g.append(tube(br, .0023, 9, "acetate")); return merge(g)


# ------------------------------------------------------------------ what the nurse carries
def clipboard():
    """a board in the arm of the nurse: the chart on top, other charts below. Lies in xy, top to +y, origin in the middle"""
    w, h = .232, .330; g = [rbox(w, h, .0042, .0018, "hide_t", "x").mv(0, 0, .0021)]; z = .0046
    for k in range(3): g.append(leaf("plain", "plain", .205, .286, 20 + k, .003, nx=9, ny=12).rot("z", (1.6, -2.1, .8)[k]).mv((.004, -.003, .002)[k], -.012, z)); z += .0009
    g.append(leaf("chart", "plain", .206, .286, 4, .0055).mv(0, -.012, z))
    st = "steel_k"; g.append(rbox(.118, .036, .0022, .001, st, "x").mv(0, h / 2 - .026, .0076)); t = np.linspace(-.5, 1, 11) * np.pi; c = np.stack([0 * t, h / 2 - .012 + .0075 * np.cos(t), .0115 + .0068 * np.sin(t)], 1); V = np.stack([c + [x, 0, 0] for x in np.linspace(-.048, .048, 5)], 1); f = Geo(V, grid_faces(11, 5), V[..., [0, 1]] / .4, st, 60); g += [f, f.copy().flip()]
    g.append(tube([[-.058, h / 2 - .012, .0115], [.058, h / 2 - .012, .0115]], .0026, 9, "iron")); g.append(rbox(.112, .010, .0060, .002, st, "x").mv(0, h / 2 - .0465, .0085)); g += [lathe([[.0042, 0], [.0042, .0016], [.0028, .0024], [0, .0026]], 12, "brass").mv(x, h / 2 - .026, .0086) for x in (-.044, .044)]
    a = np.linspace(0, 2 * np.pi, 25); g.append(tube(np.stack([.010 * np.cos(a), h / 2 + .006 + .010 * np.sin(a), 0 * a + .004], 1), .0011, 6, "iron", closed=True, caps=False))
    # a pencil on a string, chewed
    g.append(tube(catmull([[.050, h / 2 - .020, .010], [.088, h / 2 - .052, .009], [.100, .05, .008], [.090, -.03, .009], [.0935, -.072, .0115]], 8), .0008, 5, "thread", caps=False)); p = lathe([[0, 0], [.0016, .006], [.0037, .0155], [.0037, .150], [.0040, .1505], [.0040, .158], [.0036, .159], [.0034, .166], [0, .1668]], 6, "smalls").rot("x", -90).rot("z", 177); c = p.V[p.F].mean(1); p.V[:, 2] += .0125; p.V[:, 0] += .092; p.V[:, 1] += .072; g.append(SM.sw(p, "pnt_y")); return merge(g)


def _hand(L, w, t=.0004, m="iron"): return Geo([[-w, 0, 0], [w, 0, 0], [w * .55, L * .72, 0], [0, L, 0], [-w * .55, L * .72, 0], [0, -L * .20, 0]], [[0, 1, 2], [0, 2, 4], [4, 2, 3], [0, 5, 1]], np.array([[0, 0], [1, 0], [1, 1], [.5, 1], [0, 1], [.5, 0]]) * .02, m, 40).mv(0, 0, t)


def fob():
    """the watch of a nurse. It is pinned to the dress and hangs with its twelve down, so that she can read it. Origin = the pin; looks to -y. Nodes fob, fob_h, fob_min, fob_s"""
    st = "chrome_c"; g = [rbox(.034, .0030, .0085, .0012, st, "x")]; g += [lathe([[0, -.0002], [.0022, 0], [.0018, .0008], [0, .0010]], 10, "brass").rot("x", 90).mv(x, -.0015, 0) for x in (-.013, 0, .013)]; g.append(tube(catmull([[-.016, .0016, 0], [-.004, .0058, .0004], [.010, .0052, .0004], [.0165, .0022, 0]], 5), .0005, 5, st))
    a = np.linspace(0, 2 * np.pi, 15); lk = lambda y, z, r=.0032, f=0: tube(np.stack([r * np.cos(a) * (1 - f), y + r * np.cos(a) * f, z + r * 1.3 * np.sin(a)], 1), .00065, 6, st, closed=True, caps=False)
    for s in (-1, 1): g += [q for k in range(4) for q in (lk(-.0002, -.0062 - .0062 * k, f=k % 2).mv(s * .0085 * (1 - k / 4.4), 0, 0),)]
    R = .0148; cz = -.0275 - R; body = lathe([[0, -.0052], [R * .82, -.0048], [R * .96, -.0030], [R, 0], [R * .985, .0022], [R * .91, .0034], [R * .86, .0030]], 48, st); g.append(body.rot("x", 90).mv(0, 0, cz)); g.append(lathe([[.0020, 0], [.0026, .0014], [.0026, .0044], [.0018, .0052], [0, .0054]], 14, st).mv(0, 0, cz + R - .0004)); g.append(tube(np.stack([.0036 * np.cos(a), 0 * a, cz + R + .0078 + .0036 * np.sin(a)], 1), .0008, 7, st, closed=True, caps=False))
    n = 40; t = np.linspace(0, 2 * np.pi, n + 1); q = np.linspace(0, 1, 3); r_ = R * .875; P = np.stack([q[:, None] * r_ * np.cos(t), 0 * q[:, None] * t - .0024, cz + q[:, None] * r_ * np.sin(t)], -1); d = Geo(P, grid_faces(3, n + 1), np.zeros((3, n + 1, 2)), "notes", 60); d = up_(onnote(d, "dial", .5 - .476 * q[:, None] * np.cos(t), .5 - .476 * q[:, None] * np.sin(t), 0), 1, -1); g.append(d)             # upside down: twelve is at the bottom
    gl = np.linspace(0, 1, 6); P = np.stack([gl[:, None] * r_ * 1.01 * np.cos(t), -.0031 - .0013 * (1 - gl[:, None] ** 2) * np.ones(n + 1), cz + gl[:, None] * r_ * 1.01 * np.sin(t)], -1); g.append(up_(Geo(P, grid_faces(6, n + 1), np.zeros((6, n + 1, 2)), "lens_e", 179), 1, -1)); out = dict(fob=merge(g))
    for nme, L_, w, k, m in (("fob_h", .0066, .00052, 0, "iron"), ("fob_min", .0100, .00040, 1, "iron"), ("fob_s", .0108, .00016, 2, "pnt")):   # pointing down (= twelve); the game turns them round y
        h = _hand(L_, w, 0, "iron" if m == "iron" else "smalls"); h = SM.sw(h, "pnt_r") if m == "pnt" else h; h = up_(h.rot("x", -90), 1, -1) if False else h; V = h.V.copy(); h.V = np.stack([V[:, 0], 0 * V[:, 0] - .00016 * k, -V[:, 1]], 1); h = up_(h, 1, -1); out[nme] = h; ORG[nme] = A(0, -.0026, cz)
    c = lathe([[0, 0], [.0007, 0], [.0006, .0004], [0, .0005]], 10, "brass").rot("x", 90); out["fob_min"] = merge([out["fob_min"], c.mv(0, -.0005, 0)]); return out


# ------------------------------------------------------------------ film
def strip5():
    """two cuts of film, five pictures each: strip5 (the bricked door, the cinema from above, his own back, and one that is black = strip_eye) and strip_open (the same door, open). Lies in xy, long along x"""
    p = .019; L = 5 * p + .008; w = .035; t = np.linspace(0, 1, 46); x = (t - .5) * L; out = {}
    for row, n in enumerate(("strip5", "strip_open")):
        z = .0060 * (2 * t - 1) ** 2 * (1 - .5 * row) + .0012 * np.sin(t * 6 + 2 * row); ys = np.linspace(-w / 2, w / 2, 7); P = np.stack([np.stack([x, 0 * x + y, z], 1) for y in ys], 1); P[0, :, 0] += .0014 * np.sin(np.arange(7) * 1.4 + row); P[-1, :, 0] += .0012 * np.cos(np.arange(7) * 1.7 + row); v = (ys / w + .5); f = Geo(P, grid_faces(46, 7), np.stack([(P[..., 0] + L / 2) / L, np.repeat((1 - (row + 1 - v) / 2)[None], 46, 0)], -1), "film5", 60); out[n] = up_(f)
        if row == 0: x0 = -L / 2 + .004 + 4 * p + .0007; xs = np.linspace(x0, x0 + .0176, 9); yq = np.linspace(-.0117, .0117, 7); zs = np.interp(xs, x, z); q = up_(Geo(np.stack([np.stack([xs, 0 * xs + y, zs + .00012], 1) for y in yq], 1), grid_faces(9, 7), np.stack(np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 1, 7), indexing="ij"), -1), "filmeye", 60)); eye = merge([q, up_(q.copy().mv(0, 0, -.00024), 2, -1)])
    out["strip_eye"] = eye; return out


def cycle():
    d = ST.cycle(ribbon=True); out = {}
    for k, g in d.items(): o = A(*ST.CYC.get(k, (0, 0, 0))); g.V = g.V - o; ORG[k] = o; out[k] = g
    return out


def hats(): return {f"hat_{k}": ST.party_hat(seed=k) for k in range(3)}


# ------------------------------------------------------------------ envelopes, notes
def envelope(k):
    w, h = .180, .1034; r = np.random.default_rng(k); th = .0030; nx, ny = 13, 9; u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny), indexing="ij"); b = np.clip(np.minimum(np.minimum(u, 1 - u) * 6, np.minimum(v, 1 - v) * 5), 0, 1) ** .6; bow = .0022 * np.sin(u * 3.1 + k) * v; X, Y_ = (u - .5) * w, (v - .5) * h; f = up_(onnote(Geo(np.stack([X, Y_, bow + th * b], -1), grid_faces(nx, ny), np.zeros((nx, ny, 2)), "notes", 60), f"env{k}", u, v)); bk = up_(onnote(Geo(np.stack([X, Y_, bow - .0002 * b], -1), grid_faces(nx, ny), np.zeros((nx, ny, 2)), "notes", 60), "plain", u, v), 2, -1)
    c = onnote(Geo([[-w / 2 + .004, h / 2 - .003, 0], [0, -.012, 0], [w / 2 - .004, h / 2 - .003, 0]], [[0, 1, 2]], np.zeros((3, 2)), "notes", 60), "plain", [0, .5, 1], [.9, .3, .9]); c = up_(c, 2, -1); c.V[:, 2] = -.0010; ed = [tube([[-w / 2 + .004, h / 2 - .003, -.0010], [0, -.012, -.0014], [w / 2 - .004, h / 2 - .003, -.0010]], .0005, 4, "paper")]; return merge([f, bk, c] + ed)


def envs():
    d = {f"env_{k}": envelope(k) for k in range(9)}; r = np.random.default_rng(6); g = []; z = 0.
    for i in range(34): e = envelope((i * 5 + 3) % 9 if i < 33 else 0) if i % 3 == 0 or i > 24 else None; k = r.integers(0, 9); g.append((e if e is not None else envelope(int(k))).rot("z", r.normal(0, 9) + (90 if i % 11 == 5 else 0)).mv(r.normal(0, .010), r.normal(0, .008), z)); z += .0030
    t = tube(catmull([[-.0905, .006, 0], [-.0925, .006, z * .5], [-.0905, .006, z + .001], [0, .007, z + .0032], [.0905, .006, z + .001], [.0925, .006, z * .5], [.0905, .006, 0]], 6), .0011, 5, "knit_red", caps=False); g.append(t); g.append(ST.bow(.055, .0045, "silk_red", 2).rot("x", -90).mv(0, .006, z + .004)); d["env_heap"] = merge(g); return d


def note215(): return leaf("birth_note", "plain", .150, .104, 5, .012, .0009)
def truth(): return leaf("truth_f", "truth_b", .176, .200, 8, .016, .0008)


def band():
    """the band of a new-born, still closed: so small that two fingers fill it"""
    a = np.linspace(0, 2 * np.pi, 49); R = .0190; V = np.stack([np.stack([R * np.cos(a), R * .82 * np.sin(a), 0 * a + z], 1) for z in (-.0052, 0, .0052)], 1); u = np.repeat((((a / (2 * np.pi)) * 1.0) % 1.00001)[:, None], 3, 1); f = onnote(Geo(V, grid_faces(49, 3), np.zeros((49, 3, 2)), "notes", 60), "band", u, np.repeat(A(0, .5, 1)[None], 49, 0)); t = f.V[f.F]; f = f if (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * t.mean(1)).sum() > 0 else f.flip(); i = f.copy().flip(); i.V = i.V * [.985, .985, 1]; c = lathe([[0, 0], [.0042, 0], [.0044, .0012], [.0030, .0024], [0, .0026]], 14, "enamel_w").rot("x", -90).mv(0, R * .82, 0); return merge([f, i, c])


def framebit():
    """a piece of the golden frame, 27 cm: moulding with beads, both ends torn out of their joint"""
    r = np.random.default_rng(9); L = .27; pr = A((-.030, .000), (-.030, .020), (-.025, .031), (-.018, .024), (-.013, .034), (-.002, .047), (.007, .039), (.0115, .024), (.0165, .023), (.021, .033), (.027, .026), (.030, .012), (.030, .000)); n = 60; ys = np.linspace(-L / 2, L / 2, n); V = np.stack([np.repeat(pr[None, :, 0], n, 0), np.repeat(ys[:, None], len(pr), 1), np.repeat(pr[None, :, 1], n, 0)], -1); jag = lambda s: np.cumsum(r.normal(0, .0032, len(pr))) * .7 + r.normal(0, .002, len(pr)); V[0, :, 1] += jag(0) + .006; V[-1, :, 1] += jag(1) - .006; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]; g = [up_(Geo(V, grid_faces(n, len(pr)), np.stack([np.repeat(l[None] / .24 + .02, n, 0), np.repeat(ys[:, None] / .24, len(pr), 1)], -1), "carve_gold", 32))]
    g.append(up_(quad([-.030, -L / 2 + .004, 0], [.030, -L / 2 + .004, 0], [.030, L / 2 - .004, 0], [-.030, L / 2 - .004, 0], "oak_h", 1, 1), 2, -1)); g += [SM.ball(.0044, 0, 12, "brass").mv(.0140, y, .0255) for y in np.arange(-L / 2 + .014, L / 2 - .012, .0092)]
    for s in (-1, 1):
        e = Geo(np.r_[[[0, 0, .012]], np.c_[pr[:, 0], 0 * pr[:, 0], pr[:, 1]]], [[0, i + 1, i + 2] for i in range(len(pr) - 1)] + [[0, len(pr), 1]], np.r_[[[0, 0]], pr] / .35, "oak_h", 20); e = up_(e, 1, s); g.append(e.mv(0, s * (L / 2 - .010), 0))
        for _ in range(46): x = r.uniform(-.026, .026); zt = np.interp(x, pr[:, 0], pr[:, 1]); z = r.uniform(.002, max(zt - .003, .003)); ln = r.uniform(.006, .042) * r.uniform(.5, 1); w = r.uniform(.0012, .0030); q = A((-w, 0, -w * .7), (w, 0, -w * .7), (w, 0, w * .7), (-w, 0, w * .7), (r.uniform(-.002, .002), ln, r.uniform(-.002, .002))); k = Geo(q, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], np.stack([q[:, 0] + x, q[:, 1]], 1) / .35, "oak_h", 20); t = k.V[k.F]; k = k if (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * (t.mean(1) - q.mean(0))).sum() > 0 else k.flip(); k = k if s > 0 else k.rot("z", 180); g.append(k.mv(x, s * (L / 2 - .012), z))
    g += [tube([[-.012, L / 2 - .02, .008], [-.010, L / 2 + .024, .010], [-.004, L / 2 + .032, .013]], [.0013, .0012, .0004], 6, "iron"), tube([[.010, -L / 2 + .02, .010], [.008, -L / 2 - .020, .010]], [.0013, .0005], 6, "iron")]; return merge(g)


L_ = dict(glasses=glasses, clipboard=clipboard, fob=fob, strip5=strip5, cycle=cycle, doorkey=ST.door_key, hats=hats, teddy=lambda: PG.teddy("knit"), envs=envs, note215=note215, truth=truth, band=band, framebit=framebit)


def build(names, out, meta="tales"):
    E = {}
    for n in names: g = L_[n](); E.update(g if isinstance(g, dict) else {n: g})
    W, PR = [], []
    for n, g in E.items():
        g.crease = np.broadcast_to(g.crease, (len(g.F),)); g.L = np.zeros((len(g.V), 2), np.float32); lo, hi = g.V.min(0), g.V.max(0); print(f"{n:12s} {g.tris:6d} tris {(hi - lo).round(4)} {','.join(dict.fromkeys(g.M.tolist()))}", flush=True)
        for m in dict.fromkeys(g.M.tolist()): q = g.copy(); q.crease = np.broadcast_to(q.crease, (len(q.F),)); q.keep(g.M == m); W.append((n, m, weld2(q, np.ones((len(q.V), 3)), None)))
    off = {n: A(3. * i, 0, 3.) for i, n in enumerate(E)}; j = off["cyc_frame"] if "cyc_frame" in off else None
    for n in E: off[n] = j + ORG[n] if n.startswith("cyc_") else off["fob"] + ORG[n] if n.startswith("fob_") else off[n]                                                   # parts of one thing darken each other
    if "strip5" in E: off["strip_eye"] = off["strip5"]
    P = np.concatenate([w["P"] + off[n] + w["N"] * 1e-4 for n, _, w in W]); k = np.cumsum([0] + [len(w["P"]) for *_, w in W]); clear = [i for i, (n, m, w) in enumerate(W) if m == "lens_e"]; F = np.concatenate([w["F"] + a for i, ((*_, w), a) in enumerate(zip(W, k)) if i not in clear]); O = np.clip(ao(P, F, 48), 0, 1) ** .9
    for (n, m, w), a in zip(W, k): PR.append(dict(node=n, mat=m, origin=Y(ORG.get(n, A(0, 0, 0))[None])[0].tolist(), attr=dict(POSITION=Y(w["P"]), NORMAL=Y(w["N"]), TEXCOORD_0=np.stack([w["UV"][:, 0], 1 - w["UV"][:, 1]], -1), COLOR_0=(np.c_[np.sqrt(np.clip(w["C"], 0, 1)), O[a:a + len(w["P"])]] * 255 + .5).astype(np.uint8)), idx=w["F"]))
    RM.write_glb(out, PR, dict(name=meta, baked=1)); print("total", sum(len(p["idx"]) for p in PR))


if __name__ == "__main__": os.makedirs(sys.argv[1], exist_ok=True); build(sys.argv[2:] or list(L_), sys.argv[1] + "/tales.glb")
