"""python mhshow.py OUT.jpg COLS W H view  item item ...   item = name of a proxy (shoes_shoes01, outfit_…, hair_…) on a body; prefix b: shows it on the body. env AGE MALE. Cycles, textured"""
import bpy, sys, os; sys.path.insert(0, "/home/user/Muskin/tools/art")
import mh, numpy as np
from PIL import Image
def scene(W, H, spp=int(os.environ.get("SPP", 12)), ev=0.):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.render.threads_mode = "FIXED"; sc.render.threads = int(os.environ.get("THREADS", 2)); sc.render.resolution_x, sc.render.resolution_y = W, H; sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = ev
    w = sc.world = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.32, .34, .38, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .7; return sc
def mesh(sc, V, F, UV=None, tex=None, nrm=None, color=(.6, .5, .45), rough=.5, metal=0., alpha=False, smooth=True, N=None):
    me = bpy.data.meshes.new("m"); me.from_pydata(np.asarray(V, float).tolist(), [], np.asarray(F).tolist()); 
    if UV is not None: u = me.uv_layers.new(name="u"); u.data.foreach_set("uv", np.asarray(UV, np.float32)[np.asarray(F).ravel()].ravel())
    if smooth: me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    me.update(); o = bpy.data.objects.new("m", me); sc.collection.objects.link(o); m = bpy.data.materials.new("m"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if tex: t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(tex); nt.links.new(t.outputs[0], b.inputs["Base Color"]); alpha and nt.links.new(t.outputs[1], b.inputs["Alpha"])
    if nrm: t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(nrm); t.image.colorspace_settings.name = "Non-Color"; q = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(t.outputs[0], q.inputs[1]); nt.links.new(q.outputs[0], b.inputs["Normal"])
    me.materials.append(m); return o
def area(sc, p, to, size, power, col=(1, 1, 1)):
    from mathutils import Vector
    l = bpy.data.lights.new("a", "AREA"); l.size = size; l.energy = power; l.color = col; o = bpy.data.objects.new("a", l); o.location = p; o.rotation_euler = (Vector(to) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
def camera(sc, p, to, fov):
    from mathutils import Vector
    c = bpy.data.cameras.new("c"); c.angle = np.radians(fov); o = bpy.data.objects.new("c", c); o.location = p; o.rotation_euler = (Vector(to) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); sc.camera = o
def frame(sc, lo, hi, az=-30, el=14, fov=28, fill=1.12):
    c = (np.asarray(lo) + hi) / 2; r = np.linalg.norm(np.asarray(hi) - lo) / 2 * fill; d = r / np.sin(np.radians(fov / 2)); a, e = np.radians(az), np.radians(el); p = c + d * np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)]); camera(sc, p, c, fov); k = r
    area(sc, c + k * np.array([-2.4, -2.6, 3.]), c, k * 2, 60 * k * k, (1, .93, .84)); area(sc, c + k * np.array([3, .6, 1.6]), c, k * 1.6, 34 * k * k, (.75, .85, 1)); area(sc, c + k * np.array([-.5, 3, 2.4]), c, k * 1.6, 40 * k * k)
def shot(sc, path): sc.render.filepath = path; sc.render.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True); return Image.open(path).convert("RGB")
if __name__ == "__main__":
    out, cols, W, H, view = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), eval(sys.argv[5]); B = mh.Body(float(os.environ.get("MALE", 1)), float(os.environ.get("AGE", 35))); ims = []
    for n in sys.argv[6:]:
        sc = scene(W, H); lo, hi = [], []; on = n.startswith("b:"); n = n[2:] if on else n; items = n.split("+"); hide = []
        for q in items:
            d = B.wear(q); t = mh.tris(d); m = d["mat"]; mesh(sc, t["V"], t["F"], t["UV"], d["tex"].get("diffuse"), d["tex"].get("normal"), rough=m.get("roughness", .5), alpha=m.get("alpha", "opaque") != "opaque"); lo.append(t["V"].min(0)); hi.append(t["V"].max(0)); hide += list(d["hide"])
        if on: s = mh.tris(B.skin(hide)); mesh(sc, s["V"], s["F"], s["UV"], color=(.55, .36, .27)); lo.append(s["V"].min(0)); hi.append(s["V"].max(0))
        frame(sc, np.min(lo, 0), np.max(hi, 0), *view); ims.append(shot(sc, f"/tmp/claude-0/s/544605272764/scratchpad/work/lead/pic/_mh{len(ims)}.png")); print(n, np.round(np.max(hi, 0) - np.min(lo, 0), 3), flush=True)
    r = -(-len(ims) // cols); S_ = Image.new("RGB", (cols * W, r * H))
    for i, m in enumerate(ims): S_.paste(m, (i % cols * W, i // cols * H))
    S_.save(out, quality=90)
