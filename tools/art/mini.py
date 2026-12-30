"""Real rooms as toys: takes the loose pieces of a finished room, throws away what is too small to see and keeps as few triangles as the allowed error permits.
    P = pieces(R, box=(x0, y0, z0, x1, y1, z1), skip=("glass", ...));  P = shrink(P, .02)
Also: unwrap() puts everything into one picture (xatlas), paint() copies the colours of all the tiling textures into that picture."""
import numpy as np, os, subprocess, struct, tempfile
from kit import *
from room import weld, NOSHADE, CLEAR
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")


def pieces(R, box=None, skip=(), mats=(), alt=0):
    """all pieces of a room (list of Geo). skip = nodes, mats = materials to leave out"""
    o = []; no = set(mats) | set(NOSHADE) | set(CLEAR)
    for d in (R.L, R.V):
        for n, l in d.items():
            if n in skip or R.alt.get(n, alt) != alt or n.startswith(("glow", "shaft")): continue
            for g in l:
                g = g.copy(); g.crease = np.broadcast_to(g.crease, (len(g.F),)).copy(); k = ~np.array([m.split("+")[0].split("~")[0].split("^")[0] in no or m.startswith(("glow", "shaft", "web")) for m in g.M])
                if box is not None: c = g.V[g.F].mean(1); k &= ((c >= box[:3]) & (c <= box[3:])).all(1)
                if not k.any(): continue
                g.F, g.M, g.crease = g.F[k], g.M[k], g.crease[k]; o.append(g)
    return o


def shrink(gs, err, small=1.6, own=None):
    """gs -> fewer triangles, error in metres; loose parts smaller than small x err are gone. own = per piece error"""
    P = []; src = []
    for i, g in enumerate(gs):
        M = np.array([m.split("+")[0].split("~")[0].split("^")[0] for m in g.M]); cr = np.broadcast_to(g.crease, (len(g.F),))
        for m in dict.fromkeys(M.tolist()):
            f = g.F[M == m]; key = np.concatenate([np.round(g.V[f.ravel()] * 1e4), np.round(g.UV[f.ravel()] * 4096)], 1).astype(np.int64); u, a, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); f2 = inv.reshape(-1, 3); ok = (f2[:, 0] != f2[:, 1]) & (f2[:, 1] != f2[:, 2]) & (f2[:, 0] != f2[:, 2])
            if not ok.any(): continue
            P.append((g.V[f.ravel()][a].astype(np.float32), g.UV[f.ravel()][a].astype(np.float32), f2[ok].astype(np.uint32), (own[i] if own else 0.))); src.append((i, m, float(np.max(cr[M == m]))))
    with tempfile.TemporaryDirectory() as d:
        with open(d + "/a", "wb") as fh:
            fh.write(struct.pack("<I", len(P)))
            for v, u, f, e in P: fh.write(struct.pack("<IIf", len(v), len(f), e))
            for v, u, f, e in P: fh.write(v.tobytes()); fh.write(u.tobytes()); fh.write(f.tobytes())
        subprocess.run(["node", os.path.join(ROOT, "tools/mini.mjs"), d + "/a", d + "/b", str(err)], check=True, cwd=ROOT); b = open(d + "/b", "rb").read()
    n = np.frombuffer(b, np.uint32, len(P)); I = np.frombuffer(b, np.uint32, offset=4 * len(P)).reshape(-1, 3); o = []; k = 0
    for (v, u, f, e), c, (i, m, cr) in zip(P, n, src):
        f = I[k:k + c]; k += c
        if not c: continue
        w, inv = np.unique(f, return_inverse=True); q = Geo(v[w], inv.reshape(-1, 3), u[w], m, min(cr, 50.) if cr else 40.); lo, hi = q.V.min(0), q.V.max(0)
        if np.linalg.norm(hi - lo) < small * (e or err): continue
        q.src = i; o.append(q)
    return o


