"""Pen for the floor plans: paper, floors (patterns), walls, doors, windows, labels, dimensions -> one SVG. Metres in, pixels out (K px per metre)."""
import base64, math, os, re
from shapely.geometry import box, Polygon, Point, MultiPolygon
from shapely.ops import unary_union
import signs as S

INK = "#23262c"; PAPER = "#f7f3ea"; RED = "#b3262e"; BLUE = "#1f5c99"; GREEN = "#2f7d4f"; GOLD = "#b97a12"
esc = lambda t: str(t).replace("&", "&amp;").replace("<", "&lt;")


def patterns():
    """floors as patterns, all sizes in metres"""
    p = []; add = lambda n, w, h, body, tf="": p.append(f'<pattern id="{n}" width="{w}" height="{h}" patternUnits="userSpaceOnUse"' + (f' patternTransform="{tf}"' if tf else "") + f'>{body}</pattern>'); r = lambda x, y, w, h, f, s="none", sw=0: f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" fill="{f}" stroke="{s}" stroke-width="{sw}"/>'; import random; k = random.Random(7)
    def boards(n, c, w=.16, L=1.6, rows=8, line="#00000022", tf=""):
        b = ""
        for i in range(rows):
            o = (i * .61 % 1) * L
            for j in range(-1, 2): b += r(o + j * L, i * w, L, w, k.choice(c), line, .008)
        add(n, L, rows * w, b, tf)
    boards("f_oak", ["#e2c79c", "#dcbf92", "#e7cfa8", "#d8b98a"]); boards("f_oakv", ["#e2c79c", "#dcbf92", "#e7cfa8", "#d8b98a"], tf="rotate(90)"); boards("f_walnut", ["#c29a70", "#bd946a", "#c79f76", "#b98f65"], .18, 1.9, line="#00000026"); boards("f_walnutv", ["#c29a70", "#bd946a", "#c79f76", "#b98f65"], .18, 1.9, line="#00000026", tf="rotate(90)"); boards("f_deck", ["#d9bb93", "#d2b189", "#dfc39d"], .14, 2.2, line="#6b4a2a55"); boards("f_grey", ["#dcd8d0", "#d5d1c8", "#e2dfd8"], .2, 1.8)
    # herringbone: 2n lying and 2n standing blocks fill one square of 2L
    W, n = .115, 4; L = n * W; T = 2 * L; h = r(0, 0, T, T, "#d9b98c"); c = ["#dfc299", "#d8b98c", "#e5cda8", "#d2b081"]
    for i in range(2 * n):
        for x, y, bw, bh in ((i * W % T, i * W, L, W), ((i * W + L) % T, (i * W + W - L) % T, W, L)): q = k.choice(c); h += "".join(r(x + dx, y + dy, bw, bh, q, "#6b4a2a40", .007) for dx in (0, -T) for dy in (0, -T) if x + dx + bw > 0 and y + dy + bh > 0)
    add("f_herr", round(T, 4), round(T, 4), h, "rotate(45)")
    v = "".join(f'<path d="M{k.uniform(0, 1.8):.2f} {k.uniform(0, 1.8):.2f} q{k.uniform(-.4, .4):.2f} {k.uniform(.1, .5):.2f} {k.uniform(-.5, .5):.2f} {k.uniform(.3, .9):.2f}" stroke="#b9b1a3" stroke-width=".008" fill="none" opacity=".55"/>' for _ in range(6)); add("f_marble", 1.8, 1.8, r(0, 0, 1.8, 1.8, "#f0ece4") + v + "".join(r(i * .9, j * .9, .9, .9, "none", "#cfc8ba", .012) for i in (0, 1) for j in (0, 1)))
    v = "".join(f'<path d="M{k.uniform(0, 2):.2f} {k.uniform(0, 2):.2f} q{k.uniform(-.4, .4):.2f} {k.uniform(.1, .5):.2f} {k.uniform(-.5, .5):.2f} {k.uniform(.3, .9):.2f}" stroke="#ffffff" stroke-width=".012" fill="none" opacity=".6"/>' for _ in range(6)); add("f_greymarble", 2, 2, r(0, 0, 2, 2, "#cfd2d4") + v + "".join(r(i, j, 1, 1, "none", "#b3b7ba", .012) for i in (0, 1) for j in (0, 1)))
    add("f_check", 1.2, 1.2, r(0, 0, 1.2, 1.2, "#f3efe7") + r(0, 0, .6, .6, "#a9a7a5") + r(.6, .6, .6, .6, "#a9a7a5") + "".join(r(i * .6, j * .6, .6, .6, "none", "#8f8c88", .008) for i in (0, 1) for j in (0, 1)))
    hx = .19; H = hx * math.sqrt(3) / 2; hexa = lambda x, y, f: '<polygon points="' + " ".join(f"{x + hx * .5 * math.cos(math.radians(q)):.4f},{y + hx * .5 * math.sin(math.radians(q)):.4f}" for q in range(0, 360, 60)) + f'" fill="{f}" stroke="#b9bfc3" stroke-width=".009"/>'; add("f_hex", hx * 1.5, H, "".join(hexa(x, y, "#f3f4f3") for x, y in ((0, 0), (hx * 1.5, 0), (0, H), (hx * 1.5, H), (hx * .75, H / 2))))
    add("f_tile", .3, .3, r(0, 0, .3, .3, "#eef0ef", "#c5cbcd", .010)); add("f_smalltile", .2, .2, r(0, 0, .2, .2, "#dfe8ea", "#b4c3c8", .008)); add("f_terra", .32, .32, r(0, 0, .32, .32, "#dba788", "#b98264", .012)); add("f_slab", 1.2, .8, r(0, 0, 1.2, .8, "#d9d5cb") + r(0, 0, .7, .4, "#d3cec3", "#b3ada0", .014) + r(.7, 0, .5, .4, "#dedad1", "#b3ada0", .014) + r(0, .4, .45, .4, "#dcd8ce", "#b3ada0", .014) + r(.45, .4, .75, .4, "#d5d1c6", "#b3ada0", .014)); add("f_darkslab", 1.2, .8, r(0, 0, .7, .4, "#b4aea2", "#8d8779", .016) + r(.7, 0, .5, .4, "#bdb7ab", "#8d8779", .016) + r(0, .4, .45, .4, "#bab4a7", "#8d8779", .016) + r(.45, .4, .75, .4, "#b0aa9d", "#8d8779", .016))
    add("f_conc", 2.4, 2.4, r(0, 0, 2.4, 2.4, "#dad9d5", "#bdbbb5", .016) + "".join(f'<circle cx="{k.uniform(0, 2.4):.2f}" cy="{k.uniform(0, 2.4):.2f}" r=".012" fill="#b5b3ad"/>' for _ in range(24))); add("f_carpet", .24, .24, r(0, 0, .24, .24, "#6d3440") + "".join(f'<circle cx="{x}" cy="{y}" r=".016" fill="#854452"/>' for x, y in ((.06, .06), (.18, .18)))); add("f_carpetblue", .3, .3, r(0, 0, .3, .3, "#c3d3da") + '<circle cx=".08" cy=".08" r=".014" fill="#a9bec7"/><circle cx=".22" cy=".22" r=".014" fill="#a9bec7"/>'); add("f_softcarpet", .3, .3, r(0, 0, .3, .3, "#e3dccf") + '<circle cx=".08" cy=".08" r=".014" fill="#d0c7b6"/><circle cx=".22" cy=".22" r=".014" fill="#d0c7b6"/>')
    add("f_grass", 2.4, 2.4, r(0, 0, 2.4, 2.4, "#cfdcb9") + "".join(f'<path d="M{x:.2f} {y:.2f} l.03 .10 M{x + .05:.2f} {y:.2f} l.0 .11 M{x + .1:.2f} {y:.2f} l-.03 .10" stroke="#a9bd8b" stroke-width=".016"/>' for x, y in [(k.uniform(0, 2.2), k.uniform(0, 2.2)) for _ in range(16)])); add("f_gravel", .9, .9, r(0, 0, .9, .9, "#e5ddcd") + "".join(f'<circle cx="{k.uniform(0, .9):.2f}" cy="{k.uniform(0, .9):.2f}" r="{k.uniform(.012, .028):.3f}" fill="{k.choice(["#cbbfa9", "#d6cbb8", "#bfb29a"])}"/>' for _ in range(34))); add("f_pave", 1, .5, r(0, 0, 1, .5, "#e4ded1") + r(0, 0, .5, .25, "none", "#c6bdab", .012) + r(.5, 0, .5, .25, "none", "#c6bdab", .012) + r(.25, .25, .5, .25, "none", "#c6bdab", .012) + r(-.25, .25, .5, .25, "none", "#c6bdab", .012) + r(.75, .25, .5, .25, "none", "#c6bdab", .012))
    add("f_mud", 1.8, 1.8, r(0, 0, 1.8, 1.8, "#cbb793") + "".join(f'<circle cx="{k.uniform(0, 1.8):.2f}" cy="{k.uniform(0, 1.8):.2f}" r="{k.uniform(.02, .05):.3f}" fill="#b8a27c"/>' for _ in range(20))); add("f_road", 4, 4, r(0, 0, 4, 4, "#8b8d90")); add("f_velvet", .5, .5, r(0, 0, .5, .5, "#4a4f63") + r(0, 0, .5, .02, "#565c73"))
    add("f_hidden", .34, .34, r(0, 0, .34, .34, "#f7dcd8") + r(0, 0, .10, .34, "#eeb9b2"), "rotate(45)"); add("f_poche", .22, .22, r(0, 0, .22, .22, "#7d828a") + r(0, 0, .05, .22, "#5b6068"), "rotate(45)"); add("f_roof", .5, .5, r(0, 0, .5, .5, "#e6e2d9") + r(0, 0, .5, .016, "#cfc9bc")); add("f_void", 1, 1, r(0, 0, 1, 1, "#eceff0")); add("f_glassroof", 1.2, 1.2, r(0, 0, 1.2, 1.2, "#dcebf0") + r(0, 0, 1.2, .05, "#a9c3cd") + r(0, 0, .05, 1.2, "#a9c3cd")); add("f_earth", 1.6, 1.6, r(0, 0, 1.6, 1.6, "#e9e1cf") + "".join(f'<path d="M{k.uniform(0, 1.6):.2f} {k.uniform(0, 1.6):.2f} l{k.uniform(-.12, .12):.2f} {k.uniform(-.12, .12):.2f}" stroke="#cfc3a9" stroke-width=".02"/>' for _ in range(22)))
    w = "".join(f'<path d="M{x:.2f} {y:.2f} q.18 {s:.2f} .36 0 t.36 0" stroke="#ffffff" stroke-width=".022" fill="none" opacity=".55"/>' for x, y, s in [(k.uniform(-.2, 1.6), k.uniform(0, 1.8), k.choice((-.08, .08))) for _ in range(13)]); add("water", 1.8, 1.8, r(0, 0, 1.8, 1.8, "#8fcbe2") + w); return "".join(p)


FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "eb-garamond-latin-%d-normal.woff2")  # EB Garamond, SIL OFL
# widths of Inter Bold in hundredths of the size, from the space on
ADV = dict(zip([chr(i) for i in range(32, 127)] + list("×²·↓↑"), [24, 34, 55, 65, 65, 102, 67, 34, 38, 38, 56, 68, 33, 47, 33, 39, 67, 43, 63, 65, 68, 64, 65, 58, 65, 65, 33, 34, 68, 68, 68, 56, 102, 75, 66, 74, 72, 61, 59, 75, 75, 28, 58, 72, 57, 93, 76, 77, 65, 78, 66, 65, 67, 73, 75, 104, 74, 73, 66, 38, 39, 38, 49, 48, 37, 58, 63, 59, 63, 60, 40, 63, 62, 27, 27, 58, 27, 91, 62, 61, 63, 63, 41, 56, 37, 62, 60, 85, 58, 60, 57, 47, 37, 47, 68, 68, 46, 33, 91, 91]))
def wide(t, size=1): return sum(ADV.get(c, 62) for c in t) * size / 100
MID = .364  # from the middle of a capital letter down to the line it stands on
def fontface():
    o = ""
    for w in (500, 600, 700):
        if os.path.exists(FONT % w): o += f'@font-face{{font-family:Garamond2;font-weight:{w};src:url(data:font/woff2;base64,{base64.b64encode(open(FONT % w, "rb").read()).decode()}) format("woff2")}}'
    return o


