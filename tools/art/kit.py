"""Geometry kit. Everything is plain numpy: swept mouldings, lathes, rounded boxes, raised panels, carved relief.
Units are metres, Z up (converted to three.js Y up on export). UVs are in metres / tile size of the material."""
import numpy as np

TILE = dict(stonecut=1.6, paint_old=1.0, flag=2.0, hedge=1.1, oak_dark=1.2, oak_floor=2.0, damask_teal=1.95, damask_red=1.95, damask_cream=1.95, marble_floor=1.8, marble=1.5, marble_black=1.5, plaster=2.2, lath=1.5,
            wood_raw=1.0, leaves_m=1.2, limestone=1.8, slate=2.4, cobble=2.6, ground=3.0, asphalt=3.0, leaves=.9, bark=1.0, brass=.5, iron=.6, linen=1.0, velvet=.8,
            leather=.7, runner=1.6, metal_car=1.6, metal_red=1.2, metal_white=1.2, coat=.8, suit=.8)
TILE.update(wp_bed=1.35, wp_bed_old=1.35, wp_hall=1.6, wp_hall_old=1.6, wp_suite=1.3, wp_lounge=1.25, wp_lounge_old=1.25, wp_dining=1.0, wp_library=1.1, wp_landing=1.4, wp_cinema=1.4, wp_smoke=1.0, cp_gold=1.4, cp_gold_d=1.4, crypt=2.4, cslab=2.6, cstone=1.6, planks_d=2.0, cwall=2.4, cp_rose=1.3, cp_white=1.4, silk_gold=0.9, silk_blue=1.3, silk_green=1.3, silk_red=1.0, velvet_cut=1.3, flock_red=1.15, mahog=1.2, walnut=1.2, ebony=1.2, oak_h=1.2, paintwood=1.2, parquet=1.68, parquet_old=1.68, planks=2.0, plaster_g=1.6, plaster_d=1.6, plaster_n=1.6, gilt=0.5, silver_p=0.5, marble_top=1.2, bricks=1.3, slab=1.8, tile_terra=1.6, sheet_w=0.8, velvet_g=0.7, velvet_r=0.7, velvet_b=0.7, knit=0.5, carpet_w=0.8, lawn=2.0, mud=2.2, sand=2.4, pave=2.0, rock=1.6, trail=2.2, wall_nursery=1.1)
TILE.update(pl_r=1.0, pl_y=1.0, pl_b=1.0, pl_g=1.0, pl_w=1.0, con_b=1.6, con_p=1.6, con_y=1.6, con_w=1.6, mudcrack=2.4, flagst=1.6, tin=1.0, clay=.6, plaster_o=1.6, mud_d=2.2, wallart=1.0, wild=2.2, litter=2.0, fair=1.0, chalk=1.0, treadp=0.8, pw_r=1.0, pw_y=1.0, pw_b=1.0, pw_g=1.0, pw_w=1.0, chute=1.0, rope=.088, lf_oak=1.0, lf_pine=1.0, lf_bush=1.0, weeds=1.0, bk_oak=1.0, bk_pine=1.0, mrock=1.0)   # playground and plants


