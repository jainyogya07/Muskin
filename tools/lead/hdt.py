import sys, os; sys.path[:0] = ["/home/user/Muskin/tools/art"]
import numpy as np, people as P, cast, tailor as T, human as H
L = "/tmp/claude-0/s/544605272764/scratchpad/work/lead/ppl/hd"; os.makedirs(L, exist_ok=True); Q = cast.WHO["nurse"]; h = H.Human(**Q["h"]); hr = P.hair_piece(h, "rehmanpolanski_hair_bun_brown"); J = h.J; V = hr.V - J["head"]
print("head joint", J["head"].round(3), "hair box rel", V.min(0).round(3), V.max(0).round(3), "top of hair at y", V[V[:, 2].argmax()].round(3)); m = np.abs(V[:, 0]) < .012
for y in np.arange(.10, -.14, -.02): q = V[m & (np.abs(V[:, 1] - y) < .011)]; print(f"  y {y:+.2f}  top z {q[:, 2].max() if len(q) else 0:.3f}")
def mk(c0, tilt, high):
    def f(h, D): cast.cap(h, D, hr.V, cast.band_(T.cotton((.6, .6, .55))), np.array([0, J["head"][1] + c0[0], J["head"][2] + c0[1]]), tilt=tilt, high=high)
    return f
C = [((-.034, .124), 16, .050), ((-.028, .128), 10, .046), ((-.040, .118), 22, .054)]
for i, (c0, tl, hi) in enumerate(C): P.build(f"t{i}", {**Q, "dress": mk(c0, tl, hi), "stockings": None, "tris": dict(head=5200, eye=420, teeth=1100, hand=300, limb=400)}, L, False)