def ring(p): return "M" + "L".join(f"{S.f_(x)} {S.f_(y)}" for x, y in list(p.coords)[:-1]) + "Z"
def shape(g):
    if g.is_empty: return ""
    gs = g.geoms if hasattr(g, "geoms") else [g]; return "".join(ring(q.exterior) + "".join(ring(i) for i in q.interiors) for q in gs if isinstance(q, Polygon))
def geom(q):
    """[x0,y0,x1,y1] | list of boxes | ("o",x,y,r) | list of points | shapely"""
    if hasattr(q, "geom_type"): return q
    if q[0] == "o": return Point(q[1], q[2]).buffer(q[3], 48)
    if isinstance(q[0], (int, float)): return box(*q)
    if len(q[0]) == 4: return unary_union([box(*b) for b in q])
    return Polygon(q)


def matrix(tf):
    a, b, c, d, e, f = 1, 0, 0, 1, 0, 0
    for n, v in re.findall(r"(translate|rotate|scale)\(([^)]*)\)", tf):
        v = [float(q) for q in v.replace(",", " ").split()]
        if n == "translate": m = (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0)
        elif n == "scale": m = (v[0], 0, 0, v[1] if len(v) > 1 else v[0], 0, 0)
        else: q = math.radians(v[0]); m = (math.cos(q), math.sin(q), -math.sin(q), math.cos(q), 0, 0)
        a, b, c, d, e, f = a * m[0] + c * m[1], b * m[0] + d * m[1], a * m[2] + c * m[3], b * m[2] + d * m[3], a * m[4] + c * m[5] + e, b * m[4] + d * m[5] + f
    return a, b, c, d, e, f
def body(sh, tf):
    """outline of one part of a sign as a shapely shape in house metres"""
    from shapely.affinity import affine_transform; g = {k: float(v) for k, v in re.findall(r' (x|y|width|height|cx|cy|r|rx|ry)="([-0-9.]+)"', sh)}
    if sh.startswith("<rect"): q = box(g["x"], g["y"], g["x"] + g["width"], g["y"] + g["height"])
    elif sh.startswith("<circle"): q = Point(g["cx"], g["cy"]).buffer(g["r"], 8)
    elif sh.startswith("<ellipse"): q = Point(0, 0).buffer(1, 8); q = affine_transform(q, (g["rx"], 0, 0, g["ry"], g["cx"], g["cy"]))
    elif sh.startswith("<poly"): v = [float(u) for u in re.search(r'points="([^"]*)"', sh)[1].replace(",", " ").split()]; q = Polygon(list(zip(v[::2], v[1::2]))) if sh.startswith("<polygon") and len(v) > 5 else MultiPolygon()
    else: return MultiPolygon()
    a, b, c, d, e, f = matrix(tf); return affine_transform(q, (a, c, b, d, e, f)).buffer(0)


