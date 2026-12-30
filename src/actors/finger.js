// His own finger, 36 times as large, coming through the ceiling of the landing. Three joints and a hand above them that nobody sees whole.
//   const f = await createFinger(ctx);  f.show().at(tip, yaw).bend(8, 12, 6);  f.to(tip, seconds, { bend, yaw, ease });  each frame: f.update(dt);
// The tip is what is placed: whatever the joints do, it stays where it was put. The pad looks along yaw. bend: degrees towards the pad, from the knuckle down.
import * as THREE from 'three';
import { clamp, damp, lerp, noise, wrap } from '../core/space.js';

const V = () => new THREE.Vector3(), v = V(), w = V(), q = new THREE.Quaternion(), X = new THREE.Vector3(1, 0, 0), D = Math.PI / 180;
const NAMES = ['f1', 'f2', 'f3'];

export async function createFinger(ctx, { shadow = !ctx.q.phone } = {}) {
  const { assets, mats, scene } = ctx, g = await assets.glb('finger'), root = new THREE.Group(), meshes = [], jobs = [], B = {}, J = {}; root.name = 'finger'; root.visible = false; root.add(g.scene); scene.add(root);
  for (const [k, p] of Object.entries(g.meta.joints)) J[k] = new THREE.Vector3(p[0], p[2], -p[1]);
  g.scene.traverse((o) => { if (o.isBone) B[o.name] = o; if (o.isMesh) meshes.push(o); });
  const set = mats.lightSet(root, { h: 1.4, wrap: 0.10 }), U = { uPress: { value: 0 }, uQ: { value: new THREE.Vector4(0, 0, 0, 1) } /* packed numbers -> metres */, uCeil: { value: 8.90 } };
  // what presses against something goes flat and pale: the blood leaves it
  const DARK = 'diffuseColor.rgb *= smoothstep( uCeil + 0.05, uCeil - 0.55, vWp.y ) * 0.94 + 0.06;';                       // no light reaches into the hole
  const PRESS = { uniforms: U, vpars: 'uniform float uPress; uniform vec4 uQ; varying float vPale;', vbegin: '{ float k = smoothstep( 0.62, 0.12, position.y * uQ.w + uQ.y ) * smoothstep( 0.02, 0.30, - normal.z ); vPale = k * uPress; transformed.z += k * uPress * 0.055 / uQ.w; }', fpars: 'varying float vPale; uniform float uCeil;', fcolor: DARK + 'diffuseColor.rgb = mix( diffuseColor.rgb, vec3( dot( diffuseColor.rgb, vec3( 0.4, 0.4, 0.2 ) ) ) * vec3( 1.25, 1.08, 0.86 ), 0.75 * vPale );' };
  // the hand stays above the ceiling: only what is in the hole is drawn
  const ABOVE = { uniforms: { uCeil: U.uCeil }, fpars: 'uniform float uCeil;', fcolor: 'if ( vWp.y < uCeil ) discard;' + DARK };
  for (const m of meshes) { const n = m.material.name, old = m.material; m.name = n; m.material = mats.actor(n, set, { patch: n === 'finger' ? PRESS : ABOVE, key: `finger_${n}` }); jobs.push(m.material.userData.ready); m.material.color.setRGB(...(n === 'finger' ? [0.47, 0.555, 0.62] : [0.34, 0.38, 0.42])); m.castShadow = shadow && n === 'finger'; m.receiveShadow = true; m.frustumCulled = false; old.dispose(); }
  await Promise.all(jobs); { const k = meshes[0].skeleton, i = k.bones.findIndex((b) => b.name === 'hand'), e = k.boneInverses[i].elements; U.uQ.value.set(e[12] + J.hand.x, e[13] + J.hand.y, e[14] + J.hand.z, e[0]); }
  const f = {
    root, meshes, set, U, on: false, tip: V(), yaw: 0, tilt: 0, lean: 0, press: 0, pressTo: 0, alive: 1, t: 0, b: [6, 10, 6], bTo: [6, 10, 6], _m: null, _off: V(),
    show(on = true) { f.on = root.visible = on; set.on = on; if (!on) mats.noCapsule(0); return f; },
    at(p, yaw = f.yaw) { f.tip.copy(p); f.yaw = yaw; f._m = null; pose(); return f; },
    bend(a, b, c) { f.b[0] = f.bTo[0] = a; f.b[1] = f.bTo[1] = b; f.b[2] = f.bTo[2] = c; pose(); return f; },
    /** the tip goes to p in sec seconds. ease(k) -> k; bend: [a,b,c] reached on the way */
    to(p, sec, { bend = null, yaw = f.yaw, ease = (k) => k * k * (3 - 2 * k), done = null } = {}) { f._m = { a: f.tip.clone(), b: p.clone(), y0: f.yaw, y1: f.yaw + wrap(yaw - f.yaw), t: 0, T: Math.max(sec, 1e-3), b0: [...f.b], b1: bend ?? [...f.bTo], ease, done }; return f; },
    get busy() { return !!f._m; },
    update(dt) {
      if (!f.on) return; f.t += dt; const m = f._m;
      if (m) { m.t += dt; const k = m.ease(clamp(m.t / m.T)); f.tip.lerpVectors(m.a, m.b, k); f.yaw = lerp(m.y0, m.y1, k); for (let i = 0; i < 3; i++) f.b[i] = f.bTo[i] = lerp(m.b0[i], m.b1[i], k); if (m.t >= m.T) { f._m = null; m.done?.(); } }
      f.press = damp(f.press, f.pressTo, 7, dt); U.uPress.value = f.press; pose();
    },
    free() { scene.remove(root); set.dispose(); mats.noCapsule(0); for (const m of meshes) { m.geometry.dispose(); m.material.dispose(); } assets.cache.delete('g:finger'); },
  };
  function pose() { // joints first, then the hand goes where the tip needs it
    const t = f.t, a = f.alive; v.copy(J.f3).negate();                                          // tip seen from the last joint
    for (let i = 2; i >= 0; i--) { const d = f.b[i] + a * (0.9 * noise(t * 0.9 + i * 7) + 0.35 * noise(t * 4.3 + i * 3)); B[NAMES[i]].quaternion.setFromAxisAngle(X, d * D); v.applyQuaternion(B[NAMES[i]].quaternion); v.add(J[NAMES[i]]).sub(i ? J[NAMES[i - 1]] : J.hand); }
    v.add(J.hand); q.setFromEuler(root.rotation.set(-f.tilt, -f.yaw, f.lean, 'YXZ')); v.applyQuaternion(q); root.position.copy(f.tip).sub(v); f._off.copy(v);
    if (f.on) { root.updateMatrixWorld(true); B.f3.getWorldPosition(w); mats.capsule(0, f.tip, w, 0.34, 0.75); }
  }
  pose(); return f;
}
