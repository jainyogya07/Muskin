"""python scanlook.py OUT.png COLS ID[@yaw] ...   studio picture of scanned models (Cycles), to choose them and to find their front"""
import os, bpy, sys, json, numpy as np, math
from mathutils import Vector
S = "/tmp/claude-0/s/544605272764/scratchpad/scan/m/"; out, cols = sys.argv[1], int(sys.argv[2]); ids = sys.argv[3:]; W = int(os.environ.get("W", "420"))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = int(os.environ.get("SPP", "40")); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.render.threads_mode = "FIXED"; sc.render.threads = int(os.environ.get("THREADS", "3")); sc.view_settings.view_transform = "AgX"
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.55, .58, .62, 1); sc.world.node_tree.nodes["Background"].inputs[1].default_value = .55
def build(i, yaw):
    d = json.load(open(S + i + "/m.json")); b = open(S + i + "/m.bin", "rb").read(); obs = []; lo = np.full(3, 1e9); hi = -lo
    for k, p in enumerate(d["prims"]):
        P = np.frombuffer(b, np.float32, p["n"] * 3, p["P"]).reshape(-1, 3); N = np.frombuffer(b, np.float32, p["n"] * 3, p["N"]).reshape(-1, 3); U = np.frombuffer(b, np.float32, p["n"] * 2, p["U"]).reshape(-1, 2); I = np.frombuffer(b, np.uint32, p["t"] * 3, p["I"]).reshape(-1, 3)
        z = lambda a: np.stack([a[:, 0], -a[:, 2], a[:, 1]], -1); V = z(P); lo = np.minimum(lo, V.min(0)); hi = np.maximum(hi, V.max(0)); me = bpy.data.meshes.new(i); me.from_pydata(V.tolist(), [], I.tolist()); me.update(); u = me.uv_layers.new(); u.data.foreach_set("uv", np.stack([U[:, 0], 1 - U[:, 1]], -1)[I.ravel()].astype(np.float32).ravel()); me.polygons.foreach_set("use_smooth", np.ones(len(I), bool))
        if len(me.polygons) == len(I) and not p["noN"]: me.normals_split_custom_set_from_vertices(z(N).tolist())
        M = bpy.data.materials.new(i); M.use_nodes = True; nt = M.node_tree; bs = nt.nodes["Principled BSDF"]; c = p.get("color", [1, 1, 1, 1]); bs.inputs["Base Color"].default_value = c; bs.inputs["Roughness"].default_value = p.get("rough", 1); bs.inputs["Metallic"].default_value = p.get("metal", 0)
        def tex(n, col):
            t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{S}{i}/{n}_{k}.png"); t.image.colorspace_settings.name = "sRGB" if col else "Non-Color"; return t
        if "a" in p["tex"]: t = tex("a", 1); nt.links.new(t.outputs[0], bs.inputs["Base Color"]); (p["alpha"] != "OPAQUE") and nt.links.new(t.outputs[1], bs.inputs["Alpha"])
        elif p["alpha"] == "BLEND": bs.inputs["Alpha"].default_value = max(.15, c[3])
        if "r" in p["tex"]: t = tex("r", 0); s = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(t.outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], bs.inputs["Roughness"]); nt.links.new(s.outputs[2], bs.inputs["Metallic"])
        if "n" in p["tex"]: t = tex("n", 0); n = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(t.outputs[0], n.inputs[1]); nt.links.new(n.outputs[0], bs.inputs["Normal"])
        me.materials.append(M); ob = bpy.data.objects.new(i, me); sc.collection.objects.link(ob); obs.append(ob)
    for o in obs: o.rotation_euler = (0, 0, 0)
    c = (lo + hi) / 2; e = bpy.data.objects.new("e", None); sc.collection.objects.link(e)
    for o in obs: o.location = (-c[0], -c[1], -lo[2]); o.parent = e
    e.rotation_euler = (0, 0, math.radians(yaw)); return obs + [e], hi - lo
f = bpy.data.meshes.new("f"); f.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)]); fm = bpy.data.materials.new("f"); fm.use_nodes = True; fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.32, .32, .33, 1); f.materials.append(fm); sc.collection.objects.link(bpy.data.objects.new("f", f))
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); cam.data.lens = 50; sc.collection.objects.link(cam); sc.camera = cam
def lamp(p, e, s): L = bpy.data.lights.new("a", "AREA"); L.energy = e; L.size = s; o = bpy.data.objects.new("a", L); o.location = p; o.rotation_euler = (-Vector(p)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); return o, p, e, s
Ls = [lamp((-2.2, -2.4, 2.6), 160, 1.2), lamp((2.6, .6, 2.2), 70, .8)]
sc.render.resolution_x = sc.render.resolution_y = W; ims = []
from PIL import Image, ImageDraw
for q in ids:
    i, _, y = q.partition("@"); o, e = build(i, float(y or 0)); r = float(np.linalg.norm(e)) / 2 + .02; tgt = Vector((0, 0, e[2] / 2)); d = Vector((-.62, -1, .42)).normalized(); cam.location = tgt + d * r * 3.05; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    for L, p, en, s in Ls: L.location = Vector(p) * r * 1.1 + tgt; L.data.energy = en * r * r * 1.2; L.data.size = s * r; L.rotation_euler = (tgt - L.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = f"/tmp/claude-0/s/544605272764/scratchpad/scan/{i}.png"; bpy.ops.render.render(write_still=True); im = Image.open(sc.render.filepath).convert("RGB"); ImageDraw.Draw(im).text((4, 4), f"{q}  {e[0]:.2f} x {e[1]:.2f} x {e[2]:.2f}", fill=(255, 240, 120)); ims.append(im)
    for x in o: bpy.data.objects.remove(x)
R = -(-len(ims) // cols); s = Image.new("RGB", (W * cols, W * R))
for k, im in enumerate(ims): s.paste(im, ((k % cols) * W, (k // cols) * W))
s.save(out, quality=90)