class Geo:
    """triangle soup with per face material. V,UV,F. LM = lightmap chart uv in metres, chart id per vertex (-1 = vertex baked)"""
    def __init__(s, V, F, UV, mat="oak_dark", crease=38):
        s.V = np.asarray(V, np.float32).reshape(-1, 3); s.F = np.asarray(F, np.int32).reshape(-1, 3)
        s.UV = np.asarray(UV, np.float32).reshape(-1, 2)
        s.M = np.array([mat] * len(s.F), dtype=object); s.L = np.zeros((len(s.V), 2), np.float32); s.C = np.full(len(s.V), -1, np.int32)
        s.crease = crease

    def copy(s):
        g = Geo.__new__(Geo); g.__dict__.update({k: (v.copy() if hasattr(v, "copy") else v) for k, v in s.__dict__.items()}); return g

    N = None                                                                          # own normals per vertex (scanned models bring theirs); zero = work them out from the faces

    def mv(s, x=0, y=0, z=0):
        s.V = s.V + np.array([x, y, z], np.float32); return s

    def sc(s, x=1, y=None, z=None):
        y = x if y is None else y; z = x if z is None else z
        s.V = s.V * np.array([x, y, z], np.float32)
        if s.N is not None: n = s.N / np.array([x, y, z], np.float32); s.N = (n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12) * (np.linalg.norm(s.N, axis=1)[:, None] > .5)).astype(np.float32)
        if x * y * z < 0: s.F = s.F[:, ::-1]
        return s

    def rot(s, ax, deg):
        a = np.radians(deg); c, n = np.cos(a), np.sin(a)
        R = {"x": [[1, 0, 0], [0, c, -n], [0, n, c]], "y": [[c, 0, n], [0, 1, 0], [-n, 0, c]], "z": [[c, -n, 0], [n, c, 0], [0, 0, 1]]}[ax]
        s.V = s.V @ np.array(R, np.float32).T
        if s.N is not None: s.N = s.N @ np.array(R, np.float32).T
        return s

    def mat(s, m):
        s.M[:] = m; return s

    def uvs(s, k, off=(0, 0)):
        s.UV = s.UV * k + np.array(off, np.float32); return s

    def chart(s, cid, fn):
        """fn(V)->(n,2) metres"""
        s.L = fn(s.V).astype(np.float32); s.C[:] = cid; return s

    def keep(s, m):
        s.crease = np.broadcast_to(s.crease, (len(s.F),))[m]; s.F = s.F[m]; s.M = s.M[m]; return s

    def flip(s):
        s.F = s.F[:, ::-1]
        if s.N is not None: s.N = -s.N
        return s

    @property
    def tris(s): return len(s.F)


def merge(gs):
    gs = [g for g in gs if g is not None and len(g.F)]
    o = Geo.__new__(Geo); n = np.cumsum([0] + [len(g.V) for g in gs])
    o.V = np.concatenate([g.V for g in gs]); o.UV = np.concatenate([g.UV for g in gs]); o.L = np.concatenate([g.L for g in gs]); o.C = np.concatenate([g.C for g in gs])
    o.F = np.concatenate([g.F + k for g, k in zip(gs, n)]); o.M = np.concatenate([g.M for g in gs])
    o.crease = np.concatenate([np.broadcast_to(g.crease, (len(g.F),)) for g in gs])
    if any(g.N is not None for g in gs): o.N = np.concatenate([np.zeros((len(g.V), 3), np.float32) if g.N is None else g.N for g in gs])
    return o


def fine(g, m=.24):
    """cut long triangles (longest edge first) so that light per vertex has somewhere to live"""
    V, F, UV, M, C = g.V.astype(np.float64), np.asarray(g.F), g.UV.astype(np.float64), np.array(g.M), np.array(np.broadcast_to(g.crease, (len(g.F),))); N = None if g.N is None else g.N.astype(np.float64)
    for _ in range(14):
        P = V[F]; e = np.stack([np.linalg.norm(P[:, (k + 1) % 3] - P[:, k], axis=1) for k in range(3)], 1); k = e.argmax(1); do = e[np.arange(len(F)), k] > m
        if not do.any(): break
        i = np.where(do)[0]; a, b, c = F[i, k[i]], F[i, (k[i] + 1) % 3], F[i, (k[i] + 2) % 3]; key = np.sort(np.stack([a, b], 1), 1); u, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); n = len(V) + inv
        N = None if N is None else np.r_[N, N[u].mean(1)]; V = np.r_[V, V[u].mean(1)]; UV = np.r_[UV, UV[u].mean(1)]; F = np.r_[F[~do], np.stack([a, n, c], 1), np.stack([n, b, c], 1)]; M = np.r_[M[~do], M[i], M[i]]; C = np.r_[C[~do], C[i], C[i]]
    o = Geo(V, F, UV); o.M = M; o.crease = C
    if N is not None: o.N = (N / (np.linalg.norm(N, axis=1)[:, None] + 1e-12) * (np.linalg.norm(N, axis=1)[:, None] > .3)).astype(np.float32)
    return o


