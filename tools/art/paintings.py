"""Real old oil paintings for the walls: Smithsonian American Art Museum, public domain (CC0). See CREDITS.md.
    python paintings.py            fetches the pictures and writes the sheets art1, art2 and paintings.json (place on the sheet, width / height, who, when)
    framed("mill", 1.0, style)     picture with a carved gold frame, faces +Z, back at z=0; canvas("mill", 1.0) = only the picture"""
import json, os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); TEX = os.environ.get("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex"); SRC = os.environ.get("PAINT", "/tmp/claude-0/s/544605272764/scratchpad/dl/npmq/saam/full"); URL = "https://smithsonian-open-access.s3-us-west-2.amazonaws.com/media/saam/"
P = dict(mill=("SAAM-1976.30_1", "Mill on a Torrent", "Hermann Herzog", "1871", 1, .95), sea=("SAAM-1925.12.2_1", "The Sea", "Edward Moran", "1870", 1, 1.0), ship=("SAAM-1982.1.33_1", "Sailing Ship, off Coast of Maine", "William E. Norton", "1876", 1, .8), oysters=("SAAM-1952.13.83A_1", "Still Life with Fruit, Oysters, and Wine", "Everhart Kuhn", "ca. 1865", 1, .8),
         moon=("SAAM-1909.7.71_1", "Sheepyard, Moonlight", "Horatio Walker", "1906", 1, .8), horseman=("SAAM-1994.120_1", "The Headless Horseman Pursuing Ichabod Crane", "John Quidor", "1858", 1, 1.05), twilight=("SAAM-1992.35_1", "Edge of the Forest, Twilight", "Charles H. Davis", "ca. 1890", 1, .8), eagle=("SAAM-1994.121_2", "Washington Sea Eagle", "John James Audubon", "ca. 1836-1839", 1, .7), sleep=("SAAM-1988.7_1", "Night and Her Daughter Sleep", "Mary L. Macomber", "1902", 1, .85),
         grapes=("SAAM-1981.114_1", "Still Life with Fruit", "Severin Roesen", "1852", 2, .9), storm=("SAAM-1983.95.88_2", "The Storm", "Edward Mitchell Bannister", "1881", 2, .8), wood=("SAAM-1973.155_1", "Forest Interior with Stream", "John Frederick Kensett", "ca. 1860-1870", 2, .7), castle=("SAAM-1986.65.116_1", "Landscape with Castles and Deer", "M. A. Hall", "1875", 2, .85), winter=("SAAM-1978.124_1", "Winter Scene in New Haven, Connecticut", "George Henry Durrie", "ca. 1858", 2, .85), interior=("SAAM-1982.46_1", "De Forest Interior", "Walter L. Palmer", "1878", 2, .8),
         champagne=("SAAM-1983.69_1", "Still Life with Fruit and Champagne", "Helen Searle", "1869", 2, .75), coach=("SAAM-1958.9.1_1", "Landscape with Stagecoach", "Henry Boese", "1856", 2, .85), rocks=("SAAM-1976.118_1", "Castle Rock, Marblehead", "Alfred Thompson Bricher", "1878", 2, .8), lane=("SAAM-1913.3.3_2", "Twilight after the Rain", "Norwood MacGilvary", "1906", 2, .7))


