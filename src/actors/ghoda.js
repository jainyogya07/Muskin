// The horses of the Carousel after they have got off. No clips: every leg is a wave, the wave knows how fast the horse is. They stand like toys until you look away.
import * as THREE from 'three';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { PAINT, VOLT, VP, COMMON } from './carousel.js';
import { clamp, damp, lerp, smooth, wrap, yawTo, noise } from '../core/space.js';

const V = () => new THREE.Vector3(), v = V(), w = V(), eu = new THREE.Euler(), q0 = new THREE.Quaternion(), mA = new THREE.Matrix4(), D = Math.PI / 180, TAU = Math.PI * 2;
// paint numbers of horse.py: bare, coat, hoof, mane, cloth, cloth 2, saddle, gold, red, tooth, black, eye, white, gem
const GLD = [0.50, 0.30, 0.08], CRM = [0.55, 0.47, 0.33], TOOTH = [0.60, 0.50, 0.30], BLK = [0.012, 0.011, 0.010], MOUTH = [0.16, 0.012, 0.010], GEM = [0.30, 0.01, 0.01], WHT = [0.6, 0.56, 0.46];
const COATS = [
  { coat: CRM, mane: [0.05, 0.03, 0.02], a: [0.42, 0.035, 0.025], b: [0.62, 0.33, 0.03], c: [0.035, 0.13, 0.30] }, { coat: [0.034, 0.030, 0.030], mane: CRM, a: GLD, b: [0.42, 0.035, 0.025], c: [0.05, 0.20, 0.11] },
  { coat: [0.23, 0.075, 0.036], mane: [0.03, 0.02, 0.02], a: [0.035, 0.13, 0.30], b: CRM, c: [0.42, 0.035, 0.025] }, { coat: [0.34, 0.33, 0.30], mane: [0.20, 0.05, 0.03], a: [0.05, 0.20, 0.11], b: [0.62, 0.33, 0.03], c: [0.55, 0.16, 0.16] },
];
const pal = (k) => { const c = COATS[k % 4]; return [[0, 0, 0], c.coat, BLK, c.mane, c.a, c.b, c.c, GLD, MOUTH, TOOTH, BLK, BLK, WHT, GEM].map((x) => new THREE.Vector3(...x.map(Math.sqrt))); };
const JUMP = { body: 7, chest: 4, neck1: 3, neck2: -8, head: -14, jaw: -7, hip: 3, fSL: 24, fAL: 34, fBL: -108, fCL: -34, fSR: 12, fAR: 22, fBR: -88, fCR: -30, hTL: -20, hAL: -26, hBL: 24, hCL: -30, hTR: 4, hAR: -34, hBR: 38, hCR: -36, tail1: 12, tail2: 16 };
// when each foot comes down, part of one stride: [front L, front R, hind L, hind R]
const GAIT = { walk: { ph: [0.25, 0.75, 0, 0.5], len: 1.35, amp: 0.62, bob: 0.018, pitch: 1.2 }, trot: { ph: [0.5, 0, 0, 0.5], len: 2.1, amp: 0.85, bob: 0.05, pitch: 1.5 }, gallop: { ph: [0.46, 0.60, 0, 0.13], len: 3.7, amp: 1.25, bob: 0.085, pitch: 6.5 } };

