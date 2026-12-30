"""ppv.py OUT.jpg name[@pose],... ["cx,cy,cz,tx,ty,tz,fov;…"]  our people with their textures in studio light, in a pose of the game. z up, they look to +y, x = their right..."""
import sys, os, json, struct; sys.path[:0] = ["/home/user/Muskin/tools/art"]
import bpy, numpy as np, math, human as H
from mathutils import Vector
from PIL import Image
TEX = os.environ.get("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex"); DIR = os.environ.get("DIR", "/tmp/claude-0/s/544605272764/scratchpad/work/lead/ppl"); TINT = {"h_long": (.030, .022, .018), "h_bun": (.05, .038, .03), "h_short04": (.030, .022, .017)}; TINT.update(json.loads(os.environ.get("TINT", "{}")))
def glb(p):
    b = open(p, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]; T = {5126: "f4", 5121: "u1", 5123: "u2", 5125: "u4"}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
    def acc(i): a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; k = K[a["type"]]; return np.frombuffer(B, T[a["componentType"]], a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    return j, acc
def mat(n):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    def t(k, cs):
        q = nt.nodes.new("ShaderNodeTexImage"); q.image = bpy.data.images.load(f"{TEX}/{n}_{k}.png", check_existing=True); q.image.colorspace_settings.name = cs; return q
    if not os.path.exists(f"{TEX}/{n}_a.png"): b.inputs["Base Color"].default_value = (.4, .4, .4, 1); return m
    a = t("a", "sRGB"); col = a.outputs[0]
    if n in TINT: x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; L(col, x.inputs[6]); x.inputs[7].default_value = (*[c * 2 for c in TINT[n]], 1); col = x.outputs[2]
    L(col, b.inputs["Base Color"]); r = nt.nodes.new("ShaderNodeSeparateColor"); L(t("r", "Non-Color").outputs[0], r.inputs[0]); L(r.outputs[1], b.inputs["Roughness"]); L(r.outputs[2], b.inputs["Metallic"]); q = nt.nodes.new("ShaderNodeNormalMap"); L(t("n", "Non-Color").outputs[0], q.inputs[1]); L(q.outputs[0], b.inputs["Normal"])
    if n[:2] == "h_": L(a.outputs[1], b.inputs["Alpha"])
    return m
def main():
    names = sys.argv[2].split(","); views = [tuple(float(x) for x in v.split(",")) for v in (sys.argv[3] if len(sys.argv) > 3 else "0.3,4.2,1.2,0,0,.92,30").split(";")]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = int(os.environ.get("SPP", 24)); sc.cycles.use_denoising = True; sc.render.threads_mode = "FIXED"; sc.render.threads = 4; sc.view_settings.view_transform = "Standard"; w = sc.world = bpy.data.worlds.new("w"); w.use_nodes = True; bg = float(os.environ.get("BG", .16)); w.node_tree.nodes["Background"].inputs[0].default_value = (bg, bg, bg * 1.1, 1); obs = []
    for nm in names:
        nm, _, pose = nm.partition("@"); j, acc = glb(f"{DIR}/{nm}.glb"); J = {k: np.array(v) for k, v in j["asset"].get("extras", j.get("extras", j["scenes"][0].get("extras", {}))).get("joints", {}).items()}; M = None
        if pose: import dadi; M = dadi.posing(J, pose)
        ob = []
        for me in j["meshes"]:
            for p in me["primitives"]:
                A = p["attributes"]; P = acc(A["POSITION"]).astype(float); F = acc(p["indices"]).reshape(-1, 3); U = acc(A["TEXCOORD_0"]).astype(float); N = acc(A["NORMAL"]).astype(float); P = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1); N = np.stack([N[:, 0], -N[:, 2], N[:, 1]], 1); mo = json.loads(os.environ.get("FACE", "{}"))
                for k, a in (("_JAW", mo.get("jaw", 0)), ("_BLK", mo.get("blink", 0)), ("_SML", mo.get("smile", 0))):
                    if k in A and a: q = acc(A[k]).astype(float) * .05 * a; q = np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1); q[acc(A["_FID"])[:, 1] > .5] = 0; P = P + q
                if M is not None: jn = acc(A["JOINTS_0"]); wt = acc(A["WEIGHTS_0"]) / 255.; W = np.zeros((len(P), 90)); [np.add.at(W, (np.arange(len(P)), jn[:, k]), wt[:, k]) for k in range(4)]; W = W[:, :len(H.BONES)] + 1e-9; N = dadi.lbs(M, W, P + N * .01); P = dadi.lbs(M, W, P); N = N - P; N /= np.linalg.norm(N, axis=1)[:, None]
                x = bpy.data.meshes.new("x"); x.from_pydata(P.tolist(), [], F.tolist()); x.update(); u = x.uv_layers.new(name="u"); u.data.foreach_set("uv", np.stack([U[:, 0], 1 - U[:, 1]], 1)[F].astype(np.float32).ravel()); x.shade_smooth(); x.normals_split_custom_set_from_vertices(N.tolist()); x.materials.append(mat(j["materials"][p["material"]]["name"])); o = bpy.data.objects.new("x", x); sc.collection.objects.link(o); ob.append(o)
        obs.append(ob)
    g = bpy.data.meshes.new("g"); g.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)]); sc.collection.objects.link(bpy.data.objects.new("g", g)); key = bpy.data.lights.new("k", "AREA"); key.energy = float(os.environ.get("KEY", 90)); key.size = .9; ko = bpy.data.objects.new("k", key); sc.collection.objects.link(ko); rim = bpy.data.lights.new("r", "AREA"); rim.energy = 60; rim.size = .6; rim.color = (.6, .75, 1); ro = bpy.data.objects.new("r", rim); sc.collection.objects.link(ro); cam = bpy.data.cameras.new("c"); cam.clip_start = .02; co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co; W_, H_ = (int(x) for x in os.environ.get("Z", "560x840").split("x")); sc.render.resolution_x, sc.render.resolution_y = W_, H_; C = int(os.environ.get("C", len(views))); n = len(names) * len(views); sh = Image.new("RGB", (W_ * C, H_ * (-(-n // C)))); i = 0
    for k in range(len(names)):
        for a, ob in enumerate(obs):
            for o in ob: o.hide_render = a != k
        for v in views:
            c, t = Vector(v[:3]), Vector(v[3:6]); d = t - c; s = Vector((d.y, -d.x, 0)).normalized(); L_ = d.length; ko.location = c - s * L_ * .55 + Vector((0, 0, L_ * .35)); ko.rotation_euler = (t - ko.location).to_track_quat("-Z", "Y").to_euler(); key.energy = float(os.environ.get("KEY", 90)) * (L_ / 4.2) ** 2; key.size = .9 * L_ / 4.2; ro.location = t - d.normalized() * -1.6 + s * 1.4 + Vector((0, 0, 1.2)); ro.rotation_euler = (t - ro.location).to_track_quat("-Z", "Y").to_euler(); co.location = c; co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); cam.angle = math.radians(v[6]); f = f"/tmp/claude-0/ppv_{os.getpid()}.png"; sc.render.filepath = f; bpy.ops.render.render(write_still=True); sh.paste(Image.open(f).convert("RGB"), ((i % C) * W_, (i // C) * H_)); os.remove(f); i += 1
    sh.save(sys.argv[1], quality=91); print("size", sh.size)
main()
