import sys; sys.path.insert(0,'/home/user/Muskin/tools/art'); sys.argv=['x','/tmp']
import collections, numpy as np, bigcar as G
for f in (G.crown,G.face,G.drum,G.pole,G.deck,G.horses,G.tyre,G.limbs,G.dangling):
    k=len(G.PART); f(); n=[len(p[0].F) for p in G.PART[k:]]; h=collections.Counter()
    for q in n: h[q]+=q
    print(f.__name__, sum(n), len(n), [(a,b//a) for a,b in h.most_common(9)])
