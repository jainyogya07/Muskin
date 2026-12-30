"""Signs for the floor plans: furniture and fittings seen from above, in metres.
Every function returns a list of parts. Local frame: x right, y up, the front of a thing looks to -y, its back stands at +y; origin = middle of its footprint.
A part = (shape without paint, fill, stroke, stroke width, casts a shadow, opacity, transform)."""
import math, random

INK = "#3b332b"; WOOD = "#b98b5c"; DARK = "#6f4a31"; WAL = "#8a5f3f"; CREAM = "#efe6d6"; RED = "#8e2b36"; NAVY = "#3b5068"; GREEN = "#3f6b5a"; GREY = "#a4a9ae"; STEEL = "#cfd4d8"; WHITE = "#fbfaf7"; MARB = "#f1eee8"; GOLD = "#c79f45"; BLACK = "#2b2d31"; GLASS = "#cfe6ee"; LEAF = "#6f9a5d"; WATER = "#86c3dc"; TAN = "#d9c3a0"; GLOW = "#ffd98a"; FIRE = "#ff9a3d"
f_ = lambda q: f"{q:.3f}".rstrip("0").rstrip(".") if abs(q) > 5e-4 else "0"


def part(shape, f="none", s=INK, w=.014, sh=False, op=1, tf=""): return (shape, f, s, w, sh, op, tf)
def rect(x, y, w, h, f="none", r=0, s=INK, sw=.014, sh=False, op=1): return part(f'<rect x="{f_(x - w / 2)}" y="{f_(y - h / 2)}" width="{f_(w)}" height="{f_(h)}"' + (f' rx="{f_(r)}"' if r else ""), f, s, sw, sh, op)
def circ(x, y, r, f="none", s=INK, sw=.014, sh=False, op=1): return part(f'<circle cx="{f_(x)}" cy="{f_(y)}" r="{f_(r)}"', f, s, sw, sh, op)
def ell(x, y, a, b, f="none", s=INK, sw=.014, sh=False, op=1, rot=0): return part(f'<ellipse cx="{f_(x)}" cy="{f_(y)}" rx="{f_(a)}" ry="{f_(b)}"' + (f' transform="rotate({f_(rot)} {f_(x)} {f_(y)})"' if rot else ""), f, s, sw, sh, op)
def poly(p, f="none", s=INK, sw=.014, sh=False, op=1): return part('<polygon points="' + " ".join(f"{f_(a)},{f_(b)}" for a, b in p) + '"', f, s, sw, sh, op)
def line(*p, s=INK, sw=.014, op=1, dash=None):
    q = [(p[i], p[i + 1]) for i in range(0, len(p), 2)]; return part('<polyline points="' + " ".join(f"{f_(a)},{f_(b)}" for a, b in q) + '" stroke-linecap="round" stroke-linejoin="round"' + (f' stroke-dasharray="{dash}"' if dash else ""), "none", s, sw, False, op)
def path(d, f="none", s=INK, sw=.014, sh=False, op=1): return part(f'<path d="{d}" stroke-linejoin="round" stroke-linecap="round"', f, s, sw, sh, op)
def arc(x, y, r, a0, a1, s=INK, sw=.014, op=1, dash=None):
    p = [(x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))) for a in [a0 + (a1 - a0) * i / 24 for i in range(25)]]; return line(*[q for z in p for q in z], s=s, sw=sw, op=op, dash=dash)


def at(sym, x=0, y=0, rot=0, sx=1, sy=1):
    """a sign moved, turned (degrees, counter clockwise) and scaled"""
    t = f"translate({f_(x)} {f_(y)})" + (f" rotate({f_(rot)})" if rot else "") + (f" scale({f_(sx)} {f_(sy)})" if (sx, sy) != (1, 1) else ""); return [(a, b, c, d, e, g, (t + " " + h).strip()) for a, b, c, d, e, g, h in sym]


def shade(c, k):
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5)); q = (lambda v: int(v + (255 - v) * k)) if k > 0 else (lambda v: int(v * (1 + k))); return "#%02x%02x%02x" % (q(r), q(g), q(b))


# ---- seats
def chair(f=CREAM, w=.46): return [rect(0, 0, w, w * .95, f, .07, sh=True), rect(0, w * .43, w * .94, .07, shade(f, -.28), .03)]
def office(f=BLACK): return [circ(0, 0, .30, shade(f, .25), sh=True), rect(0, -.02, .46, .44, f, .14), path("M-.24 .16 Q0 .34 .24 .16", s=shade(f, -.2), sw=.07)]
def armchair(f=RED, w=.84):
    a = .15; return [rect(0, 0, w, w, shade(f, -.12), .17, sh=True), rect(0, w / 2 - .11, w - .10, .19, f, .09), rect(-w / 2 + a / 2 + .01, -.04, a, w - .14, f, .07), rect(w / 2 - a / 2 - .01, -.04, a, w - .14, f, .07), rect(0, -.06, w - 2 * a - .03, w - .28, shade(f, .16), .09)]
def sofa(w=2.2, d=.95, n=3, f=CREAM, pil=("#b5533c", "#3b5068")):
    a = .19; q = [rect(0, 0, w, d, shade(f, -.10), .14, sh=True), rect(0, d / 2 - .13, w - .06, .23, f, .09), rect(-w / 2 + a / 2 + .01, -.03, a, d - .10, f, .08), rect(w / 2 - a / 2 - .01, -.03, a, d - .10, f, .08)]; k = (w - 2 * a - .04) / n
    for i in range(n): q.append(rect(-w / 2 + a + .02 + k * (i + .5), -.10, k - .02, d - .30, shade(f, .25), .07))
    for s, c in zip((-1, 1), pil): q += at([rect(0, 0, .36, .16, c, .06)], s * (w / 2 - a - .22), d / 2 - .28, s * 14)
    return q
def lsofa(w=3.0, l=2.2, d=.98, f="#8f979d", pil=("#c79f45", "#efe6d6")):
    """back along +y, the long part reaches to -y on the right"""
    y1 = l / 2; x0, x1 = -w / 2, w / 2; q = [poly([(x0, y1), (x1, y1), (x1, y1 - l), (x1 - d, y1 - l), (x1 - d, y1 - d), (x0, y1 - d)], shade(f, -.10), sh=True), rect(0, y1 - .12, w - .04, .22, f, .08), rect(x1 - .12, y1 - l / 2, .22, l - .04, f, .08), rect(x0 + .10, y1 - d / 2, .18, d - .06, f, .07)]; k = (w - d - .22) / 2
    for i in range(2): q.append(rect(x0 + .21 + k * (i + .5), y1 - d / 2 - .10, k - .02, d - .28, shade(f, .22), .07))
    q += [rect(x1 - d / 2 - .10, y1 - d / 2 - .10, d - .28, d - .28, shade(f, .22), .07), rect(x1 - d / 2 - .10, y1 - d - (l - d) / 2 + .02, d - .28, l - d - .06, shade(f, .22), .07)]; return q + at([rect(0, 0, .38, .17, pil[0], .06)], x0 + .55, y1 - .30, 10) + at([rect(0, 0, .38, .17, pil[1], .06)], x1 - .32, y1 - .75, 80)
def bench(w=1.2, d=.4, f=WAL): return [rect(0, 0, w, d, f, .04, sh=True), line(-w / 2 + .05, d * .16, w / 2 - .05, d * .16, op=.4), line(-w / 2 + .05, -d * .16, w / 2 - .05, -d * .16, op=.4)]
def stool(r=.19, f=DARK): return [circ(0, 0, r, f, sh=True), circ(0, 0, r * .72, shade(f, .25), sw=.008)]
def pouf(r=.32, f="#b5533c"): return [circ(0, 0, r, f, sh=True)] + [line(0, 0, r * .9 * math.cos(a), r * .9 * math.sin(a), sw=.008, op=.5) for a in [i * math.pi / 4 for i in range(8)]]
def rocker(): return [line(-.24, -.46, -.24, .46, sw=.045, s=DARK), line(.24, -.46, .24, .46, sw=.045, s=DARK), rect(0, -.02, .54, .52, WAL, .06, sh=True), rect(0, .26, .54, .09, DARK, .04), rect(0, -.04, .40, .36, "#c9a27a", .08)]
def throne(): return [rect(0, 0, 1.3, 1.15, DARK, .08, sh=True), rect(0, .42, 1.34, .24, GOLD, .06), rect(-.55, -.05, .20, .85, GOLD, .06), rect(.55, -.05, .20, .85, GOLD, .06), rect(0, -.10, .82, .74, RED, .09), circ(-.62, .48, .10, GOLD), circ(.62, .48, .10, GOLD)]


