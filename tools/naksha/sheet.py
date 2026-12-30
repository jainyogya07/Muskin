"""python sheet.py neeche|upar|tehkhana|site OUT.svg   puts one floor on paper"""
import sys, importlib, math
import signs as S, pen
from pen import *

K = 75


def size_of(g):
    b = geom(g).bounds; r = lambda q: int(q * 10 + .5001) / 10; return f"{r(b[2] - b[0])} × {r(b[3] - b[1])} m"


def rooms(P, R, walls=True, t=.45, mass=(), minus=(), doors=(), windows=(), shadow=True, cutx=()):
    for c, n, g, f, st, lab, sub in R: P.area(g, f"url(#{f})", "floor")
    cut = []
    for d in list(doors):
        a, b = d.get("v") or d["h"]; c, w = d["c"], d["w"]; cut.append([a, c - w / 2, b, c + w / 2] if "v" in d else [c - w / 2, a, c + w / 2, b])
    out = P.walls([r[2] for r in R], cut, t, mass, minus, shadow=shadow) if walls else None
    if mass: core = unary_union([geom(q) for q in mass]).difference(unary_union([geom(r[2]) for r in R]).buffer(.26, join_style=2)).buffer(-.09, join_style=2).buffer(.09, join_style=2); core = unary_union([q for q in (core.geoms if hasattr(core, "geoms") else [core]) if q.area > 1.2]); core.is_empty or P.area(core, "url(#f_poche)", "walls")
    for d in doors: P.door(d)
    for w in windows: P.window(w)
    return out


GLASS = "#5b9db3"
def glasswall(P, R, doors=(), t=.14):
    """thin glass walls with posts around light rooms"""
    for c, n, g, f, st, lab, sub in R: P.area(g, f"url(#{f})", "floor")
    u = unary_union([geom(r[2]) for r in R]); w = u.buffer(t, join_style=2).difference(u)
    for d in doors:
        a, b = d.get("v") or d["h"]; c, q = d["c"], d["w"]; w = w.difference(box(a, c - q / 2, b, c + q / 2) if "v" in d else box(c - q / 2, a, c + q / 2, b))
    P.L["wallshadow"].append(f'<path d="{shape(w)}" transform="translate(.05 -.05)" fill="#1c1710" fill-rule="evenodd" opacity=".16"/>'); P.add("walls", f'<path d="{shape(w)}" fill="#a9d3e0" fill-rule="evenodd" stroke="{GLASS}" stroke-width=".025"/>')
    return u, w


def posts(P, pts, r=.09, f=INK): [P.add("walls", f'<rect x="{x - r}" y="{y - r}" width="{2 * r}" height="{2 * r}" fill="{f}"/>') for x, y in pts]


def holes(f):
    return [Polygon(i) for q in (f.geoms if hasattr(f, "geoms") else [f]) for i in q.interiors]


def finish(P, R, mode, extra=()):
    """names: on zoom pages every room has its name; on the whole sheet small rooms carry the number only"""
    st = dict(b="built", n="new", h="hidden", x="new", o="out")
    for c, n, g, f, s, lab, sub in list(R) + list(extra):
        if not lab: continue
        z = lab[2]; big = mode == "zoom" or z >= .30
        if mode == "full" and c and not big: P.raw(P.tag(P.X(lab[0]), P.Y(lab[1]), c, .50 * P.K, dict(built=GREEN, new=GOLD, hidden=RED, out="#4f6b47")[st[s]])); continue
        if mode == "full":  # as big as the room allows
            q = geom(g); b = q.bounds; cut = q.intersection(box(b[0] - 1, lab[1] - .05, b[2] + 1, lab[1] + .05)); room = min(cut.bounds[2] - cut.bounds[0], 2 * min(lab[0] - cut.bounds[0], cut.bounds[2] - lab[0]) + .1) if not cut.is_empty else b[2] - b[0]; sb = size_of(g) if sub is None else sub; z = max(z, min(z * 1.42, room / (max(max(wide(q_) for q_ in n.split("|")), wide(sb) * .7) + .9)))
        if c: P.label(lab[0], lab[1], c, n, size_of(g) if sub is None else sub, z, st[s], lab[3] if len(lab) > 3 else 0)
        elif n: P.text(lab[0], lab[1], n, z, 600, "#5b5f66")


def secret(P, x, y, code, t="", size=.26, rot=0, dy=.42):
    P.raw(P.tag(P.X(x), P.Y(y), code, size * 1.25 * P.K, RED)); [P.text(x, y - dy - i * size * 1.15, q, size, 600, RED) for i, q in enumerate(t.split("|")) if q]