class Sheet:
    def __init__(s, x0, y0, x1, y1, K=75, paper=PAPER): s.x0, s.y0, s.x1, s.y1, s.K = x0, y0, x1, y1, K; s.bodies = []; s.L = {n: [] for n in ("ground", "floor", "low", "shadow", "things", "wallshadow", "walls", "open", "over", "text")}; s.paper = paper
    X = lambda s, x: (x - s.x0) * s.K
    Y = lambda s, y: (s.y1 - y) * s.K
    def add(s, layer, t): s.L[layer].append(t)
    def area(s, g, fill, layer="floor", stroke="none", sw=0, op=1): s.add(layer, f'<path d="{shape(geom(g))}" fill="{fill}" fill-rule="evenodd" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' + (f' opacity="{op}"' if op < 1 else "") + "/>")
    def put(s, sym, x=0, y=0, rot=0, sx=1, sy=1, layer="things", shadow=True):
        q = S.at(sym, x, y, rot, sx, sy); layer == "things" and s.bodies.append(((round(x, 2), round(y, 2)), unary_union([body(sh, tf) for sh, f, st, w, c, op, tf in q if c])))
        if shadow: s.L["shadow" if layer == "things" else layer] += [f'<g transform="translate({ox} {-ox}) {tf}">{sh} fill="#1c1710" opacity="{o}"/></g>' for sh, f, st, w, c, op, tf in q if c for ox, o in ((.035, .13), (.085, .09))]
        s.L[layer] += [f'{sh} transform="{tf}" fill="{f}" stroke="{st}" stroke-width="{w}"' + (f' opacity="{op}"' if op < 1 else "") + "/>" if 'transform="rotate' not in sh else f'<g transform="{tf}">{sh} fill="{f}" stroke="{st}" stroke-width="{w}"' + (f' opacity="{op}"' if op < 1 else "") + "/></g>" for sh, f, st, w, c, op, tf in q]
    def text(s, x, y, t, size=.5, w=600, c=INK, a="middle", rot=0, halo=True, font="Inter", ls=0, layer="text", it=False):
        px = size * s.K; X, Y = s.X(x), s.Y(y); s.add(layer, f'<text x="{X:.1f}" y="{Y + px * MID:.1f}" font-size="{px:.1f}" font-weight="{w}" fill="{c}" text-anchor="{a}" font-family="{font}, Inter, sans-serif"' + (' font-style="italic"' if it else "") + (f' transform="rotate({-rot} {X:.1f} {Y:.1f})"' if rot else "") + (f' letter-spacing="{ls * s.K:.2f}"' if ls else "") + (f' stroke="{s.paper}" stroke-width="{px * .22:.1f}" paint-order="stroke" stroke-linejoin="round"' if halo else "") + f">{esc(t)}</text>")
    def raw(s, t, layer="text"): s.add(layer, t)
    def label(s, x, y, code, name, sub="", size=.42, state="new", rot=0, plate=True):
        """number, name (| = new line) and size of a room on a small light plate"""
        ln = name.split("|"); K = s.K; f = size * K; f2 = f * .70; lh = f * 1.12; r = f * .74; wt = max([wide(q, f) for q in ln] + [wide(sub, f2)]); H = lh * len(ln) + (f2 * 1.25 if sub else 0); W = wt + f * .9; X, Y = s.X(x), s.Y(y); c = dict(new=GOLD, built=GREEN, hidden=RED, out="#4f6b47")[state]; o = f'<g transform="translate({X:.1f} {Y:.1f})' + (f' rotate({-rot})' if rot else "") + '">'; top = -H / 2
        if plate: o += f'<rect x="{-W / 2:.1f}" y="{top - f * .22:.1f}" width="{W:.1f}" height="{H + f * .44:.1f}" rx="{f * .28:.1f}" fill="#fffdf8" opacity=".88"/><rect x="{-W / 2:.1f}" y="{top - f * .22:.1f}" width="{W:.1f}" height="{H + f * .44:.1f}" rx="{f * .28:.1f}" fill="none" stroke="{c}" stroke-width="{f * .045:.1f}" opacity=".75"/>'
        for i, q in enumerate(ln): o += f'<text x="0" y="{top + lh * (i + .5) + f * MID:.1f}" font-size="{f:.1f}" font-weight="700" fill="{INK}" text-anchor="middle" font-family="Inter, sans-serif">{esc(q)}</text>'
        if sub: o += f'<text x="0" y="{top + lh * len(ln) + f2 * (.62 + MID):.1f}" font-size="{f2:.1f}" font-weight="500" fill="#5b5f66" text-anchor="middle" font-family="Inter, sans-serif">{esc(sub)}</text>'
        if code: o += s.tag(0, top - f * .22 - r * .55, code, r, c)
        s.add("text", o + "</g>")
    def tag(s, X, Y, code, r, c): return f'<rect x="{X - r * (.62 + .30 * len(code)):.1f}" y="{Y - r * .72:.1f}" width="{r * (1.24 + .60 * len(code)):.1f}" height="{r * 1.44:.1f}" rx="{r * .72:.1f}" fill="{c}" stroke="#fffdf8" stroke-width="{r * .13:.1f}"/><text x="{X:.1f}" y="{Y + r * 1.02 * MID:.1f}" font-size="{r * 1.02:.1f}" font-weight="700" fill="#fff" text-anchor="middle" font-family="Inter, sans-serif">{code}</text>'
    # ---- walls and openings
    def walls(s, rooms, cut=(), t=.45, mass=(), minus=(), fill=INK, shadow=True):
        u = unary_union([geom(q) for q in rooms]); f = u.buffer(t, join_style=2); f = unary_union([f] + [geom(q) for q in mass]).difference(unary_union([geom(q) for q in minus]) if minus else Point(1e4, 1e4)); w = f.difference(u).difference(unary_union([geom(q) for q in cut]) if cut else Point(1e4, 1e4)); s.solid(w, fill, shadow); return w, f
    def solid(s, w, fill=INK, shadow=True):
        d = shape(w); shadow and s.L["wallshadow"].extend(f'<path d="{d}" transform="translate({o} {-o})" fill="#1c1710" fill-rule="evenodd" opacity="{a}"/>' for o, a in ((.05, .16), (.12, .10), (.20, .07))); s.add("walls", f'<path d="{d}" fill="{fill}" fill-rule="evenodd" stroke="{fill}" stroke-width=".01"/>')
    def door(s, d, floor="#eadfca"):
        """d = dict(v | h=(a, b) faces of the wall, c = middle, w = width, k = kind, hinge = lo|hi, swing = lo|hi)"""
        v = "v" in d; a, b = d["v"] if v else d["h"]; c, w, k = d["c"], d["w"], d.get("k", "single"); M = (lambda n, t: (n, t)) if v else (lambda n, t: (t, n)); ln = lambda *q, st=INK, sw=.02, dash="": s.add("open", '<polyline points="' + " ".join(f"{S.f_(x)},{S.f_(y)}" for x, y in q) + f'" fill="none" stroke="{st}" stroke-width="{sw}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>"); bx = lambda n0, t0, n1, t1, f, st="none", sw=0: s.add("open", (lambda p, q: f'<rect x="{S.f_(min(p[0], q[0]))}" y="{S.f_(min(p[1], q[1]))}" width="{S.f_(abs(p[0] - q[0]))}" height="{S.f_(abs(p[1] - q[1]))}" fill="{f}" stroke="{st}" stroke-width="{sw}"/>')(M(n0, t0), M(n1, t1)))
        t0, t1 = c - w / 2, c + w / 2; hid = k == "hidden"; col = RED if hid else INK; bx(a - .004, t0, b + .004, t1, "#f4c9c3" if hid else d.get("f", floor))
        if k not in ("hidden", "garage"): [bx(a, t, b, t + g, "#8a6a45") for t, g in ((t0, .05), (t1 - .05, .05))]
        n = a if d.get("swing", "hi") == "lo" else b; sg = -1 if d.get("swing", "hi") == "lo" else 1
        def leaf(h, L, dr):
            tip = (n + sg * L, h); p = [M(n + sg * L * math.sin(q), h + dr * L * math.cos(q)) for q in [i * math.pi / 36 for i in range(19)]]; s.add("open", '<path d="M' + "L".join(f"{S.f_(x)} {S.f_(y)}" for x, y in [M(n, h)] + p) + f'Z" fill="{col}" opacity=".07"/>'); ln(*p, st=col, sw=.018, dash=".09 .06" if hid else ""); th = .05; bx(n, h, n + sg * L, h + dr * th, "#f4c9c3" if hid else "#b98b5c", col, .016)
        if k in ("single", "hidden"): leaf(*((t0 + .03, w - .06, 1) if d.get("hinge", "lo") == "lo" else (t1 - .03, w - .06, -1)))
        elif k == "double": leaf(t0 + .03, w / 2 - .03, 1); leaf(t1 - .03, w / 2 - .03, -1)
        elif k == "shut": m = (a + b) / 2; bx(m - .03, t0, m + .03, t1, "#b98b5c", col, .016)
        elif k == "open": ln(M(a, t0), M(a, t1), sw=.014, dash=".10 .08"); ln(M(b, t0), M(b, t1), sw=.014, dash=".10 .08")
        elif k == "slide":
            m = (a + b) / 2; n_ = max(2, round(w / 1.4)); g = w / n_
            for i in range(n_): o = .035 * (1 if i % 2 else -1); bx(m + o - .022, t0 + g * i - (.05 if i else 0), m + o + .022, t0 + g * (i + 1) + (.05 if i < n_ - 1 else 0), "#bfe0ea", BLUE, .012)
        elif k == "garage": m = (a + b) / 2; bx(m - .05, t0, m + .05, t1, "#aeb4ba", INK, .014); ln(M(b + sg * 0 + .35, t0), M(b + .35, t1), sw=.014, dash=".16 .10")
        elif k == "gate": [bx((a + b) / 2 - .02, t0 + w * (i + .5) / 9 - .02, (a + b) / 2 + .02, t0 + w * (i + .5) / 9 + .02, INK) for i in range(9)]; ln(M((a + b) / 2, t0), M((a + b) / 2, t1), sw=.012)
    def window(s, d):
        v = "v" in d; a, b = d["v"] if v else d["h"]; c, w = d["c"], d["w"]; M = (lambda n, t: (n, t)) if v else (lambda n, t: (t, n)); R = lambda n0, t0, n1, t1, f, st, sw: (lambda p, q: s.add("open", f'<rect x="{S.f_(min(p[0], q[0]))}" y="{S.f_(min(p[1], q[1]))}" width="{S.f_(abs(p[0] - q[0]))}" height="{S.f_(abs(p[1] - q[1]))}" fill="{f}" stroke="{st}" stroke-width="{sw}"/>'))(M(n0, t0), M(n1, t1)); t0, t1 = c - w / 2, c + w / 2; R(a, t0, b, t1, "#fbfdfd", INK, .022); m = (a + b) / 2; R(m - .045, t0, m + .045, t1, "#bfe0ea", BLUE, .016); n = max(1, round(w / .75))
        for i in range(1, n): R(m - .045, t0 + w * i / n - .012, m + .045, t0 + w * i / n + .012, BLUE, "none", 0)
    # ---- measures
    def dim(s, x0, y0, x1, y1, t=None, off=0, size=.40, c="#4a4f57"):
        L = math.hypot(x1 - x0, y1 - y0); u = ((x1 - x0) / L, (y1 - y0) / L); n = (-u[1], u[0]); a, b = (x0 + n[0] * off, y0 + n[1] * off), (x1 + n[0] * off, y1 + n[1] * off); k = .16; P = lambda q: f"{s.X(q[0]):.1f},{s.Y(q[1]):.1f}"; o = f'<g stroke="{c}" stroke-width="{.022 * s.K:.2f}" fill="none"><polyline points="{P(a)} {P(b)}"/>'
        for q in (a, b): d = ((u[0] + n[0]) * k, (u[1] + n[1]) * k); o += f'<polyline points="{P((q[0] - d[0], q[1] - d[1]))} {P((q[0] + d[0], q[1] + d[1]))}" stroke-width="{.045 * s.K:.2f}"/><polyline points="{P((q[0] - n[0] * .28, q[1] - n[1] * .28))} {P((q[0] + n[0] * .28, q[1] + n[1] * .28))}"/>'
        s.add("text", o + "</g>"); m = ((a[0] + b[0]) / 2 + n[0] * size * .72, (a[1] + b[1]) / 2 + n[1] * size * .72); s.text(m[0], m[1], t or f"{L:.1f}", size, 600, c, rot=90 if abs(u[1]) > .7 else 0)
    def north(s, x, y, r=.95):
        X, Y, R = s.X(x), s.Y(y), r * s.K; s.add("text", f'<g transform="translate({X:.1f} {Y:.1f})"><circle r="{R:.1f}" fill="#fffdf8" stroke="{INK}" stroke-width="{R * .05:.1f}"/><path d="M0 {-R * .82:.1f}L{R * .30:.1f} {R * .52:.1f}L0 {R * .26:.1f}L{-R * .30:.1f} {R * .52:.1f}Z" fill="{INK}"/><path d="M0 {-R * .82:.1f}L0 {R * .26:.1f}L{-R * .30:.1f} {R * .52:.1f}Z" fill="#b9b4a8"/></g>'); s.text(x, y + r * 1.42, "N", r * .55, 700)
    def scale(s, x, y, n=10, step=2, h=.18, size=.42):
        for i in range(0, n, step): s.add("over", f'<rect x="{x + i}" y="{y}" width="{step}" height="{h}" fill="{INK if (i // step) % 2 == 0 else "#fffdf8"}" stroke="{INK}" stroke-width=".025"/>')
        for i in range(0, n + 1, step): s.text(x + i, y - .38, f"{i}" + (" m" if i == n else ""), size, 600)
    def svg(s, view=None, w=None):
        W, H, K = (s.x1 - s.x0) * s.K, (s.y1 - s.y0) * s.K, s.K; g = f'<g transform="matrix({K} 0 0 {-K} {-s.x0 * K:.3f} {s.y1 * K:.3f})">'; vb = f"0 0 {W:.1f} {H:.1f}" if view is None else f"{s.X(view[0]):.1f} {s.Y(view[3]):.1f} {(view[2] - view[0]) * K:.1f} {(view[3] - view[1]) * K:.1f}"; ww, hh = (W, H) if view is None else ((view[2] - view[0]) * K, (view[3] - view[1]) * K)
        o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{ww:.0f}" height="{hh:.0f}" viewBox="{vb}"><defs><style>{fontface()}</style>{patterns()}</defs><rect width="{W:.1f}" height="{H:.1f}" fill="{s.paper}"/>', g]
        for n in ("ground", "floor", "low", "shadow", "things", "wallshadow", "walls", "open", "over"): o += [f'<g id="{n}">'] + s.L[n] + ["</g>"]
        return "\n".join(o + ["</g>", '<g id="text">'] + s.L["text"] + ["</g></svg>"])


STATE = dict(b=GREEN, n=GOLD, h=RED, o="#4f6b47")
def txt(x, y, s, size, w=500, c=INK, a="start", font="Inter, sans-serif", it=False): return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{w}" fill="{c}" text-anchor="{a}" font-family="{font}"' + (' font-style="italic"' if it else "") + f'>{esc(s)}</text>'
def chip(x, y, code, r, c): w = r * (1.5 + .62 * len(code)); return f'<rect x="{x:.1f}" y="{y - r:.1f}" width="{w:.1f}" height="{2 * r:.1f}" rx="{r:.1f}" fill="{c}"/><text x="{x + w / 2:.1f}" y="{y + r * 1.28 * MID:.1f}" font-size="{r * 1.28:.1f}" font-weight="700" fill="#fff" text-anchor="middle" font-family="Inter, sans-serif">{code}</text>', w


def named(x, y, n, s, a, b): return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{a}" font-weight="640" fill="{INK}" font-family="Inter, sans-serif">{esc(n)}<tspan dx="{b * .7:.1f}" font-size="{b}" font-weight="500" fill="#7a7f86">{esc(s)}</tspan></text>'


def marks(x, y, k, kinds="bnhwdg", codes=("G1", "G7", "R1"), new="naya kamra"):
    """what the colours and lines mean, in one row"""
    o = ""; T = lambda s: txt(x, y + 11 * k, s, 31 * k, 550, "#3c4047"); wd = lambda s: wide(s, 30.6 * k) + 44 * k
    for q in kinds:
        if q in "bnh": c, w = chip(x, y, codes["bnh".index(q)], 21 * k, STATE[q]); o += c; x += w + 14 * k; s = dict(b="3D mein ban chuka", n=new, h="raaz (chhupa raasta)")[q]
        elif q == "w": o += f'<rect x="{x}" y="{y - 13 * k}" width="{70 * k}" height="{26 * k}" fill="#fff" stroke="{INK}" stroke-width="{2 * k}"/><rect x="{x}" y="{y - 4 * k}" width="{70 * k}" height="{8 * k}" fill="#bfe0ea" stroke="{BLUE}" stroke-width="{1.6 * k}"/>'; x += 84 * k; s = "khidki"
        elif q == "d": o += f'<path d="M{x + 2} {y + 18 * k}V{y - 26 * k}A{44 * k} {44 * k} 0 0 1 {x + 46 * k} {y + 18 * k}" fill="#00000010" stroke="{INK}" stroke-width="{2 * k}"/><path d="M{x + 2} {y + 18 * k}V{y - 26 * k}" stroke="#8a5f3f" stroke-width="{6 * k}"/>'; x += 60 * k; s = "darwaza"
        else: o += f'<rect x="{x}" y="{y - 5 * k}" width="{70 * k}" height="{10 * k}" fill="#a9d3e0" stroke="#5b9db3" stroke-width="{2 * k}"/>'; x += 84 * k; s = "kaanch ki deewar"
        o += T(s); x += wd(s)
    return o


def rule(x, y, k, m, K, n=10, step=2):
    """scale bar: k px per metre"""
    return "".join(f'<rect x="{x + i * k:.1f}" y="{y:.1f}" width="{step * k:.1f}" height="13" fill="{INK if (i // step) % 2 == 0 else "#fffdf8"}" stroke="{INK}" stroke-width="2"/>' for i in range(0, n, step)) + "".join(txt(x + i * k, y - 12, f"{i}" + (" m" if i == n else ""), m, 600, INK, "middle") for i in range(0, n + 1, step))


def page(P, view, title, sub, W=1800, finder=None, key=None, cols=5, right=(), kinds="bnhwd", k=1.0, step=2, bar=10, codes=("G1", "G7", "R1"), new="naya kamra"):
    """one sheet: heading, the drawing (or one part of it), numbers with names, meaning of the colours"""
    q = W / (view[2] - view[0]); H = (view[3] - view[1]) * q; m = 44; top = int(246 * k); vb = f"{P.X(view[0]):.1f} {P.Y(view[3]):.1f} {(view[2] - view[0]) * P.K:.1f} {(view[3] - view[1]) * P.K:.1f}"; inner = P.svg(); body_ = inner[inner.index("<rect width="):inner.rindex("</svg>")]; lh = 58 * k; rows = -(-len(key) // cols) if key else 0; bot = int(118 * k + (rows * lh + 46 * k if key else 0)); TW, TH = W + 2 * m, H + top + bot
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{TW:.0f}" height="{TH:.0f}" viewBox="0 0 {TW:.0f} {TH:.0f}"><defs><style>{fontface()}</style>{patterns()}</defs><rect width="{TW:.0f}" height="{TH:.0f}" fill="{P.paper}"/>', txt(m, 112 * k, title, 92 * k, 600, INK, font="Garamond2, serif"), txt(m + 3, 178 * k, sub, 35 * k, 500, "#5b5f66")]
    if finder is not None:
        x0, y0, x1, y1 = finder.bounds; z = min(330 / (x1 - x0), 168 / (y1 - y0)) * k; ox, oy = TW - m - (x1 - x0) * z, 36 * k; o.append(f'<g transform="matrix({z:.3f} 0 0 {-z:.3f} {ox - x0 * z:.2f} {oy + y1 * z:.2f})"><path d="{shape(finder)}" fill="#cfc8b9"/><rect x="{max(view[0], x0 - 1)}" y="{max(view[1], y0 - 1)}" width="{min(view[2], x1 + 1) - max(view[0], x0 - 1)}" height="{min(view[3], y1 + 1) - max(view[1], y0 - 1)}" fill="{GOLD}" fill-opacity=".28" stroke="{GOLD}" stroke-width=".8"/></g>')
    for i, t in enumerate(right): o.append(txt(TW - m, (96 + i * 50) * k, t, (42 if i == 0 else 34) * k, 650 if i == 0 else 500, INK if i == 0 else "#5b5f66", "end"))
    o.append(f'<svg x="{m}" y="{top}" width="{W}" height="{H:.0f}" viewBox="{vb}" preserveAspectRatio="none">{body_}</svg><rect x="{m}" y="{top}" width="{W}" height="{H:.0f}" fill="none" stroke="{INK}" stroke-width="{4 * k:.1f}"/>')
    y = top + H + 58 * k
    if key:
        cw = W / cols
        for i, (c, n, s, st) in enumerate(key): cx, cy = m + (i // rows) * cw, y + (i % rows) * lh; g, w = chip(cx, cy, c, 20 * k, STATE[st]); o += [g, named(cx + 86 * k, cy + 11 * k, n, s, 31 * k, 25 * k)]
        y += rows * lh + 34 * k; o.append(f'<path d="M{m} {y - 40 * k:.0f}H{TW - m}" stroke="{INK}" stroke-width="2" opacity=".35"/>')
    o += [marks(m, y, k, kinds, codes, new), rule(TW - m - bar * q - 50 * k, y + 2, q, 28 * k, 1, bar, step)]; return "\n".join(o) + "</svg>"


def wrap(t, size, W):
    ln = [""]
    for w in t.split(" "): q = (ln[-1] + " " + w).strip(); ln = ln[:-1] + [q] if wide(q, size * .98) <= W or not ln[-1] else ln + [w]
    return ln


def listing(title, sub, parts, W=1080):
    """rooms as a list, made for a phone: number, name, size, what is there, what the night does with it"""
    m = 44; x = m + 112; y = 218; o = [txt(m, 104, title, 74, 600, INK, font="Garamond2, serif"), txt(m + 2, 158, sub, 29, 500, "#5b5f66")]
    for head, rows in parts:
        if head: o += [txt(m, y + 32, head, 50, 600, INK, font="Garamond2, serif"), f'<path d="M{m} {y + 54}H{W - m}" stroke="{INK}" stroke-width="2.5" opacity=".5"/>']; y += 90
        for c, n, s, st, a, b in rows:
            g, w = chip(m, y + 22, c, 23, STATE[st]); o.append(g); far = wide(n, 37) + 24 + wide(s, 28) > W - m - x; o.append(named(x, y + 34, n, "" if far else s, 37, 28)); y += 80
            if far: o.append(txt(x, y - 4, s, 28, 500, "#7a7f86")); y += 38
            for q in wrap(a, 32, W - m - x): o.append(txt(x, y, q, 32, 450, "#3c4047")); y += 42
            for i, q in enumerate(wrap(b, 32, W - m - x - 30) if b else []): o += ([f'<path d="M{x} {y - 11}h18" stroke="{RED}" stroke-width="5"/>'] if i == 0 else []) + [txt(x + 30, y, q, 32, 500, "#8c2028")]; y += 42
            y += 4
        y += 22
    H = y + 6; return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H:.0f}" viewBox="0 0 {W} {H:.0f}"><defs><style>{fontface()}</style></defs><rect width="{W}" height="{H:.0f}" fill="{PAPER}"/>' + "\n".join(o) + "</svg>"
