"""The house in the Owner's chest: the middle of the real front, small, as an object of its own; one picture for everything (taken in the game by ortho.mjs, so it has its own light).
    node tools/art/ortho.mjs facade RAW/own/front.f32 -7,7,-1.45,20.6 1344x2116      then      python chest.py OUT [tex]   (OUT/chest.glb, only to look at; owner.py uses house())
House metres: x east, y north (the front looks to -y), z up. Sheet own_house: colour = light of the house, alpha = window. Right strip: the small man who waves."""
import sys, os, json, struct, numpy as np
from kit import *
import room as RM
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
TEX = os.environ.get("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex"); RAW = os.environ.get("RAWDIR", "/tmp/claude-0/s/544605272764/scratchpad/raw")
X0, X1, Z0, Z1 = -7., 7., -1.45, 20.6; PW, PH = 1344, 2116; SU = .93; MW, MH = 1.02, 2.26                          # the picture; how much of the sheet it gets; the small man's part (metres)
uv_house = lambda V: np.stack([(V[:, 0] - X0) / (X1 - X0) * SU, (V[:, 2] - Z0) / (Z1 - Z0)], 1)
KEEP = dict(wall=(9000, {}), frames=(2400, {}), door_top=(260, {}), porch=(1500, {}), columns=(2300, {}), balcony=(5600, {}), steps=(420, {}), hedge=(340, {}), iron=(560, {}), lamps=(120, {}), roof=(120, {}), crest=(1300, {}), chimney=(200, {}))


def read(path):
    """raw glb of a place -> {node: [(material, V in house metres, F)]}"""
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); off = 20 + n + 8; T = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4); o = {}
    def acc(i): a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; return np.frombuffer(b, T[a["componentType"]], a["count"] * K[a["type"]], off + v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(a["count"], -1)
    for nd_ in j["nodes"]:
        for p in j["meshes"][nd_["mesh"]]["primitives"] if "mesh" in nd_ else []: V = acc(p["attributes"]["POSITION"]).astype(float) + nd_.get("translation", [0, 0, 0]); o.setdefault(nd_["name"], []).append((j["materials"][p["material"]]["name"], np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1), acc(p["indices"]).reshape(-1, 3).astype(int)))
    return o


def trim(g, ax, v, side):
    """cut off what lies beyond v on an axis (side +1: keep the smaller values)"""
    if not len(g.F): return g
    s = (v - g.V[:, ax]) * side; F = g.F; n = s[F] >= 0; full = n.all(1); mix = n.any(1) & ~full; V, U, T = list(g.V), list(g.UV), []
    for f in F[mix]:
        o = []
        for i in range(3):
            a, b = f[i], f[(i + 1) % 3]
            if s[a] >= 0: o.append(a)
            if (s[a] >= 0) != (s[b] >= 0): t = s[a] / (s[a] - s[b]); V.append(V[a] * (1 - t) + V[b] * t); U.append(U[a] * (1 - t) + U[b] * t); o.append(len(V) - 1)
        T += [[o[0], o[i], o[i + 1]] for i in range(1, len(o) - 1)]
    return Geo(np.array(V), np.r_[F[full], np.array(T, int).reshape(-1, 3)], np.array(U), str(g.M[0]), 40.)


def windows(H):
    """lit places of the front -> rectangles x0 x1 z0 z1, big ones first"""
    o = []
    for n in ("glow_c0", "glow_c1", "glow_top", "glow_door"):
        for _, V, F in H[n]:
            from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; w = np.unique(np.round(V * 200), axis=0, return_inverse=True)[1].ravel(); l = connected_components(coo_matrix((np.ones(3 * len(F)), (w[F].ravel(), w[np.roll(F, 1, 1)].ravel())), shape=(w.max() + 1,) * 2), False)[1][w[F[:, 0]]]
            for i in np.unique(l): p = V[F[l == i]].reshape(-1, 3); a, b = p.min(0), p.max(0); o.append([a[0], b[0], a[2], b[2]]) if a[0] > X0 and b[0] < X1 else None
    r = []
    for q in o:                                                                          # panes of one window belong together
        for k in r:
            if q[0] < k[1] + .25 and q[1] > k[0] - .25 and q[2] < k[3] + .25 and q[3] > k[2] - .25: k[:] = [min(k[0], q[0]), max(k[1], q[1]), min(k[2], q[2]), max(k[3], q[3])]; break
        else: r.append(list(q))
    return sorted(r, key=lambda k: -(k[1] - k[0]) * (k[3] - k[2]))


