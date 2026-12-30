"""People for 2:15 AM: faces, bodies, hands, skin, hair.  Base mesh and morph targets: MakeHuman core (CC0), everything else is made here.

    import human as H
    h = H.Human(gender=1, age=45, weight=.55, muscle=.4, height=1.74, seed=7)     # gender 1 man, 0 woman. seed = a different face
    h.V  (n,3) metres, feet on z=0, facing +Y, Z up, the person's left is -X      h.F (t,3)  h.UV  h.N  h.W (n,56)  h.J["handL"]
    h.expr["smile"] (n,3) offsets, names in EXPR       h.groups["eyeL"] -> rows of h.F     h.B = canonical point of every vertex
    head = H.part(h, "head")     # head | bust | handL | handR | torso | lower | body | eyes … a Mesh with the same fields; .src -> rows of h.V
    head = H.subdivide(head, 1)  # Catmull-Clark; keeps uv, weights, morphs
    head = H.decimate(head, 6000)  # vertices stay a subset, so uv borders, weights and morphs are exact
    H.posed(mesh, {"foreL": (0, 0, 40)}, morph={"jawOpen": .5})   # vertices after skinning, same rule as the game (degrees, body axes)
    a, n, r = H.skin(h, 2048)    # albedo sRGB, normal (GL), ORM as uint8 arrays;  H.save_tex(path, name, a, n, r)
    a, n, r = H.eye_maps()       # texture for the eye group
    hr = H.hair(h, "short")      # Mesh with alpha cards, weights and morphs
    H.export(path, {"person": [head, hr]})   # raw .glb with skeleton; then: node tools/pack.mjs raw.glb out.glb --skin
Command line:  python tools/art/human.py demo OUTDIR
Skeleton: BONES / PARENT, rest pose = MakeHuman base pose, no rest rotations (docs/CONTRACT.md)."""
import numpy as np, json, os, sys, functools, subprocess, tempfile, hashlib
from scipy import sparse as sp, ndimage as nd
import scipy.sparse.csgraph

ROOT = "/tmp/claude-0/s/544605272764/scratchpad"; SRC = os.environ.get("MHDATA", ROOT + "/dl")
CACHE = os.environ.get("HUMANCACHE", ROOT + "/work/F1/cache")

# ---------------------------------------------------------------- skeleton
_F = ("thumb", "index", "mid", "ring", "pinky")
BONES = ["root", "hips", "spine1", "spine2", "chest", "neck", "head", "jaw", "eyeL", "eyeR"]
PARENT = dict(root=None, hips="root", spine1="hips", spine2="spine1", chest="spine2", neck="chest", head="neck", jaw="head", eyeL="head", eyeR="head")
_MH = {"root": "hips", "spine05": "spine1", "spine04": "spine1", "spine03": "spine2", "spine02": "chest", "spine01": "chest", "neck01": "neck", "head": "head", "jaw": "jaw", "eye.L": "eyeL", "eye.R": "eyeR"}
_HEADOF = dict(hips="spine05", spine1="spine04", spine2="spine03", chest="spine02", neck="neck01", head="head", jaw="jaw", eyeL="eye.L", eyeR="eye.R")
for _s in "LR":
    for _a, _p, _m in (("clav", "chest", "clavicle"), ("arm", "clav", "upperarm01"), ("fore", "arm", "lowerarm01"), ("hand", "fore", "wrist"), ("thigh", "hips", "upperleg01"), ("shin", "thigh", "lowerleg01"), ("foot", "shin", "foot"), ("toe", "foot", "toe")):
        BONES.append(_a + _s); PARENT[_a + _s] = _p + ("" if _p in ("chest", "hips") else _s); _HEADOF[_a + _s] = f"{_m}.{_s}"; _MH[f"{_m}.{_s}"] = _a + _s
        if _a == "hand":
            for _i, _f in enumerate(_F):
                for _k in (1, 2, 3): BONES.append(f"{_f}{_s}{_k}"); PARENT[f"{_f}{_s}{_k}"] = f"{_f}{_s}{_k-1}" if _k > 1 else "hand" + _s; _HEADOF[f"{_f}{_s}{_k}"] = f"finger{_i+1}-{_k}.{_s}"; _MH[f"finger{_i+1}-{_k}.{_s}"] = f"{_f}{_s}{_k}"
    for _i in range(5): _MH[f"toe{_i+1}-1.{_s}"] = "toe" + _s
BI = {b: i for i, b in enumerate(BONES)}
EXPR = "blinkL blinkR wide smile smileL frown sneer browUp browDown jawOpen aa ee oh oo mm ff pucker scream cry".split()


# ---------------------------------------------------------------- source data
def _w(a): return np.stack([-a[..., 0], a[..., 2], a[..., 1]], -1) * .1          # MakeHuman (dm, y up, facing +z) -> metres, z up, facing +y


@functools.lru_cache(None)
def base():
    """arrays of the MakeHuman base mesh: V (19158,3) MakeHuman units, quads Q, uv index T, UV, face group name index, joints, weights on our bones"""
    j = json.load(open(f"{SRC}/mhd/package/public/data/models/human_full_size.json")); f = np.array(j["faces"], np.int64).reshape(-1, 10)
    nm = [m["DbgName"] for m in j["materials"]]; par = {b["name"]: b["parent"] for b in j["bones"]}; names = [b["name"] for b in j["bones"]]
    def ours(b):
        n = b.replace("____head", "")
        while n not in _MH:
            i = par[n + "____head"]
            if i < 0: return "hips"
            n = names[i].replace("____head", "")
        return _MH[n]
    mp = np.array([BI[ours(b)] if b.endswith("____head") else 0 for b in names]); si = np.array(j["skinIndices"]).reshape(-1, 4); sw = np.array(j["skinWeights"], np.float64).reshape(-1, 4)
    W = np.zeros((len(si), len(BONES))); np.add.at(W, (np.arange(len(si))[:, None], mp[si]), sw); W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    return dict(V=np.array(j["vertices"], np.float64).reshape(-1, 3), Q=f[:, 1:5], M=f[:, 5], T=f[:, 6:10], UV=np.array(j["uvs"][0], np.float64).reshape(-1, 2), names=nm, J=j["metadata"]["joint_pos_idxs"], W=W)


@functools.lru_cache(None)
def _npz(): return np.load(f"{SRC}/mhx/makehuman/data/targets.npz", allow_pickle=False)


@functools.lru_cache(None)
def target_names(): return frozenset(k[8:-6] for k in _npz().files if k.endswith(".index"))


@functools.lru_cache(600)
def target(name): z = _npz(); return z[f"targets/{name}.index"].astype(np.int64), z[f"targets/{name}.vector"].astype(np.float64) * 1e-3


_PAIRS = (("decr", "incr"), ("down", "up"), ("in", "out"), ("backward", "forward"), ("concave", "convex"), ("compress", "uncompress"))
def _resolve(name, w):
    """'nose/nose-hump', -.3 -> 'nose/nose-hump-decr', .3; names without l-/r- move both sides"""
    T = target_names(); g, n = name.split("/", 1); out = []
    for q in ([n] if name in T or any(f"{name}-{b}" in T for _, b in _PAIRS) else ["l-" + n, "r-" + n]):
        if f"{g}/{q}" in T: out.append((f"{g}/{q}", w)); continue
        for a, b in _PAIRS:
            if f"{g}/{q}-{b}" in T: out.append((f"{g}/{q}-{b if w > 0 else a}", abs(w))); break
        else: raise KeyError(name)
    return out


def _tri(v, lo, mid, hi): return {lo: max(0, 1 - 2 * v), hi: max(0, 2 * v - 1), mid: 1 - abs(2 * v - 1)}


def macro(gender, age, weight, muscle, height, race, prop=.5, cup=.5, firm=.5):
    """MakeHuman macro sliders (0..1; age in years) -> {target: weight}"""
    a = (age - 1) / 48 if age < 25 else .5 + (age - 25) / 130
    if a < .5: y = max(0, (a - .1875) * 3.2); ag = dict(baby=max(0, 1 - a * 5.3333), young=y, child=max(0, min(1, 5.3333 * a) - y), old=0)
    else: ag = dict(baby=0, child=0, old=2 * a - 1, young=2 - 2 * a)
    ge = dict(male=gender, female=1 - gender); wt = _tri(weight, "minweight", "averageweight", "maxweight"); mu = _tri(muscle, "minmuscle", "averagemuscle", "maxmuscle")
    he = _tri(height, "minheight", "", "maxheight"); pr = _tri(prop, "uncommonproportions", "", "idealproportions"); cu = _tri(cup, "mincup", "averagecup", "maxcup"); fi = _tri(firm, "minfirmness", "averagefirmness", "maxfirmness"); T = target_names(); out = {}
    r = np.array(race, float); r = r / r.sum()
    def add(n, w):
        if w > 1e-4 and n in T: out[n] = out.get(n, 0) + w
    for g, gw in ge.items():
        for q, qw in ag.items():
            for i, rn in enumerate(("african", "asian", "caucasian")): add(f"macrodetails/{rn}-{g}-{q}", r[i] * gw * qw)
            for m, mw in mu.items():
                for t, tw in wt.items():
                    k = gw * qw * mw * tw; add(f"macrodetails/universal-{g}-{q}-{m}-{t}", k)
                    for x, xw in he.items(): add(f"macrodetails/height/{g}-{q}-{m}-{t}-{x}", k * xw)
                    for x, xw in pr.items(): add(f"macrodetails/proportions/{g}-{q}-{m}-{t}-{x}", k * xw)
                    for c, cw in cu.items():
                        for d, dw in fi.items(): add(f"breast/{g}-{q}-{m}-{t}-{c}-{d}", k * cw * dw)
    return out


def _apply(V, mix):
    for n, w in mix.items(): i, d = target(n); np.add.at(V, i, d * w) if len(np.unique(i)) < len(i) else V.__setitem__(i, V[i] + d * w)
    return V


ANAMES = ("ao", "ear", "nose", "cheek", "mouth", "socket")                       # painted masks per vertex (Mesh.A)
# ---------------------------------------------------------------- mesh container
class Mesh:
    """split-vertex mesh. V UV N W expr B src per vertex; weld = same number for vertices at the same place (uv seams); Q quads (4th = -1 for a triangle); G group number per face (gnames)"""
    def __init__(s, V, Q, UV, W, expr=None, G=None, gnames=("body",), weld=None, B=None, src=None, J=None, info=None, A=None):
        s.V = np.asarray(V, np.float64); s.Q = np.asarray(Q, np.int64); s.UV = np.asarray(UV, np.float64); s.W = np.asarray(W, np.float64); n = len(s.V)
        if s.Q.shape[1] == 3: s.Q = np.c_[s.Q, np.full(len(s.Q), -1)]
        s.expr = expr or {}; s.G = np.zeros(len(s.Q), np.int64) if G is None else np.asarray(G, np.int64); s.gnames = list(gnames)
        s.weld = np.arange(n) if weld is None else np.unique(weld, return_inverse=True)[1].ravel(); s.B = s.V.copy() if B is None else np.asarray(B, np.float64); s.src = np.full(n, -1) if src is None else np.asarray(src); s.J = J; s.info = info or {}; s.A = np.zeros((n, len(ANAMES))) if A is None else np.asarray(A, np.float64)
    @property
    def _tri(s): t = s.Q[:, 3] < 0; return t
    @property
    def F(s): t = s._tri; return np.concatenate([s.Q[:, :3], s.Q[~t][:, [0, 2, 3]]])
    @property
    def FG(s): return np.concatenate([s.G, s.G[~s._tri]])
    @property
    def groups(s): g = s.FG; return {n: np.flatnonzero(g == i) for i, n in enumerate(s.gnames) if (g == i).any()}
    @property
    def N(s): return normals(s.V, s.F, s.weld)
    @property
    def tris(s): return int(len(s.Q) + (~s._tri).sum())
    def copy(s): return Mesh(s.V.copy(), s.Q.copy(), s.UV.copy(), s.W.copy(), {k: v.copy() for k, v in s.expr.items()}, s.G.copy(), s.gnames, s.weld.copy(), s.B.copy(), s.src.copy(), s.J, dict(s.info), s.A.copy())
    def sub(s, faces):
        """keep these rows of Q (mask or index)"""
        q = s.Q[faces]; u, inv = np.unique(np.where(q < 0, q[:, :1], q), return_inverse=True); inv = inv.reshape(q.shape); inv[q < 0] = -1
        m = Mesh(s.V[u], inv, s.UV[u], s.W[u], {k: v[u] for k, v in s.expr.items()}, s.G[faces], s.gnames, s.weld[u], s.B[u], s.src[u], s.J, dict(s.info), s.A[u]); m.rows = u; return m
    def pick(s, *names): return s.sub(np.isin(s.G, [s.gnames.index(n) for n in names if n in s.gnames]))
    def drop(s, *names): return s.sub(~np.isin(s.G, [s.gnames.index(n) for n in names if n in s.gnames]))


def join(ms):
    """several meshes -> one (missing morphs become zero)"""
    ms = [m for m in ms if m is not None and len(m.Q)]; keys = [k for k in EXPR if any(k in m.expr for m in ms)] + sorted({k for m in ms for k in m.expr} - set(EXPR)); names = []; o = np.cumsum([0] + [len(m.V) for m in ms]); w = np.cumsum([0] + [m.weld.max() + 1 for m in ms])
    for m in ms: names += [g for g in m.gnames if g not in names]
    return Mesh(np.concatenate([m.V for m in ms]), np.concatenate([np.where(m.Q < 0, -1, m.Q + k) for m, k in zip(ms, o)]), np.concatenate([m.UV for m in ms]), np.concatenate([m.W for m in ms]), {k: np.concatenate([m.expr.get(k, np.zeros_like(m.V)) for m in ms]) for k in keys},
                np.concatenate([np.array([names.index(g) for g in m.gnames])[m.G] for m in ms]), names, np.concatenate([m.weld + k for m, k in zip(ms, w)]), np.concatenate([m.B for m in ms]), np.concatenate([m.src for m in ms]), ms[0].J, dict(ms[0].info), np.concatenate([m.A for m in ms]))


