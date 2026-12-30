"""Room container -> Blender (Cycles) light bake -> GLB.
Lights carry a group 0..5. Groups 0-2 are baked as R,G,B of map 0, groups 3-5 as R,G,B of map 1, so every group can be dimmed at runtime."""
import numpy as np, json, struct, time, os, sys
from kit import *

ALB = dict(refl_r=.10, flagst=.13, mud_d=.045, leaves_m=.07, plaster_o=.24, petal=.05, petal_w=.5, petal_dead=.03, stem=.06, stem_dead=.04, leaf_cut=.05, wax=.55, wick=.05, silver=.35, porcelain=.5, umbrella=.04, trim_gold=.22, cart_gold=.22, trim_oak=.05, panel_oak=.05, canvas=.12, glass=.05, black=.02, paper=.5, bulb=.6)


def albedo(m):
    m = m.split("+")[0].split("~")[0].split("^")[0]
    if m in ALB: return ALB[m]
    from PIL import Image
    p = f"{os.environ.get('TEXDIR')}/{m}_a.png"
    if not os.path.exists(p): p = "/tmp/claude-0/s/544605272764/scratchpad/tex/" + m + "_a.png"
    if not os.path.exists(p): ALB[m] = .2; return .2
    a = np.asarray(Image.open(p).convert("RGB").resize((64, 64)), np.float32) / 255; ALB[m] = float((a**2.2 @ [.2126, .7152, .0722]).mean()); return ALB[m]


class Wall:
    """local frame: X along the wall, Y up, Z out of the wall"""
    def __init__(s, o, x, n): s.o, s.x, s.n = (np.array(q, np.float32) for q in (o, x, n)); s.up = np.array([0, 0, 1], np.float32)
    def __call__(s, g):
        g = g.copy(); v = g.V; g.V = s.o + v[:, :1] * s.x + v[:, 1:2] * s.up + v[:, 2:] * s.n
        if g.N is not None: n = g.N; g.N = n[:, :1] * s.x + n[:, 1:2] * s.up + n[:, 2:] * s.n
        return g


class Room:
    def __init__(s, name, lm=2048):
        s.name, s.lm = name, lm; s.L = {}; s.V = {}; s.lights = []; s.origin = {}; s.block = []; s.meta = {}; s.mixf = {}; s.dirtf = {}; s.alt = {}   # mixf / dirtf {node: fn(P, N, material) -> 0..1}: how much of the under layer shows ("a~b", "a^b"), how dirty; alt {node: n}: only variant 0 is there while everything else is baked, variant n is baked as if it stood there alone

    def lmap(s, g, node="static"): s.L.setdefault(node, []).append(g)
    def vert(s, g, node="static", origin=None):
        s.V.setdefault(node, []).append(g)
        if origin is not None: s.origin[node] = [float(q) for q in origin]
    def light(s, kind, pos, power, group, **k): s.lights.append(dict(kind=kind, pos=pos, power=power, group=group, **k))


def pack_charts(room):
    """shelf pack chart rectangles (metres) into the square; writes Geo.L as 0..1 uv"""
    gs = [g for l in room.L.values() for g in l]; ch = {}
    for g in gs:
        for c in np.unique(g.C):
            m = g.C == c; lo, hi = g.L[m].min(0), g.L[m].max(0); a = ch.get(c, (lo, hi)); ch[c] = (np.minimum(a[0], lo), np.maximum(a[1], hi))
    ids = sorted(ch, key=lambda c: -(ch[c][1] - ch[c][0])[1]); size = {c: ch[c][1] - ch[c][0] for c in ids}
    def attempt(S, pad=.06):
        x = y = h = 0; pos = {}
        for c in ids:
            w, k = size[c] + pad
            if x + w > S: x, y, h = 0, y + h, 0
            if w > S or y + k > S: return None
            pos[c] = (x + pad / 2, y + pad / 2); x += w; h = max(h, k)
        return pos
    S = max(max(v) for v in size.values()) + .06
    while attempt(S) is None: S *= 1.01
    pos = attempt(S)
    for g in gs:
        for c in np.unique(g.C):
            m = g.C == c; g.L[m] = (g.L[m] - ch[c][0] + np.array(pos[c])) / S
    room.meta["lm_density"] = round(room.lm / S, 1); return S


