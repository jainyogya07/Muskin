"""python treecards.py [hedge]   pictures of the real trees (flora.py) on cards for the far woods: treecard_a/_n/_r, 2 x 2 cells: 0 oak, 1 dead tree, 2 pine, 3 oak that loses its leaves. Cell = 1.1 x 1 tree heights, trunk in the middle of the lower edge.
hedge: a tile of 1.1 m, the inside of a clipped hedge: real bush twigs behind each other, dark between them"""
import os, sys
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import bpy, numpy as np
from PIL import Image
import scipy.ndimage as nd
from kit import *
import flora as FL
T_ = os.environ["TEXDIR"]; C = 1024; mm = np.linalg.norm


def material(m, mode):
    mt = bpy.data.materials.new(m + mode); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); L = nt.links.new; n = lambda t, **k: (lambda q: [setattr(q, a, b) for a, b in k.items()] and q or q)(nt.nodes.new(t)); out = n("ShaderNodeOutputMaterial"); im = n("ShaderNodeTexImage"); im.image = bpy.data.images.load(f"{T_}/{m}_a.png", check_existing=True)
    if mode == "c": s = n("ShaderNodeBsdfDiffuse"); L(im.outputs[0], s.inputs[0])
    else:
        s = n("ShaderNodeEmission"); g = n("ShaderNodeNewGeometry"); d = [n("ShaderNodeVectorMath") for _ in range(3)]; cb = n("ShaderNodeCombineXYZ")
        for q, ax in zip(d, ((1, 0, 0), (0, 0, 1), (0, -1, 0))): q.operation = "DOT_PRODUCT"; q.inputs[1].default_value = ax; L(g.outputs["Normal"], q.inputs[0]); L(q.outputs["Value"], cb.inputs["XYZ".index("XYZ"[d.index(q)])])
        a = n("ShaderNodeVectorMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = (.5, .5, .5); a.inputs[2].default_value = (.5, .5, .5); L(cb.outputs[0], a.inputs[0]); L(a.outputs[0], s.inputs[0])
    if m.startswith("lf_"): t = n("ShaderNodeBsdfTransparent"); mx = n("ShaderNodeMixShader"); mh = n("ShaderNodeMath"); mh.operation = "GREATER_THAN"; mh.inputs[1].default_value = .42; L(im.outputs[1], mh.inputs[0]); L(mh.outputs[0], mx.inputs[0]); L(t.outputs[0], mx.inputs[1]); L(s.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0])
    else: L(s.outputs[0], out.inputs[0])
    return mt


def shoot(parts, mode, path, h):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 40 if mode == "c" else 12; sc.cycles.use_denoising = False; sc.cycles.transparent_max_bounces = 40; sc.cycles.max_bounces = sc.cycles.diffuse_bounces = 2; sc.render.threads_mode = "FIXED"; sc.render.threads = int(os.environ.get("THREADS", 2)); sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = C; sc.view_settings.view_transform = "Standard" if mode == "c" else "Raw"; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"; sc.render.image_settings.color_depth = "8"; sc.render.filepath = path; sc.cycles.pixel_filter_type = "BLACKMAN_HARRIS"; sc.cycles.filter_width = 1.1
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.35
    for g in parts:
        for m in sorted(set(g.M)):
            f = g.F[g.M == m]; u, i = np.unique(f, return_inverse=True); i = i.reshape(-1, 3); me = bpy.data.meshes.new(m); me.from_pydata(g.V[u].astype(float).tolist(), [], i.tolist()); uv = me.uv_layers.new(); uv.data.foreach_set("uv", g.UV[u][i.ravel()].astype(np.float32).ravel()); me.materials.append(material(m, mode)); me.polygons.foreach_set("use_smooth", np.ones(len(i), bool)); me.update()
            if getattr(g, "N", None) is not None: me.normals_split_custom_set_from_vertices(g.N[u].astype(float).tolist())
            o = bpy.data.objects.new(m, me); sc.collection.objects.link(o)
    cd = bpy.data.cameras.new("c"); cd.type = "ORTHO"; cd.ortho_scale = h * 1.1; cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); cam.location = (0, -60, h * .55); cam.rotation_euler = (np.pi / 2, 0, 0); cd.clip_end = 200; sc.camera = cam; bpy.ops.render.render(write_still=True); return np.asarray(Image.open(path).convert("RGBA"), np.float32) / 255


def bleed(a, al, n=48):
    """colour runs out under the cut-out so that no dark rim appears in the mip levels"""
    w = (al > .5).astype(np.float32); c = a * w[..., None]
    for s in (1.5, 4, 12, 40):
        b = nd.gaussian_filter(w, s); q = np.stack([nd.gaussian_filter(c[..., k], s) for k in range(3)], -1) / np.maximum(b, 1e-5)[..., None]; m = (w < .5) & (b > 1e-3); a = np.where(m[..., None], q, a); c = np.where(m[..., None], q, c); w = np.where(m, 1, w)
    return a


