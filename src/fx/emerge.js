// Somebody climbs out of the television: hand, head, shoulders over the edge, a fall, and then he stands up in the room.
// The wall hides what is still inside, so nothing has to be cut. u runs from 0 (inside) to 1 (on the floor, folded up).
import * as THREE from 'three';
import { clamp, lerp, v3 } from '../core/space.js';

const e = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); }, v = new THREE.Vector3(), w = new THREE.Vector3(), AX = new THREE.Vector3();
//        u     soles y  soles z  pitch  roll
const K = [[0.00, 15.75, 1.36, 76, 0], [0.16, 15.45, 1.34, 76, 3], [0.30, 14.75, 1.36, 74, -4], [0.44, 14.30, 1.36, 76, 5], [0.58, 13.96, 1.52, 84, -3], [0.72, 13.62, 1.98, 108, 4], [0.82, 13.20, 2.02, 116, 0], [0.90, 11.95, 0.55, 62, -5], [0.95, 11.45, 0.00, 22, 0], [1.00, 11.42, 0.00, 6, 0]];

/** put him where he is at u; look = a point he turns to. Returns the same object for the actor's `hang` */
export function emergeAt(tv, a, u, { x = tv.centre.x, big = 1 } = {}) {
  let i = 0; while (i < K.length - 2 && K[i + 1][0] < u) i++; const A = K[i], B = K[i + 1], t = clamp((u - A[0]) / (B[0] - A[0])), k = i >= 6 ? t : t * t * (3 - 2 * t), h = (a.hang ??= { p: new THREE.Vector3() }), D = Math.PI / 180, wall = -tv.centre.z; if (!h.hl) { h.hl = new THREE.Vector3(); h.hr = new THREE.Vector3(); }
  h.yaw = Math.PI; h.pitch = lerp(A[3], B[3], k) * D; h.roll = lerp(A[4], B[4], k) * D; h.p.copy(v3(x, wall - 12.86 + lerp(A[1], B[1], k) + (big - 1) * 1.6 * (1 - e(0.7, 0.95, u)), lerp(A[2], B[2], k)));
  // hands: the left one feels its way out first, then both hold the edge of the set, then the floor
  const g = e(0.02, 0.14, u) * (1 - e(0.26, 0.34, u)), ed = e(0.26, 0.36, u), er = e(0.18, 0.28, u), fl = e(0.60, 0.72, u), fr = e(0.66, 0.78, u), up = e(0.90, 1, u); h.L = h.hl; h.R = h.hr;
  h.hl.copy(v3(x + 0.30, wall + 0.62 - 1.02 * e(0, 0.14, u), 2.02 - 0.12 * g)); v.copy(v3(x + 0.66, wall - 0.07, 1.345)); h.hl.lerp(v, ed); v.copy(v3(x + 0.42, wall - 1.30, 0.05)); h.hl.lerp(v, fl); h.kL = 1 - up;
  h.hr.copy(v3(x - 0.32, wall + 0.6, 1.9)); v.copy(v3(x - 0.62, wall - 0.08, 1.36)); h.hr.lerp(v, er); v.copy(v3(x - 0.44, wall - 1.18, 0.06)); h.hr.lerp(v, fr); h.kR = 1 - up; return h;
}

/** the whole scene. o: { sec, poses: [inside, crawl, landed], step(u), slam(), jerk } ; resolves when he lies folded on the floor and stands on his own feet */
export async function comeOut(ctx, s, a, tv, o = {}) {
  const { sec = 5.2, poses = ['fhHunt', 'fhHunt', 'fhKneel'], jerk = 9, big = 1, step, slam } = o, was = a.look; tv.leave(a); a.solid = false; a.hang = null; emergeAt(tv, a, 0, { big }); a.show(true); a.to(poses[0], 0); a.look = true; const seen = tv.centre.z; let u = 0, hit = false, bank = 0, hold = 0;
  await new Promise((done) => { const off = s.loop((dt) => { // he moves in skips, like his own broadcast
    bank += dt / sec; hold -= dt; if (hold <= 0 || u > 0.80) { u = Math.min(1, u + bank); bank = 0; hold = (0.6 + Math.random() * 0.9) / jerk; if (u < 0.8 && Math.random() < 0.14) hold += 0.22; }
    emergeAt(tv, a, u, { big }); const h = a.hang; tv.ripple(0, h.L.z < seen + 0.5 ? h.L : null, 0.9 * e(0.03, 0.08, u) * (1 - e(0.30, 0.40, u))); if (u > 0.12) { a.eye(w); tv.ripple(1, AX.copy(w), 1.1 * e(0.14, 0.24, u) * (1 - e(0.5, 0.66, u))); a.rig.world('hips', v); tv.ripple(2, v, 0.8 * e(0.45, 0.6, u) * (1 - e(0.84, 0.9, u))); }
    if (u > 0.55 && a.pose === poses[0] && poses[1] !== poses[0]) a.to(poses[1], 0.4); if (u > 0.84 && a.pose !== poses[2]) a.to(poses[2], 0.18); step?.(u); if (!hit && u > 0.935) { hit = true; slam?.(); } if (u >= 1) { off(); done(); return false; } }); });
  for (let i = 0; i < 3; i++) tv.ripple(i, null, 0); const p = a.hang.p.clone(); a.hang = null; a.place(p, Math.PI); a.look = was; return a;
}
