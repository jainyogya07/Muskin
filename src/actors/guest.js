// Purana mehmaan: a smiling man in an old suit. He never strikes. He takes your shoulders and wants you to sit down.
import * as THREE from 'three';
import { Rig, Gait, POSES, EASE } from '../core/rig.js';
import { clamp, damp, smooth, wrap, yawTo, rand, rad } from '../core/space.js';

const v = new THREE.Vector3(), w = new THREE.Vector3(), q = new THREE.Quaternion(), S = POSES.stand;
Object.assign(POSES, {
  gStand: { ...S, spine2: { fwd: 3 }, chest: { fwd: 2 }, neck: { fwd: 7 }, head: { fwd: -7, left: 7 }, arm: { fwd: 20, out: 7, turn: 16 }, fore: { bend: 66, turn: 62 }, hand: { bend: 12 }, grip: 0.4 },
  gWalk: { ...S, spine1: { fwd: 3 }, spine2: { fwd: 4 }, chest: { fwd: 3 }, neck: { fwd: 6 }, head: { fwd: -8, left: 5 }, arm: { fwd: 30, out: 14, turn: 6 }, fore: { bend: 58, turn: 86 }, hand: { bend: -14 }, grip: 0.14 },
  gReach: { ...S, hips: { fwd: 4 }, spine1: { fwd: 5 }, spine2: { fwd: 6 }, chest: { fwd: 6 }, neck: { fwd: 2 }, head: { fwd: -10, left: -5 }, arm: { fwd: 84, out: 16 }, fore: { bend: 26, turn: 20 }, hand: { bend: -24 }, grip: 0.1 },
  gHold: { ...S, hips: { fwd: 9 }, spine1: { fwd: 8 }, spine2: { fwd: 9 }, chest: { fwd: 9 }, neck: { fwd: 2 }, head: { fwd: -12, left: 9 }, arm: { fwd: 78, out: 6 }, fore: { bend: 30, turn: 8 }, hand: { bend: 8 }, grip: 0.5 },
  gHurt: { ...S, hips: { fwd: -7 }, spine1: { fwd: -7, left: 5 }, spine2: { fwd: -8 }, chest: { fwd: -9, turn: 14 }, neck: { fwd: 4, turn: -16 }, head: { fwd: 6, turn: -22, left: -10 }, armL: { fwd: 32, out: 38 }, armR: { fwd: 12, out: 44 }, foreL: { bend: 52 }, foreR: { bend: 36 }, grip: 0.2 },
  gReel: { ...S, hips: { fwd: 8, left: 6 }, spine1: { fwd: 10 }, spine2: { fwd: 12 }, chest: { fwd: 12, turn: -10 }, neck: { fwd: 14 }, head: { fwd: 4, left: 12 }, armL: { fwd: 10, out: 14 }, armR: { fwd: 26, out: 20 }, foreL: { bend: 22 }, foreR: { bend: 40 }, grip: 0.25 },
  dStand: { ...S, spine2: { fwd: 2 }, chest: { fwd: 3 }, neck: { fwd: 9 }, head: { fwd: -2 }, armL: { fwd: 3, out: 7 }, armR: { fwd: 8, out: 10 }, foreL: { bend: 12, turn: 20 }, foreR: { bend: 16, turn: 24 }, hand: { bend: 4 }, gripL: 0.3, gripR: 0.94 },
  dWalk: { ...S, spine1: { fwd: 1 }, spine2: { fwd: 3 }, chest: { fwd: 4 }, neck: { fwd: 11 }, head: { fwd: 2 }, armR: { fwd: 10, out: 12 }, foreR: { bend: 14, turn: 24 }, gripL: 0.3, gripR: 0.94 },
  // Muskin in the glass
  dCrouch: { ...S, at: [0, -0.52, 0.05], hips: { fwd: 16 }, spine1: { fwd: 12 }, spine2: { fwd: 10 }, chest: { fwd: 8 }, neck: { fwd: 4 }, head: { fwd: -26 }, armL: { fwd: 34, out: 10 }, armR: { fwd: 30, out: 14 }, foreL: { bend: 40, turn: 30 }, foreR: { bend: 34, turn: 24 }, gripL: 0.3, gripR: 0.94 },
  dTouch: { ...S, spine1: { fwd: 2 }, spine2: { fwd: 3 }, chest: { fwd: 4, turn: 9 }, neck: { fwd: 8, turn: -6 }, head: { fwd: -3, turn: -4 }, armL: { fwd: 70, out: 14 }, armR: { fwd: 6, out: 10 }, foreL: { bend: 60 }, foreR: { bend: 16, turn: 24 }, gripL: 0.05, gripR: 0.94 },
  dLean: { ...S, hips: { fwd: 9 }, spine1: { fwd: 9 }, spine2: { fwd: 9 }, chest: { fwd: 8 }, neck: { fwd: 10 }, head: { fwd: -26, left: 9 }, armL: { fwd: 60, out: 24 }, armR: { fwd: 60, out: 24 }, foreL: { bend: 60 }, foreR: { bend: 60 }, grip: 0.08 },
  gSit: { ...POSES.sit, spine1: { fwd: 0 }, spine2: { fwd: 0 }, chest: { fwd: 0 }, neck: { fwd: 4 }, head: { fwd: -4, left: 6 }, arm: { fwd: 26, out: 9 }, fore: { bend: 58, turn: 50 }, hand: { bend: 6 }, grip: 0.22 },
});