def probes(room):
    """grid of ambient probes over the floors (1.2 m apart, 0.4 / 1.5 / 2.6 m high); the game lights monsters, hands and props with them"""
    pts = [list(p) for p in room.meta.get("probe_at", [])]
    if not pts:
        fl = room.meta.get("floor") or []; bx = [(f["b"], f.get("z", min(f.get("z0", 0), f.get("z1", 0)))) for f in fl if "b" in f]; area = sum(max(0, b[2] - b[0]) * max(0, b[3] - b[1]) for b, _ in bx); step = max(1.2, (area / 60) ** .5) if area else 1.2; seen = set()
        for b, z in bx:
            nx, ny = (max(1, int(round((b[i + 2] - b[i]) / step))) for i in (0, 1))
            for i in range(nx):
                for j in range(ny):
                    x, y = b[0] + (b[2] - b[0]) * (i + .5) / nx, b[1] + (b[3] - b[1]) * (j + .5) / ny; k = (round(x / step), round(y / step), round(z / 2))
                    if k in seen: continue
                    seen.add(k); pts += [[x, y, z + h] for h in (.4, 1.5, 2.6)]
    if not pts: return None
    P = np.array(pts, np.float32); ax = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], np.float32); V = []; r = .004
    for n in ax:
        u = np.roll(np.abs(n), 1); v = np.cross(n, u); V.append(np.stack([n * .012 + r * (np.cos(t) * u + np.sin(t) * v) for t in (0, 2.0944, 4.18879)]))
    V = (P[:, None, None] + np.stack(V)[None]).reshape(-1, 3); g = Geo(V, np.arange(len(V)).reshape(-1, 3), np.zeros((len(V), 2)), "black", 0); room.probe_pts = P; return g


def weld(g):
    """unique (pos, normal, uv, lm) vertices; zero area triangles are dropped (Blender crashes on them)"""
    q = np.round(g.V * 2e4); t = q[g.F]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); g.keep(np.linalg.norm(c, axis=1) > 1e-3)
    N = corner_normals(g.V, g.F, g.crease).reshape(-1, 3); f = g.F.ravel()
    if g.N is not None: o = g.N[f]; own = np.linalg.norm(o, axis=1) > .5; N[own] = o[own] / np.linalg.norm(o[own], axis=1)[:, None]
    k = np.concatenate([np.round(g.V[f] * 2e4), np.round(N * 200), np.round(g.UV[f] * 8192), np.round(g.L[f] * 65535)], 1).astype(np.int64)
    k = np.ascontiguousarray(k).view(np.dtype((np.void, k.dtype.itemsize * k.shape[1]))).ravel(); _, i, inv = np.unique(k, return_index=True, return_inverse=True)
    return dict(P=g.V[f][i], N=N[i], UV=g.UV[f][i], L=g.L[f][i], F=inv.reshape(-1, 3))


CLEAR = ("glass", "juice", "lens")
def part(g, on):
    """some of the faces, as a Geo of its own"""
    o = g.copy(); o.F = g.F[on]; o.M = g.M[on]
    if np.ndim(g.crease): o.crease = np.asarray(g.crease)[on]
    return o


