"""Look at a raw GLB with real textures and real light (Cycles + denoiser), without the game.
python preview.py file.glb out.png --cam x,y,z --to x,y,z [--fov 65] [--size 960x540] [--spp 32] [--lights auto|studio|night|torch] [--groups 1,1,1,1,1,1]
Coordinates are Blender ones (z up), metres. auto = the lights stored in the room's meta. torch = a flashlight at the camera."""
import sys, os, json, struct, time
import argparse
A = argparse.ArgumentParser(); A.add_argument("glb"); A.add_argument("out"); A.add_argument("--cam", default="2.4,-2.6,1.6"); A.add_argument("--to", default="0,0,1"); A.add_argument("--fov", type=float, default=65); A.add_argument("--size", default="960x540")
A.add_argument("--spp", type=int, default=32); A.add_argument("--lights", default="auto"); A.add_argument("--groups", default="1,1,1,1,1,1"); A.add_argument("--ev", type=float, default=0.0); A.add_argument("--tex", default=os.environ.get("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")); A.add_argument("--peel", type=float, default=.45)
a = A.parse_args()
import bpy
from mathutils import Vector
V = lambda s: Vector([float(q) for q in s.split(",")])
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=a.glb)
PLAIN = dict(wax=((.75, .62, .42), .45, 0), wick=((.02, .02, .02), .9, 0), silver=((.80, .79, .76), .22, 1), porcelain=((.62, .60, .55), .15, 0), umbrella=((.012, .012, .015), .7, 0), glass=((.5, .6, .7), .05, 0), paper=((.70, .64, .50), .9, 0), canvas=((.10, .07, .05), .5, 0), bulb=((.9, .8, .6), .3, 0), black=((.004, .004, .004), .8, 0), rubber=((.02, .02, .02), .75, 0), chrome=((.7, .7, .72), .12, 1), plastic=((.05, .05, .055), .5, 0))
try: BASE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../src/data/mat/base.json")))
except OSError: BASE = {}
def rgb(h): return tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (1, 3, 5))
for m in bpy.data.materials:
    n = m.name.split("@")[0].split(".")[0]; bj = BASE.get(n, {}); n0 = n; n = bj.get("tex", n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new; o = nt.nodes.new("ShaderNodeOutputMaterial"); b = nt.nodes.new("ShaderNodeBsdfPrincipled"); L(b.outputs[0], o.inputs[0]); m.use_backface_culling = False
    if "+" in n:                                                            # "top+under": wallpaper coming off, order of peeling in peel_a.png
        A_, B_ = n.split("+"); im = lambda f, cs: (lambda q: (setattr(q, "image", bpy.data.images.load(f"{a.tex}/{f}.png", check_existing=True)), setattr(q.image.colorspace_settings, "name", cs), q)[2])(nt.nodes.new("ShaderNodeTexImage"))
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; L(im(A_ + "_a", "sRGB").outputs[0], mx.inputs[6]); L(im(B_ + "_a", "sRGB").outputs[0], mx.inputs[7]); L(mx.outputs[2], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .7
        if os.path.exists(f"{a.tex}/peel_a.png"): mt = nt.nodes.new("ShaderNodeMath"); mt.operation = "LESS_THAN"; mt.inputs[1].default_value = a.peel; L(im("peel_a", "Non-Color").outputs[0], mt.inputs[0]); L(mt.outputs[0], mx.inputs[0])
        else: mx.inputs[0].default_value = 0
    elif os.path.exists(f"{a.tex}/{n}_a.png"):
        def t(k, cs):
            q = nt.nodes.new("ShaderNodeTexImage"); q.image = bpy.data.images.load(f"{a.tex}/{n}_{k}.png", check_existing=True); q.image.colorspace_settings.name = cs; return q
        ta = t("a", "sRGB").outputs[0]
        if bj.get("tint"): mt = nt.nodes.new("ShaderNodeMix"); mt.data_type = "RGBA"; mt.blend_type = "MULTIPLY"; mt.inputs[0].default_value = 1; L(ta, mt.inputs[6]); mt.inputs[7].default_value = (*bj["tint"], 1); ta = mt.outputs[2]
        L(ta, b.inputs["Base Color"])
        if bj.get("glowTex"): L(ta, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = bj.get("glowK", 1)
        if os.path.exists(f"{a.tex}/{n}_r.png"): s = nt.nodes.new("ShaderNodeSeparateColor"); L(t("r", "Non-Color").outputs[0], s.inputs[0]); L(s.outputs[1], b.inputs["Roughness"]); L(s.outputs[2], b.inputs["Metallic"])
        if os.path.exists(f"{a.tex}/{n}_n.png"): q = nt.nodes.new("ShaderNodeNormalMap"); L(t("n", "Non-Color").outputs[0], q.inputs["Color"]); L(q.outputs[0], b.inputs["Normal"])
    else:
        c, r, me = (rgb(bj["color"]), bj.get("rough", .6), bj.get("metal", 0)) if "color" in bj else PLAIN.get(n, ((.35, .33, .30), .6, 0)); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = me
        if n == "glass": b.inputs["Transmission Weight"].default_value = 1
if any("carousel" in q for q in (a.glb,)):                                          # enamel in COLOR_0 (sqrt), a = ambient occlusion, worn by noise
    for m in bpy.data.materials:
        nt = m.node_tree; L = nt.links.new; b = next(q for q in nt.nodes if q.type == "BSDF_PRINCIPLED"); at = nt.nodes.new("ShaderNodeVertexColor"); at.layer_name = "Color"; g = nt.nodes.new("ShaderNodeGamma"); g.inputs[1].default_value = 2.0; L(at.outputs[0], g.inputs[0]); bs = b.inputs["Base Color"]; src = bs.links[0].from_socket if bs.links else None
        no = nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 7; no.inputs["Detail"].default_value = 6; th = nt.nodes.new("ShaderNodeMath"); th.operation = "GREATER_THAN"; th.inputs[1].default_value = .47; L(no.outputs[0], th.inputs[0]); sp = nt.nodes.new("ShaderNodeSeparateColor"); L(at.outputs[0], sp.inputs[0]); ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"; L(sp.outputs[0], ad.inputs[0]); L(sp.outputs[1], ad.inputs[1]); gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = .02; L(ad.outputs[0], gt.inputs[0]); mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; L(gt.outputs[0], mu.inputs[0]); L(th.outputs[0], mu.inputs[1])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; L(mu.outputs[0], mx.inputs[0]); L(g.outputs[0], mx.inputs[7]); (L(src, mx.inputs[6]) if src else setattr(mx.inputs[6], "default_value", bs.default_value)); ao = nt.nodes.new("ShaderNodeMix"); ao.data_type = "RGBA"; ao.blend_type = "MULTIPLY"; ao.inputs[0].default_value = .0; L(mx.outputs[2], ao.inputs[6]); L(ao.outputs[2], bs)
C = V(a.cam); T = V(a.to); cd = bpy.data.cameras.new("c"); cd.angle = a.fov * 3.14159 / 180; cd.clip_start = .02; co = bpy.data.objects.new("c", cd); co.location = C; co.rotation_euler = (T - C).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(co); sc.camera = co
def lamp(kind, p, e, col=(1, 1, 1), to=None, **k):
    l = bpy.data.lights.new("l", kind); l.energy = e; l.color = col
    for q, v in k.items(): setattr(l, q, v)
    ob = bpy.data.objects.new("l", l); ob.location = p; 
    if to is not None: ob.rotation_euler = (Vector(to) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(ob)
W = sc.world = bpy.data.worlds.new("w"); W.use_nodes = True; bg = W.node_tree.nodes["Background"]; bg.inputs[1].default_value = .0
if a.lights == "auto":
    with open(a.glb, "rb") as f: f.read(12); n, _ = struct.unpack("<II", f.read(8)); J = json.loads(f.read(n))
    G = [float(q) for q in a.groups.split(",")]
    for l in J.get("extras", {}).get("lights", []):
        g = l["group"]; col = (1, .58, .26) if g < 4 and l["kind"] == "point" else (.62, .76, 1)
        if l["kind"] == "world": bg.inputs[0].default_value = (.4, .5, .7, 1); bg.inputs[1].default_value = l["power"] * G[g]
        elif G[g] > 0: lamp("POINT", l["pos"], l["power"] * G[g], col, shadow_soft_size=.02)
elif a.lights == "studio":
    bg.inputs[0].default_value = (.5, .55, .6, 1); bg.inputs[1].default_value = .25; d = (C - T).length; r = Vector((d * .7, -d * .3, d * .9)); lamp("AREA", T + r, 60 * d * d, (1, .93, .85), T, size=d * .6); lamp("AREA", T + Vector((-d, d * .3, d * .5)), 25 * d * d, (.7, .82, 1), T, size=d * .5)
elif a.lights == "night":
    bg.inputs[0].default_value = (.10, .16, .30, 1); bg.inputs[1].default_value = .12; lamp("SUN", (0, 0, 50), .35, (.55, .70, 1), (18, 26, 0), angle=.03)
if a.lights in ("torch", "night"): lamp("SPOT", C + Vector((.12, 0, -.10)), 160, (1, .93, .80), T, spot_size=.75, spot_blend=.7, shadow_soft_size=.02)
sc.render.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"; cy.samples = a.spp; cy.use_denoising = True; cy.max_bounces = 5; cy.sample_clamp_indirect = 3; sc.render.threads_mode = "FIXED"; sc.render.threads = int(os.environ.get("THREADS", "2"))
w, h = (int(q) for q in a.size.split("x")); sc.render.resolution_x, sc.render.resolution_y = w, h; sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = a.ev; sc.render.filepath = os.path.abspath(a.out); sc.render.image_settings.file_format = "JPEG" if a.out.endswith("jpg") else "PNG"
t = time.time(); bpy.ops.render.render(write_still=True); print("rendered", a.out, round(time.time() - t, 1), "s, tris", sum(len(o.data.loop_triangles) if o.data.loop_triangles else len(o.data.polygons) for o in sc.objects if o.type == "MESH"))