def normals(V, F, weld=None):
    weld = np.arange(len(V)) if weld is None else weld; t = V[F]; e = [t[:, (k + 1) % 3] - t[:, k] for k in range(3)]; fn = np.cross(e[0], -e[2]); L = np.linalg.norm(fn, axis=1, keepdims=True); fn = fn / np.maximum(L, 1e-18); N = np.zeros((weld.max() + 1, 3))
    u = [q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-12) for q in e]
    for k in range(3): a = np.arccos(np.clip(-(u[k] * u[k - 1]).sum(1), -1, 1)); np.add.at(N, weld[F[:, k]], fn * a[:, None])
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); return N[weld]


def max4(W):
    """keep the 4 strongest bones per vertex"""
    if W.shape[1] > 4: t = np.partition(W, -4, 1)[:, -4:-3]; W = np.where(W >= t, W, 0)
    W = np.where(W < .004, 0, W); W = W / np.maximum(W.sum(1, keepdims=True), 1e-12)
    bad = (W > 0).sum(1) > 4
    for i in np.flatnonzero(bad): k = np.argsort(-W[i])[4:]; W[i, k] = 0; W[i] /= W[i].sum()
    return W


# ---------------------------------------------------------------- the person
_GROUPS = {"body": "body", "helper-l-eye": "eyeL", "helper-r-eye": "eyeR", "helper-upper-teeth": "teeth", "helper-lower-teeth": "teeth", "helper-tongue": "tongue",
           "helper-l-eyelashes-1": "lashes", "helper-l-eyelashes-2": "lashes", "helper-r-eyelashes-1": "lashes", "helper-r-eyelashes-2": "lashes"}


@functools.lru_cache(None)
def _split():
    """base mesh faces of the used groups with vertices split at uv seams"""
    b = base(); keep = [i for i, n in enumerate(b["names"]) if n in _GROUPS]; m = np.isin(b["M"], keep); q, t = b["Q"][m], b["T"][m]; gn = ["body", "eyeL", "eyeR", "teeth", "tongue", "lashes"]
    k = np.stack([q.ravel(), t.ravel()], 1); u, inv = np.unique(k, axis=0, return_inverse=True); return dict(vi=u[:, 0], uv=b["UV"][u[:, 1]], Q=inv.reshape(-1, 4), G=np.array([gn.index(_GROUPS[b["names"][i]]) for i in b["M"][m]]), gnames=gn)


# seeded facial variation: every feature a little, four features clearly
_VAR = ["head/head-oval", "head/head-round", "head/head-rectangular", "head/head-square", "head/head-triangular", "head/head-invertedtriangular", "head/head-diamond"]
_VAR2 = {"head/head-scale-depth": .5, "head/head-scale-horiz": .6, "head/head-scale-vert": .5, "head/head-fat": 1, "head/head-angle": .6, "forehead/forehead-nubian": .5, "forehead/forehead-scale-vert": .5, "forehead/forehead-temple": .8, "forehead/forehead-trans": .6,
         "eyebrows/eyebrows-angle": 1, "eyes/eye-bag": 1, "eyes/eye-corner1": 1, "eyes/eye-corner2": 1, "eyes/eye-eyefold": .8, "eyes/eye-height1": .7, "eyes/eye-height2": .7, "eyes/eye-height3": .7, "eyes/eye-push1": .8, "eyes/eye-push2": .8, "eyes/eye-scale": .7, "eyes/eye-trans-in": 0,
         "nose/nose-base": 1, "nose/nose-curve": 1, "nose/nose-flaring": 1, "nose/nose-greek": .7, "nose/nose-hump": 1.1, "nose/nose-nostrils-angle": .8, "nose/nose-nostrils-width": 1, "nose/nose-point": 1, "nose/nose-point-width": 1, "nose/nose-scale-depth": .8, "nose/nose-scale-horiz": 1, "nose/nose-scale-vert": .8, "nose/nose-septumangle": .8, "nose/nose-volume": .9, "nose/nose-width1": 1, "nose/nose-width2": 1, "nose/nose-width3": 1,
         "mouth/mouth-angles": .7, "mouth/mouth-cupidsbow": 1.2, "mouth/mouth-lowerlip-height": 1, "mouth/mouth-lowerlip-volume": 1, "mouth/mouth-philtrum-volume": 1.2, "mouth/mouth-scale-horiz": 1, "mouth/mouth-scale-vert": .7, "mouth/mouth-upperlip-height": 1, "mouth/mouth-upperlip-volume": 1,
         "cheek/cheek-bones": 1.1, "cheek/cheek-inner": .9, "cheek/cheek-volume": 1.1, "chin/chin-bones": 1, "chin/chin-cleft": .7, "chin/chin-height": .9, "chin/chin-jaw-drop": .9, "chin/chin-prognathism": .6, "chin/chin-prominent": .9, "chin/chin-width": 1, "ears/ear-lobe": 1.2, "ears/ear-rot": .8, "ears/ear-scale": .9, "ears/ear-wing": 1.1, "neck/neck-double": .4, "neck/neck-scale-horiz": .6}


def variation(seed, k=1.0, age=30):
    """random facial features for a seed; seed 0 = the plain average face"""
    if not seed: return {}
    r = np.random.default_rng(seed * 7919 + 13); T = target_names(); out = {}; c = k * np.clip(age / 20, .45, 1); names = list(_VAR2); strong = set(r.choice(len(names), 5, replace=False).tolist())
    for i, w in zip(r.choice(len(_VAR), 2, replace=False), (.38, .22)): out[_VAR[i]] = float(r.uniform(.3, 1) * w) * c
    for i, n in enumerate(names):
        w = float(np.clip(r.normal(0, .17), -.36, .36)); w = np.sign(w) * (abs(w) + .3) if i in strong else w; w *= _VAR2[n] * c
        if abs(w) > .01:
            for a, b in _resolve(n, w): out[a] = out.get(a, 0) + b
    A = sorted(n for n in T if n.startswith("asym/asym-"))                 # nobody is symmetrical
    for i in r.choice(len(A), 9, replace=False): out[A[i]] = float(r.uniform(.10, .38)) * c
    return out


def natural_height(age, gender, seed=0):
    r = np.random.default_rng(seed * 31 + 5); k = np.interp(age, [1, 4, 8, 12, 15, 18, 40, 85], [.44, .60, .745, .87, .96, 1, 1, .965]); adult = 1.71 * gender + 1.58 * (1 - gender); return float(k * (adult if age > 12 else 1.68) * (1 + (np.clip(r.normal(0, .032), -.06, .06) if seed else 0)))


def age_targets(age, gender):
    """what the MakeHuman age slider misses: long ears, thin lips, heavy lids and bags when old; big eyes and round cheeks for children"""
    o = float(np.clip((age - 38) / 45, 0, 1.05)); c = float(np.clip((14 - age) / 7, 0, 1)); d = {}
    if o > 0: d.update({"head/head-age": .45 * o, "eyes/eye-bag": .55 * o, "eyes/eye-bag-height": .2 * o, "eyes/eye-eyefold": -.35 * o, "eyes/eye-height2": -.22 * o, "ears/ear-lobe": .5 * o, "ears/ear-scale": .28 * o, "nose/nose-point": -.25 * o, "nose/nose-volume": .15 * o, "mouth/mouth-upperlip-volume": -.45 * o, "mouth/mouth-lowerlip-volume": -.35 * o, "mouth/mouth-angles": -.3 * o, "mouth/mouth-laugh-lines-in": .5 * o, "cheek/cheek-volume": -.35 * o, "cheek/cheek-inner": -.3 * o, "cheek/cheek-trans-down": .3 * o, "neck/neck-double": .3 * o, "forehead/forehead-temple": -.3 * o})
    if c > 0: d.update({"head/head-age": -.4 * c, "eyes/eye-scale": .35 * c, "eyes/eye-height2": .2 * c, "cheek/cheek-volume": .35 * c, "head/head-fat": .15 * c, "nose/nose-scale-vert": -.2 * c, "nose/nose-width1": -.2 * c, "chin/chin-height": -.2 * c, "mouth/mouth-scale-horiz": -.15 * c, "mouth/mouth-upperlip-volume": .2 * c})
    return d


class Human(Mesh):
    def __init__(h, gender=1, age=27, weight=.5, muscle=.5, height=None, race=(.14, .22, .64), seed=0, targets=None, vary=1.0, prop=None, cup=.5, firm=None, expr=True):
        b = base(); s = _split(); r = np.random.default_rng(seed * 101 + 7); prop = (.5 if not seed else float(np.clip(r.normal(.55, .15), .2, .85))) if prop is None else prop
        firm = float(np.clip(.75 - (age - 20) / 90, .1, .8)) if firm is None else firm
        det = {}
        for n, w in variation(seed, vary, age).items(): det[n] = det.get(n, 0) + w
        for n, w in age_targets(age, gender).items():
            for a, q in _resolve(n, w): det[a] = det.get(a, 0) + q
        for n, w in (targets or {}).items():
            for a, q in _resolve(n, w): det[a] = det.get(a, 0) + q
        height = natural_height(age, gender, seed) if height is None else height; hv = .5; ht = lambda V: (V[:13380, 1].max() - V[:13380, 1].min()) * .1
        def build(x): return _apply(b["V"].copy(), {**macro(gender, age, weight, muscle, x, race, prop, cup, firm)})
        if height:
            lo, mi, hi = (ht(build(x)) for x in (0., .5, 1.)); hv = float(np.clip(.5 * (height - lo) / max(mi - lo, 1e-6) if height < mi else .5 + .5 * (height - mi) / max(hi - mi, 1e-6), 0, 1))
        V = _apply(build(hv), det); k = height / ht(V) if height else 1.0; V *= k; V[:, 1] -= V[:13380, 1].min(); raw = _w(V); h.raw = raw
        h.args = dict(gender=gender, age=age, weight=weight, muscle=muscle, race=tuple(np.array(race, float) / np.sum(race)), seed=seed); h.scale = k
        J = {b_: raw[b["J"][m + "____head"]].mean(0) for b_, m in _HEADOF.items() if not b_.startswith("toe")}; J["root"] = np.zeros(3)
        for q in "LR": J["toe" + q] = np.mean([raw[b["J"][f"toe{i}-1.{q}____head"]].mean(0) for i in range(1, 6)], 0)
        vi = s["vi"]; W = max4(b["W"])[vi].copy(); up, lo_ = (np.unique(b["Q"][b["M"] == b["names"].index(n)]) for n in ("helper-upper-teeth", "helper-lower-teeth")); ton = np.unique(b["Q"][b["M"] == b["names"].index("helper-tongue")])
        for ids, bn in ((up, "head"), (lo_, "jaw"), (ton, "jaw")): m = np.isin(vi, ids); W[m] = 0; W[m, BI[bn]] = 1
        Mesh.__init__(h, raw[vi], s["Q"][:, ::1], s["uv"], W, {}, s["G"], s["gnames"], vi, canon()[vi], vi, J, dict(age=age, gender=gender, seed=seed, scale=float(np.linalg.norm(J["head"] - J["eyeL"]) / .0995)), _masks()[vi])
        full = expressions(h) if expr else {}; h.expr = {n: d[vi] for n, d in full.items()}; body = h.pick("body"); lash = _lashes(h); m = join([body, _eye(h, "L"), _eye(h, "R"), _teeth(h, full), _tongue(h), lash])
        h.__dict__.update({k_: v for k_, v in m.__dict__.items() if k_ != "rows"})


@functools.lru_cache(None)
def canon():
    """canonical person (average adult): all painted features are placed in this space, so they follow every face"""
    V = _apply(base()["V"].copy(), {**macro(.5, 25, .5, .5, .5, (1, 1, 1))}); V[:, 1] -= V[:13380, 1].min(); return _w(V)


# ---------------------------------------------------------------- expressions (MakeHuman FACS-like units, mixed by race)
_U = dict(blinkL={"eye-left-closure": 1}, blinkR={"eye-right-closure": 1},
          wide={"eye-left-opened-up": 1, "eye-right-opened-up": 1, "eyebrows-left-up": .25, "eyebrows-right-up": .25},
          smile={"mouth-corner-puller": .85, "eye-left-slit": .25, "eye-right-slit": .25}, frown={"mouth-depression": .9, "eyebrows-left-down": .25, "eyebrows-right-down": .25},
          sneer={"nose-left-elevation": .9, "nose-right-elevation": .9, "mouth-upward-retraction": .55, "eyebrows-left-down": .35, "eyebrows-right-down": .35},
          browUp={"eyebrows-left-up": 1, "eyebrows-right-up": 1}, browDown={"eyebrows-left-down": 1, "eyebrows-right-down": 1},
          jawOpen={"mouth-open": 1}, aa={"mouth-open": .55, "mouth-part-later": .3}, ee={"mouth-retraction": .6, "mouth-parling": .55, "mouth-open": .1}, oh={"mouth-open": .4, "mouth-pursing": .45}, oo={"mouth-pursing": .8, "mouth-open": .12, "mouth-protusion": .3},
          mm={"mouth-compression": .8}, ff={"mouth-compression": .35, "mouth-elevation": .4}, pucker={"mouth-pursing": 1, "mouth-protusion": .4},
          scream={"mouth-open": 1.1, "mouth-part-later": .15, "nose-left-elevation": .3, "nose-right-elevation": .3, "eyebrows-left-inner-up": .8, "eyebrows-right-inner-up": .8, "eye-left-opened-up": .85, "eye-right-opened-up": .85, "neck-platysma": .5},
          cry={"mouth-depression-retraction": .8, "mouth-depression": .5, "eyebrows-left-inner-up": 1, "eyebrows-right-inner-up": 1, "eye-left-slit": .6, "eye-right-slit": .6, "mouth-elevation": .3})


def unit(name, race):
    """one MakeHuman expression unit as a dense (19158,3) offset in MakeHuman units"""
    D = np.zeros((19158, 3))
    for r, w in zip(("african", "asian", "caucasian"), race): i, d = target(f"expression/units/{r}/{name}"); D[i] += d * w
    return D


def expressions(h):
    race = h.args["race"]; hs = np.linalg.norm(h.J["head"] - h.J["eyeL"]) / np.linalg.norm(*[(lambda P: P[0] - P[1])([canon()[base()["J"][k + "____head"]].mean(0) for k in ("head", "eye.L")])]); out = {}; U = {}
    x = canon()[:, 0]; left = 1 / (1 + np.exp(np.clip(x / .006, -50, 50)))
    for n in EXPR:
        if n == "smileL": out[n] = out["smile"] * left[:, None]; continue
        D = np.zeros((19158, 3))
        for u, w in _U[n].items():
            if u not in U: U[u] = unit(u, race)
            D += U[u] * w
        out[n] = np.stack([-D[:, 0], D[:, 2], D[:, 1]], -1) * .1 * hs
    return out