def clip(g, axis, v, side):
    """the part of g on one side of a plane (axis 0..2, side -1: below v, 1: above), cut clean"""
    s = float(side); d = (g.V[:, axis].astype(np.float64) - v) * s; f = d[g.F]; inn = f > 0; n = inn.sum(1); keep = n == 3; cr = np.broadcast_to(g.crease, (len(g.F),))
    if keep.all(): return g
    V, U, F, M, C = [g.V.astype(np.float64)], [g.UV.astype(np.float64)], [g.F[keep]], [g.M[keep]], [cr[keep]]; k0 = len(g.V)
    for cnt in (1, 2):
        i = np.flatnonzero(n == cnt)
        if not len(i): continue
        odd = (inn[i] if cnt == 1 else ~inn[i]).argmax(1); t = np.stack([g.F[i, (odd + j) % 3] for j in range(3)], 1); D = d[t]; P, Q = g.V[t].astype(np.float64), g.UV[t].astype(np.float64); a = D[:, 0] / (D[:, 0] - D[:, 1] + 1e-18); b = D[:, 0] / (D[:, 0] - D[:, 2] + 1e-18)
        mix = lambda X, j, w: X[:, 0] + (X[:, j] - X[:, 0]) * w[:, None]; V += [mix(P, 1, a), mix(P, 2, b)]; U += [mix(Q, 1, a), mix(Q, 2, b)]; e1 = np.arange(len(i)) + k0; e2 = e1 + len(i); k0 += 2 * len(i)
        if cnt == 1: F.append(np.stack([t[:, 0], e1, e2], 1)); M.append(g.M[i]); C.append(cr[i])
        else: F += [np.stack([e1, t[:, 1], t[:, 2]], 1), np.stack([e1, t[:, 2], e2], 1)]; M += [g.M[i]] * 2; C += [cr[i]] * 2
    F = np.concatenate(F)
    if not len(F): return None
    o = Geo(np.concatenate(V), F, np.concatenate(U)); o.M = np.concatenate(M); o.crease = np.concatenate(C); u, inv = np.unique(o.F, return_inverse=True); o.V, o.UV, o.L, o.C = o.V[u], o.UV[u], o.L[u], o.C[u]; o.F = inv.reshape(-1, 3); return o


def inside(gs, box):
    """list of Geo -> the parts inside box (x0, y0, z0, x1, y1, z1); None = no limit"""
    o = []
    for g in gs:
        for k in range(6):
            if box[k] is None or g is None: continue
            g = clip(g, k % 3, box[k], 1 if k < 3 else -1)
        if g is not None and len(g.F): o.append(g)
    return o


def unwrap(items, size=4096, pad=3, seam=1.4, cost=5.):
    """items = [(Geo of one material, node, density)] -> all of them in one picture: writes Geo.L (0..1). density 1 = the same texels per metre as everything else"""
    import xatlas
    at = xatlas.Atlas(); co = xatlas.ChartOptions(); co.max_iterations = 1; co.normal_deviation_weight = seam; co.max_cost = cost; po = xatlas.PackOptions(); po.padding = pad; po.bilinear = True; po.resolution = 0; po.texels_per_unit = 0.
    area = sum(np.linalg.norm(np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]]), axis=1).sum() / 2 * d * d for g, _, d in items)
    for g, _, d in items: at.add_mesh((g.V * d).astype(np.float32), g.F.astype(np.uint32))
    lo, hi = .02, .95                                                       # how full the picture may be: the largest that still fits on one sheet
    at_ = None; f = .72; best = None
    import time; f = .40
    for _ in range(7):
        t = time.time(); po.texels_per_unit = float(np.sqrt(f * size * size / area)); po.resolution = size; at.generate(co, po) if at_ is None else at.generate(co, po); at_ = at
        ok = at.atlas_count == 1; print(f'   try {f:.2f}: {at.atlas_count} sheets, {at.width}x{at.height}, {at.chart_count} charts, {time.time() - t:.1f}s', flush=True)
        if ok: best = [at[i] for i in range(len(items))]; wh = (at.width, at.height); lo = f; tpu = po.texels_per_unit
        else: hi = f
        if ok and hi - lo < .04: break
        f = (lo + hi) / 2
    o = []; W, H = wh
    for (g, n, d), (vm, ix, uv) in zip(items, best): q = Geo(g.V[vm], ix.astype(np.int64), g.UV[vm], "x", 40.); q.M = np.array(g.M, dtype=object); q.crease = np.broadcast_to(g.crease, (len(g.F),)).copy(); q.L = np.asarray(uv, np.float32) * (np.array([W, H], np.float32) / size if max(W, H) <= size else 1.); o.append((q, n))
    print(f"  one picture: {len(items)} pieces, {sum(q.tris for q, _ in o)} tris, {tpu:.1f} px per metre, {W}x{H}, full {lo:.2f}", flush=True); return o


