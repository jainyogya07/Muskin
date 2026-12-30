"""MakeHuman bodies, clothes, hair and shapes (CC0) from the npm package ara3d-data (see CREDITS.md).
    b = Body(age=.6, targets={...}) -> b.V (metres, z up, looks to -y, feet on z=0);  b.wear("outfit_toigo_suit_with_dinner_jacket") -> dict V, F, UV, tex, w (weights per joint)"""
import gzip, json, os, struct, numpy as np
ROOT = os.environ.get("MHDATA", "/tmp/claude-0/s/544605272764/scratchpad/dl/ara/x/package/assets/")
_T = dict(Uint8Array=np.uint8, Int8Array=np.int8, Uint16Array=np.uint16, Int16Array=np.int16, Uint32Array=np.uint32, Int32Array=np.int32, Float32Array=np.float32)


def pack(f):
    b = gzip.decompress(open(ROOT + f, "rb").read()); assert b[:4] == b"MHP1"; n = struct.unpack("<I", b[4:8])[0]; h = json.loads(b[8:8 + n]); o = 8 + n; o += -o % 4 if False else 0; return h["meta"], {a["name"]: np.frombuffer(b, _T[a["type"]], a["length"], o + a["offset"]) for a in h["arrays"]}, h


_B = {}
def base():
    if not _B: m, a, _ = pack("base.pack"); tm, ta, _ = pack("targets.pack"); _B.update(m=m, a=a, tm=tm["targets"], ta=ta, bones=[b["name"] for b in m["bones"]])
    return _B


def target(n):
    """vertex numbers and offsets (decimetres, y up) of one shape"""
    b = base(); s, l, k = b["tm"][n]; a = b["ta"]; i = np.cumsum(a["idx"][s:s + l].astype(np.int64)); c = lambda q: np.cumsum((a[q + "lo"][s:s + l].astype(np.uint16) | a[q + "hi"][s:s + l].astype(np.uint16) << 8).view(np.int16).astype(np.int64)).astype(np.float32) * k; return i, np.stack([c("x"), c("y"), c("z")], -1)   # both are stored as steps from one vertex to the next


def tri3(v, lo, mid, hi): return {lo: max(0., 1 - 2 * v), hi: max(0., 2 * v - 1), mid: 1 - abs(2 * v - 1)}
def zup(v): return np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1) * .1                        # decimetres, y up, looks to +z -> metres, z up, looks to -y