def neeche(mode="zoom"):
    import neeche as D
    P = Sheet(-33, -15, 53, 38, K); v, h = D.v, D.h
    # ground outside
    P.area([-33, -15, 53, 38], "url(#f_grass)", "ground"); P.area([-31, 12.27, 4.05, 25.4], "url(#f_mud)", "ground"); P.area([[-15.9, 12.3, -9.7, 21.3], [-15.9, 18.75, 4.05, 21.3], [2.0, 18.75, 4.05, 33.6], [2.0, 31.55, 23.3, 33.6]], "url(#f_pave)", "ground", "#b9b1a3", .03); P.area([19.4, 12.4, 41.65, 16.2], "url(#f_pave)", "ground", "#b9b1a3", .03)
    court = geom([-6.6, -9.8, 6.6, -5.6]).union(geom(("o", 0, -11.6, 7.0))); P.area(court.intersection(box(-33, -15, 53, 38)), "url(#f_gravel)", "ground", "#a8997c", .05); P.area([41.65, -15, 50.2, 13.4], "url(#f_gravel)", "ground", "#a8997c", .05)
    for q in ([-31.35, 12.27, -31, 25.75], [-31.35, 25.4, -13.2, 25.75], [-10.8, 25.4, 2.0, 25.75]): P.area(q, "#8b8577", "walls", INK, .02)
    # porch and steps as built
    P.area([-5.5, -3.2, 5.5, -.45], "url(#f_marble)", "ground", INK, .03); [P.area([-5.5, -3.2 - .32 * (i + 1), 5.5, -3.2 - .32 * i], "#efe9dd" if i % 2 else "#e5dece", "ground", INK, .018) for i in range(8)]; P.put(runner_strip(2.3, 5.2), 0, -3.2, layer="low", shadow=False); [P.put(S.column(.34, "#efe9dd"), x, -2.75) for x in (-4.9, -2.35, 2.35, 4.9)]; [P.put(S.tree(.62, i, "#7a9c63"), x, -4.6) for i, x in enumerate((-6.5, 6.5))]
    P.put([S.circ(0, 0, 2.35, "#e9e2d2", sh=True, sw=.03), S.circ(0, 0, 2.0, "url(#water)", sw=.02), S.circ(0, 0, .85, "#e9e2d2", sw=.02), S.circ(0, 0, .62, "url(#water)", sw=.015), S.circ(0, 0, .22, "#f7f5ef", sw=.015)], 0, -11.6)
    P.put(S.car("limo", "#1f2226"), 5.0, -9.6, 172)
    m = rooms(P, D.ROOMS, mass=D.MASS, doors=D.DOORS, windows=D.WINDOWS); hs = holes(m[1]); hs and print("holes", [tuple(round(q, 2) for q in i.bounds) for i in hs])
    glasswall(P, D.GLASSROOMS, [d for d in D.SPADOORS] + [h(15.9, 16.3, 30.0, 3.0, "slide"), h(15.9, 16.3, 21.4, 1.6, "slide")]); n = rooms(P, D.SPA, t=.35, doors=D.SPADOORS, windows=D.SPAWINDOWS); [P.door(d) for d in (h(16.06, 16.2, 30.0, 3.0, "slide"), h(16.06, 16.2, 21.4, 1.6, "slide"))]
    posts(P, [(x, y) for x in (23.43, 26.4, 32.33, 35.3, 38.26, 41.27) for y in (16.13,)] + [(41.27, y) for y in (19.4, 22.8)] + [(23.43, y) for y in (18.37, 20.9, 23.5)])
    # places open to the sky or with a roof on columns
    for c, name, g, f, s, lab, sub in D.OUT: P.area(g, f"url(#{f})", "floor", INK, .03)
    D.things(P); garden(P)
    P.add("open", '<rect x="-9" y="1.85" width=".4" height="1.1" fill="#f4c9c3"/><rect x="-8.85" y="1.85" width=".10" height="1.1" fill="#bfe0ea" stroke="#b3262e" stroke-width=".025"/>')  # the mirror that is a window from behind
    P.raw('<path d="M-2.58 5.5V9.35" stroke="#b3262e" stroke-width=".06" stroke-dasharray=".16 .12" fill="none"/>', "over")
    finish(P, D.ROOMS + D.SPA + D.GLASSROOMS + D.OUT, mode)
    z = .26 if mode == "zoom" else .38; [secret(P, x, y, c, t if mode == "zoom" else "", z, dy=.40) for x, y, c, t in D.SECRETS]
    D.outside_text(P, mode); P.north(-30.1, 34.4, 1.25)
    return P, unary_union([m[1], n[1], geom(D.GLASSROOMS[0][2]).buffer(.14), geom(D.GLASSROOMS[1][2]).buffer(.14)])