# ---- tables
def grain(w, d, f, n=3): return [line(-w / 2 + .06, -d / 2 + d * (i + 1) / (n + 1), w / 2 - .06, -d / 2 + d * (i + 1) / (n + 1), s=shade(f, -.25), sw=.007, op=.55) for i in range(n)]
def table(w=1.2, d=.7, f=WOOD, r=.03): return [rect(0, 0, w, d, f, r, sh=True)] + grain(w, d, f)
def rtable(r=.45, f=WOOD, top=None): return [circ(0, 0, r, f, sh=True), circ(0, 0, r * .86, "none", s=shade(f, -.3), sw=.008, op=.6)] + (top or [])
def oval(a=.95, b=.55, f=BLACK): return [ell(0, 0, a, b, f, sh=True), ell(0, 0, a * .9, b * .86, "none", s=shade(f, .4), sw=.010, op=.6), ell(-a * .3, b * .3, a * .28, b * .12, "#ffffff", s="none", op=.12, rot=20)]
def flowers(r=.16, c=("#c9485b", "#f1d6d9", "#e7a33e"), seed=1):
    k = random.Random(seed); return [circ(0, 0, r * .55, "#dfe7ea")] + [circ(r * .62 * math.cos(a), r * .62 * math.sin(a), r * .36, k.choice(c), s="#6d3a3a", sw=.006) for a in [i * 1.047 for i in range(6)]] + [circ(0, 0, r * .34, k.choice(c), s="#6d3a3a", sw=.006)]
def plateset(): return [circ(0, 0, .135, WHITE, sw=.009), circ(0, 0, .085, "none", sw=.006, op=.6), line(-.19, -.07, -.19, .09, sw=.010, s="#8d8d8d"), line(.19, -.07, .19, .09, sw=.010, s="#8d8d8d"), circ(.17, .16, .030, GLASS, sw=.006)]
def dining(l=3.5, w=1.16, n=3, heads=2, f=WAL, seat=RED, cloth=None):
    """long side along y"""
    q = []; ys = [l * (i + .5) / n - l / 2 for i in range(n)]
    for y in ys: q += at(chair(seat), -w / 2 - .20, y, 90) + at(chair(seat), w / 2 + .20, y, -90)
    if heads > 0: q += at(chair(seat), 0, l / 2 + .20, 0)
    if heads > 1: q += at(chair(seat), 0, -l / 2 - .20, 180)
    q += [rect(0, 0, w, l, cloth or f, .06, sh=True)] + ([] if cloth else at(grain(l, w, f), rot=90)); [q.extend(at(plateset(), s * (w / 2 - .20), y, -90 * s)) for y in ys for s in (-1, 1)]
    if heads > 0: q += at(plateset(), 0, l / 2 - .20, 180)
    if heads > 1: q += at(plateset(), 0, -l / 2 + .20, 0)
    return q + at(flowers(.17), 0, 0) + [circ(0, y, .035, GLOW, sw=.008) for y in (-.45, .45)]
def rug(w=3, d=2, f="#a8433f", b="#e8d3a9", med=True, fringe=True):
    q = [rect(0, 0, w, d, f, 0, s=shade(f, -.3), sw=.016), rect(0, 0, w - .16, d - .16, "none", 0, s=b, sw=.045), rect(0, 0, w - .42, d - .42, shade(f, -.14), 0, s=b, sw=.016)]
    if med: m = min(w, d); q += [ell(0, 0, m * .27 * (1.35 if w > d else 1), m * .27 * (1 if w > d else 1.35), b, s="none", op=.55), ell(0, 0, m * .19 * (1.35 if w > d else 1), m * .19 * (1 if w > d else 1.35), f, s=b, sw=.016)] + [poly([(sx * (w / 2 - .24), sy * (d / 2 - .24)), (sx * (w / 2 - .24 - m * .18), sy * (d / 2 - .24)), (sx * (w / 2 - .24), sy * (d / 2 - .24 - m * .18))], b, s="none", op=.5) for sx in (-1, 1) for sy in (-1, 1)]
    if fringe:
        n = int((d if w > d else w) / .07); long_ = w > d
        for i in range(n):
            t = -(d if long_ else w) / 2 + .035 + i * .07; q += [line(*((s * w / 2, t, s * (w / 2 + .05), t) if long_ else (t, s * d / 2, t, s * (d / 2 + .05))), s=b, sw=.012) for s in (-1, 1)]
    return q
def runner(w, d, f="#8f2d33", b="#d9b35c"): return [rect(0, 0, w, d, f, 0, s=shade(f, -.3), sw=.014), rect(0, 0, w - .14, d - .14, "none", 0, s=b, sw=.030), rect(0, 0, w - .26, d - .26, "none", 0, s=b, sw=.010, op=.8)]
def plainrug(w, d, f="#d9d3c7"): return [rect(0, 0, w, d, f, .03, s=shade(f, -.2), sw=.012), rect(0, 0, w - .12, d - .12, "none", .02, s=shade(f, -.12), sw=.010)]
def roundrug(r, f="#d9d3c7"): return [circ(0, 0, r, f, s=shade(f, -.2)), circ(0, 0, r * .86, "none", s=shade(f, -.15), sw=.012), circ(0, 0, r * .5, "none", s=shade(f, -.12), sw=.010)]


# ---- beds, cupboards
def bed(w=1.8, l=2.1, f="#e9e2d6", a=RED, wood=DARK):
    q = [rect(0, l / 2 - .04, w + .10, .12, wood, .03, sh=True), rect(0, -.03, w, l - .06, WHITE, .06, sh=True)]; n = 2 if w > 1.2 else 1; k = (w - .16) / n
    for i in range(n): q += [rect(-w / 2 + .08 + k * (i + .5), l / 2 - .36, k - .08, .40, WHITE, .10), rect(-w / 2 + .08 + k * (i + .5), l / 2 - .56, k * .62, .26, a, .08)]
    q += [rect(0, -.03 - .30, w + .04, l - .72, f, .07), line(-w / 2, l / 2 - .74, w / 2, l / 2 - .74, sw=.012), rect(0, l / 2 - .84, w + .04, .20, shade(f, .4), .04), rect(0, -l / 2 + .42, w + .06, .46, a, .03, op=.92)]; return q + [line(-w * .3 + i * w * .2, -l / 2 + .72, -w * .32 + i * w * .21, l / 2 - 1.0, sw=.007, op=.35) for i in range(4)]
def bedside(w=.5, d=.42, f=DARK): return [rect(0, 0, w, d, f, .03, sh=True), circ(0, 0, .13, GLOW, sw=.010), circ(0, 0, .055, "#fff4cf", s="none")]
def wardrobe(w=1.8, d=.6, f=DARK, seed=1, open_=True):
    k = random.Random(seed); q = [rect(0, 0, w, d, f, .02, sh=True)]
    if not open_: return q + [line(-w / 2 + w * i / max(1, round(w / .5)), -d / 2, -w / 2 + w * i / max(1, round(w / .5)), -d / 2 + .07, sw=.014) for i in range(1, max(1, round(w / .5)))] + [rect(0, .02, w - .10, d - .14, "none", s=shade(f, .3), sw=.010)]
    q += [rect(0, 0, w - .06, d - .08, shade(f, .45), 0, sw=.008), line(-w / 2 + .05, 0, w / 2 - .05, 0, s="#7d8186", sw=.022)]; x = -w / 2 + .12
    while x < w / 2 - .08: c = k.choice(["#3b4048", "#6d4a3a", "#8e2b36", "#cfc6b4", "#3b5068", "#5e6b57", "#2b2d31", "#a88f6a"]); q += at([rect(0, 0, .035, d * k.uniform(.62, .78), c, .015, sw=.006)], x, 0, k.uniform(-7, 7)); x += k.uniform(.055, .12)
    return q
def suits(w=2.4, d=.6, seed=3, gap=None):
    """a row of the same dark suits, one hanger empty"""
    q = [rect(0, 0, w, d, "#4a3326", .02, sh=True), rect(0, 0, w - .06, d - .08, "#b59a7c", 0, sw=.008), line(-w / 2 + .05, 0, w / 2 - .05, 0, s="#7d8186", sw=.022)]; n = int((w - .2) / .10); e = gap if gap is not None else n // 2
    for i in range(n): x = -w / 2 + .12 + i * .10; q += [line(x, -.2, x, .2, sw=.010, s="#7d8186")] if i == e else [rect(x, 0, .055, d * .72, "#23262c", .02, sw=.006)]
    return q
def dresser(w=1.1, d=.5, f=DARK, stool_=True): return [rect(0, 0, w, d, f, .03, sh=True), line(-w * .36, d / 2 - .03, w * .36, d / 2 - .03, s="#9fc4d3", sw=.05), circ(-w * .3, 0, .05, GLASS, sw=.008), circ(-w * .16, .05, .035, GOLD, sw=.008), rect(w * .2, 0, .24, .14, shade(f, .3), .02, sw=.008)] + (at(stool(.2, RED), 0, -d / 2 - .22) if stool_ else [])
def sideboard(w=1.6, d=.45, f=WAL, seed=2):
    k = random.Random(seed); return [rect(0, 0, w, d, f, .02, sh=True), rect(0, 0, w - .08, d - .08, "none", s=shade(f, -.25), sw=.008)] + [circ(-w / 2 + w * (i + .7) / 5, k.uniform(-.06, .06), k.uniform(.04, .09), k.choice([WHITE, GLASS, GOLD, "#b5533c"]), sw=.008) for i in range(4)]