def door():
    """the front door, shut: two leaves with panels (the real one belongs to another place of the game)"""
    g = []
    for s in (-1, 1):
        g.append(rbox(.985, .07, 3.10, .01, "oak").mv(s * .4975, -.02, 1.56))
        for z, h in ((.52, .72), (1.52, .98), (2.55, .78)): g.append(rbox(.62, .05, h, .02, "oak").mv(s * .4975, -.065, z))
        g.append(lathe([[0, -.05], [.045, -.03], [.05, 0], [.03, .03], [0, .035]], 10, "brass").rot("x", 90).mv(s * .10, -.12, 1.32))
    return merge(g)


def house(tex=True):
    """-> Geo of the front (material own_house, uv set), windows [[x0, x1, z0, z1], ...]"""
    import bpy
    H = read(f"{RAW}/facade.glb"); W = windows(H); gs = []
    for n, (tris, _) in KEEP.items():
        q = []
        for m, V, F in H[n]:
            if m in ("leafcard", "ivycard", "glass"): continue
            c = V[F].mean(1); f = (V[F][..., 0].min(1) < X1) & (V[F][..., 0].max(1) > X0) & (c[:, 2] > Z0 - .5) & (c[:, 1] < (6.5 if n in ("crest", "chimney", "roof") else 1.2)); u, i = np.unique(F[f], return_inverse=True)
            if not len(u): continue
            t = V[u][i.reshape(-1, 3)]; nn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-9)[:, None]; g = Geo(V[u], i.reshape(-1, 3)[nn[:, 1] < .35], np.zeros((len(u), 2)), "own_house", 40.)      # nobody sees it from behind
            for a, v, s in ((0, X1, 1), (0, X0, -1), (2, Z1, 1), (2, Z0, -1)): g = trim(g, a, v, s)
            if len(g.F): q.append(g)
        if not q: continue
        g = merge(q); k = len(g.F); g = less(g, tris) if k > tris else g; print(f"  {n}: {k} -> {len(g.F)}"); gs.append(g)
    d = door(); d.M[:] = "own_house"; gs.append(d); g = merge(gs); T = g.V[g.F]; nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-9)[:, None]; P = T.reshape(-1, 3); g = Geo(P, np.arange(len(P)).reshape(-1, 3), uv_house(P - np.repeat(nn * [.05, 0, .11], 3, 0)).astype(np.float32), "own_house", 42.)      # tops and sides take the colour of their own front, not of what stands behind their edge
    # behind every window a pane in one plane: that is where it glows
    p = []
    for a, b, c, e in W: p.append(quad([a - .10, .10, c - .10], [b + .10, .10, c - .10], [b + .10, .10, e + .10], [a - .10, .10, e + .10], "own_house", 1, 1))
    p = merge(p); p.V[:, 1] = -.30; p.UV = uv_house(p.V).astype(np.float32); return merge([g, p]), W


def man(up, arm):
    """Muskin, waving: his raw model in a pose, 1.78 m tall, looks to -y"""
    import mini as MI
    t = dict(armR=(0, 0, 0), armL=(4, -6, 0), foreL=(16, 0, 0), foreR=(0, 0, 0)); t.update(up); gs, J = MI.pose(arm, t); g = merge(gs); g.V = (g.V * [-1, -1, 1]).astype(np.float32); return g, J


HOLE = dict(a=.121, z0=1.050, z1=1.333, arc=.085); SCALE = .0166; DEEP = .62                                       # opening in his chest (before he is enlarged): half width, bottom, spring line, height of the arch; size of the house in it, how flat it is


def arch(d=0., n=30):
    """outline of the opening, d smaller all round: up the left side, over the arch, down the right, along the bottom"""
    a, z0, z1, h = HOLE["a"] - d, HOLE["z0"] + d, HOLE["z1"], HOLE["arc"] - d; t = np.linspace(np.pi, 0, n); s = np.linspace(z0, z1, 16)[:-1]; b = np.linspace(a, -a, 16)[1:-1]; return np.r_[np.c_[0 * s - a, s], np.c_[a * np.cos(t), z1 + h * np.sin(t)], np.c_[0 * s + a, s[::-1]], np.c_[b, 0 * b + z0]]