NOSHADE = ("glass", *CLEAR, "splat", "chalkcard", "handprint", "shaft", "leafcard", "grasscard", "ivycard", "treecard", "webcard", "chalk", "wallart", "lf_oak", "lf_pine", "lf_bush", "weeds")                      # light goes through
def bake(room, spp=48, quick=False, mid=False):
    """quick: 1/4 size (about 20 s of rays). mid: half size. final: full size. Light maps are denoised (oidn.py); vertex light: every vertex gets one texel, a speck of a triangle 2 mm above its surface and a little inside its faces catches the light for it (Blender itself would bake every corner of every triangle, and from inside the neighbour's wall)"""
    import bpy
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"; spp = 32 if quick else 40 if mid else spp; vspp = 32 if quick else 96 if mid else 192
    cy.use_adaptive_sampling = False; cy.use_denoising = False; cy.max_bounces = cy.diffuse_bounces = 4; cy.glossy_bounces = 0; cy.sample_clamp_indirect = 4; sc.render.threads_mode = "FIXED"; sc.render.threads = th = int(os.environ.get("THREADS", "2")); sc.render.use_persistent_data = True
    sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0
    S = pack_charts(room) if room.L and not getattr(room, 'packed', False) else 0; size = room.lm // (4 if quick else 2 if mid else 1); mats = {}; img = bpy.data.images.new("lm", size, size, alpha=True, float_buffer=True) if room.L else None
    def mat(m, lm):
        if (m, lm) in mats: return mats[m, lm]
        M = bpy.data.materials.new(m); M.use_nodes = True; nt = M.node_tree; nt.nodes.clear(); d = nt.nodes.new("ShaderNodeBsdfDiffuse"); a = albedo(m); d.inputs[0].default_value = (a, a, a, 1); o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(d.outputs[0], o.inputs[0])
        if lm: t = nt.nodes.new("ShaderNodeTexImage"); t.image = img; nt.nodes.active = t
        mats[m, lm] = M; return M
    parts = []; objs = []                                                                  # parts: what the game gets (one per node); objs: what Blender sees, (object, light map?, alt, [(part, first vertex, count)])
    def add(name, g, lm, sep=False): parts.append((name, lm, weld(g), g, sorted(set(g.M)))); return len(parts) - 1
    def build(name, ids, lm, alt=None, clear=False):
        ws = [parts[i] for i in ids]; off = np.r_[0, np.cumsum([len(q[2]["P"]) for q in ws])].astype(int); cat = lambda k: np.concatenate([q[2][k] for q in ws]); F = np.concatenate([q[2]["F"] + o for q, o in zip(ws, off)]); M = np.concatenate([np.asarray(q[3].M) for q in ws]); names, mi = np.unique(M, return_inverse=True); P_ = cat("P")
        me = bpy.data.meshes.new(name); me.vertices.add(len(P_)); me.vertices.foreach_set("co", P_.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 3, dtype=np.int32)); me.update(calc_edges=True)
        for n_ in names: me.materials.append(mat(str(n_), lm))
        me.polygons.foreach_set("material_index", mi.ravel().astype(np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); u = me.uv_layers.new(name="lm"); u.data.foreach_set("uv", (cat("L")[F.ravel()] if lm else np.zeros((F.size, 2))).astype(np.float32).ravel())
        me.update(); me.normals_split_custom_set_from_vertices(cat("N").astype(np.float32)); ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
        if clear: ob.visible_shadow = ob.visible_diffuse = False
        objs.append((ob, lm, alt, [(i, int(o), int(e - o)) for i, o, e in zip(ids, off, off[1:])])); return ob
    probe = []                                                                             # (object, image, [(part, first, count)], alt): the catching specks
    def catch(ids, alt=None, lift=.002, inward=.14):
        P_, N_, use, k0 = [], [], [], 0
        for i in ids:
            w = parts[i][2]; f = w["F"]; p = w["P"].astype(np.float64); c = p[f].mean(1); acc = np.zeros_like(p); cnt = np.zeros(len(p)); np.add.at(acc, f.ravel(), np.repeat(c, 3, 0)); np.add.at(cnt, f.ravel(), 1); d = acc / np.maximum(cnt, 1)[:, None] - p; l = np.linalg.norm(d, axis=1)[:, None] + 1e-9; P_.append(p + d * np.minimum(inward, .014 / l) + w["N"] * lift); N_.append(w["N"].astype(np.float64)); use.append((i, k0, len(p))); k0 += len(p)
        P_, N_ = np.concatenate(P_), np.concatenate(N_); q = int(np.ceil(np.sqrt(k0))); a = np.where(np.abs(N_[:, :1]) < .8, [[1., 0, 0]], [[0, 1., 0]]); u = np.cross(a, N_); u /= np.linalg.norm(u, axis=1)[:, None] + 1e-12; v = np.cross(N_, u); T = np.array([[-.4, -.35], [.4, -.35], [0, .45]]); r = 3e-4; V = np.stack([P_ + r * (x * u + y * v) for x, y in T], 1).reshape(-1, 3); i = np.arange(k0); U = np.stack([np.stack([(i % q + .5 + x) / q, (i // q + .5 + y) / q], -1) for x, y in T], 1).reshape(-1, 2)
        me = bpy.data.meshes.new("catch"); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(len(V)); me.loops.foreach_set("vertex_index", np.arange(len(V), dtype=np.int32)); me.polygons.add(k0); me.polygons.foreach_set("loop_start", np.arange(0, len(V), 3, dtype=np.int32)); me.update(calc_edges=True); uv = me.uv_layers.new(name="lm"); uv.data.foreach_set("uv", U.astype(np.float32).ravel())
        im = bpy.data.images.new("catch", q, q, alpha=True, float_buffer=True); M = bpy.data.materials.new("catch"); M.use_nodes = True; nt = M.node_tree; nt.nodes.clear(); d = nt.nodes.new("ShaderNodeBsdfDiffuse"); o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(d.outputs[0], o.inputs[0]); t = nt.nodes.new("ShaderNodeTexImage"); t.image = im; nt.nodes.active = t; me.materials.append(M); ob = bpy.data.objects.new("catch", me); sc.collection.objects.link(ob)
        ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = ob.visible_transmission = ob.visible_volume_scatter = False; probe.append((ob, im, use, alt))
    for n, l in room.L.items(): i = add("L:" + n, merge(l), True); build("L:" + n, [i], True)
    kinds = {}
    for n, l in room.V.items():                                                           # a jar: its glass is a separate object in the bake, so that light reaches what stands inside
        g = merge(l); c = np.array([q in CLEAR for q in g.M]); al = room.alt.get(n)
        if c.any() and not c.all() and "door_in" not in n: kinds.setdefault((al, False), []).append(add("V:" + n, part(g, ~c), False)); kinds.setdefault((al, True), []).append(add("V:" + n + ".clear", part(g, c), False))
        else: i = add("V:" + n, g, False); kinds.setdefault((al, parts[i][4][0] in NOSHADE or "door_in" in n), []).append(i)
    for (al, cl), ids in kinds.items(): build(f"V{al}{cl}", ids, False, al, cl)
    pg = probes(room); byalt = {}
    for (al, cl), ids in kinds.items(): byalt.setdefault(al, []).extend(ids)
    if pg is not None: byalt.setdefault(None, []).append(add("P:probes", pg, False))
    for al, ids in byalt.items(): catch(ids, al)
    for i, g in enumerate(room.block): build(f"B:{i}", [add(f"B:{i}", g, False)], False)
    print(f"  blender scene {time.time()-t0:.1f}s, tris {sum(len(o[2]['F']) for o in parts)}, lm {room.meta.get('lm_density')} px/m, {len(objs)} objects", flush=True)
    out = {}
    b = sc.render.bake; b.use_pass_direct = b.use_pass_indirect = True; b.use_pass_color = False; b.margin = 3
    for half in (0, 1):
        use = [l for l in room.lights if l["group"] // 3 == half]
        if not use: continue
        for o in list(sc.objects):
            if o.type == "LIGHT" or o.name.startswith("E:"): bpy.data.objects.remove(o)
        sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0
        for l in use:
            c = [0, 0, 0]; c[l["group"] % 3] = 1
            if l["kind"] == "sun":
                L = bpy.data.lights.new("s", "SUN"); L.energy = l["power"]; L.angle = l.get("angle", .02)
            elif l["kind"] == "area":
                L = bpy.data.lights.new("a", "AREA"); L.shape = "RECTANGLE"; L.size, L.size_y = l["size"]; L.energy = l["power"]
            elif l["kind"] == "world":
                bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*c, 1); bg.inputs[1].default_value = l["power"]; continue
            else:
                L = bpy.data.lights.new("p", "POINT"); L.energy = l["power"]; L.shadow_soft_size = l.get("r", .02)
            L.color = c; ob = bpy.data.objects.new("lt", L); ob.location = l["pos"]
            if "dir" in l:
                from mathutils import Vector
                ob.rotation_euler = Vector(l["dir"]).to_track_quat("-Z", "Y").to_euler()
            sc.collection.objects.link(ob)
        def show(v):
            for q in objs: q[0].hide_render = q[2] is not None and q[2] != v
        def run(sel, im, n, m):
            for o in sc.objects: o.select_set(False)
            for o in sel: o.select_set(True)
            cy.samples = n; b.margin = m; bpy.context.view_layer.objects.active = sel[0]; bpy.ops.object.bake(type="DIFFUSE", target="IMAGE_TEXTURES", use_clear=True); a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(im.size[1], im.size[0], 4)
        if room.L:
            t1 = time.time(); show(0); a = run([o[0] for o in objs if o[1]], img, spp, 3); t2 = time.time(); import oidn; out[f"lm{half}"] = oidn.lightmap(a[..., :3], a[..., 3] > .5, th); print(f"  half {half} map {t2-t1:.1f}s, denoise {time.time()-t2:.1f}s", flush=True)
        for ob, im, use_, alt in probe:
            t1 = time.time(); show(alt or 0); a = run([ob], im, vspp, 0).reshape(-1, 4)[:, :3]
            for i, k, n in use_: parts[i][2][f"vc{half}"] = a[k:k + n].copy()
            print(f"  half {half} {sum(q[2] for q in use_)} vertices {time.time()-t1:.1f}s", flush=True)
    room.baked = [o for o in parts if not o[0].startswith("B:")]; room.out = out; room.size = size; return room


def smooth_verts(w, k, it=2):
    """remove black specks where a vertex touches another mesh: never darker than 0.6 x its neighbours, light blur"""
    if k not in w: return
    c = w[k].astype(np.float64); key = np.round(w["P"] * 1e4).astype(np.int64); _, p = np.unique(key, axis=0, return_inverse=True); p = p.ravel(); n = p.max() + 1; f = p[w["F"]]; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]])
    for _ in range(it):
        s = np.zeros((n, 3)); cnt = np.zeros(n); np.add.at(s, p, c); np.add.at(cnt, p, 1); q = s / cnt[:, None]; nb = np.zeros((n, 3)); nc = np.zeros(n); np.add.at(nb, e[:, 0], q[e[:, 1]]); np.add.at(nc, e[:, 0], 1); nb /= np.maximum(nc, 1)[:, None]
        c = np.maximum(c * .75 + nb[p] * .25, nb[p] * .6)
    w[k] = c.astype(np.float32)


RANGE = 6.0
def enc(a, dither=False):
    """8 bit, cube root: the shader does v*v*v*RANGE"""
    v = np.cbrt(np.clip(a / RANGE, 0, 1)) * 255; r = np.random.default_rng(1); return np.clip(v + ((r.random(v.shape) + r.random(v.shape)) / 2 if dither else .5), 0, 255).astype(np.uint8)


def denoise(a, it=2):
    """edge preserving blur in log space"""
    from skimage.restoration import denoise_bilateral
    l = np.log(a + 2e-3); o = denoise_bilateral(((l - l.min()) / (l.max() - l.min())).astype(np.float32), win_size=7, sigma_color=.035, sigma_spatial=1.8, channel_axis=-1); return np.clip(np.exp(o * (l.max() - l.min()) + l.min()) - 2e-3, 0, None)


def export(room, outdir):
    from PIL import Image
    room.meta["lights"] = [dict(kind=l["kind"], pos=[float(q) for q in (l["pos"] if l.get("pos") is not None else [0, 0, 0])], power=float(l["power"]), group=l["group"], **({"dir": [float(q) for q in l["dir"]]} if "dir" in l else {}), **({"size": [float(q) for q in l["size"]]} if "size" in l else {}), **({"r": float(l["r"])} if "r" in l else {})) for l in room.lights if not l.get('extra')]
    os.makedirs(outdir, exist_ok=True); prims = []
    for name, lm, w, g, names in room.baked:
        if name.startswith("P:"):                                                    # ambient probes -> metadata: value[probe][axis +x -x +y -y +z -z][group 0..5], 8 bit
            P = room.probe_pts; out = np.zeros((len(P), 6, 6)); c = w["P"].astype(np.float64); d = np.abs(c[:, None] - P[None]).sum(-1).argmin(1) if len(P) < 4000 else None; a_ = np.abs(w["N"]).argmax(1); q = a_ * 2 + (w["N"][np.arange(len(a_)), a_] < 0)
            for h, k in enumerate(("vc0", "vc1")):
                if k in w:
                    acc = np.zeros((len(P), 6, 3)); n_ = np.zeros((len(P), 6, 1)); np.add.at(acc, (d, q), w[k]); np.add.at(n_, (d, q), 1); out[:, :, h * 3:h * 3 + 3] = acc / np.maximum(n_, 1)
            room.meta["probes"] = dict(p=np.round(P, 2).tolist(), v=enc(out).reshape(-1).tolist()); continue
        node = name[2:].split(".")[0]; o = np.array(room.origin.get(node, [0, 0, 0]), np.float32); mi = np.array([names.index(q) for q in g.M])
        for k in ("vc0", "vc1"): smooth_verts(w, k)
        for i, m in enumerate(names):
            f = w["F"][mi == i]; u, inv = np.unique(f, return_inverse=True); p = w["P"][u] - o; n = w["N"][u]
            a = dict(POSITION=np.stack([p[:, 0], p[:, 2], -p[:, 1]], -1), NORMAL=np.stack([n[:, 0], n[:, 2], -n[:, 1]], -1), TEXCOORD_0=np.stack([w["UV"][u][:, 0], 1 - w["UV"][u][:, 1]], -1))
            if lm: a["TEXCOORD_1"] = np.stack([w["L"][u][:, 0], 1 - w["L"][u][:, 1]], -1)
            else:
                for h, k in enumerate(("vc0", "vc1")):
                    fn = (room.mixf, room.dirtf)[h].get(node)
                    if k in w or fn: a["_VL%d" % h] = np.concatenate([enc(w[k][u]) if k in w else np.zeros((len(u), 3), np.uint8), np.zeros((len(u), 1), np.uint8) if fn is None else (np.clip(fn(w["P"][u], w["N"][u], m), 0, 1) * 255 + .5).astype(np.uint8).reshape(-1, 1)], 1)
                if node in room.dirtf: room.meta["dirt"] = sorted(set(room.meta.get("dirt", [])) | {m})
            prims.append(dict(node=node, mat=m, lm=lm, attr=a, idx=inv.reshape(-1, 3), origin=[o[0], o[2], -o[1]]))
    write_glb(f"{outdir}/{room.name}.glb", prims, dict(room.meta, name=room.name))
    for k, v in room.out.items(): Image.fromarray(enc(v, True)[::-1]).save(f"{outdir}/{room.name}_{k}.webp", quality=92, method=5)
    print("  exported", room.name, "tris", sum(len(p["idx"]) for p in prims), "prims", len(prims), flush=True)


def write_glb(path, prims, extras=None, skins=None, morph=None):
    bin_ = bytearray(); bv = []; acc = []
    def put(a, target):
        a = np.ascontiguousarray(a)
        while len(bin_) % 4: bin_.append(0)
        bv.append(dict(buffer=0, byteOffset=len(bin_), byteLength=a.nbytes, target=target)); bin_.extend(a.tobytes()); return len(bv) - 1
    def accessor(a, target=34962, norm=False):
        ct = {np.dtype("float32"): 5126, np.dtype("uint8"): 5121, np.dtype("uint16"): 5123, np.dtype("uint32"): 5125}[a.dtype]; n = 1 if a.ndim == 1 else a.shape[1]; d = dict(bufferView=put(a, target), componentType=ct, count=len(a), type={1: "SCALAR", 2: "VEC2", 3: "VEC3", 4: "VEC4", 16: "MAT4"}[n])
        if norm: d["normalized"] = True
        if ct == 5126 and n == 3: d["min"] = a.min(0).tolist(); d["max"] = a.max(0).tolist()
        acc.append(d); return len(acc) - 1
    mats = []; meshes = {}; nodes = {}
    for p in prims:
        mn = p["mat"] + ("@lm" if p.get("lm") else ""); 
        if mn not in mats: mats.append(mn)
        at = {k: accessor(v.astype(np.float32) if v.dtype.kind == "f" else v, norm=v.dtype == np.uint8 and not k.startswith("JOINTS")) for k, v in p["attr"].items()}
        idx = p["idx"].astype(np.uint32).ravel(); idx = idx.astype(np.uint16) if idx.max() < 65535 else idx
        pr = dict(attributes=at, indices=accessor(idx, 34963), material=mats.index(mn))
        if p.get("targets"): pr["targets"] = [{k: accessor(v.astype(np.float32)) for k, v in t.items()} for t in p["targets"]]
        meshes.setdefault(p["node"], []).append(pr); nodes[p["node"]] = p
    J = dict(asset=dict(version="2.0", generator="muskin"), extras=extras or {}, scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=[], meshes=[], materials=[dict(name=m, pbrMetallicRoughness=dict(metallicFactor=0)) for m in mats])
    for i, (n, prs) in enumerate(meshes.items()):
        me = dict(name=n, primitives=prs)
        if nodes[n].get("tnames"): me["extras"] = dict(targetNames=nodes[n]["tnames"]); me["weights"] = [0] * len(nodes[n]["tnames"])
        J["meshes"].append(me); nd = dict(name=n, mesh=i, translation=[float(q) for q in nodes[n].get("origin", [0, 0, 0])])
        if skins: nd["skin"] = 0
        J["nodes"].append(nd)
    if skins:
        base = len(J["nodes"]); par = skins["parents"]
        for i, n in enumerate(skins["names"]):
            nd = dict(name=n, translation=[float(q) for q in skins["local"][i]]); ch = [base + k for k, q in enumerate(par) if q == i]
            if ch: nd["children"] = ch
            J["nodes"].append(nd)
        J["scenes"][0]["nodes"] += [base + i for i, q in enumerate(par) if q < 0]
        J["skins"] = [dict(joints=[base + i for i in range(len(par))], inverseBindMatrices=accessor(skins["ibm"].astype(np.float32), None) if False else accessor(skins["ibm"].reshape(-1, 16).astype(np.float32)))]
    J["bufferViews"], J["accessors"] = bv, acc
    while len(bin_) % 4: bin_.append(0)
    J["buffers"] = [dict(byteLength=len(bin_))]; js = json.dumps(J, separators=(",", ":"), default=float).encode(); js += b" " * (-len(js) % 4)
    with open(path, "wb") as f: f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(bin_)) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(bin_), 0x004E4942) + bytes(bin_))