def console(w=1.1, d=.38, f=WAL, seed=1): return [rect(0, 0, w, d, f, .02, sh=True)] + at(flowers(.12, seed=seed), -w * .22, 0) + [circ(w * .25, 0, .07, GLOW, sw=.008)]
def trunk(w=.95, d=.5): return [rect(0, 0, w, d, "#7b5334", .03, sh=True)] + [line(x, -d / 2, x, d / 2, sw=.03, s="#4a3020") for x in (-w * .28, w * .28)] + [rect(0, -d / 2 + .05, .10, .07, GOLD, sw=.008)]
def desk(w=1.8, d=.85, f=DARK): return [rect(0, 0, w, d, f, .03, sh=True), rect(0, .02, w * .56, d * .62, "#2f4a3c", .02, s=GOLD, sw=.012), rect(-.08, -.02, .24, .31, WHITE, 0, sw=.007), rect(.10, .02, .22, .29, "#f3ead3", 0, sw=.007), circ(w * .38, .18, .12, GLOW, sw=.010), rect(-w * .37, .12, .22, .18, "#8e2b36", .01, sw=.008), circ(-w * .36, -.20, .04, BLACK, sw=.006)]
def bookcase(w=2.0, d=.34, seed=1, f=DARK):
    k = random.Random(seed); q = [rect(0, 0, w, d, f, 0, sh=True)]; x = -w / 2 + .04; c = ["#7d2e2e", "#31503f", "#2f4560", "#8a6a3b", "#4a3326", "#a98a5b", "#5b2f45", "#cbb893"]
    while x < w / 2 - .06: t = k.uniform(.035, .075); q.append(rect(x + t / 2, -.02 + k.uniform(-.015, .015), t, d - .12, k.choice(c), 0, sw=.005)); x += t + (.05 if k.random() < .06 else .004)
    return q
def globe(r=.26): return [circ(0, 0, r + .05, "none", s=GOLD, sw=.03, sh=False), circ(0, 0, r, "#7fb0c2", sh=True), path(f"M{-r * .5} {r * .3} q{r * .3} {r * .4} {r * .7} {r * .1} q{r * .3} {-r * .3} {-r * .1} {-r * .5} q{-r * .5} {-r * .2} {-r * .6} {r * .4}Z", "#a9b778", sw=.006), line(-r, 0, r, 0, sw=.006, op=.6)]
def piano(): return [path("M-.75 -1.05 H.75 V.05 C.75 .45 .42 .42 .30 .72 C.20 1.0 -.05 1.05 -.32 1.05 C-.62 1.05 -.75 .92 -.75 .70Z", "#1d1f23", sh=True), rect(0, -.93, 1.32, .16, WHITE, 0, sw=.008)] + [line(-.62 + i * .062, -.99, -.62 + i * .062, -.88, sw=.018, s=BLACK) for i in range(21) if i % 7 not in (2, 6)] + [path("M-.62 -.72 H.60 V.02 C.60 .34 .32 .36 .20 .64 C.12 .86 -.06 .92 -.30 .92 C-.52 .92 -.62 .82 -.62 .66Z", "none", s="#6a6f78", sw=.012), path("M-.45 .6 C-.3 .2 .1 .1 .35 -.4", "none", s=GOLD, sw=.02), rect(0, -1.42, .62, .32, RED, .05, sh=True)]
def fireplace(w=1.9, d=.36): return [rect(0, 0, w, d, MARB, .01, sh=True), rect(0, -.03, w * .56, d * .74, "#2a2320", 0, sw=.010), ell(0, -.04, w * .16, d * .20, FIRE, s="none"), ell(0, -.05, w * .08, d * .12, "#ffe08a", s="none"), rect(0, -d / 2 - .16, w * .9, .30, "#4a4b50", 0, sw=.010, op=.85)]
def tv(w=1.7): return [rect(0, 0, w, .07, "#15171b", .01, sh=True), rect(0, -.05, w * .9, .02, "#7fb7d8", s="none", op=.8)]
def clock(): return [rect(0, 0, .52, .30, DARK, .02, sh=True), circ(0, -.02, .10, WHITE, sw=.010), line(0, -.02, .03, -.07, sw=.012), line(0, -.02, .07, -.02, sw=.010)]


# ---- green things
def plant(r=.35, seed=1, pot="#b9a48a"):
    k = random.Random(seed); q = [circ(0, 0, r * .42, pot, sh=True)]
    for i in range(9): a = i * 40 + k.uniform(-12, 12); q.append(ell(r * .52 * math.cos(math.radians(a)), r * .52 * math.sin(math.radians(a)), r * .52, r * .17, k.choice(["#5f8c52", "#7aa565", "#4e7a49"]), s="#35532f", sw=.007, rot=a, sh=i % 3 == 0))
    return q
def palm(r=.6, seed=1):
    k = random.Random(seed); q = [circ(0, 0, r * .22, "#a88f6a", sh=True)]
    for i in range(11): a = i * 32.7 + k.uniform(-8, 8); c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); q += [ell(r * .54 * c, r * .54 * s, r * .52, r * .10, k.choice(["#5f8c52", "#7aa565"]), s="#35532f", sw=.007, rot=a, sh=i % 2 == 0), line(r * .08 * c, r * .08 * s, r * .98 * c, r * .98 * s, s="#35532f", sw=.007)]
    return q
def tree(r=1.6, seed=1, c="#86a56f"):
    k = random.Random(seed); n = 11; p = [(r * (1 + k.uniform(-.09, .09)) * math.cos(i * 2 * math.pi / n), r * (1 + k.uniform(-.09, .09)) * math.sin(i * 2 * math.pi / n)) for i in range(n)]; d = f"M{p[0][0]:.2f} {p[0][1]:.2f}"
    for i in range(n): a, b = p[i], p[(i + 1) % n]; d += f" A{r * .36:.2f} {r * .36:.2f} 0 0 1 {b[0]:.2f} {b[1]:.2f}"
    q = [path(d + "Z", c, s="#4d6b40", sw=.03, sh=True)]
    for i in range(9): a, z = k.uniform(0, 6.28), k.uniform(.15, .72) * r; q.append(circ(z * math.cos(a), z * math.sin(a), r * k.uniform(.14, .26), shade(c, k.uniform(.04, .22)), s="none", op=.8))
    return q + [circ(0, 0, r * .07, "#6b5138", s="none")]
def bush(r=.45, seed=1): return tree(r, seed, "#7a9c63")
def hedge(w, d): return [rect(0, 0, w, d, "#5f7f4d", min(w, d) * .3, s="#3f5a34", sw=.03, sh=True)] + [circ(-w / 2 + (i + .5) * w / max(1, int(w / .5)), 0, min(d, .5) * .28, "#769a5f", s="none", op=.8) for i in range(max(1, int(w / .5)))]
def bed_flowers(w, d, seed=1):
    k = random.Random(seed); return [rect(0, 0, w, d, "#8c6f52", .08, sw=.02)] + [circ(k.uniform(-w / 2 + .1, w / 2 - .1), k.uniform(-d / 2 + .1, d / 2 - .1), k.uniform(.05, .10), k.choice(["#6f9a5d", "#86b06f", "#c9485b", "#e7a33e", "#f1e3ea"]), s="none") for _ in range(int(w * d * 14))]


# ---- bathroom
def tub(w=1.75, d=.84, claw=True): return ([circ(sx * w * .34, sy * d * .47, .055, GOLD, sw=.010) for sx in (-1, 1) for sy in (-1, 1)] if claw else []) + [rect(0, 0, w, d, WHITE, d * .46, sh=True), rect(0, 0, w - .15, d - .15, "url(#water)", d * .38, sw=.010), circ(w * .30, 0, .032, "#9aa0a6", sw=.008), rect(w / 2 - .02, 0, .10, .16, GOLD, .03, sw=.010), circ(w / 2 - .02, .11, .028, GOLD, sw=.008), circ(w / 2 - .02, -.11, .028, GOLD, sw=.008)]
def tub_in(w=1.7, d=.78): return [rect(0, 0, w, d, MARB, .02, sh=True), rect(0, 0, w - .16, d - .16, "url(#water)", .22, sw=.010), circ(w * .33, 0, .03, "#9aa0a6", sw=.008), rect(w / 2 - .05, 0, .06, .14, STEEL, .02, sw=.008)]
def wc(): return [rect(0, .22, .40, .19, WHITE, .04, sh=True), ell(0, -.10, .185, .25, WHITE, sh=True), ell(0, -.12, .125, .175, "#dfeef3", sw=.009), rect(.0, .22, .10, .05, STEEL, .02, sw=.007)]
def basin(w=.62, d=.46): return [rect(0, 0, w, d, WHITE, .08, sh=True), ell(0, -.03, w * .34, d * .30, "#dfeef3", sw=.010), circ(0, -.03, .018, "#8d9298", s="none"), rect(0, d / 2 - .07, .05, .11, STEEL, .02, sw=.008)]
def vanity(w=1.6, d=.55, n=2, f=WAL):
    q = [rect(0, 0, w, d, MARB, .02, sh=True), line(-w / 2 + .06, d / 2 - .02, w / 2 - .06, d / 2 - .02, s="#8fbccd", sw=.05)]
    for i in range(n): x = -w / 2 + w * (i + .5) / n; q += [ell(x, -.04, .21, .155, WHITE, sw=.012), ell(x, -.04, .165, .115, "#dfeef3", sw=.007), circ(x, -.04, .016, "#8d9298", s="none"), rect(x, .15, .04, .10, GOLD, .015, sw=.007)]
    return q + [circ(0, 0, .04, "#c9485b", sw=.006), circ(w / 2 - .10, -.05, .035, GLASS, sw=.006)]