def less(g, n):
    """fewer triangles (about n), same outline, uv seams stay (Blender collapse)"""
    if len(g.F) <= n: return g
    import bpy
    from room import weld
    o = []
    for m in dict.fromkeys(g.M.tolist()):
        h = g.copy(); h.keep(g.M == m); w = weld(h); me = bpy.data.meshes.new("less"); me.from_pydata([tuple(map(float, v)) for v in w["P"]], [], [tuple(map(int, f)) for f in w["F"]]); uv = me.uv_layers.new(); uv.data.foreach_set("uv", w["UV"][w["F"]].astype(np.float32).ravel()); ob = bpy.data.objects.new("less", me); bpy.context.scene.collection.objects.link(ob); d = ob.modifiers.new("d", "DECIMATE"); d.ratio = n / len(g.F); d.delimit = {"UV"}; q = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); q.calc_loop_triangles(); T = len(q.loop_triangles); li = np.zeros(T * 3, np.int32); q.loop_triangles.foreach_get("loops", li); vi = np.zeros(len(q.loops), np.int32); q.loops.foreach_get("vertex_index", vi); V = np.zeros(len(q.vertices) * 3, np.float32); q.vertices.foreach_get("co", V); U = np.zeros(len(q.loops) * 2, np.float32); q.uv_layers[0].data.foreach_get("uv", U); V, U = V.reshape(-1, 3), U.reshape(-1, 2)
        o.append(Geo(V[vi[li]], np.arange(T * 3).reshape(-1, 3), U[li], m, float(np.max(np.broadcast_to(h.crease, (len(h.F),)))))); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    return merge(o)


def grid_faces(nu, nv, closeu=False, closev=False):
    u = np.arange(nu if closeu else nu - 1); v = np.arange(nv if closev else nv - 1)
    U, Vv = np.meshgrid(u, v, indexing="ij"); a = U * nv + Vv; b = ((U + 1) % nu) * nv + Vv; c = ((U + 1) % nu) * nv + (Vv + 1) % nv; d = U * nv + (Vv + 1) % nv
    a, b, c, d = (q.ravel() for q in (a, b, c, d))
    return np.concatenate([np.stack([a, b, c], -1), np.stack([a, c, d], -1)])


def _pt(p):
    return np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]


def sweep(prof, path, mat="oak_dark", up=(0, 0, 1), closed=False, uvs=None, close_prof=False, caps=False, ulen=None):
    """prof (k,2): x = outwards (side), y = up. path (n,3). Mitred at corners. UV: u across, v along (grain runs along)."""
    prof = np.asarray(prof, float); path = np.asarray(path, float); n, k = len(path), len(prof); up = np.asarray(up, float)
    if close_prof: prof = np.r_[prof, prof[:1]]; k += 1
    d = np.diff(np.r_[path, path[:1]] if closed else path, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-12
    V = np.zeros((n, k, 3))
    for i in range(n):
        a = d[i - 1] if (closed or i > 0) else d[0]; b = d[i] if (closed or i < n - 1) else d[-1]
        sa, sb = np.cross(a, up), np.cross(b, up); sa /= np.linalg.norm(sa) + 1e-12; sb /= np.linalg.norm(sb) + 1e-12
        m = sa + sb; m /= np.linalg.norm(m) + 1e-12; m /= max(.25, m @ sa)
        ua, ub = np.cross(sa, a), np.cross(sb, b); mu = ua + ub; mu /= np.linalg.norm(mu) + 1e-12; mu /= max(.25, mu @ ua)
        V[i] = path[i] + prof[:, :1] * m + prof[:, 1:] * mu
    t = _pt(np.r_[path, path[:1]] if closed else path); w = _pt(prof); T = uvs or TILE.get(mat, 1.0)
    if closed:
        V = np.concatenate([V, V[:1]]); n += 1
    UV = np.stack(np.broadcast_arrays((w / T if ulen is None else w / w[-1] * ulen)[None, :], (t / T)[:, None]), -1)
    g = Geo(V, grid_faces(n, k), UV, mat)
    if caps and not closed:
        for e, fl in ((0, False), (n - 1, True)):
            f = np.stack([np.zeros(k - 2, int), np.arange(1, k - 1), np.arange(2, k)], -1)
            g = merge([g, Geo(V[e], f[:, ::-1] if fl else f, prof / T, mat)])
    return g


def lathe(prof, seg=24, mat="brass", arcdeg=360, uvs=None):
    """prof (k,2) radius,z from bottom to top"""
    p = np.asarray(prof, float); a = np.linspace(0, np.radians(arcdeg), seg + 1); T = uvs or TILE.get(mat, .5)
    V = np.stack([p[None, :, 0] * np.cos(a)[:, None], p[None, :, 0] * np.sin(a)[:, None], np.broadcast_to(p[None, :, 1], (seg + 1, len(p)))], -1)
    w = _pt(p); r = max(p[:, 0].max(), 1e-3); UV = np.stack(np.broadcast_arrays((a * r / T)[:, None], (w / T)[None]), -1)
    return Geo(V, grid_faces(seg + 1, len(p)), UV, mat)


def tube(path, r, seg=10, mat="iron", closed=False, uvs=None, caps=True):
    """round tube, parallel transport frame. r scalar or per point"""
    P = np.asarray(path, float); n = len(P); r = np.broadcast_to(np.asarray(r, float), (n,)); T = uvs or TILE.get(mat, .5)
    t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-12
    u = np.cross(t[0], [0, 0, 1.0]); u = np.cross(t[0], [1.0, 0, 0]) if np.linalg.norm(u) < .1 else u; u /= np.linalg.norm(u)
    a = np.linspace(0, 2 * np.pi, seg + 1); V = np.zeros((n, seg + 1, 3))
    for i in range(n):
        u = u - t[i] * (u @ t[i]); u /= np.linalg.norm(u); w = np.cross(t[i], u)
        V[i] = P[i] + r[i] * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w)
    L = _pt(P); UV = np.stack(np.broadcast_arrays((a * r.max() / T)[None], (L / T)[:, None]), -1)
    g = [Geo(V, grid_faces(n, seg + 1), UV, mat)]
    if caps and not closed:
        for e, s in ((0, 1), (n - 1, -1)):
            f = np.stack([np.zeros(seg - 2, int), np.arange(1, seg - 1), np.arange(2, seg)], -1); g.append(Geo(V[e][:seg], f[:, ::s], np.stack([np.cos(a), np.sin(a)], -1)[:seg] * r[e] / T, mat))
    return merge(g).flip()


