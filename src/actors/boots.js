// Chalne wala: a pair of shoes, and nobody in them. They go up and down the hallway. When you come near they stop, turn to you, and step back one pace to let you pass.
import * as THREE from 'three';
import { createThings } from '../fx/props.js';
import { clamp, damp, noise, rad, smooth, wrap, yawTo } from '../core/space.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), a = V(), b = V(), c = V(), X = V(), Y = V(), Z = V(), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion(), UP = V(0, 1, 0);
const HALF = 0.098, BALL = 0.205, TOE = 0.285; // half the space between the feet; where a shoe bends, from its heel
/** a shoe stands at p (its heel), its toes to f, its sole on u */
const frame = (f, u, o) => { Y.copy(u).normalize(); Z.copy(f).addScaledVector(Y, -f.dot(Y)).normalize().negate(); X.crossVectors(Y, Z); return o.setFromRotationMatrix(m4.makeBasis(X, Y, Z)); };

/** B.path(points, { v, loop }): up and down along points (Vector3, or { p, u } on a wall). B.near: how close you may come before they stop. B.halt(), B.go(), B.turnTo(p), B.back(m), B.run(points, v, onEnd): along floor and walls, straight at you. B.onStep(p, u, hard, foot) */
export async function createBoots(ctx, s) {
  const T = await createThings(ctx, s, 'relics'), L = T.thing('boot_l', { h: 0.25, wrap: 0.18 }), R = T.thing('boot_r', { h: 0.25, wrap: 0.18 }); await T.ready(); s?.keep?.(() => B.dispose());
  const mk = (t, sd) => ({ t, sd, p: V(), q: new THREE.Quaternion(), u: V(0, 1, 0), f: V(0, 0, -1), p0: V(), q0: new THREE.Quaternion(), p1: V(), f1: V(0, 0, -1), u1: V(0, 1, 0), q1: new THREE.Quaternion(), k: 1, T: 0.4, lift: 0.07, pitch: 0, slap: 0, back: false, roll: 0 }), F = [mk(L, -1), mk(R, 1)];
  let P = [], D = [], len = 0, d = 0, dir = 1, mode = 'stand', cur = null, wait = 0, next = 0, plan = null, end = null, v = 0.8, t = 0, lookAt = null, told = false; const at = { p: V(), f: V(0, 0, -1), u: V(0, 1, 0) };
  const setPath = (pts) => { P = pts.map((x) => (x.p ? { p: x.p.clone(), u: (x.u ?? UP).clone().normalize() } : { p: x.clone(), u: UP.clone() })); D = [0]; for (let i = 1; i < P.length; i++) D.push(D[i - 1] + P[i].p.distanceTo(P[i - 1].p)); len = D[D.length - 1]; };
  /** a place of the way: point, direction, and what is up there */
  const along = (x, o) => { x = clamp(x, 0, len); let i = 1; while (i < D.length - 1 && x > D[i]) i++; const A = P[i - 1], C = P[i], k = clamp((x - D[i - 1]) / Math.max(1e-5, D[i] - D[i - 1])); o.p.lerpVectors(A.p, C.p, k); o.f.subVectors(C.p, A.p).normalize(); o.u.copy(k < 0.5 ? A.u : C.u); if (A.u.distanceTo(C.u) > 0.1) { /* the pace that goes from the floor to the wall */ const w = k < 0.5 ? A.u : C.u; o.f.addScaledVector(w, -o.f.dot(w)); if (o.f.lengthSq() < 1e-4) o.f.copy(k < 0.5 ? C.u : A.u).negate(); o.f.normalize(); } return o; };
  const side = (o, sd, out) => { c.crossVectors(o.f, o.u).normalize(); return out.copy(o.p).addScaledVector(c, sd * HALF).addScaledVector(o.f, -0.14); };
  const step = (i, o, T_, { lift = 0.065, back = false, pitch = 1, turn = 0 } = {}) => { const f = F[i]; f.p0.copy(f.p); f.q0.copy(f.q); f.u1.copy(o.u); f.f1.copy(o.f); if (turn) f.f1.applyQuaternion(q.setFromAxisAngle(o.u, turn)); side(o, f.sd, f.p1); frame(f.f1, f.u1, f.q1); f.k = 0; f.T = T_; f.lift = lift; f.back = back; f.pit = pitch; f.pre = f.pitch; cur = i; next = 1 - i; };
  const g = {}, here = { p: V(), f: V(), u: V(0, 1, 0) };
  /** where he would stand: between the two */ const mid = () => { here.p.addVectors(F[0].p, F[1].p).multiplyScalar(0.5); here.u.addVectors(F[0].u, F[1].u).normalize(); here.f.addVectors(F[0].f, F[1].f).normalize(); here.p.addScaledVector(here.f, 0.14); return here; };
  const B = {
    feet: F, near: 1.7, get mode() { return mode; }, get on() { return L.on; }, get pos() { return mid().p; }, get yaw() { const f = mid().f; return Math.atan2(f.x, -f.z); }, onStep: null, onStop: null, big: 0.1, idle: true, /** their soft shadows (two of the three there are; null: none) */ cap: 0,
    show(on = true) { L.show(on); R.show(on); if (!on && B.cap != null) for (let i = 0; i < 2; i++) ctx.mats.noCapsule(B.cap + i); return B; }, hide() { return B.show(false); },
    /** both feet at once at p, toes to yaw */
    place(p, yaw = 0, u = UP) { at.p.copy(p); at.u.copy(u); at.f.set(Math.sin(yaw), 0, -Math.cos(yaw)); for (const f of F) { side(at, f.sd, f.p); f.u.copy(u); f.f.copy(at.f); frame(f.f, f.u, f.q); f.k = 1; f.pitch = 0; } cur = null; mode = 'stand'; B._put(); return B; },
    path(pts, { v: v_ = 0.82, from = 0, stand = false } = {}) { setPath(pts); v = v_; d = from; dir = 1; along(d, at); B.place(at.p, Math.atan2(at.f.x, -at.f.z), at.u); if (!stand) mode = 'walk'; told = false; return B; },
    halt() { if (mode === 'walk' || mode === 'run') mode = 'halt'; return B; }, go() { if (len) { mode = 'walk'; told = false; } return B; },
    turnTo(p, then = 'stand') { lookAt = p.clone(); mode = 'turn'; plan = then; return B; }, back(m = 0.62) { const h = mid(); at.p.copy(h.p).addScaledVector(h.f, -m); at.f.copy(h.f); at.u.copy(h.u); mode = 'back'; plan = 2; return B; },
    run(pts, v_ = 4.4, onEnd = null) { const h = mid(), p0 = h.p.clone(); setPath([{ p: p0, u: h.u.clone() }, ...pts]); d = 0; dir = 1; v = v_; mode = 'run'; end = onEnd; wait = 0; return B; },
    /** sets both shoes where they are now, bent at the ball while the heel is up */
    _put() { for (const f of F) { const r = f.t.root; q.copy(f.q); const h = f.pitch; a.set(0, 0, h < 0 ? -BALL : 0); b.copy(a); q1.setFromAxisAngle(X.set(1, 0, 0), h); a.applyQuaternion(q1).multiplyScalar(-1).add(b); r.position.copy(f.p).add(a.applyQuaternion(q)); r.quaternion.copy(q).multiply(q1); if (f.roll) r.quaternion.multiply(q2.setFromAxisAngle(Z.set(0, 0, 1), f.roll)); f.t.set.fresh = false; if (B.cap != null && L.on) { a.set(0, 0.045, -0.05).applyQuaternion(r.quaternion).add(r.position); b.set(0, 0.035, -0.24).applyQuaternion(r.quaternion).add(r.position); ctx.mats.capsule(B.cap + (f.sd > 0 ? 1 : 0), a, b, 0.055, 0.25); } } },
    update(dt, player) {
      t += dt; if (!L.on) return; const run = mode === 'run';
      if (player && mode === 'walk' && B.near) { mid(); if (Math.hypot(player.x - here.p.x, player.z - here.p.z) < B.near && Math.abs(player.y - 1.6 - here.p.y) < 1.4) { mode = 'halt'; lookAt = player.clone(); plan = 'meet'; B.onStop?.(); } }
      if (mode === 'met' && player) { mid(); const far = Math.hypot(player.x - here.p.x, player.z - here.p.z); if (far < B.near * 0.62 && !told) { told = true; B.back(0.66); } else if (far > B.near * 1.5) B.go(); else if (cur === null && Math.abs(wrap(yawTo(here.p, player) - Math.atan2(here.f.x, -here.f.z))) > 0.7) { lookAt = player.clone(); mode = 'turn'; plan = 'met'; } }
      // the foot in the air
      if (cur !== null) { const f = F[cur], o = F[1 - cur]; f.k = Math.min(1, f.k + dt / f.T); const k = f.k, e = f.back ? smooth(0, 1, k) : k < 0.5 ? 2 * k * k * (1.12 - 0.24 * k) : 1 - Math.pow(-2 * k + 2, 2) / 2, up = Math.sin(Math.PI * Math.min(1, k * 1.04)) * f.lift * (1 + 0.5 * (1 - k)); f.p.lerpVectors(f.p0, f.p1, e); a.addVectors(f.u, f.u1).normalize(); f.p.addScaledVector(a, up); const wall = f.u.distanceTo(f.u1) > 0.1; if (wall) f.p.addScaledVector(a, 0.16 * Math.sin(Math.PI * k)); f.q.slerpQuaternions(f.q0, f.q1, smooth(0, 1, k));
        // toes last off the ground, heel first on it
        const off = f.back ? 0.16 : 0.62 * f.pit, on = f.back ? -0.30 : 0.36 * f.pit; f.pitch = k < 0.30 ? -off * (1 - 0.25 * (k / 0.3)) : k < 0.86 ? THREE.MathUtils.lerp(-off * 0.75, on, smooth(0.30, 0.86, k)) : on; f.roll = f.sd * -0.05 * Math.sin(Math.PI * k);
        o.pitch = mode === 'walk' || run ? -0.62 * f.pit * smooth(run ? 0.35 : 0.58, 1, k) : damp(o.pitch, 0, 14, dt);
        if (k >= 1) { f.p.copy(f.p1); f.q.copy(f.q1); f.u.copy(f.u1); f.f.copy(f.f1); f.roll = 0; f.slap = f.pitch; cur = null; wait = run ? 0 : mode === 'walk' ? 0.055 : 0.07; B.onStep?.(f.p, f.u, run ? 1 : mode === 'walk' ? 0.55 : 0.4, f.sd); if (run || B.dust) ctx.small?.dust(a.copy(f.p).addScaledVector(f.f, 0.1), { n: run ? 5 : 2, s: 0.10, spread: 0.12, v: 0.25, life: 0.9, a: 0.10 }); } }
      for (const f of F) if (f !== F[cur] && f.pitch > 0) f.pitch = Math.max(0, f.pitch - dt * (run ? 9 : 5.4)); // the sole comes down after the heel
      if (cur === null && (wait -= dt) <= 0) B._next(run); if (cur === null && !['walk', 'run'].includes(mode)) for (const f of F) if (f.pitch < 0) f.pitch = damp(f.pitch, 0, 12, dt);
      // he waits: a heel that comes up a little, a toe
      if (cur === null && B.idle && (mode === 'stand' || mode === 'met')) { const w = noise(t * 0.35), f = F[w > 0 ? 0 : 1], k = smooth(0.55, 0.8, Math.abs(w)); f.pitch = -0.10 * k * Math.max(0, Math.sin(t * 5.2)); }
      B._put();
    },
    _next(run) {
      if (mode === 'walk') { // one step: half a stride on along the way; at its end he turns round
        const S2 = clamp(0.36 + 0.36 * v, 0.4, 0.78), T_ = S2 / v - 0.055; if ((dir > 0 && d >= len - 0.02) || (dir < 0 && d <= 0.02)) { dir = -dir; along(d, at); if (dir < 0) at.f.negate(); lookAt = at.p.clone().addScaledVector(at.f, 3); plan = 'walk'; mode = 'turn'; return B._next(run); }
        d = clamp(d + dir * S2, 0, len); along(d, at); if (dir < 0) at.f.negate(); step(next, at, T_, { lift: 0.055 }); return; }
      if (run) { const S2 = clamp(0.30 * v, 0.7, 1.5); if (d >= len - 0.01) { mode = 'stand'; const e = end; end = null; e?.(); return; } d = Math.min(len, d + S2); along(d, at); const f = F[next], w = f.u.distanceTo(at.u) > 0.1; step(next, at, (S2 / v) * (w ? 1.25 : 1), { lift: 0.16, pitch: 1.25 }); return; }
      if (mode === 'halt') { const o = F[1 - next]; at.f.copy(o.f); at.u.copy(o.u); c.crossVectors(at.f, at.u); at.p.copy(o.p).addScaledVector(c, -o.sd * HALF).addScaledVector(at.f, 0.14); if (F[next].p.distanceTo(side(at, F[next].sd, b)) > 0.03) step(next, at, 0.30, { lift: 0.035, pitch: 0.4 }); if (plan === 'meet') { mode = 'turn'; plan = 'met'; wait = 0.55; } else mode = 'stand'; return; }
      if (mode === 'turn') { mid(); const yw = Math.atan2(here.f.x, -here.f.z), want = yawTo(here.p, lookAt), dy = wrap(want - yw), f0 = Math.atan2(F[next].f.x, -F[next].f.z); if (Math.abs(wrap(want - f0)) < 0.06 && Math.abs(wrap(want - Math.atan2(F[1 - next].f.x, -F[1 - next].f.z))) < 0.06) { mode = plan ?? 'stand'; plan = null; if (mode === 'walk') return B._next(false); return; }
        next = dy > 0 ? (F[1].f.dot(F[0].f) > 0.985 ? 1 : next) : F[1].f.dot(F[0].f) > 0.985 ? 0 : next; const o = F[1 - next], oy = Math.atan2(o.f.x, -o.f.z), ny = Math.abs(wrap(want - oy)) < 0.06 ? want : wrap(oy + clamp(wrap(want - oy), -rad(62), rad(62))); at.p.copy(here.p); at.u.copy(here.u); at.f.set(Math.sin(ny), 0, -Math.cos(ny)); step(next, at, 0.27, { lift: 0.04, pitch: 0.35 }); return; }
      if (mode === 'back') { if (plan > 0) { plan--; const k = plan ? at : at; step(next, k, 0.46, { lift: 0.04, back: true }); } else { mode = 'met'; plan = null; } }
    },
    dispose() {},
  };
  void g; return B;
}
