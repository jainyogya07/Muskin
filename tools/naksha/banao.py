"""python banao.py OUTDIR   all sheets as SVG in OUTDIR (then shot.cjs makes pictures and the PDF)"""
import sys, os
import sheet, neeche as N, upar as U, tehkhana as T, sthal as D
from pen import *
from soch import IDEA, RAAZ

out = sys.argv[1]; os.makedirs(out, exist_ok=True); num = lambda c: int(c[1:])
def size(g, sub): return sub.split(",")[0].replace(" m", "") if sub and "×" in sub else sheet.size_of(g).replace(" m", "") if g[0] != "o" else ""
def key(rows): r = [(c, n.replace("|", " "), size(g, sub), dict(x="n").get(s, s)) for c, n, g, f, s, lab, sub in rows if c]; return sorted(r, key=lambda q: num(q[0]))
def save(n, svg): open(f"{out}/{n}.svg", "w").write(svg); print(n)
R = [(c, n, "", "h") for c, n, a, b in RAAZ]; area = lambda rows: sum(geom(r[2]).area for r in rows)
g_all, u_all, t_all = N.ROOMS + N.SPA + N.GLASSROOMS + N.OUT, U.ROOMS + U.OUT, T.ROOMS

P, F = sheet.sthal(); save("1_poori_property", page(P, (-50, -36, 56, 71), "2:15 AM · Poori property", "Upar se poora ghar. Hara number: game mein ban chuka. Sunehra: naya.", 3000, None, None, right=("104 × 96 m, lagbhag 2.5 acre", "main gate neeche, highway par"), kinds="bn", k=1.25, bar=20, step=5, codes=("S1", "S8", ""), new="naya"))
def floor(tag, fn, name, sub, rows, view, zooms, right, secrets, codes):
    P, F = fn("full"); b = F.bounds; right = (*right, f"ghar {b[2] - b[0]:.0f} × {b[3] - b[1]:.0f} m"); save(tag, page(P, view, "2:15 AM · " + name, sub, 4400, None, key(rows) + [q for q in R if q[0] in secrets], 5, right, k=1.55, codes=codes)); P, F = fn("zoom")
    for n, v, t, s, w in zooms: save(f"{tag[0]}{n}", page(P, v, t, s, w, F, None, k=w / 1800, kinds="bnh", bar=4 if v[2] - v[0] < 24 else 6, codes=codes))
n = lambda rows: len([1 for r in rows if r[0]])
floor("2_neeche_ka_floor", sheet.neeche, "Neeche ka floor", "Ground floor. Main darwaza neeche beech mein.", g_all, (-32, -9.2, 52.6, 37), [
    ("a_left_wing", (-30.8, -4.2, -9.0, 20), "Left wing: library", "Neeche ka floor. Library, bathroom, dressing, tehkhane ki seedhi.", 1800), ("b_muskin", (-15, -4.4, 3.0, 19.6), "Muskin ke kamre aur hall", "Neeche ka floor. Bedroom, bathroom, dressing, cloakroom.", 1800), ("c_drawing_room", (1.0, -1.65, 20.2, 19.2), "Drawing room aur gallery", "Neeche ka floor. Beech ka hissa.", 1800), ("d_dining_kitchen", (1.4, 13.6, 24.2, 34), "Dining aur kitchen", "Neeche ka floor. Ghar ke peeche.", 1900), ("e_right_wing", (12.8, -1.6, 42.6, 16.4), "Right wing: study se garage tak", "Neeche ka floor. Study, Dadi ka kamra, modern baithak, garage.", 2700), ("f_pool_spa", (19.2, 11.8, 42.6, 34.4), "Pool, spa aur gym", "Neeche ka floor. Ghar ka modern hissa.", 1900)],
    (f"{n(g_all)} kamre, {area(N.ROOMS + N.SPA + N.GLASSROOMS):.0f} m² andar", "6 bathroom / toilet"), ("R1", "R2", "R3", "R4", "R5", "R6"), ("G1", "G5", "R1"))
floor("3_upar_ka_floor", sheet.upar, "Upar ka floor", "First floor, 5.25 m upar.", u_all, (-31.6, -4.6, 43, 33), [
    ("a_cinema_bachche", (-15.6, -4.2, 2.8, 20.6), "Cinema aur bachchon ka kamra", "Upar ka floor, left.", 1800), ("b_suite_studio", (1.4, -.8, 20.6, 32.4), "Owner ka suite, studio, games room", "Upar ka floor, beech.", 1800), ("c_guest_roof", (12.8, -.6, 42.6, 13.8), "Guest suites, office, roof garden", "Upar ka floor, right.", 2700)],
    (f"{n(u_all)} kamre, {area(U.ROOMS) - 96:.0f} m² andar", "5 bathroom"), ("R4", "R7"), ("U1", "U6", "R7"))
floor("4_tehkhana", sheet.tehkhana, "Tehkhana", "Basement, 3.9 m neeche. Chapel aur bhi neeche. Tooti line: upar ka ghar.", t_all, (-31.6, -4.6, 43, 33), [
    ("a_chapel_museum", (-29.4, -3.8, 2.8, 18.6), "Chapel, dhobi ghar, wine cellar", "Tehkhana, left.", 2700), ("b_museum_bhatti", (1.4, -1.2, 20.2, 32), "Yaadon ka museum aur bhatti", "Tehkhana, beech.", 1800), ("c_bowling_aqua", (12.6, -.4, 40.6, 25.4), "Bowling, control room, aqua lounge", "Tehkhana, right.", 2500)],
    (f"{n(t_all)} kamre, {area(T.ROOMS):.0f} m²", "2 toilet"), ("R8", "R9"), ("T1", "T2", "R8"))
rows = lambda r, st: [(c, nm, s + (" m" if s else ""), z, *IDEA[c]) for c, nm, s, z in key(r) if z in st and c in IDEA]
say = "Kaala: din mein kya hai. Laal: raat mein kya ho sakta hai (idea)."; two = lambda r: (r[:(len(r) + 1) // 2], r[(len(r) + 1) // 2:])
for i, q in enumerate(two(rows(g_all, "n"))): save(f"5a_naye_kamre_neeche_{i + 1}", listing(f"Naye kamre: neeche {i + 1}/2", say, [("", q)]))
for i, q in enumerate(two(rows(u_all, "n"))): save(f"5b_naye_kamre_upar_{i + 1}", listing(f"Naye kamre: upar {i + 1}/2", say, [("", q)]))
save("5c_naye_kamre_tehkhana", listing("Naye kamre: tehkhana", say, [("", rows(t_all, "n"))]))
save("5d_bahar_aur_raaz", listing("Bahar aur raaz", say, [("Bahar: naya", [(c, nm.replace("|", " "), "", s, *IDEA[c]) for c, nm, s, x, y, z, sub in D.PLACES if s == "n"]), ("Chhupe raaste", [(c, nm, "", "h", a[0].upper() + a[1:] + ". " + b, "") for c, nm, a, b in RAAZ])]))
