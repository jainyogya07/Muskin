"""python bedroom.py bedroom_a|bedroom_b OUTDIR [--quick|--mid]   Muskin's room G2: x -7.33..-3.17, y 0..4.4, z 0..3.4. a = clean, lamp lit. b = wallpaper comes off, a nursery under it."""
import sys, os
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from scipy import ndimage as nd
from kit import *
from room import *
import props as P, props_bedroom as B, house as H
from windows import bed_window

TILE.update(quilt=1.4, sheet=.8, plaster=2.2, bedprops=1.0, bedwin=1.0)
X0, X1, L, Z = -7.33, -3.17, 4.4, 3.4


def fbm(shape, lo, hi, seed, ridge=False):
    r = np.random.default_rng(seed); o = np.zeros(shape); s = hi; a = 1.0
    while s >= lo: n = nd.gaussian_filter(r.normal(size=shape), s, mode="nearest"); n /= n.std() + 1e-9; o += a * (1 - np.abs(n) if ridge else n); a *= .55; s /= 2
    return o / max(1e-9, np.abs(o).max())


def quilt(made, l=2.05, hw=.90, top=.655, seed=3):
    """patchwork quilt as a hanging cloth. made: laid flat, turned back at the pillows. slept: pushed to the foot and one side"""
    nu, nv = 96, 90; hang = .34; s = np.linspace(-(hw + hang), hw + hang, nu); t = np.linspace(0, 1, nv); S, T = np.meshgrid(s, t, indexing="ij"); a = np.abs(S)
    f = fbm((nu, nv), 2, 9, seed); rg = fbm((nu, nv), 1.5, 7, seed + 1, True); over = np.clip(a - hw, 0, None); k = over / hang; sg = np.sign(S)
    y0, y1 = -1.06, .30 if made else -.12; y = y0 + (y1 - y0) * T; amp = .010 if made else .034
    z = top + amp * (f + .9 * rg) * (1 - .6 * k) + .012 * np.exp(-((a - hw * .55) / .22) ** 2) - over * .985
    wave = .030 * np.sin(T * 21 + 2.4 * f + sg) + .020 * np.sin(T * 47 + 3 * f); x = np.where(a < hw, S, sg * (hw + .030 + (k ** .7) * (.030 + wave)))
    if not made:                                                                     # rolled heaps near the free edge, one side dragged down
        r = np.exp(-((T - .86) / .11) ** 2) * (.085 + .05 * np.sin(S * 5 + 1.3)) + np.exp(-((T - .62) / .10) ** 2) * (.045 + .035 * np.sin(S * 7.3)); z += r * (1 - k); y += .16 * np.sin(S * 2.1 + .6) * T ** 2 - .05 * f * T; x += .05 * T * (1 - k)
    foot = np.clip((.10 - T) / .10, 0, 1); z -= foot ** 1.6 * .30 * (1 - k); y = y + foot * .015
    e = np.clip((T - .94) / .06, 0, 1); z -= e ** 2 * .022
    V = nd.gaussian_filter(np.stack([x, y, z], -1), (1.1, .7, 0)); d = np.linalg.norm(np.diff(V[:, nv // 2], axis=0), axis=-1); uu = np.r_[0, np.cumsum(d)]
    g = Geo(V, grid_faces(nu, nv), np.stack([np.repeat(uu[:, None], nv, 1) / 1.4, (y - y0) / 1.4], -1), "quilt", 80); gs = [g]
    if made:                                                                         # sheet turned back over the quilt
        i = np.arange(nu); q = np.linspace(0, 1, 9); W = V[i, -1][:, None] + 0; o = np.zeros((nu, 9, 3)); o[..., 0] = W[..., 0]; o[..., 1] = V[:, -1, 1][:, None] + .015 * np.sin(q * np.pi) - .30 * np.clip(q - .25, 0, 1); o[..., 2] = W[..., 2] + .020 * np.sin(np.minimum(q * 2, 1) * np.pi / 2) - .005 + .007 * fbm((nu, 9), 1, 4, 9) + .006
        row = np.clip((o[..., 1] - y0) / (y1 - y0) * (nv - 1), 0, nv - 1).astype(int); o[..., 2] = np.maximum(o[..., 2] * 0 + V[np.arange(nu)[:, None], row, 2] + .016 + .006 * fbm((nu, 9), 1, 4, 9), 0); o[:, 0, 2] -= .02
        o[..., 0] += np.sign(o[..., 0]) * .012 * (np.abs(o[..., 0]) > hw); gs.append(Geo(o, grid_faces(nu, 9), np.stack([np.repeat(uu[:, None], 9, 1), np.repeat(q[None] * .4, nu, 0)], -1) / .8, "sheet", 80).flip())
    return merge(gs)


def pillow(w=.70, d=.46, h=.19, dent=0.0, seed=0):
    n, m = 34, 26; u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, m), indexing="ij"); e = (1 - np.abs(u) ** 3.2) * (1 - np.abs(v) ** 3.2); body = np.clip(e, 0, 1) ** .55; pinch = 1 - .07 * (np.abs(u) ** 6 * (1 - v ** 2) + 0) ; q = 1 - .07 * np.abs(v) ** 6 * (1 - u ** 2)
    f = fbm((n, m), 1, 5, seed, True) * .010; gs = []
    for s in (1, -1):
        z = s * h / 2 * body * (1 + (.0 if s < 0 else 0)) + (f * body if s > 0 else 0); z = z - (dent * np.exp(-((u - .05) / .42) ** 2 - ((v + .1) / .48) ** 2) if s > 0 else 0)
        g = Geo(np.stack([u * w / 2 * q, v * d / 2 * pinch, z + h / 2], -1), grid_faces(n, m), np.stack([u * w / 2, v * d / 2], -1) / .8 + [.3 * seed, .1], "sheet", 80); gs.append(g if s > 0 else g.flip())
    return merge(gs)


def bedding(made, seed=0):
    """mattress in its sheet, two pillows"""
    n, m = 60, 76; hw, l = .84, 1.03; u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, m), indexing="ij"); r = fbm((n, m), 1.2, 6, 5 + seed, True); a = .004 if made else .016
    sq = lambda q: np.sign(q) * np.minimum(np.abs(q) * 1.16, 1); k = np.maximum(np.clip(np.abs(u) * 1.16 - 1, 0, 1), np.clip(np.abs(v) * 1.16 - 1, 0, 1)) / .16; z = .62 - k ** 1.4 * .27 + a * r * (1 - k)
    if not made: z -= .030 * np.exp(-((u + .38) / .34) ** 2 - ((v - .25) / .75) ** 2)
    g = Geo(np.stack([sq(u) * hw, sq(v) * l, z], -1), grid_faces(n, m), np.stack([u * hw, v * l], -1) / .8, "sheet", 60)
    p = [pillow(dent=.0 if made else .055, seed=1).rot("x", 14).rot("z", 3).mv(-.40, .76, .615), pillow(seed=2).rot("x", 16).rot("z", -4).mv(.41, .78, .615)] if made else [pillow(dent=.06, seed=1).rot("x", 5).rot("z", -9).mv(-.40, .74, .610), pillow(seed=2).rot("x", 20).rot("z", 12).mv(.43, .80, .615)]
    return merge([g] + p)


