"""The whole property from above. Same frame as the house. Built places stand where the game has them."""
import math, random
from signs import *
import signs as S

SLATE = "#8f959e"
PLACES = [  # code, name, state, x, y, size, second line
    ("S1", "Highway", "b", -30, -33.2, 1.15, ""), ("S2", "Main gate", "b", 8.6, -26.4, .95, ""), ("S3", "Fountain", "b", 0, -17.0, .95, ""), ("S4", "Front lawn + jhoole", "b", -20.5, -12.0, 1.0, ""), ("S5", "Bhool-bhulaiya", "b", 31.1, -24.6, 1.0, "18 × 16 m, bijli par badalti hai"),
    ("S6", "Pichhla aangan", "b", -12.6, 23.4, .95, ""), ("S7", "Maidan", "b", -12.0, 38.6, 1.25, "jhoole, talaab, Bada Carousel"), ("S8", "Guard room", "n", -8.8, -27.0, .80, ""), ("S9", "Service gate", "n", 47.0, -27.0, .85, ""), ("S10", "Gaadiyon ka|aangan", "n", 46.3, 4.5, .85, ""),
    ("S11", "Patio", "n", 30.0, 14.6, .80, ""), ("S12", "Sabzi ka|bagicha", "n", 21.5, 28.6, .70, ""), ("S13", "Tennis court", "n", 33.5, 45.2, 1.0, "24 × 11 m"), ("S14", "Helipad", "n", 45.0, 56.3, .95, "gola 11 m"), ("S15", "Kaanch ka greenhouse", "n", 19.6, 61.5, .85, "12 × 7 m"), ("S16", "Phalon ka bagicha", "n", 32.3, 61.6, .85, ""), ("S17", "Jungle + purani kabrein", "n", -42.4, 14.0, .80, ""),
]


def hip(P, x0, y0, x1, y1, c=SLATE, f=None):
    """a hipped roof from above"""
    w, h_ = x1 - x0, y1 - y0; r = min(w, h_) / 2 if f is None else f; a, b = ((x0 + r, (y0 + y1) / 2), (x1 - r, (y0 + y1) / 2)) if w >= h_ else (((x0 + x1) / 2, y0 + r), ((x0 + x1) / 2, y1 - r)); P.L["wallshadow"] += [f'<rect x="{x0}" y="{y0}" width="{w}" height="{h_}" transform="translate({o} {-o})" fill="#1c1710" opacity="{q}"/>' for o, q in ((.15, .14), (.4, .10), (.7, .07))]
    if w >= h_: F = [([(x0, y0), (x1, y0), b, a], -.06), ([(x0, y1), (x1, y1), b, a], .20), ([(x0, y0), (x0, y1), a], .10), ([(x1, y0), (x1, y1), b], -.16)]
    else: F = [([(x0, y0), (x1, y0), a], -.06), ([(x0, y1), (x1, y1), b], .20), ([(x0, y0), (x0, y1), b, a], .10), ([(x1, y0), (x1, y1), b, a], -.16)]
    for p, k in F: P.add("walls", '<polygon points="' + " ".join(f"{u:.2f},{t:.2f}" for u, t in p) + f'" fill="{shade(c, k)}" stroke="#4a4f57" stroke-width=".07" stroke-linejoin="round"/>')
