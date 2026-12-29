// Dadi: what she has for eyes is wool. It runs down to her needles, and she knits whoever stands in front of her into it.
// She herself is only in the mirror (film 'only'). Without a mirror one sees what she holds: two needles, and something very small that hangs from them.
import * as THREE from 'three';
import { createGuest } from './guest.js';
import { createThings } from '../fx/props.js';
import { createStrands } from '../fx/strand.js';
import { SHADE } from '../fx/mirror.js';
import { clamp, damp, noise } from '../core/space.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), a = V(), b = V(), d = V(), at = V(), q = new THREE.Quaternion(), Y = V(0, 1, 0) /* the needles lie along +y */, RUN = 1.05 /* radius of the runners of her chair */;
const HAND = { index: 0.42, mid: 0.72, ring: 0.8, pinky: 0.85, thumb: 0.5 }, turn = (x) => Math.atan2(Math.sin(x), Math.cos(x));

/** scale: she is a head taller than she should be. D.man = { pos, yaw } of him she knits in; D.work 0..1 her arms around him; D.knit 0..1 the needles at work; D.behind, D.side: where she stands.
 *  D.alone = { x, f, u }: she has the needles before herself (to the right, forward, up from her feet, or from the chair she sits in: g.seat, g.tilt); D.way = { pos, yaw, speed } then moves her */