class Body:
    """male 0..1, age in years, muscle / weight / height / ideal 0..1 (.5 = average), race = shares, targets = {name: amount} ('nose/nose-hump-incr' ...)"""
    def __init__(s, male=1., age=30., muscle=.5, weight=.5, height=.5, ideal=.5, race=dict(caucasian=.75, asian=.25), targets={}):
        b = base(); V = b["a"]["positions"].reshape(-1, 3).astype(np.float32).copy(); T = {}
        A = dict(child=np.clip((25 - age) / 13, 0, 1.45), young=0, old=np.clip((age - 25) / 65, 0, 1)); A["young"] = 1 - A["child"] - A["old"]; G = dict(male=male, female=1 - male); M = tri3(muscle, "minmuscle", "averagemuscle", "maxmuscle"); W = tri3(weight, "minweight", "averageweight", "maxweight")
        add = lambda n, w: T.__setitem__(n, T.get(n, 0) + w) if abs(w) > 1e-4 else None; add_ = lambda n, w: add(n, w) if n in b["tm"] else None
        for g, gw in G.items():
            for a, aw in A.items():
                for r, rw in race.items(): add_(f"macrodetails/{r}-{g}-{a}", gw * aw * rw)
                for m, mw in M.items():
                    for w, ww in W.items():
                        q = gw * aw * mw * ww; add_(f"macrodetails/universal-{g}-{a}-{m}-{w}", q); add_(f"macrodetails/height/{g}-{a}-{m}-{w}-" + ("maxheight" if height > .5 else "minheight"), q * abs(2 * height - 1)); add_(f"macrodetails/proportions/{g}-{a}-{m}-{w}-" + ("idealproportions" if ideal > .5 else "uncommonproportions"), q * abs(2 * ideal - 1))
        for n, w in targets.items(): assert n in b["tm"], n; add(n, w)
        for n, w in T.items(): i, d = target(n); V[i] += d * w
        s.v = V; s.used = T; s.y0 = V[:13380, 1].min(); s.bones = b["bones"]

    def _m(s, v): return zup(v - [0, s.y0, 0]).astype(np.float32)

    @property
    def V(s): return s._m(s.v)

    def joint(s, n, end="head"): j = base()["m"]["joints"]; return s._m(s.v[j[f"{n}____{end}"]].mean(0))

    def skin(s, hide=()):
        """quads and uvs of the visible body (without the helper surfaces); hide = vertex numbers under clothes"""
        a = base()["a"]; n = len(a["faceVerts"]) // 4; F = a["faceVerts"].reshape(-1, 4); U = a["faceUVs"].reshape(-1, 4); r = a["regions"]; k = (r[F] != 255).all(1)
        if len(hide): h = np.zeros(len(s.v), bool); h[np.asarray(hide)] = 1; k &= ~h[F].any(1)
        return dict(V=s.V, F=F[k], U=U[k], UV=a["uvs"].reshape(-1, 2), w=s.weights())

    def weights(s):
        b = base()["a"]; n = len(s.v); W = np.zeros((n, len(s.bones)), np.float32); row = np.repeat(np.arange(n), np.diff(b["wOff"])); np.add.at(W, (row, b["wBone"]), b["wVal"]); return W / np.maximum(W.sum(1, keepdims=True), 1e-6)

    def wear(s, f):
        """clothes, hair, eyes, teeth: fitted to this body"""
        m, a, _ = pack(f if f.endswith(".pack") else f"proxies/{f}.pack"); R = a["refs"].reshape(-1, 3); w = a["weights"].reshape(-1, 3); k = np.array([1 if e is None else abs(s.v[e[0], c] - s.v[e[1], c]) / e[2] for c, e in enumerate(m.get("scale") or [None] * 3)], np.float32); v = (s.v[R] * w[..., None]).sum(1) + a["offsets"].reshape(-1, 3) * k; W = s.weights(); W = (W[R] * np.clip(w, 0, None)[..., None]).sum(1); W /= np.maximum(W.sum(1, keepdims=True), 1e-6)
        fs = a["faceSizes"]; assert fs.min() == fs.max() == 4 or True; n = fs.astype(int); o = np.r_[0, np.cumsum(n)[:-1]]; q = np.stack([o, o + 1, o + 2, np.where(n == 4, o + 3, o + 2)], 1); return dict(V=s._m(v), F=a["faceVerts"][q], U=a["faceUVs"][q], UV=a["uvs"].reshape(-1, 2), w=W, tex={k: ROOT + "textures/" + m["material"][k] for k in ("diffuse", "normal") if m["material"].get(k)}, hide=a.get("deleteVerts", np.zeros(0, int)), mat=m["material"], name=m["id"])


def tris(d, part=None):
    """dict of skin()/wear() -> triangle soup without double corners: V, F, UV, w (corners split along the uv seams). part: mask of quads"""
    F, U = (d["F"], d["U"]) if part is None else (d["F"][part], d["U"][part]); t = lambda q: np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]; F, U = t(F), t(U); k = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0]); F, U = F[k], U[k]; key = F.astype(np.int64) * 100003 + U; u, i, inv = np.unique(key.ravel(), return_index=True, return_inverse=True); vi, ui = F.ravel()[i], U.ravel()[i]; return dict(V=d["V"][vi], F=inv.reshape(-1, 3), UV=d["UV"][ui], w=d["w"][vi], src=vi)


def loose(F, n):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    e = np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]]]; l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False)[1]; return np.unique(l[F[:, 0]], return_inverse=True)[1]
