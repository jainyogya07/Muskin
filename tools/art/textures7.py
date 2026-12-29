"""python textures7.py : jacket_wet, the waxed cotton of Muskin's jacket (0.5 m a tile): twill, soft damp, a felled seam along the sleeve, a few beads of rain"""
import os, numpy as np
from PIL import Image
T = os.environ.get("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex"); N = 1024; r = np.random.default_rng(215); MM = 500 / N
fx = np.fft.fftfreq(N)[:, None] * N; fy = np.fft.fftfreq(N)[None] * N; fr = np.hypot(fx, fy) + 1e-6


def noise(lo, hi, p=1.0, ani=(1, 1)):
    """tileable band of noise, wave length lo..hi mm"""
    f = np.hypot(fx * ani[0], fy * ani[1]) / 500 + 1e-9; m = 1 / f; k = np.exp(-(np.clip(np.log(m / hi), 0, None) / .35) ** 2 - (np.clip(np.log(lo / m), 0, None) / .35) ** 2) * m ** p; z = np.fft.ifft2(np.fft.fft2(r.normal(0, 1, (N, N))) * k).real; return (z - z.mean()) / z.std()


ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); Y, X = np.mgrid[0:N, 0:N].astype(float)                                          # X round the arm, Y along it
p = 2 * np.pi / N; tw = .5 + .5 * np.sin((X * 208 + Y * 208) * p); th = .5 + .5 * np.sin((X * 208 - Y * 104) * p + 1.5 * noise(3, 9)); slub = noise(.8, 14, .4, (1, 6)) * .5 + noise(.8, 14, .4, (6, 1)) * .5
h = .050 * tw + .018 * th + .020 * slub + .55 * noise(16, 70, 1.0, (.6, 1.4)) * .35 + .10 * noise(5, 14, .6)                                                                             # mm
damp = ss(noise(60, 240, 1.2) + .35 * noise(8, 40), -.9, 1.3); wear = ss(noise(3, 30, .5) + .6 * noise(40, 120), 1.0, 2.4)
xs = 300.; d = (X - xs) * MM; lap = ss(d, -.5, .5) * ss(-d, -11.5, -10.5); h += .42 * lap; stitch = np.zeros((N, N))
for o in (2.0, 9.0): s = np.exp(-(((d - o) / .34) ** 2)); q = (Y * MM % 3.125) / 3.125; on = ss(q, .05, .20) * ss(-q, -.85, -.70); stitch = np.maximum(stitch, s * on); h -= .16 * np.exp(-(((d - o) / .8) ** 2)) * (1 - on * .6)
h += .20 * stitch; bead = np.zeros((N, N)); hb = np.zeros((N, N))
for _ in range(46):
    x, y = r.uniform(0, N, 2); R = r.uniform(.5, 1.25) / MM; dx = (X - x + N / 2) % N - N / 2; dy = (Y - y + N / 2) % N - N / 2; w = 1 - (dx * dx + dy * dy * .8) / (R * R); hb = np.maximum(hb, np.sqrt(np.clip(w, 0, 1)) * R * MM * .55); bead = np.maximum(bead, ss(w, 0, .15))
h = h * (1 - bead * .8) + hb
base = np.array([.0175, .0182, .0146]); a = base[None, None] * (1 + .10 * tw[..., None] - .08 * th[..., None] + .07 * slub[..., None]) * (1 - .34 * damp[..., None]) * (1 + .40 * wear[..., None] * [1, .98, .92]); a = a * (1 - .25 * (lap * (1 - lap) * 4)[..., None]); a = a * (1 - stitch[..., None]) + stitch[..., None] * np.array([.060, .056, .040]); a *= (1 - .30 * bead)[..., None]
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055); gy, gx = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * MM), (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * MM); n = np.stack([-gx, gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
cav = np.clip(1 - .9 * np.clip((nb := h * 0 + h) - np.roll(h, 2, 0), 0, .1) / .1 * .25, 0, 1); rough = np.clip(.80 - .22 * damp + .05 * slub * .5 - .05 * wear, .45, .95) * (1 - bead) + .07 * bead; im = lambda q: Image.fromarray((np.clip(q, 0, 1) * 255 + .5).astype(np.uint8))
im(srgb(a)).save(f"{T}/jacket_wet_a.png"); im(n * .5 + .5).save(f"{T}/jacket_wet_n.png"); im(np.stack([cav, rough, 0 * rough], -1)).save(f"{T}/jacket_wet_r.png"); print("jacket", srgb(a).mean((0, 1)), rough.mean())
