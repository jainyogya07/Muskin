"""python tools/art/teeno.py OUTDIR [--quick]   all three in one body (Loop 8, phase 2) -> teeno.glb
Legs, platform with horses, left arm and crown are the Carousel; the burnt chest with the furnace in it and the right arm are Furnace-head; frame, faces, collar and two thin arms are the Frame-head. The crown stands behind the frame like a halo, a pole runs through all of it.
Needs the raw models: OUTDIR/../caro/carousel.glb, OUTDIR/../furnace.glb, OUTDIR/../framehead.glb. front +y, z up, metres. Walks with src/actors/carousel.js (same bones).
_OWN = place in the model it came from / 3 (the fire and the noise of the old shaders live there); COLOR_0: paint of the Carousel, alpha = occlusion of the whole"""
import sys, os, time, json, struct
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from kit import *
import room as RM, carousel as C
from maalik import ao, unit
A = lambda *q: np.array(q, float); mm = np.linalg.norm; QUICK = "--quick" in sys.argv
Z = lambda a: np.stack([a[..., 0], -a[..., 2], a[..., 1]], -1).astype(float); S3 = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))


class Src:
    """a finished monster: triangles by material, with bones by name"""
    TY = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
    def __init__(s, f):
        b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); d = b[28 + n:]
        def acc(i): a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; t = s.TY[a["componentType"]]; k = s.NC[a["type"]]; return np.frombuffer(d, t, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
        s.names = [j["nodes"][i]["name"] for i in j["skins"][0]["joints"]]; ex = next(o["extras"] for o in [j.get("scenes", [{}])[0], j, *j["nodes"]] if "extras" in o and "joints" in o["extras"]); s.J = {k: A(*p) for k, p in ex["joints"].items()}; s.meta = ex; s.P = {}
        for m in j["meshes"]:
            for p in m["primitives"]:
                a = {k: acc(i) for k, i in p["attributes"].items()}; w = a["WEIGHTS_0"].astype(float); w /= w.sum(1, keepdims=True); q = dict(P=Z(a["POSITION"]), N=Z(a["NORMAL"]), UV=a["TEXCOORD_0"].astype(np.float32), J=a["JOINTS_0"].astype(int), W=w, F=acc(p["indices"]).astype(int).reshape(-1, 3), X={k: v.astype(np.float32) / (255 if v.dtype == np.uint8 else 1) for k, v in a.items() if k.startswith("_") or k == "COLOR_0"}); s.P[j["materials"][p["material"]]["name"]] = q
    def main(s, mat): q = s.P[mat]; return np.array(s.names)[q["J"][np.arange(len(q["J"])), q["W"].argmax(1)]]
    def cut(s, mat, keep):
        """keep(bone names, points, triangle centres) -> per triangle"""
        q = s.P[mat]; b = s.main(mat); c = q["P"][q["F"]].mean(1); k = keep(b[q["F"][:, 0]], c); u, inv = np.unique(q["F"][k], return_inverse=True); return dict(P=q["P"][u], N=q["N"][u], UV=q["UV"][u], J=q["J"][u], W=q["W"][u], F=inv.reshape(-1, 3), X={k_: v[u] for k_, v in q["X"].items()}, names=s.names)
def comps(q):
    """islands of a piece: number per triangle"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    _, i = np.unique(np.round(q["P"] * 5e3).astype(np.int64), axis=0, return_inverse=True); f = i.ravel()[q["F"]]; n = f.max() + 1; _, l = connected_components(coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), shape=(n, n)), directed=False); return l[f[:, 0]]
def only(q, k): u, inv = np.unique(q["F"][k], return_inverse=True); return {**q, **{a: q[a][u] for a in ("P", "N", "UV", "J", "W")}, "F": inv.reshape(-1, 3), "X": {a: v[u] for a, v in q["X"].items()}}

OUT = sys.argv[1] if len(sys.argv) > 1 and __name__ == "__main__" else "."; RAW = os.path.dirname(os.path.abspath(OUT)); CA, FU, FH = Src(f"{RAW}/caro/carousel.glb"), Src(f"{RAW}/furnace.glb"), Src(f"{RAW}/framehead.glb")

# ---- one skeleton: the Carousel's, a neck with the frame, the door, two more arms
B = [(n, None if p < 0 else CA.names[p], CA.J[n]) for n, p in zip(CA.names, CA.meta["parents"])]; KH, OH = 1.98, A(0, -.10, 3.50); hd = lambda p: (np.asarray(p, float) - A(0, 0, 1.76)) * KH + OH                     # bust of the Frame-head
KB, OB = 1.80, A(0, .36, 2.98); bx = lambda p: (np.asarray(p, float) - A(0, 0, 2.26)) * KB + OB                                                                            # the furnace
NEW = {"armR": A(1.08, .0, 3.40), "foreR": A(1.98, .10, 2.56), "handR": A(2.26, .72, 1.52), "ch0": A(.50, .74, 3.40), "ch1": A(1.12, .16, 3.12), "ch2": A(-.52, .74, 3.40), "ch3": A(.55, -.60, 3.30), "ch5": A(1.62, .06, 2.80), "ch6": A(2.13, .42, 2.02)}
for i in range(10): NEW.setdefault(f"ch{i}", CA.J[f"ch{i}"]); NEW[f"cd{i}"] = CA.J[f"cd{i}"] + NEW[f"ch{i}"] - CA.J[f"ch{i}"]
hR = FU.J["handR"]; fd = unit(FU.J["midR1"] - hR); ix = FU.J["indexR1"] - FU.J["pinkyR1"]; pn = unit(np.cross(ix, fd)); ix = np.cross(fd, pn); tf = unit(A(.05, .26, -.97)); tp = A(0, -1, -.26); tp = unit(tp - tf * (tp @ tf)); ti = np.cross(tf, tp); tp, ti = (tp, ti) if ti[0] < 0 else (-tp, -ti)
RH = np.stack([ti, tf, np.cross(ti, tf)], 1) @ np.stack([ix, fd, np.cross(ix, fd)], 1).T; KF = 3.3; hnd = lambda p: (np.asarray(p, float) - hR) @ RH.T * KF + NEW["handR"]
for k, n in enumerate(("index", "mid", "ring", "pinky")): NEW[f"fR{k}"] = hnd(FU.J[f"{n}R1"]); NEW[f"gR{k}"] = hnd(FU.J[f"{n}R2"])
B = [(n, p, NEW.get(n, q)) for n, p, q in B] + [("neck", "torso", hd(FH.J["neck"])), ("frame", "neck", hd(FH.J["head"])), ("door", "torso", bx(FU.J["door"]))]
for s in "LR": B += [("harm" + s, "torso", hd(FH.J["arm" + s])), ("hfore" + s, "harm" + s, hd(FH.J["fore" + s])), ("hhand" + s, "hfore" + s, hd(FH.J["hand" + s]))]
NAMES = [b[0] for b in B]; BI = {n: i for i, n in enumerate(NAMES)}; POS = np.array([np.asarray(b[2], float) for b in B]); PART = []


def rot(a, b):
    """shortest turn from a to b"""
    a, b = unit(a), unit(b); v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
def normals(P, F, old):
    """after a change of shape: soft where it was soft"""
    k = np.c_[np.round(P * 4e3), np.round(old * 40)].astype(np.int64); _, i = np.unique(k, axis=0, return_inverse=True); i = i.ravel(); q = P[F]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); N = np.zeros((i.max() + 1, 3)); [np.add.at(N, i[F[:, a]], n) for a in range(3)]; N = N[i]; l = mm(N, axis=1); return np.where(l[:, None] > 1e-12, N / np.maximum(l, 1e-12)[:, None], old)
def put(mat, q, place, bones, own=False):
    """place(p, name of bone) moves the points of that bone, bones: old name -> new name (default torso)"""
    n = np.array(q["names"]); P = np.zeros_like(q["P"]); J = np.zeros((len(P), 4), int)
    for b in np.unique(q["J"]):
        m = (q["J"] == b); w = np.where(m, q["W"], 0).sum(1); i = w > 0
        if i.any(): P[i] += place(q["P"][i], n[b]) * w[i, None]
        J[m] = BI[bones(n[b]) if callable(bones) else bones.get(n[b], "torso")]
    N = normals(P, q["F"], q["N"]); w = np.round(q["W"] * 255).astype(int); w[np.arange(len(w)), w.argmax(1)] += 255 - w.sum(1); X = dict(q["X"]); X.setdefault("COLOR_0", np.ones((len(P), 4), np.float32))
    if own: X["_OWN"] = np.stack([q["P"][:, 0], q["P"][:, 2], -q["P"][:, 1]], 1).astype(np.float32) / 3
    PART.append((mat, dict(P=P, N=N, UV=q["UV"], J=J.astype(np.uint8), K=np.clip(w, 0, 255).astype(np.uint8), F=q["F"], X=X))); return P
def geo(bone, g, col=(1, 1, 1), eye=None):
    """new pieces from the kit"""
    if isinstance(g, (list, tuple)): g = merge(list(g))
    for m in dict.fromkeys(g.M.tolist()):
        h = g.copy(); h.crease = np.broadcast_to(h.crease, (len(h.F),)); h.keep(g.M == m); t = h.V[h.F] * 1e4; k = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); h.keep(mm(k, axis=1) > 1e-3); N = corner_normals(h.V, h.F, h.crease).reshape(-1, 3); f = h.F.ravel(); K = np.concatenate([np.round(h.V[f] * 4e3), np.round(N * 200), np.round(h.UV[f] * 4096)], 1).astype(np.int64); _, i, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); n = len(i); c = np.ones((n, 4), np.float32); c[:, :3] = np.sqrt(col); c[:, 3] = 1 if eye is None else eye
        PART.append((m, dict(P=h.V[f][i].astype(float), N=N[i], UV=np.stack([h.UV[f][i][:, 0], 1 - h.UV[f][i][:, 1]], 1).astype(np.float32), J=np.tile([BI[bone], 0, 0, 0], (n, 1)).astype(np.uint8), K=np.tile([255, 0, 0, 0], (n, 1)).astype(np.uint8), F=inv.reshape(-1, 3), X={"COLOR_0": c})))


def carousel():
    drop = {"tyre", "armR", "foreR", "handR", "horse0", "hneck0", "hhead0"} | {f"{a}R{k}" for a in "fg" for k in range(4)}; same = lambda b: b
    def keep(b, c): t = b == "torso"; return ~np.isin(b, list(drop)) & ~t                      # drum and crown are looked at one by one
    for m in CA.P:
        if m in ("caro_skin", "caro_eye", "rubber"): continue
        q = CA.cut(m, keep)
        if m == "iron": c = q["P"][q["F"]].mean(1); q = only(q, ~((mm(c[:, :2] - A(.92, .64), axis=1) < .10) & (c[:, 2] > 2.24 + .05 * np.sin(c[:, 0] * 90))))        # its pole is broken off
        if len(q["F"]): put(m, q, lambda p, b: p + NEW.get(b, CA.J[b]) - CA.J[b] if b[:2] in ("ch", "cd") else p, same)
    # the crown: whatever of the torso stands above the eaves, turned up behind the head
    T = np.radians(74); R = np.array([[1, 0, 0], [0, np.cos(T), -np.sin(T)], [0, np.sin(T), np.cos(T)]]); o, to, k, rim_ = A(0, 0, 3.50), A(0, -.78, 5.0), 1.06, []
    for m in ("iron", "wood_raw"):
        q = CA.cut(m, lambda b, c: b == "torso"); l = comps(q); lo, hi = np.full(l.max() + 1, 9.), np.full(l.max() + 1, -9.); z = q["P"][q["F"]][:, :, 2]; np.minimum.at(lo, l, z.min(1)); np.maximum.at(hi, l, z.max(1)); up = (lo > 3.28)[l]; c = q["P"][q["F"]].mean(1); r = np.hypot(c[:, 0], c[:, 1]); up &= ~((r < .30) & (c[:, 2] > 4.05)); q = only(q, up); rim_.append(put(m, q, lambda p, b: (p - o) @ R.T * k + to, lambda b: "torso"))
    # lamps on the halo
    for i in range(26):
        a = i * 2 * np.pi / 26; p = (A(1.60 * np.cos(a), 1.60 * np.sin(a), 3.52) - o) @ R.T * k + to
        if min(mm(q - p, axis=1).min() for q in rim_) > .13: continue
        d = R @ A(np.cos(a) * .1, np.sin(a) * .1, -1); geo("torso", turned(lathe([[0, 0], [.022, .005], [.040, .035], [.044, .062], [.032, .092], [0, .105]], 9, "caro_bulb"), rot(A(0, 0, 1), d), p), (1, .72, .40), (i + 1) / 27); geo("torso", turned(lathe([[.030, -.05], [.034, 0], [.026, .02]], 9, "iron"), rot(A(0, 0, 1), d), p), (0, 0, 0))
def turned(g, R, p): g = g.copy(); g.V = (g.V @ np.asarray(R).T + p).astype(np.float32); return g


ZT = lambda z: np.interp(z, [1.05, 1.214, 1.47, 1.76, 1.90, 2.0], [1.72, 2.02, 2.72, 3.40, 3.66, 3.80])
def torso(p):
    """the burnt chest of a man, drawn out to a giant's: narrow over the platform, wide at the shoulders"""
    x, y, z = p.T; t = S3((z - 1.30) / .42); sx = 3.0 + 1.85 * t; sy = 3.0 + .75 * S3((z - 1.25) / .3); return np.stack([x * sx, (y + .02) * sy - .06, ZT(z)], 1)
SA = 3.9
def arm(p, b):
    if b.startswith(("arm", "fore")): a, c = ("armR", "foreR") if b == "armR" else ("foreR", "handR"); J0, J1 = FU.J[a], FU.J[c]; T0, T1 = NEW[a], NEW[c]; R = rot(J1 - J0, T1 - T0); d = unit(J1 - J0); q = p - J0; l = q @ d; ks = mm(T1 - T0) / mm(J1 - J0); r = SA if b == "armR" else 3.6; return T0 + (np.outer(l * ks, d) + (q - np.outer(l, d)) * r) @ R.T
    return hnd(p)
def finger(b):
    if b[-1] in "123" and b[-2] == "R": n = b[:-2]; return "handR" if n == "thumb" else ("fR" if b[-1] == "1" else "gR") + str(["index", "mid", "ring", "pinky"].index(n))
    return b if b in ("armR", "foreR", "handR") else "torso"
def furnace():
    RA = lambda b: np.char.find(b.astype(str), "R") >= 0; TOR = ("hips", "spine1", "spine2", "chest", "neck", "clavL", "clavR", "head")
    side = lambda p, b: arm(p, b) if (b in ("armR", "foreR", "handR") or (b[-1] in "123" and b[-2] == "R")) else torso(p)
    def keep(b, c): return (np.isin(b, TOR) & (c[:, 2] > 1.10)) | (np.isin(b, ["armR", "foreR", "handR"])) | ((b == "armL") & (c[:, 0] > -.30)) | np.array([x[-1] in "123" and x[-2] == "R" for x in b])
    put("burnt", FU.cut("burnt", keep), side, finger, True); put("claw", FU.cut("claw", lambda b, c: c[:, 0] > 0), side, finger, True)
    # his coat hangs on what is left: no sleeves, open over the fire
    q = FU.cut("coat_b", lambda b, c: (c[:, 2] > 1.02) & ~np.isin(b, ["foreL", "foreR", "handL", "handR"]) & (np.abs(c[:, 0]) < .30)); z = q["P"][:, 2]; e = np.minimum(np.clip((z - 1.02) * .6, 0, 1), np.clip((.30 - np.abs(q["P"][:, 0])) * .8, 0, 1))[:, None].astype(np.float32); q["X"]["_EDG"] = np.minimum(q["X"]["_EDG"], e); put("coat_b", q, lambda p, b: torso(p) * A(1.05, 1.10, 1) + A(0, 0, .02), lambda b: "torso", True)
    for m in ("iron", "firebrick", "coal", "flame", "brass", "fh_flesh"):
        q = FU.cut(m, lambda b, c: np.isin(b, ["furn", "door", "head", "neck", "chest"]) if m == "iron" else np.ones(len(b), bool)); l = comps(q); c = q["P"][q["F"]].mean(1); top = np.full(l.max() + 1, -9.); np.maximum.at(top, l, c[:, 2])
        if m in ("iron", "firebrick"): q = only(q, (top < 2.64)[l] if m == "iron" else c[:, 2] < 2.62)
        put({"iron": "fu_iron", "fh_flesh": "fu_flesh", "brass": "fu_brass"}.get(m, m), q, lambda p, b: bx(p), lambda b: "door" if b == "door" else "torso", True)


def framehead():
    head = ["head", "frame", "jaw", "eyeL", "eyeR"]
    def bone(b): return "frame" if b in head else "neck" if b == "neck" else "harm" + b[-1] if b in ("armL", "armR") else "hfore" + b[-1] if b in ("foreL", "foreR") else "hhandR" if b == "hook" or b == "handR" or (b[-1] in "123" and b[-2] == "R") else "hhandL" if b == "handL" or (b[-1] in "123" and b[-2] == "L") else "torso"
    # his left hand has its fingers round the edge of the frame
    G = {}; hL = FH.J["handL"]; fL = unit(FH.J["midL1"] - hL); wL = unit(np.cross(np.cross(FH.J["indexL1"] - FH.J["pinkyL1"], fL), fL)); nL = np.cross(fL, wL); nL = nL if nL[2] < 0 or nL[1] < 0 else -nL
    for f, an in (("index", (38, 62, 40)), ("mid", (44, 66, 42)), ("ring", (48, 66, 44)), ("pinky", (52, 62, 44))):
        M, t = np.eye(3), np.zeros(3)
        for i, a in enumerate(an):
            n = f"{f}L{i + 1}"; ax = unit(np.cross(fL, nL)); th = np.radians(a); K_ = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); r = np.eye(3) + np.sin(th) * K_ + (1 - np.cos(th)) * K_ @ K_; J = FH.J[n]; Mn = M @ r; t = M @ J + t - Mn @ J; M = Mn; G[n] = (M, t)
    global HAND; HAND = dict(f=fL, n=nL)
    def grip(p, b): return hd(p @ G[b][0].T + G[b][1]) if b in G else hd(p)
    arms = lambda b: np.array([bone(x) not in ("torso", "neck", "frame") for x in b])
    for m in ("fh_flesh", "canvas", "cart_gold", "trim_gold", "wood_dark", "coat", "suit", "linen", "brass"):
        q = FH.cut(m, (lambda b, c: arms(b) | ((c[:, 2] > 1.70 + .05 * np.sin(c[:, 0] * 31) * np.sin(c[:, 1] * 47 + 2)) & ~np.char.startswith(b.astype(str), "coat"))) if m in ("coat", "suit", "linen") else (lambda b, c: c[:, 2] > 1.2))
        if len(q["F"]): put({"brass": "fu_brass"}.get(m, m), q, grip, (lambda b: "neck" if bone(b) == "frame" else bone(b)) if m in ("coat", "suit", "linen") else bone, True)          # his clothes stay when the frame comes off


