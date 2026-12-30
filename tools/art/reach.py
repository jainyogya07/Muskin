"""python tools/art/reach.py OUTDIR [tex]   arms that reach out of the dark, drawn many times (src/actors/reach.js). Nodes arm_c, arm_c_lo (a child of eight, bare), arm_g, arm_g_lo (old guest: sleeve and cuff).
They point along -z of the engine, palm down, shoulder at the origin. _CLW = way of every point from the open hand to the grasping one, _SEG = (how far behind the elbow, how far behind the wrist, place along the arm 0..1)
Also writes the skin of the hand that is not Muskin's (dead_hand: same places in the picture as muskin_hand)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, human as H, room as RM, tailor as T
from kit import *
from PIL import Image
TEX = os.environ.get("TEXDIR", "."); unit = lambda v: np.asarray(v, float) / np.linalg.norm(v); r0 = H.rot; H.rot = lambda d: d if np.shape(d) == (3, 3) else r0(d)


def turn(axis, deg):
    k = unit(axis); a = np.radians(deg); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


def onto(a, b): a, b = unit(a), unit(b); return turn(np.cross(a, b), np.degrees(np.arccos(np.clip(a @ b, -1, 1)))) if a @ b < .99999 else np.eye(3)


def arm(kw, tone, skin, tris, name, tex, bare=True):
    h = H.Human(expr=False, **kw); J = h.J; a, b, c = J["armR"], J["foreR"], J["handR"]; u0, u1, u2 = unit(b - a), unit(c - b), unit(J["midR1"] - c); ac = J["indexR1"] - J["pinkyR1"]; n = unit(np.cross(u2, ac)); n = n if (J["thumbR3"] - c) @ n > 0 else -n
    base = {"foreR": onto(u1, u0), "handR": onto(u2, u1)}
    def fingers(cl):
        p = dict(base)
        for k, f in enumerate(("index", "mid", "ring", "pinky")):
            d = unit(J[f + "R2"] - J[f + "R1"]); ax = np.cross(d, n); sp = turn(n, (k - 1.35) * (-9 if not cl else -13)); g = (30, 58, 38) if cl else (-6 + 5 * k * .5, 10 + 3 * k, 7)
            for i, w in enumerate(g): p[f"{f}R{i + 1}"] = turn(ax, w + (k * 4 if cl else 0)) @ (sp if i == 0 else np.eye(3))
        d = unit(J["thumbR2"] - J["thumbR1"]); ax = np.cross(d, n); p["thumbR1"] = turn(ax, 26 if cl else -4) @ turn(n, 10 if cl else -8); p["thumbR2"] = turn(ax, 22 if cl else 2); p["thumbR3"] = turn(ax, 34 if cl else 4); return p
    n1 = base["foreR"] @ base["handR"] @ n; up = unit(-(n1 - (n1 @ u0) * u0)); M = np.stack([np.cross(u0, up), u0, up])          # rows: right, forward, up
    hd = H.own_uv(H.part(h, "handR")); R_ = H._regions(); gb = np.flatnonzero(h.G == h.gnames.index("body")); lim = h.sub(gb[~(R_["head"] | R_["handL"] | R_["handR"])]); wa = lim.W[:, [H.BI["armR"], H.BI["foreR"], H.BI["handR"]]].sum(1); q = lim.Q; lim = lim.sub(np.where(q >= 0, wa[np.maximum(q, 0)], 1).min(1) > .55)
    S = 512; hd.UV = hd.UV * [.5, 1.] if bare else hd.UV; ms = [hd]
    if bare:
        l = T.islands(lim.F, len(lim.V)); m_ = T.metric(lim.V, lim.F, lim.UV); ids = np.unique(l); lo = np.array([m_[l == i].min(0) for i in ids]); hi = np.array([m_[l == i].max(0) for i in ids]); k, pos, ro = T.pack(hi - lo, 1., 1., .008); U = np.zeros_like(m_)
        for i, x, y, p, r in zip(ids, lo, hi, pos, ro): m = l == i; w = (m_[m] - x) * k; U[m] = (np.stack([w[:, 1], (y[0] - x[0]) * k - w[:, 0]], 1) if r else w) + p
        lim.UV = U
    if tex:
        hd0 = H.own_uv(H.part(h, "handR")); A = H.skin(hd0, S if bare else 1024, tone=tone, **skin); B = H.skin(lim, S, tone=tone, **skin) if bare else None
        for i, q_ in enumerate("anr"): Image.fromarray(np.concatenate([A[i], B[i]], 1) if bare else A[i]).save(f"{TEX}/{name}_{q_}.png")
    if bare: lim.UV = lim.UV * [.5, 1.] + [.5, 0]; ms.append(lim)
    out = {}
    for tag, nt in tris.items():
        P = []
        for m, share in zip(ms, (.62, .38) if bare else (1.,)):
            m = m.copy(); vo = (H.posed(m, fingers(False)) - a) @ M.T; vc = (H.posed(m, fingers(True)) - a) @ M.T; m.V = vo; m.expr = {"claw": vc - vo}; m = H.decimate(m, int(nt * share)); P.append(m)
        out[tag] = P
    La, Lb = np.linalg.norm(b - a), np.linalg.norm(b - a) + np.linalg.norm(c - b); tip = max(m.V[:, 1].max() for m in out[list(tris)[0]]); return out, La, Lb, tip


def seg(V, La, Lb, tip): y = V[:, 1]; return np.stack([H.smooth(y, La - .045, La + .045), H.smooth(y, Lb - .022, Lb + .022), np.clip(y / tip, 0, 1)], 1)


def prim(node, mat, V, F, N, U, CL, SG): return dict(node=node, mat=mat, idx=F, attr=dict(POSITION=H._y(V), NORMAL=H._y(N), TEXCOORD_0=np.stack([U[:, 0], 1 - U[:, 1]], -1), _CLW=H._y(CL) * 10, _SEG=SG))


def sleeve(La, Lb, k=22, lo=False):
    """a straight sleeve with its creases at the elbow, and the cuff of the shirt"""
    r = np.random.default_rng(3); n = 16 if lo else 40; t = np.linspace(0, 1, n); f = np.linspace(0, 2 * np.pi, k + 1); y = t * (Lb - .030); R0 = np.interp(t, [0, .3, .5, .58, .8, .93, 1], [.072, .066, .060, .062, .053, .046, .047]); g = (np.exp(-((y - La) / .055) ** 2) + .28 + .7 * np.exp(-((t - .92) / .06) ** 2))[:, None]; wr = .0040 * np.sin(t[:, None] * 95 + 2.4 * np.sin(f * 2 + 1) + 1.3 * np.sin(f * 3 + 2)) * g * (.5 + .5 * np.cos(f - 1.2)); rr = R0[:, None] + wr
    ring = lambda rad, yy: np.stack([rad * np.cos(f), np.broadcast_to(yy, rad.shape), rad * np.sin(f) * .94], 1); V = [ring(rr[i], y[i]) for i in range(n)]; e = rr[-1]; V += [ring(e - .003, y[-1] + .002), ring(e - .010, y[-1] - .004), ring(e - .013, y[-1] - .05)]; L = np.r_[y, y[-1] + .004, y[-1] + .012, y[-1] + .06]
    a = Geo(np.array(V), grid_faces(len(V), k + 1), np.stack([np.repeat((f * .055)[None], len(V), 0), np.repeat(L[:, None], k + 1, 1)], -1) / .5, "suit", 65); c = e - .0055; yy = np.array([-.040, .004, .013, .0145, .012, -.03]) + y[-1]; dr = np.array([-.002, 0, .0008, -.0012, -.0042, -.006]); W = [ring(c + d, y_) for d, y_ in zip(dr, yy)]
    b = Geo(np.array(W), grid_faces(len(W), k + 1), np.stack([np.repeat((f * .04)[None], len(W), 0), np.repeat(np.r_[0, .044, .053, .056, .06, .1][:, None], k + 1, 1)], -1) / .3, "linen", 65); out = []
    for g_ in (a, b):
        t3 = g_.V[g_.F]; cn = np.cross(t3[:, 1] - t3[:, 0], t3[:, 2] - t3[:, 0]); mid = t3.mean(1); m = 2 * (n - 1) * k if g_ is a else 2 * 2 * k
        if (cn[:m] * (mid * [1, 0, 1])[:m]).sum() < 0: g_.flip()
        out.append(g_)
    return out


def main():
    out = sys.argv[1]; tex = "tex" in sys.argv; prims = []; meta = dict(name="reach"); tint = dict(pale=.55, dirt=.45, veins=.10)
    for nm, kw, tone, sk, tris, bare in (("arm_c", dict(gender=.5, age=8, weight=.14, muscle=.3, height=1.26, seed=5), .40, dict(age=8, extra=tint), {"": 1500, "_lo": 620}, True), ("arm_g", dict(gender=1, age=78, weight=.10, muscle=.32, height=1.78, seed=41), .32, dict(age=78, extra=dict(pale=.70, veins=.45, dirt=.30)), {"": 2600, "_lo": 700}, False)):
        O, La, Lb, tip = arm(kw, tone, sk, tris, "reach" + nm[-1], tex, bare); meta[nm] = dict(elbow=round(float(La), 4), wrist=round(float(Lb), 4), tip=round(float(tip), 4))
        for tag, P in O.items():
            for m in P: prims.append(prim(nm + tag, "reach" + nm[-1], m.V, m.F, H.normals(m.V, m.F, m.weld), m.UV, m.expr["claw"], seg(m.V, La, Lb, tip)))
            if not bare:
                for g, mt in zip(sleeve(La, Lb, 12 if tag else 22, bool(tag)), ("suit", "linen")): w = RM.weld(g); prims.append(prim(nm + tag, mt, w["P"], w["F"], w["N"], w["UV"], 0 * w["P"], seg(w["P"], La, Lb, tip)))
            print(nm + tag, sum(len(p["idx"]) for p in prims if p["node"] == nm + tag), "triangles", meta[nm])
    if tex:
        h = H.Human(gender=1, age=27, seed=215, expr=False); hd = H.own_uv(H.part(h, "handL")); [Image.fromarray(a).save(f"{TEX}/dead_hand_{q}.png") for a, q in zip(H.skin(hd, 1024, tone=.30, age=82, extra=dict(pale=.85, veins=.75, dirt=.35)), "anr")]
    RM.write_glb(f"{out}/reach.glb", prims, meta)


if __name__ == "__main__": main()
