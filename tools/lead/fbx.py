import bpy, sys, os
for f in sys.argv[1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try: bpy.ops.import_scene.fbx(filepath=f)
    except Exception as e: print(f, "ERR", str(e)[:200]); continue
    for o in bpy.data.objects:
        if o.type != "MESH": print(os.path.basename(f), o.type, o.name); continue
        m = o.data; m.calc_loop_triangles(); d = o.dimensions
        print(os.path.basename(f), o.name, "tris", len(m.loop_triangles), "dim", [round(x, 2) for x in d], "mats", [q.name for q in m.materials], "uv", [u.name for u in m.uv_layers], "col", len(m.color_attributes))