# ---------------------------------------------------------------- cutting, refining, reducing
def _loop(Q, a, b):
    """walk the edge loop through edge a-b of a quad mesh (vertex ids); returns the closed ring or None"""
    nb = _adj()
    ring = [a, b]
    while True:
        p, c = ring[-2], ring[-1]; f = nb["fe"].get((p, c), ()) + nb["fe"].get((c, p), ())
        if len(nb["vv"][c]) != 4: return None
        side = {v for q in f for v in Q[q]}; nx = [v for v in nb["vv"][c] if v not in side]
        if len(nx) != 1: return None
        if nx[0] == a: return ring
        ring.append(nx[0])
        if len(ring) > 400: return None


@functools.lru_cache(None)
def _adj():
    b = base(); Q = b["Q"][b["M"] == b["names"].index("body")]; fe = {}; vv = {}
    for i, q in enumerate(Q):
        for k in range(4): a, c = int(q[k]), int(q[(k + 1) % 4]); fe[(a, c)] = fe.get((a, c), ()) + (i,); vv.setdefault(a, set()).add(c); vv.setdefault(c, set()).add(a)
    return dict(Q=Q, fe=fe, vv=vv)


def _ring_near(p, axis, seed_front=None):
    """closed edge loop of the body whose centre is nearest to canonical point p and whose plane is closest to 'axis'"""
    A = _adj(); C = canon(); Q = A["Q"]; d = np.linalg.norm(C[:13380] - p, axis=1); best = None; seen = set()
    for a in np.argsort(d)[:260]:
        a = int(a)
        for b in A["vv"].get(a, ()):
            if (a, b) in seen: continue
            r = _loop(Q, a, b)
            if r is None: continue
            for k in range(len(r)): seen.add((r[k], r[(k + 1) % len(r)])); seen.add((r[(k + 1) % len(r)], r[k]))
            P = C[r]; c = P.mean(0); u, s, vt = np.linalg.svd(P - c); al = abs(vt[2] @ axis); sc = np.linalg.norm(c - p) + .15 * (1 - al)
            if al > .75 and (best is None or sc < best[0]): best = (sc, r)
    return best[1]


@functools.lru_cache(None)
def _regions():
    """body quads of each part, cut along clean edge loops"""
    C = canon(); A = _adj(); Q = A["Q"]; J = {b_: C[base()["J"][m + "____head"]].mean(0) for b_, m in _HEADOF.items() if not b_.startswith("toe")}; cut = {}
    cut["neck"] = _ring_near(J["neck"] + np.array([0, .01, .035]), np.array([0, .25, 1.]))
    for s in "LR":
        v = J["hand" + s] - J["fore" + s]; v /= np.linalg.norm(v); cut["fore" + s] = _ring_near(J["hand" + s] - v * .115, v); cut["wrist" + s] = _ring_near(J["hand" + s] - v * .02, v)
    cut["waist"] = _ring_near(np.array([0, .0, J["spine1"][2] + .03]), np.array([0, 0, 1.]))
    def flood(seed, *rings):
        E = {frozenset((r[k], r[(k + 1) % len(r)])) for r in rings for k in range(len(r))}; seen = np.zeros(len(Q), bool); st = [int(seed)]; seen[seed] = True
        while st:
            f = st.pop(); q = Q[f]
            for k in range(4):
                a, b = int(q[k]), int(q[(k + 1) % 4])
                if frozenset((a, b)) in E: continue
                for g in A["fe"].get((a, b), ()) + A["fe"].get((b, a), ()):
                    if not seen[g]: seen[g] = True; st.append(g)
        return seen
    cen = C[Q].mean(1); near = lambda p: int(np.argmin(np.linalg.norm(cen - p, axis=1))); R = {}
    R["head"] = flood(near(np.array([0, 0, C[:13380, 2].max()])), cut["neck"])
    for s in "LR": R["hand" + s] = flood(near(J["mid" + s + "2"]), cut["fore" + s]); R["palm" + s] = flood(near(J["mid" + s + "2"]), cut["wrist" + s])
    R["lower"] = flood(near(J["shinL"]), cut["waist"]); R["torso"] = ~(R["head"] | R["lower"] | R["handL"] | R["handR"]); R["cuts"] = cut
    b = cen[:, 2] > J["chest"][2] + .035; R["bust"] = R["head"] | (b & (np.abs(cen[:, 0]) < .30)); return R


_HEADSTUFF = ("eyeL", "eyeR", "teeth", "tongue", "lashes")
def part(h, name, stuff=True):
    """head | bust | handL | handR (with 11 cm forearm) | palmL | palmR | torso | lower | body | eyes, or any group name. rows of h.V are in .rows"""
    if name in h.gnames: return h.pick(name)
    if name == "eyes": return h.pick("eyeL", "eyeR")
    if name == "all": return h.sub(np.ones(len(h.Q), bool))
    R = _regions(); m = np.zeros(len(h.Q), bool); m[h.G == h.gnames.index("body")] = R[name]
    if name in ("head", "bust") and stuff: m |= np.isin(h.G, [h.gnames.index(g) for g in _HEADSTUFF if g in h.gnames])
    return h.sub(m)


def subdivide(m, n=1, flat=()):
    """Catmull-Clark on the welded surface, bilinear for uv. Works on quads and triangles"""
    for _ in range(n):
        Q = m.Q; tri = Q[:, 3] < 0; nf = len(Q); cnt = np.where(tri, 3, 4); nx = np.stack([Q[:, 1], Q[:, 2], np.where(tri, Q[:, 0], Q[:, 3]), np.where(tri, -1, Q[:, 0])], 1)
        def topo(ix):
            """edges of the mesh with vertex ids ix"""
            a, b = ix[np.where(Q < 0, 0, Q)], ix[np.where(nx < 0, 0, nx)]; ok = Q >= 0; lo, hi = np.minimum(a, b), np.maximum(a, b); key = lo * (ix.max() + 1) + hi; u, inv = np.unique(key[ok], return_inverse=True); E = np.full(Q.shape, -1); E[ok] = inv; return E, np.stack([u // (ix.max() + 1), u % (ix.max() + 1)], 1), ok
        nv = len(m.V); idv = np.arange(nv); E, ev, ok = topo(idv); Ew, evw, _ = topo(m.weld); nw = m.weld.max() + 1; fi = np.repeat(np.arange(nf), 4).reshape(nf, 4)
        one = np.ones
        def mat(r, c, d, sh): return sp.csr_matrix((d, (r, c)), shape=sh)
        Fp = mat(fi[ok], Q[ok], (1 / cnt)[fi[ok]], (nf, nv)); Em = mat(np.repeat(np.arange(len(ev)), 2), ev.ravel(), np.full(ev.size, .5), (len(ev), nv)); L = sp.vstack([sp.identity(nv), Em, Fp]).tocsr()      # bilinear on split vertices
        Fw = mat(fi[ok], m.weld[Q[ok]], (1 / cnt)[fi[ok]], (nf, nw)); ne = len(evw); inc = mat(Ew[ok], fi[ok], one(ok.sum()), (ne, nf)); k = np.asarray(inc.sum(1)).ravel(); Emw = mat(np.repeat(np.arange(ne), 2), evw.ravel(), np.full(2 * ne, .5), (ne, nw)); inn = (k == 2).astype(float)
        Ep = sp.diags(1 - inn * .5) @ Emw + sp.diags(inn * .5 / np.maximum(k, 1)) @ inc @ Fw
        VF = mat(m.weld[Q[ok]], fi[ok], one(ok.sum()), (nw, nf)); val = np.asarray(VF.sum(1)).ravel(); VE = mat(evw.ravel(), np.repeat(np.arange(ne), 2), one(2 * ne), (nw, ne)); vE = np.asarray(VE.sum(1)).ravel()
        bd = np.zeros(nw, bool); be = k != 2; bd[evw[be].ravel()] = True; I = sp.identity(nw); vv = np.maximum(val, 1)
        A = sp.diags(1 / vv**2) @ VF @ Fw + sp.diags(2 / (vv * np.maximum(vE, 1))) @ VE @ Emw + sp.diags((vv - 3) / vv) @ I
        VB = VE @ sp.diags(be.astype(float)); nb = np.maximum(np.asarray(VB.sum(1)).ravel(), 1); Bd = sp.diags(.5 / nb) @ VB @ Emw + .5 * I
        S = sp.vstack([sp.diags((~bd).astype(float)) @ A + sp.diags(bd.astype(float)) @ Bd, Ep, Fw]).tocsr()
        wmap = np.concatenate([m.weld, nw + np.array(_edgemap(ev, m.weld, evw, nw)), nw + ne + np.arange(nf)])
        def up(X): Xw = np.zeros((nw,) + X.shape[1:]); Xw[m.weld] = X; return (S @ Xw)[wmap]
        V, B, W = up(m.V), up(m.B), up(m.W); ex = {k_: up(v) for k_, v in m.expr.items()}; e0 = nv + E; pv = np.stack([np.where(tri, E[:, 2], E[:, 3]), E[:, 0], E[:, 1], E[:, 2]], 1) + nv; fc = nv + len(ev) + np.arange(nf)
        q = np.stack([Q, e0, np.repeat(fc[:, None], 4, 1), pv], -1)[ok]; g = m.G[fi[ok]]
        m = Mesh(V, q, L @ m.UV, max4(W), ex, g, m.gnames, wmap, B, np.concatenate([m.src, np.full(len(V) - nv, -1)]), m.J, dict(m.info), up(m.A))
    return m


def _edgemap(ev, weld, evw, nw):
    a, b = weld[ev[:, 0]], weld[ev[:, 1]]; lo, hi = np.minimum(a, b), np.maximum(a, b); key = lo * nw + hi; kw = evw[:, 0] * nw + evw[:, 1]; o = np.argsort(kw); return o[np.searchsorted(kw[o], key)]


_SIMP = """import{MeshoptSimplifier as S}from'%s';import fs from'node:fs';await S.ready;const d=process.argv[2]||process.argv[1];const J=JSON.parse(fs.readFileSync(d+'/in.json'));const r=(n,T)=>{const b=fs.readFileSync(d+'/'+n);return new T(b.buffer.slice(b.byteOffset,b.byteOffset+b.length))};
const[i,e]=S.simplifyWithAttributes(r('i',Uint32Array),r('p',Float32Array),3,r('a',Float32Array),J.na,J.w,r('l',Uint8Array),J.target,J.err,J.flags);fs.writeFileSync(d+'/o',Buffer.from(i.buffer,i.byteOffset,i.byteLength));console.log(i.length/3,e)"""


def decimate(m, tris, lock_border=True, keep=None, uvw=.6, morphw=.6, err=1.0):
    """fewer triangles. keep(m)->0..1 per vertex protects places (default: eyes, mouth, nose, finger tips). Vertices are a subset of m's"""
    F = m.F
    if len(F) <= tris: return m
    N = m.N; ex = [m.expr[k] for k in ("jawOpen", "blinkL", "blinkR", "smile") if k in m.expr]; w = detail_weight(m) if keep is None else keep(m); size = np.ptp(m.V, 0).max()
    a = np.concatenate([N * (.35 + w[:, None]), m.UV * 4 * uvw] + [d / size * 12 * morphw for d in ex], 1).astype(np.float32); d = tempfile.mkdtemp()
    c = np.zeros(len(m.V), np.uint8)
    if lock_border: e = np.sort(m.weld[np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])], 1); u, k = np.unique(e, axis=0, return_counts=True); bw = np.unique(u[k == 1]); c[np.isin(m.weld, bw)] = 1
    js = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../node_modules/meshoptimizer/meshopt_simplifier.js")
    m.V.astype(np.float32).tofile(d + "/p"); a.tofile(d + "/a"); F.astype(np.uint32).tofile(d + "/i"); c.tofile(d + "/l"); json.dump(dict(na=a.shape[1], w=[1.0] * 3 + [1.0] * (a.shape[1] - 3), target=int(tris) * 3, err=err, flags=[]), open(d + "/in.json", "w"))
    open(d + "/s.mjs", "w").write(_SIMP % ("file://" + os.path.realpath(js))); subprocess.run(["node", d + "/s.mjs", d], check=True, capture_output=True); f = np.fromfile(d + "/o", np.uint32).reshape(-1, 3).astype(np.int64)
    key = {tuple(sorted(t)): g for t, g in zip(F.tolist(), m.FG.tolist())}; vg = np.zeros(len(m.V), np.int64); vg[F.ravel()] = np.repeat(m.FG, 3); g = np.array([key.get(tuple(sorted(t)), vg[t[0]]) for t in f.tolist()])
    o = Mesh(m.V, f, m.UV, m.W, m.expr, g, m.gnames, m.weld, m.B, m.src, m.J, m.info, m.A); return o.sub(np.ones(len(f), bool))


def detail_weight(m):
    """0..1: where triangles matter most (eyes, mouth, nose, ears, fingers), from canonical positions"""
    C = canon(); b = base()["J"]; P = lambda n: C[b[n + "____head"]].mean(0); w = np.zeros(len(m.V))
    for p, r in ((P("eye.L"), .03), (P("eye.R"), .03), (C[_lips()].mean(0), .035)): w = np.maximum(w, np.exp(-(np.linalg.norm(m.B - p, axis=1) / r) ** 2))
    return w


@functools.lru_cache(None)
def _lips(): i, d = target("mouth/mouth-lowerlip-volume-incr"); return i[i < 13380]


# ---------------------------------------------------------------- skinning (the same rule as the game: rotations about the joint, in body axes)
def rot(deg):
    x, y, z = np.radians(deg); cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1.]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])


def bone_mats(J, pose, loc=None):
    """pose {bone: (x,y,z) degrees in Blender axes: x east, y forward, z up} -> (56,3,4) matrices that move rest points"""
    M = {}
    for b in BONES:
        p = PARENT[b]; o = J[b]; R = rot(pose[b]) if b in pose else np.eye(3); t = o - R @ o + (np.asarray(loc[b]) if loc and b in loc else 0); L = np.eye(4); L[:3, :3] = R; L[:3, 3] = t; M[b] = L if p is None else M[p] @ L
    return np.stack([M[b][:3] for b in BONES])