/** paint 0..3 · lo: the light copy. h.place(p,yaw).show(); h.goTo(p, speed); h.pose = 'jump' | 'stand' | 'rear' | 'run'; h.fall(); h.volt */
export async function createHorse(ctx, { paint = 0, lo = ctx.q.phone, shadow = !ctx.q.phone, wear = '0.40' } = {}) {
  const { assets, mats, scene, world } = ctx, g = await assets.glb(lo ? 'horse_lo' : 'horse'), body = clone(g.scene), root = new THREE.Group(), R = {}, B = {}, meshes = [], jobs = []; root.name = 'horse'; root.visible = false; root.add(body); scene.add(root);
  for (const [k, p] of Object.entries(g.meta.joints)) R[k] = new THREE.Vector3(p[0], p[2], -p[1]); body.traverse((o) => { if (R[o.name]) B[o.name] = o; if (o.isMesh) meshes.push(o); });
  const U = { uT: { value: paint * 3.7 }, uOpen: { value: 0 }, uWave: { value: 0 }, uShine: { value: 0 }, uWetC: { value: 0 }, uGust: { value: 0 }, uVolt: { value: 0 }, uBulb: { value: 0 }, uRun: { value: 0 }, uRing: { value: new THREE.Vector4(2.62, 5.86, 2.8, 3.36) }, uBelly: { value: 0 }, uQ: { value: new THREE.Vector4(0, 0, 0, 1) }, uEyeT: { value: V() }, uPal: { value: pal(paint) }, uLook: { value: 0 } }, set = mats.lightSet(root, { h: 1.1, wrap: 0.10 });
  { const s = meshes[0].skeleton, i = s.bones.indexOf(B.body), e = s.boneInverses[i].elements; U.uQ.value.set(e[12] + R.body.x, e[13] + R.body.y, e[14] + R.body.z, e[0]); }
  const vp = `${VP} uniform vec3 uPal[ 14 ]; varying float vId;`, vb = 'float id_ = floor( color.r * 15.9375 + 0.5 ); vId = id_; vC = vec4( uPal[ int( id_ ) ], color.a ); vR = position * uQ.w + uQ.xyz;', dark = { iron: 'vec3( 0.40, 0.30, 0.25 )', wood_raw: 'vec3( 0.30, 0.24, 0.19 )' };
  for (const m of meshes) {
    const n = m.material.name, P = PAINT(wear, dark[n]); m.name = n;
    m.material = mats.actor(n, set, { patch: { ...P, vpars: vp, vbegin: vb, fpars: P.fpars.replace(COMMON, `${COMMON} varying float vId; uniform float uLook;`), frough: `${P.frough} if ( vId > 10.5 && vId < 11.5 ) roughnessFactor = 0.05; else if ( vId > 8.5 && vId < 9.5 ) roughnessFactor = 0.22;`, femissive: `if ( vId > 10.5 && vId < 11.5 ) totalEmissiveRadiance += vec3( 1.0, 0.16, 0.05 ) * uLook; ${VOLT}`, uniforms: U, fout: 'outgoingLight -= ( reflectedLight.directSpecular * 0.7 + reflectedLight.indirectSpecular * 0.35 );' }, key: `ghoda_${n}` }); jobs.push(m.material.userData.ready); m.castShadow = shadow; m.receiveShadow = true; m.frustumCulled = false;
  }
  await Promise.all(jobs); const iron = meshes.find((m) => m.name === 'iron'); if (iron) iron.material.metalness = 0.8;

  const P = Object.fromEntries(Object.keys(B).map((k) => [k, 0])), h = { root, B, R, U, set, meshes, paint, on: false, pos: V(), yaw: 0, scale: 1, speed: 0, want: 0, goal: null, path: null, turn: 1.9, turnNow: 0, phase: paint * 0.27, pose: 'jump', poseK: 1, rearK: 0, fallK: 0, fallTo: 0, side: paint % 2 ? 1 : -1, jaw: 0.3, jawTo: 0.3, look: null, lookK: 0, lookTo: 0, ny: 0, np: 0, eye: 0, volt: 0, voltTo: 0, wet: 0, jerk: 0.5, lift: 0, dead: false, onStep: null, onArrive: null, solid: false,
    place(p, yaw = h.yaw) { h.pos.copy(p); h.pos.y = world.floor(p.x, p.z, p.y + 0.6).y; h.yaw = yaw; h.goal = null; h.speed = 0; return h; }, show(on = true) { h.on = root.visible = on; set.on = on; return h; },
    goTo(p, speed = 7) { h.goal = (h._g ??= V()).copy(p); h.want = speed; h.pose = 'run'; return h; }, stop() { h.goal = null; h.want = 0; return h; }, rear() { h.pose = 'rear'; h.goal = null; h.want = 0; return h; }, fall(side = h.side) { h.side = side; h.fallTo = 1; h.goal = null; h.want = 0; h.dead = true; return h; }, up() { h.fallTo = 0; h.dead = false; h.pose = 'stand'; return h; },
    at(b, out, x = 0, y = 0, z = 0) { B[b].updateWorldMatrix(true, false); return out.set(x, y, z).applyMatrix4(B[b].matrixWorld); }, update, free() { scene.remove(root); set.dispose(); for (const m of meshes) m.material.dispose(); } };

  const set1 = (k, d) => { P[k] = d; }, legs = [['fS', 'fA', 'fB', 'fC', 'L', 0], ['fS', 'fA', 'fB', 'fC', 'R', 1], ['hT', 'hA', 'hB', 'hC', 'L', 2], ['hT', 'hA', 'hB', 'hC', 'R', 3]], T = {}, foot = [0, 0, 0, 0];
  function update(dt, eye) {
    U.uT.value += dt; const t = U.uT.value; if (!h.on) return; dt = Math.min(dt, 0.05);
    // the way
    let sp = 0; if (h.goal && !h.dead) { v.subVectors(h.goal, h.pos).y = 0; const d = v.length(); if (d < 0.5 + h.speed * 0.06) { h.goal = null; h.onArrive?.(); } else { const dy = wrap(yawTo(h.pos, h.goal) - h.yaw), k = clamp(dy, -h.turn * dt, h.turn * dt); h.yaw = wrap(h.yaw + k); h.turnNow = damp(h.turnNow, k / dt, 6, dt); sp = h.want * smooth(1.9, 0.5, Math.abs(dy)); } } else h.turnNow = damp(h.turnNow, 0, 5, dt);
    h.speed = damp(h.speed, sp, sp > h.speed ? 1.8 : 3.2, dt); if (h.speed > 0.01) { h.pos.x += Math.sin(h.yaw) * h.speed * dt; h.pos.z -= Math.cos(h.yaw) * h.speed * dt; if (h.solid) world.move(h.pos, 0, 0, 0.5, 1.6); } const gy = world.floor(h.pos.x, h.pos.z, h.pos.y + 0.6).y; h.pos.y = damp(h.pos.y, gy, 9, dt);
    // the stride
    const s = h.speed / h.scale, a = clamp((s - 1.6) / 1.2), b = clamp((s - 3.6) / 1.8), G = (f) => lerp(lerp(f(GAIT.walk), f(GAIT.trot), a), f(GAIT.gallop), b), len = G((x) => x.len), run = clamp(s / 0.7); h.phase += (s / len) * dt; const jk = h.jerk * 0.7, ph = lerp(h.phase, Math.floor(h.phase * 11) / 11, jk);
    const amp = G((x) => x.amp) * run, bob = G((x) => x.bob) * run, pit = G((x) => x.pitch) * run, c = ph * TAU; for (const k in P) T[k] = 0;
    for (const [A, Bn, C, E, sd, i] of legs) {
      const p0 = b > 0.5 ? GAIT.gallop.ph[i] : a > 0.5 ? GAIT.trot.ph[i] : GAIT.walk.ph[i], f = c - p0 * TAU, sn = Math.sin(f), co = Math.cos(f), up = Math.max(0, co) ** 1.15, dn = Math.max(0, -co);
      if (i < 2) { T[A + sd] = (15 * sn + 2) * amp; T[Bn + sd] = (27 * sn + 9 * up) * amp; T[C + sd] = -(74 * up + 2) * amp; T[E + sd] = (-34 * up + 24 * dn) * amp; } else { T[A + sd] = (24 * sn - 2) * amp; T[Bn + sd] = (-40 * up + 12 * dn * -sn) * amp; T[C + sd] = (58 * up - 6 * dn) * amp; T[E + sd] = (-34 * up + 20 * dn) * amp; }
      const st = Math.floor(ph - p0); if (st !== foot[i]) { foot[i] = st; if (run > 0.4 && !h.dead) h.onStep?.(i, s); }
    }
    T.body = pit * Math.sin(c + 0.9); T.hip = -b * 12 * Math.sin(c + 0.2) * run; T.chest = b * 6 * Math.sin(c + 0.4) * run; T.neck1 = -(pit * 0.7 + 3 * a) * Math.sin(c + 1.3) - 16 * b * run; T.neck2 = -8 * b * run - pit * 0.4 * Math.sin(c + 1.0); T.head = 14 * b * run + pit * 0.6 * Math.sin(c + 0.8); T.tail1 = 26 * b * run + 8 * Math.sin(c * 0.5) * run; T.tail2 = 22 * b * run + 9 * Math.sin(c * 0.5 - 0.7) * run; T.tail3 = 12 * b * run;
    // a toy, a rearing horse, a heap of wood
    const jump = h.pose === 'jump' ? 1 : 0; h.poseK = damp(h.poseK, jump, 3.2, dt); h.rearK = damp(h.rearK, h.pose === 'rear' && !h.dead ? 1 : 0, 3.4, dt); h.fallK += clamp(h.fallTo - h.fallK, -dt * 0.7, dt * 1.5); const rk = h.rearK, fl = h.fallK * h.fallK * (3 - 2 * h.fallK);
    if (rk > 0.001) { const k = Math.sin(t * 7.5), k2 = Math.sin(t * 7.5 + 1.9), m = { body: 40, chest: 4, hip: -6, neck1: -6, neck2: -14, head: -16, fSL: 26 + 10 * k, fAL: 44 + 26 * k, fBL: -84 + 34 * k2, fCL: -34, fSR: 18 - 10 * k, fAR: 30 - 26 * k, fBR: -78 - 30 * k2, fCR: -34, hTL: 6, hTR: -4, hAL: -16, hAR: -12, hBL: -22, hBR: -26, hCL: 22, hCR: 22, tail1: -20, tail2: -10 }; for (const n in m) T[n] = lerp(T[n], m[n], rk); }
    if (h.poseK > 0.001) for (const n in T) T[n] = lerp(T[n], JUMP[n] ?? 0, h.poseK);
    if (fl > 0.001) { const m = { body: -4, chest: -6, hip: 8, neck1: -38, neck2: -16, head: 24, fSL: -10, fAL: 30, fBL: -70, fCL: -30, fSR: 20, fAR: 38, fBR: -34, fCR: -20, hTL: 26, hAL: -44, hBL: 40, hCL: -20, hTR: -16, hAR: -10, hBR: 20, hCR: -24, tail1: -34, tail2: -20, tail3: -20 }; for (const n in m) T[n] = lerp(T[n], m[n], fl); }
    // it looks at you, all four at the same moment
    h.lookK = damp(h.lookK, h.dead ? 0 : h.lookTo, 3, dt); h.jaw = damp(h.jaw, h.dead ? 0.7 : h.jawTo, 9, dt); const tg = h.look ?? eye; let ya = 0, pi = 0; if (tg && h.lookK > 0.002) { const c_ = Math.cos(h.yaw), s_ = Math.sin(h.yaw), x = tg.x - h.pos.x, z = tg.z - h.pos.z, lx = c_ * x + s_ * z, lz = -s_ * x + c_ * z; ya = clamp(Math.atan2(lx, -lz), -1.5, 1.5); pi = clamp(Math.atan2(tg.y - h.pos.y - 1.6 * h.scale, Math.hypot(lx, lz)), -0.5, 0.4); } h.ny = damp(h.ny, ya * h.lookK, 5, dt); h.np = damp(h.np, pi * h.lookK, 5, dt);
    const tw = h.volt * 7; for (const n in P) { P[n] = damp(P[n], T[n], run > 0.3 && fl < 0.01 ? 26 : 9, dt); let x = P[n] + tw * noise(t * 31 + n.length * 7 + n.charCodeAt(1)), y = 0, z = 0; if (n === 'neck1') { y = -h.ny * 0.36 / D; x += h.np * 20; z = h.turnNow * 3; } else if (n === 'neck2') { y = -h.ny * 0.34 / D; x += h.np * 18; } else if (n === 'head') { y = -h.ny * 0.30 / D; x += h.np * 18; } else if (n === 'jaw') x = -22 * h.jaw + tw * noise(t * 40); else if (n === 'body') z = h.turnNow * -5 * run; else if (n === 'tail1' || n === 'tail2') y = 8 * Math.sin(t * 1.7 + n.length + paint); if (n !== 'root') B[n].quaternion.setFromEuler(eu.set(x * D, y * D, z * D, 'YXZ')); }
    const lift = bob * Math.abs(Math.sin(c + 0.5)) - bob * 0.5 + rk * 0.27 + h.poseK * 0.02 + h.lift; B.body.position.set(0, lerp(R.body.y + lift, 0.30, fl), rk * 0.42); if (fl > 0.001) { q0.setFromAxisAngle(w.set(0, 0, 1), h.side * fl * 1.52); B.body.quaternion.premultiply(q0); }
    root.position.copy(h.pos); root.rotation.set(0, -h.yaw, 0); root.scale.setScalar(h.scale); h.volt = damp(h.volt, h.voltTo, h.voltTo > h.volt ? 16 : 2.2, dt); U.uVolt.value = h.volt; U.uWetC.value = h.wet; U.uLook.value = damp(U.uLook.value, h.dead ? 0 : h.eye, 6, dt);
  }
  return h;
}