def rbox(sx, sy, sz, b=.004, mat="oak_dark", grain="z", uvs=None, open_=""):
    """box centred on origin, chamfered edges (44 tris) shaded round by area weighted normals. open_: faces to drop, e.g. '-z'"""
    h = np.array([sx, sy, sz], float) / 2; b = min(b, h.min() * .95); T = uvs or TILE.get(mat, 1.0); g_ = "xyz".index(grain)
    rng = np.random.default_rng(int((sx * 7919 + sy * 104729 + sz * 1299709) * 1000) % 2**32); off = rng.random(2) * 3
    vid = {}; V = []
    for d in range(3):
        for sg in np.ndindex(2, 2, 2):
            q = np.array(sg) * 2 - 1; p = q * (h - b); p[d] = q[d] * h[d]; vid[(d,) + tuple(sg)] = len(V); V.append(p)
    V = np.array(V); F = []; D = []
    def add(ids, n, d):
        p = V[ids]; c = np.cross(p[1] - p[0], p[2] - p[0]); ids = ids if c @ n > 0 else ids[::-1]
        for k in range(1, len(ids) - 1): F.append([ids[0], ids[k], ids[k + 1]]); D.append(d)
    for d in range(3):
        u, v = (d + 1) % 3, (d + 2) % 3
        for s in (0, 1):
            if ("-+"[s] + "xyz"[d]) in open_: continue
            def k(a, b_):
                t = [0, 0, 0]; t[d] = s; t[u] = a; t[v] = b_; return vid[(d,) + tuple(t)]
            n = np.zeros(3); n[d] = 2 * s - 1; add([k(0, 0), k(1, 0), k(1, 1), k(0, 1)], n, d)
        for s1 in (0, 1):
            for s2 in (0, 1):
                def k2(f, w):
                    t = [0, 0, 0]; t[u] = s1; t[v] = s2; t[d] = w; return vid[(f,) + tuple(t)]
                n = np.zeros(3); n[u] = 2 * s1 - 1; n[v] = 2 * s2 - 1; add([k2(u, 0), k2(u, 1), k2(v, 1), k2(v, 0)], n, u if u != g_ else v)
    for sg in np.ndindex(2, 2, 2):
        add([vid[(d,) + tuple(sg)] for d in range(3)], np.array(sg) * 2. - 1, 0)
    F, D = np.array(F), np.array(D); P = V[F]; uv = np.zeros((len(F), 3, 2))
    for d in range(3):
        o = [q for q in range(3) if q != d and q != g_][0] if d != g_ else (d + 1) % 3
        a_ = g_ if d != g_ else (d + 2) % 3
        m = D == d; uv[m, :, 0] = P[m][:, :, o] / T + off[0] + d * .37; uv[m, :, 1] = P[m][:, :, a_] / T + off[1]
    return Geo(P.reshape(-1, 3), np.arange(len(F) * 3).reshape(-1, 3), uv.reshape(-1, 2), mat, 60)