def posed(m, pose=None, morph=None, loc=None):
    V = m.V.copy()
    for k, w in (morph or {}).items():
        if k in m.expr: V += m.expr[k] * w
    if not pose and not loc: return V
    A = np.einsum("vb,bij->vij", max4(m.W), bone_mats(m.J, pose or {}, loc)); return np.einsum("vij,vj->vi", A[:, :, :3], V) + A[:, :, 3]


# ---------------------------------------------------------------- export
def _y(a): return np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1)


def skeleton(J, extra=None):
    """skins dict for room.write_glb. extra = [(name, parent, position)] for coat, chain, tie bones"""
    names = list(BONES); par = [(-1 if PARENT[b] is None else BI[PARENT[b]]) for b in BONES]; pos = [np.asarray(J[b], float) for b in BONES]
    for n, p, q in extra or (): names.append(n); par.append(names.index(p)); pos.append(np.asarray(q, float))
    P = _y(np.array(pos)); loc = np.array([P[i] - (P[p] if p >= 0 else 0) for i, p in enumerate(par)]); ibm = np.tile(np.eye(4).ravel(), (len(P), 1)); ibm[:, 12:15] = -P
    return dict(names=names, parents=par, local=loc, ibm=ibm)


def to_prims(m, node="person", mats=None, morphs=True, eps=1e-4, uv1=None):
    """Mesh -> prims for room.write_glb: one per material. mats {group: material name}. Morphs that move nothing in this mesh are left out"""
    F, G, N = m.F, m.FG, m.N; mats = mats or {}; mn = np.array([mats.get(g, MAT.get(g, g)) for g in m.gnames])[G]; keys = [k for k in m.expr if np.abs(m.expr[k]).max() > eps] if morphs is True else [k for k in (morphs or ()) if k in m.expr]
    NN = {k: normals(m.V + m.expr[k], F, m.weld) - N for k in keys}; o = np.argsort(-m.W, 1, "stable")[:, :4]; w = np.take_along_axis(m.W, o, 1); w = w / w.sum(1, keepdims=True); w8 = np.floor(w * 255 + .5).astype(int); w8[:, 0] += 255 - w8.sum(1); o = np.where(w8 > 0, o, 0); out = []
    for x in dict.fromkeys(mn.tolist()):
        f = F[mn == x]; u, inv = np.unique(f, return_inverse=True)
        a = dict(POSITION=_y(m.V[u]), NORMAL=_y(N[u]), TEXCOORD_0=np.stack([m.UV[u, 0], 1 - m.UV[u, 1]], -1), JOINTS_0=o[u].astype(np.uint8), WEIGHTS_0=w8[u].astype(np.uint8))
        p = dict(node=node, mat=x, attr=a, idx=inv.reshape(-1, 3))
        if keys: p["targets"] = [dict(POSITION=_y(m.expr[k][u]), NORMAL=_y(NN[k][u])) for k in keys]; p["tnames"] = keys
        out.append(p)
    return out


MAT = dict(body="skin", eyeL="eye", eyeR="eye", teeth="teeth", tongue="teeth", lashes="hair")          # 4 materials for a whole person


def export(path, nodes, extra=None, meta=None, mats=None):
    """nodes {node name: Mesh or [Mesh…]} -> raw glb with skeleton and morphs"""
    from room import write_glb
    pr = []; J = None
    for n, ms in nodes.items():
        for m in ms if isinstance(ms, (list, tuple)) else [ms]: J = J or m.J; pr += to_prims(m, n, mats)
    write_glb(path, pr, dict(meta or {}, joints={b: [round(float(q), 5) for q in J[b]] for b in BONES}), skins=skeleton(J, extra)); return pr


# ---------------------------------------------------------------- eyes, lashes, teeth (own geometry, placed on the MakeHuman helpers)
def _rings(P, closed_tip=False):
    """(rows, cols, 3) grid closed in cols -> quads"""
    r, c = P.shape[:2]; i = np.arange(r - 1)[:, None] * c; j = np.arange(c - 1)[None]; return np.stack([i + j, i + j + 1, i + j + 1 + c, i + j + c], -1).reshape(-1, 4)


IRIS_UV = .2
def _eye(h, s, seg=28):
    """eyeball with a small cornea bulge; uv = polar round the pupil, iris edge at radius IRIS_UV"""
    b = base(); i = np.unique(b["Q"][b["M"] == b["names"].index(f"helper-{s.lower()}-eye")]); E = h.raw[i]; c = E.mean(0); r = float(np.linalg.norm(E - c, axis=1).mean()); k = h.scale_face if hasattr(h, "scale_face") else 1.0
    ti = np.arcsin(min(.0061 * (.94 + .06 * k) / r, .6)); th = np.r_[0, .30, .62, .88, 1.0, 1.13] * ti; th = np.r_[th, np.linspace(th[-1], np.radians(112), 8)[1:]]; ph = np.linspace(0, 2 * np.pi, seg + 1)
    ru = np.where(th <= ti, th / ti * IRIS_UV, IRIS_UV + (th - ti) / (np.radians(112) - ti) * (.49 - IRIS_UV)); bul = 1 + .045 * np.clip(1 - (th / (1.13 * ti)) ** 2, 0, 1); T, P = np.meshgrid(th, ph, indexing="ij")
    V = c + r * bul[:, None, None] * np.stack([np.sin(T) * np.cos(P), np.cos(T), np.sin(T) * np.sin(P)], -1); UV = np.stack([.5 + ru[:, None] * np.cos(P), .5 + ru[:, None] * np.sin(P)], -1); n = len(th); Q = _rings(V)[:, ::-1]; V, UV = V.reshape(-1, 3), UV.reshape(-1, 2)
    w = np.arange(n * (seg + 1)).reshape(n, -1); w[:, -1] = w[:, 0]; w[0] = 0; W = np.zeros((len(V), len(BONES))); W[:, BI["eye" + s]] = 1; m = Mesh(V, Q, UV, W, None, None, ["eye" + s], w.ravel(), None, None, h.J); F = m.Q; bad = w.ravel()[F[:, 0]] == w.ravel()[F[:, 1]]; bad2 = w.ravel()[F[:, 2]] == w.ravel()[F[:, 3]]
    q = F.copy(); q[bad] = np.c_[F[bad][:, 1:], np.full(bad.sum(), -1)]; q[bad2] = np.c_[F[bad2][:, :3], np.full(bad2.sum(), -1)]; m.Q = q; m.info = dict(centre=c, r=r); return m


def _lashes(h):
    """MakeHuman lash strips, uv: x along the lid, y 0 root .. 1 tip; both live in the lower right corner of the hair texture"""
    b = base(); m = h.pick("lashes"); C = canon(); body = np.unique(b["Q"][b["M"] == 0]); from scipy.spatial import cKDTree
    d = cKDTree(C[body]).query(C[m.src])[0]; UV = m.UV.copy()
    for n in ("l-eyelashes-1", "l-eyelashes-2", "r-eyelashes-1", "r-eyelashes-2"):
        k = np.isin(m.src, np.unique(b["Q"][b["M"] == b["names"].index("helper-" + n)])); u = m.UV[k]; u = (u - u.min(0)) / np.ptp(u, 0); lo = u[:, 1] < .5; v = u[:, 1] if d[k][lo].mean() < d[k][~lo].mean() else 1 - u[:, 1]; UV[k] = np.stack([u[:, 0] * .21 + .77, v * .095 + .005 if n.endswith("2") else v * .06 + .115], 1)
    m.UV = UV; return m


def _tongue(h): m = h.pick("tongue"); u = (m.UV - m.UV.min(0)) / np.ptp(m.UV, 0); m.UV = np.stack([.885 + u[:, 0] * .105, .04 + u[:, 1] * .92], 1); return m


_TW = [8.6, 6.8, 7.7, 7.0, 6.8, 9.6, 9.0], [5.6, 6.1, 6.9, 7.0, 7.1, 10.4, 9.8]         # tooth widths in mm, middle to back
_TH = [10.2, 9.0, 10.2, 8.4, 7.8, 7.2, 6.8], [8.6, 9.0, 10.4, 8.6, 8.0, 7.4, 7.0]
def _teeth(h, full):
    """two rows of single teeth in gums; upper row on the head bone, lower on the jaw, with the morphs of the MakeHuman helper teeth"""
    b = base(); parts = []; r = np.random.default_rng(h.info["seed"] + 3); age = h.info["age"]; old = np.clip((age - 50) / 35, 0, 1)
    for up in (1, 0):
        ids = np.unique(b["Q"][b["M"] == b["names"].index("helper-upper-teeth" if up else "helper-lower-teeth")]); R = h.raw[ids]; x0 = (R[:, 0].max() + R[:, 0].min()) / 2; hw = np.ptp(R[:, 0]) / 2 * .86; yf = R[:, 1].max() - (.0035 if up else .0045); yb = R[:, 1].min() + .004; zg = R[:, 2].max() if up else R[:, 2].min(); ze = np.percentile(R[:, 2], 12 if up else 88)
        t = np.linspace(-1, 1, 801) * np.pi / 2; A = np.stack([np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .82 * hw, yb + (yf - yb) * np.cos(t) ** .74], 1); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; L -= L[400]; ws = np.array(_TW[0 if up else 1]) * 1e-3; ws = ws * min(1, L[-1] / ws.sum() * .98) * h.info["scale"] ** .5; V = []; Q = []; UV = []; WL = []; n0 = 0
        def at(s): p = np.array([np.interp(s, L, A[:, 0]), np.interp(s, L, A[:, 1])]); q = np.array([np.interp(s + 4e-4, L, A[:, 0]), np.interp(s + 4e-4, L, A[:, 1])]) - np.array([np.interp(s - 4e-4, L, A[:, 0]), np.interp(s - 4e-4, L, A[:, 1])]); q /= np.linalg.norm(q); return p, q, np.array([-q[1], q[0]]) * (1 if True else 1)
        sg = 1 if up else -1; ph = np.linspace(0, 2 * np.pi, 9)
        for side in (-1, 1):
            e = 0
            for k, w in enumerate(ws):
                s = side * (e + w / 2); e += w; p, tx, nn = at(s); nn = nn if nn[1] > 0 or abs(nn[1]) < .3 and nn[0] * p[0] > 0 else -nn; hgt = np.array(_TH[0 if up else 1])[k] * 1e-3 * h.info["scale"] ** .5; mol = k >= 3; dep = (4.6e-3 if k < 2 else 5.6e-3 if k == 2 else 7e-3 if k < 5 else 8.5e-3); j = r.normal(0, 1, 4); ed = ze + sg * (.0004 * (k == 1) - .0002 * j[0] + .0012 * old * abs(j[1]) * .5) + (sg * .0006 * max(0, k - 2) * .4)
                lv = [(1.15, .80, .92), (.62, .97, 1.0), (.28, 1.0, .86), (.05, .93, .62 if not mol else .84), (0, .80, .30 if not mol else .62)]; G = []
                for q, a_, d_ in lv:
                    cx, cy = np.cos(ph), np.sin(ph); cs = np.sign(cx) * np.abs(cx) ** .6 * w / 2 * a_ * .985; sn = np.sign(cy) * np.abs(cy) ** .7 * dep / 2 * d_; pt = p[None] + tx[None] * cs[:, None] + nn[None] * (sn - dep / 2 - .0002 * j[2] + (0 if k != 1 else -.0004))[:, None]; G.append(np.c_[pt, np.full(9, ed + sg * q * hgt)])
                G = np.array(G); V.append(G.reshape(-1, 3)); f = np.r_[_rings(G), [[36, 37, 38, 39], [36, 39, 40, 43], [40, 41, 42, 43]]]; z = G.reshape(-1, 3)[f] - G.reshape(-1, 3).mean(0); f = f if (z.mean(1) * np.cross(z[:, 2] - z[:, 0], z[:, 3] - z[:, 1])).sum() > 0 else f[:, ::-1]; Q.append(f + n0)
                uu = np.tile(np.linspace(0, 1, 9)[None], (5, 1)); vv = np.tile(np.array([0, .42, .72, .95, 1.])[:, None], (1, 9)); UV.append(np.stack([(uu * .10 + (k % 7) * .105 + .01), 1 - (vv * .92 + .04)], -1).reshape(-1, 2)); n0 += 45
        ss = np.linspace(-ws.sum(), ws.sum(), 25); G = []
        for s in ss:
            p, tx, nn = at(s); nn = nn if nn[1] > 0 or abs(nn[1]) < .3 and nn[0] * p[0] > 0 else -nn; k = min(6, int(np.searchsorted(np.cumsum(ws), abs(s) - 1e-6))); hg = np.array(_TH[0 if up else 1])[k] * 1e-3 * h.info["scale"] ** .5
            G.append([np.r_[p + nn * o, ze + sg * (hg * a_ + .001 * old)] for o, a_ in ((-.0095, 1.0), (-.0085, .62), (-.0045, .70), (.0001, .74), (.0012, .92), (.0008, 1.35), (-.002, 1.7))])
        G = np.array(G); V.append(G.reshape(-1, 3)); f = _rings(G); z = G[12, 3:6]; c_ = np.cross(G[13, 4] - G[12, 4], G[12, 5] - G[12, 4]); f = f if np.sign((np.cross(*(lambda q: (q[2] - q[0], q[3] - q[1]))(G.reshape(-1, 3)[f[12 * 6 + 4]])))[1]) > 0 else f[:, ::-1]; Q.append(f + n0); uu = np.tile(np.linspace(0, 1, 25)[:, None], (1, 7)); vv = np.tile(np.linspace(0, 1, 7)[None], (25, 1)); UV.append(np.stack([.76 + vv * .105, .04 + uu * .92], -1).reshape(-1, 2))
        V = np.concatenate(V); Q = np.concatenate(Q); W = np.zeros((len(V), len(BONES))); W[:, BI["head" if up else "jaw"]] = 1; ex = {}
        for n, D in full.items():
            d = D[ids]
            if np.abs(d).max() > 2e-4: X = np.c_[R - R.mean(0), np.ones(len(R))]; M = np.linalg.lstsq(X, d, rcond=1e-3)[0]; ex[n] = np.c_[V - R.mean(0), np.ones(len(V))] @ M
        parts.append(Mesh(V, Q, np.concatenate(UV), W, ex, None, ["teeth"], None, None, None, h.J))
    m = join(parts); N = normals(m.V, m.F, m.weld); return m