def label(g, ax, reg, sgn=1, px=400.0, turn=False):
    """faces of g that look along +ax get a picture from the bedprops sheet. reg = x0,y0,x1,y1 of a 400 px preview"""
    i = "xyz".index(ax); a, b = [k for k in range(3) if k != i]; e = g.V[g.F]; n = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; m = n[:, i] * sgn > .8; f = g.F[m]; V = g.V[f].reshape(-1, 3); lo, hi = V.min(0), V.max(0); u, v = (V[:, a] - lo[a]) / (hi[a] - lo[a]), (V[:, b] - lo[b]) / (hi[b] - lo[b])
    if turn: u, v = v, 1 - u
    x0, y0, x1, y1 = np.array(reg) / px; t = Geo(V, np.arange(len(V)).reshape(-1, 3), np.stack([x0 + (x1 - x0) * u, 1 - (y1 - (y1 - y0) * v)], -1), "bedprops"); r = g.copy(); r.keep(~m); return merge([r, t])


def sheet3(V, uv, mat, th, up, crease=70):
    """cloth with a back side: V (nu,nv,3), up = direction the front looks to at the middle"""
    a, b = V.shape[:2]; n = np.cross(np.gradient(V, axis=0), np.gradient(V, axis=1)); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9; g = Geo(V, grid_faces(a, b), uv, mat, crease); f = g.V[g.F]; fn = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); s = np.sign((n.reshape(-1, 3)[g.F[:, 0]] * fn).sum(1).sum()); w = up if up is not None else 1
    if up is not None and (n.reshape(-1, 3) @ np.array(up, float)).mean() < 0: n = -n; s = -s
    if s < 0: g.flip()
    return merge([g, Geo(V - n * th, grid_faces(a, b), uv, mat, crease) if s < 0 else Geo(V - n * th, grid_faces(a, b), uv, mat, crease).flip()])


