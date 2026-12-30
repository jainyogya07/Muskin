"""em.py FILE.glb OUT.jpg "cx,cy,cz,tx,ty,tz,fov;…" [W] [key]   quick look at a raw glb in Blender: colour pictures of the materials as light, plus a soft lamp (house axes: x, y, z up)"""
import bpy, sys, os, math, numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(__file__)); import glbv
S = "/tmp/claude-0/s/544605272764/scratchpad"; f, out, views = sys.argv[1:4]; W = int(sys.argv[4]) if len(sys.argv) > 4 else 700; key = float(sys.argv[5]) if len(sys.argv) > 5 else .5
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; o, ex, _ = glbv.load(f)
for m, a in o.items():
    P = a["POSITION"].astype(float); me = bpy.data.meshes.new(m); me.from_pydata(np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1).tolist(), [], a["idx"].tolist()); uv = me.uv_layers.new(); U = a["TEXCOORD_0"].astype(float); uv.data.foreach_set("uv", np.stack([U[:, 0], 1 - U[:, 1]], 1)[a["idx"].ravel()].astype(np.float32).ravel()); ob = bpy.data.objects.new(m, me); sc.collection.objects.link(ob); mt = bpy.data.materials.new(m); mt.use_nodes = True; nt = mt.node_tree; b = nt.nodes["Principled BSDF"]; t = f"{S}/tex/{m.rstrip(chr(43))}_a.png"; me.materials.append(mt)
    for p in me.polygons: p.use_smooth = True
    if "NORMAL" in a: N = a["NORMAL"].astype(float); me.normals_split_custom_set_from_vertices(np.stack([N[:, 0], -N[:, 2], N[:, 1]], 1).tolist())
    if os.path.exists(t): i = nt.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(t); i.image.alpha_mode = "CHANNEL_PACKED"; nt.links.new(i.outputs["Color"], b.inputs["Base Color"]); nt.links.new(i.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = float(os.environ.get("EM", .8))
    else: h = abs(hash(m)) % 100 / 100; b.inputs["Base Color"].default_value = (.25 + .5 * h, .3, .7 - .5 * h, 1)
    b.inputs["Roughness"].default_value = .7
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes["Background"].inputs[0].default_value = (.05, .06, .08, 1); wd.node_tree.nodes["Background"].inputs[1].default_value = key
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; sc.render.engine = "CYCLES"; sc.cycles.samples = int(os.environ.get("SPP", 12)); sc.cycles.use_denoising = True; sc.render.resolution_x = W; sc.render.resolution_y = int(os.environ.get("HH", W)); sc.view_settings.view_transform = "Standard"; fs = []
for i, v in enumerate(views.split(";")):
    q = [float(x) for x in v.split(",")]; cam.location = q[:3]; cam.rotation_euler = (Vector(q[3:6]) - Vector(q[:3])).to_track_quat("-Z", "Y").to_euler(); cam.data.angle = math.radians(q[6]); cam.data.clip_start = .01; cam.data.clip_end = 500; l = bpy.data.lights.get("k") or bpy.data.lights.new("k", "SUN"); l.energy = key * 3
    if "k" not in bpy.data.objects: bpy.context.scene.collection.objects.link(bpy.data.objects.new("k", l)); bpy.data.objects["k"].rotation_euler = (math.radians(55), 0, math.radians(-30))
    fs.append(f"/tmp/em_{os.getpid()}_{i}.png"); sc.render.filepath = fs[-1]; bpy.ops.render.render(write_still=True)
from PIL import Image
im = [Image.open(x).convert("RGB") for x in fs]; w = Image.new("RGB", (sum(i.width for i in im), im[0].height)); x = 0
for i in im: w.paste(i, (x, 0)); x += i.width
w.save(out, quality=90); [os.remove(x) for x in fs]; print(out, w.size)
