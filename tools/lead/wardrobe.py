"""all clothes on two bodies, one picture"""
import sys, glob, os; sys.path.insert(0, "/home/user/Muskin/tools/art")
import bpy, numpy as np, math, human as H, wear as WR, mh
from mathutils import Vector
names = sys.argv[2].split(",") if len(sys.argv) > 2 else sorted(os.path.basename(f)[:-5] for f in glob.glob(mh.ROOT + "proxies/outfit_*.pack")); cols = int(os.environ.get("COLS", 9)); age = float(os.environ.get("AGE", 35)); hgt = float(os.environ.get("HGT", 0)); back = "BACK" in os.environ
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 20; sc.cycles.use_denoising = True; sc.render.threads_mode = "FIXED"; sc.render.threads = 4; sc.view_settings.view_transform = "Standard"
w = sc.world = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.5, .5, .52, 1)
def mat(tex, col=(.42, .27, .19)):
    m = bpy.data.materials.new("m"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .7
    if tex: i = nt.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(tex); nt.links.new(i.outputs[0], b.inputs["Base Color"]); nt.links.new(i.outputs[1], b.inputs["Alpha"])
    else: b.inputs["Base Color"].default_value = (*col, 1)
    return m
def obj(V, F, UV, m, x, y):
    me = bpy.data.meshes.new("x"); me.from_pydata((V + [x, y, 0]).tolist(), [], F.tolist()); me.update(); 
    if UV is not None: u = me.uv_layers.new(name="u"); u.data.foreach_set("uv", UV[F].astype(np.float32).ravel())
    me.materials.append(m); me.shade_smooth(); sc.collection.objects.link(bpy.data.objects.new("x", me))
B = {}
for g in (0, 1): B[g] = H.Human(gender=g, age=age, seed=5 + g, height=hgt or None, expr=False)
sk = mat(None); rows = -(-len(names) // cols)
HEAD = "HEAD" in os.environ; DX, DZ_ = (.46, .62) if HEAD else (1.0, 2.1)
for i, n in enumerate(names):
    g = 0 if ("female" in n or "dress" in n or "kimono" in n or "hair_" in n and "short" not in n) else 1; h = B[g]; x, y = (i % cols) * DX, -(i // cols) * 0; z = -(i // cols) * DZ_ - (h.J["head"][2] if HEAD else 0); d = WR.soup(WR.wear(h, n)); hid = np.zeros(19158, bool); hid[WR.wear(h, n)["hide"]] = 1; b = h.pick("body"); F = b.F; F = F[~hid[b.src[F]].all(1)] if b.src.max() < 19158 else F; F = F[(b.V[F][..., 2] > h.J["neck"][2] - .06).all(1) & (np.abs(b.V[F][..., 0]) < .19).all(1)] if HEAD else F; s = np.array([-1, -1, 1]) if back else 1
    obj(b.V * s + [0, 0, z], F, None, sk, x, 0); obj(d["V"] * s + [0, 0, z], d["F"], d["UV"], mat(d["tex"].get("diffuse")), x, 0); print(n, len(d["F"]), d["tex"].get("diffuse", "-").split("/")[-1], flush=True)
l = bpy.data.lights.new("s", "SUN"); l.energy = 3; o = bpy.data.objects.new("s", l); o.rotation_euler = (math.radians(50), 0, math.radians(180 - 30)); sc.collection.objects.link(o); cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co; W_, H_ = cols * DX, rows * DZ_; cam.ortho_scale = max(W_, H_); co.location = ((cols - 1) * DX / 2, 8, (-.02 if HEAD else .92) - (rows - 1) * DZ_ / 2); d = Vector((0, -1, 0)); co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); k = float(os.environ.get("PX", 230)); sc.render.resolution_x, sc.render.resolution_y = int(W_ * k), int(H_ * k); sc.render.filepath = sys.argv[1]; sc.render.image_settings.file_format = "JPEG"; bpy.ops.render.render(write_still=True)