def hedge(n=560, seed=5):
    r = np.random.default_rng(seed); T = 1.1; dep = r.random(n) ** 1.3; p = np.stack([r.uniform(-T / 2, T / 2, n), .03 + dep * .30, r.uniform(0, T, n)], 1); a = r.uniform(0, 2 * np.pi, n); d = np.stack([np.cos(a) * .75, -r.uniform(.35, 1.1, n), np.sin(a) * .75 + .22], 1); d /= mm(d, axis=1)[:, None]; x = np.cross(d, np.array([0, -1, 0]) + r.normal(0, .55, (n, 3))); x /= mm(x, axis=1)[:, None]; s = r.uniform(.17, .30, n)[:, None]; u = np.array([(.01, .54, .49, .98), (.51, .50, .99, .975), (.53, .01, .96, .48), (.015, .01, .47, .44)])[r.integers(0, 4, n)]; P0 = p - d * s * .5; V = np.stack([P0 - x * s * .5, P0 + x * s * .5, P0 + x * s * .5 + d * s, P0 - x * s * .5 + d * s], 1).reshape(-1, 3); U = np.stack([u[:, [0, 1]], u[:, [2, 1]], u[:, [2, 3]], u[:, [0, 3]]], 1).reshape(-1, 2); F = (np.arange(n)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3); nn = np.cross(x, d); nn *= -np.sign(nn[:, 1:2]); G_ = []
    for i in (-1, 0, 1):
        for j in (-1, 0, 1): g = Geo(V + [i * T, 0, j * T], F, U, "lf_bush", 180); g.N = np.repeat(nn, 4, 0).astype(np.float32); G_.append(g)
    back = quad([-2, .36, -1], [2, .36, -1], [2, .36, 3], [-2, .36, 3], "bk_oak", 6, 6); return [merge(G_), back]


def tile_hedge():
    global C
    C = 1024; tmp = os.environ.get("TMPDIR", "/tmp/claude-0/s/544605272764/scratchpad/work/lead/pic"); ps = hedge(); c = shoot(ps, "c", f"{tmp}/_tc.png", 1.)[..., :3]; n = shoot(ps, "n", f"{tmp}/_tc.png", 1.)[..., :3]; q = n * 2 - 1; q[..., :2] *= .5; q[..., 2] = np.maximum(q[..., 2], .35); q /= np.linalg.norm(q, axis=-1, keepdims=True); lum = nd.gaussian_filter((c ** 2.2) @ [.2126, .7152, .0722], 9, mode="wrap"); o = np.clip(lum / np.percentile(lum, 85), .12, 1) ** .6; im = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); print("hedge mean", c.mean((0, 1)).round(3)); im(c).save(f"{T_}/hedge_a.png"); im(q * .5 + .5).save(f"{T_}/hedge_n.png"); im(np.stack([o, np.full(o.shape, .80), 0 * o], -1)).save(f"{T_}/hedge_r.png")


if __name__ == "__main__" and "hedge" in sys.argv[1:]: tile_hedge()
elif __name__ == "__main__":
    A = np.zeros((2 * C, 2 * C, 4), np.float32); NN = np.full((2 * C, 2 * C, 3), .5, np.float32); NN[..., 2] = 1; tmp = os.environ.get("TMPDIR", "/tmp/claude-0/s/544605272764/scratchpad/work/lead/pic")
    trees = [FL.oak(0, 4, 1., 0.), FL.dead(11, 10.5, .30), FL.pine(0, 3, 1., 0.), FL.oak(0, 23, 1., .45)]
    for k, ps in enumerate(trees):
        ps = [p for p in ps if p is not None]; V = np.concatenate([p.V for p in ps]); h = float(V[:, 2].max()) * 1.01; h = max(h, float(np.abs(V[:, 0]).max()) / .54); c = shoot(ps, "c", f"{tmp}/_tc.png", h); n = shoot(ps, "n", f"{tmp}/_tc.png", h); al = c[..., 3]; rgb = c[..., :3]; print(k, "h", round(h, 2), "cover", round(float((al > .45).mean()), 3), "mean", (rgb[al > .5].mean(0)).round(3), flush=True)
        y, x = C * (k // 2), C * (k % 2); A[y:y + C, x:x + C, :3] = bleed(rgb, al); A[y:y + C, x:x + C, 3] = al; NN[y:y + C, x:x + C] = bleed(n[..., :3], al)
    q = NN * 2 - 1; q[..., 2] = np.maximum(q[..., 2], .25); q /= np.linalg.norm(q, axis=-1, keepdims=True); im = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); im(A).save(f"{T_}/treecard_a.png"); im(q * .5 + .5).save(f"{T_}/treecard_n.png"); im(np.stack([np.ones((2 * C, 2 * C)), np.full((2 * C, 2 * C), .82), np.zeros((2 * C, 2 * C))], -1)).save(f"{T_}/treecard_r.png")
