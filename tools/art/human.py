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
import numpy as np, json, os, sys, functools, subprocess, tempfile
from scipy import sparse as sp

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


# ---------------------------------------------------------------- mesh container
class Mesh:
    """split-vertex mesh. V UV N W expr B src per vertex; weld = same number for vertices at the same place (uv seams); Q quads (4th = -1 for a triangle); G group number per face (gnames)"""
    PV = ("V", "UV", "W", "B", "src", "weld")
    def __init__(s, V, Q, UV, W, expr=None, G=None, gnames=("body",), weld=None, B=None, src=None, J=None, info=None):
        s.V = np.asarray(V, np.float64); s.Q = np.asarray(Q, np.int64); s.UV = np.asarray(UV, np.float64); s.W = np.asarray(W, np.float64); n = len(s.V)
        if s.Q.shape[1] == 3: s.Q = np.c_[s.Q, np.full(len(s.Q), -1)]
        s.expr = expr or {}; s.G = np.zeros(len(s.Q), np.int64) if G is None else np.asarray(G, np.int64); s.gnames = list(gnames)
        s.weld = np.arange(n) if weld is None else np.unique(weld, return_inverse=True)[1].ravel(); s.B = s.V.copy() if B is None else np.asarray(B, np.float64); s.src = np.full(n, -1) if src is None else np.asarray(src); s.J = J; s.info = info or {}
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
    def copy(s): return Mesh(s.V.copy(), s.Q.copy(), s.UV.copy(), s.W.copy(), {k: v.copy() for k, v in s.expr.items()}, s.G.copy(), s.gnames, s.weld.copy(), s.B.copy(), s.src.copy(), s.J, dict(s.info))
    def sub(s, faces):
        """keep these rows of Q (mask or index)"""
        q = s.Q[faces]; u, inv = np.unique(np.where(q < 0, q[:, :1], q), return_inverse=True); inv = inv.reshape(q.shape); inv[q < 0] = -1
        m = Mesh(s.V[u], inv, s.UV[u], s.W[u], {k: v[u] for k, v in s.expr.items()}, s.G[faces], s.gnames, s.weld[u], s.B[u], s.src[u], s.J, dict(s.info)); m.rows = u; return m
    def pick(s, *names): return s.sub(np.isin(s.G, [s.gnames.index(n) for n in names if n in s.gnames]))
    def drop(s, *names): return s.sub(~np.isin(s.G, [s.gnames.index(n) for n in names if n in s.gnames]))


def join(ms):
    """several meshes -> one (missing morphs become zero)"""
    ms = [m for m in ms if m is not None and len(m.Q)]; keys = [k for k in EXPR if any(k in m.expr for m in ms)] + sorted({k for m in ms for k in m.expr} - set(EXPR)); names = []; o = np.cumsum([0] + [len(m.V) for m in ms]); w = np.cumsum([0] + [m.weld.max() + 1 for m in ms])
    for m in ms: names += [g for g in m.gnames if g not in names]
    return Mesh(np.concatenate([m.V for m in ms]), np.concatenate([np.where(m.Q < 0, -1, m.Q + k) for m, k in zip(ms, o)]), np.concatenate([m.UV for m in ms]), np.concatenate([m.W for m in ms]), {k: np.concatenate([m.expr.get(k, np.zeros_like(m.V)) for m in ms]) for k in keys},
                np.concatenate([np.array([names.index(g) for g in m.gnames])[m.G] for m in ms]), names, np.concatenate([m.weld + k for m, k in zip(ms, w)]), np.concatenate([m.B for m in ms]), np.concatenate([m.src for m in ms]), ms[0].J, dict(ms[0].info))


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