def make(S=2048, pad=6):
    import io, urllib.request; from PIL import Image; from scipy import ndimage as nd; import texlib as T
    Image.MAX_IMAGE_PIXELS = None; os.makedirs(SRC, exist_ok=True); out = {}
    for sh in (1, 2):
        it = {}
        for k, (i, *_, s, f) in P.items():
            if s != sh: continue
            p = f"{SRC}/{i}.jpg"
            if not os.path.exists(p): im = Image.open(io.BytesIO(urllib.request.urlopen(URL + i + ".jpg", timeout=110).read())); im.draft("RGB", (2400, 2400)); im = im.convert("RGB"); im.thumbnail((2400, 2400), Image.LANCZOS); im.save(p, quality=95)
            im = Image.open(p).convert("RGB"); w, h = im.size; c = .018 * w; it[k] = im.crop((int(c), int(c), int(w - c), int(h - c)))
        def pack(q):
            R = sorted(((k, int(P[k][5] * q * (1 if im.width > im.height else im.width / im.height) + .5), int(P[k][5] * q * (im.height / im.width if im.width > im.height else 1) + .5)) for k, im in it.items()), key=lambda r: -r[2]); L = []; y = 0; at = {}      # shelves
            for k, w, h in R:
                w += 2 * pad; h += 2 * pad
                for l in L:
                    if l[1] + w <= S and h <= l[2]: at[k] = (l[1], l[0], w, h); l[1] += w; break
                else:
                    if y + h > S or w > S: return None
                    L.append([y, w, h]); at[k] = (0, y, w, h); y += h
            return at
        q = 1400
        while pack(q) is None: q -= 6
        at = pack(q); A = np.zeros((S, S, 3), np.float32) + .1
        for k, (x, y, w, h) in at.items(): a = np.asarray(it[k].resize((w - 2 * pad, h - 2 * pad), Image.LANCZOS), np.float32) / 255; A[y:y + h, x:x + w] = np.pad(a, ((pad, pad), (pad, pad), (0, 0)), "edge"); out[k] = dict(sheet=f"art{sh}", uv=[(x + pad) / S, 1 - (y + h - pad) / S, (x + w - pad) / S, 1 - (y + pad) / S], ratio=round((w - 2 * pad) / (h - 2 * pad), 4), id=P[k][0], title=P[k][1], by=P[k][2], date=P[k][3])
        l = A @ np.array([.30, .59, .11], np.float32); yy, xx = np.mgrid[0:S, 0:S]; weave = np.sin(xx * 2.1) * .5 + np.sin(yy * 2.1) * .5; up = lambda n: np.asarray(Image.fromarray(n.astype(np.float32)).resize((S, S), Image.BICUBIC)) if n.shape[0] != S else n; cr = up(T.voronoi(5 + sh, 2600)[0]); cr = cr[..., 1] - cr[..., 0] if cr.ndim == 3 else cr
        H = (l - nd.gaussian_filter(l, 5)) * 1.5 + weave * .035 * (1 - l); n = T.normal(H.astype(np.float32), 1.6); sv = lambda q, m: Image.fromarray((np.clip(q, 0, 1) * 255 + .5).astype(np.uint8)).save(f"{TEX}/art{sh}_{m}.png", compress_level=1); d = up(T.n01(40 + sh, 3, 300, 1.4))
        sv(A, "a"); sv(n if n.min() >= 0 else n * .5 + .5, "n"); sv(np.stack([np.ones_like(l), .34 + .22 * d + .10 * np.clip(l, 0, 1), np.zeros_like(l)], -1), "r"); print(f"art{sh}", len(at), "pictures, long side", q, flush=True)
    json.dump(out, open(HERE + "/paintings.json", "w"), indent=0, ensure_ascii=False)


def canvas(key, w, z=.018, n=6):
    from kit import quad
    d = json.load(open(HERE + "/paintings.json"))[key]; h = w / d["ratio"]; u0, v0, u1, v1 = d["uv"]; e = .008; g = quad([-w / 2 - e, -h / 2 - e, z], [w / 2 + e, -h / 2 - e, z], [w / 2 + e, h / 2 + e, z], [-w / 2 - e, h / 2 + e, z], d["sheet"], n, max(2, int(n * h / w))); g.UV = np.stack([u0 + (u1 - u0) * np.clip(g.V[:, 0] / w + .5, 0, 1), v0 + (v1 - v0) * np.clip(g.V[:, 1] / h + .5, 0, 1)], -1).astype(np.float32); return g


def framed(key, w, style=0, step=.02, seed=0, z=.018, **k):
    """w = width of the painting without its frame"""
    import props_hall as PH; from kit import merge
    h = w / json.load(open(HERE + "/paintings.json"))[key]["ratio"]; return merge([PH.frame(w, h, style, step=step, seed=seed, **k), canvas(key, w, z)])


if __name__ == "__main__": make()