def jacket():
    """wet jacket thrown over the back of the chair (chair frame, back at y=.20, top at z=.98)"""
    nu, nv = 44, 56; f = fbm((nu, nv), 1.5, 8, 21); rg = fbm((nu, nv), 1.5, 6, 22, True); U, T = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv), indexing="ij"); s = T * .98 - .30; r = .035       # s < 0 front side, s > 0 back side, over the rail
    a = np.clip((s + r * 1.57) / (r * 3.14), 0, 1) * np.pi; y = .20 - r * np.cos(a); z = .985 + r * np.sin(a) - np.clip(-s - r * 1.57, 0, None) - np.clip(s - r * 1.57, 0, None); out = np.where(a < np.pi / 2, -1, 1); hw = .235 + .035 * np.abs(s) + .012 * np.sin(T * 9 + U * 3); sh = -.055 * np.abs(U) ** 2.5 * np.exp(-(s / .18) ** 2)
    d = (.016 * f + .020 * rg + .014 * np.sin(U * 13 + 3 * f) * np.clip(np.abs(s) * 3, 0, 1)); V = np.stack([U * hw, y + out * d * (np.abs(s) > .04), z + sh + .006 * rg], -1); gs = [sheet3(V, np.stack([U * hw, s], -1), "jacket_wet", .006, (0, 0, 1))]
    for sg, l in ((-1, .56), (1, .60)):
        q = catmull([[sg * .215, .20, .985], [sg * .270, .215, .90], [sg * .285, .245, .72], [sg * .270, .255, .55], [sg * .280, .25, .985 - l]], 7); k = np.linspace(0, 1, len(q)); gs.append(tube(q, .062 - .018 * k + .005 * np.sin(k * 26), 14, "jacket_wet"))
    return merge(gs)


def slippers():
    gs = []
    for x, y, a, sx in ((-.075, 0, 6, 1), (.085, .035, -11, -1)):
        t = np.linspace(0, 2 * np.pi, 33); ox = np.cos(t) * (.043 + .006 * np.sin(t)); oy = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .8 * .133; top = np.stack([ox, oy, np.full(33, .018)], -1); bot = np.stack([ox * .94, oy * .97, np.zeros(33)], -1)
        sd = Geo(np.stack([bot, top], 1), grid_faces(33, 2), np.stack([np.repeat(t[:, None] * .05, 2, 1), np.repeat([[0, .02]], 33, 0)], -1) / .7, "leather", 40); f = sd.V[sd.F]; sd = sd if (np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])[:, :2] * f.mean(1)[:, :2]).sum() > 0 else sd.flip(); g = [sd, Geo(np.r_[[[0, 0, .015]], top], np.stack([np.zeros(32, int), np.arange(1, 33), np.arange(2, 34)], -1), np.r_[[[0, 0]], top[:, :2]] / .7, "linen")]
        a_, b_ = np.meshgrid(np.linspace(0, np.pi, 15), np.linspace(0, 1, 9), indexing="ij"); yy = -.010 + .140 * b_ ** .85; r = np.sqrt(np.clip(1 - (yy / .142) ** 2, 0, 1)); hgt = .056 * np.sqrt(np.clip(1 - ((b_ - .05) / 1.0) ** 2, 0, 1)) + .004; g.append(sheet3(np.stack([np.cos(a_) * (.050 * r + .002), yy, .014 + np.sin(a_) * hgt], -1), np.stack([a_ * .05, yy], -1) / .7, "leather", .003, (0, 0, 1)))
        gs.append(merge(g).rot("z", a).mv(x, y, 0))
    return merge(gs)


