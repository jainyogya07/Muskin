import sys, os; sys.path.insert(0, "/home/user/Muskin/tools/art")
import bpy, numpy as np, math, human as H, wear as WR
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.threads_mode = "FIXED"; sc.render.threads = 4; sc.view_settings.view_transform = "Standard"
w = sc.world = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.6, .6, .62, 1)
def mat(tex, col=(.42, .27, .19)):
    m = bpy.data.materials.new("m"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .5
    if tex: i = nt.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(tex); nt.links.new(i.outputs[0], b.inputs["Base Color"])
    return m
h = H.Human(gender=1, age=35, seed=6, expr=False)
for i, n in enumerate(["shoes_shoes0%d" % k for k in range(1, 7)]):
    d = WR.soup(WR.wear(h, n)); V = d["V"].copy(); print(n, len(d["F"]), d["tex"])
    me = bpy.data.meshes.new("x"); me.from_pydata((V + [(i % 3) * .5, 0, -(i // 3) * .42]).tolist(), [], d["F"].tolist()); me.update(); u = me.uv_layers.new(name="u"); u.data.foreach_set("uv", d["UV"][d["F"]].astype(np.float32).ravel()); me.materials.append(mat(d["tex"].get("diffuse"))); me.shade_smooth(); sc.collection.objects.link(bpy.data.objects.new("x", me))
l = bpy.data.lights.new("s", "SUN"); l.energy = 3; o = bpy.data.objects.new("s", l); o.rotation_euler = (math.radians(50), 0, math.radians(150)); sc.collection.objects.link(o); cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co; cam.ortho_scale = 1.55; t = Vector((.5, .03, -.16)); co.location = t + Vector((2.2, 4, 2.6)); co.rotation_euler = (t - co.location).to_track_quat("-Z", "Y").to_euler(); sc.render.resolution_x, sc.render.resolution_y = 1400, 900; sc.render.filepath = L = sys.argv[1]; sc.render.image_settings.file_format = "JPEG"; bpy.ops.render.render(write_still=True)