def joints():
    """what holds the three together: a pole, iron bands, chains, nails, the wire of the picture"""
    r = np.random.default_rng(8); rust, bare = (0, 0, 0), (0, 0, 0)
    tw = [np.stack([.075 * np.cos(z * 9 + a) + 0, -.52 + .075 * np.sin(z * 9 + a), z], 1) for z in [np.linspace(3.0, 6.15, 90)] for a in (0, np.pi)]; geo("torso", tube([(0, -.52, 2.3), (0, -.52, 6.2)], .070, 12, "caro_pole")); [geo("torso", tube(p, .024, 6, "caro_pole")) for p in tw]
    geo("torso", lathe([[0, 0], [.10, .02], [.13, .10], [.10, .18], [.05, .22], [.09, .30], [.05, .40], [.03, .75], [.012, 1.05], [0, 1.10]], 14, "caro_pole").mv(0, -.52, 6.15))                          # lightning rod
    geo("body", tube([(0, 0, 1.95), (0, 0, .92)], .085, 12, "caro_pole")); geo("body", lathe([[0, -.30], [.05, -.24], [.11, -.12], [.15, 0], [.12, .08], [.09, .10]], 14, "caro_pole").mv(0, 0, .92)); a = np.linspace(0, 14, 60); geo("body", tube(np.stack([.095 * np.cos(a), .095 * np.sin(a), 1.92 - a / 14 * .98], 1), .020, 6, "caro_pole"))   # its lower end hangs between the legs
    q = np.linspace(0, 2 * np.pi, 41); ring = lambda rx, ry, y, z, w, t=.05: sweep([(-t, -w), (t, -w), (t, w), (-t, w)], np.stack([rx * np.cos(q), y + ry * np.sin(q), np.full(41, z)], 1)[:-1], "iron", up=(0, 0, 1), closed=True)
    geo("deck", ring(.66, .62, -.02, 2.09, .07, .06), rust); geo("torso", ring(.565, .50, -.05, 2.24, .045), rust); geo("torso", ring(.80, .60, -.05, 2.62, .05, .028), rust)
    for i in range(12): a = i * 2 * np.pi / 12; geo("deck", lathe([[0, .05], [.03, .045], [.045, .02], [.045, 0]], 7, "iron").rot("z", 0).mv(.66 * np.cos(a), -.02 + .62 * np.sin(a), 2.15), rust)
    for s in (-1, 1):                                                                             # straps from the box over the shoulders and round the ribs
        geo("torso", sweep([(-.012, -.05), (.012, -.05), (.012, .05), (-.012, .05)], catmull([(s * .40, .84, 3.42), (s * .47, .72, 3.62), (s * .55, .22, 3.72), (s * .55, -.28, 3.60), (s * .42, -.48, 3.10), (s * .10, -.50, 2.75)], 6), "iron", up=(s, .2, .3), caps=True), rust); geo("torso", sweep([(-.012, -.06), (.012, -.06), (.012, .06), (-.012, .06)], catmull([(s * .44, .72, 2.80), (s * .66, .42, 2.80), (s * .80, 0, 2.86), (s * .62, -.40, 2.90), (s * .05, -.52, 2.92)], 6), "iron", up=(0, 0, 1), caps=True), rust)
        for z in (2.62, 2.95, 3.28): geo("torso", merge([rbox(.30, .035, .09, .006, "iron").rot("z", s * -38).mv(s * .57, .62, z), lathe([[0, .05], [.024, .045], [.034, .02], [.034, 0]], 7, "iron").rot("x", -90).mv(s * .64, .60, z)]), rust)
    # the left arm is bolted into the stump
    p, d = A(-1.05, .06, 3.30), unit(A(-.9, .1, -.62)); M = rot(A(0, 0, 1), d); geo("torso", turned(lathe([[0, -.10], [.30, -.10], [.34, -.06], [.34, .06], [.30, .10], [0, .10]], 16, "iron"), M, p), rust); [geo("torso", turned(lathe([[0, .06], [.03, .05], [.04, 0]], 7, "iron"), M, p + M @ A(.25 * np.cos(a), .25 * np.sin(a), .10)), rust) for a in np.linspace(0, 6.28, 9)[:-1]]
    for i in range(7): a = r.uniform(0, 6.28); o = M @ A(.24 * np.cos(a), .24 * np.sin(a), 0); geo("torso", tube([p + o * 1.0 - d * r.uniform(.2, .4), p + o + d * r.uniform(.15, .4)], .028, 6, "iron"), rust)
    # chains across, a wire that holds the picture to the pole, nails in the burnt skin
    for a, b, g in (((-.95, .32, 3.5), (.98, .35, 3.45), .55), ((-.70, .52, 3.32), (.80, .50, 3.62), .42), ((-.62, -.52, 3.4), (.70, -.50, 3.1), .30)): geo("torso", C.chain(C.sag(A(*a), A(*b), g, 12), .10, .014), rust)
    for s in (-1, 1): geo("frame", tube(catmull([hd((s * .30, -.05, 2.74)), hd((s * .16, -.14, 2.80)), (0, -.46, 5.62)], 6), .012, 5, "iron"), rust)
    for i in range(34):
        a = r.uniform(.25, 2.9) * r.choice([-1, 1]); z = r.uniform(2.35, 3.45); t = np.interp(z, [2.1, 2.7, 3.4], [.46, .68, .92]); p = A(t * np.sin(a), .42 * np.cos(a) * (.8 if np.cos(a) > 0 else 1) - .05, z); d = unit(A(np.sin(a), np.cos(a), r.normal(0, .2))); geo("torso", turned(lathe([[.010, -.12], [.012, .07], [.030, .072], [.030, .088], [0, .092]], 6, "iron"), rot(A(0, 0, 1), d), p), rust)
    # the hook is gone from the brass stump (Muskin has it): nails have grown there
    e = unit(FH.J["handR"] - FH.J["foreR"]); c = hd(A(.685, .325, 1.50)); s, u = unit(np.cross(e, A(0, 0, 1))), None; u = np.cross(s, e)
    for i in range(7): a = i * 2 * np.pi / 6; o = (s * np.cos(a) + u * np.sin(a)) * (1 if i < 6 else 0); L = r.uniform(.34, .62); t = np.linspace(0, 1, 9)[:, None]; pt = c + e * (.02 + t * L) + o * (.07 + .16 * np.sin(t * 2.1)) + r.normal(0, .03, 3) * t * t; geo("hhandR", tube(pt, [.017 * (1 - .92 * k ** 1.6) for k in t[:, 0]], 7, "iron"), rust)
    # rags of all three between chest and platform
    for i in range(9): a = np.radians(-140 + i * 35 + r.normal(0, 6)); d = A(np.sin(a), np.cos(a), 0); geo("torso", rag(d * A(.60, .52, 0) + A(0, -.05, 2.46), d, .34 + .1 * r.random(), .55 + .3 * r.random(), i), (.16, .05, .05) if i % 3 else (.30, .24, .15))