def _islands(T, U):
    e = np.concatenate([T[:, [k, (k + 1) % 4]] for k in range(4)]) if T.shape[1] == 4 else np.concatenate([T[:, [k, (k + 1) % 3]] for k in range(3)]); e = e[(e >= 0).all(1)]
    return sp.csgraph.connected_components(sp.csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(U), len(U))), directed=False)[1], U


# ---------------------------------------------------------------- masks and cavity shading of the base mesh (cached)
@functools.lru_cache(None)
def _masks():
    f = CACHE + "/masks5.npy"
    if os.path.exists(f): return np.load(f)
    C = canon(); b = base(); A = np.zeros((len(C), len(ANAMES))); Q = b["Q"][b["M"] == 0]; F = np.r_[Q[:, :3], Q[:, [0, 2, 3]]]; import bpy; from mathutils.bvhtree import BVHTree
    eyes = np.isin(b["M"], [b["names"].index(f"helper-{s}-eye") for s in "lr"]); T = BVHTree.FromPolygons(C.tolist(), Q.tolist() + b["Q"][eyes].tolist()); N = normals(C, F); n = 40; k = np.arange(n) + .5; z = np.sqrt(1 - k / n); ph = k * np.pi * (3 - 5 ** .5); loc = np.stack([np.sqrt(1 - z * z) * np.cos(ph), np.sqrt(1 - z * z) * np.sin(ph), z], 1); D = .028
    for i in np.unique(Q):
        nn = N[i]; t = np.cross(nn, [0, 0, 1.] if abs(nn[2]) < .9 else [1., 0, 0]); t /= np.linalg.norm(t); d = loc @ np.stack([t, np.cross(nn, t), nn]); o = C[i] + nn * 4e-4; A[i, 0] = np.mean([1 if h[0] is None else min(1, h[3] / D) for h in (T.ray_cast(o.tolist(), q.tolist(), D) for q in d)])
    def tg(*names):
        m = np.zeros(len(C))
        for q in names: i, d = target(q); m[i] = np.maximum(m[i], np.linalg.norm(d, axis=1))
        return np.clip(m / np.percentile(m[m > 0], 90), 0, 1)
    A[:, 1] = tg("ears/l-ear-scale-incr", "ears/r-ear-scale-incr"); A[:, 2] = tg("nose/nose-volume-incr", "nose/nose-point-width-incr"); A[:, 3] = tg("cheek/l-cheek-volume-incr", "cheek/r-cheek-volume-incr")
    lab, U = _islands(b["T"][b["M"] == 0], b["UV"]); q, t = Q.ravel(), b["T"][b["M"] == 0].ravel()
    for (x, y), k in (((.84, .08), 4), ((.045, .59), 5), ((.12, .59), 5)): i = lab[t[np.argmin(np.linalg.norm(b["UV"][t] - (x, y), axis=1))]]; A[q[lab[t] == i], k] = 1
    os.makedirs(CACHE, exist_ok=True); np.save(f, A); return A


# ---------------------------------------------------------------- uv: a layout of its own for close-ups
def own_uv(m, strip=.09, faces=1.0):
    """new uv for a part (head, hands, bust): the skin fills the whole texture and the face gets most of it. Then skin(m, 1024..2048). Eyes, teeth, hair keep theirs"""
    m = m.copy(); g = m.gnames.index("body"); q = m.Q[m.G == g]; q3 = np.where(q[:, 3:] < 0, q[:, 2:3], q[:, 3:]); T = np.c_[q[:, :3], q3]; lab, _ = _islands(T, m.UV); P = m.B; ar = np.linalg.norm(np.cross(P[T[:, 2]] - P[T[:, 0]], P[T[:, 3]] - P[T[:, 1]]), axis=1) / 2; c = P[T].mean(1); uc = m.UV[T].mean(1)
    J = _cj(); e = (J["eyeL"] + J["eyeR"]) / 2; f = e + [0, 0, -.025]; imp = 1 + faces * (3.2 * np.exp(-(np.linalg.norm((c - f) * [1, .8, .8], axis=1) / .062) ** 2) * (c[:, 1] > .09) + 1.2 * np.exp(-(np.linalg.norm(c - J["eyeL"], axis=1) / .02) ** 2) + 1.2 * np.exp(-(np.linalg.norm(c - J["eyeR"], axis=1) / .02) ** 2)); fl = lab[T[:, 0]]; ids = np.unique(fl); S = {i: (ar * imp)[fl == i].sum() for i in ids}; mx = max(S.values()); main = [i for i in ids if S[i] > .22 * mx]; rest = [i for i in ids if i not in main]; pad = .006; UV = m.UV.copy()
    def put(i, x0, y0, x1, y1, warp):
        k = np.unique(T[fl == i]); u = m.UV[k]; lo, hi = u.min(0), u.max(0); n = (u - lo) / (hi - lo)
        if warp:
            for a in (0, 1): b = (uc[fl == i][:, a] - lo[a]) / (hi[a] - lo[a]); h, ed = np.histogram(b, 48, (0, 1), weights=(ar * imp)[fl == i]); h = nd.gaussian_filter1d(h / h.sum(), 3, mode="nearest") * .72 + .28 / 48; cd = np.r_[0, np.cumsum(h)]; n[:, a] = np.interp(n[:, a], ed, cd / cd[-1])
        UV[k] = np.stack([x0 + pad + n[:, 0] * (x1 - x0 - 2 * pad), y0 + pad + n[:, 1] * (y1 - y0 - 2 * pad)], 1)
    st = strip if rest else 0; tot = sum(S[i] for i in main); x = 0
    for i in sorted(main, key=lambda i: m.UV[T[fl == i]][..., 0].mean()): w = S[i] / tot; put(i, x, st, x + w, 1, True); x += w
    sz = {i: np.sqrt(S[i]) for i in rest}; tot = sum(sz.values()); x = 0
    for i in rest: w = sz[i] / tot; put(i, x, 0, x + w, st, False); x += w
    m.UV = UV; return m


@functools.lru_cache(None)
def _cj():
    C = canon(); b = base()["J"]; J = {k: C[b[v + "____head"]].mean(0) for k, v in _HEADOF.items() if not k.startswith("toe")}
    for q in "LR":
        for i in range(1, 6): t = "2" if i == 1 else "3"; J[f"toe{i}{q}"] = C[b[f"toe{i}-{t}.{q}____head"]].mean(0); J[f"toe{i}{q}t"] = C[b[f"toe{i}-{t}.{q}____tail"]].mean(0)
        for i, f in enumerate(_F): J[f"{f}{q}t"] = C[b[f"finger{i+1}-3.{q}____tail"]].mean(0)
    return J


def _raster(m, S):
    """texels covered by the mesh in uv space: triangle, barycentric, and the nearest covered texel for every empty one. Cached on disk"""
    F, U = m.F, m.UV; fn = f"{CACHE}/ras_{hashlib.md5(U.astype('f4').tobytes() + F.astype('i4').tobytes()).hexdigest()[:14]}_{S}.npz"
    if os.path.exists(fn):
        try: z = np.load(fn); return {k: z[k] for k in z.files}
        except Exception: pass
    x, y = U[:, 0] * S - .5, (1 - U[:, 1]) * S - .5; X, Y = x[F], y[F]; x0, x1 = np.floor(X.min(1)).astype(int) - 1, np.ceil(X.max(1)).astype(int) + 1; y0, y1 = np.floor(Y.min(1)).astype(int) - 1, np.ceil(Y.max(1)).astype(int) + 1; w = x1 - x0 + 1; n = w * (y1 - y0 + 1); D = (X[:, 1] - X[:, 0]) * (Y[:, 2] - Y[:, 0]) - (X[:, 2] - X[:, 0]) * (Y[:, 1] - Y[:, 0]); D = np.where(np.abs(D) < 1e-9, 1e-9, D)
    he = np.stack([np.abs(D) / np.maximum(np.hypot(X[:, (k + 2) % 3] - X[:, (k + 1) % 3], Y[:, (k + 2) % 3] - Y[:, (k + 1) % 3]), 1e-9) for k in range(3)], 1); T = np.full(S * S, -1, np.int32); B = np.zeros((S * S, 2), np.float32)
    for strict in (False, True):
        a = 0
        while a < len(F):
            b = a + max(1, int(np.searchsorted(np.cumsum(n[a:]), 6e6))); r = np.arange(a, min(b, len(F))); a = r[-1] + 1; t = np.repeat(r, n[r]); o = np.arange(len(t)) - np.repeat(np.r_[0, np.cumsum(n[r])[:-1]], n[r]); px = x0[t] + o % w[t]; py = y0[t] + o // w[t]
            b1 = ((px - X[t, 0]) * (Y[t, 2] - Y[t, 0]) - (X[t, 2] - X[t, 0]) * (py - Y[t, 0])) / D[t]; b2 = ((X[t, 1] - X[t, 0]) * (py - Y[t, 0]) - (px - X[t, 0]) * (Y[t, 1] - Y[t, 0])) / D[t]; b0 = 1 - b1 - b2; tol = 0 if strict else .75
            k = (b0 * he[t, 0] >= -tol) & (b1 * he[t, 1] >= -tol) & (b2 * he[t, 2] >= -tol) & (px >= 0) & (py >= 0) & (px < S) & (py < S); i = py[k] * S + px[k]; T[i] = t[k]; q = np.clip(np.stack([b0[k], b1[k], b2[k]], 1), 0, 1); q /= q.sum(1, keepdims=True); B[i] = q[:, 1:]
    idx = np.flatnonzero(T >= 0); lut = np.full(S * S, -1, np.int32); lut[idx] = np.arange(len(idx)); d, (iy, ix) = nd.distance_transform_edt((T < 0).reshape(S, S), return_indices=True); z = dict(idx=idx.astype(np.int32), f=T[idx], b=B[idx], near=lut[iy * S + ix].ravel(), d=np.minimum(d, 255).astype(np.uint8)); os.makedirs(CACHE, exist_ok=True); tmp = fn + f".{os.getpid()}.npz"; np.savez(tmp, **z); os.replace(tmp, fn); return z


# ---------------------------------------------------------------- the face canvas: head unrolled round a vertical axis, 8 px per mm, everything on a face is drawn here
PX, U0, U1, W0, W1 = 8., -130., 130., -150., 82.
CW, CH = int((U1 - U0) * PX), int((W1 - W0) * PX)
def face_uw(B):
    """canonical points -> (u, w) mm: along the skin round the head from the nose line (person's left is +), up from the eye centres"""
    e = _cj()["eyeL"]; return np.arctan2(-B[..., 0], B[..., 1] - .045) * 85., (B[..., 2] - e[2]) * 1e3


