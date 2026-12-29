"""Real scanned models (furniture, lamps, rugs, vases ...) for the rooms. All pieces of one room share one texture sheet, so a room full of them is one material.
    S = Set("s_bed", dict(bed=("B075QDXFV5", 2048), lamp=("B07DBCN4C2", 512, dict(tone=...))));  S.geo("bed") -> Geo, stands on z=0, centred, front towards -y;  S.build() writes the sheet.
The raw models come from tools/scan/get.py (see CREDITS.md for who made them)."""
import numpy as np, json, os, hashlib
from kit import *
ROOT = os.environ.get("SCAN", "/tmp/claude-0/s/544605272764/scratchpad/scan/m/"); OUT = os.environ.get("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")


def raw(i):
    d = json.load(open(f"{ROOT}{i}/m.json")); b = open(f"{ROOT}{i}/m.bin", "rb").read(); z = lambda a: np.stack([a[:, 0], -a[:, 2], a[:, 1]], -1); o = []
    for k, p in enumerate(d["prims"]):
        A = lambda n, c, t=np.float32: np.frombuffer(b, t, (p["t"] if n == "I" else p["n"]) * c, p[n]).reshape(-1, c)
        o.append(dict(V=z(A("P", 3)), N=None if p["noN"] else z(A("N", 3)), UV=A("U", 2).copy(), F=A("I", 3, np.uint32).astype(np.int32), k=k, **{q: p.get(q) for q in ("mat", "alpha", "color", "rough", "metal", "tex", "uv", "sameAO", "nk", "emit", "twoSided")}))
    return o


