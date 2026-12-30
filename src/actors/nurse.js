// The nurse. She has no face. Nobody sees her walk: the light goes, and when it is back she stands nearer. She counts, in the time of a heart, and at three both her hands lie on your chest.
import * as THREE from 'three';
import { createGuest } from './guest.js';
import { createThings } from '../fx/props.js';
import { POSES } from '../core/rig.js';
import { clamp, damp, rand, smooth, yawTo } from '../core/space.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), a = V(), b = V(), c = V(), q = new THREE.Quaternion(), e = new THREE.Euler();
const S = POSES.nStand, OPEN = { index: 0.04, mid: 0.02, ring: 0.04, pinky: 0.08, thumb: 0.0, spread: 0.7 }, HOLD = { index: 0.42, mid: 0.46, ring: 0.5, pinky: 0.55, thumb: 0.15 };
Object.assign(POSES, {
  nHold: { ...S, neck: { fwd: 5 }, head: { fwd: 2, left: 3 }, armR: { fwd: 3, out: 7 }, foreR: { bend: 12, turn: 26 }, gripR: 0.24 },
  nTilt: { ...S, chest: { fwd: 0, left: 2 }, neck: { fwd: 8, left: 14 }, head: { fwd: -2, left: 26, turn: -4 }, arm: { fwd: 6, out: 8 }, fore: { bend: 12, turn: 22 } },
  nWind: { ...S, hips: { fwd: -3 }, spine1: { fwd: -4 }, spine2: { fwd: -4 }, chest: { fwd: -5 }, neck: { fwd: 9 }, head: { fwd: 6 }, arm: { fwd: 28, out: 26 }, fore: { bend: 112 }, hand: { bend: -40 }, grip: 0.05 },
  nPush: { ...S, at: [0, -0.03, 0], hips: { fwd: 9 }, spine1: { fwd: 8 }, spine2: { fwd: 8 }, chest: { fwd: 8 }, neck: { fwd: 6 }, head: { fwd: -16, left: 8 }, arm: { fwd: 84, out: 6 }, fore: { bend: 14 }, hand: { bend: -70 }, grip: 0.05 },
});
const PIN = V(-0.108, 0.1464, -0.1444); // of her watch, from the joint of her chest