def upar(mode="zoom"):
    import upar as D, neeche as N
    P = Sheet(-33, -15, 53, 38, K); _, foot = neeche("zoom")
    P.area([-33, -15, 53, 38], "#e6ead9", "ground"); P.area(foot, "url(#f_roof)", "ground", "#a7a294", .04); P.area([-14.0, 12.72, -10.15, 18.3], "url(#f_roof)", "ground", "#a7a294", .04)
    P.area(geom(N.GLASSROOMS[0][2]).buffer(.14, join_style=2).union(geom(N.GLASSROOMS[1][2]).buffer(.14, join_style=2)), "url(#f_glassroof)", "ground", GLASS, .06)
    for c, name, g, f, s, lab, sub in D.OUT: P.area(g, f"url(#{f})", "floor", INK, .03)
    m = rooms(P, D.ROOMS, mass=D.MASS, minus=D.GLASS[0], doors=D.DOORS, windows=D.WINDOWS); hs = [i for i in holes(m[1]) if abs(i.bounds[0] + 14.05) > .1]; hs and print("holes", [tuple(round(q, 2) for q in i.bounds) for i in hs])  # the open court is a hole on purpose
    g = geom(D.GLASS[1]).difference(box(22.7, 10.275, 22.95, 11.125)); P.L["wallshadow"].append(f'<path d="{shape(g)}" transform="translate(.05 -.05)" fill="#1c1710" opacity=".16"/>'); P.add("walls", f'<path d="{shape(g)}" fill="#a9d3e0" stroke="{GLASS}" stroke-width=".025"/>'); posts(P, D.GLASS[2], .07)
    [P.put(S.rail(*q)) for q in ((19.6, 12.6, 41.6, 12.6, 41.6, 7.3),)]
    D.things(P); finish(P, D.ROOMS + D.OUT, mode); z = .24 if mode == "zoom" else .34; [secret(P, x, y, c, t if mode == "zoom" else "", z) for x, y, c, t in D.SECRETS]
    D.outside_text(P, mode); P.north(-29.6, 30.4, 1.25); return P, unary_union([m[1]] + [geom(o[2]) for o in D.OUT])


def tehkhana(mode="zoom"):
    import tehkhana as D
    P = Sheet(-33, -9, 53, 38, K); P.area([-33, -9, 53, 38], "url(#f_earth)", "ground"); _, foot = neeche("zoom"); P.L["ground"].append(f'<path d="{shape(foot)}" fill="none" stroke="#a7997a" stroke-width=".05" stroke-dasharray=".35 .22"/>')
    # light well of the chapel, tunnel to the field, tank of the pool
    P.area([-25.1, 15.65, -22.54, 17.3], "url(#f_slab)", "floor", INK, .05); P.area([[-13.65, 12.27, -12.35, 38]], "url(#f_darkslab)", "floor"); [P.area(q, INK, "walls") for q in ([-13.95, 12.27, -13.65, 38], [-12.35, 12.27, -12.05, 38])]; P.raw('<path d="M-13 14V37" stroke="#1f5c99" stroke-width=".05" stroke-dasharray=".3 .2" fill="none"/><path d="M-13 37.7L-13.22 37.1H-12.78Z" fill="#1f5c99"/>', "over")
    P.area(box(26.55, 18.15, 40.05, 24.05).difference(box(27, 18.6, 39.6, 23.6)), "#8b8d90", "walls", INK, .02)
    m = rooms(P, D.ROOMS, mass=D.MASS, doors=D.DOORS, windows=D.WINDOWS); hs = holes(m[1]); hs and print("holes", [tuple(round(q, 2) for q in i.bounds) for i in hs])
    D.things(P); finish(P, D.ROOMS, mode); z = .26 if mode == "zoom" else .38; [secret(P, x, y, c, t if mode == "zoom" else "", z) for x, y, c, t in D.SECRETS]
    D.outside_text(P, mode); P.north(-29.6, 30.4, 1.25); return P, m[1]


def sthal(mode="full"):
    import sthal as D
    P = Sheet(-50, -36, 56, 71, 42); D.ground(P); D.things(P, mode); D.roofs(P); st = dict(b="built", n="new")
    for c, n, s, x, y, z, sub in D.PLACES: P.label(x, y, c, n, sub, z, st[s])
    for x, y, n, z in ((-22.0, 6.3, "Left wing", 1.15), (-.4, 8.2, "Beech ka|hissa", 1.0), (26.8, 3.4, "Right wing", 1.15), (11.9, 25.6, "Owner ka|hissa", 1.1), (31.9, 21.2, "Pool + spa", 1.15)): P.label(x, y, None, n, "", z, "built")
    P.north(-45.4, -20.2, 2.1); return P, box(-50, -36, 56, 71)


