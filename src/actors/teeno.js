// All three in one body (Loop 8, phase 2). Legs, platform, left arm and crown are the Carousel; chest, fire and right arm are Furnace-head; the frame, thirteen faces and two thin arms are the Frame-head.
// It walks like the Carousel (src/actors/carousel.js: place, walkTo, reach, hunch, leanTo, tear …) and has besides:
//   doorTo (0..1 the furnace in its chest), fireTo, scream (0..1), hookTo + hookAt, voltTo, bulbsTo, point('pole' | 'rod' | 'fire' | 'handle' | 'frame', out)
import * as THREE from 'three';
import { createCarousel, VOLT } from './carousel.js';
import { fleshPatch, nearTorch } from './framehead.js';
import { furnacePatches, flameMat } from './furnace.js';
import { NOISE } from './walker.js';
import { clamp, damp, lerp, noise, rand, smooth, wrap } from '../core/space.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), v = V(), w = V(), a1 = V(), a2 = V(), qN = new THREE.Quaternion(), qF = new THREE.Quaternion(), qa = new THREE.Quaternion(), qb = new THREE.Quaternion(), eu = new THREE.Euler(), mA = new THREE.Matrix4(), UP = V(0, 1, 0), bl = (p) => V(p[0], p[2], -p[1]);
const NET = VOLT.slice(VOLT.indexOf('if ( uVolt')).replaceAll('vR', '( vR * 1.9 )');