def smooth(a, lo, hi): t = np.clip((a - lo) / (hi - lo), 0, 1); return t * t * (3 - 2 * t)
def _curve(pts, n=40):
    p = np.asarray(pts, float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; q = np.linspace(0, t[-1], n)
    if len(p) > 2: from scipy.interpolate import PchipInterpolator as C; return np.stack([C(t, p[:, 0])(q), C(t, p[:, 1])(q)], 1)
    return np.stack([np.interp(q, t, p[:, 0]), np.interp(q, t, p[:, 1])], 1)


class Canvas:
    def __init__(s): from PIL import Image, ImageDraw; s.im = Image.new("F", (CW, CH), 0.); s.d = ImageDraw.Draw(s.im)
    def line(s, p, v, w=1):
        """polyline in mm; v value per point or one number"""
        q = [((a - U0) * PX, (W1 - b) * PX) for a, b in p]; v = np.broadcast_to(v, (len(q),))
        for i in range(len(q) - 1): s.d.line([q[i], q[i + 1]], fill=float((v[i] + v[i + 1]) / 2), width=int(w))
    def poly(s, p, v=1.): s.d.polygon([((a - U0) * PX, (W1 - b) * PX) for a, b in p], fill=float(v))
    def get(s, sig=0): a = np.asarray(s.im, np.float32); return nd.gaussian_filter(a, sig * PX) if sig else a


BROW = [(10.5, 11.5, 3.4), (17, 14.8, 4.2), (26, 17.0, 3.9), (35, 17.0, 3.1), (43, 14.6, 2.2), (51, 10.2, .9)]                    # u, w, half width
LIPU = [(0, -58.9), (4.3, -57.0), (8, -57.6), (12, -59.3), (16, -62.5), (19, -66.0), (20.8, -68.9)]; LIPL = [(20.8, -68.9), (18.5, -70.9), (15, -73.0), (10, -75.0), (5, -76.0), (0, -76.3)]
def hairline(au, style="short", age=30, gender=1):
    """lowest w (mm) with hair at |u|"""
    rec = (6 + 16 * smooth(age, 30, 75)) * gender; f = np.interp(au, [0, 28, 44, 56, 66, 73, 80, 86, 90, 108, 122, 134, 160, 267], [64, 65 + rec * .5, 60 + rec, 48 + rec * .5, 28, 8, -16, -22, 14, 26, 16, -30, -44, -50])
    if style == "bald_ring": f = np.where(au < 78, 400, f)
    return f


def _face_layers(age, gender, r, brow, beard, gray):
    """everything drawn on the face canvas: h* are depths in mm, the rest are coverages 0..1"""
    a = smooth(age, 24, 84); L = {}; lines = {.28: Canvas(), .55: Canvas(), 1.3: Canvas()}; two = (-1, 1)
    def wr(pts, amp, wid, jit=.5, n=40):
        p = _curve(pts, n); j = nd.gaussian_filter1d(r.normal(0, 1, (n, 2)), 3, axis=0) * jit * 2.2; t = np.linspace(0, 1, n); br = .65 + .35 * np.sin(t * r.uniform(5, 14) + r.uniform(0, 6)); lines[wid].line(p + j, -amp * np.sin(np.pi * np.clip(t, .02, .98)) ** .55 * br)
    for k, w in enumerate((23.5, 30, 37, 44.5, 52)):                                                              # forehead
        am = a * (.10 + .30 * a) * (1, 1.15, 1.1, .9, .6)[k] * r.uniform(.8, 1.15)
        for q in range(2 if r.random() < .55 else 1):
            c = r.uniform(-14, 14); x = r.uniform(26, 44); u = np.linspace(c - x, c + x, 9); wr(np.stack([u, w + 3.2 * np.exp(-((np.abs(u) - 30) / 15) ** 2) - 2.0 * np.exp(-(u / 9) ** 2) + q * r.uniform(1.5, 3) + r.normal(0, .5, 9)], 1), am * (1, .5)[q], .55 if a > .3 else .28, .4, 70)
    for sd in two:
        wr([(sd * 4.6, 3), (sd * 5.8, 10), (sd * 6.4, 17), (sd * 5.2, 23)], .06 + .32 * a, .55, .2)                                                  # frown lines
        for q, an in enumerate(np.radians(r.normal([-38, -20, -4, 13, 30], 4))): l = r.uniform(9, 14 + 12 * a); o = 46.5 + r.uniform(0, 2.5); wr([(sd * o, -1.5 + q * .7), (sd * (o + l * .5 * np.cos(an)), -1.5 + q * .7 + l * .5 * np.sin(an) - .6), (sd * (o + l * np.cos(an)), -1.5 + q * .7 + l * np.sin(an) - 2.2)], a * .27, .28 if a < .4 else .55, .3)
        for q in range(5): w = -8.5 - q * 2.3; wr([(sd * (15 + q), w + 1.5), (sd * 24, w - 2.4), (sd * 34, w - 2.8), (sd * (45 - q), w + 1.8)], (.03 + .17 * a) * (1 - q * .12), .28, .5)                         # under the eye
        wr([(sd * 14, -8), (sd * 20, -15.5), (sd * 31, -20), (sd * 42, -17)], .10 + .42 * a, 1.3, .3)                                              # bag edge
        wr([(sd * 15.5, -33), (sd * 20, -42), (sd * 25.5, -53), (sd * 28.5, -64)], .10 + .75 * a, 1.3, .3); wr([(sd * 16.5, -35), (sd * 21, -44), (sd * 26, -54), (sd * 28, -62)], .02 + .30 * a, .55, .4)       # nasolabial
        wr([(sd * 22.5, -70), (sd * 25, -79), (sd * 25.5, -90)], .5 * a, 1.3, .3); wr([(sd * 23.5, -71), (sd * 26, -80), (sd * 25, -88)], .2 * a, .55, .3)                    # mouth corner down
        if a > .35:
            for q in range(16): u, w = r.uniform(38, 78), r.uniform(-78, -14); l = r.uniform(8, 20); an = np.radians(r.normal(-68 - (u - 55) * .5, 14)); wr([(sd * u, w), (sd * (u + l * .5 * np.cos(an) + r.normal(0, 1)), w + l * .5 * np.sin(an)), (sd * (u + l * np.cos(an)), w + l * np.sin(an))], (a - .35) * .24, .28, .5)     # cheeks
    for u in np.arange(-17, 18, 2.4) + r.normal(0, .5, 15): wr([(u, -57.6 - .012 * u * u), (u * 1.08, -53.5), (u * 1.14, -50.5)], max(0, a - .3) * (.30 if gender < .5 else .2), .28, .2, 14); wr([(u, -76.4 + .013 * u * u), (u * 1.05, -80), (u * 1.05, -82.5)], max(0, a - .45) * .2, .28, .2, 14)
    wr([(-15, -82.5), (0, -84.5), (15, -82.5)], .22, 1.3, .2)                                                                                       # chin crease
    for w in (-108, -116, -124, -133): wr([(-75, w + 9), (-40, w + 2), (0, w), (40, w + 2), (75, w + 9)], .05 + .32 * a, .55, .7, 70); wr([(-60, w + 5), (-20, w - 4), (20, w - 4), (60, w + 5)], .22 * max(0, a - .3), .28, .9, 70)
    h = 0
    for s_, c in lines.items(): g = c.get(s_) * (s_ * PX * 2.5066); h = h + g - .45 * nd.gaussian_filter(np.asarray(c.im, np.float32), s_ * PX * 2.6) * (s_ * PX * 2.6 * 2.5066)
    L["wrinkle"] = np.clip(h, -1.6, .5)
    d = np.zeros((CH, CW), np.float32); n = 60000; u, w = r.uniform(U0, U1, n), r.uniform(-100, 70, n); dens = .35 + .65 * np.maximum(np.exp(-((np.abs(u) - 22) / 22) ** 2 - ((w + 30) / 24) ** 2), np.exp(-(u / 16) ** 2)); k = r.random(n) < dens; np.add.at(d, (((W1 - w[k]) * PX).astype(int), ((u[k] - U0) * PX).astype(int)), r.uniform(.4, 1.2, k.sum()) * dens[k]); L["pore"] = nd.gaussian_filter(d, 1.35) * 11.4          # pores
    c = Canvas(); c.poly(np.r_[_curve(LIPU, 30), _curve(LIPL, 30)[1:], (_curve(LIPL, 30) * [-1, 1])[::-1], (_curve(LIPU, 30) * [-1, 1])[::-1][:-1]]); L["lip"] = c.get(.45)
    q = nd.gaussian_filter(r.normal(0, 1, (CH, CW)).astype(np.float32), (7, 1.5)); L["lipline"] = np.clip(q / q.std(), -2.5, 1.2) * L["lip"]
    b = np.array(BROW); s_ = np.linspace(0, 1, len(b)); c = Canvas(); hs = {}                                                                         # eyebrows hair by hair
    N = int((430 if gender > .5 else 330) * brow * (1 if age > 12 else .75) * (1 - .35 * smooth(age, 55, 85)))
    for sd in two:
        t = np.sort(r.beta(1.05, 1.15, N)); m_ = r.uniform(-1, 1, N) * (1 - .15 * t); cu, cw, hw = (np.interp(t, s_, b[:, i]) for i in range(3)); hw = hw * (.62 if gender < .5 else 1) * brow ** .4
        an = np.radians(np.interp(t, [0, .12, .35, .7, 1], [78, 58, 30, 6, -22]) - m_ * np.interp(t, [0, .3, 1], [6, 26, 14]) + r.normal(0, 7, N)); l = np.interp(t, [0, .3, .75, 1], [5.2, 7.6, 7.0, 4.6]) * r.uniform(.7, 1.15, N) * (1 if gender > .5 else .85)
        for i in range(N): u, w = cu[i] - .3 * l[i] * np.cos(an[i]), cw[i] + m_[i] * hw[i] - .25 * l[i] * np.sin(an[i]); da = np.radians(r.normal(-9, 5)); g = 1.0 if r.random() > gray * .75 else -1.; p = [(u, w), (u + .5 * l[i] * np.cos(an[i]), w + .5 * l[i] * np.sin(an[i])), (u + .93 * l[i] * np.cos(an[i] + da), w + .93 * l[i] * np.sin(an[i] + da))]; c.line([(sd * x, y) for x, y in p], [g, g * .95, g * .35], 1 if r.random() < .6 else 2)
    e = np.asarray(c.im, np.float32); L["brow"] = nd.gaussian_filter(np.abs(e), .55); L["browg"] = nd.gaussian_filter(np.maximum(-e, 0), .55); L["browsoft"] = nd.gaussian_filter(np.abs(e), 7)
    c = Canvas(); c.poly([(84, 6), (75, 8), (71, -6), (66, -28), (56, -46), (40, -55), (30, -57), (25, -62), (22, -68), (23, -76), (12, -80), (0, -81), (0, -140), (60, -135), (84, -70)]); c.poly([(0, -52), (12, -51), (21, -53.5), (27, -60), (26, -70), (21.5, -68.9), (16, -62), (8, -57), (0, -58)]); m_ = np.asarray(c.im); m_ = np.maximum(m_, m_[:, ::-1]); m_ = nd.gaussian_filter(m_, 2.6 * PX) * (1 - L["lip"]); L["beard"] = m_
    c = Canvas(); n = int(15000 * min(1, beard * 1.4)); u, w = r.uniform(-88, 88, n), r.uniform(-138, 8, n); k = m_[((W1 - w) * PX).astype(int), ((u - U0) * PX).astype(int)] * smooth(w, -128, -98) > r.uniform(.12, .75, n); ln = .5 + 2.6 * max(0, beard - .4)
    for x, y in zip(u[k], w[k]): an = np.radians(-90 + np.sign(x) * min(28, abs(x) * .5) + r.normal(0, 16)); l = ln * r.uniform(.6, 1.3); c.line([(x, y), (x + l * np.cos(an), y + l * np.sin(an))], (1. if r.random() > gray else -1.), 1)
    e = np.asarray(c.im, np.float32); L["stub"] = nd.gaussian_filter(np.abs(e), .5); L["stubg"] = nd.gaussian_filter(np.maximum(-e, 0), .5)
    c = np.zeros((CH, CW), np.float32); yy, xx = np.mgrid[-24:25, -24:25] / PX
    for _ in range(int(r.integers(4, 11))): u, w, q = r.uniform(-75, 75), r.uniform(-110, 60), r.uniform(.35, 1.5) ** 1.3; i, j = int((W1 - w) * PX), int((u - U0) * PX); c[i - 24:i + 25, j - 24:j + 25] += smooth(-np.hypot(xx, yy * r.uniform(.85, 1.2)), -q, -q * .55) * r.uniform(.5, 1)
    L["mole"] = c; return L


# ---------------------------------------------------------------- skin
_A0, _KM, _KH = np.array([.88, .80, .55]), np.array([.62, 1.0, 1.35]), np.array([.10, 1.0, .80])
def skin_rgb(M, H): return _A0 * np.exp(-np.maximum(M, .02)[..., None] * _KM - np.maximum(H, .0)[..., None] * _KH)          # melanin, blood -> linear colour
def to_srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def to_lin(c): c = np.asarray(c, float); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def hair_rgb(age=27, color=None): return np.array(color if color is not None else (.016, .011, .008))
def grayness(age, seed=0): return float(smooth(age + np.random.default_rng(seed + 77).normal(0, 6), 38, 82)) if age > 30 else 0.


@functools.lru_cache(16)
def _lat(seed): return np.random.default_rng(seed).uniform(-1, 1, (48, 48, 48)).astype(np.float32)
def noise3(P, mm, seed):
    """smooth 3d noise (-1..1), P in mm"""
    c = P / mm + seed * 7.31; i = np.floor(c); f = c - i; return nd.map_coordinates(_lat(seed % 16), (i + f * f * (3 - 2 * f)).T, order=1, mode="grid-wrap", prefilter=False)


def skin(m, size=2048, tone=.5, age=None, extra=None, seed=None, scalp=None, beard=None, brow=1., hair=None, gender=None):
    """albedo (sRGB), normal (GL, three.js scaling), ORM as uint8 arrays for the uv of m (whole body = MakeHuman layout, or a part after own_uv).
    tone 0 very fair .. .5 brown .. 1 very dark; beard 0..1 stubble; brow thickness; hair linear rgb of hair; scalp = hair style whose roots are painted on the head
    extra: pale dirt bruise wet makeup blood veins blush circles freckles, each 0..1"""
    I = m.info; age = I.get("age", 30) if age is None else age; gender = I.get("gender", 1) if gender is None else gender; seed = I.get("seed", 0) if seed is None else seed; X = dict(pale=0, dirt=0, bruise=0, wet=0, makeup=0, blood=0, veins=0, blush=0, circles=.3, freckles=0); X.update(extra or {}); r = np.random.default_rng(seed * 17 + 3)
    adult = smooth(age, 13, 18); beard = .30 * adult * gender if beard is None else beard; gray = grayness(age, seed); a = smooth(age, 24, 84); o = float(np.clip((age - 45) / 40, 0, 1)); hc = hair_rgb(age, hair); g = m.pick("body"); R = _raster(g, size); F, f, b = g.F, R["f"], R["b"]; b3 = np.c_[1 - b.sum(1), b]
    def at(q): return np.einsum("nk,nk...->n...", b3, q[F][f] if q.ndim == 1 else q[F[f]])
    B = at(g.B); N = at(normals(g.B, F, g.weld)); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; A = at(g.A); P = B * 1e3; ao = np.clip(A[:, 0], 0, 1); J = _cj(); n = lambda mm, k: noise3(P, mm, k + seed * 13); u, w = face_uw(B); au = np.abs(u); G = lambda u0, w0, su, sw: np.exp(-((au - u0) / su) ** 2 - ((w - w0) / sw) ** 2)
    inner = np.clip(A[:, 4] + A[:, 5], 0, 1); hd = smooth(B[:, 2], 1.425, 1.47) * (np.abs(B[:, 0]) < .105); face = hd * (1 - inner); fi = np.flatnonzero((face > 0) & (au < 129)); L = _face_layers(age, gender, r, brow, beard, gray)
    tx = np.sqrt((np.linalg.norm(np.cross(g.V[F[:, 1]] - g.V[F[:, 0]], g.V[F[:, 2]] - g.V[F[:, 0]]), axis=1) / 2)); uvA = np.sqrt(np.abs((lambda p_, q_: p_[:, 0] * q_[:, 1] - p_[:, 1] * q_[:, 0])(g.UV[F[:, 1]] - g.UV[F[:, 0]], g.UV[F[:, 2]] - g.UV[F[:, 0]])) / 2) * size; mmpx = float(np.median((tx / np.maximum(uvA, 1e-9))[f[fi]])) * 1e3 if len(fi) else 1.; pre = max(0, .45 * mmpx * PX - .5)
    def cv(k):
        q = np.zeros(len(f), np.float32); im = nd.gaussian_filter(L[k], pre) if pre > .3 else L[k]; q[fi] = nd.map_coordinates(im, [(W1 - w[fi]) * PX, (u[fi] - U0) * PX], order=1, prefilter=False) * face[fi]; return q
    M0 = .18 + 1.75 * tone ** 1.25; H0 = .27 + .05 * gender + .04 * (age < 12); M = M0 * (1 + .10 * n(48, 1) + .08 * n(15, 2) + .06 * n(4.5, 3)); Hb = H0 * (1 + .22 * n(33, 4) + .22 * n(9, 5) + .16 * n(2.6, 6)); h = .016 * n(1.05, 7) + .022 * n(2.6, 8) + .03 * n(7, 9); rough = .53 + .05 * n(12, 10) + .04 * a
    cav = 1 - np.abs(n(1.9, 11)) - np.abs(n(3.1, 12)); h += .03 * (.6 + a) * np.clip(cav, -.2, 1) * (1 - hd)                                                              # crossing fine lines on the body
    # face
    lip = cv("lip"); pore = cv("pore"); wri = cv("wrinkle"); bl = 1 + X["blush"]; ch = G(43, -27, 15, 12); Hb += face * (.17 * bl * ch + .20 * G(0, -37, 9, 9) + .13 * G(15, -40, 6, 6) + .09 * G(0, -92, 13, 8) + .06 * G(0, 34, 30, 14)) + .20 * A[:, 1]; circ = G(29, -11, 13, 6.5) + .8 * G(31, 4.5, 14, 5.5) + .5 * G(14, -5, 5, 8)
    M += M0 ** .6 * face * ((.10 + .28 * X["circles"] + .16 * a) * circ + .07 * G(0, 40, 48, 20) + .10 * G(0, -66, 27, 15) * (1 - lip) + .05 * smooth(-w, 96, 112)); Hb += face * circ * (.05 + .12 * X["circles"]); M *= 1 - .06 * face * G(38, -40, 20, 22)
    M = M * (1 - lip) + lip * (M * .72 + .10 * M0 + .05 * gender); Hb += lip * (.62 - .12 * gender - .18 * o + .16 * n(3, 13)); rough -= face * (.09 * G(0, 34, 34, 20) + .12 * G(0, -26, 11, 20) + .05 * ch) * (1 - .4 * a) + lip * .13; h += -.075 * pore * (1 - lip) * (.55 + .45 * adult) + wri + .055 * cv("lipline") + .10 * np.clip(lip * (1 - lip) * 4, 0, 1); M += .05 * pore * (1 - lip) - .35 * M0 * np.clip(-wri, 0, .6) * -.55; Hb += .12 * np.clip(-wri, 0, .8)
    mole = cv("mole"); M += 1.9 * mole; h += .16 * mole
    if o > 0: sp_ = smooth(n(7.5, 14) + .35 * n(2.2, 15), .62, .86) * o; M += .75 * sp_ * (.35 + .65 * np.maximum(face, 1 - hd)); Hb += .35 * o * face * smooth(np.abs(n(2.4, 1)) + np.abs(n(5, 2)), .22, .02) * (ch + G(8, -38, 12, 9))
    if X["freckles"]: M += X["freckles"] * 1.1 * smooth(n(1.5, 15), .42, .7) * face * (ch + G(0, -20, 26, 14))
    eyeD = np.minimum(np.linalg.norm(B - J["eyeL"], axis=1), np.linalg.norm(B - J["eyeR"], axis=1)) * 1e3; wl = smooth(-eyeD, -17.6, -16.4) * hd * (1 - A[:, 5]); M *= 1 - .55 * wl; Hb += .45 * wl; rough -= .22 * wl                         # wet lid edge
    # hands and feet
    hm = np.zeros(len(f)); nail = np.zeros(len(f)); palm = np.zeros(len(f)); vein = np.zeros(len(f))
    for q in "LR":
        W_ = J["hand" + q]; near = np.linalg.norm(B - J["midL1" if q == "L" else "midR1"], axis=1) < .17; k = np.flatnonzero(near)
        if len(k):
            p = B[k]; nn = N[k]; ax = J[f"mid{q}1"] - W_; ax /= np.linalg.norm(ax); lt = J[f"index{q}1"] - J[f"pinky{q}1"]; dn = np.cross(ax, lt) * (1 if q == "L" else -1); dn *= np.sign(dn[2]); dn /= np.linalg.norm(dn); lt = np.cross(dn, ax); past = smooth((p - W_) @ ax, -.03, .0); hm[k] = np.maximum(hm[k], past); dors = smooth(nn @ dn, -.15, .45); palm[k] = np.maximum(palm[k], past * smooth(-(nn @ dn), .0, .5)); xy = lambda z: np.stack([(z - W_) @ ax, (z - W_) @ lt], -1) * 1e3; p2 = xy(p); from scipy.spatial import cKDTree
            mc = [xy(J[f"{t}{q}1"]) for t in ("index", "mid", "ring", "pinky")]; rr = np.random.default_rng(seed * 5 + (q == "R"))
            def lin(pts, wid, amp, ji=1.6): c = _curve(pts, 80); c = c + nd.gaussian_filter1d(rr.normal(0, 1, (80, 2)), 6, axis=0) * ji * 3; d = cKDTree(c).query(p2)[0]; return amp * np.exp(-(d / wid) ** 2)
            va = (.16 + .62 * a + .12 * gender) * adult; v = np.zeros(len(k)); mid = lambda i, t=.5: mc[i] * (1 - t) + mc[i + 1] * t
            for i, x0 in ((0, 6), (1, -1), (2, -8)): v = np.maximum(v, lin([(-95, x0 * 1.6), (-40, x0 * 2), (8, x0 * 1.4), mid(i) * [.62, .8], mid(i) * [.98, 1]], 1.25, 1))
            for i in (0, 1): v = np.maximum(v, lin([mid(i) * [.5, .75], mid(i + 1) * [.72, .85]], 1.0, .75, 1.0))
            v = np.maximum(v, lin([(10, 16), (35, 24), mc[0] * [.8, 1.2]], 1.0, .7)); vein[k] = np.maximum(vein[k], v * dors); hh = .55 * va * v * dors
            for i in range(4): hh += (.10 + .28 * a) * lin([(6, mc[i][1] * .35), mc[i] * [.55, .8], mc[i] * [.95, 1]], 2.4, 1, .3) * dors
            pm = 1 - dors                                                                                                                         # palm creases
            for pts, am in (([mc[0] * [.93, 1] + [0, 9], mc[1] * [.72, 1], mc[2] * [.55, .9], mc[3] * [.45, 1.05]], .42), ([mc[3] * [.78, 1.05], mc[2] * [.80, 1], mc[1] * [.86, 1], mid(0) * [.98, 1]], .40), ([mc[0] * [.90, 1] + [0, 10], mc[0] * [.55, .6], (20, 6), (4, 7)], .45), ([(10, 1), mc[1] * [.5, 1]], .2)): hh -= lin(pts, .8, am, .8) * pm * (.7 + .5 * a)
            hh -= .10 * (.5 + a) * np.clip(1 - np.abs(n(2.3, 5))[k] * 3, 0, 1) * dors * past; h[k] += hh
            for t, s_ in (("thumb", 1.22), ("index", 1.), ("mid", 1.05), ("ring", .98), ("pinky", .82)):
                js = [J[f"{t}{q}{i}"] for i in (1, 2, 3)] + [J[f"{t}{q}t"]]
                for i in (0, 1, 2):
                    if t == "thumb" and i == 0: continue
                    d0 = js[i + 1] - js[i]; d1 = js[i] - (js[i - 1] if i else W_); ax1 = d0 / np.linalg.norm(d0) + d1 / np.linalg.norm(d1); ax1 /= np.linalg.norm(ax1); z = (p - js[i]) * 1e3; tt = z @ ax1; rad = np.linalg.norm(z - tt[:, None] * ax1, axis=1); inn = smooth(-rad, -13.5 * s_, -10.5 * s_) * (np.abs(tt) < 24)
                    nd_ = np.cross(ax1, np.cross(dn, ax1)) if t != "thumb" else (lambda e: e / np.linalg.norm(e))(np.cross(ax1, np.cross((dn + lt * 1.1) / 1.5, ax1))); ds = smooth(nn @ nd_, .05, .6); ps = smooth(-(nn @ nd_), .05, .6); wv = tt + .9 * n(5, 8)[k] + .6 * n(2.2, 9)[k]; q_ = (.55 + .85 * a)
                    if i:
                        for of, am in ((-5.6, .10), (-3.6, .17), (-1.6, .25), (.3, .27), (2.3, .2), (4.5, .11)): h[k] -= inn * ds * am * q_ * np.exp(-((wv - of * s_) / .42) ** 2)
                        h[k] += inn * ds * .28 * np.exp(-(tt / 4.6) ** 2); 
                        for of in ((-.9, 1.1) if i == 1 else (.2,)): h[k] -= inn * ps * .42 * np.exp(-((wv * .6 + tt * .4 - of) / .55) ** 2)
                    else:
                        for of in (17, 20): h[k] -= inn * ps * .34 * np.exp(-((wv * .5 + tt * .5 - of * s_) / .6) ** 2)
                    M[k] += inn * ds * .26 * M0 * np.exp(-((tt - (0 if i else -2)) / (5.5 if i else 8)) ** 2) * (1 + .5 * n(3, 3)[k]); Hb[k] += inn * (.13 * ds * np.exp(-(tt / 6) ** 2) + .16 * smooth(tt, 8, 24) * (i == 2))
                    if i == 2:
                        top = np.percentile(tt[inn > .5], 99.7) if (inn > .5).any() else 24; lat = z @ np.cross(ax1, nd_); e = (np.abs(lat) / (4.9 * s_)) ** 2.6 + (np.abs(tt - top + 8.4 * s_) / (6.3 * s_)) ** 3; nl = smooth(-e, -1.12, -.9) * smooth(nn @ nd_, .1, .4) * inn; nail[k] = np.maximum(nail[k], nl); h[k] += .16 * nl - .22 * np.exp(-((e - 1.15) / .16) ** 2) * inn * ds + nl * .02 * np.cos(lat * 5); M[k] = M[k] * (1 - .62 * nl) - .1 * nl * smooth(-(tt - top + 8.4 * s_), 3.4 * s_, 5.2 * s_); Hb[k] = Hb[k] * (1 - .25 * nl); edge = nl * smooth(tt - top + 8.4 * s_, 4.6 * s_, 5.4 * s_); M[k] = M[k] * (1 - .7 * edge); Hb[k] *= 1 - .8 * edge
        for i in range(1, 6):                                                                                                                      # toe nails
            j0, j1 = J[f"toe{i}{q}"], J[f"toe{i}{q}t"]; ax1 = (j1 - j0) / np.linalg.norm(j1 - j0); s_ = (1.5, .8, .75, .7, .65)[i - 1]; k = np.flatnonzero(np.linalg.norm(B - (j0 + j1) / 2, axis=1) < .02 * max(1, s_))
            if len(k): z = (B[k] - j0) * 1e3; tt = z @ ax1; lt1 = np.cross(ax1, [0, 0, 1.]); lat = z @ (lt1 / np.linalg.norm(lt1)); top = np.percentile(tt, 99); e = (np.abs(lat) / (5 * s_)) ** 2.6 + (np.abs(tt - top + 6.5 * s_) / (5 * s_)) ** 3; nl = smooth(-e, -1.15, -.9) * smooth(N[k, 2], .3, .6); nail[k] = np.maximum(nail[k], nl); h[k] += .15 * nl; M[k] *= 1 - .5 * nl
    sole = smooth(-N[:, 2], .5, .85) * (B[:, 2] < .05); pl = np.clip(palm + sole, 0, 1) * (1 - nail); M = M * (1 - .60 * pl) + .04 * pl; Hb += .20 * pl; rough -= .03 * pl + .20 * nail - .02 * hm
    for q in ("foreL", "foreR", "shinL", "shinR"): d = np.linalg.norm(B - J[q] - (np.array([0, -.03, 0]) if q[0] == "f" else np.array([0, .035, 0])), axis=1); M += .22 * M0 * np.exp(-(d / .04) ** 2); h -= .16 * np.exp(-(d / .035) ** 2) * np.clip(1 - np.abs(n(5, 6)) * 3, 0, 1)
    # colour
    if X["pale"]: p = X["pale"]; M *= 1 - .38 * p; Hb *= 1 - .72 * p; M += .10 * p * circ * face
    M = M * (1 - inner) + inner * .06; Hb = Hb * (1 - inner) + inner * 1.5; rough = rough * (1 - inner) + .3 * inner; C = skin_rgb(M, Hb); vv = np.clip(vein * (.25 + .5 * a + .3 * (1 - tone) + .5 * X["pale"]), 0, 1)
    def lay(col, k): nonlocal C; k = np.clip(k, 0, 1)[:, None]; C = C * (1 - k) + np.asarray(col) * k
    lay(C * [.74, .92, 1.02], vv * .55)
    # veins: broken up by a second noise, else they close to rings
    if X["veins"]: vn = (smooth(np.abs(n(26, 9) + .45 * n(9, 10)), .075, .0) * smooth(n(30, 31), -.05, .45) + .7 * smooth(np.abs(n(15, 3) + .4 * n(5, 4)), .06, .0) * smooth(n(21, 33), .0, .5)) * (1 - .85 * np.clip(palm, 0, 1)); lay(C * [.42, .45, .62], vn * X["veins"] * .85 * (1 - inner)); h += .12 * vn * X["veins"]
    if X["pale"]: lum = C @ [.2126, .7152, .0722]; lay(lum[:, None] * [.93, 1.0, .97], np.full(len(f), .45 * X["pale"])); lay([.20, .17, .20], lip * .5 * X["pale"])
    if X["bruise"]: bz = X["bruise"] * np.clip(G(46, -10, 13, 9) * (u > 0) + .8 * G(62, -62, 14, 9) * (u < 0) + .7 * smooth(n(40, 6), .45, .8) * (1 - hd), 0, 1) * (.75 + .35 * n(5, 7)); lay(C * [.62, .60, .30], smooth(bz, .05, .4) * .55); lay([.085, .022, .045], smooth(bz, .30, .95) * .62)
    if beard > 0: bm = cv("beard") * face; lay(C * [.66, .74, .82] + [.002, .003, .004], bm * min(1, .25 + beard) * .62 * adult); st, sg = cv("stub"), cv("stubg"); lay(hc * 1.4, (st - sg) * .75); lay([.42, .41, .39], sg * .75); h += .05 * st; rough += .05 * bm
    cb, cg = cv("brow"), cv("browg"); lay(hc * 2, cv("browsoft") * .30); lay(hc, np.clip((cb - cg) * 1.15, 0, 1) * .93); lay([.45, .44, .42], cg * .85); h += .10 * cb; rough += .06 * cb
    lash = np.exp(-((eyeD - 17.4) / 1.0) ** 2) * hd * smooth(w, -1.5, 1.5) * smooth(au, 13, 17); lay(hc, lash * (.45 + .4 * X["makeup"]) * (age > 1))
    if scalp: e0 = np.array([0, .028, _cj()["eyeL"][2] + .035]); q = B - e0; z = q / np.linalg.norm(q, axis=1, keepdims=True); rho = np.arccos(np.clip(z @ np.array([0, -.42, .907]), -1, 1)); ph = np.arctan2(z[:, 0], z @ np.array([0, .907, .42])); qq = np.stack([np.cos(ph) * 26 * np.sin(rho) ** .5, np.sin(ph) * 26 * np.sin(rho) ** .5, rho * 5], 1); st = nd.map_coordinates(_lat(3), (qq * 1.7).T, order=1, mode="grid-wrap") * .6 + nd.map_coordinates(_lat(4), (qq * 3.9).T, order=1, mode="grid-wrap") * .5; hl = hairline(au, scalp, age, gender) + 5 * n(9, 12) + 3.5 * n(2.5, 13); cov = smooth(w - hl, -3, 7) * hd * (1 - np.clip(A[:, 1] * 1.6 - .25, 0, 1) * (w < 24)) * (1 - inner); gm = np.clip(smooth(st, 1 - 1.9 * gray, 1.4 - 1.9 * gray), 0, 1) if gray > .02 else 0; lay(hc * 1.6 * (1 + .5 * st[:, None]), cov * np.clip(.86 + .3 * st, 0, 1) * (1 - gm)); lay([.36, .35, .33], cov * gm * .8); h += .09 * st * cov; rough = rough * (1 - cov) + .5 * cov
    if X["makeup"]: k = X["makeup"]; lay([.30, .018, .022], lip * .78 * k); lay([.01, .008, .008], k * np.exp(-((eyeD - 17.6) / 1.1) ** 2) * hd * smooth(au, 11, 15) * .9); rough -= .1 * lip * k
    if X["dirt"]: k = X["dirt"]; dm = smooth(.55 * n(38, 2) + .35 * n(11, 3) + .3 * n(3, 4) + .55 * (1 - ao) + .25 * nail, .62 - .75 * k, 1.05 - .6 * k); lay([.036, .026, .018], dm * .72 * k ** .5 * (1 - inner)); rough += .22 * dm * k; lay([.02, .015, .01], k * np.exp(-((nail - .5) / .25) ** 2) * hm * .7)
    if X["blood"]:
        c = Canvas(); k = X["blood"]
        for s0 in ((-6, -46), (7, -46), (21, -69), (-20, -70), (34, 48), (-28, 56)):
            if r.random() < .35 + .6 * k:
                p = [np.array(s0, float)]; [p.append(p[-1] + [r.normal(np.sign(p[-1][0]) * .25, .5), -r.uniform(1.2, 2.2)]) for _ in range(int(r.uniform(8, 34) * (.5 + k)))]; c.line(p, 1., int(r.uniform(9, 20)))
        L["blood"] = np.clip(c.get(.5) * 1.3, 0, 1); bb = smooth(cv("blood") + .15 * n(2, 3), .35, .6); lay([.085, .004, .003], bb * .93); h += .25 * bb; rough = rough * (1 - bb) + .16 * bb
    C = C * (.42 + .58 * ao[:, None] ** np.array([.55, .75, .85])); 
    if X["wet"]: k = X["wet"]; rough = rough * (1 - .72 * k); C = C * (1 - .12 * k); dr = smooth(n(2.4, 14), .55, .85) * smooth(n(9, 15), -.2, .4); h += .32 * dr * k; rough -= .08 * dr * k
    # maps
    S = size; nr = R["near"]; Hm = (h * 1e-3).astype(np.float32)[nr].reshape(S, S); Hx = np.zeros_like(Hm); Hy = np.zeros_like(Hm); Hx[:, 1:-1] = (Hm[:, 2:] - Hm[:, :-2]) * .5 * S; Hy[1:-1] = (Hm[:-2] - Hm[2:]) * .5 * S; t = g.V[F]; q = g.UV[F]; e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; d1, d2 = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]; D = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; D = np.where(np.abs(D) < 1e-12, 1e-12, D)[:, None]
    Pu = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) / D; Pv = (e2 * d1[:, :1] - e1 * d2[:, :1]) / D; E_, F_, G_ = (Pu * Pu).sum(1), (Pu * Pv).sum(1), (Pv * Pv).sum(1); dt = np.maximum(E_ * G_ - F_ * F_, 1e-14); mx = np.sqrt(np.maximum(E_, G_) / dt); vm = np.bincount(F.ravel(), np.repeat(mx, 3), len(g.V)) / np.maximum(np.bincount(F.ravel(), minlength=len(g.V)), 1); k = at(vm)[nr].reshape(S, S); nx, ny = np.clip(-Hx * k, -2, 2), np.clip(-Hy * k, -2, 2); l = np.sqrt(nx * nx + ny * ny + 1)
    nrm = np.stack([nx / l, ny / l, 1 / l], -1); far = np.clip((R["d"].astype(np.float32) - 24) / 40, 0, 1)[..., None]; al = to_srgb(C)[nr].reshape(S, S, 3); al = al * (1 - far) + al[R["d"] == 0].mean(0) * far; orm = np.stack([np.clip(.25 + .75 * ao, 0, 1), np.clip(rough, .06, .95), np.zeros(len(f))], -1)[nr].reshape(S, S, 3); u8 = lambda z: (np.clip(z, 0, 1) * 255 + .5).astype(np.uint8); return u8(al), u8(nrm * .5 + .5), u8(orm)