def inside(body):
    """what is under the coat: no chest but a padded wall of leather with an arched opening, and in it the house. body: his body, not yet enlarged -> {name: Geo}, windows in his own metres [[x0, x1, z0, z1, y], ...]"""
    import human as H, tailor as T
    from kit import grid_faces, tube
    from people import girth
    ay = .012; zz = np.linspace(.90, 1.52, 33); arm = body.W[:, T.ARM].sum(1) if body.W.shape[1] <= len(H.BONES) else 0 * body.V[:, 0]; V = body.V[arm < .35]; an = np.arctan2(V[:, 0], V[:, 1] - ay); r = np.hypot(V[:, 0], V[:, 1] - ay); fs = np.linspace(-np.pi, np.pi, 73); R = np.zeros((len(zz), 72))
    for i, z in enumerate(zz): m = np.abs(V[:, 2] - z) < .016; g = np.zeros(72); np.maximum.at(g, ((an[m] + np.pi) / (2 * np.pi) * 72).astype(int) % 72, r[m]); k = g > 0; R[i] = np.interp(np.arange(72), np.flatnonzero(k), g[k], period=72)
    R = nd.gaussian_filter(R, (1.6, 2.2), mode=("nearest", "wrap")); rad = lambda f, z: nd.map_coordinates(np.c_[R, R[:, :1]], [np.interp(z, zz, np.arange(len(zz))), (np.asarray(f) + np.pi) / (2 * np.pi) * 72 - .5], order=1, mode="nearest"); on = lambda f, z, e=0.: np.stack([(rad(f, z) + e) * np.sin(f), ay + (rad(f, z) + e) * np.cos(f), z], -1)
    def flat(p):
        """(x, z) on his front -> angle"""
        f = np.arcsin(np.clip(p[:, 0] / .16, -1, 1))
        for _ in range(12): f = np.arcsin(np.clip(p[:, 0] / rad(f, p[:, 1]), -.999, .999))
        return f
    ci = arch(); n = len(ci); fi = flat(ci); lim = np.radians(86); c = np.array([0, (HOLE["z0"] + HOLE["z1"] + HOLE["arc"]) / 2]); q = np.stack([fi, ci[:, 1]], 1); d = q - c; hi, lo = np.where(d[:, 1] > 0, 1.500 - c[1], c[1] - .925), None; t = np.minimum(lim / np.maximum(np.abs(d[:, 0]), 1e-6), hi / np.maximum(np.abs(d[:, 1]), 1e-6)); qo = c + d * t[:, None]; g = []; loop = lambda a: np.concatenate([a, a[:, :1]], 1); us = np.linspace(0, 1, 13)
    P = np.stack([on(*(q * (1 - u) + qo * u).T, e=-.010 + .002 * np.exp(-(u / .10) ** 2)) for u in us]); W = loop(P); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(W[0], axis=0), axis=1))]; g.append(GUfix(Geo(W, grid_faces(*W.shape[:2]), np.stack([np.broadcast_to(s, W.shape[:2]), np.broadcast_to(us[:, None] * .12, W.shape[:2])], -1) / .12, "own_chest", 50), lambda m: m * [0, 0, 1] + [0, ay - .3, 0]))
    rim = on(fi, ci[:, 1], -.0085); back = -.092; o = []
    for u, k in ((0, 0.), (.25, .004), (.6, .010), (1., .016)): e = arch(k); o.append(np.c_[e[:, 0], rim[:, 1] * (1 - u) + back * u, e[:, 1]])
    W = loop(np.stack(o)); mid = np.array([0, 0, c[1]]); g.append(GUfix(Geo(W, grid_faces(*W.shape[:2]), np.stack([np.broadcast_to(s, W.shape[:2]), np.broadcast_to(np.array([0, .05, .13, .22])[:, None], W.shape[:2])], -1) / .12, "own_chest", 50), lambda m: m * [0, 1, 0] + mid).flip())
    import mapbox_earcut as ec
    e = arch(.0155); f = np.asarray(ec.triangulate_float64(e.astype(np.float64), np.array([len(e)], np.uint32))).reshape(-1, 3); b = GUfix(Geo(np.c_[e[:, 0], 0 * e[:, 0] + back, e[:, 1]], f, e / .12, "own_chest", 30), lambda m: m - [0, 1, 0]); g.append(b); W = np.r_[rim, rim[:1]]; edge = merge([tube(W + [0, .0015, 0], .0042, 8, "brass", caps=False), tube(np.r_[on(flat(arch(-.010)), arch(-.010)[:, 1], -.0085), on(flat(arch(-.010)), arch(-.010)[:, 1], -.0085)[:1]], .0016, 6, "brass", caps=False)])
    # the house: its lowest step just behind the rim
    hs, win = house(); y1 = rim[:, 1].min() - .010; to = lambda p: np.stack([-p[:, 0] * SCALE, y1 - (p[:, 1] + 6.25) * SCALE * DEEP, HOLE["z0"] + .004 + (p[:, 2] - Z0) * SCALE], 1); hs.V = to(hs.V).astype(np.float32); y = to(np.array([[0, -.30, 0]]))[0, 1]; win = [[-b * SCALE, -a * SCALE, to(np.array([[0, 0, c_]]))[0, 2], to(np.array([[0, 0, e_]]))[0, 2], y] for a, b, c_, e_ in win]; return dict(own_chest=merge(g), brass=edge, own_house=hs), win, to