export async function createTeeno(ctx, { light = true } = {}) {
  const { scene } = ctx, faces = (n, mouth) => ({ uFace: { value: Array.from({ length: 16 }, () => new THREE.Vector4()) }, uLook: { value: Array.from({ length: 16 }, () => V()) }, mouth, F: Array.from({ length: n }, (_, i) => ({ i, ph: rand() * 10, x: 0, y: 0, tx: 0, ty: 0, st: rand() * 2, bt: rand() * 3, bk: 0, jaw: 0, out: 0 })) }), top = faces(13, 0.05), box = faces(13, 0.25);
  const FU = { uHeat: { value: 1 }, uBeat: { value: 0 }, uFire: { value: 1 }, uBurn: { value: 0 }, uBlue: { value: 0 }, uAsh: { value: 0 }, uNear: { value: 0 } }; let tee = null;
  const kin = {
    file: 'teeno', tex: { fu_iron: 'iron', fu_flesh: 'fh_flesh', fu_brass: 'brass' }, shadow: ['burnt', 'coat', 'cart_gold', 'fu_iron'], limbs: { harmL: ['harmL', 'hforeL', 'hhandL'], harmR: ['harmR', 'hforeR', 'hhandR'] },
    patches(U, meta) {
      FU.uT = U.uT; const f = furnacePatches(FU, box.uFace, box.uLook, { own: true, s: meta.kb }), flesh = fleshPatch(top.uFace, top.uLook, { own: true, s: meta.kh }), P = {}, OWN = { vpars: 'attribute vec3 _own; varying vec3 vR;', vbegin: 'vR = _own * 3.0;', fpars: 'uniform float uT; varying vec3 vR;' + NOISE };
      for (const n of ['burnt', 'coat_b', 'firebrick', 'coal']) P[n] = f[n]; P.fu_flesh = f.fh_flesh; P.fu_iron = f.iron; P.claw = { ...OWN, fout: f.claw.fout }; P.fu_brass = { ...OWN, fout: nearTorch('0.65', '0.16', '0.55') };
      P.fh_flesh = { ...flesh, vpars: flesh.vpars + 'varying vec3 vR;', vbegin: 'vR = _own * 3.0;' + flesh.vbegin, fpars: flesh.fpars + OWN.fpars, fout: nearTorch('0.62', '0.055', '0.80') };
      P.coat = { ...OWN, fout: nearTorch('0.50', '0.12', '0.90') }; P.suit = { ...P.coat }; P.canvas = { ...OWN, fcolor: 'diffuseColor.rgb *= vec3( 0.20, 0.13, 0.10 );', fout: nearTorch('0.45', '0.06', '0.92') }; P.wood_dark = { ...OWN }; P.cart_gold = P.trim_gold = { ...OWN, fout: nearTorch('0.65', '0.16', '0.55') };
      for (const n in P) { const p = P[n]; P[n] = { ...p, uniforms: { ...p.uniforms, uVolt: U.uVolt, uT: U.uT }, vpars: 'attribute vec4 color; varying float vA_;' + (p.vpars ?? ''), vbegin: 'vA_ = color.a;' + (p.vbegin ?? ''), fpars: 'varying float vA_; uniform float uVolt;' + (p.fpars ?? ''), fcolor: (p.fcolor ?? '') + 'diffuseColor.rgb *= mix( 0.16, 1.0, vA_ );', femissive: (p.femissive ?? '') + NET }; } return P;
    },
    own: { flame: (U) => flameMat({ ...FU, uT: U.uT }, true) },
    tune(m) { const n = m.name, a = m.material; if (n === 'coat') { a.color.setRGB(2.9, 2.55, 2.3); a.roughness = 0.72; } if (n === 'fh_flesh') a.normalScale.set(1.35, 1.35); if (n === 'burnt') a.normalScale.set(1.25, 1.25); if (n === 'coat_b') a.normalScale.set(0.45, 0.45); if (n === 'fu_iron') { a.metalness = 0.75; a.roughness = 1.15; } },
    hook(dt, t, h) { if (tee) hook(dt, t, h); },
  };
  const lamp = light ? new THREE.PointLight(0xff6a1e, 0, 14, 1.6) : null; if (lamp) scene.add(lamp);                       // before the first picture, or every shader is built again
  const car = await createCarousel(ctx, { still: false, kin }), M = car.meta, R = car.R, C = bl(M.at.frame).sub(R.frame), HF = bl(M.hand.f).normalize(), HN = bl(M.hand.n).normalize(), HB = basis(HF, HN).invert(), [SX, SY] = M.size, AT = { pole: ['body', bl(M.at.pole)], rod: ['torso', bl(M.at.rod)], fire: ['torso', bl(M.at.fire)], handle: ['door', bl(M.at.handle)], frame: ['frame', bl(M.at.frame)] };
  function basis(f, n) { return mA.makeBasis(f, n, w.crossVectors(f, n)).clone(); }
  const jk = { t: 0, y: 0, p: 0, r: 0, cy: 0, cp: 0, cr: 0 }, pN = V(), pF = V(), show = car.show, update = car.update, free = car.free;

  tee = Object.assign(car, {
    door: 0, doorTo: 0, fire: 1, fireTo: 1, blue: 0, blueTo: 0, ash: 0, power: 1.6, /** 0..1 how all of them scream */ scream: 0, faceOut: 0, /** the thin right arm with the hook: 0 hangs, 1 goes to hookAt (world) */ hookK: 0, hookTo: 0, hookAt: V(), /** 1 = his left hand lets go of the frame */ letGo: 0, letGoTo: 0, jerk: 1, smoke: 1, lamp, FU,
    show(on = true) { show(on); if (!on && lamp) lamp.intensity = 0; return tee; },
    /** places that matter, in the world: the end of the pole between its legs, the rod on top, the fire, the handle of the door, the middle of the frame */
    point(k, out = V()) { const [b, p] = AT[k]; car.B[b].updateWorldMatrix(true, false); return out.copy(p).sub(R[b]).applyMatrix4(car.B[b].matrixWorld); },
    /** one horse is missing (at 35 degrees): the platform goes on until that gap is in front of the door, and stops */
    aim() { const q = Math.PI * 2, a = (-55 * Math.PI) / 180; car.spinTo = 0; aimed = a + Math.ceil((car.deck - a) / q) * q; return tee; }, /** how open the gap is in front of the door now, 0..1 */ gap() { return smooth(0.9, 0.35, Math.abs(wrap(car.deck + (55 * Math.PI) / 180))); }, turnOn(k = 0.4) { aimed = null; car.spinTo = k; return tee; },
    /** a piece comes off: frame | halo … (all bones that hang on it) */
    lose(name, to, o = {}) { const all = (b) => [b, ...M.parents.flatMap((p, i) => (names[p] === b ? all(names[i]) : []))]; return car.tear(name, to, { bones: all(name), ...o }); },
    update(dt, eye) { if (aimed != null) car.deck = damp(car.deck, aimed, 3, dt); update(dt, eye); if (car.on) glow(dt); },
    free() { if (lamp) scene.remove(lamp); free(); },
  });
  const names = Object.keys(M.joints); let aimed = null;

  function hook(dt, t, h) {
    const { B, qTor, pTor, solve, limb, toModel, look, tr } = h; dt = Math.min(dt, 0.05);
    tee.door = damp(tee.door, tee.doorTo, tee.doorTo > tee.door ? 7 : 5, dt); B.door.quaternion.setFromAxisAngle(UP, (tee.door * (116 + 3 * Math.sin(t * 2.3)) * Math.PI) / 180 + 0.02 * tr * noise(t * 30));
    // the frame: it keeps still, and then it is somewhere else
    pN.subVectors(R.neck, R.torso).applyQuaternion(qTor).add(pTor); toModel(a1, look); a1.sub(pN).y -= 1.2; a1.applyQuaternion(qa.copy(qTor).invert()); const y = clamp(Math.atan2(-a1.x, -a1.z), -1.0, 1.0) * car.lookK, p = clamp(Math.atan2(a1.y, Math.hypot(a1.x, a1.z)), -0.75, 0.35) * car.lookK;
    jk.t -= dt * (1 + tee.scream * 3); if (jk.t < 0) { jk.t = tee.jerk ? 0.18 + rand() * 1.1 : 0; jk.y = y; jk.p = p; jk.r = tee.jerk * (rand() - 0.5) * 0.34; } const k = tee.jerk ? 24 : 4; jk.cy = damp(jk.cy, jk.y, k, dt); jk.cp = damp(jk.cp, jk.p, k, dt); jk.cr = damp(jk.cr, jk.r, k, dt); const sh = 0.05 * (tee.scream + tr);
    B.neck.quaternion.setFromEuler(eu.set(jk.cp * 0.40, jk.cy * 0.35, jk.cr * 0.3, 'YXZ')); B.frame.quaternion.setFromEuler(eu.set(jk.cp * 0.60 + sh * noise(t * 33), jk.cy * 0.65 + sh * noise(t * 37 + 3), jk.cr * 0.7 + sh * noise(t * 41 + 7), 'YXZ'));
    qN.copy(qTor).multiply(B.neck.quaternion); qF.copy(qN).multiply(B.frame.quaternion); pF.subVectors(R.frame, R.neck).applyQuaternion(qN).add(pN);
    // his left hand holds the frame from behind, fingers round its edge; the right one with the hook feels its way
    tee.letGo = damp(tee.letGo, tee.letGoTo, 3, dt); tee.hookK = damp(tee.hookK, tee.hookTo, 6, dt);
    for (const [s, sg] of [['L', -1], ['R', 1]]) {
      const l = limb['harm' + s], A = v.subVectors(R[l.a], R.torso).applyQuaternion(qTor).add(pTor).clone(), T = V(), pole = V(sg, 0.15, 0.5), f = V(), n = V(), free = s === 'L' ? tee.letGo : 1;
      const rest = V(sg * (0.95 + 0.08 * Math.sin(t * 0.9 + sg)), R[l.a].y - R.torso.y + 0.10 + 0.10 * Math.sin(t * 0.7 + sg * 2), -0.95 - 0.10 * Math.sin(t * 0.53)).applyQuaternion(qTor).add(pTor), fr = V(-sg * 0.30, -0.45 + 0.2 * Math.sin(t * 0.8), -1).applyQuaternion(qTor).normalize(), nr = V(-sg * 0.8, -0.5, 0).applyQuaternion(qTor).normalize();
      T.copy(C).add(a2.set(sg * (SX + 0.035), -SY * 0.42, 0.20)).applyQuaternion(qF).add(pF); f.set(-sg * 0.10, 0.12, -1).applyQuaternion(qF).normalize(); n.set(-sg, 0, 0).applyQuaternion(qF); T.lerp(rest, free); f.lerp(fr, free).normalize(); n.lerp(nr, free).normalize();
      if (s === 'R' && tee.hookK > 0.001) { toModel(a2, tee.hookAt); T.lerp(a2, tee.hookK); f.lerp(a1.subVectors(a2, A).normalize(), tee.hookK * 0.8).normalize(); }
      pole.applyQuaternion(qTor); solve(l, A, T, pole, qTor); n.addScaledVector(f, -n.dot(f)).normalize(); qb.setFromRotationMatrix(basis(f, n).multiply(HB)); B[l.c].quaternion.copy(qa.copy(l.qb).invert().multiply(qb));
    }
    crowd(top, dt, t, y - jk.cy, p - jk.cp); crowd(box, dt, t, 0, 0);
  }
  /** thirteen in the frame, nine in the fire: everybody for himself, and all of them at once when it hurts */
  function crowd(c, dt, t, lx, ly) {
    const S = tee.scream; for (const f of c.F) { const u = c.uFace.value[f.i], l = c.uLook.value[f.i]; f.ph += dt * (0.5 + 2 * S); f.st -= dt; if (f.st < 0) { f.st = 0.4 + rand() * 2; if (rand() < 0.55) { f.tx = clamp(lx, -0.6, 0.6); f.ty = clamp(ly, -0.4, 0.4); } else { f.tx = (rand() - 0.5) * 0.9; f.ty = (rand() - 0.5) * 0.45; } } f.x = damp(f.x, f.tx, 20, dt); f.y = damp(f.y, f.ty, 20, dt); f.bt -= dt; if (f.bt < 0) { f.bt = 1.4 + rand() * 4; f.bk = 0.18; } f.bk = Math.max(0, f.bk - dt);
      f.jaw = damp(f.jaw, c.mouth + 0.16 * Math.abs(Math.sin(f.ph * 1.7 + f.i)) + S * (0.95 + 0.08 * Math.sin(t * (17 + f.i) + f.i)), 14, dt); f.out = damp(f.out, tee.faceOut + 0.25 * S, 7, dt); u.set(f.jaw, (f.bk > 0 ? Math.sin((f.bk / 0.18) * Math.PI) : 0) * (1 - 0.9 * S) - 0.5 * S, 0, f.out + 0.05 * Math.sin(f.ph)); l.set(f.x, f.y, 0); }
  }
  /** fire in its chest: one lamp for the room, embers, smoke */
  function glow(dt) {
    const t = car.U.uT.value, b = (t * 1.05) % 1, beat = Math.exp(-b * 9) + 0.6 * Math.exp(-Math.abs(b - 0.26) * 13), fl = 0.80 + 0.20 * Math.sin(t * 11 + Math.sin(t * 7.3)) * Math.sin(t * 5.1) + 0.12 * Math.sin(t * 23); tee.fire = damp(tee.fire, tee.fireTo, 5, dt); tee.blue = damp(tee.blue, tee.blueTo, 1.6, dt); FU.uBlue.value = tee.blue; FU.uAsh.value = tee.ash; FU.uBeat.value = beat; FU.uFire.value = tee.fire * fl; FU.uHeat.value = lerp(0.35, 1, tee.fire) * (0.92 + 0.08 * fl) + 0.25 * tee.scream * tee.fire;
    tee.point('fire', v); if (lamp) { a1.set(0, 0, -1).applyQuaternion(car.B.torso.getWorldQuaternion(qa)); lamp.position.copy(v).addScaledVector(a1, 1.35); lamp.intensity = tee.power * tee.fire * fl * (0.22 + 0.78 * tee.door) * (1 - smooth(0.1, 0.8, tee.ash)); lamp.color.setRGB(1 - 0.92 * tee.blue, 0.145 + 0.09 * tee.blue, 0.013 + 0.98 * tee.blue); }
    const S = ctx.small; if (!S || tee.fire < 0.2) return; const r = dt * (ctx.q.phone ? 8 : 18) * tee.smoke; if (rand() < r) S.dust(v.clone().add(w.set((rand() - 0.5) * 0.9, (rand() - 0.5) * 0.6, (rand() - 0.5) * 0.9)), { n: 1, c: tee.blue > 0.5 ? [0.03, 0.10, 0.30] : [0.26, 0.085 + rand() * 0.04, 0.014], s: 0.016, spread: 0.3, v: 0.5, life: 1.9, a: 0, fall: 1.0, grow: 0 }); if (rand() < r * 0.35) S.dust(v.clone().setY(v.y + 1.1), { n: 1, c: [0.10, 0.09, 0.08], s: 0.34, spread: 0.3, v: 0.2, life: 3.2, a: 0.40, fall: 0.6, grow: 2.6 });
  }
  return tee;
}
