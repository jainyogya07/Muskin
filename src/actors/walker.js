// What every tall figure shares: model and materials, place, walk, turn, poses, clips, looking at the player. The actor adds its own heads, doors and fire.
import * as THREE from 'three';
import { Rig, Gait, Skirt, EASE } from '../core/rig.js';
import { clamp, damp, smooth, wrap, yawTo } from '../core/space.js';

const v = new THREE.Vector3(), w = new THREE.Vector3();
export const NOISE = 'float fH( vec3 p ){ p = fract( p * 0.1031 ); p += dot( p, p.zyx + 31.32 ); return fract( ( p.x + p.y ) * p.z ); } float fN( vec3 p ){ vec3 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( mix( fH( i ), fH( i + vec3( 1, 0, 0 ) ), f.x ), mix( fH( i + vec3( 0, 1, 0 ) ), fH( i + vec3( 1, 1, 0 ) ), f.x ), f.y ), mix( mix( fH( i + vec3( 0, 0, 1 ) ), fH( i + vec3( 1, 0, 1 ) ), f.x ), mix( fH( i + vec3( 0, 1, 1 ) ), fH( i + vec3( 1, 1, 1 ) ), f.x ), f.y ), f.z ); }';

/** off his feet: a.hang = { p: where his soles would be, yaw, pitch, roll, L, R: world points for the hands, kL, kR } */
export function hang(rig, a, dt) { const h = a.hang, o = rig.object; a.pos.copy(h.p); a.yaw = h.yaw; o.position.copy(h.p); o.rotation.set(-(h.pitch ?? 0), -h.yaw, h.roll ?? 0, 'YXZ'); rig.settle(); rig.tick(dt); }
export function hold(rig, a) { const h = a.hang; if (h.L) rig.ik('armL', 'foreL', 'handL', h.L, null, h.kL ?? 1); if (h.R) rig.ik('armR', 'foreR', 'handR', h.R, null, h.kR ?? 1); }