def rag(top, d, w, L, seed):
    r = np.random.default_rng(seed); nu, nv = 7, 8; u, v = np.meshgrid(np.linspace(-.5, .5, nu), np.linspace(0, 1, nv), indexing="ij"); v = v * (1 + r.uniform(-.35, .1, nu))[:, None]; t = np.cross(A(0, 0, 1), d); p = top + u[..., None] * w * t * (1 - .25 * v[..., None]) + ((.05 + .12 * v) + .03 * np.sin(u * 15 + seed))[..., None] * d - (v * L)[..., None] * A(0, 0, 1); g = Geo(p, grid_faces(nu, nv), np.stack([u + .5, 1 - v], -1), "caro_rag", 70); return merge([g, g.copy().flip()])


if __name__ == "__main__":
    t0 = time.time()
    for f in (carousel, furnace, framehead, joints): k = len(PART); f(); print(f"{f.__name__:10s}", sum(len(p[1]["F"]) for p in PART[k:]), f"{time.time() - t0:.1f}s", flush=True)
    n = np.cumsum([0] + [len(q["P"]) for _, q in PART]); P = np.concatenate([q["P"] for _, q in PART]); F = np.concatenate([q["F"] + k for (_, q), k in zip(PART, n)]); N = np.concatenate([q["N"] for _, q in PART]); solid = np.concatenate([np.full(len(q["F"]), m not in ("flame", "coat_b", "caro_rag", "caro_bulb")) for m, q in PART]); print("built", len(F), flush=True); O = np.clip(ao(P + N * 2e-3, F, 6 if QUICK else 32, 1.4), 0, 1) ** .9; prims = {}
    for (m, q), k in zip(PART, n):
        c = np.clip(q["X"]["COLOR_0"], 0, 1).copy(); c[:, 3] = c[:, 3] if m == "caro_bulb" else O[k:k + len(q["P"])]; a = dict(POSITION=C.Y(q["P"]), NORMAL=C.Y(q["N"]), TEXCOORD_0=q["UV"], JOINTS_0=q["J"], WEIGHTS_0=q["K"], COLOR_0=(c * 255 + .5).astype(np.uint8), **{x: v.astype(np.float32) for x, v in q["X"].items() if x != "COLOR_0"}); prims.setdefault(m, []).append((a, q["F"]))
    pr = []
    for m, l in prims.items():
        keys = [k for k in l[0][0] if all(k in a for a, _ in l)]; nn = np.cumsum([0] + [len(a["POSITION"]) for a, _ in l]); pr.append(dict(node="body_mesh", mat=m, attr={k: np.concatenate([a[k] for a, _ in l]) for k in keys}, idx=np.concatenate([f + q for (_, f), q in zip(l, nn)])))
    par = [(-1 if b[1] is None else BI[b[1]]) for b in B]; PY = C.Y(POS); loc = np.array([PY[i] - (PY[p] if p >= 0 else 0) for i, p in enumerate(par)]); ibm = np.tile(np.eye(4).ravel(), (len(PY), 1)); ibm[:, 12:15] = -PY; os.makedirs(OUT, exist_ok=True); R_ = lambda p: [round(float(x), 4) for x in p]
    mt = dict(name="teeno", joints={k: R_(p) for k, p in zip(NAMES, POS)}, parents=par, chains=CA.meta["chains"], deck=CA.meta["deck"], crown=CA.meta["crown"], kh=KH, kb=KB, at=dict(pole=[0, 0, .68], rod=[0, -.52, 7.2], fire=R_(bx((0, .10, 2.22))), handle=R_(bx((.18, .33, 2.14))), frame=R_(hd((0, .08, 2.478)))), faces=FH.meta.get("faces"), hand=dict(f=R_(HAND["f"]), n=R_(HAND["n"])), size=[round(.44 * KH, 3), round(.34 * KH, 3)])
    RM.write_glb(f"{OUT}/teeno.glb", pr, mt, skins=dict(names=NAMES, parents=par, local=loc, ibm=ibm)); print({k["mat"]: len(k["idx"]) for k in pr}, "total", sum(len(k["idx"]) for k in pr), "bones", len(B), f"{time.time() - t0:.0f}s")
