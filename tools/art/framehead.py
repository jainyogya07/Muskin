"""python tools/art/framehead.py OUTDIR [tex]   Frame-head: body, stitched coat, gilded frame with 13 living faces -> framehead.glb (skinned) + hook.glb parts in weapons.py
Faces are one draw call: vertex attributes _JAW _BLK _SML (offsets x20) and _FID (face/16, eye flag) are blended in the shader by per-face uniforms."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human as H, props as P, room as RM
from kit import *
from scipy.spatial import cKDTree
from scipy import ndimage as nd
from PIL import Image
TEX = "/tmp/claude-0/s/544605272764/scratchpad/tex"; EB = len(H.BONES); rnd = np.random.default_rng
X = ["frame"] + [f"coat{i:02d}" for i in range(14)] + ["hook"]; XI = {n: EB + i for i, n in enumerate(X)}; NB = EB + len(X); BI = {**H.BI, **XI}
CELL = 4


def cell(uv, c, pad=.004): u = np.clip(uv, 0, 1) * (1 - 2 * pad) + pad; cx, r = c % CELL, c // CELL; return np.stack([(cx + u[:, 0]) / CELL, 1 - (r + 1 - u[:, 1]) / CELL], 1)


def wide(W): return np.c_[W, np.zeros((len(W), NB - W.shape[1]))]


def one(n, k): W = np.zeros((n, NB)); W[:, BI[k]] = 1; return W


def geo_prims(g, wf, node="body"):
    """kit geometry with weights from positions -> prims for write_glb"""
    w = RM.weld(g); W = H.max4(wf(w["P"])); o = np.argsort(-W, 1, "stable")[:, :4]; q = np.take_along_axis(W, o, 1); q /= q.sum(1, keepdims=True); q8 = np.floor(q * 255 + .5).astype(int); q8[:, 0] += 255 - q8.sum(1); o = np.where(q8 > 0, o, 0); out = []; names = sorted(set(g.M)); mi = np.array([names.index(m) for m in g.M])
    for i, m in enumerate(names):
        u, inv = np.unique(w["F"][mi == i], return_inverse=True); out.append(dict(node=node, mat=m, attr=dict(POSITION=H._y(w["P"][u]), NORMAL=H._y(w["N"][u]), TEXCOORD_0=np.stack([w["UV"][u, 0], 1 - w["UV"][u, 1]], -1), JOINTS_0=o[u].astype(np.uint8), WEIGHTS_0=q8[u].astype(np.uint8)), idx=inv.reshape(-1, 3)))
    return out


# ------------------------------------------------------------------ the thirteen
#       gender age tone seed  x     z    size  base expression
FACES = [(1, 44, .5, 41, -.235, .135, .80, {"frown": .5}), (0, 33, .4, 42, -.085, .150, .78, {"scream": .35}), (1, 62, .55, 43, .075, .140, .80, {"browDown": .6}), (0, 26, .45, 44, .232, .140, .77, {"cry": .5}),
         (1, 21, .5, 45, -.270, .000, .76, {"wide": .5}), (0, 71, .42, 46, -.140, -.010, .80, {"smile": .35}), (0, 38, .45, 47, .003, .005, .90, {"scream": .75, "browUp": .5}), (1, 79, .5, 48, .145, -.005, .80, {"sneer": .4}), (1, 30, .6, 49, .272, .000, .77, {}),
         (0, 52, .5, 50, -.232, -.145, .78, {"cry": .3}), (0, 9, .42, 51, -.080, -.140, .84, {"wide": .6}), (1, 11, .5, 52, .080, -.142, .84, {"browUp": .6}), (1, 56, .5, 53, .235, -.145, .80, {"smile": .5, "wide": .3})]
EXTRA = dict(pale=.62, circles=.9, veins=.5, dirt=.35)


def face(i, tex, eyes):
    g, age, tone, seed, x, z, k, ex = FACES[i]; h = H.Human(gender=g, age=age, seed=seed); hd = H.own_uv(H.part(h, "head")); s = h.info["scale"]; e = (h.J["eyeL"] + h.J["eyeR"]) / 2
    if tex: a, n, r = H.skin(hd, 1024, tone=tone, scalp="short" if age < 74 or not g else None, extra=EXTRA)
    else: a = None
    c = hd.B[np.where(hd.Q < 0, hd.Q[:, :1], hd.Q)].mean(1); ce = (H._cj()["eyeL"] + H._cj()["eyeR"]) / 2; keep = (((c[:, 1] > ce[1] - .085) & (c[:, 2] > ce[2] - .150)) | np.isin(hd.G, [hd.gnames.index(n) for n in ('eyeL', 'eyeR') if n in hd.gnames])) & ~np.isin(hd.G, [hd.gnames.index("lashes")] if "lashes" in hd.gnames else []); hd = hd.sub(keep)
    skin = H.decimate(hd.pick("body"), 1000, keep=None); rest = hd.drop("body"); eye = rest.pick("eyeL", "eyeR"); teeth = rest.drop("eyeL", "eyeR"); parts = []
    if len(teeth.Q): teeth = H.decimate(teeth, 170)
    def out(m, c0, flag):
        V = H.posed(m, None, ex); z0 = np.zeros_like(V); q = lambda n: m.expr.get(n, z0); jaw = q("jawOpen") * .55 + q("scream") * .55; blk = q("blinkL") + (0 if i == 5 else q("blinkR")); sml = q("smile"); return V, m.F, H.normals(V, m.F, m.weld), cell(m.UV, c0), jaw, blk, sml, np.full(len(V), flag)
    parts.append(out(skin, i, 0.)); 
    if len(teeth.Q): parts.append(out(teeth, 14, 0.))
    for nme in ("eyeL", "eyeR"):
        m = eye.pick(nme); m = H.decimate(m, 240) if m.tris > 260 else m; V, F, N, U, *_ = out(m, 15, 1.); mid = (V.min(0) + V.max(0)) / 2; F, N = (F[:, ::-1], -N) if ((V - mid) * N).sum(1).mean() < 0 else (F, N); u = m.UV.copy(); U = cell(np.c_[u[:, 0], u[:, 1]], 15); parts.append((V, F, N, U, (V - h.J[nme]) , np.zeros_like(V), np.zeros_like(V), np.ones(len(V))))
    R_ = rnd(seed); sc = k * 1.2 / s; M = H.rot((R_.uniform(-9, 9), R_.uniform(-17, 17), np.clip(-x * 70, -16, 16) + R_.uniform(-7, 7))) * sc; o = np.array([x * .97, .004 + .026 * (i % 3) + (.034 if i == 6 else 0) - .02 * (abs(x) > .2), z * .98 + .012]); O = []
    for V, F, N, U, J_, B_, S_, fl in parts: O.append(((V - e - [0, -.02, -.035]) @ M.T + o, F, N @ (M / sc).T, U, J_ @ M.T, B_ @ M.T, S_ @ M.T, np.stack([np.full(len(V), i / 16), fl], 1)))
    print("face", i, sum(len(q[1]) for q in O), flush=True); return O, (a, n, r) if tex else None


def flesh_prim(parts, wf=None, bone="frame", at=(0, 0, 0)):
    n = np.cumsum([0] + [len(p[0]) for p in parts]); V, N, U, J_, B_, S_, I_ = (np.concatenate([p[k] for p in parts]) for k in (0, 2, 3, 4, 5, 6, 7)); F = np.concatenate([p[1] + k for p, k in zip(parts, n)]); return V + at, F, N, U, J_, B_, S_, I_


def main():
    out = sys.argv[1]; tex = "tex" in sys.argv; h = H.Human(gender=1, age=58, weight=.18, muscle=.30, height=2.40, seed=9, prop=.75, expr=False); J = h.J; nk = J["neck"]; zc = nk[2] + .385; fy = nk[1] + .075; prims = []; mm = np.linalg.norm
    print("neck", nk.round(3), "hand", J["handR"].round(3), "hips", J["hips"].round(3), "shoulder", J["armR"].round(3))
    # ---- texture sheet 4 x 4: 13 faces, hand, teeth, eyes
    A = [np.zeros((2048, 2048, 3), np.uint8) for _ in range(3)]; fp = []
    def put(c, maps):
        for a, m in zip(A, maps): y, x = c // CELL * 512, c % CELL * 512; a[y:y + 512, x:x + 512] = np.asarray(Image.fromarray(m).resize((512, 512), Image.LANCZOS))
    for i in range(13):
        O, t = face(i, tex, None); fp += O
        if t: put(i, t)
    V, F, N, U, J_, B_, S_, I_ = flesh_prim(fp, at=(0, fy, zc)); W = one(len(V), "frame")
    hd = H.own_uv(H.part(h, "handL")); hd = H.decimate(hd, 3600) if hd.tris > 3800 else hd
    if tex: put(13, H.skin(hd, 1024, tone=.34, extra=dict(pale=.75, veins=1., dirt=.6, bruise=.4))); put(14, H.teeth_maps(512, age=70, dirt=.6)); put(15, H.eye_maps(512, age=60, red=.8, milky=.35)); [Image.fromarray(a).save(f"{TEX}/fh_flesh_{q}.png") for a, q in zip(A, "anr")]
    z3 = np.zeros_like(hd.V); V2 = np.r_[V, hd.V]; F2 = np.r_[F, hd.F + len(V)]; N2 = np.r_[N, hd.N]; U2 = np.r_[U, cell(hd.UV, 13)]; W2 = H.max4(np.r_[W, wide(hd.W)]); q = lambda a: H._y(np.clip(np.r_[a, z3] * 20, -1, 1))
    o = np.argsort(-W2, 1, "stable")[:, :4]; w = np.take_along_axis(W2, o, 1); w /= w.sum(1, keepdims=True); w8 = np.floor(w * 255 + .5).astype(int); w8[:, 0] += 255 - w8.sum(1); o = np.where(w8 > 0, o, 0)
    prims.append(dict(node="body", mat="fh_flesh", idx=F2, attr=dict(POSITION=H._y(V2), NORMAL=H._y(N2), TEXCOORD_0=np.stack([U2[:, 0], 1 - U2[:, 1]], -1), JOINTS_0=o.astype(np.uint8), WEIGHTS_0=w8.astype(np.uint8), _JAW=q(J_), _BLK=q(B_), _SML=q(S_), _FID=np.r_[I_, np.tile([[15 / 16, 0.]], (len(hd.V), 1))])))
    # ---- the frame: gilded moulding, torn canvas behind the faces, wooden back
    W0 = Wall([0, fy - .045, zc], [-1, 0, 0], [0, 1, 0]); fr = P.picture_frame(.665, .465, 1, step=.02, seed=5); gs = [W0(fr)]
    nx, nz = 26, 18; xs, zs = np.meshgrid(np.linspace(-.345, .345, nx + 1), np.linspace(-.245, .245, nz + 1), indexing="ij"); R_ = rnd(4); d = sum(.006 * np.sin(xs * a + zs * b + c) for a, b, c in R_.uniform(8, 40, (9, 3))); g = Geo(np.stack([xs, zs, .022 + d], -1), grid_faces(nx + 1, nz + 1), np.stack([xs, zs], -1) * 2, "canvas", 60); gs.append(W0(g))
    b = rbox(.84, .64, .03, .004, "wood_dark").mv(0, 0, .006); gs.append(W0(b)); gs += [W0(rbox(.05, .56, .02, .003, "wood_dark").mv(x, 0, -.018)) for x in (-.2, .2)]
    prims += geo_prims(merge(gs), lambda p: one(len(p), "frame"))
    # ---- coat: section of the body pushed out, wide skirt with folds, open front
    bd = h.pick("body"); arm = bd.W[:, [H.BI[b] for b in H.BONES if b[:3] in ("arm", "for", "han", "thu", "ind", "mid", "rin", "pin")]].sum(1); tv = bd.V[arm < .35]; tr = cKDTree(bd.V); hipz = J["thighL"][2] + .04; top = nk[2] + .015; hem = .34; nph = 120; ph = np.linspace(0, 2 * np.pi, nph, endpoint=False); zs = np.r_[np.linspace(hem, hipz, 34)[:-1], np.linspace(hipz, top, 34)]; cy = lambda z: np.interp(z, [hem, hipz, J["chest"][2], top], [J["hips"][1] - .02, J["hips"][1], J["chest"][1] + .01, nk[1]])
    Rr = np.zeros((len(zs), nph)); an = np.arctan2(tv[:, 0], tv[:, 1]) % (2 * np.pi)
    for i, z in enumerate(zs):
        zz = max(z, hipz); m = np.abs(tv[:, 2] - zz) < .035; r = np.zeros(nph); k = (an[m] / (2 * np.pi) * nph).round().astype(int) % nph; np.maximum.at(r, k, np.hypot(tv[m, 0], tv[m, 1] - cy(zz))); v = r > 0; r = np.interp(np.arange(nph), np.flatnonzero(v), r[v], period=nph); Rr[i] = nd.gaussian_filter1d(r, 2.5, mode="wrap")
    Rr = nd.gaussian_filter1d(Rr, 1.6, axis=0) ; low = np.clip((hipz - zs) / (hipz - hem), 0, 1)[:, None]; rn = rnd(12); Rr = Rr * (1 - .25 * low) + .25 * low * Rr.mean(1, keepdims=True) + .030 + .125 * low**.8
    fold = sum(a * np.sin(ph * f + p + 1.5 * low * np.sin(p * 3)) for a, f, p in ((.5, 9, 1.), (.35, 14, 2.4), (.3, 5, .3), (.18, 22, 4.))); Rr += low * (.012 + .034 * low) * fold + .004 * nd.gaussian_filter(rn.normal(size=Rr.shape), (1.2, 2.5), mode=("nearest", "wrap")) * 6
    def S(z, f):
        """surface point of the coat"""
        c = np.stack([np.interp(z, zs, np.arange(len(zs))), (f % (2 * np.pi)) / (2 * np.pi) * nph]); r = nd.map_coordinates(np.c_[Rr, Rr[:, :1]], c, order=1, mode="nearest"); return np.stack([r * np.sin(f), cy(z) + r * np.cos(f), z], -1)
    gap = lambda z: np.interp(z, [hem, hipz, J["chest"][2] - .05, top], [.34, .10, .16, .62]); nf = 110; zz = np.r_[np.linspace(hem, hipz, 26)[:-1], np.linspace(hipz, top, 26)]; Fz, Ff = np.meshgrid(zz, np.linspace(0, 1, nf + 1), indexing="ij"); G_ = gap(Fz); Ff = G_ + Ff * (2 * np.pi - 2 * G_); V = S(Fz.ravel(), Ff.ravel()).reshape(*Fz.shape, 3); uv = np.stack([Ff * .28, Fz], -1) / 1.1
    # fades into the shoulders: vertices never inside the body
    coat = Geo(V, grid_faces(*Fz.shape), uv, "coat", 70).flip(); cen = np.stack([V[..., 0] * 0, cy(Fz), Fz], -1); inn = Geo(V + (cen - V) / mm(cen - V, axis=-1)[..., None] * .010, grid_faces(*Fz.shape), uv, "suit", 70); gc = [coat, inn]
    for e in (0, -1):                                                                  # thick front edges with a rolled lapel
        ed = V[:, e]; s = 1 if e == 0 else -1; lap = np.interp(zz, [hem, 1.25, J["chest"][2], top], [.018, .022, .085, .10]); a = ed; b_ = S(zz, (gap(zz) + lap / .19) * s) + (S(zz, (gap(zz) + lap / .19) * s) - np.stack([0 * zz, cy(zz), zz], -1)) * .10; mid = (a + b_) / 2 + (a - np.stack([0 * zz, cy(zz), zz], -1)) * .11
        T = np.stack([a, a * .6 + mid * .4 + (a - np.stack([0 * zz, cy(zz), zz], -1)) * .05, mid, b_], 1); g = Geo(T, grid_faces(len(zz), 4), np.stack([np.repeat([[0, .03, .06, .10]], len(zz), 0), np.repeat(zz[:, None], 4, 1)], -1) / .9, "coat", 60); gc += [g if s < 0 else g.copy().flip(), (g.copy().flip() if s < 0 else g.copy())]
    # stand-up collar
    fc = np.linspace(.5, 2 * np.pi - .5, 50); c0 = S(np.full(50, top - .03), fc); ax = np.array([0, cy(top), top]); dn = c0 - ax; dn[:, 2] = 0; dn /= mm(dn, axis=1)[:, None]; hgt = .125 * (.75 + .25 * -np.cos(fc)); C = np.stack([c0, c0 + dn * .004 + [0, 0, .05], c0 + dn * .03 + np.c_[0 * hgt, 0 * hgt, hgt], c0 + dn * .040 + np.c_[0 * hgt, 0 * hgt, hgt - .012], c0 + dn * .035 + [0, 0, .03]], 1); g = Geo(C, grid_faces(50, 5), np.stack([np.repeat((fc * .15)[:, None], 5, 1), np.repeat([[0, .05, .12, .14, .2]], 50, 0)], -1), "coat", 50); gc += [g, g.copy().flip()]
    # sleeves with wrinkles and cuffs
    for s in "LR":
        a, b_, c = J["arm" + s], J["fore" + s], J["hand" + s]; sg = -1 if s == "L" else 1; d0 = (b_ - a) / mm(b_ - a); st = a - d0 * .035 + [-sg * .01, 0, .01]; end = c + (c - b_) / mm(c - b_) * (.0 if s == "L" else .03); path = catmull(np.array([st, a + d0 * .10, (a + b_) / 2, b_, (b_ + c) / 2, end]), 9); n = len(path); t = np.linspace(0, 1, n); T = np.gradient(path, axis=0); T /= mm(T, axis=1)[:, None]; u = np.cross(T, [0, 1, 0]); u /= mm(u, axis=1)[:, None]; v = np.cross(T, u); k = 22; f = np.linspace(0, 2 * np.pi, k + 1)
        r = np.interp(t, [0, .12, .5, .56, .85, 1], [.088, .092, .072, .078, .064, .072]); wr = .006 * np.sin(t[:, None] * 95 + 2 * np.sin(f * 2)) * (np.exp(-((t - .52) / .12) ** 2) + .35 + .7 * np.exp(-((t - .93) / .06) ** 2))[:, None] * (.5 + .5 * np.cos(f - 1)); rr = r[:, None] + wr; Vs = path[:, None] + rr[..., None] * (np.cos(f)[None, :, None] * u[:, None] + np.sin(f)[None, :, None] * v[:, None]); inr = path[-3:][::-1][:, None] + (rr[-3:][::-1] - .008)[..., None] * (np.cos(f)[None, :, None] * u[-3:][::-1][:, None] + np.sin(f)[None, :, None] * v[-3:][::-1][:, None]); Vs = np.r_[Vs, inr]
        g = Geo(Vs, grid_faces(n + 3, k + 1), np.stack([np.repeat((f * .075)[None], n + 3, 0), np.repeat(np.r_[t, 1, 1, 1][:, None], k + 1, 1) * .75], -1) / 1.1, "coat", 60); gc.append(g if s == "L" else g)
        if ((g.V[g.F[0, 1]] - g.V[g.F[0, 0]])[None] * 0).sum() == 0:
            t3 = g.V[g.F]; cn = np.cross(t3[:, 1] - t3[:, 0], t3[:, 2] - t3[:, 0]); mid = t3.mean(1); j = cKDTree(path).query(mid)[1]
            if (cn[: n * k] * (mid - path[j])[: n * k]).sum() < 0: g.flip()
        for bt in range(3): q_ = path[-5] + (path[-1] - path[-5]) * (bt * .28) + v[-1] * (r[-1] + .004); gc.append(lathe([[0, .006], [.008, .005], [.011, 0]], 10, "brass").mv(*q_))
    # brass cuff and the worn joint that holds the hook
    c = J["handR"]; d0 = (c - J["foreR"]) / mm(c - J["foreR"]); 
    def along(g, o, d): z = d / mm(d); x = np.cross([0, 1, 0], z); x /= mm(x); y = np.cross(z, x); g.V = (np.asarray(g.V) @ np.stack([x, y, z]) + o).astype(np.float32); return g
    gc.append(along(lathe([[.040, -.03], [.052, -.02], [.054, .02], [.049, .028], [.049, .05], [.055, .056], [.055, .072], [.036, .080], [.022, .085], [.020, .115], [.027, .120], [.027, .138], [.0, .142]], 28, "brass"), c + d0 * .02, d0)); hook_at = c + d0 * .16
    # thirty portraits sewn on: rows round the coat
    pics = 0; order = [0, 6, 1, 9, 3, 12, 5, 4, 7, 2, 11, 8, 10, 18]; col = 0
    for row, z0 in enumerate((.44, .70, .96, 1.22, 1.47)):
        w_ = .172; hh = .215; r0 = Rr[np.searchsorted(zs, z0 + .1)].mean(); a0 = gap(z0 + .1) + .16; a1 = 2 * np.pi - a0; n = int((a1 - a0) * r0 / (w_ + .035)); 
        for i in range(n):
            f0 = a0 + (i + .5) * (a1 - a0) / n; tl = rn.normal() * .05
            if row == 4 and (abs(np.sin(f0)) > .80): continue                          # arms sit here
            u, v_ = np.meshgrid(np.linspace(0, 1, 5), np.linspace(0, 1, 6), indexing="ij"); du = (u - .5) * w_ / r0; dz = (v_ - .5) * hh; F_ = f0 + du + tl * dz / r0 * 3; Z_ = z0 + .11 + dz + tl * du * r0; p = S(Z_.ravel(), F_.ravel()); nrm = p - np.stack([0 * p[:, 0], cy(p[:, 2]), p[:, 2]], -1); nrm /= mm(nrm, axis=1)[:, None]; p = p + nrm * (.007 + .004 * (np.abs(u.ravel() - .5) > .4))[:, None]; cl = order[col % len(order)]; col += 1
            g = Geo(p, grid_faces(5, 6), np.stack([(cl % 4 + .06 + .88 * (1 - u)) / 4, 1 - (cl // 4 + 1 - (.06 + .88 * v_)) / 5], -1), "fh_paint", 60); t3 = g.V[g.F]; cn = np.cross(t3[:, 1] - t3[:, 0], t3[:, 2] - t3[:, 0]); g = g.flip() if (cn * np.repeat(nrm.mean(0)[None], len(cn), 0)).sum() < 0 else g; gc.append(g); pics += 1
            q_ = p.reshape(5, 6, 3); rim = np.r_[q_[:, 0], q_[-1, 1:], q_[::-1][1:, -1], q_[0, ::-1][1:]]; gc.append(tube(rim, .0032, 4, "linen", caps=False))
    print("portraits", pics)
    # body under the coat, trousers, shoes
    t_ = H.decimate(H.part(h, "torso").pick("body"), 1600); t_.V = t_.V + t_.N * .010; under = Geo(t_.V, t_.F, t_.V[:, [0, 2]] / .8, "suit", 60)
    for s in "LR":
        a, b_, c = J["thigh" + s], J["shin" + s], J["foot" + s]; path = catmull(np.array([a + [0, 0, .02], (a + b_) / 2 + [0, .02, 0], b_ + [0, .012, 0], (b_ + c) / 2 + [0, -.012, 0], c + [0, -.005, .03], c + [0, 0, -.045]]), 6); gc.append(tube(path, np.interp(np.linspace(0, 1, len(path)), [0, .45, .8, 1], [.105, .078, .070, .078]) * (1 + .03 * np.sin(np.arange(len(path)) * 1.9)), 16, "suit", caps=False))
        f_, tt = J["foot" + s], J["toe" + s]; dr = tt - f_; dr[2] = 0; L = mm(dr); dr /= L; sd = np.array([dr[1], -dr[0], 0]); y = np.linspace(-.085, L + .135, 22); u = (y - y[0]) / (y[-1] - y[0]); wd = .052 * np.interp(u, [0, .06, .2, .45, .68, .88, 1], [.55, .82, .92, .82, 1.08, .80, .12]); hh = np.interp(u, [0, .05, .22, .34, .5, .7, .9, 1], [.09, .115, .125, .115, .086, .060, .050, .028]); k = 17; fa = np.linspace(-.12 * np.pi, 1.12 * np.pi, k); rings_ = []
        for yy, w1, h1 in zip(y, wd, hh): pr = np.stack([np.sign(np.cos(fa)) * np.abs(np.cos(fa)) ** .8 * w1, .016 + np.maximum(np.sin(fa), -.3) * (h1 - .016)], -1); base = np.array([f_[0], f_[1], 0]) + dr * yy; rings_.append(base + sd * pr[:, :1] + np.array([0, 0, 1]) * pr[:, 1:])
        g = Geo(np.array(rings_), grid_faces(22, k), np.stack([np.repeat(y[:, None], k, 1), np.repeat(fa[None] * .05, 22, 0)], -1) / .5, "shoeblack", 50); t3 = g.V[g.F]; cn = np.cross(t3[:, 1] - t3[:, 0], t3[:, 2] - t3[:, 0]); gc.append(g.flip() if cn[:, 2].sum() < 0 else g)
        ol = np.r_[np.stack([wd + .005, y], 1), np.stack([-wd - .005, y], 1)[::-1]]; base = np.array([f_[0], f_[1], 0]); so = [base + sd * x + dr * yy for x, yy in ol]; so = np.array(so); top_, bot = so + [0, 0, .017], so + [0, 0, .001]; cc = so.mean(0); n = len(so); Vv = np.r_[top_, bot, [cc + [0, 0, .001]]]; Ff_ = [[i, (i + 1) % n, n + i] for i in range(n)] + [[(i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [[2 * n, n + i, n + (i + 1) % n] for i in range(n)]; g = Geo(Vv, Ff_, Vv[:, :2] / .5, "shoeblack", 30); gc += [g, g.copy().flip()]
        for q in range(34):                                                              # broken picture glass stuck to the leather
            i = rn.integers(2, 20); a_ = rn.uniform(.05, .95) * np.pi; p0 = np.array([f_[0], f_[1], 0]) + dr * y[i] + sd * np.cos(a_) * wd[i] + np.array([0, 0, .016 + np.sin(a_) * (hh[i] - .016)]); nn = sd * np.cos(a_) + np.array([0, 0, np.sin(a_)]) + rn.normal(size=3) * .45; nn /= mm(nn); t1 = np.cross(nn, rn.normal(size=3)); t1 /= mm(t1); t2 = np.cross(nn, t1) * .3 + nn; l = rn.uniform(.012, .042); w1 = l * rn.uniform(.25, .5); tri = np.array([p0 - t1 * w1, p0 + t1 * w1 * .6, p0 + t2 * l + t1 * rn.normal() * w1]); gc.append(Geo(np.r_[tri, tri + nn * .0015], [[0, 1, 2], [3, 5, 4]], tri[[0, 1, 2, 0, 1, 2]][:, :2], "shard", 5))
    # weights
    ca = np.radians(np.linspace(0, 360, 8)[:-1] + 25.7); cb = [np.array([.20 * np.sin(a), cy(hipz) + .16 * np.cos(a), hipz - .03]) for a in ca]; cl = [np.array([.30 * np.sin(a), cy(hipz) + .27 * np.cos(a), (hipz + hem) / 2 - .02]) for a in ca]
    def wcoat(p):
        d_, k = tr.query(p, 6); w = 1 / (d_ + .004) ** 2; W = wide((bd.W[k] * w[..., None]).sum(1) / w.sum(1)[:, None]); z = p[:, 2]; r = np.hypot(p[:, 0], p[:, 1] - cy(z)); lowm = np.clip((hipz + .05 - z) / .12, 0, 1); a = np.arctan2(p[:, 0], p[:, 1] - cy(z)); dd = np.abs((a[:, None] - ca[None] + np.pi) % (2 * np.pi) - np.pi); wa = np.clip(1 - dd / (2 * np.pi / 7), 0, 1); wa /= np.maximum(wa.sum(1, keepdims=True), 1e-6); kz = np.clip((hipz - .05 - z) / (hipz - hem) * 1.7 - .35, 0, 1)[:, None]; C = np.zeros((len(p), NB)); C[:, XI["coat00"]:XI["coat00"] + 7] = wa * (1 - kz); C[:, XI["coat07"]:XI["coat07"] + 7] = wa * kz; return W * (1 - lowm[:, None]) + C * lowm[:, None]
    def wbody(p): d_, k = tr.query(p, 4); w = 1 / (d_ + .003) ** 2; return wide((bd.W[k] * w[..., None]).sum(1) / w.sum(1)[:, None])
    g = merge(gc); cg = g.V[g.F].mean(1); legs = np.isin(g.M, ["shoeblack", "shard"]) | ((g.M == "suit") & (cg[:, 2] < hipz - .1) & (np.arange(len(g.F)) > len(coat.F) * 2)); cuffm = (g.M == "brass"); hands = {}
    def pick(m): q = g.copy(); q.keep(m); return q
    for m_, f in ((~legs & ~cuffm, wcoat), (legs, wbody)):
        if m_.any(): prims += geo_prims(pick(m_), f)
    def wcuff(p): W = wbody(p); r = p[:, 0] > 0; W[r] = 0; W[r, H.BI["foreR"]] = 1; return W
    prims += geo_prims(pick(cuffm), wcuff); prims += geo_prims(under, wbody)
    merged = {}                                                                          # one draw call per material
    for p in prims:
        if p["mat"] in merged and set(p["attr"]) == set(merged[p["mat"]]["attr"]): q = merged[p["mat"]]; q["idx"] = np.r_[q["idx"], p["idx"] + len(q["attr"]["POSITION"])]; q["attr"] = {k: np.concatenate([q["attr"][k], p["attr"][k]]) for k in q["attr"]}
        else: merged[p["mat"]] = p
    extra = [("frame", "neck", [0, fy, zc])] + [(f"coat{i:02d}", "hips", cb[i]) for i in range(7)] + [(f"coat{i+7:02d}", f"coat{i:02d}", cl[i]) for i in range(7)] + [("hook", "foreR", hook_at)]
    # frame hangs on the head bone so that looking around turns it
    extra[0] = ("frame", "head", [0, fy, zc]); eyec = [[float(q) for q in f[4:6]] for f in FACES]
    os.makedirs(out, exist_ok=True); RM.write_glb(f"{out}/framehead.glb", list(merged.values()), dict(name="framehead", joints={**{b: [round(float(q), 5) for q in J[b]] for b in H.BONES}, **{n: [round(float(q), 5) for q in p] for n, _, p in extra}}, faces=eyec, height=2.7), skins=H.skeleton(J, extra)); print({k: len(v["idx"]) for k, v in merged.items()}, "total", sum(len(v["idx"]) for v in merged.values()))


from room import Wall
if __name__ == "__main__": main()
