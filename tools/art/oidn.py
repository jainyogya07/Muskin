"""Open Image Denoise from the Blender package, for light maps: one filter run per light group (every channel of our maps is its own light, not a colour)."""
import ctypes as C, os, numpy as np
_L = None
def _lib():
    global _L
    if _L is None:
        import bpy, site
        p = [q for q in (os.path.join(d, "bpy/lib/libOpenImageDenoise.so.2") for d in site.getsitepackages()) if os.path.exists(q)][0]; l = C.CDLL(p); v, s, z = C.c_void_p, C.c_char_p, C.c_size_t
        for n, r, a in (("oidnNewDevice", v, [C.c_int]), ("oidnCommitDevice", None, [v]), ("oidnSetDeviceInt", None, [v, s, C.c_int]), ("oidnGetDeviceError", C.c_int, [v, C.POINTER(s)]), ("oidnNewFilter", v, [v, s]), ("oidnSetSharedFilterImage", None, [v, s, v, C.c_int, z, z, z, z, z]), ("oidnSetFilterBool", None, [v, s, C.c_bool]), ("oidnCommitFilter", None, [v]), ("oidnExecuteFilter", None, [v]), ("oidnReleaseFilter", None, [v]), ("oidnReleaseDevice", None, [v])): f = getattr(l, n); f.restype = r; f.argtypes = a
        _L = l
    return _L


def lightmap(a, cover=None, threads=2):
    """a (h, w, 3) float32: three light groups. cover = texels that were baked; the rest is filled with the nearest one first, so that no chart border looks like an edge"""
    from scipy import ndimage as nd
    l = _lib(); a = np.maximum(a.astype(np.float32), 0)
    if cover is not None and not cover.all(): i = nd.distance_transform_edt(~cover, return_distances=False, return_indices=True); a = a[i[0], i[1]]
    d = l.oidnNewDevice(1); l.oidnSetDeviceInt(d, b"numThreads", threads); l.oidnCommitDevice(d); o = np.empty_like(a); h, w = a.shape[:2]
    for c in range(a.shape[2]):
        if a[..., c].max() < 1e-6: o[..., c] = a[..., c]; continue
        x = np.ascontiguousarray(np.repeat(a[..., c:c + 1], 3, 2)); y = np.empty_like(x); f = l.oidnNewFilter(d, b"RT")
        for n, q in ((b"color", x), (b"output", y)): l.oidnSetSharedFilterImage(f, n, q.ctypes.data, 3, w, h, 0, 0, 0)
        l.oidnSetFilterBool(f, b"hdr", True); l.oidnCommitFilter(f); l.oidnExecuteFilter(f); m = C.c_char_p(); e = l.oidnGetDeviceError(d, C.byref(m)); l.oidnReleaseFilter(f)
        if e: raise RuntimeError(m.value)
        o[..., c] = y.mean(-1)
    l.oidnReleaseDevice(d); return np.maximum(o, 0)