def GUfix(g, axis):
    """triangles turned so that they look away from axis(places)"""
    t = g.V[g.F]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); m = t.mean(1); s = (n * (m - axis(m))).sum(); g.F = g.F if s > 0 else g.F[:, ::-1]; return g


def small_man(tris=2400):
    """Muskin on the balcony, waving with his whole arm. House metres, looks to -y, his feet at 0. -> V, F, UV on the sheet, the way to the other pose, the strip for sheet()"""
    import mini as MI, tailor as T
    src = next(p for p in (f"{RAW}/double.glb", f"{RAW}/quick/double.glb") if os.path.exists(p)); base = dict(armR=(-6, 6, 0), foreR=(12, 0, 0), head=(5, 0, 0), neck=(4, 0, 0)); q = []
    for a in (-1, 1): q.append(MI.pose(src, {**base, "armL": (10, 118 + 9 * a, 0), "foreL": (0, 8 + 26 * a, 0), "chest": (0, 3 * a, 0)})[0])
    A, B = (merge([g.copy() for g in k]) for k in q); names = [str(g.M[0]) for g in q[0]]; who = np.repeat(np.arange(len(names)), [len(g.F) for g in q[0]])
    for g in (A, B): g.V = (g.V * [-1, -1, 1]).astype(np.float32)
    w0 = int(round(1024 * SU)) + 4; w = 1024 - w0; h = int(round(w * MH / MW)); x0 = A.V[:, 0].min() - .02; uv01 = lambda V: np.stack([(V[:, 0] - x0) / MW, 1 - (MH - .02 - V[:, 2]) / MH], 1); S = 4; o = np.argsort(-A.V[A.F].mean(1)[:, 1]); f, b, d = T.raster(A.F[o], uv01(A.V), w * S, h * S); f = o[f]; u = (A.UV[A.F[f]] * b[..., None]).sum(-2); im = np.zeros((h * S, w * S, 3), np.float32)
    for i, n in enumerate(names):
        m = who[f] == i; p = f"{TEX}/{n}_a.png"
        if m.any() and os.path.exists(p): t_ = np.asarray(Image.open(p).convert("RGB").resize((512, 512), Image.LANCZOS), np.float32); im[m] = np.stack([nd.map_coordinates(t_[..., k], [((1 - u[m][:, 1]) % 1) * 511, (u[m][:, 0] % 1) * 511], order=1) for k in range(3)], 1)
    st = np.asarray(Image.fromarray(np.clip(im * 1.15 + 6, 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS)); strip = np.zeros((1024, w, 4), np.uint8); strip[:h, :, :3] = st; strip[h:, :, :3] = st.reshape(-1, 3).mean(0); g = A.copy(); g.M[:] = "own_man"; g.UV = uv01(g.V).astype(np.float32); g = less(g, tris); i = cKDTree(A.V).query(g.V)[1]; dV = (B.V - A.V)[i]; U = uv01(g.V); U = np.stack([(w0 + np.clip(U[:, 0], .01, .99) * w) / 1024, 1 - (1 - np.clip(U[:, 1], .005, .995)) * h / 1024], 1); print("  small man:", len(g.F), "triangles, picture", w, "x", h, "reaches", np.round(g.V.min(0), 2), np.round(g.V.max(0), 2)); return g.V, g.F, U, dV, strip


def sheet(W, extra=None):
    """the picture as colour (gamma) with the windows in alpha"""
    a = np.fromfile(f"{RAW}/own/front.f32", "<f4").reshape(PH, PW, 4)[..., :3]; a = np.nan_to_num(np.clip(a, 0, None)); lum = a @ np.array([.2126, .7152, .0722]); k = .30 / np.percentile(lum[lum > 1e-3], 70); C = 1 - np.exp(-a * k); xs = X0 + (np.arange(PW) + .5) / PW * (X1 - X0); zs = Z1 - (np.arange(PH) + .5) / PH * (Z1 - Z0); XX, ZZ = np.meshgrid(xs, zs); m = np.zeros((PH, PW))
    for x0, x1, z0, z1 in W: m = np.maximum(m, ((XX > x0 - .05) & (XX < x1 + .05) & (ZZ > z0 - .05) & (ZZ < z1 + .05)) * np.clip((lum - .10) / .10, 0, 1))
    # the front door: dark oak, a little light from the lantern above
    dr = (np.abs(XX) < 1.0) & (ZZ > .02) & (ZZ < 3.12); u = np.abs(XX); pan = np.zeros_like(u)
    for z, h in ((.52, .72), (1.52, .98), (2.55, .78)): d = np.maximum(np.abs(u - .4975) - .31, np.abs(ZZ - z) - h / 2); pan = np.maximum(pan, np.exp(-(d / .022) ** 2)); 
    r = np.random.default_rng(3); gr = nd.gaussian_filter(r.normal(size=u.shape), (40, 1.2)); gr /= gr.std(); lit = np.clip(.25 + .75 * (np.clip(ZZ, 0, None) / 3.1) ** 1.5, 0, 1); oak = np.array([.085, .036, .016]) * ((1 + .16 * gr) * lit * (1 - .55 * pan) * (1 - .85 * np.exp(-(u / .012) ** 2)))[..., None]; kn = np.hypot(u - .10, ZZ - 1.32) < .05; oak = np.where(kn[..., None], np.array([.42, .27, .09]) * lit[..., None], oak); C = np.where(dr[..., None], oak, C)
    im = np.dstack([np.where(C < .0031308, C * 12.92, 1.055 * np.clip(C, 1e-9, None) ** (1 / 2.4) - .055), m]); w = int(round(1024 * SU)); q = np.dstack([np.asarray(Image.fromarray(np.clip(im[..., i] * 255 + .5, 0, 255).astype(np.uint8)).resize((w, 1024), Image.LANCZOS)) for i in range(4)]); o = np.zeros((1024, 1024, 4), np.uint8); o[:, :w] = q; o[:, w:, :3] = 20
    if extra is not None: o[:, w + 4:] = extra[:, :1024 - w - 4]
    Image.fromarray(o, "RGBA").save(f"{TEX}/own_house_a.png"); g = nd.gaussian_filter(im[..., :3].mean(-1), 1.2); g = np.asarray(Image.fromarray(g.astype(np.float32)).resize((w, 1024), Image.LANCZOS)); g = np.pad(g, ((0, 0), (0, 1024 - w)), mode="edge"); gy, gx = np.gradient(g); n = np.dstack([-gx * 3.0, gy * 3.0, np.ones_like(g)]); n /= np.linalg.norm(n, axis=-1, keepdims=True); Image.fromarray(((n * .5 + .5) * 255 + .5).astype(np.uint8)).save(f"{TEX}/own_house_n.png"); Image.fromarray(np.dstack([np.full((1024, 1024), 255), np.where(o[..., 3] > 60, 40, 205), np.zeros((1024, 1024))]).astype(np.uint8)).save(f"{TEX}/own_house_r.png")


if __name__ == "__main__":
    out = sys.argv[1]; g, W = house(); print(len(g.F), "triangles;", len(W), "windows", [[round(float(x), 2) for x in w] for w in W]); m = small_man(); sheet(W, m[4]) if "tex" in sys.argv else None; q = RM.weld(g); os.makedirs(out, exist_ok=True)
    RM.write_glb(f"{out}/chest.glb", [dict(node="house", mat="own_house", idx=q["F"], attr=dict(POSITION=np.stack([q["P"][:, 0], q["P"][:, 2], -q["P"][:, 1]], 1).astype(np.float32), NORMAL=np.stack([q["N"][:, 0], q["N"][:, 2], -q["N"][:, 1]], 1).astype(np.float32), TEXCOORD_0=np.stack([q["UV"][:, 0], 1 - q["UV"][:, 1]], 1).astype(np.float32))), dict(node="man", mat="own_house", idx=m[1], attr=dict(POSITION=np.stack([m[0][:, 0], m[0][:, 2] + 5.25, -(m[0][:, 1] - 1.75)], 1).astype(np.float32), TEXCOORD_0=np.stack([m[2][:, 0], 1 - m[2][:, 1]], 1).astype(np.float32)))], dict(name="chest", windows=[[round(float(x), 3) for x in w] for w in W]))