# ---------------------------------------------------------------- eyes, teeth
def eye_maps(size=1024, color="brown", age=27, seed=0, pupil=.36, red=.3, milky=0.):
    """one texture for both eyes (group eyeL/eyeR). color brown | hazel | grey | blue | black or linear rgb; milky 0..1 = blind white film; red = veins"""
    from PIL import Image, ImageDraw
    r = np.random.default_rng(seed + 11); S = size; y, x = (np.mgrid[0:S, 0:S] + .5) / S - .5; y = -y; rr = np.hypot(x, y); ph = np.arctan2(y, x); q = rr / IRIS_UV; o = smooth(age, 45, 85)
    base_, light = dict(brown=((.052, .020, .008), (.165, .070, .024)), black=((.022, .010, .006), (.070, .030, .014)), hazel=((.085, .050, .016), (.24, .15, .05)), grey=((.13, .15, .16), (.36, .40, .42)), blue=((.06, .12, .20), (.26, .38, .50))).get(color if isinstance(color, str) else "", (np.asarray(color) * .45 if not isinstance(color, str) else 0, color))
    nz = lambda f, s: nd.map_coordinates(nd.gaussian_filter(r.normal(0, 1, (32, f)), (s, .6), mode="wrap"), [np.clip(q, 0, 1.2) * 14 + 2, (ph / (2 * np.pi) + .5) * f], order=1, mode="grid-wrap"); fib = nz(220, 5) * 1.6 + nz(90, 3) * 1.4 + nz(420, 7) * 1.4; fib = fib / fib[q < 1].std(); col_r = smooth(q, pupil + .02, pupil + .16) * smooth(-q, -.66 - .05 * nz(24, 9), -.50); t = np.clip(.42 + .20 * fib + .26 * col_r - .18 * smooth(q, .7, 1.0), 0, 1)[..., None]; I = np.asarray(base_) * (1 - t) + np.asarray(light) * t; I = I * (1 - .82 * smooth(q, .84, 1.0)[..., None]) * (.75 + .5 * smooth(-y / IRIS_UV, -.6, .8))[..., None]
    pu = smooth(-q, -pupil - .02 - .012 * nz(60, 4), -pupil + .015)[..., None]; I = I * (1 - pu) + .0025 * pu; im = Image.new("F", (S, S), 0.); d = ImageDraw.Draw(im)
    def vein(p, an, l, v, w):
        for _ in range(int(l)): an += r.normal(0, .23); n_ = (p[0] + np.cos(an) * S * .008, p[1] + np.sin(an) * S * .008); c = np.hypot(n_[0] / S - .5, n_[1] / S - .5); 
        p = p
    for _ in range(int(46 + 70 * red)):
        a0 = r.normal(0, .55) + (np.pi if r.random() < .5 else 0); p = np.array([.5 + .49 * np.cos(a0), .5 + .49 * np.sin(a0)]) * S; an = a0 + np.pi + r.normal(0, .35); v = r.uniform(.35, 1) * (.4 + red)
        for st in range(int(r.uniform(14, 42))):
            an += r.normal(0, .24); an += .10 * np.sin((np.arctan2(S / 2 - p[1], S / 2 - p[0]) - an)); n_ = p + S * .0075 * np.array([np.cos(an), np.sin(an)]); v *= .965
            if np.hypot(*(n_ / S - .5)) < IRIS_UV * 1.12: break
            d.line([tuple(p), tuple(n_)], fill=float(v), width=max(1, int(S / 700 * (2 if st < 8 else 1)))); p = n_
            if r.random() < .10: b2 = an + r.choice([-1, 1]) * r.uniform(.4, .9); p2 = p.copy(); [d.line([tuple(p2), tuple(p2 + S * .006 * np.array([np.cos(b2 + .1 * i), np.sin(b2 + .1 * i)]))], fill=float(v * .55), width=1) or p2.__iadd__(S * .006 * np.array([np.cos(b2 + .1 * i), np.sin(b2 + .1 * i)])) for i in range(9)]
    ve = np.asarray(im, np.float32); ve = nd.gaussian_filter(ve, S / 1500) + .35 * nd.gaussian_filter(ve, S / 260); n1 = nd.gaussian_filter(r.normal(0, 1, (S, S)), S / 30); n1 /= n1.std(); W = np.array([.62, .57, .50]) * (1 - .10 * o) * (1 + .03 * n1[..., None]); W = W * (1 - o * .12 * np.array([.1, .5, 1.6])); pk = smooth(np.abs(x), .20, .47) * (.55 + .3 * red); W = W * (1 - pk[..., None] * np.array([.10, .42, .46])); W = W * (1 - np.clip(ve, 0, 1)[..., None] * np.array([.22, .72, .74]) * .85); W = W * (1 - .34 * smooth(y, .10, .34) - .16 * smooth(-y, .16, .40))[..., None]
    lm = smooth(q, .93, 1.10)[..., None]; C = I * (1 - lm) + W * lm; C = C * (1 - .28 * np.exp(-((q - 1.06) / .10) ** 2)[..., None]); arc = np.exp(-((q - .93) / .055) ** 2) * o * .45; C = C * (1 - arc[..., None]) + np.array([.45, .47, .46]) * arc[..., None]
    if milky: k = (milky * smooth(-q, -1.02, -.6) * (.86 + .06 * fib.clip(-2, 2)))[..., None]; C = C * (1 - k) + np.array([.50, .53, .52]) * k
    ti = .40; k = np.clip(q, 0, 1.05); tilt = np.where(q < 1.12, np.arcsin(np.clip(k * .745, 0, .97)) - k * ti, 0) * smooth(-q, -1.13, -.98) * .8; ripple = nd.gaussian_filter(r.normal(0, 1, (S, S)), S / 90); ripple /= ripple.std(); gx, gy = np.gradient(ripple)[1] * S / 90 * .012, -np.gradient(ripple)[0] * S / 90 * .012; sc = smooth(q, 1.0, 1.2); nx = np.sin(tilt) * x / np.maximum(rr, 1e-6) + gx * sc; ny = np.sin(tilt) * y / np.maximum(rr, 1e-6) + gy * sc; nz_ = np.sqrt(np.clip(1 - nx * nx - ny * ny, .05, 1)); u8 = lambda z: (np.clip(z, 0, 1) * 255 + .5).astype(np.uint8)
    return u8(to_srgb(C)), u8(np.stack([nx, ny, nz_], -1) * .5 + .5), u8(np.stack([np.ones((S, S)), .045 + .10 * sc + .03 * np.clip(ripple, 0, 2) * sc, np.zeros((S, S))], -1))


