import bpy, sys, os, numpy as np
from mathutils import Matrix
out = sys.argv[1]
for f in sys.argv[2:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f)
    for o in bpy.data.objects:
        if o.type != "MESH" or "Collision" in o.name or "LOD3" in o.name: continue
        m = o.data; m.calc_loop_triangles(); n = len(m.loop_triangles); vi = np.zeros(n * 3, int); li = np.zeros(n * 3, int); mi = np.zeros(n, int); m.loop_triangles.foreach_get("vertices", vi); m.loop_triangles.foreach_get("loops", li); m.loop_triangles.foreach_get("material_index", mi)
        co = np.zeros(len(m.vertices) * 3); m.vertices.foreach_get("co", co); co = co.reshape(-1, 3); M = np.array(o.matrix_world); co = co @ M[:3, :3].T + M[:3, 3]; uv = np.zeros(len(m.loops) * 2); m.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); nr = np.zeros(len(m.loops) * 3); m.corner_normals.foreach_get("vector", nr); nr = nr.reshape(-1, 3) @ np.linalg.inv(M[:3, :3]); nr /= np.linalg.norm(nr, axis=1, keepdims=True) + 1e-9
        col = None
        if len(m.color_attributes): a = m.color_attributes[0]; c = np.zeros(len(a.data) * 4); a.data.foreach_get("color", c); col = c.reshape(-1, 4); col = col[li] if a.domain == "CORNER" else col[vi]
        np.savez_compressed(f"{out}/{o.name}.npz", V=co[vi].reshape(-1, 3, 3), UV=uv[li].reshape(-1, 3, 2), N=nr[li].reshape(-1, 3, 3), M=mi, names=np.array([q.name for q in m.materials]), **({"C": col.reshape(-1, 3, 4)} if col is not None else {}))
        p = co[vi]; print(o.name, n, "lo", p.min(0).round(2), "hi", p.max(0).round(2), [(q, uv[li].reshape(-1, 3, 2)[mi == k].reshape(-1, 2).min(0).round(2).tolist(), uv[li].reshape(-1, 3, 2)[mi == k].reshape(-1, 2).max(0).round(2).tolist(), int((mi == k).sum())) for k, q in enumerate([q.name for q in m.materials])], "col", None if col is None else col.min(0).round(2).tolist() + col.max(0).round(2).tolist())