# seeded facial variation: target, spread, (extra for men, extra for women)
_VAR = [("head/head-oval", .35), ("head/head-round", .28), ("head/head-rectangular", .32), ("head/head-square", .28), ("head/head-triangular", .25), ("head/head-invertedtriangular", .3), ("head/head-diamond", .25)]
_VAR2 = [("head/head-scale-depth", .3), ("head/head-scale-horiz", .3), ("head/head-scale-vert", .3), ("head/head-fat", .35), ("head/head-angle", .2), ("forehead/forehead-nubian", .3), ("forehead/forehead-scale-vert", .4), ("forehead/forehead-temple", .4), ("forehead/forehead-trans", .3),
         ("eyebrows/eyebrows-angle", .5), ("eyebrows/eyebrows-trans-up", 0), ("eyes/eye-bag", .45), ("eyes/eye-corner1", .5), ("eyes/eye-corner2", .5), ("eyes/eye-eyefold", .4), ("eyes/eye-height1", .3), ("eyes/eye-height2", .3), ("eyes/eye-height3", .3), ("eyes/eye-push1", .35), ("eyes/eye-push2", .3), ("eyes/eye-scale", .25), ("eyes/eye-trans", .3),
         ("nose/nose-base", .4), ("nose/nose-curve", .45), ("nose/nose-flaring", .4), ("nose/nose-greek", .35), ("nose/nose-hump", .45), ("nose/nose-nostrils-angle", .4), ("nose/nose-nostrils-width", .4), ("nose/nose-point", .45), ("nose/nose-point-width", .45), ("nose/nose-scale-depth", .4), ("nose/nose-scale-horiz", .4), ("nose/nose-scale-vert", .4), ("nose/nose-septumangle", .4), ("nose/nose-volume", .4), ("nose/nose-width1", .4), ("nose/nose-width2", .4), ("nose/nose-width3", .4),
         ("mouth/mouth-angles", .35), ("mouth/mouth-cupidsbow", .5), ("mouth/mouth-lowerlip-height", .4), ("mouth/mouth-lowerlip-volume", .4), ("mouth/mouth-philtrum-volume", .5), ("mouth/mouth-scale-horiz", .4), ("mouth/mouth-scale-vert", .3), ("mouth/mouth-upperlip-height", .4), ("mouth/mouth-upperlip-volume", .4),
         ("cheek/cheek-bones", .5), ("cheek/cheek-inner", .4), ("cheek/cheek-volume", .45), ("chin/chin-bones", .5), ("chin/chin-cleft", .3), ("chin/chin-height", .4), ("chin/chin-jaw-drop", .4), ("chin/chin-prognathism", .25), ("chin/chin-prominent", .4), ("chin/chin-width", .4),
         ("ears/ear-lobe", .5), ("ears/ear-rot", .4), ("ears/ear-scale", .4), ("ears/ear-wing", .45), ("neck/neck-double", .2), ("neck/neck-scale-horiz", .25), ("neck/neck-scale-vert", .25)]


def variation(seed, k=1.0, age=30):
    """random facial features for a seed; seed 0 = the plain average face"""
    if not seed: return {}
    r = np.random.default_rng(seed * 7919 + 13); T = target_names(); out = {}; c = np.clip(age / 20, .35, 1)
    for i in r.choice(len(_VAR), 2, replace=False): n, s = _VAR[i]; out[n] = float(np.clip(abs(r.normal(0, s * 1.4)), 0, .9)) * k * c
    for n, s in _VAR2:
        w = float(np.clip(r.normal(0, s), -2.0 * s, 2.0 * s)) * k * c
        if s and abs(w) > .02:
            try: q = _resolve(n, w)
            except KeyError: continue
            for a, b in q: out[a] = out.get(a, 0) + b
    A = sorted(n for n in T if n.startswith("asym/asym-"))                 # nobody is symmetrical
    for i in r.choice(len(A), 9, replace=False): out[A[i]] = float(r.uniform(.12, .5)) * k * c
    return out


class Human(Mesh):
    def __init__(h, gender=1, age=27, weight=.5, muscle=.5, height=None, race=(.14, .22, .64), seed=0, targets=None, vary=1.0, prop=None, cup=.5, firm=None, expr=True):
        b = base(); s = _split(); r = np.random.default_rng(seed * 101 + 7); prop = (.5 if not seed else float(np.clip(r.normal(.55, .15), .2, .85))) if prop is None else prop
        firm = float(np.clip(.75 - (age - 20) / 90, .1, .8)) if firm is None else firm
        det = {}
        for n, w in variation(seed, vary, age).items(): det[n] = det.get(n, 0) + w
        for n, w in (targets or {}).items():
            for a, q in _resolve(n, w): det[a] = det.get(a, 0) + q
        hv = float(np.clip(r.normal(.5, .12), .2, .8)) if seed else .5; ht = lambda V: (V[:13380, 1].max() - V[:13380, 1].min()) * .1
        def build(x): return _apply(b["V"].copy(), {**macro(gender, age, weight, muscle, x, race, prop, cup, firm)})
        if height:
            lo, mi, hi = (ht(build(x)) for x in (0., .5, 1.)); hv = float(np.clip(.5 * (height - lo) / max(mi - lo, 1e-6) if height < mi else .5 + .5 * (height - mi) / max(hi - mi, 1e-6), 0, 1))
        V = _apply(build(hv), det); k = height / ht(V) if height else 1.0; V *= k; V[:, 1] -= V[:13380, 1].min(); raw = _w(V); h.raw = raw
        h.args = dict(gender=gender, age=age, weight=weight, muscle=muscle, race=tuple(np.array(race, float) / np.sum(race)), seed=seed); h.scale = k
        J = {b_: raw[b["J"][m + "____head"]].mean(0) for b_, m in _HEADOF.items() if not b_.startswith("toe")}; J["root"] = np.zeros(3)
        for q in "LR": J["toe" + q] = np.mean([raw[b["J"][f"toe{i}-1.{q}____head"]].mean(0) for i in range(1, 6)], 0)
        vi = s["vi"]; W = max4(b["W"])[vi].copy(); up, lo_ = (np.unique(b["Q"][b["M"] == b["names"].index(n)]) for n in ("helper-upper-teeth", "helper-lower-teeth")); ton = np.unique(b["Q"][b["M"] == b["names"].index("helper-tongue")])
        for ids, bn in ((up, "head"), (lo_, "jaw"), (ton, "jaw")): m = np.isin(vi, ids); W[m] = 0; W[m, BI[bn]] = 1
        Mesh.__init__(h, raw[vi], s["Q"][:, ::1], s["uv"], W, {}, s["G"], s["gnames"], vi, canon()[vi], vi, J, dict(age=age, gender=gender, seed=seed))
        h._mh = V
        if expr: h.expr = {n: d[vi] for n, d in expressions(h).items()}


