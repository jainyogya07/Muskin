"""python dollhouse.py dollhouse OUTDIR [--quick|--mid]   the doll's house on the way to the throne: the front of the real house, and behind its two hinged halves the real rooms, made smaller by mini.py.
Built in house metres (as if it were 36 m wide); the game puts it on the landing at 1:36 (places: move). Front y = -.6 like the real one, base z -1.7.
Rooms (floor by floor): bedroom, kitchen, studio | hall, landing with the door of the suite | the dining room that is nowhere in the real house, library, cinema.
Groups: 0 the lamps of the real landing outside, 1 lamps in the rooms, 2 fires and candles, 3 the dining room, 4 the screen of the little cinema, 5 red light behind the door of the suite.
Nodes: house, front_l / front_r (hinges), wardrobe (lies in front of the door), door_su_l / door_su_r, me (he bends over a model), me_up (he looks up), mini, owner, panes, glow, table."""
import sys, os, pickle, subprocess, time
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from kit import *
import kit, room as RM, mini as MI
from room import *
import house as H, outside as O, joinery as J
RAW = os.environ.get("RAWDIR", "/tmp/claude-0/s/544605272764/scratchpad/raw"); K = 36.; EAV = O.EAVES + .28; YF, YB = -.28, 15.4
A = lambda *q: np.array(q, float); RM.ALB.update(mahog_d=RM.albedo("mahog"), dg1=0., dg2=0., dg3=0., dg4=0., dgn=0., dg_film=0.)
# name: module, how to build, box of the real room that is kept, size, middle of the opening x and floor z in the doll's house, light {group there: (group here, factor)}
ROOMS = {
    "bedroom": ("bedroom", lambda M, D: M.bedroom("a"), (-7.6, .12, -.1, -2.95, 4.75, 3.62), 1.0, (-4.92, .25), {0: (1, 1.)}),
    "kitchen": ("kitchen", lambda M, D: D.kitchen(M.make("kitchen")), (-3.45, .06, -.1, 3.45, 7.2, 3.9), .69, (-4.92, 3.97), {0: (1, .8), 1: (1, .8)}),
    "studio": ("studio", lambda M, D: D.studio(M.make("studio")), (-9.55, 9.72, -.1, -2.4, 15.95, 4.2), .66, (-4.92, 6.95), {0: (1, 2.2), 3: (4, .25)}),
    "hall": ("house", lambda M, D: M.hall("a", 14.4), (-2.1, .12, -.1, 2.1, 14.7, 5.4), .97, (0., .25), {0: (1, 1.), 1: (1, 1.), 2: (1, 1.), 3: (1, 1.)}),
    "landing": ("landing", lambda M, D: M.make("landing"), (-2.78, .75, 5.15, 2.1, 12.78, 9.0), 1.0, (0., 5.65), {0: (1, 1.), 1: (1, 1.), 2: (1, 1.)}),
    "stairs": ("landing", lambda M, D: M.make("landing"), (-9.4, 4.95, 5.15, -2.79, 9.3, 9.0), 1.0, (0., 5.65), {0: (1, 1.), 1: (1, 1.)}),
    "dining": ("dining", lambda M, D: M.make("dining"), (-3.8, .12, -.1, 3.8, 7.75, 3.75), .62, (4.92, .25), {0: (3, 1.), 1: (3, 1.), 2: (3, .8)}),
    "library": ("library", lambda M, D: M.make("library"), (-5.75, .12, -.1, 5.75, 15.3, 7.9), .405, (4.92, 2.78), {0: (1, 1.), 1: (1, 1.), 2: (2, 1.), 3: (1, 1.)}),
    "cinema": ("cinema", lambda M, D: M.make("cinema"), (-4.25, .14, -.1, 4.25, 11.4, 5.0), .55, (4.92, 6.62), {0: (1, .35), 1: (1, .2), 2: (1, .6), 3: (2, .5), 4: (4, 1.6)}),
}
MID = dict(bedroom=-5.25, studio=-5.96, landing=-.4, stairs=-.4); FL0 = dict(landing=5.25, stairs=5.25); Y0 = dict(studio=9.6, landing=.6, stairs=.6)
OPEN = dict(bedroom=(4.16, 3.40), kitchen=(6.40, 3.30), studio=(6.68, 3.90), hall=(3.80, 5.20), landing=(4.60, 3.60), dining=(7.20, 3.45), library=(11.0, 7.60), cinema=(8.0, 4.65))
SKIP = dict(stairs=("table", "flowers_dead", "roof", "steps", "stair_cup", "cupthings", "webs", "wardrobe", "door_su_l", "door_su_r"), landing=("cart", "door_su_l", "door_su_r", "table", "flowers_dead", "curtains", "window", "panes", "roof", "steps", "lantern", "stair_cup", "cupthings", "clock_case", "clock_glass", "pendulum", "edge", "wardrobe", "webs"), cinema=("door_yard",), dining=("door_exit",) and ())
NEAR = dict(kitchen=.62, library=1.38, dining=.50)                          # what stands against the south wall would block the view
COARSE = dict(mahog=1.7, iron_i=1.5, runner=1., smalls=1.2)


