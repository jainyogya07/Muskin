// The palm in front of him is not his own. It has come over his left shoulder, from behind. Its fingers close.
import * as THREE from 'three';
import { Rig } from '../core/rig.js';
import { clamp, damp, noise, smooth } from '../core/space.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), S = 0.42, n1 = (a) => V(...a).normalize();
/** where it is (camera axes, metres): behind him; over his shoulder; there, like his own; at his face */
const WAY = [{ p: V(-0.42, 0.10, 0.10), f: n1([0.2, 0.1, -1]), n: n1([0.2, -1, 0]) }, { p: V(-0.33, 0.02, -0.26), f: n1([0.45, 0.25, -0.85]), n: n1([0.5, -0.6, 0.4]) }, { p: V(-0.055, -0.085, -0.385), f: n1([0.56, 0.80, -0.24]), n: n1([0.10, 0.16, 1]) }, { p: V(-0.015, -0.045, -0.195), f: n1([0.42, 0.90, -0.05]), n: n1([0.02, 0.06, 1]) }];

/** T.out(k): 0 away … 1 in front of him (the place of his own left palm), T.close 0..1, T.grab(): it takes his face (a promise). Goes with ctx.camera */
export async function createThirdHand(ctx, s) {
  const { assets, mats, camera } = ctx, keep = assets.cache.get('g:arms'); assets.cache.delete('g:arms'); const g = await assets.glb('arms'); if (keep) assets.cache.set('g:arms', keep); else assets.cache.delete('g:arms');
  const object = new THREE.Group(), sway = new THREE.Group(), lamp = new THREE.Object3D(), skins = [], jobs = [], gone = []; object.name = 'thirdhand'; object.scale.setScalar(S); object.add(sway); lamp.position.set(0, -0.05, -0.4); camera.add(object, lamp); const set = mats.lightSet(lamp, { h: 0, wrap: 0.1 }); object.visible = false;
  g.scene.traverse((o) => { if (o.isSkinnedMesh) skins.push(o); }); const rig = new Rig(new THREE.Group().add(g.scene)), v = V(); rig.home({ spine1: { fwd: 0 } }); const eye = rig.world('eyeL', V()).add(rig.world('eyeR', V())).multiplyScalar(0.5); eye.y += 0.01;
  for (const o of skins) { const sk = o.skeleton, W = o.geometry.attributes.skinWeight, J = o.geometry.attributes.skinIndex, i = sk.bones.findIndex((b) => b.name === 'handL'), j = sk.bones.findIndex((b) => b.name === 'foreL'); let l = 0; for (let k = 0; k < W.count; k += 7) for (let c = 0; c < 4; c++) if (J.getComponent(k, c) === i || J.getComponent(k, c) === j) l += W.getComponent(k, c); if (l < 1) { gone.push(o); continue; }
    const hand = o.material.name === 'muskin_hand'; o.material = mats.actor(hand ? 'dead_hand' : 'suit', set, { key: 'third_' + (hand ? 'h' : 's'), side: hand ? THREE.FrontSide : THREE.DoubleSide }); if (hand) o.material.color.setRGB(0.64, 0.73, 0.86); jobs.push(o.material.userData.ready); o.frustumCulled = false; o.bindMode = 'detached'; o.bindMatrix.identity(); o.bindMatrixInverse.identity(); o.castShadow = o.receiveShadow = false; o.quaternion.identity(); o.scale.setScalar(1); sway.add(o); }
  for (const o of gone) o.parent?.remove(o); await Promise.all(jobs); const off = V(0.08, 0.25, 0.12); /* his shoulder is higher than ours, and behind it */ for (const o of skins) o.position.copy(eye).negate().add(off);
  let k = 0, t = 0, act = null; const P = V(), F = V(), N = V(), at = (x) => { const i = Math.min(2, Math.floor(x)), f = smooth(0, 1, x - i), A = WAY[i], B = WAY[i + 1]; P.lerpVectors(A.p, B.p, f); F.lerpVectors(A.f, B.f, f).normalize(); N.lerpVectors(A.n, B.n, f).normalize(); };
  const T = { object, rig, set, to: 0, speed: 2.4, close: 0, tremble: 1, get k() { return k; }, get on() { return object.visible; }, show(on = true) { object.visible = set.on = on; return T; },
    /** it is simply there, as if it had been his */ put(x = 1) { T.to = k = x; T.close = 0; act = null; return T.show(); }, out(x = 1) { T.to = x; return T.show(); }, away() { T.to = 0; return T; },
    grab(sec = 0.42) { return new Promise((ok) => { act = { t: 0, T: sec, ok }; }); },
    update(dt) {
      if (!object.visible) return; t += dt; let x = 0, c = T.close; if (act) { act.t += dt; const q = clamp(act.t / act.T); x = smooth(0.25, 1, q); c = Math.max(c, smooth(0, 0.55, q) * 0.55 + 0.45 * smooth(0.6, 1, q)); if (q >= 1 && act.ok) { const f = act.ok; act.ok = null; f(); } } else { k = damp(k, T.to, T.speed * 2, dt); if (T.to === 0 && k < 0.02) { T.show(false); return; } }
      at(k * 2 + x); const tr = 0.0022 * T.tremble; P.x += tr * noise(t * 9); P.y += tr * noise(t * 11 + 5) + 0.003 * Math.sin(t * 1.3); rig.tick(dt); v.copy(P).sub(off).add(eye); rig.hand('L', { p: v, f: F, n: N, on: 'palm' }); const w = 0.03 * noise(t * 2.1);
      rig.grip('handL', { index: 0.06 + 0.62 * c + w, mid: 0.05 + 0.66 * c, ring: 0.09 + 0.66 * c - w, pinky: 0.14 + 0.62 * c + 0.03 * noise(t * 1.7 + 4), thumb: 0.05 + 0.55 * c, spread: 1 - 0.7 * c }); rig.commit();
    },
    dispose() { camera.remove(object, lamp); set.dispose?.(); for (const o of skins) { o.geometry.dispose(); o.material.dispose?.(); } } };
  s?.keep?.(() => T.dispose()); return T;
}