def flat(P, x0, y0, x1, y1, c="#c9c5ba", pat=None): P.L["wallshadow"] += [f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" transform="translate({o} {-o})" fill="#1c1710" opacity="{q}"/>' for o, q in ((.12, .14), (.32, .10))]; P.add("walls", f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="{pat or c}" stroke="#4a4f57" stroke-width=".09"/><rect x="{x0 + .3}" y="{y0 + .3}" width="{x1 - x0 - .6}" height="{y1 - y0 - .6}" fill="none" stroke="#4a4f57" stroke-width=".04" opacity=".6"/>')
def dome(P, x, y, r, c="#cfe6ee"): P.put([S.circ(0, 0, r, c, s="#4a4f57", sw=.07, sh=True)] + [S.line(0, 0, r * math.cos(a), r * math.sin(a), s="#4a4f57", sw=.05) for a in [i * math.pi / 6 for i in range(12)]] + [S.circ(0, 0, r * .55, "none", s="#4a4f57", sw=.05), S.circ(0, 0, r * .12, "#c79f45")], x, y, layer="walls")


def roofs(P):
    flat(P, -14.5, -.45, -8.6, 9.0); flat(P, -10.15, 12.0, -1.9, 18.75); hip(P, -29.95, .37, -14.05, 12.27); hip(P, -14.45, 8.85, -2.55, 17.75); hip(P, -14.5, -.45, -2.6, 3.8); flat(P, 2.0, 12.9, 19.65, 18.75); flat(P, 13.15, 5.05, 19.55, 13.45); hip(P, 13.15, .37, 33.5, 7.2); hip(P, 4.05, 18.3, 19.65, 31.55); hip(P, 1.8, -.45, 13.5, 13.3, "#868c96"); hip(P, -9.2, 3.3, -2.4, 9.4, "#979da6"); hip(P, -3.15, -.75, 2.35, 18.9, "#9aa0a9")
    dome(P, -23.82, -.9, 1.75); dome(P, 16.6, 9.4, 2.35); P.L["wallshadow"].append('<rect x="19.55" y="7.25" width="22.1" height="5.4" transform="translate(.3 -.3)" fill="#1c1710" opacity=".14"/>'); P.add("walls", '<rect x="19.55" y="7.25" width="22.1" height="5.4" fill="url(#f_deck)" stroke="#4a4f57" stroke-width=".09"/>'); flat(P, 33.15, .37, 41.65, 7.25); P.add("walls", '<rect x="19.6" y="7.2" width="3.3" height="4.5" fill="url(#f_glassroof)" stroke="#5b9db3" stroke-width=".10"/>'); [P.put(S.tree(.55, 200 + i, "#7a9c63"), 24.5 + i * 2.6, 11.9, layer="walls") for i in range(6)]
    P.L["wallshadow"].append('<rect x="19.6" y="16.1" width="21.8" height="10.3" transform="translate(.4 -.4)" fill="#1c1710" opacity=".10"/>'); P.add("walls", '<path d="M23.4 16.06H41.34V26.34H23.4V18.4H19.55V16.06Z" fill="#cfe6ee" stroke="#5b9db3" stroke-width=".12"/><rect x="27" y="18.6" width="12.6" height="5" fill="url(#water)" opacity=".75"/>' + "".join(f'<path d="M{x:.2f} 16.06V26.34" stroke="#5b9db3" stroke-width=".07"/>' for x in [23.4 + i * 1.794 for i in range(1, 10)]) + '<path d="M23.4 21.2H41.34" stroke="#5b9db3" stroke-width=".12"/>')
    flat(P, 23.15, 26.15, 41.55, 33.35); [P.put(S.solar(1.5, 2.3), 25.0 + i * 1.75, y, layer="walls") for i in range(9) for y in (28.3, 31.1)]; [P.put(S.solar(1.5, 2.3), 35.0 + i * 1.75, 3.8, layer="walls") for i in range(3)]
    P.add("walls", '<rect x="-5.5" y="-5.75" width="11" height="2.6" fill="#e2dbcb" stroke="#4a4f57" stroke-width=".07"/>' + "".join(f'<path d="M-5.5 {-5.75 + i * .37:.2f}H5.5" stroke="#8d8779" stroke-width=".05"/>' for i in range(1, 7)) + '<rect x="-1.15" y="-5.75" width="2.3" height="2.6" fill="#8f2d33"/><rect x="-5.5" y="-3.2" width="11" height="2.7" fill="#efe9dd" stroke="#4a4f57" stroke-width=".09"/>'); [P.put([S.rect(0, 0, .9, .9, "#a4563f", 0, sh=True, sw=.05), S.circ(0, 0, .22, "#2b2d31")], x, y, layer="walls") for x, y in ((-21.1, 11.2), (12.25, 22.5), (-.4, 15.9), (12.9, 8.0))]


def ground(P):
    A = P.area; k = random.Random(5); A([-50, -36, 56, 71], "url(#f_grass)", "ground"); A([-50, -36, 56, -28.6], "#7f8286", "ground"); A([-50, -29.0, 56, -28.0], "#cbbf9f", "ground")
    [A([x, -32.5, x + 2.6, -32.28], "#f4f1e6", "ground") for x in range(-50, 56, 6)]; [A([-50, y, 56, y + .14], "#f4f1e6", "ground") for y in (-35.6, -29.3)]
    # drives
    g = "url(#f_gravel)"; e = "#a8997c"; from shapely.geometry import box, Point; from shapely.ops import unary_union
    A(unary_union([box(-3.1, -28.2, 3.1, -16), Point(0, -11.6).buffer(7.0, 32), box(-6.6, -9.8, 6.6, -5.6)]).intersection(box(-60, -60, 60, -5.7)), g, "ground", e, .10); A(unary_union([box(44.4, -28.2, 48.8, 4), box(41.65, -5.5, 50.6, 13.4)]), g, "ground", e, .10); A([[-15.9, 12.3, -9.7, 21.3], [-15.9, 18.75, 4.05, 21.3], [2.0, 18.75, 4.05, 33.6], [2.0, 31.55, 23.3, 33.6], [19.4, 12.4, 41.65, 16.2]], "url(#f_pave)", "ground", "#b9b1a3", .06)
    # yard, field
    A([-31, 12.27, 2.0, 25.4], "url(#f_mud)", "ground"); A([[-15.9, 12.3, -9.7, 21.3], [-15.9, 18.75, 4.05, 21.3]], "url(#f_pave)", "ground", "#b9b1a3", .06); A([(-36, 25.75), (1.8, 25.75), (1.8, 33.8), (12, 33.8), (12, 67), (-36, 67)], "#c3d0a6", "ground"); path_(P, [(-12, 25.6), (-12, 40), (-11, 58)], 1.7); path_(P, [(-12, 36), (3, 38), (3.6, 40)], 1.4); path_(P, [(-12.5, 44), (-20, 45.5)], 1.4); path_(P, [(-12, 52), (-20, 55), (-28, 55.5)], 1.3); path_(P, [(-11.5, 55), (1, 56)], 1.3)
    path_(P, [(23, 32.6), (28, 35.5), (30, 38)], 1.5); path_(P, [(30, 36), (17, 38), (16, 57), (19, 57.4)], 1.5); path_(P, [(41, 34.5), (48.5, 36), (49.5, 54), (47.5, 56)], 1.6); path_(P, [(43.5, 14), (43.2, 34), (30, 35.6)], 1.8); path_(P, [(-32, 9), (-38, 10), (-43, 8), (-44, 20)], 1.1)
    ways(P)
    # walls and fences
    w = lambda *q, c="#8b8577", t=.45: P.add("low", f'<polyline points="{" ".join(f"{q[i]},{q[i + 1]}" for i in range(0, len(q), 2))}" fill="none" stroke="#4a463c" stroke-width="{t + .12}"/><polyline points="{" ".join(f"{q[i]},{q[i + 1]}" for i in range(0, len(q), 2))}" fill="none" stroke="{c}" stroke-width="{t}"/>')
    w(-4.0, -26.6, -48.5, -26.6, -48.5, 69.3, 54.5, 69.3, 54.5, -26.6, 49.4, -26.6); w(43.8, -26.6, 4.0, -26.6); w(-31.2, 12.3, -31.2, 25.6, -13.2, 25.6); w(-10.8, 25.6, 1.8, 25.6); f = dict(c="#6b4a2a", t=.12); w(-13.2, 25.6, -36, 25.6, -36, 67, 12, 67, 12, 33.8, 1.8, 33.8, 1.8, 25.6, **f); w(-34, -6, -34, -25.2, -3.6, -25.2, **f); w(3.6, -25.2, 42.5, -25.2, 42.5, -6, **f)
    for x in (-3.7, 3.7, 43.9, 49.3): P.put([S.rect(0, 0, 1.0, 1.0, "#b9b3a6", 0, sh=True, sw=.06), S.circ(0, 0, .28, GLOW, sw=.04)], x, -26.6)
    [P.put([S.line(0, 0, s * .9, 2.9, s="#2b2d31", sw=.16)], -s * 3.2, -26.4) for s in (1, -1)]


WAYS = []
def path_(P, p, w): from shapely.geometry import LineString; WAYS.append(LineString(p).buffer(w / 2, 12))
def ways(P): from shapely.ops import unary_union; P.area(unary_union(WAYS), "#ded3bb", "ground", "#b7a987", .09); WAYS.clear()


def maze(P):
    """7 x 6 cells of 2.6 m as in src/fx/maze.js; the hedges stand here the way one flash of lightning left them"""
    X0, Y1, C, NX, NY = 22, -7, 2.6, 7, 6; k = random.Random(24); see = {(0, 2)}; st = [(0, 2)]; gone = {("v", 0, 2), ("h", 4, 6)}
    while st:
        c, r = st[-1]; n = [(c + a, r + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= c + a < NX and 0 <= r + b < NY and (c + a, r + b) not in see]
        if not n: st.pop(); continue
        q = k.choice(n); see.add(q); st.append(q); gone.add(("v", max(c, q[0]), r) if q[1] == r else ("h", c, max(r, q[1])))
    P.area([X0 - .6, Y1 - NY * C - .6, X0 + NX * C + .6, Y1 + .6], "#d9ceb2", "ground"); T = .95
    from shapely.geometry import box; from shapely.ops import unary_union; H = [box(X0 + c * C - T / 2, Y1 - (r + 1) * C - T / 2, X0 + c * C + T / 2, Y1 - r * C + T / 2) for c in range(NX + 1) for r in range(NY) if ("v", c, r) not in gone] + [box(X0 + c * C - T / 2, Y1 - r * C - T / 2, X0 + (c + 1) * C + T / 2, Y1 - r * C + T / 2) for c in range(NX) for r in range(NY + 1) if ("h", c, r) not in gone]
    u = unary_union(H).buffer(-.3).buffer(.3); from pen import shape; d = shape(u); [P.add("shadow", f'<path d="{d}" transform="translate({o} {-o})" fill="#1c1710" fill-rule="evenodd" opacity="{q}"/>') for o, q in ((.12, .14), (.32, .10))]; P.area(u, "#5f7f4d", "things", "#3f5a34", .09); P.area(u.buffer(-.22), "#769a5f", "things")


def things(P, mode="full"):
    p = P.put; k = random.Random(8); t = lambda x, y, s, z=.62, c="#4c5a3c", **q: P.text(x, y, s, z, 600, c, **q)
    p([S.circ(0, 0, 2.35, "#e9e2d2", sh=True, sw=.08), S.circ(0, 0, 2.0, "url(#water)", sw=.05), S.circ(0, 0, .85, "#e9e2d2", sw=.05), S.circ(0, 0, .3, "#f7f5ef", sw=.04)], 0, -11.6); p(S.car("limo", "#1f2226"), 4.9, -10.4, 175)
    # front lawn as built
    p([S.line(-3.6, 0, 3.6, 0, s="#8e2b36", sw=.16)] + [S.line(x, -.9, x, .9, s="#8e2b36", sw=.14) for x in (-3.6, 0, 3.6)] + [S.rect(x, 0, .5, .3, WAL, .05, sh=True, sw=.04) for x in (-2.4, -1.2, 1.2, 2.4)], -12.5, -17); slide_(P, -22.6, -15.5, "#3b62b0"); [p(bench(1.8, .6), x, y, a) for x, y, a in ((9, -14, 90), (-8.1, -16.9, 90))]; p([S.rect(0, 0, 1.7, .7, "#6f9a5d", .2, sh=True, sw=.04)] + [S.circ(x, 0, .16, "#c9485b", s="none") for x in (-.6, -.2, .2, .6)], -4.75, -21.02, 90); wheel(P, -12.6, -21.7, 1.7)
    maze(P)
    p(S.well(1.0), -5.9, 22.9); p(S.kennel(), -25.2, 18.6); p(S.swingseat(1.4), -27.6, 16.2, 180); p(S.sheets(3.6, 2, 1.0), -21.0, 22.9)
    # the field as built
    p([S.ell(0, 0, 5.8, 5.4, "#b59f78", sw=.08), S.ell(0, 0, 4.7, 4.3, "#8b7a5a", sw=.05), S.ell(.4, -.3, 2.6, 2.2, "#5f6f63", sw=.05)], -25.5, 47); wheel(P, -12, 45, 3.2, True); p([S.rect(0, 0, 3.0, 2.0, "#8e2b36", 0, sh=True, sw=.05)] + [S.rect(-1.2 + i * .6, 0, .3, 2.0, "#f1e8d8", 0, sw=.02) for i in range(5)], -6.2, 29.65 + .5); p([S.circ(0, 0, .8, "#c79f45", sh=True, sw=.05), S.rect(0, .6, .5, 1.6, "#8e2b36", 0, sw=.04)], -5.9, 35.9); p([S.line(-2.8, 0, 2.8, 0, s="#8e2b36", sw=.16)] + [S.line(x, -.9, x, .9, s="#8e2b36", sw=.14) for x in (-2.8, 2.8)] + [S.rect(x, 0, .5, .3, WAL, .05, sh=True, sw=.04) for x in (-1.4, 0, 1.4)], 3.6, 41.5); slide_(P, -20.2, 57.2, "#8e2b36", 5.0)
    p([S.circ(0, 0, 2.4, "none", s="#3b5068", sw=.12)] + [S.line(0, 0, 2.4 * math.cos(a), 2.4 * math.sin(a), s="#3b5068", sw=.10) for a in [i * math.pi / 4 for i in range(8)]] + [S.circ(0, 0, 1.3, "none", s="#3b5068", sw=.10)], -29.5, 57.5); p([S.circ(0, 0, 1.5, "#d8c3a2", sh=True, sw=.05), S.circ(0, 0, .85, "#e6e9eb", sw=.05), S.circ(0, 0, .35, "#8e2b36", sw=.04)] + [S.poly([(math.cos(a) * .8, math.sin(a) * .8), (math.cos(a + .25) * 1.45, math.sin(a + .25) * 1.45), (math.cos(a - .25) * 1.45, math.sin(a - .25) * 1.45)], "#8e2b36", sw=.03) for a in (1.57, 3.66, 5.76)], -11, 61); p([S.ell(0, 0, 1.5, .8, "#9aa0a6", sh=True, sw=.05), S.circ(1.5, 0, .55, "#aeb4ba", sw=.05), S.line(1.9, 0, 2.9, .3, s="#9aa0a6", sw=.25)], 2, 57.2); p([S.rect(0, 0, 4.2, 3.6, "#e2cf9f", .2, s="#8a6a45", sw=.2)], -19.6, 32.2)
    if mode == "full": [t(x, y, s) for x, y, s in ((-25.5, 40.6, "Sookha talaab"), (-12, 49.4, "Bada Carousel"), (-20.6, 61.0, "Fisalpatti"), (-29.5, 61.0, "Jungle gym"), (-11, 63.5, "Rocket"), (2.4, 59.2, "Haathi"), (3.8, 43.7, "Jhoole"), (-.8, 36.0, "Taakat aazmao"), (-20, 29.4, "Ret"), (-6.2, 28.55, "Ticket"), (-12.4, -14.8, "Jhoole"), (-22.7, -18.6, "Fisalpatti"), (-16.8, -23.6, "Chhota carousel"), (-5.9, 24.5, "Kuan"), (-25.4, 20.2, "Kutte ka ghar"))]
    # new: guard, tennis, helipad, greenhouse, fruit trees, graves
    from sthal import hip as _h; _h(P, -8.2, -25.0, -4.6, -22.2, "#a4563f"); _h(P, 50.2, -25.0, 53.4, -22.4, "#a4563f")
    P.area([19.5, 38.2, 47.5, 53.0], "#6f9a80", "ground", "#4a6b58", .14); P.area([21.6, 40.1, 45.4, 51.1], "#b5674a", "ground"); L = lambda *q: P.add("low", f'<polyline points="{" ".join(f"{q[i]},{q[i + 1]}" for i in range(0, len(q), 2))}" fill="none" stroke="#fffdf8" stroke-width=".12"/>'); L(21.6, 40.1, 45.4, 40.1, 45.4, 51.1, 21.6, 51.1, 21.6, 40.1); L(21.6, 41.5, 45.4, 41.5); L(21.6, 49.7, 45.4, 49.7); L(27.1, 41.5, 27.1, 49.7); L(39.9, 41.5, 39.9, 49.7); L(27.1, 45.6, 39.9, 45.6); P.add("low", '<path d="M33.5 39.4V51.8" stroke="#23262c" stroke-width=".14"/>')
    p([S.circ(0, 0, 5.6, "#b9bcc0", sh=True, sw=.10), S.circ(0, 0, 4.9, "none", s="#fffdf8", sw=.22), S.line(-1.4, -2.0, -1.4, 2.0, s="#fffdf8", sw=.55), S.line(1.4, -2.0, 1.4, 2.0, s="#fffdf8", sw=.55), S.line(-1.4, 0, 1.4, 0, s="#fffdf8", sw=.55)] + [S.circ(5.25 * math.cos(a), 5.25 * math.sin(a), .16, GLOW, sw=.03) for a in [i * math.pi / 6 for i in range(12)]], 45.0, 60.2)
    P.area([13.6, 58.0, 25.6, 65.0], "#d5e8ee", "low", "#5b9db3", .16); P.add("things", "".join(f'<path d="M{x} 58V65" stroke="#5b9db3" stroke-width=".07"/>' for x in range(15, 26, 1)) + '<path d="M13.6 61.5H25.6" stroke="#5b9db3" stroke-width=".18"/>'); [P.put(S.tree(.55, 300 + i, "#7aa565"), 14.6 + (i % 10) * 1.12, 59.3 + (i // 10) * 4.4) for i in range(20)]
    [P.put(S.tree(1.15, 340 + i + j * 6, "#93ab6a") + [S.circ(.4 * math.cos(q), .4 * math.sin(q), .13, "#c9485b", s="none") for q in (0, 1.6, 3.1, 4.7)], 28.6 + i * 2.7, 57.6 + j * 2.9 + (.0 if i % 2 else .3)) for i in range(4) for j in range(4)]
    [p([S.rect(0, 0, .75, 1.7, "#a59f90", .1, sh=True, sw=.05), S.rect(0, .75, .85, .22, "#c9c4b6", .08, sw=.04)], -45.6 + (i % 4) * 2.0, 17.6 + (i // 4) * 3.2 + k.uniform(-.2, .2), k.uniform(-9, 9)) for i in range(8)]
    p(S.car("suv", "#e3e6e8"), 46.0, 9.6, 90); p(S.car("sport", "#a3262f"), 46.5, -9.0, 3); p(S.firepit(.8), 27.2, 14.4); p(S.parasol(1.4), 34.4, 14.3)
    # trees: woods in the west and along the walls
    busy = [(-36, 25, 12.6, 67.5), (-31.5, -7, 42, 34), (20.5, -24, 42, -5), (-9.5, -27, 9.5, -4), (42.6, -28, 51, 14.5), (12.5, 35, 52, 67), (-46.8, 12.5, -37.4, 23.2), (-27, -24.5, -7, -11)]
    pts = []; n = 0
    while len(pts) < 150 and n < 9000:
        n += 1; x, y, r = k.uniform(-49.5, 55.4), k.uniform(-24.2, 70.4), k.uniform(1.3, 2.7)
        if any(a - r * .7 < x < c + r * .7 and b - r * .7 < y < d + r * .7 for a, b, c, d in busy) or any(math.hypot(x - u, y - v) < (r + q) * .84 for u, v, q in pts): continue
        pts.append((x, y, r))
    for i, (x, y, r) in enumerate(pts): p(S.tree(r, 400 + i, ["#86a56f", "#7c9d67", "#6f9160", "#94ab75"][i % 4]), x, y)
    [p([S.circ(0, 0, .22, GLOW, sh=True, sw=.05)], s * 3.8, y) for s in (-1, 1) for y in (-24, -21, -18)]; [p(S.bush(.6, 600 + i), s * 6.9, -4.4 - i * .0) for i, s in enumerate((-1, 1))]


def slide_(P, x, y, c, l=3.4): P.put([S.rect(0, 0, .9, l, c, .2, sh=True, sw=.05), S.rect(0, 0, .55, l - .2, shade(c, .35), .15, sw=.03), S.rect(0, l / 2 + .4, 1.0, .9, "#8d9298", 0, sw=.05)], x, y, 20)
def wheel(P, x, y, r, big=False): P.put([S.circ(0, 0, r * 1.12 if big else r * 1.05, "#b9b3a6", sh=True, sw=.06), S.circ(0, 0, r, "#f1e8d8", sw=.06)] + [S.poly([(0, 0), (r * math.cos(a), r * math.sin(a)), (r * math.cos(a + .39), r * math.sin(a + .39))], "#b3262e", s="none") for a in [i * math.pi / 4 for i in range(8)]] + [S.circ(0, 0, r * .16, "#c79f45", sw=.05)], x, y)