/** o: { file (glb, if it is not called like him), scale, stand, walk (pose names), patches: {material: patch}, own: {material: (mesh) => THREE.Material}, shadow: [materials], radius, width, lift, skirt, look, extra(rig, a) } */
export async function createWalker(ctx, name, o) {
  const { assets, mats, scene, world } = ctx, g = await assets.glb(o.file ?? name), root = new THREE.Group(), holder = g.scene, meshes = [], jobs = []; root.name = name; root.visible = false; holder.scale.setScalar(o.scale ?? 1); root.add(holder); scene.add(root);
  const set = mats.lightSet(root, { h: o.h ?? 1.7, wrap: 0.12 }); holder.traverse((m) => { if (m.isMesh) meshes.push(m); });
  for (const m of meshes) { const n = m.material.name, old = m.material; m.name = n; if (o.own?.[n]) { m.material = o.own[n](m); m.frustumCulled = false; } else { m.material = mats.actor(n, set, { patch: o.patches?.[n] ?? null, key: `${name}_${n}` }); jobs.push(m.material.userData.ready); m.castShadow = o.shadow.includes(n); m.receiveShadow = true; } old.dispose(); }
  await Promise.all(jobs);
  const rig = new Rig(holder), gait = new Gait(rig, { floor: (x, z, y) => world.floor(x, z, y), width: o.width ?? 0.11, lift: o.lift ?? 0.05, onStep: (j, f, sp) => { a.onStep?.(j, f, sp); o.step?.(j); } }), skirt = o.skirt === false ? null : new Skirt(rig); rig.home(o.home);
  const a = {
    name, root, rig, gait, skirt, set, meshes, meta: g.meta, pos: new THREE.Vector3(), yaw: 0, speed: 0, goal: null, want: 0, turn: o.turn ?? 1.5, face: null, look: true, lookK: 1, on: false, pose: o.stand, walkPose: o.walk, from: o.stand, bt: 1, bT: 1, clip: null, radius: o.radius ?? 0.45, solid: true, k: 1, onStep: null, onArrive: null, _g: new THREE.Vector3(),
    mesh(n) { return meshes.find((m) => m.name === n); },
    place(p, yaw = a.yaw) { a.pos.copy(p); a.pos.y = world.floor(p.x, p.z, p.y).y; a.yaw = yaw; gait.place(a.pos, yaw); if (skirt) skirt.fresh = true; a.goal = null; return a; },
    show(on = true) { a.on = root.visible = on; set.on = on; if (!on) for (let i = 0; i < 3; i++) mats.noCapsule(i); return a; },
    walkTo(p, speed = 0.7) { a.goal = a._g.copy(p); a.want = speed; return a; }, stop() { a.goal = null; a.want = 0; },
    to(pose, sec = 0.4) { a.from = a.pose; a.pose = pose; a.bt = 0; a.bT = sec; return a; }, play(clip, done) { a.clip = { c: clip, t: 0, done }; return a; },
    hit(dir, power = 1, where = 'chest') { rig.hit(where, dir, power); }, hand(s, out) { return rig.world(`mid${s}3`, out); },
    /** one frame of the body */
    move(dt, player) { const own = dt * a.k, n = Math.max(1, Math.ceil(own / 0.04)); for (let i = 0; i < n; i++) sim(own / n, player); rig.world('hips', v); rig.world('neck', w); mats.capsule(0, v, w, 0.2, 0.5); rig.world('footL', w); mats.capsule(1, w, v, 0.13, 0.5); rig.world('footR', w); mats.capsule(2, w, v, 0.13, 0.5); },
    free() { scene.remove(root); set.dispose(); for (let i = 0; i < 3; i++) mats.noCapsule(i); for (const m of meshes) { m.geometry.dispose(); m.material.dispose(); } assets.cache.delete(`g:${o.file ?? name}`); },
  };
  const LOOK = o.look ?? { head: 0.5, neck: 0.2, chest: 0.12, eyes: 0, max: 70 };
  function sim(dt, player) {
    let sp = 0; if (a.goal) { v.subVectors(a.goal, a.pos); v.y = 0; const d = v.length(); if (d < 0.05 + a.want * dt) { a.goal = null; a.onArrive?.(); } else { const dy = wrap(yawTo(a.pos, a.goal) - a.yaw); a.yaw = wrap(a.yaw + clamp(dy, -a.turn * dt, a.turn * dt)); sp = a.want * smooth(1.6, 0.4, Math.abs(dy)); } }
    else if (a.face) { const dy = wrap(yawTo(a.pos, a.face) - a.yaw); a.yaw = wrap(a.yaw + clamp(dy * 6, -a.turn, a.turn) * dt); }
    a.speed = damp(a.speed, sp, sp > a.speed ? 4 : 8, dt); if (a.speed > 0.01) { a.pos.x += Math.sin(a.yaw) * a.speed * dt; a.pos.z -= Math.cos(a.yaw) * a.speed * dt; } if (a.solid && !a.hang) world.move(a.pos, 0, 0, a.radius, 2.5); if (a.solid && !a.hang) a.pos.y = world.floor(a.pos.x, a.pos.z, a.pos.y).y;
    if (a.clip) { const c = a.clip; c.t += dt; if (rig.play(c.c, c.t)) { a.pose = c.c[c.c.length - 1][1]; a.clip = null; a.bt = a.bT = 1; c.done?.(); } }
    else { a.bt = Math.min(a.bt + dt, a.bT); const k = EASE.inOut(a.bT ? a.bt / a.bT : 1), wk = smooth(0.05, 0.4, a.speed); if (k < 1) rig.blend(a.from, a.pose, k); else rig.pose(a.pose); if (wk > 0 && a.pose === o.stand) rig.pose(a.walkPose, wk); }
    if (a.hang) hang(rig, a, dt); else gait.update(dt, a.pos, a.yaw); o.extra?.(rig, a, dt); rig.breathe(...(o.breathe ?? [1, 13, 1])); if (a.look && player) rig.look(player, LOOK, a.lookK); else rig.look(null); if (a.hang) hold(rig, a); skirt?.update(dt); rig.commit();
  }
  return a;
}