def shower(w=1.1, d=1.1, glass="ls"):
    q = [rect(0, 0, w, d, "#dfe7ea", 0, sw=.010)] + [line(-w / 2 + i * .12, -d / 2, -w / 2 + i * .12, d / 2, sw=.005, op=.35) for i in range(1, int(w / .12) + 1)] + [line(-w / 2, -d / 2 + i * .12, w / 2, -d / 2 + i * .12, sw=.005, op=.35) for i in range(1, int(d / .12) + 1)] + [circ(0, .05, .16, STEEL, sw=.010), circ(0, .05, .10, "none", sw=.006), circ(0, -d * .3, .04, "#7d8186", sw=.006)]
    e = dict(l=(-w / 2, -d / 2, -w / 2, d / 2), r=(w / 2, -d / 2, w / 2, d / 2), s=(-w / 2, -d / 2, w / 2, -d / 2), n=(-w / 2, d / 2, w / 2, d / 2)); return q + [line(*e[c], s="#6db1c9", sw=.045) for c in glass]
def towels(w=.6): return [rect(0, 0, w, .08, STEEL, .03, sw=.008)] + [rect(-w * .25 + i * w * .5, -.02, w * .34, .10, c, .02, sw=.007) for i, c in enumerate((WHITE, "#d8b9a2"))]
def laundry(k=2): return sum([at([rect(0, 0, .62, .62, WHITE, .04, sh=True), circ(0, -.03, .21, "#b8c6cc", sw=.014), circ(0, -.03, .15, "#7f97a3", sw=.008), rect(0, .26, .52, .06, STEEL, .01, sw=.006)], i * .66 - (k - 1) * .33) for i in range(k)], [])
def ironing(): return [path("M-.65 -.15 H.35 Q.72 -.1 .72 0 Q.72 .1 .35 .15 H-.65Z", "#c9d6dd", sh=True), path("M-.35 -.08 h.22 l.10 .08 l-.10 .08 h-.22Z", BLACK, sw=.006)]
def sheets(w=2.6, n=3, gap=.7): return sum([[line(-w / 2, -i * gap, w / 2, -i * gap, s="#8b8f94", sw=.016)] + [rect(-w / 2 + w * (j + .5) / 3, -i * gap, w / 3 - .10, .07, WHITE, .03, sh=True, sw=.008) for j in range(3)] for i in range(n)], [])


# ---- kitchen
def counter(w, d=.62, f=MARB): return [rect(0, 0, w, d, f, .01, sh=True), rect(0, -d / 2 + .03, w - .04, .02, shade(f, -.12), s="none")]
def sink(w=.8): return [rect(0, 0, w, .46, STEEL, .04, sw=.010), rect(-w * .24, -.02, w * .40, .34, "#e6ecef", .05, sw=.008), rect(w * .24, -.02, w * .40, .34, "#e6ecef", .05, sw=.008), rect(0, .17, .05, .12, "#8d9298", .02, sw=.007)]
def cooker(w=1.5, d=.72, n=3): return [rect(0, 0, w, d, "#34373c", .02, sh=True)] + sum([[circ(-w / 2 + w * (i + .5) / n, y, .115, "#16181b", sw=.008), circ(-w / 2 + w * (i + .5) / n, y, .06, "none", s=FIRE, sw=.014)] for i in range(n) for y in (-.15, .15)], [])
def fridge(w=.95, d=.72): return [rect(0, 0, w, d, "#dfe5e8", .03, sh=True), line(0, -d / 2 + .02, 0, d / 2 - .02, sw=.010), line(-.05, -d / 2 - .03, -.05, -d / 2 - .03 + .01, sw=.05), rect(-.07, -d / 2 - .02, .03, .05, "#8d9298", s="none"), rect(.07, -d / 2 - .02, .03, .05, "#8d9298", s="none"), rect(0, 0, w - .14, d - .16, "none", .02, s="#9db7c2", sw=.010)]
def island(w=1.1, l=2.3, stools=3, side=1): return sum([at(stool(.18, DARK), side * (w / 2 + .20), -l / 2 + l * (i + .5) / stools) for i in range(stools)], []) + [rect(0, 0, w, l, MARB, .03, sh=True), path(f"M{-w * .4} {l * .4} q{w * .3} {-l * .2} {w * .2} {-l * .4} t{w * .4} {-l * .38}", s="#c9c3b8", sw=.012), rect(-w * .1, l * .22, .34, .24, WOOD, .02, sw=.008)] + at(flowers(.12, ("#e7a33e", "#c9485b", "#8fb06a")), w * .1, -l * .22)
def shelf(w, d=.4, seed=1, c=("#c9b48f", "#a9b7a0", "#b56a4c", "#e6ddcb", "#8a5f3f", "#d9c27a")):
    k = random.Random(seed); q = [rect(0, 0, w, d, "#a98a63", 0, sh=True)]; x = -w / 2 + .10
    while x < w / 2 - .06: r = k.uniform(.05, .10); q.append(circ(x, k.uniform(-.05, .05), r, k.choice(c), sw=.007) if k.random() < .6 else rect(x, 0, r * 1.8, d * .6, k.choice(c), .01, sw=.007)); x += r * 2 + .05
    return q
def bbq(): return [rect(0, 0, 1.5, .65, "#4a4d52", .03, sh=True), rect(-.2, 0, .8, .5, "#23262a", .02)] + [line(-.55 + i * .09, -.22, -.55 + i * .09, .22, s="#8d9298", sw=.010) for i in range(9)] + [ell(-.2, 0, .3, .12, FIRE, s="none", op=.5)]
def barstools(n, w): return sum([at(stool(.18, DARK), -w / 2 + w * (i + .5) / n, 0) for i in range(n)], [])
def bar(w=2.6, d=.6, n=4, f=DARK): return at(barstools(n, w), 0, -d / 2 - .24) + [rect(0, 0, w, d, f, .04, sh=True), rect(0, 0, w - .10, d - .10, shade(f, .22), .03, sw=.008)] + [circ(-w * .3 + i * .14, .05, .03, c, sw=.006) for i, c in enumerate((GLASS, "#7a9c63", "#c98a3b", GLASS))]


# ---- play, work, machines
def coats(w=2.6, seed=1):
    k = random.Random(seed); q = [rect(0, .16, w, .10, DARK, .01, sh=True)]; x = -w / 2 + .14
    while x < w / 2 - .10: t = k.uniform(.10, .16); q.append(rect(x, -.04, t, k.uniform(.30, .40), k.choice(["#2b2d31", "#4a4f57", "#6d4a3a", "#8e2b36", "#cbb893", "#3b5068", "#5e6b57"]), .05, sw=.008, sh=True)); x += t + .03
    return q
def shoes(w=1.2, seed=1):
    k = random.Random(seed); q = [rect(0, 0, w, .34, WAL, .01, sh=True)]
    for i in range(int(w / .26)): c = k.choice(["#2b2d31", "#6d4a3a", "#8e2b36", "#cbb893"]); x = -w / 2 + .15 + i * .26; q += [ell(x - .045, 0, .036, .11, c, sw=.006), ell(x + .045, 0, .036, .11, c, sw=.006)]
    return q
def umbrella(): return [circ(0, 0, .16, "#8d9298", sh=True), circ(-.03, .03, .05, BLACK, sw=.006), circ(.05, -.02, .045, RED, sw=.006), circ(.0, -.06, .04, NAVY, sw=.006)]
def easel(seed=1): c = ["#7d5a86", "#4d6f86", "#a5574a", "#6f7d55"][seed % 4]; return [line(-.34, -.30, 0, .36, .34, -.30, s=WAL, sw=.045), rect(0, -.08, .92, .07, WHITE, 0, sh=True), rect(0, -.125, .86, .035, c, s="none")]
def canvases(w=1.6): return [rect(0, 0, w, .5, "#a98a63", 0, sh=True)] + [line(-w / 2 + .1 + i * .11, -.2, -w / 2 + .14 + i * .11, .2, s=["#e6ddcb", "#8e2b36", "#3b5068", "#6f7d55"][i % 4], sw=.035) for i in range(int((w - .15) / .11))]
def cinerow(n=5, f=RED): return sum([at([rect(0, 0, .50, .54, shade(f, -.2), .08, sh=True), rect(0, -.05, .36, .36, f, .08), rect(0, .20, .46, .13, shade(f, .1), .05)], (i - (n - 1) / 2) * .485) for i in range(n)], [])
def projector(): return [circ(0, 0, .28, "#4a4d52", sh=True), rect(0, -.05, .30, .62, "#6b6f75", .04, sh=True), circ(-.17, .16, .19, "#3b3e43", sw=.012), circ(.17, .16, .19, "#3b3e43", sw=.012), circ(0, -.40, .06, GLASS)]
def snooker(l=3.6, w=1.85):
    k = random.Random(5); q = [rect(0, 0, l, w, DARK, .06, sh=True), rect(0, 0, l - .22, w - .22, "#2f7a55", .02, sw=.012)] + [circ(sx * (l / 2 - .11) if sx else 0, sy * (w / 2 - .11), .055, "#15171b", s="none") for sx in (-1, 0, 1) for sy in (-1, 1)] + [line(-l / 2 + .75, -w / 2 + .11, -l / 2 + .75, w / 2 - .11, s="#d9efe2", sw=.010, op=.7), arc(-l / 2 + .75, 0, .29, 90, 270, s="#d9efe2", sw=.010, op=.7)]
    q += [circ(l * .20 + r * .052, (i - r / 2) * .058, .027, "#b3262e", sw=.004) for r in range(5) for i in range(r + 1)]; return q + [circ(x, y, .027, c, sw=.004) for x, y, c in ((-l / 2 + .75, 0, "#7a4a2a"), (-l / 2 + .75, .29, "#e8cf4a"), (-l / 2 + .75, -.29, "#3b9a63"), (0, 0, "#3b62b0"), (l * .16, 0, "#e79ab0"), (l * .38, 0, "#111"), (-1.2, .35, WHITE))] + [line(-1.5, .75, -.4, .38, s="#d9b27a", sw=.022)]