def _raster():
    import numba as nb
    @nb.njit(cache=True, fastmath=True)
    def ras(P, F, e, yp, x0, z0, px, W, H, mask, zb, ib):
        """nearest triangle for every point of a window in the plane y = yp, seen from e. Back faces are skipped"""
        for i in range(len(F)):
            a, b, c = P[F[i, 0]], P[F[i, 1]], P[F[i, 2]]; nx = (b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]); ny = (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]); nz = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if nx * (e[0] - a[0]) + ny * (e[1] - a[1]) + nz * (e[2] - a[2]) <= 0: continue
            wa, wb, wc = 1 / (a[1] - e[1]), 1 / (b[1] - e[1]), 1 / (c[1] - e[1]); d = yp - e[1]
            ax, ay = (e[0] + (a[0] - e[0]) * d * wa - x0) / px, (e[2] + (a[2] - e[2]) * d * wa - z0) / px; bx, by = (e[0] + (b[0] - e[0]) * d * wb - x0) / px, (e[2] + (b[2] - e[2]) * d * wb - z0) / px; cx, cy = (e[0] + (c[0] - e[0]) * d * wc - x0) / px, (e[2] + (c[2] - e[2]) * d * wc - z0) / px
            D = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
            if abs(D) < 1e-9: continue
            u0, u1 = max(0, int(min(ax, bx, cx))), min(W - 1, int(max(ax, bx, cx)) + 1); v0, v1 = max(0, int(min(ay, by, cy))), min(H - 1, int(max(ay, by, cy)) + 1)
            for v in range(v0, v1 + 1):
                for u in range(u0, u1 + 1):
                    if not mask[v, u]: continue
                    x, y = u + .5, v + .5; l1 = ((x - ax) * (cy - ay) - (y - ay) * (cx - ax)) / D; l2 = ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / D; l0 = 1 - l1 - l2
                    if l0 < -1e-4 or l1 < -1e-4 or l2 < -1e-4: continue
                    w = l0 * wa + l1 * wb + l2 * wc
                    if w > zb[v, u]: zb[v, u] = w; ib[v, u] = i
    return ras


def seen(P, F, holes, eyes, yp=-.18, px=.012):
    """bool per triangle: can it be seen from one of the eyes through the holes (x0, z0, x1, z1) in the plane y = yp?"""
    ras = _raster(); h = np.array(holes); x0, z0 = h[:, 0].min(), h[:, 1].min(); W, H = int((h[:, 2].max() - x0) / px) + 1, int((h[:, 3].max() - z0) / px) + 1; mask = np.zeros((H, W), bool); ok = np.zeros(len(F), bool)
    for a in h: mask[int((a[1] - z0) / px):int((a[3] - z0) / px) + 1, int((a[0] - x0) / px):int((a[2] - x0) / px) + 1] = True
    P = P.astype(np.float64); F = F.astype(np.int64)
    for e in eyes: zb = np.full((H, W), -1.); ib = np.full((H, W), -1, np.int64); ras(P, F, np.asarray(e, float), yp, x0, z0, px, W, H, mask, zb, ib); ok[np.unique(ib[ib >= 0])] = True
    return ok


_TX, _DEF = {}, {}; FLOCK = dict(lawn=.30, hedge=.34, trail=.16)        # grass and leaves of a model: grain
def base():
    """materials of the game: rooms (base.json) and, for names that rooms do not know, figures (actors.json)"""
    if not _DEF:
        import json
        for f in ("actors", "base"): _DEF.update(json.load(open(os.path.join(ROOT, f"src/data/mat/{f}.json"))))
    return _DEF


