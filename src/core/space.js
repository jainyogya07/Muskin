// House numbers (architecture PDF, JSON metadata, scene scripts) are x east, y north, z up. three.js is x, y up, -z north.
import { Vector3 } from 'three';
export const v3 = (x, y, z = 0) => new Vector3(x, z, -y);
export const set3 = (out, x, y, z = 0) => out.set(x, z, -y);
export const house = (v) => [v.x, -v.z, v.y];
export const rad = (d) => (d * Math.PI) / 180;
export const yawTo = (from, to) => Math.atan2(to.x - from.x, -(to.z - from.z)); // radians, 0 = north, + = east (clockwise)
export const wrap = (a) => ((((a + Math.PI) % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI)) - Math.PI;
export const clamp = (x, a = 0, b = 1) => (x < a ? a : x > b ? b : x);
export const lerp = (a, b, k) => a + (b - a) * k;
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const damp = (a, b, rate, dt) => a + (b - a) * (1 - Math.exp(-rate * dt)); // frame rate independent
export const ease = {
  linear: (k) => k, in: (k) => k * k, out: (k) => 1 - (1 - k) * (1 - k), inOut: (k) => k * k * (3 - 2 * k),
  outBack: (k) => 1 + 2.7 * (k - 1) ** 3 + 1.7 * (k - 1) ** 2, snap: (k) => 1 - (1 - k) ** 5,
};
let seed = 1; // small deterministic noise, no allocation
export const rand = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
export const noise = (t) => { const i = Math.floor(t), f = t - i, h = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }; const u = f * f * (3 - 2 * f); return (h(i) * (1 - u) + h(i + 1) * u) * 2 - 1; };
