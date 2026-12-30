"""heads side by side: python fv.py OUT base-args-json variant-json…   (each variant updates the args of H.Human)"""
import sys, json; sys.path[:0] = ["/home/user/Muskin/tools/art", "/tmp/claude-0/s/544605272764/scratchpad/work/lead"]
import bpy, numpy as np, human as H, hv
out, base, *var = sys.argv[1:]; base = json.loads(base); parts = []; n = len(var)
for i, v in enumerate(var):
    v = json.loads(v); h = H.Human(**{**base, **v}); m = h.pick("body"); q = np.where(m.Q < 0, m.Q[:, :1], m.Q); z = h.J["head"]; keep = m.V[q].mean(1)[:, 2] > z[2] - .10; m = m.sub(keep); F = m.tri() if hasattr(m, "tri") else np.concatenate([m.Q[:, :3], m.Q[m.Q[:, 3] >= 0][:, [0, 2, 3]]]); C = np.tile([.42, .24, .16], (len(m.V), 1)); x = ((i % 4) - 1.5) * .27; y = -(i // 4) * .0; dz = -(i // 4) * .33
    ey = h.pick("eye") if hasattr(h, "pick") else None
    for g, col in ((m, None), (ey, (.75, .72, .68))):
        if g is None or not len(g.V): continue
        Fq = np.concatenate([g.Q[:, :3], g.Q[g.Q[:, 3] >= 0][:, [0, 2, 3]]]); A = np.radians(18 if i % 2 else -0); V = g.V - z; R = np.array([[np.cos(A), -np.sin(A), 0], [np.sin(A), np.cos(A), 0], [0, 0, 1]]); parts.append((V @ R.T + [x, 0, dz], Fq, C if col is None else np.tile(col, (len(V), 1))))
rows = (n + 3) // 4; hv.render(parts, [((0, 2.6, .10 - .165 * (rows - 1)), (0, 0, .04 - .165 * (rows - 1)), 24 if rows > 1 else 23)], out, size=(1200, 330 * rows), spp=24, cols=1)