/** N.beat: beats a minute (the count is the right rhythm for a heart); N.follow: her head goes after you, a little step with every beat; N.onBeat(i) */
export async function createNurse(ctx, s) {
  const g = await createGuest(ctx, 'nurse'), T = await createThings(ctx, s, 'tales'), board = T.thing('clipboard', { h: 0 }), fob = T.thing(['fob', 'fob_h', 'fob_min', 'fob_s'], { h: 0, cast: false, parent: g.rig.bone('chest') }); await T.ready(); g.pose = g.from = 'nHold'; g.solid = false; g.turn = 0; s?.keep?.(() => N.dispose());
  fob.root.position.copy(PIN); fob.root.rotation.set(-0.42, Math.PI, 0, 'YXZ'); fob.show(); fob.set.object = g.root; fob.set.h = 1.35; fob.nodes.fob_h.rotation.z = -(2.25 / 12) * 2 * Math.PI; fob.nodes.fob_min.rotation.z = -Math.PI / 2; // 2:15
  const eye = V(), hands = { L: { p: V(), f: V(), n: V(), k: 0, g: HOLD }, R: { p: V(), f: V(), n: V(), k: 0, g: OPEN } }, fall = { on: false, v: V(), w: V(), y: 0 }; let ph = 0, n = 0, push = 0, pushTo = 0, has = true, hit = null, seen = false; g.hand.L = hands.L; g.hand.R = hands.R; g.look = true;
  /** a place on her: right, forward, up */
  const on = (r, f, u, o) => { const y = g.yaw, sn = Math.sin(y), cs = Math.cos(y); return o.set(g.pos.x + cs * r + sn * f, g.pos.y + u, g.pos.z + sn * r - cs * f); }, off = (r, f, u, o) => { const y = g.yaw, sn = Math.sin(y), cs = Math.cos(y); return o.set(cs * r + sn * f, u, sn * r - cs * f); };
  const N = {
    g, board, fob, beat: 104, follow: true, onBeat: null, get on() { return g.on; }, get pos() { return g.pos; }, big: 0.1,
    show(on_ = true) { g.show(on_); board.show(on_ && has); seen = false; return N; }, place(p, yaw) { g.place(p, yaw); seen = false; return N; },
    /** in the dark she comes: d metres from you, on the line between you two (or behind you), looking at you */
    near(p, d, { behind = null } = {}) { if (behind != null) b.set(p.x - Math.sin(behind) * d, g.pos.y, p.z + Math.cos(behind) * d); else { b.subVectors(g.pos, p); b.y = 0; b.normalize().multiplyScalar(d).add(p); b.y = g.pos.y; } g.place(b, yawTo(b, p)); seen = false; return N; },
    /** both hands on the chest of him who stands at p (his eyes). Resolves when they land; the scene makes the white flash */
    strike(p) { hit = p; N.drop(); g.to('nWind', 0.10); return new Promise((ok) => { N._t = { t: 0, ok, done: false }; }); },
    rest() { hit = null; pushTo = 0; N._t = null; g.to('nHold', 0.4); return N; }, tilt(on_ = true) { g.to(on_ ? 'nTilt' : 'nHold', on_ ? 0.16 : 0.5); return N; },
    /** the clipboard falls */ drop() { if (!has || !g.on) return; has = false; fall.on = true; fall.y = g.pos.y + 0.012; off(-0.35, 0.55, 0.3, fall.v); fall.w.set(4 + rand() * 2, 1.5, -3); }, take() { has = true; fall.on = false; board.show(g.on); return N; },
    update(dt, target) {
      if (!g.on) return; ph += (dt * N.beat) / 60; const tick = ph >= 1; if (tick) { ph -= Math.floor(ph); n++; N.onBeat?.(n); } if (target && (tick || !seen || !N.follow)) { if (N.follow || !seen) eye.copy(target); seen = true; }
      fob.nodes.fob_s.rotation.z = -(((n % 60) + smooth(0, 0.12, ph)) / 60) * 2 * Math.PI;
      const w = N._t; if (w && !w.done) { w.t += dt; if (w.t > 0.10) { if (pushTo === 0) { pushTo = 1; g.to('nPush', 0.09); } } if (w.t > 0.21) { w.done = true; w.ok(); } } push = damp(push, pushTo, pushTo ? 42 : 6, dt);
      // the board lies in her left arm, its edge at her waist; the hand holds it from below
      if (has) { e.set(-1.02, g.yaw * -1 + Math.PI, 0, 'YXZ'); on(-0.055, 0.215, 1.135 + 0.003 * Math.sin(ph * 6.283), a); board.root.position.copy(a); board.root.quaternion.setFromEuler(e); board.set.fresh = false; off(0, -0.55, 0.83, c).normalize(); hands.L.p.copy(a).addScaledVector(c, -0.012).add(off(-0.050, 0.020, -0.012, b)); hands.L.n.copy(c); off(0.93, 0.30, 0.15, hands.L.f).normalize(); hands.L.g = HOLD; hands.L.k = 1; }
      else if (push < 0.02) hands.L.k = damp(hands.L.k, 0, 10, dt);
      if (hit && push > 0.02) for (const [h, sd] of [[hands.L, -1], [hands.R, 1]]) { const yw = yawTo(g.pos, hit), sn = Math.sin(yw), cs = Math.cos(yw); h.p.set(hit.x + cs * sd * 0.085 - sn * 0.17, hit.y - 0.27, hit.z + sn * sd * 0.085 + cs * 0.17); h.n.set(sn, -0.12, -cs).normalize(); h.f.set(-cs * sd * 0.18, 0.97, -sn * sd * 0.18).normalize(); h.g = OPEN; h.k = push; } else if (!hit) hands.R.k = damp(hands.R.k, 0, 8, dt);
      g.update(dt, seen ? eye : target); if (has) board.root.visible = g.root.visible;
      if (fall.on) { const r = board.root; fall.v.y -= 9.6 * dt; r.position.addScaledVector(fall.v, dt); if (r.position.y > fall.y + 0.02) { r.rotateX(fall.w.x * dt); r.rotateZ(fall.w.z * dt); } else { r.position.y = fall.y; const y0 = e.setFromQuaternion(r.quaternion, 'YXZ').y; r.rotation.set(-Math.PI / 2, y0, 0, 'YXZ'); if (Math.abs(fall.v.y) > 1.2) { ctx.audio?.play?.('paper_drop', { at: r.position, v: 0.8 }); fall.v.set(fall.v.x * 0.3, -fall.v.y * 0.12, fall.v.z * 0.3); r.position.y += 0.021; } else { fall.on = false; } } board.set.fresh = false; }
    },
    dispose() { fob.root.parent?.remove(fob.root); g.dispose(); },
  };
  N.big = 0.1; return N;
}