/** name 'guest', 'double' (Muskin's own face under the hood: he walks upright, his hands hang, he does not click) or 'aaina' (the same man, who does not cry) */
export async function createGuest(ctx, name = 'guest') {
  const { assets, mats, scene, world } = ctx, own = name !== 'guest', STAND = own ? 'dStand' : 'gStand', WALK = own ? 'dWalk' : 'gWalk', gl = await assets.glb(name), root = new THREE.Group(); root.name = name; root.visible = false; const holder = gl.scene; root.add(holder); scene.add(root);
  const set = mats.lightSet(root, { h: 1.2, wrap: 0.10 }), uF = { value: new THREE.Vector4() }, uL = { value: new THREE.Vector3() }, uMelt = { value: new THREE.Vector4(-9, 0, 0, 0) }, meshes = [], jobs = [];
  // the chair grows into him: from below everything takes on wood and runs together like wax
  const MELT = { uniforms: { uMelt }, fpars: `uniform vec4 uMelt; float mN( vec2 p ) { return sin( p.x * 3.1 + 1.7 * sin( p.y * 2.3 ) ) * sin( p.y * 2.9 + 1.3 * sin( p.x * 1.9 ) ); }`, code: `{ float n = mN( vWp.xz * 9.0 + vWp.y * 5.0 ) * 0.09 + mN( vWp.zy * 23.0 ) * 0.04, k = smoothstep( 0.05, - 0.05, vWp.y - uMelt.x + n ); float g = 0.5 + 0.5 * sin( vWp.y * 150.0 + 9.0 * mN( vWp.xz * 4.0 + vWp.yy * 2.0 ) ); vec3 wd = mix( vec3( 0.030, 0.011, 0.005 ), vec3( 0.085, 0.033, 0.013 ), g ); diffuseColor.rgb = mix( diffuseColor.rgb, wd, k ); diffuseColor.rgb *= 1.0 - 0.5 * smoothstep( 0.05, 0.0, abs( vWp.y - uMelt.x + n ) ); }` };
  const face = { uniforms: { uF, uL }, vpars: 'attribute vec3 _jaw; attribute vec3 _blk; attribute vec3 _sml; attribute vec2 _fid; uniform vec4 uF; uniform vec3 uL;', vbegin: `if ( _fid.y < 0.5 ) transformed += ( _jaw * uF.x + _blk * uF.y + _sml * uF.z ) * 0.05; else { vec3 c = _jaw * 0.05, p = c; float a = cos( uL.x ), b = sin( uL.x ); p = vec3( a * p.x + b * p.z, p.y, a * p.z - b * p.x ); a = cos( uL.y ); b = sin( uL.y ); p = vec3( p.x, a * p.y - b * p.z, b * p.y + a * p.z ); transformed += p - c; }` };
  holder.traverse((o) => { if (o.isMesh) meshes.push(o); });
  for (const m of meshes) { const n = m.material.name, old = m.material, f = n === name; m.material = mats.actor(n, set, { patch: { uniforms: { ...MELT.uniforms, ...(f ? face.uniforms : {}) }, fpars: MELT.fpars, fcolor: MELT.code, ...(f ? { vpars: face.vpars, vbegin: face.vbegin } : {}) }, key: 'g_' + n, side: /^(linen|hood|tee|jacket)$/.test(n) ? THREE.DoubleSide : THREE.FrontSide }); jobs.push(m.material.userData.ready); old.dispose(); m.castShadow = m.receiveShadow = true; m.name = n; if (n === 'suit') m.material.color.setRGB(0.95, 0.84, 0.74); if (f) m.material.color.setScalar(0.72); if (n === 'linen') m.material.color.setRGB(0.62, 0.60, 0.55); }
  await Promise.all(jobs); const rig = new Rig(holder), gait = new Gait(rig, { floor: world.floor, lift: 0.045, onStep: (j, f, sp) => g.onStep?.(j, f, sp) }); rig.home(POSES[STAND]);
  const T = [new THREE.Vector3(), new THREE.Vector3()]; let bl = 0, bt = 2, joint = 1;
  const g = {
    root, rig, gait, meshes, set, uMelt, pos: new THREE.Vector3(), yaw: 0, speed: 0, goal: null, want: 0, face: null, turn: 2.6, on: false, pose: STAND, from: STAND, bt: 1, bT: 1, radius: 0.30, solid: true, seat: false, smile: 0, jaw: 0, reach: 0, low: 0, drive: null, hand: { L: null, R: null } /* {p, f, n, k, g}: a palm on a place in the world */, look: true, blink: true, hold: null, _g: new THREE.Vector3(),
    place(p, yaw = g.yaw) { g.pos.copy(p); g.pos.y = world.floor(p.x, p.z, p.y).y; g.yaw = yaw; gait.place(g.pos, yaw); g.goal = null; return g; }, show(on = true) { g.on = root.visible = set.on = on; if (!on) for (let i = 0; i < 2; i++) mats.noCapsule(i); return g; },
    walkTo(p, sp = 0.62) { g.goal = g._g.copy(p); g.want = sp; return g; }, to(p, sec = 0.4) { g.from = g.pose; g.pose = p; g.bt = 0; g.bT = sec; return g; }, hit(dir, k = 1, where = 'chest') { rig.hit(where, dir, k); }, head(out) { return rig.world('head', out); },
    update(dt, player) {
      if (!g.on) return; let sp = 0; if (g.drive) { g.pos.copy(g.drive.pos); g.yaw = g.drive.yaw; g.speed = sp = g.drive.speed; } else if (g.goal) { v.subVectors(g.goal, g.pos); v.y = 0; if (v.length() < 0.05 + g.want * dt) g.goal = null; else { const dy = wrap(yawTo(g.pos, g.goal) - g.yaw); g.yaw = wrap(g.yaw + clamp(dy, -g.turn * dt, g.turn * dt)); sp = g.want * smooth(1.5, 0.3, Math.abs(dy)); } } else if (g.face) { const dy = wrap(yawTo(g.pos, g.face) - g.yaw); g.yaw = wrap(g.yaw + clamp(dy * 6, -g.turn, g.turn) * dt); }
      g.speed = damp(g.speed, sp, 6, dt); if (g.speed > 0.01 && !g.drive) { g.pos.x += Math.sin(g.yaw) * g.speed * dt; g.pos.z -= Math.cos(g.yaw) * g.speed * dt; } if (g.solid) world.move(g.pos, 0, 0, g.radius, 1.8); if (!g.seat) g.pos.y = world.floor(g.pos.x, g.pos.z, g.pos.y).y;
      g.bt = Math.min(g.bt + dt, g.bT); const k = EASE.inOut(g.bT ? g.bt / g.bT : 1), wk = smooth(0.04, 0.4, g.speed); if (k < 1) rig.blend(g.from, g.pose, k); else rig.pose(g.pose); if (wk > 0 && g.pose === STAND) rig.pose(WALK, wk); if (g.low > 0.01) rig.pose('dCrouch', g.low);
      if (g.seat) { const o = rig.object; o.position.copy(g.pos); o.rotation.y = -g.yaw; rig.settle(); rig.tick(dt); } else gait.update(dt, g.pos, g.yaw);
      rig.breathe(0.8, 11, 1.0); if (g.look && player) rig.look(player, LOOK, 1); else rig.look(null);
      g.reach = damp(g.reach, g.hold ? 1 : 0, 9, dt); if (g.reach > 0.02 && g.hold) { const s = Math.sin(g.yaw), c = Math.cos(g.yaw); for (let j = 0; j < 2; j++) { const x = (j ? 1 : -1) * (g.wide ?? 0.17), y = g.drop ?? 0.20, b = g.back ?? 0.10; T[j].set(g.hold.x + c * x - s * b, g.hold.y - y, g.hold.z + s * x + c * b); rig.ik(j ? 'armR' : 'armL', j ? 'foreR' : 'foreL', j ? 'handR' : 'handL', T[j], null, g.reach); } }
      for (const c of ['L', 'R']) { const h = g.hand[c]; if (h && h.k > 0.004) { rig.hand(c, { p: h.p, f: h.f, n: h.n, on: 'palm' }, h.k); if (h.g != null) rig.grip('hand' + c, h.g); } }
      rig.commit();
      // eyes stay on the player, he blinks too seldom, and only for a moment
      if (player) { rig.quat('head', q).invert(); rig.world('head', v); v.y += 0.07; w.copy(player).sub(v).applyQuaternion(q); const e = 1 - Math.exp(-dt * 24); uL.value.x += (clamp(Math.atan2(-w.x, -w.z), -0.5, 0.5) - uL.value.x) * e; uL.value.y += (clamp(Math.atan2(w.y, Math.hypot(w.x, w.z)), -0.35, 0.35) - uL.value.y) * e; }
      bt -= dt; if (bt < 0) { bt = 4 + rand() * 6; bl = 0.2; } bl = Math.max(0, bl - dt); uF.value.set(damp(uF.value.x, g.jaw, 18, dt), g.blink ? Math.sin((bl / 0.2) * Math.PI) : damp(uF.value.y, g.lids ?? 0, 5, dt), damp(uF.value.z, g.smile, 3, dt), 0);
      if ((joint -= dt * (0.4 + g.speed * 2)) < 0) { joint = 0.7 + rand() * 1.6; if (!own) ctx.audio?.play?.('gu_joint', { at: g.pos, v: 0.5 }); } rig.world('hips', v); rig.world('neck', w); mats.capsule(0, v, w, 0.17, 0.45); if (!g.seat) { rig.world('footL', v); rig.world('hips', w); mats.capsule(1, v, w, 0.13, 0.45); } else mats.noCapsule(1);
    },
    /** the axe in his right hand, its head low */
    async armed(on = true) { if (!g.axe) { const W = await assets.glb('weapons'), a = W.nodes.get('axe').clone(true), jb = []; a.traverse((o) => { if (o.isMesh) { o.material = mats.actor(o.material.name, set, { key: 'g_axe_' + o.material.name }); jb.push(o.material.userData.ready); o.visible = true; o.frustumCulled = false; o.castShadow = true; } }); await Promise.all(jb); a.visible = true; a.position.set(0, 0.02, 0); a.rotation.set(0, 0, 0); const h = new THREE.Group(); h.rotation.set(0, 0, 0); h.add(a); rig.palm('R').add(h); g.axe = h; } g.axe.visible = on; return g; },
    dispose() { g.axe?.traverse((o) => { if (o.isMesh) o.material.dispose(); }); scene.remove(root); set.dispose(); for (const m of meshes) { m.geometry.dispose(); m.material.dispose(); } assets.cache.delete('g:' + name); },
  };
  const LOOK = { head: 0.60, neck: 0.25, chest: 0.10, eyes: 0, max: 70 }; return g;
}
