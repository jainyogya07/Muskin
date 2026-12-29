// Way finding inside one room: a grid of 25 cm, made from the same boxes the player bumps into. next(from, to) = the furthest point on the shortest way that can be reached in a straight line.
import { v3 } from './space.js';
export function createNav(ctx, box, { cell = 0.25, r = 0.36, h = 1.6 } = {}) {
  const [x0, y0, x1, y1] = box, W = Math.ceil((x1 - x0) / cell), H = Math.ceil((y1 - y0) / cell), free = new Uint8Array(W * H), D = new Float32Array(W * H), Q = new Int32Array(W * H * 4), out = v3(0, 0, 0); let lastT = -1, tick = 0;
  const far = (c, x, y) => { if (c.b) { const b = c.b; return Math.hypot(x - Math.min(Math.max(x, b[0]), b[2]), y - Math.min(Math.max(y, b[1]), b[3])); } if (c.c) return Math.hypot(x - c.c[0], y - c.c[1]) - c.c[2]; if (c.s) { const s = c.s, ux = s[2] - s[0], uy = s[3] - s[1], t = Math.min(1, Math.max(0, ((x - s[0]) * ux + (y - s[1]) * uy) / (ux * ux + uy * uy + 1e-9))); return Math.hypot(x - s[0] - ux * t, y - s[1] - uy * t) - (c.t ?? 0.1) / 2; } return 9; };
  const scan = () => { const C = ctx.world.colliders.filter((c) => c.on && !(c.z && (c.z[0] >= h || c.z[1] <= 0.28))); for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const x = x0 + (i + 0.5) * cell, y = y0 + (j + 0.5) * cell; free[j * W + i] = C.every((c) => far(c, x, y) > r) ? 1 : 0; } lastT = -1; };
  const ix = (x, y) => { const i = Math.min(W - 1, Math.max(0, Math.floor((x - x0) / cell))), j = Math.min(H - 1, Math.max(0, Math.floor((y - y0) / cell))); return j * W + i; };
  const near = (k) => { if (free[k]) return k; const i0 = k % W, j0 = (k / W) | 0; let b = k, bd = 1e9; for (let R = 1; R < 9 && bd > 1e8; R++) for (let j = Math.max(0, j0 - R); j <= Math.min(H - 1, j0 + R); j++) for (let i = Math.max(0, i0 - R); i <= Math.min(W - 1, i0 + R); i++) { const d = (i - i0) ** 2 + (j - j0) ** 2; if (free[j * W + i] && d < bd) { bd = d; b = j * W + i; } } return b; };
  const flood = (t) => { D.fill(1e9); let a = 0, b = 0; D[t] = 0; Q[b++] = t; while (a < b && b < Q.length - 8) { const k = Q[a++], i = k % W, j = (k / W) | 0; for (let dj = -1; dj <= 1; dj++) for (let di = -1; di <= 1; di++) { if (!di && !dj) continue; const u = i + di, v = j + dj; if (u < 0 || v < 0 || u >= W || v >= H) continue; const n = v * W + u; if (!free[n] || (di && dj && (!free[j * W + u] || !free[v * W + i]))) continue; const d = D[k] + (di && dj ? 1.4142 : 1); if (d < D[n] - 1e-4) { D[n] = d; Q[b++] = n; } } } lastT = t; };
  const clear = (ax, ay, bx, by) => { const L = Math.hypot(bx - ax, by - ay), n = Math.ceil(L / (cell * 0.5)); for (let i = 1; i <= n; i++) { const t = i / n; if (!free[ix(ax + (bx - ax) * t, ay + (by - ay) * t)]) return false; } return true; };
  scan();
  return {
    scan, clear: (a, b) => clear(a.x, -a.z, b.x, -b.z), open: (x, y) => !!free[ix(x, y)],
    /** where to walk now (Vector3, reused); null when already there */
    next(from, to) {
      const ax = from.x, ay = -from.z, bx = to.x, by = -to.z; if (clear(ax, ay, bx, by)) return out.copy(to); const t = near(ix(bx, by)); if (t !== lastT || tick++ > 400) { tick = 0; flood(t); } let k = near(ix(ax, ay)), best = k; if (D[k] > 1e8) return out.copy(to);
      for (let n = 0; n < 60 && D[k] > 0; n++) { const i = k % W, j = (k / W) | 0; let q = k; for (let dj = -1; dj <= 1; dj++) for (let di = -1; di <= 1; di++) { const u = i + di, v = j + dj; if (u < 0 || v < 0 || u >= W || v >= H) continue; const m = v * W + u; if (D[m] < D[q] && !(di && dj && (!free[j * W + u] || !free[v * W + i]))) q = m; } if (q === k) break; k = q; const x = x0 + (k % W + 0.5) * cell, y = y0 + (((k / W) | 0) + 0.5) * cell; if (n < 1 || clear(ax, ay, x, y)) best = k; else break; }
      return out.copy(v3(x0 + (best % W + 0.5) * cell, y0 + (((best / W) | 0) + 0.5) * cell, 0));
    },
  };
}