def teeth_maps(size=512, age=27, seed=0, dirt=0.):
    """teeth (left three quarters: 7 kinds side by side, root at the top), gum, tongue"""
    r = np.random.default_rng(seed + 5); S = size; v, x = np.mgrid[0:S, 0:S] / S; v = 1 - v; nz = lambda s, f=(1, 1): (lambda q: q / q.std())(nd.gaussian_filter(r.normal(0, 1, (S, S)), (s * f[0], s * f[1]))); o = np.clip((age - 25) / 55, 0, 1); t = 1 - v; C = np.array([.62, .54, .40]) * (1 - np.array([.10, .26, .48]) * o) * (1 + .04 * nz(12)[..., None]); C = C * (1 - .40 * smooth(-t, -.40, -.02)[..., None] * np.array([.35, .75, 1.2])); ed = smooth(t, .70, .97)[..., None]; C = C * (1 - ed * .45) + np.array([.40, .42, .42]) * ed * .45; k = np.floor((x - .01) / .105); loc = ((x - .01) / .105 - k) * 1.05
    seam = np.exp(-(np.minimum(np.abs(loc - .5), .5)) ** 2 / .16); C = C * (.72 + .28 * smooth(np.abs((loc * 2) % 1 - .5), .5, .28))[..., None]; st = np.clip(nz(5, (3, .5)) * .5 + nz(16) * .5, 0, 3) * (.06 + .22 * o + .5 * dirt); C = C * (1 - np.clip(st, 0, .8)[..., None] * np.array([.5, .8, 1.])); H_ = .15 * nz(3, (.6, 2)) + .1 * nz(9); R_ = np.full((S, S), .20) + .05 * o + .3 * dirt
    gum = (x > .752) & (x < .874); gx = (x - .76) / .105; g = np.array([.36, .115, .10]) * (1 - .35 * dirt) * (1 + .10 * nz(7)[..., None]) * (1 - .25 * np.exp(-((gx - .66) / .10) ** 2))[..., None]; pal = smooth(gx, .30, .05)[..., None]; g = g * (1 - .4 * pal); ton = x >= .874; tn = np.array([.40, .125, .11]) * (1 + .10 * nz(4)[..., None]) * (1 + .12 * nz(1.2)[..., None])
    C[gum] = g[gum]; C[ton] = tn[ton]; R_[gum] = .30; R_[ton] = .42; H_ = np.where(ton, .9 * nz(1.2) + .5 * nz(3), np.where(gum, .5 * nz(3) + .4 * nz(8), H_)); from texlib import normal; u8 = lambda z: (np.clip(z, 0, 1) * 255 + .5).astype(np.uint8); return u8(to_srgb(C)), u8(normal(H_.astype(np.float32), .22) * .5 + .5), u8(np.stack([np.where(gum, .8, 1.), np.clip(R_, .1, .9), np.zeros((S, S))], -1))


def save_tex(path, name, a, n=None, r=None):
    """<path>/<name>_a.png _n.png _r.png, ready for tools/textures.sh and preview.py"""
    from PIL import Image
    for k, q in (("a", a), ("n", n), ("r", r)):
        if q is not None: Image.fromarray(q).save(f"{path}/{name}_{k}.png", compress_level=2)
