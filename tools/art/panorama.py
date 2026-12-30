"""python panorama.py NAME N.png E.png S.png W.png   four square pictures of a place (fov 90, looking north, east, south, west) -> TEXDIR/pan_NAME_a.png (unrolled, 2048 x 512, x = clockwise from north, y = height over distance .7 .. -.7)
and TEXDIR/pan_NAME_smear_a.png (256 x 512: every lamp drawn out over .03 of a turn, square root of light / 4). src/fx/streaks.js puts them round a platform that turns.
Pictures: node tools/shot.mjs "dev/stage.html?place=maidan&post=grain:0,vignette:0,contrast:1&cam=-12,45,3.85&to=-12,55,3.85&fov=90" N.png --size=1024x1024"""
import sys, os, numpy as np
from PIL import Image
T = os.environ.get("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
def unroll(files, W=2048, H=512, HR=.70):
    F = [np.asarray(Image.open(f).convert("RGB"), np.float32) / 255 for f in files]; n = F[0].shape[0] - 1; a = (np.arange(W) + .5) / W * 2 * np.pi; h = HR - (np.arange(H) + .5) / H * 2 * HR; o = np.zeros((H, W, 3), np.float32)
    for i in range(4):
        d = (a - i * np.pi / 2 + np.pi) % (2 * np.pi) - np.pi; m = np.abs(d) <= np.pi / 4 + 1e-6; z = 1 / np.cos(d[m]); X = np.broadcast_to(((np.tan(d[m]) * .5 + .5) * n)[None], (H, m.sum())); Y = (.5 - h[:, None] * z[None] * .5) * n; x0, y0 = np.clip(X.astype(int), 0, n - 1), np.clip(Y.astype(int), 0, n - 1); fx, fy = (X - x0)[..., None], np.clip(Y - y0, 0, 1)[..., None]; im = F[i]
        o[:, m] = im[y0, x0] * (1 - fx) * (1 - fy) + im[y0, x0 + 1] * fx * (1 - fy) + im[y0 + 1, x0] * (1 - fx) * fy + im[y0 + 1, x0 + 1] * fx * fy
    return o
if __name__ == "__main__":
    name, files = sys.argv[1], sys.argv[2:6]; o = unroll(files); Image.fromarray((np.clip(o, 0, 1) * 255 + .5).astype(np.uint8)).save(f"{T}/pan_{name}_a.png")
    lin = o ** 2.2; l = lin.max(-1, keepdims=True); t = np.clip((l - .42) / .45, 0, 1); lin = lin * (.32 + 16 * t * t * (3 - 2 * t)); W = lin.shape[1]; k = np.zeros(W); w = int(W * .03); k[:w] = 1 - np.abs(np.linspace(-1, 1, w)) ** 4; k /= k.sum(); k = np.roll(k, -w // 2); s = np.fft.irfft(np.fft.rfft(lin, axis=1) * np.fft.rfft(k)[None, :, None], W, axis=1); s = s.reshape(s.shape[0], 256, W // 256, 3).mean(2); print("smear peak", s.max(), "mean", s.mean()); Image.fromarray((np.clip(s / 4, 0, 1) ** .5 * 255 + .5).astype(np.uint8)).save(f"{T}/pan_{name}_smear_a.png")