@functools.lru_cache(None)
def canon():
    """canonical person (average adult): all painted features are placed in this space, so they follow every face"""
    V = _apply(base()["V"].copy(), {**macro(.5, 25, .5, .5, .5, (1, 1, 1))}); V[:, 1] -= V[:13380, 1].min(); return _w(V)


# ---------------------------------------------------------------- expressions (MakeHuman FACS-like units, mixed by race)
_U = dict(blinkL={"eye-left-closure": 1}, blinkR={"eye-right-closure": 1},
          wide={"eye-left-opened-up": 1, "eye-right-opened-up": 1, "eyebrows-left-up": .25, "eyebrows-right-up": .25},
          smile={"mouth-corner-puller": 1, "eye-left-slit": .25, "eye-right-slit": .25}, frown={"mouth-depression": .9, "eyebrows-left-down": .25, "eyebrows-right-down": .25},
          sneer={"nose-left-elevation": .9, "nose-right-elevation": .9, "mouth-upward-retraction": .55, "eyebrows-left-down": .35, "eyebrows-right-down": .35},
          browUp={"eyebrows-left-up": 1, "eyebrows-right-up": 1}, browDown={"eyebrows-left-down": 1, "eyebrows-right-down": 1},
          jawOpen={"mouth-open": 1}, aa={"mouth-open": .55, "mouth-part-later": .3}, ee={"mouth-retraction": .6, "mouth-parling": .55, "mouth-open": .1}, oh={"mouth-open": .4, "mouth-pursing": .45}, oo={"mouth-pursing": .8, "mouth-open": .12, "mouth-protusion": .3},
          mm={"mouth-compression": .8}, ff={"mouth-compression": .35, "mouth-elevation": .4}, pucker={"mouth-pursing": 1, "mouth-protusion": .4},
          scream={"mouth-open": 1.15, "mouth-part-later": .5, "mouth-depression-retraction": .4, "nose-left-elevation": .5, "nose-right-elevation": .5, "eyebrows-left-inner-up": .7, "eyebrows-right-inner-up": .7, "eye-left-opened-up": .8, "eye-right-opened-up": .8, "neck-platysma": .8},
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
        m = Mesh(V, q, L @ m.UV, max4(W), ex, g, m.gnames, wmap, B, np.concatenate([m.src, np.full(len(V) - nv, -1)]), m.J, dict(m.info))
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
    o = Mesh(m.V, f, m.UV, m.W, m.expr, g, m.gnames, m.weld, m.B, m.src, m.J, m.info); return o.sub(np.ones(len(f), bool))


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


MAT = dict(body="skin", eyeL="eye", eyeR="eye", teeth="teeth", tongue="mouth", lashes="lash")


def export(path, nodes, extra=None, meta=None, mats=None):
    """nodes {node name: Mesh or [Mesh…]} -> raw glb with skeleton and morphs"""
    from room import write_glb
    pr = []; J = None
    for n, ms in nodes.items():
        for m in ms if isinstance(ms, (list, tuple)) else [ms]: J = J or m.J; pr += to_prims(m, n, mats)
    write_glb(path, pr, dict(meta or {}, joints={b: [round(float(q), 5) for q in J[b]] for b in BONES}), skins=skeleton(J, extra)); return pr