def quad(a, b, c, d, mat, nu=1, nv=1, uvs=None, off=(0, 0)):
    """a->b is U, a->d is V, in metres"""
    a, b, c, d = (np.asarray(q, float) for q in (a, b, c, d)); U, V = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing="ij"); U, V = U[..., None], V[..., None]
    P = (a * (1 - U) + b * U) * (1 - V) + (d * (1 - U) + c * U) * V; T = uvs or TILE.get(mat, 1.0)
    UV = np.concatenate([U * np.linalg.norm(b - a), V * np.linalg.norm(d - a)], -1) / T + np.array(off)
    return Geo(P, grid_faces(nu + 1, nv + 1), UV, mat)


def rings(rects, zs, mat, grain="v", uvs=None, off=(0, 0), cap=True):
    """nested rectangles (x0,y0,x1,y1) at depth z -> raised panel. Lies in XY, faces +Z. Mitred UVs along each side."""
    T = uvs or TILE.get(mat, 1.0); gs = []; off = np.asarray(off, float)
    cr = [np.array([[r[0], r[1]], [r[2], r[1]], [r[2], r[3]], [r[0], r[3]]], float) for r in rects]
    for i in range(len(rects) - 1):
        for k in range(4):
            a, b = cr[i][k], cr[i][(k + 1) % 4]; c, d = cr[i + 1][(k + 1) % 4], cr[i + 1][k]
            P = np.array([[*a, zs[i]], [*b, zs[i]], [*c, zs[i + 1]], [*d, zs[i + 1]]]); al = (b - a) / np.linalg.norm(b - a); pr = np.array([-al[1], al[0]])
            uv = np.stack([[q[:2] @ pr + zs[i] * .5 for q in P], [q[:2] @ al for q in P]], -1) / T + off + k * .13
            gs.append(Geo(P, [[0, 1, 2], [0, 2, 3]], uv, mat))
    if cap:
        r, z = rects[-1], zs[-1]; P = np.array([[r[0], r[1], z], [r[2], r[1], z], [r[2], r[3], z], [r[0], r[3], z]]); uv = P[:, :2] if grain == "v" else P[:, 1::-1]
        gs.append(Geo(P, [[0, 1, 2], [0, 2, 3]], uv / T + off + .5, mat))
    return merge(gs)


def raised_panel(x0, y0, x1, y1, mat="oak_dark", z=0.0, off=(0, 0), depth=.012, field=.05):
    """moulded recess with raised and fielded centre"""
    e = lambda q: (x0 + q, y0 + q, x1 - q, y1 - q)
    q = [0, .004, .010, .018, .026, .030, .034, .034 + field, .034 + field + .005]
    zz = [z, z + .006, z + .009, z + .004, z - depth * .6, z - depth, z - depth, z - depth * .05, z]
    return rings([e(v) for v in q], zz, mat, off=off)


def bezier(p, n=16):
    p = np.asarray(p, float); t = np.linspace(0, 1, n)[:, None]
    while len(p) > 1:
        p = [np.asarray(a) * (1 - t) + np.asarray(b) * t for a, b in zip(p[:-1], p[1:])]
    return p[0]


def catmull(p, n=8, closed=False):
    p = np.asarray(p, float); q = np.r_[p[-1:], p, p[:2]] if closed else np.r_[2 * p[:1] - p[1:2], p, 2 * p[-1:] - p[-2:-1]]; o = []; t = np.linspace(0, 1, n, endpoint=False)[:, None]
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    return np.concatenate(o + ([] if closed else [q[-2:-1]]))