def tex(name, level=None, kind="a"):
    """texture as linear float pyramid [2048, 1024, ... 1]; a = albedo with the tint of the game, r = (occlusion, roughness, metal)"""
    if (name, kind) in _TX: return _TX[name, kind]
    raw = os.environ.get("RAWDIR", "/tmp/claude-0/s/544605272764/scratchpad/raw") + "/dh/tx"
    from PIL import Image
    d = base().get(name, {}); T = os.environ.get("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex"); p = f"{T}/{d.get('tex', name)}_{kind}.png"
    if not os.path.exists(p):
        h = (d.get("color") or "#8a857c").lstrip("#"); c = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255; a = (c ** 2.2)[None, None] if kind == "a" else np.array([[[1, d.get("rough", .7), d.get("metal", 0.)]]], np.float32)
    else:
        c = f"{raw}/{d.get('tex', name)}_{kind}.npy"
        if os.path.exists(c) and os.path.getmtime(c) > os.path.getmtime(p): a = np.load(c)
        else: a = Image.open(p).convert("RGB"); s = 1024 if max(a.size) > 1024 else max(a.size); a = np.asarray(a.resize((s, max(1, s * a.size[1] // a.size[0])), Image.BOX)); os.makedirs(raw, exist_ok=True); np.save(c, a)
        a = a.astype(np.float32) / 255
        if kind == "a": a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4).astype(np.float32); a = a * np.array(d.get("tint", [1, 1, 1]), np.float32)
        elif d.get("flat"): a = np.array([[[1, d["flat"], 0.]]], np.float32)
        else: a = a * np.array([1, d.get("roughK", 1.), 1.], np.float32)
    L = [a.astype(np.float32)]
    while min(L[-1].shape[:2]) > 1: q = L[-1]; h, w = q.shape[0] // 2 * 2, q.shape[1] // 2 * 2; q = q[:h, :w]; L.append((q[::2, ::2] + q[1::2, ::2] + q[::2, 1::2] + q[1::2, 1::2]) / 4)
    if kind == 'a' and name in FLOCK: r = np.random.default_rng(1); L = [q * np.clip(1 + FLOCK[name] * r.normal(0, 1, q.shape[:2] + (1,)), .3, 2.2).astype(np.float32) for q in L]
    _TX[name, kind] = L; return L


def base_name(m): return m.split("@")[0].split("+")[0].split("~")[0].split("^")[0]


def tone(g, kind="a"):
    """average colour of every triangle of g (linear)"""
    o = np.zeros((len(g.F), 3), np.float32)
    for m in dict.fromkeys(g.M.tolist()):
        k = g.M == m; L = tex(base_name(m), kind=kind); t = g.UV[g.F[k]].astype(np.float64); h, w = L[0].shape[:2]; ar = np.abs((t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 1, 1] - t[:, 0, 1]) * (t[:, 2, 0] - t[:, 0, 0])) / 2 * w * h; lv = np.clip(np.round(.5 * np.log2(ar + 1e-6) - .3), 0, len(L) - 1).astype(int); s = np.zeros((k.sum(), 3))
        for b in ((1 / 3, 1 / 3, 1 / 3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6)):
            u = (t * np.array(b)[None, :, None]).sum(1)
            for l in np.unique(lv): j = lv == l; q = L[l]; H, W = q.shape[:2]; s[j] += q[np.floor((1 - u[j, 1]) * H).astype(int) % H, np.floor(u[j, 0] * W).astype(int) % W]
        o[k] = s / 4
    return o


def _paint():
    import numba as nb
    @nb.njit(cache=True, fastmath=True)
    def go(L, U, img, hit, T, S):
        """L = corners in the picture (pixels), U = corners in the texture (pixels), T = that level of the texture"""
        H, W = T.shape[0], T.shape[1]
        for i in range(len(L)):
            ax, ay, bx, by, cx, cy = L[i, 0, 0], L[i, 0, 1], L[i, 1, 0], L[i, 1, 1], L[i, 2, 0], L[i, 2, 1]; D = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
            if abs(D) < 1e-9: continue
            e = .75 * (abs(bx - ax) + abs(by - ay) + abs(cx - bx) + abs(cy - by) + abs(ax - cx) + abs(ay - cy)) / abs(D) * .5          # half a pixel over the edge
            for v in range(max(0, int(min(ay, by, cy)) - 1), min(S - 1, int(max(ay, by, cy)) + 1) + 1):
                for u in range(max(0, int(min(ax, bx, cx)) - 1), min(S - 1, int(max(ax, bx, cx)) + 1) + 1):
                    x, y = u + .5, v + .5; l1 = ((x - ax) * (cy - ay) - (y - ay) * (cx - ax)) / D; l2 = ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / D; l0 = 1 - l1 - l2; m = min(l0, l1, l2)
                    if m < -e: continue
                    if m < -1e-5 and hit[v, u]: continue
                    p = l0 * U[i, 0, 0] + l1 * U[i, 1, 0] + l2 * U[i, 2, 0] - .5; q = l0 * U[i, 0, 1] + l1 * U[i, 1, 1] + l2 * U[i, 2, 1] - .5; fp, fq = np.floor(p), np.floor(q); s, t = p - fp, q - fq; i0, j0 = int(fp) % W, int(fq) % H; i1, j1 = (i0 + 1) % W, (j0 + 1) % H
                    for k in range(3): img[v, u, k] = (T[j0, i0, k] * (1 - s) + T[j0, i1, k] * s) * (1 - t) + (T[j1, i0, k] * (1 - s) + T[j1, i1, k] * s) * t
                    hit[v, u] = 1 if m < -1e-5 else 2
    return go


def paint(tris, size, kind="a"):
    """tris = [(material, L corners 0..1 v up, UV corners v up)] -> picture (linear, size x size x 3) with run-out edges"""
    from scipy import ndimage as nd
    go = _paint(); img = np.zeros((size, size, 3), np.float32); hit = np.zeros((size, size), np.uint8); by = {}
    for m, l, u in tris: by.setdefault(base_name(m), []).append((l, u))
    for m, q in by.items():
        l = np.concatenate([a for a, _ in q]).astype(np.float64); u = np.concatenate([b for _, b in q]).astype(np.float64); l = np.stack([l[..., 0] * size, (1 - l[..., 1]) * size], -1); Lv = tex(m, kind=kind); h, w = Lv[0].shape[:2]; ar = lambda t: np.abs((t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 1, 1] - t[:, 0, 1]) * (t[:, 2, 0] - t[:, 0, 0]))
        lv = np.clip(np.round(.5 * np.log2((ar(u) * w * h + 1e-9) / (ar(l) + 1e-9)) - .25), 0, len(Lv) - 1).astype(int)
        for k in np.unique(lv): j = lv == k; T = Lv[k]; H, W = T.shape[:2]; go(l[j], np.stack([u[j][..., 0] * W, (1 - u[j][..., 1]) * H], -1), img, hit, T, size)
    ix = nd.distance_transform_edt(hit == 0, return_distances=False, return_indices=True); return img[tuple(ix)]


def pose(path, turn=None, loc=(0, 0, 0), sc=1., mats=None):
    """a skinned raw glb in a pose. turn {bone: (x, y, z) degrees; x east, y forward (the figure looks to +y), z up} -> (list of Geo, joints)"""
    import json
    from human import rot
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; js = json.loads(b[20:20 + n]); off = 20 + n + 8; T = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}
    def acc(i): a = js["accessors"][i]; v = js["bufferViews"][a["bufferView"]]; t = T[a["componentType"]]; k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]; r = np.frombuffer(b, t, a["count"] * k, off + v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k); return r.astype(np.float64) / 255 if a.get("normalized") else r
    z = lambda a: np.stack([a[..., 0], -a[..., 2], a[..., 1]], -1); N = js["nodes"]; par = {c: i for i, q in enumerate(N) for c in q.get("children", [])}; sk = js["skins"][0]; jo = sk["joints"]; W = {}; rest = {}
    def at(i): 
        if i not in rest: rest[i] = z(np.array(N[i].get("translation", [0, 0, 0]), float)) + (at(par[i]) if i in par else 0)
        return rest[i]
    def mat(i):
        if i in W: return W[i]
        R = np.eye(4); q = (turn or {}).get(N[i].get("name")); 
        if q is not None: r = rot(q[:3]); R[:3, :3] = r; R[:3, 3] = at(i) - r @ at(i)
        W[i] = (mat(par[i]) @ R) if i in par else R; return W[i]
    M = np.stack([mat(i) for i in jo]); o = []
    for nd in N:
        if "mesh" not in nd or "skin" not in nd: continue
        for p in js["meshes"][nd["mesh"]]["primitives"]:
            a = p["attributes"]; V = z(acc(a["POSITION"]).astype(float)); w = acc(a["WEIGHTS_0"]).astype(float); w /= w.sum(1, keepdims=True); A_ = np.einsum("vk,vkij->vij", w, M[acc(a["JOINTS_0"])]); V = np.einsum("vij,vj->vi", A_[:, :3, :3], V) + A_[:, :3, 3]; u = acc(a["TEXCOORD_0"]).astype(float); m = js["materials"][p["material"]]["name"]
            if mats and mats.get(m, 1) is None: continue
            g = Geo(V * sc + np.asarray(loc), acc(p["indices"]).reshape(-1, 3).astype(np.int64), np.stack([u[:, 0], 1 - u[:, 1]], -1), (mats or {}).get(m, m), 60.); o.append(g)
    J = {N[i]["name"]: ((mat(i) @ np.r_[at(i), 1])[:3]) * sc + np.asarray(loc) for i in jo}; return o, J