def arcade(c="#7d3b8c"): return [rect(0, 0, .72, .80, "#23262c", .03, sh=True), rect(0, .10, .56, .34, c, .02, sw=.008), rect(0, -.24, .62, .20, "#4a4f57", .02, sw=.008), circ(-.16, -.24, .035, "#e7443e", sw=.005), circ(.10, -.24, .03, "#e8cf4a", sw=.005), circ(.20, -.24, .03, "#3b9a63", sw=.005)]
def winerack(w=2.2, d=.38):
    q = [rect(0, 0, w, d, "#5c3d2a", 0, sh=True)]; return q + [circ(-w / 2 + .09 + i * .125, y, .046, "#3a5a41" if (i * 7 + j) % 3 else "#6d2430", s="#1d1512", sw=.006) for i in range(int((w - .06) / .125)) for j, y in enumerate((-.08, .08))]
def barrel(r=.36): return [circ(0, 0, r, "#9a6b42", sh=True), circ(0, 0, r * .86, "#b98352", sw=.010)] + [line(-r * .8, y, r * .8, y, sw=.007, op=.5) for y in (-r * .4, 0, r * .4)] + [circ(r * .4, 0, .035, "#3a2417", sw=.005)]
def jars(w=2.0, d=.42, seed=1, two=False):
    k = random.Random(seed); q = [rect(0, 0, w, d, "#3b2b22", 0, sh=True)]
    for i in range(int((w - .06) / .16)):
        for y in ((-.1, .1) if d > .3 else (0,)): c = k.choice(["#ffd98a", "#ffc46b", "#9fd3e6", "#ffe6b0", "#cfa8e0"]); x = -w / 2 + .11 + i * .16; q += [circ(x, y, .075, c, s="none", op=.35), circ(x, y, .050, c, s="#6b4a2a", sw=.007)]
    return q
def rack(): return [rect(0, 0, .62, .95, "#1f2226", .02, sh=True), rect(0, 0, .50, .84, "#2f343a", 0, sw=.006)] + [circ(-.18 + i * .07, -.35 + j * .1, .012, c, s="none") for j in range(8) for i, c in enumerate(("#54d38a", "#54d38a", "#e8cf4a", "#54d38a", "#e7443e", "#54d38a"))]
def monitors(w=3.0): return [path(f"M{-w / 2} -.15 Q0 .35 {w / 2} -.15 V-.65 Q0 -.15 {-w / 2} -.65Z", "#4a4f57", sh=True)] + sum([at([rect(0, 0, .58, .05, "#15171b", .01), rect(0, -.035, .52, .02, "#7fd0e8", s="none")], x, .02 + .17 * (1 - (2 * x / w) ** 2), -x * 9) for x in (-w * .38, -w * .19, 0, w * .19, w * .38)], []) + [rect(0, -.30, .5, .16, "#c9ced3", .02, sw=.007)]
def furnace(): return [rect(0, 0, 2.2, 1.6, "#5a3f36", .04, sh=True)] + [line(-1.05, -.7 + i * .2, 1.05, -.7 + i * .2, sw=.006, op=.4) for i in range(8)] + [rect(0, -.62, .95, .42, "#1c1412", .06), ell(0, -.66, .36, .15, FIRE, s="none"), ell(0, -.68, .20, .09, "#ffe08a", s="none"), circ(-.6, .35, .32, "#3b3e43", sw=.02), circ(.6, .35, .32, "#3b3e43", sw=.02), circ(-.6, .35, .13, "#15171b"), circ(.6, .35, .13, "#15171b")]
def boiler(r=.55): return [circ(0, 0, r, "#8b6a55", sh=True), circ(0, 0, r * .8, "#a37f66", sw=.010), circ(0, 0, r * .2, "#4a4d52"), circ(r * .5, -r * .5, .08, WHITE, sw=.012), line(r * .5, -r * .5, r * .56, -r * .42, sw=.012, s=RED)]
def pipe(*p, w=.12, f="#8d9298"): return [line(*p, s=shade(f, -.35), sw=w + .03), line(*p, s=f, sw=w)]
def coal(r=.7, seed=1):
    k = random.Random(seed); return [ell(0, 0, r, r * .7, "#2b2825", s="none", sh=True)] + [circ(k.gauss(0, r * .42), k.gauss(0, r * .28), k.uniform(.05, .11), k.choice(["#1c1a18", "#3a3633", "#4a4540"]), s="#111", sw=.006) for _ in range(38)]
def safe(w=.9, d=.7): return [rect(0, 0, w, d, "#5b6168", .03, sh=True), rect(0, 0, w - .14, d - .14, "#747b83", .02), circ(0, 0, .13, STEEL, sw=.012)] + [line(0, 0, .11 * math.cos(a), .11 * math.sin(a), sw=.016) for a in (.5, 2.6, 4.7)]
def boxes(w=2.4, d=.35): return [rect(0, 0, w, d, "#8a7b52", 0, sh=True)] + [rect(-w / 2 + .13 + i * .22, 0, .19, d - .08, "#c2a85c", 0, sw=.006) for i in range(int((w - .06) / .22))]
def treadmill(): return [rect(0, 0, .80, 1.75, "#3b3e43", .05, sh=True), rect(0, -.12, .50, 1.35, "#1f2226", .02, sw=.008)] + [line(-.25, -.7 + i * .15, .25, -.7 + i * .15, s="#4a4f57", sw=.008) for i in range(9)] + [rect(0, .74, .74, .16, "#6b6f75", .04), rect(0, .74, .34, .08, "#7fd0e8", .01, sw=.006)]
def exbike(): return [rect(0, -.42, .55, .10, "#3b3e43", .03, sh=True), rect(0, .42, .55, .10, "#3b3e43", .03, sh=True), line(0, -.42, 0, .42, s="#4a4f57", sw=.09), circ(0, .18, .22, "#6b6f75", sh=True), ell(0, -.24, .11, .16, "#1f2226"), rect(0, .34, .44, .06, "#1f2226", .02)]
def weights(w=2.0): return [rect(0, 0, w, .42, "#3b3e43", .02, sh=True)] + sum([[rect(-w / 2 + .16 + i * .28, y, .20, .045, "#8d9298", .01, sw=.005), circ(-w / 2 + .08 + i * .28, y, .055, "#15171b", sw=.005), circ(-w / 2 + .24 + i * .28, y, .055, "#15171b", sw=.005)] for i in range(int((w - .1) / .28)) for y in (-.09, .09)], [])
def press(): return [rect(0, -.15, .32, 1.15, "#1f2226", .04, sh=True), line(-.85, .32, .85, .32, s="#aeb4ba", sw=.045), rect(-.68, .32, .07, .46, "#15171b", .01), rect(.68, .32, .07, .46, "#15171b", .01), rect(-.58, .32, .05, .38, "#8e2b36", .01), rect(.58, .32, .05, .38, "#8e2b36", .01)]
def yogamat(f="#8a79a8"): return [rect(0, 0, .62, 1.75, f, .02, sw=.010)]
def lockers(w=2.4, d=.45): return [rect(0, 0, w, d, "#7b8790", 0, sh=True)] + [line(-w / 2 + .4 * i, -d / 2, -w / 2 + .4 * i, d / 2, sw=.012) for i in range(1, int(w / .4))]
def slats(w, d, f="#d2a877"): return [rect(0, 0, w, d, f, .02, sh=True)] + [line(-w / 2, -d / 2 + i * .11, w / 2, -d / 2 + i * .11, sw=.008, op=.6) for i in range(1, int(d / .11) + 1)]
def stove(): return [rect(0, 0, .55, .5, "#3b3e43", .03, sh=True)] + [circ(x, y, .075, c, sw=.006) for x, y, c in ((-.14, .1, "#7d7168"), (.02, .12, "#8d8078"), (.16, .06, "#6b6058"), (-.12, -.08, "#8d8078"), (.05, -.06, "#a34a32"), (.17, -.12, "#7d7168"))]
def massage(): return [rect(0, 0, .75, 1.95, "#efe6d6", .10, sh=True), ell(0, .80, .16, .12, "#cbb893", sw=.010), rect(0, -.3, .78, .9, "#b9cfc4", .03, op=.9)]
def jacuzzi(r=1.15):
    k = random.Random(4); return [circ(0, 0, r, MARB, sh=True), circ(0, 0, r * .84, "url(#water)", sw=.012), circ(0, 0, r * .52, "none", s="#5aa0bd", sw=.012, op=.6)] + [circ(k.gauss(0, r * .33), k.gauss(0, r * .33), k.uniform(.02, .05), "#ffffff", s="none", op=.7) for _ in range(34)]
