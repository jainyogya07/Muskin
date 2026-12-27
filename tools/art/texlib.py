"""Tileable PBR texture helpers. Everything is periodic, so no seams."""
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image

N = 2048
_f = np.fft.fftfreq(N) * N
_kx, _ky = np.meshgrid(_f[: N // 2 + 1].copy() if False else np.fft.rfftfreq(N) * N, _f)


def norm(a, lo=0.0, hi=1.0):
    a = a - a.min()
    m = a.max()
    return lo + (hi - lo) * (a / m if m > 0 else a)


def noise(seed, lo=2, hi=1024, beta=1.8, sx=1.0, sy=1.0):
    """Fractal noise, power falls as k^-beta between lo and hi. sx/sy stretch it."""
    r = np.random.default_rng(seed)
    k = np.sqrt((_kx * sx) ** 2 + (_ky * sy) ** 2)
    amp = np.where((k >= lo) & (k <= hi), np.maximum(k, 1e-6) ** (-beta / 1.0), 0)
    ph = r.uniform(0, 2 * np.pi, k.shape)
    a = np.fft.irfft2(amp * np.exp(1j * ph) * r.rayleigh(1, k.shape), s=(N, N))
    a = (a - a.mean()) / (a.std() + 1e-9)
    return a.astype(np.float32)


def n01(*a, **k):
    return np.clip(noise(*a, **k) * 0.22 + 0.5, 0, 1)


def uv():
    t = (np.arange(N, dtype=np.float32) + 0.5) / N
    return np.meshgrid(t, t)


def voronoi(seed, n, jitter_pts=None, k=2, warp=None):
    r = np.random.default_rng(seed)
    p = jitter_pts if jitter_pts is not None else r.random((n, 2))
    t = cKDTree(np.mod(p, 1.0), boxsize=1.0)
    u, v = uv()
    if warp is not None:
        u = np.mod(u + warp[0], 1.0)
        v = np.mod(v + warp[1], 1.0)
    d, i = t.query(np.stack([np.mod(u, 1 - 1e-7), np.mod(v, 1 - 1e-7)], -1).reshape(-1, 2), k=k, workers=1)
    return d.reshape(N, N, k).astype(np.float32), i.reshape(N, N, k), p


def blur(a, s):
    return nd.gaussian_filter(a, s, mode="wrap")


def smooth(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    t = np.asarray(t)
    if np.ndim(t) == 2 and (np.ndim(a) == 3 or np.ndim(b) == 3 or np.shape(a) == (3,)):
        t = t[..., None]
    return a * (1 - t) + b * t


def col(hexs):
    h = hexs.lstrip("#")
    return np.array([int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def ramp(t, *stops):
    """stops: (pos, hex)…"""
    ps = [s[0] for s in stops]
    cs = np.stack([col(s[1]) for s in stops])
    return np.stack([np.interp(t, ps, cs[:, i]) for i in range(3)], -1).astype(np.float32)


def normal(h, strength):
    """h in units where 1 == strength texels of depth."""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 * strength
    n = np.stack([-dx, dy, np.ones_like(h)], -1)  # GL convention, +Y up in image space
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n


def ao(h, amt=1.0, scales=(4, 14, 40)):
    a = np.ones_like(h)
    for s in scales:
        a -= np.clip(blur(h, s) - h, 0, None) * amt * 1.4
    return np.clip(a, 0.15, 1)


def save(out, name, alb, h, rough, strength, metal=0.0, aoamt=1.0, size=None):
    n = normal(h, strength)
    o = ao(h, aoamt)
    alb = np.clip(alb, 0, 1) * (0.55 + 0.45 * o[..., None])
    r = np.clip(np.broadcast_to(rough, h.shape), 0.04, 1)
    m = np.clip(np.broadcast_to(metal, h.shape), 0, 1)
    ims = {
        "a": Image.fromarray((alb * 255 + 0.5).astype(np.uint8)),
        "n": Image.fromarray(((n * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)),
        "r": Image.fromarray((np.stack([o, r, m], -1) * 255 + 0.5).astype(np.uint8)),
    }
    for k, im in ims.items():
        if size:
            im = im.resize((size, size), Image.LANCZOS)
        im.save(f"{out}/{name}_{k}.png", compress_level=1)