export async function createDadi(ctx, s, { scale = 1.12 } = {}) {
  const g = await createGuest(ctx, 'dadi'), T = await createThings(ctx, s), N = [0, 1].map(() => T.thing('needle', { h: 0, wrap: 0.2 })), S = T.thing('sweater', { h: 0, wrap: 0.3 }), W = createStrands(ctx, 4, { r: 0.0014 }), L = createStrands(ctx, 1, { r: 0.0019, seg: 26 });
  s?.keep?.(() => D.dispose()); g.rig.object.scale.setScalar(scale); g.solid = false; await T.ready(); S.root.rotation.order = 'YXZ';
  const tip = [V(), V()], end = [V(), V()], eye = [V(), V()], palm = [V(), V()], K = V(), me = { pos: V(), yaw: 0 }, sw = { x: 0, z: 0, vx: 0, vz: 0, px: 0, pz: 0, on: false }, sg = { a: 0, v: 0, px: 0, pz: 0, vx: 0, vz: 0, on: false }; let t = 0, click = 0, k0 = 0, mood = 0, M = me;
  const D = {
    g, things: T, needles: N, wool: W, line: L, small: S, man: null, work: 0, knit: 0, behind: 0.50, side: 0.20, alone: null, way: null, /** where the stitches are, on him: to the right, forward, up */ at: V(0, 0.235, 1.24), look: null, follow: true, /** the ball her thread comes from */ ball: null, onStitch: null, K,
    /** beside him she works on (or herself): right, forward, up */
    on(r, f, u, o = V()) { const sn = Math.sin(M.yaw), c = Math.cos(M.yaw); if (M === me && g.seat && g.tilt) { const ct = Math.cos(g.tilt), st = Math.sin(g.tilt); [f, u] = [f * ct - u * st, u * ct + f * st]; } return o.set(M.pos.x + c * r + sn * f, M.pos.y + u, M.pos.z + sn * r - c * f); },
    /** the same for a direction */ off(r, f, u, o) { const sn = Math.sin(M.yaw), c = Math.cos(M.yaw); return o.set(c * r + sn * f, u, sn * r - c * f); },
    show(on = true) { g.show(on); W.show(on); L.show(on && !!D.ball); S.show(on && !!D.alone); N.forEach((n) => n.show(on)); return D; }, get visible() { return g.on; },
    /** she herself: only behind glass, or everywhere */ film(mir, how) { mir.film(g.root, how); mir.film(W.group, how); return D; }, /** nobody sits there, but the torch throws her shadow on the wall (where there are shadows) */ shade(on = true) { const l = ctx.player.light; if (!l.castShadow) return false; for (const m of g.meshes) on && /^(sari|sari_b|dadi|dadih|blouse)$/.test(m.name) ? m.layers.enable(SHADE) : m.layers.disable(SHADE); l.shadow.camera.layers.mask = on ? 1 | 1 << SHADE : 1; return true; },
    /** the chair she sits in: forward tilt < 0 */ lean(k) { g.tilt = k; return RUN * (1 - Math.cos(k)); },
    /** at once where she belongs */ jump() { if (D.man && !D.alone) { M = D.man; D.on(D.side, -D.behind, 0, g.pos); g.yaw = M.yaw; g.place(g.pos, g.yaw); g.drive = null; } sw.on = sg.on = false; return D; },
    update(dt, target) {
      if (!g.on) return; t += dt; const al = D.alone, m = al ? me : D.man, h = al ? 1 : D.work, kn = D.knit; mood = damp(mood, kn, 4, dt);
      if (al) g.drive = D.way; else if (m && D.follow) { M = m; D.on(D.side, -D.behind, 0, a); const k = 1 - Math.exp(-dt * 5); if (!g.drive || g.drive === D.way) g.drive = { pos: g.pos.clone(), yaw: g.yaw, speed: 0 }; g.drive.pos.lerp(a, k); g.drive.yaw += turn(m.yaw - g.drive.yaw) * k; g.drive.speed = 0; } else g.drive = null;
      if (al) { me.pos.copy(g.drive?.pos ?? g.pos); me.yaw = g.drive?.yaw ?? g.yaw; at.set(al.x ?? 0, al.f, al.u); } else at.copy(D.at); if (m) { M = m; D.on(at.x, at.y, at.z, K); }
      // the needles cross at the stitch and change places three times a second
      const c = (t * 2.7) % 1, beat = Math.floor(t * 2.7); if (beat !== k0) { k0 = beat; if (kn > 0.4 && h > 0.8) { click ^= 1; D.onStitch?.(click, K); } } const e = Math.sin(c * Math.PI);
      for (let i = 0; i < 2; i++) {
        const sd = i ? 1 : -1, hd = g.hand[i ? 'R' : 'L'] ??= { p: V(), f: V(), n: V(), k: 0, g: HAND }; if (!m) { hd.k = 0; continue; } const lift = (beat + i) % 2 ? e : 0; // tip over the stitch, the other end out, down and a little back
        D.on(at.x - sd * 0.018 * mood, at.y - 0.012 + 0.02 * lift * mood * sd, at.z + 0.022 + 0.014 * lift * mood, tip[i]); D.on(at.x + sd * (0.235 - 0.012 * lift * mood), at.y + 0.035, at.z - 0.105 + 0.030 * lift * mood + 0.004 * noise(t * 1.3 + i * 9), end[i]);
        d.subVectors(tip[i], end[i]).normalize(); N[i].root.position.copy(tip[i]).addScaledVector(d, -0.34); N[i].root.quaternion.setFromUnitVectors(Y, d); N[i].set.fresh = false;
        palm[i].copy(tip[i]).addScaledVector(d, -0.215).add(D.off(sd * 0.026, 0.004, 0.020, b)); hd.p.copy(palm[i]); hd.f.copy(d).multiplyScalar(0.75).add(D.off(0, 0.55, 0.10, b)).normalize(); hd.n.copy(D.off(-sd * 0.55, 0.10, -0.85, b)).normalize(); hd.k = h; // a hand holds it a third from its end
      }
      g.update(dt, D.look ?? target);
      if (h < 0.98) for (let i = 0; i < 2; i++) { const o = g.rig.palm(i ? 'R' : 'L'); o.updateWorldMatrix(true, false); a.setFromMatrixPosition(o.matrixWorld); d.set(0, 0, 1).applyQuaternion(o.getWorldQuaternion(q)).negate(); const n = N[i].root; if (h < 0.02) { n.position.copy(a).addScaledVector(d, -0.12); n.quaternion.setFromUnitVectors(Y, d); } else n.position.lerpVectors(b.copy(a).addScaledVector(d, -0.12), n.position, h); tip[i].set(0, 0.34, 0).applyQuaternion(n.quaternion).add(n.position); }
      // wool from the holes to the needles, from the needles to the stitch
      for (let i = 0; i < 2; i++) { g.rig.point('head', (i ? 1 : -1) * 0.031, 0.075, -0.098, eye[i]); W.set(i, eye[i], tip[i], 0.05 + 0.02 * Math.sin(t * 2.7 * Math.PI + i * 3) * mood); W.shiver(i, 0.003 * mood); } if (m) { W.set(2, tip[0], K, 0.008); W.set(3, tip[1], K, 0.012); } W.one(2, h > 0.9 && !al); W.one(3, h > 0.9 && !al); W.update(dt);
      if (D.ball && L.on) { a.copy(K); a.y -= al ? 0.02 : 0; L.set(0, D.ball, a, 0.10 + 0.05 * Math.sin(t * 1.35 * Math.PI) * mood); L.shiver(0, 0.004 * mood); L.update(dt); }
      // the very small sweater hangs from her needles and swings a little
      if (al && S.on) { if (!sg.on) { sg.px = K.x; sg.pz = K.z; sg.vx = sg.vz = sg.a = sg.v = 0; sg.on = true; } const i = 1 / Math.max(dt, 1e-3), vx = (K.x - sg.px) * i, vz = (K.z - sg.pz) * i, acc = clamp(((vx - sg.vx) * Math.sin(me.yaw) - (vz - sg.vz) * Math.cos(me.yaw)) * i, -9, 9); sg.px = K.x; sg.pz = K.z; sg.vx = vx; sg.vz = vz; sg.v += (-sg.a * 62 - acc * 3.4 - sg.v * 3.0) * dt; sg.a += sg.v * dt; S.root.rotation.set(Math.PI / 2 + clamp(sg.a, -0.7, 0.7), -me.yaw, 0.05 * noise(t * 0.8) + 0.03 * e * mood); S.root.position.set(-0.012, 0, 0.196).applyQuaternion(S.root.quaternion).add(K); S.root.position.y -= 0.004; S.set.fresh = false; }
      // cloth: a slow spring behind her steps
      if (!sw.on) { sw.px = g.pos.x; sw.pz = g.pos.z; sw.x = sw.z = sw.vx = sw.vz = 0; sw.on = true; } const vx = (g.pos.x - sw.px) / Math.max(dt, 1e-3), vz = (g.pos.z - sw.pz) / Math.max(dt, 1e-3); sw.px = g.pos.x; sw.pz = g.pos.z; sw.vx += (clamp(-vx, -1.4, 1.4) * 0.17 - sw.x) * 26 * dt - sw.vx * 3.4 * dt; sw.vz += (clamp(-vz, -1.4, 1.4) * 0.17 - sw.z) * 26 * dt - sw.vz * 3.4 * dt; sw.x += sw.vx * dt; sw.z += sw.vz * dt; const cy = Math.cos(g.yaw), sy = Math.sin(g.yaw); g.sway.set(sw.x * cy + sw.z * sy, -sw.x * sy + sw.z * cy, 0, t);
    },
    dispose() { if (D.gone) return; D.gone = true; D.shade(false); W.dispose(); L.dispose(); T.dispose(); g.dispose(); },
  };
  return D;
}
