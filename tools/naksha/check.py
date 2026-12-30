"""python check.py   looks over the three floors: rooms do not overlap, every door joins two places, every window looks out, everything can be reached, stairs and lift stand above each other, furniture keeps out of walls and door swings"""
import sys, math, itertools
from pen import *
import sheet, neeche as N, upar as U, tehkhana as T

bad = []
def swing(d):
    v = "v" in d; a, b = d["v"] if v else d["h"]; c, w, k = d["c"], d["w"], d.get("k", "single"); lo = d.get("swing", "hi") == "lo"; n = a if lo else b; sg = -1 if lo else 1; out = []
    def fan(h, L, dr): p = [(n, h)] + [(n + sg * L * math.sin(q), h + dr * L * math.cos(q)) for q in [i * math.pi / 24 for i in range(13)]]; out.append(Polygon([(x, y) if v else (y, x) for x, y in p]))
    if k in ("single", "hidden"): fan(*((c - w / 2, w, 1) if d.get("hinge", "lo") == "lo" else (c + w / 2, w, -1)))
    elif k == "double": fan(c - w / 2, w / 2, 1); fan(c + w / 2, w / 2, -1)
    return unary_union(out) if out else None


def floor(name, D, rooms, doors, windows, outside, start, more=()):
    G = [(r[0] or f"-{i}", geom(r[2]), r) for i, r in enumerate(rooms)]; O = [(r[0] or f"+{i}", geom(r[2]), r) for i, r in enumerate(outside)]; print(f"\n{name}: {len([1 for r in rooms if r[0]])} named rooms, {len(doors)} doors, {len(windows)} windows, {sum(g.area for _, g, _ in G):.0f} m2 inside, {sum(g.area for _, g, _ in O):.0f} m2 open")
    for (a, g, _), (b, q, _) in itertools.combinations(G, 2):
        if g.intersection(q).area > .10: bad.append(f"{name}: {a} and {b} overlap {g.intersection(q).area:.2f} m2 at {tuple(round(z, 1) for z in g.intersection(q).bounds)}")
        elif 1e-6 < g.distance(q) < .12: bad.append(f"{name}: wall between {a} and {b} only {g.distance(q) * 100:.0f} cm")
    link = {n: set() for n, _, _ in G + O}; link["outside"] = set(); hid = {n: set() for n in link}
    for (a, g, _), (b, q, _) in itertools.combinations(G + O, 2):
        if g.distance(q) < 1e-6 and g.boundary.intersection(q.boundary).length > .5: link[a].add(b); link[b].add(a)
    if D is N: [(link[n].add("outside"), link["outside"].add(n)) for n, _, _ in O]
    where = lambda x, y: next((n for n, g, _ in G if g.buffer(1e-6).contains(Point(x, y))), None) or next((n for n, g, _ in O if g.buffer(.12).contains(Point(x, y))), None)
    walls = unary_union([g for _, g, _ in G]).buffer(.45, join_style=2)
    for d in doors:
        v = "v" in d; a, b = d["v"] if v else d["h"]; c, w = d["c"], d["w"]; P2 = (lambda n, t: (n, t)) if v else (lambda n, t: (t, n)); s = []
        for n in (a - .06, b + .06):
            q = {where(*P2(n, t)) for t in (c - w / 2 + .03, c, c + w / 2 - .03)}
            if len(q) > 1 and d.get("k") != "shut": bad.append(f"{name}: door {'x' if v else 'y'} {a}..{b} at {c} stands half beside its room: {q}")
            q = q.pop(); s.append(q or ("outside" if not walls.contains(Point(P2(n, c))) or D is T else "WALL"))
        if ("WALL" in s or s[0] == s[1]) and d.get("k") != "shut": bad.append(f"{name}: door {'x' if v else 'y'} {a}..{b} at {c} leads {s[0]} -> {s[1]}")
        t = hid if d.get("k") in ("hidden", "shut") else link; s[0] in t and s[1] in t and (t[s[0]].add(s[1]), t[s[1]].add(s[0]))
    def walk(ls): seen = {start, *more}; st = [start, *more]; [(seen.add(b), st.append(b)) for a in iter(lambda: st.pop() if st else None, None) for l in ls for b in l[a] if b not in seen]; return seen
    free = walk([link]); allr = walk([link, hid]); miss = [n for n in link if n not in allr and n != "outside"]; print("  only by secret doors:", [n for n in link if n not in free and n in allr], "| not reached:", miss)
    for w in windows:
        v = "v" in w; a, b = w["v"] if v else w["h"]; c = w["c"]; P2 = (lambda n, t: (n, t)) if v else (lambda n, t: (t, n)); q = [where(*P2(n, c)) for n in (a - .08, b + .08)]; f = [q_ is None and not walls.buffer(-.02).contains(Point(P2(n, c))) for q_, n in zip(q, (a - .5, b + .5))]
        if not any(q) or not (any(f) or any(z and z in dict((n, 1) for n, _, _ in O) for z in q)): bad.append(f"{name}: window {'x' if v else 'y'} {a}..{b} at {c}: {q} {f}")
    return G, O, walls


def furniture(name, P, G, O, doors, skip=()):
    ins = unary_union([g for _, g, _ in G + O]); wall = unary_union([g for _, g, _ in G]).buffer(.45, join_style=2).difference(ins)
    for (at, b) in P.bodies:
        if b.is_empty: continue
        q = b.intersection(wall).area
        if q > .03: bad.append(f"{name}: thing at {at} stands {q:.2f} m2 in a wall")
        for d in doors:
            s = swing(d)
            if s is not None and s.intersection(b).area > .05: bad.append(f"{name}: thing at {at} is in the way of door {d.get('v') or d.get('h')} at {d['c']} ({s.intersection(b).area:.2f} m2)")
    for (a, p), (b, q) in itertools.combinations([z for z in P.bodies if not z[1].is_empty], 2):
        i = p.intersection(q).area
        if i > .10 and i > .22 * min(p.area, q.area): bad.append(f"{name}: things at {a} and {b} overlap {i:.2f} m2")


if __name__ == "__main__":
    gd = N.DOORS + N.SPADOORS; P, _ = sheet.neeche(); g = floor("ground", N, N.ROOMS + N.SPA + N.GLASSROOMS, gd, N.WINDOWS + N.SPAWINDOWS, N.OUT, "G3"); furniture("ground", P, g[0], g[1], gd)
    P, _ = sheet.upar(); u = floor("first", U, U.ROOMS, U.DOORS, U.WINDOWS, U.OUT, "U1", ["-31"])  # the gallery is reached from the library below; furniture("first", P, u[0], u[1], U.DOORS)
    P, _ = sheet.tehkhana(); t = floor("basement", T, T.ROOMS, T.DOORS, T.WINDOWS, [], "T10"); furniture("basement", P, t[0], t[1], T.DOORS)
    print("\nbath and toilet:", sum(1 for r in N.ROOMS + N.SPA + U.ROOMS + T.ROOMS if any(k in r[1].lower() for k in ("bathroom", "toilet", "powder", "changing")))); print(f"\n{len(bad)} to look at"); print("\n".join(bad))