def actor(name, *cmd):
    """the unpacked model of an actor (mini.pose reads the plain GLB): made by its own script if it is not there"""
    p = f"{RAW}/{name}.glb"
    if not os.path.exists(p): os.makedirs(RAW, exist_ok=True); subprocess.run([sys.executable, *cmd], cwd=os.path.dirname(os.path.abspath(__file__)), check=True)
    return p


def cached(name, fn):
    p = f"{RAW}/dh/{name}.pkl"
    if os.path.exists(p) and ("--fresh" not in sys.argv or fn is None): return pickle.load(open(p, "rb"))   # fn None: made earlier in this run
    o = fn(); os.makedirs(os.path.dirname(p), exist_ok=True); pickle.dump(o, open(p, "wb")); return o


def rows(gl):
    """books of the big library (cards, two triangles each) -> one card per row; its picture has a stripe for every back"""
    from PIL import Image
    Q = []
    for g in gl:
        t = g.V[g.F].reshape(-1, 6, 3); c = MI.tone(g)[::2]; lo, hi = t.min(1), t.max(1); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); ax = np.abs(n[:, :2]).argmax(1); e = hi - lo; w = np.where(ax == 0, e[:, 1], e[:, 0]); on = (np.abs(n[:, 2]) < .3 * np.linalg.norm(n, axis=1)) & (w < .085) & (e[:, 2] > .10)
        for i in np.flatnonzero(on): a = ax[i]; Q.append((a, float(np.sign(n[i, a])), (lo[i, a] + hi[i, a]) / 2, lo[i, 2], lo[i, 1 - a], hi[i, 1 - a], hi[i, 2], *c[i]))
    Q = np.array(Q); key = np.stack([Q[:, 0], Q[:, 1], np.round(Q[:, 2] / .12), np.round(Q[:, 3] / .08)], 1); _, k = np.unique(key, axis=0, return_inverse=True); k = k.ravel(); im = np.zeros((2048, 1024, 3), np.float32); im[:] = .012; o = []; r = 0
    for j in range(k.max() + 1):
        q = Q[k == j]; q = q[np.argsort(q[:, 4])]; cut = np.flatnonzero(q[1:, 4] - q[:-1, 5] > .25) + 1
        for q in np.split(q, cut):
            a, b = q[0, 4], q[:, 5].max()
            if b - a < .12: continue
            z0, z1 = np.median(q[:, 3]), q[:, 6].max(); y, x = (r % 128) * 16, (r // 128) * 256; r += 1
            for v in q: u0, u1 = int((v[4] - a) / (b - a) * 255), int(np.ceil((v[5] - a) / (b - a) * 255)); h = int((v[6] - z0) / (z1 - z0) * 14); im[y + 15 - h:y + 16, x + u0:x + max(u1, u0 + 1)] = v[7:10]
            p, sg = np.median(q[:, 2]), q[0, 1]; P = [[a, z0], [b, z0], [b, z1], [a, z1]]; V = [[p, u, z] if q[0, 0] == 0 else [u, p, z] for u, z in P]; g = Geo(V, [[0, 1, 2], [0, 2, 3]], [[(x + .5) / 1024, 1 - (y + 15.5) / 2048], [(x + 254.5) / 1024, 1 - (y + 15.5) / 2048], [(x + 254.5) / 1024, 1 - (y + .5) / 2048], [(x + .5) / 1024, 1 - (y + .5) / 2048]], "libbooks", 40); n = np.cross(g.V[1] - g.V[0], g.V[2] - g.V[0])[int(q[0, 0])]; o.append(g if n * sg > 0 else g.flip())
    print("  rows of books", len(o), "from", len(Q), flush=True); Image.fromarray((np.clip(im, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(os.environ["TEXDIR"] + "/libbooks_a.png"); return o


def real(name):
    """one real room -> ([(node, Geo)...] in doll's house metres, lights)"""
    import importlib, dressing as DM
    mod, fn, box, s, (X, Z), gr = ROOMS[name]; t = time.time(); R = fn(importlib.import_module(mod), DM); sk = SKIP.get(name, ()); own = []; P = [g for g in MI.pieces(R, box, sk) if g.V[:, 1].max() > NEAR.get(name, -9)]; err = .020 / s
    night = []                                                               # the panes: a dark blue night stands behind them
    for d in (R.L, R.V):
        for n in ("panes", "glass_roof", "glass_wall"):
            for g in d.get(n, []):
                g = g.copy(); g.crease = np.broadcast_to(g.crease, (len(g.F),)).copy(); g.keep(np.array([m == "glass" for m in g.M])); 
                if len(g.F): night.append(g)
    if name == "library": P = [g for g in P if not (g.M == "books").all() or g.tris < 40]; bk = rows(R.V["books_full"])
    else: bk = []
    if name == "hall":
        who = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 18]
        for k, m in enumerate(R.meta["portraits"] + [dict(i=-1)]):
            for g in R.V.get(f"pic_{m['i']:02d}" if m["i"] >= 0 else "pic_big", []) + R.L.get(f"pic_{m['i']:02d}" if m["i"] >= 0 else "pic_big", []):
                q = g.copy(); on = np.array(["canvas" in w for w in q.M])
                if not on.any(): continue
                q.crease = np.broadcast_to(q.crease, (len(q.F),)).copy(); q.keep(on); u = np.clip(q.UV, .006, .994); c = who[k % 14] if m["i"] >= 0 else 19; q.UV = np.stack([(c % 4 + u[:, 0]) / 4, 1 - (c // 4 + 1 - u[:, 1]) / 5], 1).astype(np.float32); q.M[:] = "paint"; P.append(q)
        P = [g for g in P if not (g.M == "canvas").all()]
    far = lambda g: min(2.6, .55 + max(0., (g.V[:, 1].min() - Y0.get(name, 0.)) * s) / (11. if name == "landing" else 6.)); own = [err * COARSE.get(g.M[0], 1.) * far(g) for g in P]; Q = MI.shrink(P, err, own=own) + bk; src = A(MID.get(name, 0.), Y0.get(name, 0.), FL0.get(name, 0.)); put = lambda v: (np.asarray(v, float) - src) * s + [X, .04, Z]
    for g in Q: g.V = put(g.V).astype(np.float32); g.N = None
    li = []
    for l in R.lights:
        if l["kind"] not in ("point", "area") or l["group"] not in gr or l.get("pos") is None: continue
        p = np.array(l["pos"], float)
        if not ((p >= A(*box[:3]) - .1).all() and (p <= A(*box[3:]) + .1).all()): continue
        g, k = gr[l["group"]]; q = {a: b for a, b in l.items() if a not in ("kind", "pos", "power", "group", "extra")}
        if "r" in q: q["r"] = q["r"] * s
        if "size" in q: q["size"] = tuple(float(x) * s for x in q["size"])
        li.append((l["kind"], put(p).tolist(), float(l["power"]) * s * s * k, g, q))
    LB = MI.base(); lit = []                                                  # what glows by itself: [(group here, Geo)]
    for d in (R.L, R.V):
        for n, gl in d.items():
            if n in sk or R.alt.get(n, 0) != 0: continue
            for g in gl:
                bn = [MI.base_name(m) for m in g.M]
                for m in dict.fromkeys(bn):
                    if "glow" not in LB.get(m, {}) or m in ("lampdot", "handprint", "screen_radio", "screen_clock", "film_lit"): continue
                    c = g.V[g.F].mean(1); k = np.array([b == m for b in bn]) & (c >= A(*box[:3])).all(1) & (c <= A(*box[3:])).all(1); G = LB[m].get("group", 0)
                    if not k.any() or G not in gr: continue
                    q = g.copy(); q.crease = np.broadcast_to(q.crease, (len(q.F),)).copy(); q.keep(k); q = MI.shrink([q], .006 / s, small=.5)
                    for w in q: w.V = put(w.V).astype(np.float32); w.N = None; lit.append((gr[G][0], w))
    for g in night: q = MI.shrink([g], .01, small=0.); [setattr(w, "V", put(w.V).astype(np.float32)) for w in q]; lit += [("n", w) for w in q]
    fl = [(put(f[:3]).tolist(), s, gr[f[3]][0]) for f in R.meta.get("flames", []) if f[3] in gr and (A(*f[:3]) >= A(*box[:3])).all() and (A(*f[:3]) <= A(*box[3:])).all()]
    ex = {}
    if name == "landing":
        for n in ("door_su_l", "door_su_r", "wardrobe"):
            q = MI.shrink([g.copy() for g in R.V[n]], .014)
            for g in q: g.V = put(g.V).astype(np.float32); g.N = None
            ex[n] = q
    print(f"  {name}: {len(Q)} pieces, {sum(g.tris for g in Q)} tris, {len(li)} lights, {time.time() - t:.0f}s", flush=True); return dict(p=Q, l=li, ex=ex, lit=lit, fl=fl)


def front():
    """the real facade -> dict body, left, right; each a list of (kind, Geo)"""
    import facade as FA
    R = FA.make("facade"); no = ("ivy", "leaf", "hedge"); o = dict(body=[], l=[], r=[])
    for d in (R.L, R.V):
        for n, gl in d.items():
            if n in no: continue
            kind = "glass" if n == "glass" else "glow" if n.startswith("glow") else "solid"
            for g in gl:
                g = g.copy(); g.crease = np.broadcast_to(g.crease, (len(g.F),)).copy(); big = (None, None, -.02, None, YF, EAV)
                for k, x0, x1 in (("l", -7.72, 0.), ("r", 0., 7.72)): o[k] += [(kind, q) for q in MI.inside([g.copy()], (x0, None, -.02, x1, YF, EAV))]
                rest = [q for q in MI.inside([g.copy()], (None, YF, None, None, None, None)) if not (abs(q.V[:, 0]).max() < 7.74 and q.V[:, 1].max() < 1.2 and q.V[:, 2].min() > -.05 and q.V[:, 2].max() < EAV + .05)] + MI.inside([g.copy()], (None, None, None, -7.72, YF, None)) + MI.inside([g.copy()], (7.72, None, None, None, YF, None)) + MI.inside([g.copy()], (-7.72, None, EAV, 7.72, YF, None)) + MI.inside([g.copy()], (-7.72, None, None, 7.72, YF, -.02))
                o["body"] += [(kind, q) for q in rest]
    out = {}
    for k, l in o.items():
        sol = [g for n, g in l if n == "solid"]; solid = MI.shrink(sol, .030, small=1.2, own=[.030 if g.M[0] in ("slate", "ashlar", "iron") else .013 for g in sol]); out[k] = [("solid", g) for g in solid] + [(n, merge([g for m, g in l if m == n])) for n in ("glass", "glow") if any(m == n for m, _ in l)]
        for _, g in out[k]: g.N = None
        print("  front", k, sum(g.tris for _, g in out[k]), "tris", flush=True)
    return out


def land(x, y, z): """a point of the real landing -> the doll's house"""; s, (X, Z) = ROOMS["landing"][3:5]; return ((x - MID["landing"]) * s + X, .04 + (y - Y0["landing"]) * s, (z - FL0["landing"]) * s + Z)


def small_man(up=False):
    """Muskin, bent over a model, both hands on the edge of the table; up: he has straightened and looks at the ceiling. Looks to +y"""
    D, Z = (0, 0, 0), {}
    t = dict(hips=(-34, 0, 0), spine1=(-10, 0, 0), spine2=(-9, 0, 0), chest=(-6, 0, 0), neck=(6, 0, 0), head=(16, 0, 4), thighL=(38, 0, 3), thighR=(30, 0, -3), shinL=(-6, 0, 0), shinR=(-2, 0, 0), footL=(2, 0, 4), footR=(6, 0, -4), armL=(.4, 1.7, -18.2), foreL=(40.3, 0, -24.), handL=(-40, 0, 0), armR=(.4, -1.7, 18.2), foreR=(40.3, 0, 24.), handR=(-40, 0, 0))
    if up: t = dict(hips=(2, 0, 0), spine1=(5, 0, 0), spine2=(6, 0, 0), chest=(6, 0, 0), neck=(20, 0, 0), head=(26, 0, -6), thighL=(-2, 0, 3), thighR=(2, 0, -3), shinL=(-3, 0, 0), shinR=(-6, 0, 0), armL=(14, 8, 0), armR=(18, -8, 0), foreL=(22, 0, 0), foreR=(26, 0, 0))
    g, _ = MI.pose(actor("double", "guest.py", RAW, "double"), t); g = MI.shrink(g, .006); z = min(q.V[:, 2].min() for q in g); return [q.mv(0, 0, -z) for q in g]


def owner():
    """he sits on his high chair, one hand up: come here. Looks to -y; origin = floor under the seat"""
    import suite as SU
    t, _ = SU.throne(); T = MI.shrink([t], .032); hz = SU.HS + .30
    q = dict(hips=(4, 0, 0), spine1=(0, 0, 0), chest=(-2, 0, 0), neck=(-12, 0, 0), head=(0, 0, 9), thighL=(80, 0, 9), thighR=(80, 0, -9), shinL=(-78, 0, 0), shinR=(-78, 0, 0), armL=(24, 14, 0), foreL=(62, 0, 0), armR=(46, -16, 0), foreR=(96, 0, 14), handR=(18, 0, 0))
    g, J = MI.pose(actor("owner", "owner.py", RAW), q, mats={"own_hall": None, "own_in": None, "own_eye": None}); g = MI.shrink(g, .014); h = J["hips"]
    for a in g: a.mv(-h[0], -h[1], hz - h[2]); a.rot("z", 180); a.mv(0, .02, 0)
    return T + g


def drop(p, h):
    """a flame: 24 triangles"""
    r = lathe([[0, 0], [.24, .14], [.30, .30], [.18, .62], [0, 1.]], 5, "x"); return Geo(r.V * h + np.asarray(p) - [0, 0, h * .2], r.F, r.UV, "x", 180)


def frame(x0, z0, x1, z1, y, w=.05, mat="gilt", d=.035):
    """bead round an opening of the board; faces -y"""
    p = [[x0, y, z0], [x0, y, z1], [x1, y, z1], [x1, y, z0]]; return sweep([(-w, 0), (-w, d), (-.4 * w, d * 1.4), (.2 * w, d), (.2 * w, 0)], p, mat, up=(0, -1, 0), closed=True).flip()


def garden(it):
    """the board the house stands on: lawn, gravel, clipped bushes"""
    r = np.random.default_rng(7); X0, X1, y0, y1, z = -19.7, 19.7, -10.2, 17.6, -1.19; xs = np.r_[np.linspace(X0, -2.2, 12), np.linspace(2.2, X1, 12)]; ys = np.linspace(y0, y1, 18)
    g = []
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(ys, ys[1:]): g.append(quad([a, c, z], [b, c, z], [b, d, z], [a, d, z], "trail" if (a > -2.3 and b < 2.3 and d < -4) or (c > -8.7 and d < -6.6 and abs(a + b) < 26) else "lawn", 1, 1)); q = g[-1]; q.UV = q.V[:, :2] / (2.2 if q.M[0] == "trail" else 2.0)
    it("lawn", merge(g), .42); e = [[X0, y0, z], [X1, y0, z], [X1, y1, z], [X0, y1, z]]; it("edge", sweep([(-.02, -.06), (.05, .30), (.42, .42), (.62, .30), (.62, -.20), (.80, -.42), (1.05, -.50), (1.05, -1.30), (0, -1.30)], [[p[0], p[1], p[2]] for p in e], "mahog_d", up=(0, 0, 1), closed=True).flip(), 1.)
    def bush(x, y, h, w, k):
        u = np.linspace(0, 1, 10); prof = np.stack([w * np.sin(np.pi * np.clip(u * .93 + .07, 0, 1)) ** (.6 if k else .9) * (1 if k else (1 - u) ** .55 + .02), u * h], 1); q = lathe(prof, 14, "hedge"); n = r.normal(0, 1, q.V.shape); q.V = (q.V + n * w * .035).astype(np.float32); q.UV = np.stack([q.UV[:, 0] * 2 * w * 3.1, q.V[:, 2]], 1); q.crease = 180; return q.mv(x, y, z)
    for s in (-1, 1):
        for y, h, w, k in ((-9.2, 1.7, .62, 1), (-7.2, 2.9, .72, 0), (-3.4, 2.4, .60, 0)): it("bush", bush(s * 3.5, y, h, w, k), .8)
        for x, h, w, k in ((7.4, 1.5, .7, 1), (10.4, 3.2, .8, 0), (13.4, 1.5, .7, 1), (16.4, 3.2, .8, 0)): it("bush", bush(s * x, -3.0, h, w, k), .8)
        for x, y in ((18.6, 3), (18.7, 8), (18.6, 13)): it("bush", bush(s * x, y, 2.6, .7, 0), .8)


LEAD = (("hall", 1), ("library", 2), ("dining", 3), ("cinema", 4))              # rooms whose first lamp the game knows by place
EXT = (0, -8.15)                                                             # the little model in the little hall: where its table stands (doll's house x, minus y)


def make(name):
    t0 = time.time(); R = Room(name, 2048); W = []; say = lambda *a: print(f"  [{time.time() - t0:5.1f}s]", *a, flush=True)
    add = lambda g, node="house", d=1., sheet="doll": W.append([g, node, d, sheet]); F = cached("front", front); glow = lambda g, k, node="lit": R.vert(g.mat(f"dg{k}"), node)
    # ---- what one can see of the rooms
    P = []
    for n in ROOMS:
        D = cached(n, lambda: real(n)); P += [g.copy() for g in D["p"]]
        for kind, p, w, g, q in D["l"]: q.pop("extra", None); R.light(kind, p, w, g, extra=(n, g) not in LEAD or any(l["group"] == g and not l["extra"] for l in R.lights), **q)
        for g, q in D["lit"]: glow(q.copy(), g)
        for p, s, g in D["fl"]: glow(drop(p, .115 * s ** .5), g)
    hol = []
    for n, (w, h) in OPEN.items(): s, (X, Z) = ROOMS[n][3], ROOMS[n][4]; hol.append((X - w * s / 2, Z, X + w * s / 2, Z + h * s))
    k = np.cumsum([0] + [len(g.V) for g in P]); V = np.concatenate([g.V for g in P]); T = np.concatenate([g.F + a for g, a in zip(P, k)]); eyes = [(x, y, z) for y in (-6, -10, -18, -34) for x in (-20, -11, -5, 0, 5, 11, 20) for z in (.5, 4, 7.5, 12, 22, 34)] + [(x, -3., z) for x in (-6.5, -3.5, 0, 3.5, 6.5) for z in (1.6, 4.8, 8.)]
    ok = MI.seen(V, T, hol, eyes); i = 0
    for g in P:
        n = len(g.F); m = ok[i:i + n]; i += n
        if m.any(): g.keep(m); add(g)
    say("rooms", len(T), "->", int(ok.sum()), "tris")
    # ---- the front, its two halves on hinges, and the rest of the house
    for k, node in (("body", "house"), ("l", "front_l"), ("r", "front_r")):
        for kind, g in F[k]:
            if kind == "solid": add(g.copy(), node, .50 if k == "body" else 1., "dollx")
            elif kind == "glow": R.vert(g.copy().mat("glow"), {"body": "glow", "l": "glow_l", "r": "glow_r"}[k])
    for s, node in ((-1, "front_l"), (1, "front_r")):
        a, b = sorted((s * .012, s * 7.70)); y = YF - .015; g = quad([b, y, -.02], [a, y, -.02], [a, y, EAV], [b, y, EAV], "wp_hall_old", 3, 4); add(g, node, .7, "dollx")
        for z in (.35, 5.3, 10.2): add(rbox(6.2, .10, .34, .03, "oak_h", "x").mv(s * 4.42, y + .05, z), node, .7, "dollx")
        for x in (s * 1.35, s * 7.45): add(rbox(.34, .10, 10.2, .03, "oak_h", "z").mv(x, y + .05, 5.27), node, .7, "dollx")
        for z in (1.6, 5.3, 9.0): add(lathe([[0, 0], [.13, 0], [.15, .05], [.13, .1], [.13, .9], [.15, .95], [.13, 1.], [0, 1.]], 10, "brass").mv(s * 7.70, YF - .02, z - .5), "house"); add(rbox(.70, .05, .5, .02, "brass", "x").mv(s * 7.36, y + .12, z), node)
        R.origin[node] = R.origin["glow" + node[5:]] = [s * 7.70, YF, 0.]; R.alt[node] = R.alt["glow" + node[5:]] = 3          # the lit windows turn with their half
    add(lathe([[0, 0], [.10, .0], [.11, .10], [.05, .16], [.05, .28], [.14, .38], [.14, .46], [0, .52]], 12, "brass").rot("x", 90).mv(-.42, YF - .55, 5.3), "front_l"); add(rbox(.9, .10, .22, .03, "brass", "x").mv(.30, YF - .60, 5.0), "front_r")
    # ---- the board with the openings: the rooms sit behind it like drawers
    xs = sorted({-7.62, 7.62, *[q for a in hol for q in (a[0], a[2])]}); zs = sorted({-.02, EAV, *[q for a in hol for q in (a[1], a[3])]}); y = -.18
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]):
            m = ((a + b) / 2, (c + d) / 2)
            if not any(q[0] < m[0] < q[2] and q[1] < m[1] < q[3] for q in hol): g = quad([a, y, c], [b, y, c], [b, y, d], [a, y, d], "paintwood", 1, 1); g.UV = g.V[:, [0, 2]] / 1.2; add(g)
    for x0, z0, x1, z1 in hol:
        for a, b in (((x0, z0), (x0, z1)), ((x0, z1), (x1, z1)), ((x1, z1), (x1, z0)), ((x1, z0), (x0, z0))): add(quad([a[0], .07, a[1]], [a[0], y, a[1]], [b[0], y, b[1]], [b[0], .07, b[1]], "oak_h", 1, 1))
        add(frame(x0, z0, x1, z1, y))
    add(quad([-7.7, -.95, -.021], [7.7, -.95, -.021], [7.7, .06, -.021], [-7.7, .06, -.021], "stonecut", 6, 1), "house", .6, "dollx")
    # ---- the hall in front of the suite: his wardrobe has fallen in front of the door; the door; what waits behind it
    ex = cached("landing", None)["ex"]
    for n in ("door_su_l", "door_su_r"): [add(g.copy(), n) for g in ex[n]]; R.alt[n] = 1
    R.origin["door_su_l"] = land(-1.299, 12.63, 5.255); R.origin["door_su_r"] = land(.499, 12.63, 5.255)
    fx, fy, fz = land(-.4, 11.9, 5.255); a = merge([g.copy() for g in ex["wardrobe"]]); o = np.array(land(1.20, 12.30, 5.25)); a.V = (a.V - o).astype(np.float32); lie = [g for g in [a.rot("x", 90)] ]; lo, hi = a.V.min(0), a.V.max(0); a.mv(-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]); a.rot("z", 90 + 7).mv(fx + .1, fy, fz); add(a, "wardrobe"); R.origin["wardrobe"] = [fx + .1, fy, fz]; R.alt["wardrobe"] = 2
    x0, x1, y0, y1, z0, z1 = -1.7, 1.7, land(0, 12.86, 0)[1], 15.3, 5.655, 9.95
    for p, m in (([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0]], "runner"), ([[x1, y1, z0], [x0, y1, z0], [x0, y1, z1], [x1, y1, z1]][::1], "velvet_r"), ([[x0, y1, z0], [x0, y0, z0], [x0, y0, z1], [x0, y1, z1]], "wp_suite"), ([[x1, y0, z0], [x1, y1, z0], [x1, y1, z1], [x1, y0, z1]], "wp_suite"), ([[x0, y1, z1], [x0, y0, z1], [x1, y0, z1], [x1, y1, z1]], "mahog")): g = quad(*p, m, 3, 3); g = g if ((np.cross(g.V[g.F[0, 1]] - g.V[g.F[0, 0]], g.V[g.F[0, 2]] - g.V[g.F[0, 0]])) @ (A((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) - g.V.mean(0))) > 0 else g.flip(); add(g)
    for g in cached("owner", owner): g = g.copy(); g.V = g.V * .92; add(g.mv(0, y1 - .95, z0), "house", 1.6)
    R.light("point", [0., y0 + .5, 8.9], 26, 5, r=.12); R.light("point", [0., y1 - .5, 6.4], 10, 5, r=.1, extra=True)
    # ---- he stands there, bent over a model, exactly like the one who looks in
    ty, tz = land(0, 8.75, 0)[1], 5.655
    for g in cached("table_s", lambda: MI.shrink([J.table(1.30, .86, .74)], .008)): add(g.copy().mv(0, ty, tz))
    for up, n, al in ((False, "me", 0), (True, "me_up", 4)):
        R.alt[n] = al
        for g in cached(n, lambda: small_man(up)): add(g.copy().mv(0, ty - .43 - (.27 if not up else .52), tz), n, 2.4)
        R.origin[n] = [0, ty - .8, tz]
    def tiny():
        g = MI.shrink([q.copy() for k in ("body", "l", "r") for kd, q in F[k] if kd == "solid"], .20, small=3.); bd = rbox(39.4, 27.8, 1.2, .3, "mahog", "x").mv(0, 3.7, -2.3); lw = quad([-19.4, -10, -1.69], [19.4, -10, -1.69], [19.4, 17.4, -1.69], [-19.4, 17.4, -1.69], "lawn", 1, 1); return g + [bd, lw]
    to = lambda g: (setattr(g, "V", (g.V / K + [0, ty - .10, tz + .74 + 2.9 / K]).astype(np.float32)), g)[1]
    for g in cached("tiny", tiny): add(to(g.copy()), "house", .5)
    for k in ("body", "l", "r"):
        for kd, g in F[k]:
            if kd == "glow": g = to(g.copy()); g.UV[:] = .5; glow(g, 1)
    # ---- garden board, plate with a name, the table it all stands on
    garden(lambda n, g, d: R.vert(fine(g, 2.8), "table") if n == "edge" else add(g, "house", d, "dollx")); pl = quad([-4.4, -11.29, -2.46], [4.4, -11.29, -2.46], [4.4, -11.29, -1.72], [-4.4, -11.29, -1.72], "brass", 1, 1); pl.UV = pl.V[:, [0, 2]] / 3; add(pl, "house", 2.2); R.plate = pl
    tb = J.table(1.36, .92, .74, "mahog_d"); tb = fine(tb, .28); tb.V = (tb.V * K + [0, 3.7, -2.51 - .74 * K]).astype(np.float32); R.vert(tb, "table")
    scr = ROOMS["cinema"]; s, (X, Z) = scr[3], scr[4]; g = quad([X - 2.2 * s, .04 + 10.86 * s, Z + 1.12 * s], [X + 2.2 * s, .04 + 10.86 * s, Z + 1.12 * s], [X + 2.2 * s, .04 + 10.86 * s, Z + 3.80 * s], [X - 2.2 * s, .04 + 10.86 * s, Z + 3.80 * s], "filmstill", 1, 1); g.UV = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], np.float32)[[np.argmin(np.abs(g.V - c).sum(1)) for c in g.V]] if len(g.V) == 4 else g.UV; g.UV = ((g.V[:, [0, 2]] - [X - 2.2 * s, Z + 1.12 * s]) / [4.4 * s, 2.68 * s]).astype(np.float32); R.screen = g; add(g, "screen", 2.6)
    # ---- light from outside: the lamps of the real landing, as they stand round this table (36 times as far, 36 x 36 as strong)
    for (x, y, z), p in (((0, -2.15, 2.72), 60.), ((-2.0, -3.2, 1.35), 9.), ((2.1, -4.4, 1.2), 9.), ((2.0, 2.4, 1.35), 9.)): R.light("point", [x * K, 3.7 + y * K, -2.5 + z * K], p * K * K, 0, r=.12 * K)
    R.light("world", None, .010, 0)
    say("built", sum(g.tris for g, *_ in W), "tris,", len(R.lights), "lights"); pack(R, W, say)
    R.meta.update(box=None, pt=dict(start=[0, -30, -27], look=[0, 0, 4], door=list(land(-.4, 12.6, 6.6)), wardrobe=[fx, fy, fz], me=[0, ty - .8, tz + 1.5], tray=[0, 3.7, -2.51]), levels=[1, 1, 1, 1, 1, 0], colors=[[1, .62, .32], [1, .58, .27], [1, .50, .19], [1, .60, .30], [.95, .92, .80], [1, .10, .05]], col=[dict(b=[-24.5, -12.9, 24.5, 20.3], z=[-30, 12])], floor=[dict(b=[-120, -150, 120, 120], z=-29.15, m="wood")], probe_at=[[0, -14, 4], [-16, -14, 4], [16, -14, 4]], eye=[0, -16, 6])
    R.meta = {k: v for k, v in R.meta.items() if v is not None}; return R


SIZE = 4096; STRIP = 64                                                      # two pictures: doll = rooms (its lowest rows hold the plain colours of the small things), dollx = outside
def pack(R, W, say):
    """large faces get their own piece of a picture (rooms: with a light map, outside and what moves: light per vertex), small things one colour per triangle and light per vertex"""
    from scipy.cluster.vq import kmeans2
    from scipy.spatial import cKDTree
    big, out, sm = [], [], []; W = [(q, n, d, sh) for g, n, d, sh in W for q in ([g] if len(set(g.M)) == 1 else [part(g, g.M == m) for m in dict.fromkeys(g.M.tolist())])]
    for g, n, d, sh in W:
        u, i = np.unique(g.F, return_inverse=True); g.V, g.UV, g.L, g.C, g.N = g.V[u], g.UV[u], g.L[u], g.C[u], None; g.F = i.reshape(-1, 3)
        t = g.V[g.F]; ar = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2 * d * d; g.crease = np.broadcast_to(g.crease, (len(g.F),)).copy(); (sm if ar.mean() < .0075 and MI.base_name(g.M[0]) not in ("filmstill", "paint") else out if sh == "dollx" else big).append((g, n, d))
    say("rooms", len(big), "pieces", sum(g.tris for g, *_ in big), "tris; outside", len(out), "pieces", sum(g.tris for g, *_ in out), "tris; small", len(sm), "pieces", sum(g.tris for g, *_ in sm), "tris"); R.pic = {}
    for sheet, items, strip in (("doll", big, STRIP), ("dollx", out, 0)):
        U = MI.unwrap(items, SIZE - strip, pad=4); k = (SIZE - strip) / SIZE; T = []
        for g, n in U: g.L = (g.L * k + [0, strip / SIZE]).astype(np.float32); T.append((g.M[0], g.L[g.F], g.UV[g.F]))
        R.pic[sheet] = [MI.paint(T, SIZE), MI.paint(T, SIZE // 2, "r")]; say(sheet, "painted")
        for (g, n), it in zip(U, items):
            if it[0] is R.plate: engrave(R.pic[sheet], g)
        for g, n in U:
            g.UV = g.L.copy(); g.sheet = sheet
            if n == "screen": R.vert(g.mat("dg_film"), n)
            elif sheet == "doll" and n not in R.alt: R.lmap(g, n)
            else: g.M = np.array([f"{sheet}:{m}" for m in g.M], dtype=object); R.vert(fine(g, 2.6 if n == "house" else 1.7 if n in ("house", "front_l", "front_r") else .6), n)
    # plain colours: calm materials get one colour per piece, the rest one per triangle; 1024 of them in all
    C = []
    for g, n, d in sm:
        c = np.concatenate([np.cbrt(MI.tone(g)), MI.tone(g, "r")[:, 1:] * .35], 1); m = c.mean(0)
        if c[:, :3].std(0).max() < .055: c[:] = m
        C.append(c)
    X = np.concatenate(C); rng = np.random.default_rng(3); u = np.unique(X.round(3), axis=0); cb, _ = kmeans2(u, u[rng.permutation(len(u))[:1023]], iter=12, minit="matrix"); cb = cb[np.lexsort((cb[:, 0], (cb[:, :3].mean(1) * 24).astype(int)))]; idx = cKDTree(cb).query(X)[1]; A_, B_ = R.pic["doll"]
    for j, c in enumerate(cb): y, x = SIZE - STRIP + j // 256 * 16, j % 256 * 16; A_[y:y + 16, x:x + 16] = c[:3] ** 3; B_[y // 2:y // 2 + 8, x // 2:x // 2 + 8] = [1, c[3] / .35, c[4] / .35]
    i = 0
    for g, n, d in sm:
        c = idx[i:i + len(g.F)]; i += len(g.F); v = g.V[g.F].reshape(-1, 3); uv = np.stack([(c % 256 + .5) / 256, (STRIP - (c // 256 + .5) * 16) / SIZE], 1); q = Geo(v, np.arange(len(v)).reshape(-1, 3), np.repeat(uv, 3, 0), "x", 40); q.M = np.array([f"doll:{m}" for m in g.M], dtype=object); q.crease = g.crease; R.vert(q, n)
    R.packed = True; say("small things coloured")


def engrave(pic, g):
    """the words on the brass plate, cut into it: written straight into the picture"""
    from PIL import Image, ImageDraw
    import textures11 as Q
    p = np.stack([g.L[:, 0] * SIZE, (1 - g.L[:, 1]) * SIZE], 1); i = [int(np.argmin(np.abs(g.V - c).sum(1))) for c in ([-4.4, -11.29, -1.72], [4.4, -11.29, -1.72], [-4.4, -11.29, -2.46])]; o, x, y = p[i[0]], p[i[1]] - p[i[0]], p[i[2]] - p[i[0]]; W, H = 1600, 136
    im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); d.rectangle((8, 8, W - 9, H - 9), outline=255, width=4); d.text((W / 2, 46), "THE HOUSE", font=Q.ft("cin", 50), fill=255, anchor="mm"); d.text((W / 2, 98), "kindly do not touch the people", font=Q.ft("fell", 42), fill=255, anchor="mm"); t = np.asarray(im, np.float32) / 255
    for a, k in ((pic[0], .10), (pic[1], None)):
        s = a.shape[0] / SIZE; n = int(max(np.linalg.norm(x), np.linalg.norm(y)) * s * 1.6); u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, max(8, int(n * H / W * 1.6)))); q = ((o + u[..., None] * x + v[..., None] * y) * s).astype(int).clip(0, a.shape[0] - 1); c = np.asarray(Image.fromarray((t * 255).astype(np.uint8)).resize((u.shape[1], u.shape[0]), Image.BOX), np.float32)[..., None] / 255
        if k: a[q[..., 1], q[..., 0]] = a[q[..., 1], q[..., 0]] * (1 - c * (1 - k))
        else: a[q[..., 1], q[..., 0]] = np.array([1, .40, .35]) * (1 - c) + c * np.array([1, .8, 0.])


def picture(R, out):
    """doll_a, dollx_a (4096), _r (2048): colours and roughness"""
    from PIL import Image
    e = lambda x: (np.clip(np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 1e-9, None) ** (1 / 2.4) - .055), 0, 1) * 255 + .5).astype(np.uint8)
    for n, (A_, B_) in R.pic.items(): Image.fromarray(e(A_)).save(f"{out}/{n}_a.png", compress_level=1); Image.fromarray((np.clip(B_, 0, 1) * 255 + .5).astype(np.uint8)).save(f"{out}/{n}_r.png", compress_level=1)


if __name__ == "__main__":
    out = next((a for a in sys.argv[2:] if a[:2] != "--"), RAW + "/q"); R = make("dollhouse"); picture(R, os.environ["TEXDIR"]); print("tris", sum(g.tris for d in (R.L, R.V) for l in d.values() for g in l), {n: sum(g.tris for g in l) for n, l in R.L.items()}, {n: sum(g.tris for g in l) for n, l in R.V.items()}, flush=True)
    if "--dry" in sys.argv: sys.exit()
    bake(R, quick="--quick" in sys.argv, mid="--mid" in sys.argv)
    for name, lm, w, g, names in R.baked:                                    # one material for everything that has its colours in the picture
        if name.startswith("P:"): continue
        if lm: g.M[:] = "doll"
        else: g.M[:] = [m.split(":")[0] for m in g.M]
        names[:] = sorted(set(g.M))
    export(R, out)