def loose(g):
    """number of the loose piece per triangle (corners at the same place belong together)"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    _, w = np.unique(np.round(g.V / 1e-4), axis=0, return_inverse=True); w = w.ravel(); F = w[g.F]; n = w.max() + 1; e = np.r_[F[:, [0, 1]], F[:, [1, 2]]]; l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False)[1][F[:, 0]]; return np.unique(l, return_inverse=True)[1]


def lum(a): return (a @ np.array([.2126, .7152, .0722], np.float32))[..., None]
def tint(c, k=1.0, gain=1.0): return lambda a: np.clip((a * (1 - k) + lum(a) / max(1e-3, float(lum(np.array(c, np.float32)[None])[0, 0])) * np.array(c, np.float32) * k) * gain, 0, 1)     # linear colour in, linear colour out: same light and dark, other hue
def gain(g, sat=1.0): return lambda a: np.clip((lum(a) + (a - lum(a)) * sat) * g, 0, 1)
def lin(a): return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def srgb(a): return np.where(a <= .0031308, a * 12.92, 1.055 * np.clip(a, 0, None) ** (1 / 2.4) - .055)


def _sig(w): return {q: _sig(x) for q, x in w.items()} if isinstance(w, dict) else w if not callable(w) else w.__code__.co_code.hex() + str(w.__closure__ and [str(c.cell_contents) for c in w.__closure__])


class Set:
    def __init__(s, name, items, size=4096, pad=8):
        s.name, s.size, s.pad = name, size, pad; s.it = {}; R = []
        for key, q in items.items():
            i, px, *o = q; o = o[0] if o else {}; ps = [p for p in raw(i) if p["k"] not in o.get("skip", ()) and not (p["alpha"] in ("BLEND", "MASK") and not o.get("solid"))] or raw(i); s.it[key] = dict(id=i, o=o, ps=ps)
            for p in ps:
                t = p["tex"].get("a") or p["tex"].get("n") or [64, 64]; p["bb"] = bb = np.array([p["UV"][:, 0].min(), p["UV"][:, 1].min(), p["UV"][:, 0].max(), p["UV"][:, 1].max()]); w, h = max(1e-3, bb[2] - bb[0]) * t[0], max(1e-3, bb[3] - bb[1]) * t[1]; f = px * o.get("part", {}).get(p["k"], 1.0) / max(w, h); p["wh"] = (w * f, h * f); R.append(p)
        lo, hi = .02, 4.0
        for _ in range(22):
            m = (lo + hi) / 2; ok = s._pack(R, m); lo, hi = (m, hi) if ok else (lo, m)
        s._pack(R, lo); s.k = lo; s.R = R

    def _pack(s, R, k):
        """shelves, tallest first; every shelf takes the first piece that still fits"""
        S, P = s.size, s.pad; sh = []; y = 0
        for p in sorted(R, key=lambda p: -p["wh"][1]):
            w, h = (max(8, int(q * k)) + 2 * P for q in p["wh"])
            if w > S: return False
            for q in sh:
                if h <= q[2] and q[1] + w <= S: p["at"] = (q[1], q[0], w, h); q[1] += w; break
            else:
                if y + h > S: return False
                sh.append([y, w, h]); p["at"] = (0, y, w, h); y += h
        return True

    def geo(s, key, part=None, drop=None, only=None, n=None, prim=None):
        """part(V) -> mask of vertices: only the triangles that lie completely inside. drop / only (lo, hi) -> bool: loose pieces (a drawer front, a pillow) by their box. n = about how many triangles may remain"""
        g = s.it[key]; o = []; A = np.concatenate([p["V"] for p in g["ps"]]); lo, hi = A.min(0), A.max(0); c = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]], np.float32)
        for p in g["ps"]:
            if prim is not None and p["k"] != prim: continue
            x, y, w, h = p["at"]; P = s.pad; bb = p["bb"]; u = (p["UV"] - bb[:2]) / np.maximum(bb[2:] - bb[:2], 1e-3); U = np.stack([(x + P + u[:, 0] * (w - 2 * P)) / s.size, 1 - (y + P + u[:, 1] * (h - 2 * P)) / s.size], -1); e = Geo(p["V"] - c, p["F"], U, s.name, 50); e.N = None if p["N"] is None else p["N"].astype(np.float32).copy(); o.append(e)
            if g["o"].get("solid") and p["alpha"] == "MASK": e.M[:] = s.name + "_leaf"       # leaves: the same sheet, seen from both sides
        e = merge(o)
        if g["o"].get("yaw"): e.rot("z", g["o"]["yaw"])
        if g["o"].get("sc"): e.sc(g["o"]["sc"])
        if part is not None: m = part(e.V); e.keep(m[e.F].all(1))
        if drop or only: l = loose(e); f = drop or only; k = np.array([bool(f(e.V[e.F[l == q]].reshape(-1, 3).min(0), e.V[e.F[l == q]].reshape(-1, 3).max(0))) for q in range(l.max() + 1)]); e.keep(~k[l] if drop else k[l])
        return less(e, n) if n and n < len(e.F) else e

    def flat(s, key, w, d, z=.008):
        """a rug as one sheet w x d for the light map: the picture of its upper side is laid over it straight"""
        g = s.geo(key); v = g.V; t = v[g.F]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); ar = np.linalg.norm(n, axis=1).clip(1e-12); up = n[:, 2] > .8 * ar; c, u, q = t[up].mean(1)[:, :2], g.UV[g.F[up]].mean(1), ar[up]
        for _ in range(6):                                                                # fit by area, forget what lies far off (hem, back, fringe)
            A = np.c_[c, np.ones(len(c))] * q[:, None] ** .5; M = np.linalg.lstsq(A, u * q[:, None] ** .5, rcond=None)[0]; e = np.linalg.norm(np.c_[c, np.ones(len(c))] @ M - u, axis=1); q = ar[up] / (1 + (e / max(np.sum(e * q) / q.sum(), 1e-5)) ** 4)
        a, b = v[:, :2].min(0), v[:, :2].max(0); q = quad([-w / 2, -d / 2, z], [w / 2, -d / 2, z], [w / 2, d / 2, z], [-w / 2, d / 2, z], s.name, int(w / .3), int(d / .3)); t = q.V[:, :2] / [w, d] + .5; q.UV = (np.c_[a + (b - a) * t, np.ones(len(t))] @ M).astype(np.float32); return q

    def dims(s, key): v = s.geo(key).V; return v.max(0) - v.min(0)

    def build(s, force=False):
        from PIL import Image
        Image.MAX_IMAGE_PIXELS = None; sig = hashlib.md5(json.dumps([[k, v["id"], str({q: _sig(w) for q, w in v["o"].items()}), [p["at"] for p in v["ps"]]] for k, v in s.it.items()]).encode()).hexdigest(); f = f"{OUT}/{s.name}.sig"
        if not force and os.path.exists(f) and open(f).read() == sig: return False
        S, P = s.size, s.pad; a = np.zeros((S, S, 3), np.float32) + .18; n = np.zeros((S, S, 3), np.float32) + [.5, .5, 1]; r = np.zeros((S, S, 3), np.float32) + [1, .7, 0]
        for key, g in s.it.items():
            for p in g["ps"]:
                x, y, w, h = p["at"]; bb = p["bb"]; i, k = g["id"], p["k"]
                def tex(t, d, col=False):
                    if t not in p["tex"]: return np.broadcast_to(np.array(d, np.float32), (h, w, 3)).copy()
                    im = Image.open(f"{ROOT}{i}/{t}_{k}.png").convert("RGB"); W, H = im.size
                    if bb.min() < -.01 or bb.max() > 1.01:                                        # the texture repeats across the model: lay out as many copies as it uses
                        x0, y0 = int(np.floor(bb[0])), int(np.floor(bb[1])); nx, ny = int(np.ceil(bb[2])) - x0, int(np.ceil(bb[3])) - y0; q = max(1, int(max(nx * W, ny * H) / 8192)); im = im.resize((W // q, H // q), Image.LANCZOS) if q > 1 else im; W, H = im.size; big = Image.new("RGB", (W * nx, H * ny)); [big.paste(im, (W * u, H * v)) for u in range(nx) for v in range(ny)]; im = big; b0 = (bb[0] - x0) * W, (bb[1] - y0) * H, (bb[2] - x0) * W, (bb[3] - y0) * H
                    else: b0 = max(0, bb[0]) * W, max(0, bb[1]) * H, min(1, bb[2]) * W, min(1, bb[3]) * H
                    q = np.asarray(im.resize((w - 2 * P, h - 2 * P), Image.LANCZOS, box=b0), np.float32) / 255; return np.pad(q, ((P, P), (P, P), (0, 0)), "edge")
                c = np.array((p["color"] or [1, 1, 1])[:3], np.float32); A = lin(tex("a", [1, 1, 1])) * c; A = g["o"]["tone"](A) if "tone" in g["o"] else A; A = g["o"]["tones"][k](A) if k in g["o"].get("tones", {}) else A; a[y:y + h, x:x + w] = srgb(A)
                n[y:y + h, x:x + w] = tex("n", [.5, .5, 1]); q = tex("r", [1, 1, 1]); q[..., 1] *= p["rough"] if p["rough"] is not None else 1; q[..., 2] *= p["metal"] if p["metal"] is not None else 0; q[..., 0] = tex("o", [1, 1, 1])[..., 0] if "o" in p["tex"] else (q[..., 0] if p["sameAO"] else 1); q[..., 1] = np.clip(q[..., 1] * g["o"].get("rough", 1), .04, 1); r[y:y + h, x:x + w] = q
        for k, v in (("a", a), ("n", n), ("r", r)): Image.fromarray((np.clip(v, 0, 1) * 255 + .5).astype(np.uint8)).save(f"{OUT}/{s.name}_{k}.png", compress_level=3)
        open(f, "w").write(sig); print(f"  sheet {s.name}: {len(s.R)} pieces, scale {s.k:.2f}, " + ", ".join(f"{k} {max(p['at'][2] for p in v['ps'])}px" for k, v in s.it.items()), flush=True); return True


def grime(name):
    """the same sheet thirty years later: dust in the hollows, damp marks, colours gone"""
    from PIL import Image
    import texlib as X
    T = os.environ["TEXDIR"]; f = f"{T}/{name}_old_a.png"
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(f"{T}/{name}_a.png"): return
    a, r, n = (np.asarray(Image.open(f"{T}/{name}_{k}.png").convert("RGB"), np.float32) / 255 for k in "arn"); S = a.shape[0]; up = lambda q: np.asarray(Image.fromarray(q.astype(np.float32)).resize((S, S), Image.BICUBIC)); d, w, f2 = up(X.n01(31, 3, 700, 1.5)), up(X.n01(32, 2, 60, 1.9)), up(X.n01(33, 80, 1000, .8)); g = a @ [.30, .59, .11]; z = np.clip(n[..., 1] - .5, 0, 1) * 2
    k = np.clip(X.smooth(d, .42, .72) * .55 + z * .35 + (f2 - .5) * .35 + (1 - r[..., 0]) * .7, 0, 1)[..., None] * .62; o = (a * .55 + g[..., None] * .30) * [1.0, .95, .86]; o = o * (1 - k) + np.array([.255, .232, .200]) * (.7 + .6 * f2[..., None]) * k; ring = np.clip(1 - np.abs(w - .60) / .012, 0, 1) * .5 + X.smooth(w, .60, .63) * .30; o *= (1 - ring * .8)[..., None] * [1, .97, .90] + (ring * .8)[..., None] * 0
    r = r.copy(); r[..., 1] = np.clip(r[..., 1] * .72 + .30 * k[..., 0] + .12, 0, 1); r[..., 2] *= (1 - k[..., 0] * 1.2).clip(0, 1)
    for q, m in ((o, "a"), (r, "r")):                                                     # the normal map stays the one of the new sheet (tools/same.mjs)
        Image.fromarray((np.clip(q, 0, 1) * 255 + .5).astype(np.uint8)).save(f"{T}/{name}_old_{m}.png", compress_level=1)