def relief(w, h, H, depth, nx, ny, mat, base=0.0, mask=None, edge=None, uv01=True):
    """carved plate from a height map: XY plane, faces +Z, H sampled bilinearly"""
    from scipy.ndimage import map_coordinates
    U, V = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, ny + 1), indexing="ij"); hh, ww = H.shape
    Z = map_coordinates(H.astype(np.float32), [(1 - V) * (hh - 1), U * (ww - 1)], order=1) * depth + base
    P = np.stack([(U - .5) * w, (V - .5) * h, Z], -1); f = grid_faces(nx + 1, ny + 1)
    if mask is not None:
        m = map_coordinates(mask.astype(np.float32), [(1 - V) * (hh - 1), U * (ww - 1)], order=1).ravel(); f = f[m[f].max(1) > .15]
    return Geo(P, f, np.stack([U, V], -1), mat, 60)


# ---- profiles (x out, y up) -------------------------------------------------------------------------------------------------------------
def ogee(w, h, n=5):
    """S curve from (0,0) to (w,h)"""
    t = np.linspace(0, 1, n * 2); return np.stack([w * t, h * (t - np.sin(2 * np.pi * t) / (2 * np.pi) * .9)], -1)


SKIRT = np.array([[0, .24], [.006, .238], [.010, .230], [.012, .222], [.020, .214], [.024, .205], [.024, .198], [.026, .195], [.026, .016], [.024, .010], [.030, .008], [.036, .004], [.036, 0]])[::-1]
DADO = np.array([[0, -.075], [.010, -.072], [.014, -.066], [.018, -.050], [.030, -.040], [.040, -.034], [.046, -.026], [.052, -.022], [.056, -.014], [.056, -.004], [.052, 0], [0, .002]])
CORNICE = np.array([[0, -.46], [.012, -.455], [.016, -.445], [.016, -.425], [.026, -.415], [.030, -.40], [.030, -.30], [.040, -.292], [.052, -.275], [.072, -.26], [.090, -.235], [.100, -.205], [.104, -.180], [.118, -.176], [.118, -.160], [.130, -.150], [.165, -.140], [.195, -.120], [.214, -.090], [.222, -.055], [.236, -.050], [.240, -.045], [.240, -.012], [.236, -.006], [.236, 0]])
RAIL = np.array([[0, -.028], [.010, -.026], [.014, -.018], [.022, -.010], [.028, 0], [.026, .008], [.018, .014], [.012, .020], [.010, .026], [0, .028]])
CASING = np.array([[0, 0], [.004, .018], [.010, .024], [.018, .026], [.030, .024], [.036, .020], [.075, .022], [.085, .026], [.095, .034], [.110, .040], [.125, .040], [.135, .036], [.140, .028], [.140, 0]])


def corner_normals(V, F, crease):
    """area weighted normals, split where faces differ by more than crease degrees (per face array)"""
    key = np.round(V / 2e-5).astype(np.int64); _, pid = np.unique(key, axis=0, return_inverse=True); pid = pid.ravel()
    P = V[F]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); ar = np.linalg.norm(n, axis=1); un = n / (ar[:, None] + 1e-20)
    c = pid[F].ravel(); f = np.repeat(np.arange(len(F)), 3); o = np.argsort(c, kind="stable"); c, f, slot = c[o], f[o], o
    st = np.flatnonzero(np.r_[True, c[1:] != c[:-1]]); cnt = np.diff(np.r_[st, len(c)]); N = np.zeros((len(F) * 3, 3)); cc = np.cos(np.radians(np.broadcast_to(crease, (len(F),))))
    for k in np.unique(cnt):
        g = st[cnt == k][:, None] + np.arange(k)          # groups x k
        for part in np.array_split(g, max(1, len(g) * k * k // 4000000 + 1)):
            ff = f[part]; u = un[ff]; d = np.einsum("gid,gjd->gij", u, u); w = (d > np.minimum(cc[ff][:, :, None], cc[ff][:, None, :])) | np.eye(k, dtype=bool)
            N[slot[part].ravel()] = np.einsum("gij,gjd->gid", w * ar[ff][:, None, :], u).reshape(-1, 3)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-20
    return N.reshape(-1, 3, 3)