def frame(sh=0.0):
    """old oak bed: turned posts, carved head board, panelled foot board. front (foot) looks to -y"""
    l, w = 2.25 - sh, 1.83; y1, y0 = l / 2 - .055, -l / 2 + .055; gs = []; d = np.load(os.environ["TEXDIR"] + "/bed_crest_h.npz"); hx = w / 2 - .045
    def post(x, y, h):
        p = [[.030, 0], [.036, .03], [.046, .05], [.046, .07], [.034, .10], [.045, .16], [.045, .52], [.036, .56], [.030, .60], [.041, .66], [.046, .74], [.040, h - .30], [.030, h - .18], [.034, h - .15], [.034, h - .13], [.020, h - .11], [.026, h - .085], [.044, h - .05], [.040, h - .015], [.020, h - .002], [0, h]]; return lathe([q for q in p if q[1] <= h], 14, "oak_dark").mv(x, y, 0)
    gs += [post(x, y1, 1.56) for x in (-hx, hx)] + [post(x, y0, .98) for x in (-hx, hx)]
    def board(h0, h1, y, n):
        W_ = 2 * hx - .06; lay = [(.06 + i * (W_ - .06) / n, .06, (i + 1) * (W_ - .06) / n, h1 - h0 - .06) for i in range(n)]; g = P.leaf_panels(W_, h1 - h0, .034, lay); b = g.copy(); b.V[:, 0] = W_ - b.V[:, 0]; b.V[:, 2] *= -1; e = rbox(W_, .03, .05, .008, "oak_dark", "x").mv(W_ / 2, h1 - h0, 0); return merge([g, b, e]).rot("x", 90).mv(-W_ / 2, y, h0)
    gs += [board(.30, .84, y1, 3), board(.30, .78, y0, 3)]; W_, H_ = 2 * hx - .05, .555; ny, nx = d["H"].shape
    cr = relief(W_, H_, d["H"].astype(np.float32)[::-1] if False else d["H"].astype(np.float32), .020, 130, 42, "bedprops", mask=d["M"].astype(np.float32)); cr.UV = np.stack([cr.V[:, 0] / W_ + .5, (cr.V[:, 1] / H_ + .5) * .3125], -1); b = cr.copy(); b.V[:, 2] = -.012; gs += [cr.rot("x", 90).mv(0, y1 - .012, .855 + H_ / 2), b.flip().rot("x", 90).mv(0, y1 + .0, .855 + H_ / 2)]
    for s in (-1, 1): gs.append(rbox(.034, l - .16, .17, .006, "oak_dark", "y").mv(s * (hx - .005), 0, .37))
    return fine(merge(gs), .20)


def curls(R, wl, spots, seed):
    """strips of wallpaper that hang off the wall: paper outside, pale back inside"""
    rn = np.random.default_rng(seed); gs = []
    for x, y1, w, l in spots:
        n, m = 26, 7; t = np.linspace(0, 1, n); rr = .035 + .03 * rn.random(); turns = 1.1 + rn.random() * 1.2; th = np.clip((t - .25) / .75, 0, 1) ** 1.5 * turns * np.pi; ds = l / (n - 1); py = [0.0]; pz = [.004]
        for q in th[1:]: py.append(py[-1] - ds * np.cos(q)); pz.append(pz[-1] + ds * np.sin(q) * (.8 if q < np.pi else 1) + .0012)
        py, pz = np.array(py), np.maximum(np.array(pz), .003); u = np.linspace(-.5, .5, m); jag = nd.gaussian_filter1d(rn.normal(0, 1, (n, 2)), 1.2, axis=0) * .05; wd = w * (1 - .45 * t ** 2)
        A = np.stack([x + wd[:, None] * u + (jag[:, :1] * (u < 0) + jag[:, 1:] * (u > 0)) * w * np.abs(u) * 2 + .03 * t[:, None] ** 2 * (rn.random() - .5), y1 + np.repeat(py[:, None], m, 1), np.repeat(pz[:, None], m, 1) + .012 * (u ** 2) * t[:, None]], -1); uv = np.stack([A[..., 0], np.repeat((y1 - t * l)[:, None], m, 1)], -1) / 1.95
        g = Geo(A, grid_faces(n, m), uv, "damask_cream", 80); gs += [g.flip() if False else g, Geo(A - [0, 0, .0008], grid_faces(n, m), uv, "paper", 80).flip()]
    return wl(merge(gs))