def garden(P):
    import random; k = random.Random(11)
    # yard: well, kennel, swing, line with washing, stump, red cycle (as built)
    P.put(S.well(.95), -5.9, 22.9); P.put(S.kennel(), -25.2, 18.6); P.put([S.circ(0, 0, .42, "#a77a4e", sh=True), S.circ(0, 0, .28, "none", sw=.01), S.circ(0, 0, .14, "none", sw=.01), S.line(-.3, .1, .45, .5, s="#7d8186", sw=.06)], -23.65, 15.2); P.put(S.cycle(), -21.6, 15.4, 35); P.put(S.swingseat(1.3), -27.6, 16.2, 180); P.put(S.sheets(3.4, 2, 1.0), -19.4, 22.9); P.put(S.tree(2.3, 5, "#8f9f75"), -28.4, 22.6)
    # beds and trees along the house
    for x0, x1, y in ((-29.6, -26.0, -.25), (-21.4, -14.8, -.25), (-13.9, -7.6, -1.05), (7.2, 13.2, -1.05), (14.2, 33.0, -.25), (34.0, 41.2, -.25)): P.put(S.bed_flowers(x1 - x0, .8, int(x0 * 7) % 91), (x0 + x1) / 2, y)
    for i, (x, y, r, c) in enumerate(((-29.4, -6.5, 2.5, 0), (-24.6, -10.9, 2.1, 1), (-17.0, -6.3, 2.2, 0), (-12.0, -10.8, 1.9, 1), (12.4, -7.0, 2.0, 0), (17.6, -11.2, 2.3, 1), (24.2, -6.5, 2.4, 0), (30.8, -10.9, 2.0, 1), (36.8, -6.2, 2.3, 0), (51.7, -6, 1.7, 1), (51.8, 3, 1.6, 0), (51.6, 17.5, 1.9, 1), (46.0, 22.5, 2.6, 0), (45.0, 31.5, 2.4, 1), (50.8, 28.0, 2.2, 0), (-28.6, 31.6, 2.6, 0), (-20.6, 30.4, 2.1, 1), (-13.8, 33.4, 2.6, 0), (-3.4, 31.2, 2.2, 1), (31.5, 36.2, 1.6, 0), (38.6, 36.2, 1.6, 1))): P.put(S.tree(r, 31 + i, "#86a56f" if c else "#7c9d67"), x, y)
    # patio between the wings
    [P.put(S.lounger(), x, 14.4, 180 + a) for x, a in ((22.0, 8), (23.1, -6))]; P.put(S.rtable(.24), 22.55, 14.9); P.put(S.firepit(.62), 27.2, 14.3); [P.put(S.armchair("#d9cdb8", .74), 27.2 + 1.5 * math.cos(math.radians(a)), 14.3 + 1.15 * math.sin(math.radians(a)), a - 90) for a in (0, 180)]; P.put(S.rtable(.6), 33.2, 14.3); [P.put(S.chair("#efe6d6"), 33.2 + .86 * math.cos(math.radians(a)), 14.3 + .86 * math.sin(math.radians(a)), a - 90) for a in (45, 135, 225, 315)]; P.put(S.parasol(1.25), 33.2, 14.3, layer="over"); [P.put(S.palm(.7, 60 + i), x, y) for i, (x, y) in enumerate(((20.6, 15.2), (30.2, 13.3), (36.5, 15.3), (41.0, 13.2)))]
    # kitchen garden
    for i in range(6): P.put([S.rect(0, 0, 2.4, 1.3, "#8a6a45", .05, sh=True), S.rect(0, 0, 2.2, 1.1, "#6f553a", .03, sw=.01)] + [S.circ(-.95 + a * .27, -.36 + b * .36, .10, ["#6f9a5d", "#8fb06a", "#c9485b" if i % 2 else "#e7a33e"][(a + b + i) % 3], s="#3f5a34", sw=.008) for a in range(8) for b in range(3)], 21.6, 20.0 + i * 1.95)
    # forecourt
    P.put(S.car("suv", "#6f7d86"), 45.8, -8.2, 4); [P.put(S.bush(.5, i), 50.0, y) for i, y in enumerate((-13, -10, -4, -1, 2, 5, 8, 11))]


def runner_strip(w, d): return [S.rect(0, 0, w, d, "#8f2d33", 0, s="#5f1c22", sw=.014, op=.92)] + [S.line(s * (w / 2 - .12), -d / 2, s * (w / 2 - .12), d / 2, s="#d9b35c", sw=.04) for s in (-1, 1)]


if __name__ == "__main__":
    P, f = globals()[sys.argv[1]](*(sys.argv[3:4] or ["zoom"])); open(sys.argv[2], "w").write(P.svg())