def lounger(f=WHITE): return [rect(0, 0, .68, 1.9, "#b98b5c", .05, sh=True), rect(0, -.02, .60, 1.80, f, .07, sw=.010), rect(0, .70, .52, .32, "#e2c9a0", .08, sw=.009)] + [line(-.3, y, .3, y, sw=.006, op=.4) for y in (.45, .1, -.25, -.6)]
def parasol(r=1.1, a="#f4efe4", b="#b5533c"): return [circ(0, 0, r, a, sh=True, op=.93)] + [poly([(0, 0)] + [(r * math.cos(t), r * math.sin(t)) for t in [math.radians(i * 45 + j * 5) for j in range(6)]], b, s="none", op=.85) for i in range(0, 8, 2)] + [circ(0, 0, .05, DARK)]
def firepit(r=.6): return [circ(0, 0, r, "#8b8d90", sh=True), circ(0, 0, r * .7, "#2a2320"), circ(0, 0, r * .42, FIRE, s="none", op=.95), circ(0, 0, r * .22, "#ffe08a", s="none")]
def car(kind="sedan", c="#23262c"):
    """nose to -y"""
    l, w = dict(sedan=(4.9, 1.9), sport=(4.5, 1.95), suv=(4.8, 2.0), old=(4.4, 1.72), limo=(5.6, 1.98))[kind]; h, b = l / 2, w / 2; n = .72 if kind == "sport" else .55
    q = [rect(-b - .06, -h * .32, .16, .20, c, .05, sh=True), rect(b + .06, -h * .32, .16, .20, c, .05, sh=True), path(f"M{-b * .80} {-h} Q0 {-h - .10} {b * .80} {-h} Q{b} {-h + .08} {b} {-h + n} L{b * .97} {h - .5} Q{b * .96} {h - .04} {b * .74} {h} Q0 {h + .06} {-b * .74} {h} Q{-b * .96} {h - .04} {-b * .97} {h - .5} L{-b} {-h + n} Q{-b} {-h + .08} {-b * .80} {-h}Z", c, sh=True, sw=.02)]
    a0, a1, a2, a3 = -h + l * .27, -h + l * .40, h - l * .30, h - l * .17
    q += [path(f"M{-b * .80} {a0 + .06} Q0 {a0 - .16} {b * .80} {a0 + .06} L{b * .66} {a1} Q0 {a1 - .10} {-b * .66} {a1}Z", "#1b2730", s="#0f1418", sw=.012), path(f"M{-b * .70} {a3} Q0 {a3 + .10} {b * .70} {a3} L{b * .62} {a2} Q0 {a2 + .04} {-b * .62} {a2}Z", "#1b2730", s="#0f1418", sw=.012)] + [poly([(s * b * .86, a0 + .22), (s * b * .70, a1 + .06), (s * b * .67, a2 - .04), (s * b * .82, a3 - .12)], "#24323c", s="#0f1418", sw=.010) for s in (-1, 1)] + [rect(0, (a1 + a2) / 2, w * .60, a2 - a1 - .10, shade(c, .14), .10, s=shade(c, -.3), sw=.010)]
    return q + [ell(s * b * .66, -h + .14, .15, .07, "#fff3c9", sw=.010, rot=s * 16) for s in (-1, 1)] + [rect(s * b * .66, h - .10, .30, .07, "#c23b3b", .02, sw=.008) for s in (-1, 1)] + [line(-b * .40, -h + .18, -b * .46, a0 - .02, s=shade(c, -.35), sw=.012), line(b * .40, -h + .18, b * .46, a0 - .02, s=shade(c, -.35), sw=.012)]
def workbench(w=2.6): return [rect(0, 0, w, .7, WOOD, .02, sh=True), rect(-w * .36, .05, .30, .22, "#4a4d52", .03, sw=.010), rect(w * .1, .0, .5, .08, "#8e2b36", .02, sw=.008), rect(w * .34, .05, .26, .30, "#6b6f75", .02, sw=.008), line(-w * .12, -.12, w * .02, .12, s="#8d9298", sw=.04), line(-w * .18, .14, -w * .02, -.02, s="#6d4a3a", sw=.03)]
def tyres(): return [circ(0, 0, .33, "#1f2226", sh=True), circ(0, 0, .18, "#8d9298", sw=.01), circ(.12, .5, .33, "#1f2226", sh=True), circ(.12, .5, .18, "#4a4d52", sw=.01)]
def bike(c="#b3262e"): return [line(0, -.95, 0, .95, s="#1f2226", sw=.15), ell(0, 0, .16, .42, c, sh=True), ell(0, -.45, .12, .22, "#23262c"), line(-.34, .42, .34, .42, s="#aeb4ba", sw=.05)]
def cycle(c="#c22f36"): return [line(0, -.48, 0, .48, s=c, sw=.05), line(0, -.52, 0, -.2, s="#1f2226", sw=.075), line(0, .2, 0, .52, s="#1f2226", sw=.075), line(-.2, .3, .2, .3, s="#4a4d52", sw=.04), ell(0, -.12, .06, .11, "#1f2226", sw=.006), ell(0, .02, .18, .10, GOLD, s="none", op=0)]
def battery(w=2.4): return [rect(-w / 2 + .32 + i * .62, 0, .54, .30, WHITE, .05, sh=True) for i in range(int(w / .62))] + [line(-w / 2 + .2 + i * .62, -.10, -w / 2 + .44 + i * .62, -.10, s="#54d38a", sw=.035) for i in range(int(w / .62))]
def generator(): return [rect(0, 0, 1.9, .95, "#5c7a55", .04, sh=True), rect(-.4, 0, .8, .7, "#48613f", .02)] + [line(-.7 + i * .1, -.3, -.7 + i * .1, .3, sw=.012) for i in range(7)] + [circ(.5, 0, .22, "#3b3e43"), circ(.5, 0, .08, STEEL)]


# ---- going up and down
def lift(w=1.7, d=1.8): return [rect(0, 0, w, d, "#d8dde1", 0, sw=.03, s=BLACK), rect(0, 0, w - .24, d - .24, "#eef1f3", 0, sw=.014), line(-w / 2 + .12, -d / 2 + .12, w / 2 - .12, d / 2 - .12, sw=.010, op=.6), line(-w / 2 + .12, d / 2 - .12, w / 2 - .12, -d / 2 + .12, sw=.010, op=.6)]
def spiral(r=1.6, n=20, a0=200, turn=330, f=MARB, core=.28, down=False):
    q = [circ(0, 0, r, f, sw=.030, sh=True)] + [line(core * math.cos(a), core * math.sin(a), r * math.cos(a), r * math.sin(a), sw=.013) for a in [math.radians(a0 + turn * i / n) for i in range(n + 1)]] + [circ(0, 0, core, "#8d9298", sw=.02), circ(0, 0, r, "none", s=GOLD, sw=.045), arc(0, 0, r * .62, a0 + 12, a0 + turn - 26, s="#1f5c99", sw=.035)]
    e = math.radians(a0 + (12 if down else turn - 26)); x, y = r * .62 * math.cos(e), r * .62 * math.sin(e); t = (math.sin(e), -math.cos(e)) if down else (-math.sin(e), math.cos(e)); return q + [poly([(x + t[0] * .24, y + t[1] * .24), (x + math.cos(e) * .12, y + math.sin(e) * .12), (x - math.cos(e) * .12, y - math.sin(e) * .12)], "#1f5c99", s="none")]
def flight(w=1.2, l=3.0, n=11, f=MARB, run=None, arrow=True, dash=False, runner_=None):
    """goes up towards +y"""
    q = [rect(0, 0, w, l, f, 0, sw=.018)] + ([rect(0, 0, w * .56, l, runner_, 0, s=GOLD, sw=.012)] if runner_ else []) + [line(-w / 2, -l / 2 + l * i / n, w / 2, -l / 2 + l * i / n, sw=.013, dash=".08 .06" if dash else None) for i in range(1, n)]
    return q + ([line(0, -l / 2 + .14, 0, l / 2 - .28, s="#1f5c99", sw=.035), poly([(0, l / 2 - .06), (-.11, l / 2 - .32), (.11, l / 2 - .32)], "#1f5c99", s="none"), circ(0, -l / 2 + .14, .055, "#1f5c99", s="none")] if arrow else [])
def ladder(h=.8): return [line(-.2, 0, -.2, h, s=WAL, sw=.05), line(.2, 0, .2, h, s=WAL, sw=.05)] + [line(-.2, .1 + i * .17, .2, .1 + i * .17, s=WAL, sw=.035) for i in range(int(h / .17))]