def bedroom(state):
    b = state == "b"; R = Room("bedroom_" + state, 2048); rn = np.random.default_rng(17); paper = "damask_cream+wall_nursery" if b else "damask_cream"; wh = .92
    N, E = Wall([X0, L, 0], [1, 0, 0], [0, -1, 0]), Wall([X1, L, 0], [0, -1, 0], [-1, 0, 0]); S, W = Wall([X1, 0, 0], [-1, 0, 0], [0, 1, 0]), Wall([X0, 0, 0], [0, 1, 0], [1, 0, 0]); D = X1 - X0
    door = (1.15, 2.15, 0, 2.2); win = (1.47, 2.93, .55, 2.85); pan = (3.2, 3.95, 0, 2.0); k = .155; top = Z - .30
    H.field(R, N, 0, D, wh, top, [], paper); H.field(R, E, 1, L, wh, top, [door], paper, off=.4); H.field(R, S, 2, D, wh, top, [win], paper, off=.9); H.field(R, W, 3, L, wh, top, [pan], paper, off=.2)
    H.field(R, W, 3, L, wh, 2.0, [(0, pan[0] + .002, 0, 9), (pan[1] - .002, L, 0, 9)], paper, "panel_w", off=.2)
    R.vert(W(quad([pan[0] - .03, 0, -.012], [pan[1] + .03, 0, -.012], [pan[1] + .03, 2.03, -.012], [pan[0] - .03, 2.03, -.012], "oak_dark", 1, 3)), "panel_w")                                        # rebate of the hidden door
    w = lambda Wl, c, a, e, node="static", h=wh: H.wainscot(R, Wl, c, a, e, node, h=h, seed=c * 5, ends=(False, False))
    w(N, 0, 0, D); w(E, 1, 0, door[0] - k); w(E, 1, door[1] + k, L); w(S, 2, 0, win[0] - k); w(S, 2, win[1] + k, D); w(W, 3, 0, pan[0]); w(W, 3, pan[0] + .002, pan[1] - .002, "panel_w"); w(W, 3, pan[1], L)
    g = quad([win[0] - k, .235, .03], [win[1] + k, .235, .03], [win[1] + k, .42, .03], [win[0] - k, .42, .03], "oak_dark"); g.UV = g.V[:, [1, 0]] / 1.2; R.lmap(S(merge([g, sweep(SKIRT + [.026, 0], [[win[0] - k, 0, 0], [win[1] + k, 0, 0]], "oak_dark", up=(0, 1, 0))]).chart(2, lambda V: V[:, :2])))
    # plaster cornice, picture rail, ceiling with a rose
    for Wl, ln in ((N, D), (E, L), (S, D), (W, L)):
        n = max(3, int(ln / .4)); R.vert(Wl(quad([0, top - .03, -.003], [ln, top - .03, -.003], [ln, Z, -.003], [0, Z, -.003], "plaster", 4, 1))); R.vert(Wl(sweep(CORNICE * .62, [[q, Z, 0] for q in np.linspace(0, ln, n + 1)], "plaster", up=(0, 1, 0)))); R.vert(Wl(sweep(RAIL * .8, [[q, top - .02, 0] for q in np.linspace(0, ln, n + 1)], "oak_dark", up=(0, 1, 0))))
    c = quad([X1, 0, Z], [X0, 0, Z], [X0, L, Z], [X1, L, Z], "plaster", 4, 4, off=(.35, .62)); R.lmap(c.chart(5, lambda V: V[:, :2]))
    cx, cy = -5.25, 2.2; ro = [lathe([[.36, 0], [.34, .014], [.30, .020], [.27, .012], [.22, .016], [.19, .030], [.15, .034], [.11, .022], [.07, .050], [.03, .066], [0, .068]], 48, "plaster").rot("x", 180).mv(cx, cy, Z)]
    for i in range(12): ro.append(relief(.115, .115, P.H("cart_h"), .018, 10, 10, "plaster", mask=P.H("cart_m")).rot("x", 180).mv(cx + .245 * np.cos(i * np.pi / 6), cy + .245 * np.sin(i * np.pi / 6), Z - .013))
    R.vert(merge(ro))
    # floor, door passage
    R.lmap(quad([X0, 0, 0], [X1, 0, 0], [X1, L, 0], [X0, L, 0], "oak_floor", 5, 5).chart(4, lambda V: V[:, :2]))
    f = quad([X1, 2.25, 0], [-1.90, 2.25, 0], [-1.90, 3.25, 0], [X1, 3.25, 0], "oak_floor", 2, 2); R.lmap(f.chart(6, lambda V: V[:, :2])); R.vert(E(P.casing(*door[:2], 2.2))); 
    pq = [quad([-1.90, 2.25, 0], [X1, 2.25, 0], [X1, 2.25, 2.2], [-1.90, 2.25, 2.2], "oak_dark", 8, 9), quad([X1, 3.25, 0], [-1.90, 3.25, 0], [-1.90, 3.25, 2.2], [X1, 3.25, 2.2], "oak_dark", 8, 9), quad([X1, 2.25, 2.2], [X1, 3.25, 2.2], [-1.90, 3.25, 2.2], [-1.90, 2.25, 2.2], "oak_dark", 6, 8)]     # lining of the passage: 1.27 m of wall
    for g, want in zip(pq, ([0, 1, 0], [0, -1, 0], [0, 0, -1])): t = g.V[g.F]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]).sum(0); R.vert(g if n @ np.array(want) > 0 else g.flip())
    wh = Wall([-1.9, 0, 0], [0, 1, 0], [1, 0, 0]); dl = P.door_leaf(.994, 2.19, P.two_panel(1.0, 2.2), handle="right", off=(.9, .1)); dl.keep(dl.V[dl.F][:, :, 2].mean(1) < .010); R.vert(wh(fine(dl, .22).mv(2.253, .006, -.0315)), "door_in", wh(Geo([[2.253, .006, -.030]], [[0, 0, 0]], [[0, 0]])).V[0])
    # window
    bw = bed_window(); O = [2.2, .55, 0]
    for n in ("frame", "sill", "rod", "tieback"): R.vert(S(bw[n].copy().mv(*O)), "window")
    R.vert(S(bw["glass"].copy().mv(*O)), "win_glass"); R.vert(S(bw["curtain_l"].copy().mv(*O)), "curtain_l"); R.vert(S(bw["curtain_r"].copy().mv(*O)), "curtain_r")
    # bed: frame from the props sheet, cloth from here. Loop 2 bed is 6 cm shorter
    sh = .06 if b else 0.0; bx, by = -7.24 + 1.135 - sh / 2, 1.785; R.vert(frame(sh).rot("z", 90).mv(bx, by, 0), "bed")
    sq = 1 - sh / 2.1
    for v, (made, sfx) in enumerate(((True, ""), (False, "_slept"))):
        if b and made: continue
        for n, g in (("bedding", bedding(made)), ("quilt", quilt(made))): R.vert(g.sc(1, sq, 1).rot("z", 90).mv(bx, by, 0), n + sfx); R.alt[n + sfx] = 0 if b else v
    # bedsides, lamp, small things
    s1, s2 = (X0 + .24, 2.985), (X0 + .24, .42); p = B.bedside(); B.put(R, B.Parts({n: fine(g, .16) for n, g in p.items() if n not in ("candle_stub", "matchbox")}, p.origin), *s1, 0, 90); mb = p["matchbox"]; R.vert(label(label(mb.mat("oak_dark").mat("paper"), "z", (334, 72, 397, 112)), "y", (334, 112, 397, 128), -1).rot("z", 90 + 25).mv(s1[0] + .03, s1[1] - .02, 0), "matchbox"); R.vert(p["candle_stub"].rot("z", 90).mv(*s1, 0), "candle_stub")
    B.put(R, B.Parts({"bedside2": merge([fine(g, .16) for n, g in B.bedside().items() if n not in ("candle_stub", "matchbox")])}), *s2, 0, 90)
    lx, ly = s1[0] - .03, s1[1] + .06; B.put(R, B.lamp(), lx, ly, .625, 20)
    dx, dy = -3.835, .315; d = B.dresser(); B.put(R, B.Parts({n: fine(g) for n, g in d.items()}, d.origin), dx, dy, 0, 180, merge_into="dresser"); W_ = [q for q in R.V.pop("mirror_glass", [])] if "mirror_glass" in R.V else []
    if W_: R.vert(merge(W_), "mirror_glass")
    bi = B.biscuits(); pk = label(label(bi["packet"], "z", (231, 72, 331, 112)), "y", (231, 112, 331, 135), -1); px, py, pz = s1[0] + .10, s1[1] - .13, .625
    R.vert(pk.rot("z", 62).mv(px, py, pz), "packet", [px, py, pz])
    for n, (ox, oy, a) in dict(biscuit=(.02, .10, 20), biscuit_bitten=(.09, .13, -30)).items(): o = bi.origin[n]; R.vert(label(bi[n], "z", (336, 148, 384, 187)).mv(-o[0], -o[1], 0).rot("z", a).mv(px + ox, py + oy, pz), n, [px + ox, py + oy, pz])
    gw = B.glass_water(); B.put(R, gw, s1[0] + .02, s1[1] - .02, .625, 0, merge_into="glass_water")
    en = B.envelopes(); io = p.meta["in_drawer"]; R.vert(merge(list(en.values())).rot("z", 90).mv(s1[0] + .02, s1[1], io[2]), "envelopes", [s1[0], s1[1], io[2]])
    ch = B.chair(); ch['jacket'] = jacket(); B.put(R, B.Parts({n: fine(g, .16) if n == 'chair' else g for n, g in ch.items()}), -5.75, 3.98, 0, 9)
    B.put(R, B.bag(), -4.95, 4.10, 0, -14); R.vert(slippers().rot('z', 80).mv(-6.35, 3.05, 0), 'slippers'); 
    n, m = 25, 37; u, v = np.meshgrid(np.linspace(-.62, .62, n), np.linspace(-.93, .93, m), indexing="ij"); z = .008 + .003 * fbm((n, m), 2, 8, 4) + .02 * np.exp(-((u - .55) / .07) ** 2 - ((v + .84) / .10) ** 2); z[[0, -1]] = .001; z[:, [0, -1]] = .001
    R.lmap(Geo(np.stack([u, v, z], -1), grid_faces(n, m), np.stack([u / 1.24 + .5, v / 1.86 + .5], -1), "rug", 70).rot("z", 4).mv(-4.35, 2.05, 0).chart(7, lambda V: V[:, :2]))
    ic = B.intercom(); pl = label(ic["intercom"], "z", (0, 70, 125, 270)); ic["intercom"] = pl; B.hang(R, N, ic, 3.13, 1.55); ck = B.clock(); ck.pop('clock_glass'); ck['hand_h'].rot('z', -67.5); ck['hand_m'].rot('z', -90); B.hang(R, N, ck, 2.35, 2.02)
    if b:
        gs = [curls(R, Wl, sp, i) for i, (Wl, sp) in enumerate(((N, [(.52, 2.9, .16, .9), (1.07, 2.6, .13, .6), (1.62, 3.0, .2, 1.1), (3.7, 2.7, .15, .7)]), (E, [(.55, 2.9, .2, 1.0), (2.9, 2.6, .14, .7), (3.6, 3.0, .17, 1.1)]), (W, [(.5, 2.9, .18, .8), (1.6, 3.0, .15, .9), (2.5, 2.8, .2, 1.0)]), (S, [(.6, 2.95, .16, .9), (3.7, 2.8, .17, .8)])))]; R.vert(merge(gs), "curls")
        fl = []
        for i in range(22): x, y = (rn.uniform(X0 + .3, X1 - .2), rn.choice([rn.uniform(3.9, 4.3), rn.uniform(.1, .5)])) if i % 2 else (rn.choice([rn.uniform(X1 - .45, X1 - .1), rn.uniform(X0 + .1, X0 + .3)]), rn.uniform(.2, 4.2)); q = curls(R, lambda g: g, [(0, 0, rn.uniform(.03, .09), rn.uniform(.08, .22))], 50 + i); fl.append(q.rot("x", 0).rot("z", rn.uniform(0, 360)).mv(x, y, .004))
        R.vert(merge(fl), "curls")
    # light
    lz = .625 + .36; R.light("point", [lx, ly, lz + .02], 24, 0, r=.035)                           # inside the shade: cones up and down; six more just outside: cloth that lets light through
    for i in range(6): a = i * np.pi / 3 + .3; R.light("point", [max(lx + .20 * np.cos(a), X0 + .05), ly + .20 * np.sin(a), lz], 2.3, 0, r=.07, extra=1)
    R.light("area", [-5.37, -1.5, 2.6], 420, 1, dir=[0, 1, -.42], size=(1.8, 2.0)); R.light("area", [-1.1, 2.75, 1.5], 13, 2, dir=[-1, 0, -.10], size=(1.4, 2.0)); R.light("point", [-5.0, 2.1, 2.2], 8.0, 3, r=.5)
    R.block.append(quad([-1.8, 2.0, -.2], [-1.8, 3.5, -.2], [-1.8, 3.5, 2.6], [-1.8, 2.0, 2.6], "black"))
    bxs = lambda x0, y0, x1, y1, z1=3.4, **q: dict(b=[x0, y0, x1, y1], z=[0, z1], **q)
    col = [bxs(X0 - .4, L, X1 + .4, L + .3), bxs(X0 - .4, -.3, X1 + .4, 0), bxs(X0 - .3, -.3, X0, pan[0]), bxs(X0 - .3, *[pan[0]], X0, pan[1], id="panel_w"), bxs(X0 - .3, pan[1], X0, L + .3), bxs(X1, -.3, -1.9, 2.25), bxs(X1, 3.25, -1.9, L + .3),
           bxs(-7.33, .86, -4.97 - sh, 2.71, .70, id="bed"), bxs(X0, 2.74, X0 + .46, 3.23, .64, id="bedside"), bxs(X0, .17, X0 + .46, .67, .64), bxs(-4.41, 0, -3.26, .60, 1.4, id="dresser"), bxs(-6.0, 3.72, -5.5, 4.22, .95, id="chair"), dict(c=[-4.95, 4.10, .16], z=[0, .45])]
    R.meta.update(box=[X0, 0, 0, X1, L, Z], col=col, floor=[dict(b=[X0, 0, X1, L], z=0, m="wood"), dict(b=[X1, 2.25, -1.9, 3.25], z=0, m="wood"), dict(b=[-4.98, 1.12, -3.72, 2.98], z=.012, m="carpet")], lamp=[lx, ly, lz], clock=[X0 + 2.35, L, 2.02],
                  pt=dict(door=[-3.6, 2.75, 0, 270], bed_side=[-5.6, 3.05, 0, 200], lie=[-6.86, 1.60, .86, 90], sit=[-6.0, 2.62, 1.12, 20], window=[-5.37, .75, 0, 180], intercom=[-4.2, 3.95, 0, 0], panel=[-6.75, 3.6, 0, 270], drawer=[s1[0], s1[1], .6, 270], bag=[-4.95, 4.1, .3, 0], win=[-5.37, 0, 1.6, 180], packet=[px, py, pz, 0]))
    return R


if __name__ == "__main__": H.main(lambda n: bedroom(n[-1]))