# ---- children, chapel, statues, lamps
def smallbed(f="#c7dbe6"): return bed(.95, 1.8, f, "#e7a33e", WAL)
def crib(): return [rect(0, 0, .72, 1.25, WHITE, .05, sh=True), rect(0, 0, .60, 1.12, "#f6e8d8", .04, sw=.008)] + [line(-.36 + i * .09, s * .60, -.36 + i * .09, s * .64, sw=.018, s=WAL) for i in range(9) for s in (-1, 1)] + [ell(0, .38, .2, .11, WHITE, sw=.008), circ(0, -.05, .09, "#d9a86c", sw=.008)]
def train(r=.62): return [circ(0, 0, r, "none", s="#7d6a55", sw=.075), circ(0, 0, r, "none", s="#efe6d6", sw=.035)] + [at([rect(0, 0, .11, .17, c, .02, sw=.007)], r * math.cos(a), r * math.sin(a), math.degrees(a))[0] for a, c in ((.2, "#c22f36"), (.52, "#3b62b0"), (.84, "#3b9a63"))]
def rockhorse(): return [line(-.14, -.5, -.14, .5, s=RED, sw=.04), line(.14, -.5, .14, .5, s=RED, sw=.04), ell(0, 0, .13, .32, "#d9b98a", sh=True), ell(0, -.40, .08, .15, "#d9b98a"), rect(0, .02, .20, .22, RED, .04, sw=.008)]
def dollhouse(): return [rect(0, 0, 1.05, .55, "#d8c3b0", .02, sh=True), line(-.52, 0, .52, 0, sw=.03, s=RED), poly([(-.52, -.27), (.52, -.27), (.45, 0), (-.45, 0)], "#a8433f", sw=.010), poly([(-.52, .27), (.52, .27), (.45, 0), (-.45, 0)], "#8e2b36", sw=.010), rect(.3, .1, .1, .1, "#8a5f3f", sw=.008)]
def blocks(seed=1): k = random.Random(seed); return sum([at([rect(0, 0, .1, .1, k.choice(["#c22f36", "#3b62b0", "#e8cf4a", "#3b9a63"]), .01, sw=.007, sh=True)], k.uniform(-.3, .3), k.uniform(-.25, .25), k.uniform(0, 90)) for _ in range(9)], [])
def ball(c="#c22f36", r=.12): return [circ(0, 0, r, c, sh=True), arc(0, 0, r * .7, 20, 160, s=WHITE, sw=.02)]
def pew(l=1.94): return [rect(0, 0, l, .52, "#5c3d2a", .02, sh=True), rect(0, .20, l, .09, "#3f2a1d", .02), line(-l / 2, -.1, l / 2, -.1, sw=.008, op=.5)]
def altar(): return [rect(0, 0, 2.24, .84, "#b9b3a6", .02, sh=True), rect(0, 0, 1.7, .84, "#8e2b36", 0, sw=.012), rect(0, 0, 1.5, .84, "none", 0, s=GOLD, sw=.02)] + [circ(x, .1, .05, GLOW, sw=.010) for x in (-.9, .9)] + [rect(x, -.05, .24, .16, "#1c1a18", .02, sw=.010) for x in (-.5, 0, .5)]
def column(r=.25, f="#d9d3c6"): return [rect(0, 0, r * 2.4, r * 2.4, shade(f, -.10), .02, sh=True), circ(0, 0, r, f, sw=.018), circ(0, 0, r * .7, "none", sw=.007, op=.5)]
def floorclock(r=1.75):
    q = [circ(0, 0, r, "#cfc7b6", sw=.03), circ(0, 0, r * .86, "none", sw=.014)] + [line(r * .72 * math.sin(a), r * .72 * math.cos(a), r * .84 * math.sin(a), r * .84 * math.cos(a), sw=.045) for a in [i * math.pi / 6 for i in range(12)]]; h, m = math.radians(67.5), math.radians(90); return q + [line(0, 0, r * .45 * math.sin(h), r * .45 * math.cos(h), s=RED, sw=.07), line(0, 0, r * .68 * math.sin(m), r * .68 * math.cos(m), s=RED, sw=.045), circ(0, 0, .09, RED, s="none")]
def statue(seed=1): return [rect(0, 0, .72, .72, "#cfcabd", .02, sh=True), circ(0, 0, .27, WHITE, sh=True), ell(0, 0, .25, .13, "#e8e4da", sw=.012, rot=20 * seed), circ(.02, .03, .095, "#f7f5ef", sw=.012)]
def armour(): return [rect(0, 0, .62, .62, DARK, .02, sh=True), ell(0, 0, .25, .13, "#aeb4ba", sw=.014, sh=True), circ(0, 0, .09, "#d5dadd", sw=.012), line(.30, -.30, .30, .34, s="#6d4a3a", sw=.03)]
def chandelier(r=.6): return [circ(0, 0, r, "none", s="#a57e2c", sw=.018), circ(0, 0, r * .55, "none", s="#a57e2c", sw=.013)] + [circ(r * math.cos(a), r * math.sin(a), .045, GLOW, s="#a57e2c", sw=.010) for a in [i * math.pi / 4 for i in range(8)]] + [line(r * .55 * math.cos(a), r * .55 * math.sin(a), r * .95 * math.cos(a), r * .95 * math.sin(a), s="#a57e2c", sw=.010) for a in [i * math.pi / 4 for i in range(8)]]
def lamp(r=.2): return [circ(0, 0, r * 2.4, GLOW, s="none", op=.28), circ(0, 0, r, "#fff1c4", sh=True), circ(0, 0, r * .4, GLOW, sw=.008)]
def portraits(n, step, h=.5): return [rect(0, (i - (n - 1) / 2) * step, .07, h, GOLD, .01, sw=.010) for i in range(n)]
def firewood(w=1.8, seed=1): k = random.Random(seed); return [rect(0, 0, w, .5, "#7b5334", 0, sh=True)] + [circ(-w / 2 + .09 + i * .16, y, .07, k.choice(["#c79b6a", "#b5865a", "#d2ab7c"]), s="#5c3d2a", sw=.010) for i in range(int((w - .04) / .16)) for y in (-.15, 0, .15)]
def swingseat(w=1.6): return [rect(0, 0, w, .6, WAL, .04, sh=True), rect(0, .24, w, .10, DARK, .02)] + [line(s * w / 2, -.2, s * (w / 2 + .10), .45, s="#8d9298", sw=.025) for s in (-1, 1)] + [line(-w / 2 - .1, .45, w / 2 + .1, .45, s="#8d9298", sw=.03)]
def telescope(): return [line(-.3, -.25, 0, 0, .3, -.25, s="#4a4d52", sw=.035), line(0, 0, 0, .3, s="#4a4d52", sw=.035), at([rect(0, 0, .14, .95, "#e6e9eb", .03, sh=True), rect(0, .42, .18, .16, "#3b3e43", .02)], 0, 0, 35)[0], at([rect(0, .42, .18, .16, "#3b3e43", .02)], 0, 0, 35)[0]]
def mannequin(): return [circ(0, 0, .17, "#b9a48a", sh=True), ell(0, 0, .24, .13, "#d8c3a2", sw=.012, sh=True), circ(0, 0, .08, "#e6d6ba", sw=.010)]
def kennel(): return [rect(0, 0, 1.1, .9, "#9a6b42", .02, sh=True), line(0, -.45, 0, .45, sw=.03), rect(0, -.42, .4, .1, BLACK, .02)]
def well(r=.9): return [circ(0, 0, r, "#a9a59b", sh=True), circ(0, 0, r * .68, "#25333b"), line(-r, 0, r, 0, s=WAL, sw=.09)]
def pins(): return [circ((i - r / 2) * .30, r * .26, .06, WHITE, s="#b3262e", sw=.02, sh=True) for r in range(4) for i in range(r + 1)]


# ---- upstairs and below
def wallclocks(n=5, gap=.55):
    """clocks of all kinds along a wall, every one at 2:15"""
    q = []; k = random.Random(n)
    for i in range(n):
        x = (i - (n - 1) / 2) * gap; r = k.choice([.11, .14, .17, .20]); h_, m = math.radians(67.5), math.radians(90); q += [circ(x, 0, r, k.choice([DARK, GOLD, BLACK, WAL]), sh=True), circ(x, 0, r * .78, WHITE, sw=.008), line(x, 0, x + r * .4 * math.sin(h_), r * .4 * math.cos(h_), sw=.018), line(x, 0, x + r * .62 * math.sin(m), r * .62 * math.cos(m), sw=.012)]
    return q
def gramophone(): return [rect(0, 0, .5, .5, DARK, .03, sh=True), circ(0, .02, .19, "#15171b"), circ(0, .02, .06, RED, sw=.006), circ(.18, .26, .26, GOLD, sh=True), circ(.18, .26, .17, "#8a6a22", sw=.010), circ(.18, .26, .06, "#2a2010", sw=.006)]
def drums(): return [circ(0, 0, .30, RED, sh=True), circ(0, 0, .25, WHITE, sw=.010), circ(-.42, .16, .17, RED, sh=True), circ(-.42, .16, .14, WHITE, sw=.008), circ(.42, .16, .17, RED, sh=True), circ(.42, .16, .14, WHITE, sw=.008), circ(-.48, -.28, .22, GOLD, sh=True), circ(.50, -.28, .20, GOLD, sh=True), circ(0, -.52, .16, BLACK, sh=True)]
def cello(): return [path("M-.16 -.45 Q-.26 -.2 -.12 -.05 Q-.2 .15 -.10 .28 Q0 .34 .10 .28 Q.2 .15 .12 -.05 Q.26 -.2 .16 -.45 Q0 -.56 -.16 -.45Z", "#9a5a2e", sh=True), rect(0, .45, .05, .55, "#2b1d14", .01, sw=.008), line(-.02, -.3, -.02, .6, sw=.006, s=WHITE), line(.02, -.3, .02, .6, sw=.006, s=WHITE)]
def rocket(): return [circ(0, 0, .42, "#3b3e43", sh=True), poly([(-.36, -.05), (.36, -.05), (.36, .05), (-.36, .05)], "#8d9298"), poly([(-.05, -.36), (.05, -.36), (.05, .36), (-.05, .36)], "#8d9298"), circ(0, 0, .22, WHITE, sh=True), circ(0, 0, .13, "#dfe5e8", sw=.010), circ(0, 0, .04, RED, s="none")]
def robot(): return [rect(0, 0, .52, .34, "#dfe5e8", .12, sh=True), circ(0, .02, .14, "#2b2d31"), rect(-.33, -.06, .10, .32, "#aeb4ba", .04), rect(.33, -.06, .10, .32, "#aeb4ba", .04), line(-.06, -.05, .06, -.05, s="#7fd0e8", sw=.03)]
def screen(l=7.0): return [rect(0, 0, l, .10, "#f4f4f2", 0, sh=True), rect(0, .10, l + .5, .08, "#4a1f27", 0)] + [path(f"M{s * (l / 2 + .05)} .12 q{s * .10} -.10 {s * .20} 0 t{s * .20} 0", s=RED, sw=.07) for s in (-1, 1)]
def planter(w=2.0, d=.55, seed=1): k = random.Random(seed); return [rect(0, 0, w, d, "#8d8a83", .03, sh=True), rect(0, 0, w - .12, d - .12, "#5b4a38", .02, sw=.008)] + [circ(-w / 2 + .16 + i * .2, k.uniform(-.08, .08), k.uniform(.10, .16), k.choice(["#6f9a5d", "#86b06f", "#7aa565", "#a9bd6b"]), s="#3f5a34", sw=.008) for i in range(int((w - .2) / .2))]
def pergola(w=4.0, d=3.0): return [rect(s * w / 2, t * d / 2, .16, .16, DARK, 0, sh=True) for s in (-1, 1) for t in (-1, 1)] + [rect(0, t * d / 2, w + .3, .10, WAL, 0) for t in (-1, 1)] + [rect(-w / 2 + .2 + i * .4, 0, .07, d + .3, WAL, 0, sw=.008, op=.75) for i in range(int(w / .4))]
def balustrade(*p): q = [(p[i], p[i + 1]) for i in range(0, len(p), 2)]; return [line(*p, s=DARK, sw=.085), line(*p, s="#c79f6a", sw=.035)] + [circ(x, y, .09, DARK, sw=.01) for x, y in q]
def rail(*p): return [line(*p, s="#3b3e43", sw=.06)]
def bunk(): return bed(.95, 1.9, "#b9cfc4", "#3b5068", WAL)
def smoke(): return []


def lanes(l=19.2, w=1.06, n=2):
    """bowling: gutters, arrows, pins at +x"""
    q = []
    for i in range(n):
        y = (i - (n - 1) / 2) * 1.72; q += [rect(0, y, l, w + .5, "#6b6f75", 0, sw=.012), rect(0, y, l, w, "#e2c08a", 0, sw=.012)] + [line(-l / 2, y - w / 2 + w * j / 6, l / 2, y - w / 2 + w * j / 6, sw=.006, op=.35) for j in range(1, 6)] + [poly([(-l / 2 + 4.6 + abs(j) * -.22, y + j * .15), (-l / 2 + 4.35 + abs(j) * -.22, y + j * .15 + .05), (-l / 2 + 4.35 + abs(j) * -.22, y + j * .15 - .05)], "#8a4b3a", s="none") for j in (-3, -2, -1, 0, 1, 2, 3)] + [circ(l / 2 - 1.05 + r * .26, y + (j - r / 2) * .30, .065, WHITE, s="#b3262e", sw=.025, sh=True) for r in range(4) for j in range(r + 1)]
    return q
def ballreturn(): return [rect(0, 0, 1.6, .42, "#3b3e43", .15, sh=True)] + [circ(-.55 + i * .27, 0, .11, c, sw=.008) for i, c in enumerate(("#c22f36", "#3b62b0", "#15171b", "#7d3b8c", "#3b9a63"))]
def panel(w=.8): return [rect(0, 0, w, .28, "#8d9298", .01, sh=True), line(0, -.14, 0, .14, sw=.008)] + [circ(-w * .3 + i * w * .2, -.05, .022, c, s="none") for i, c in enumerate(("#54d38a", "#e8cf4a", "#e7443e", "#54d38a"))]
def tank(r=.6): return [circ(0, 0, r, "#6f8fa3", sh=True), circ(0, 0, r * .84, "#86a8bc", sw=.010), circ(r * .3, r * .3, r * .16, "#4a4d52")]
def pump(): return [rect(0, 0, .9, .42, "#4a4d52", .03, sh=True), circ(-.2, 0, .16, "#2f7a9a"), rect(.22, 0, .36, .26, "#b3262e", .03, sw=.008)]
def hooks(l=5.0, n=8, c="#d8cbb4"): return [line(-l / 2, 0, l / 2, 0, s="#7d8186", sw=.05)] + sum([[ell(-l / 2 + l * (i + .5) / n, 0, .13, .27, shade(c, -.04 * (i % 3)), sw=.012, sh=True), circ(-l / 2 + l * (i + .5) / n, 0, .03, "#4a4d52", s="none")] for i in range(n)], [])
def sacks(seed=1): k = random.Random(seed); return [ell(k.uniform(-.5, .5), k.uniform(-.25, .25), .26, .19, k.choice(["#cbb48c", "#bfa67c", "#d6c19c"]), sw=.012, sh=True, rot=k.uniform(0, 90)) for _ in range(6)]
def shrouded(w=1.2, d=.8, seed=1): k = random.Random(seed); return [path(f"M{-w / 2} {-d / 2} q{w * .25} {-.08} {w * .5} 0 t{w * .5} 0 q.08 {d * .3} 0 {d * .5} t0 {d * .5} q{-w * .25} .08 {-w * .5} 0 t{-w * .5} 0 q-.08 {-d * .25} 0 {-d * .5} t0 {-d * .5}Z", "#e9e5da", sh=True)] + [line(k.uniform(-w * .4, w * .4), k.uniform(-d * .4, d * .4), k.uniform(-w * .4, w * .4), k.uniform(-d * .4, d * .4), sw=.008, op=.4) for _ in range(5)]
def bigjar(r=.55): return [rect(0, 0, r * 2.5, r * 2.5, "#4a3326", .04, sh=True), circ(0, 0, r * 1.5, GLOW, s="none", op=.35), circ(0, 0, r, "#cfe6ee", sw=.025, sh=True), circ(0, 0, r * .6, "#ffd98a", s="none", op=.9), circ(0, 0, r * .28, "#fff4cf", s="none")]
def case(w=1.2, d=.6): return [rect(0, 0, w, d, "#3b2b22", .02, sh=True), rect(0, 0, w - .10, d - .10, "#cfe6ee", 0, sw=.012)] + [circ(-w * .28 + i * w * .28, 0, .07, c, s="#6b4a2a", sw=.008) for i, c in enumerate(("#ffd98a", "#9fd3e6", "#ffc46b"))]
def hospital(): return bed(.9, 1.95, "#dfe7ea", "#b9cfd6", "#8d9298")
def gold(): return [rect(-.18 + (i % 3) * .18, -.1 + (i // 3) * .12, .16, .09, "#e2b84f", .01, sw=.008, sh=True) for i in range(6)]
def vaultdoor(): return [circ(0, 0, .85, "#8d9298", sh=True, sw=.025), circ(0, 0, .66, "#aeb4ba", sw=.014), circ(0, 0, .20, STEEL, sw=.014)] + [line(.18 * math.cos(a), .18 * math.sin(a), .5 * math.cos(a), .5 * math.sin(a), sw=.04, s="#4a4d52") for a in [i * math.pi / 3 for i in range(6)]] + [circ(.75 * math.cos(a), .75 * math.sin(a), .045, "#4a4d52", s="none") for a in [i * math.pi / 6 for i in range(12)]]
def solar(w=1.0, d=1.7): return [rect(0, 0, w, d, "#23406b", 0, s="#dfe5e8", sw=.03, sh=True)] + [line(-w / 2, -d / 2 + d * i / 5, w / 2, -d / 2 + d * i / 5, s="#6f8fc0", sw=.012) for i in range(1, 5)] + [line(0, -d / 2, 0, d / 2, s="#6f8fc0", sw=.012)]
