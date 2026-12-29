// Muskin's own arms: both hands, the axe, the hook. Everything is worked out in the space of the camera (x right, y up, z back, metres) and drawn at 42 %
// of its size close to the eye: the picture is the same, but the hands never go through a wall.
import * as THREE from 'three';
import { Rig } from '../core/rig.js';
import { PLY } from './guest.js';
import { clamp, damp, smooth, noise } from '../core/space.js';

const S = 0.42, V = (x, y, z) => new THREE.Vector3(x, y, z), n1 = (a) => V(...a).normalize();
const ease = (k) => k * k * (3 - 2 * k), EZ = { inOut: ease, in: (k) => k * k, out: (k) => 1 - (1 - k) * (1 - k), hit: (k) => k ** 2.6, lin: (k) => k };
/** a pose: axe {p, d handle, e edge}, w how much each hand holds it, o where on the handle; or free hands {p, f fingers, n palm, g grip} */
function P({ axe, R, L, wr = axe ? 1 : 0, wl = 0, ro = 0, lo = -0.14, turn = 0 } = {}) {
  const x = { ap: V(0.16, -0.75, -0.3), aq: new THREE.Quaternion(), wr, wl, ro, lo, turn, r: free(R, 1), l: free(L, -1) };
  if (axe) { x.ap.set(...axe.p); const d = n1(axe.d), e = n1(axe.e); e.addScaledVector(d, -e.dot(d)).normalize(); x.aq.setFromRotationMatrix(new THREE.Matrix4().makeBasis(e, d, V(0, 0, 0).crossVectors(e, d))); } return x;
}
const free = (o, s) => ({ p: V(...(o?.p ?? [0.21 * s, -0.66, -0.16])), f: n1(o?.f ?? [0, 0.1, -1]), n: n1(o?.n ?? [-s, -0.3, 0]), g: o?.g ?? 0.35, x: o?.x ?? 0 /* first finger out */ });
function mix(a, b, k, o) {
  o.ap.lerpVectors(a.ap, b.ap, k); o.aq.slerpQuaternions(a.aq, b.aq, k); for (const c of ['wr', 'wl', 'ro', 'lo', 'turn']) o[c] = a[c] + (b[c] - a[c]) * k;
  for (const c of ['r', 'l']) { o[c].p.lerpVectors(a[c].p, b[c].p, k); o[c].f.lerpVectors(a[c].f, b[c].f, k).normalize(); o[c].n.lerpVectors(a[c].n, b[c].n, k).normalize(); o[c].g = a[c].g + (b[c].g - a[c].g) * k; o[c].x = a[c].x + (b[c].x - a[c].x) * k; } return o;
}
const AX = {
  idle: P({ axe: { p: [0.205, -0.270, -0.43], d: [-0.02, 0.62, -0.78], e: [-0.25, -0.45, -0.85] }, wl: 1, ro: 0.05, lo: -0.13 }), low: P({ axe: { p: [0.25, -0.40, -0.34], d: [-0.30, 0.35, -0.85], e: [-0.2, -0.9, -0.3] }, wl: 1, ro: 0.05, lo: -0.13 }),
  a0: P({ axe: { p: [0.34, -0.10, -0.34], d: [0.62, 0.74, 0.22], e: [-0.6, 0.55, -0.6] }, wl: 1, ro: 0.06, lo: -0.12 }), a1: P({ axe: { p: [0.07, -0.20, -0.58], d: [0.02, 0.22, -1], e: [-0.9, -0.42, -0.1] }, wl: 1, ro: 0.0, lo: -0.13 }), a2: P({ axe: { p: [-0.23, -0.36, -0.44], d: [-0.92, -0.28, -0.35], e: [0.1, -0.7, 0.6] }, wl: 1, ro: 0.0, lo: -0.13 }),
  b0: P({ axe: { p: [-0.20, -0.16, -0.40], d: [-0.80, 0.55, 0.05], e: [0.35, 0.4, -0.8] }, wl: 1, ro: 0.02, lo: -0.12 }), b1: P({ axe: { p: [0.05, -0.20, -0.58], d: [0.0, 0.18, -1], e: [0.95, -0.3, -0.1] }, wl: 1, ro: 0.0, lo: -0.13 }), b2: P({ axe: { p: [0.33, -0.34, -0.42], d: [0.9, -0.25, -0.35], e: [0.1, -0.7, 0.6] }, wl: 1, ro: 0.0, lo: -0.13 }),
  h0: P({ axe: { p: [0.10, 0.09, -0.30], d: [0.10, 0.62, 0.78], e: [0, 0.75, -0.62] }, wl: 1, ro: 0.02, lo: -0.14 }), h1: P({ axe: { p: [0.02, -0.16, -0.60], d: [-0.02, 0.10, -1], e: [0, -1, -0.1] }, wl: 1, ro: 0.0, lo: -0.13 }), h2: P({ axe: { p: [0.0, -0.44, -0.46], d: [-0.06, -0.55, -0.84], e: [0, -0.84, 0.5] }, wl: 1, ro: 0.0, lo: -0.13 }),
  block: P({ axe: { p: [0.25, -0.13, -0.46], d: [-1, 0.20, -0.06], e: [0, 0.5, -0.86] }, wl: 1, ro: 0.02, lo: 0.40 }), parry: P({ axe: { p: [0.27, -0.02, -0.60], d: [-1, 0.42, -0.10], e: [0, 0.4, -0.9] }, wl: 1, ro: 0.02, lo: 0.40 }), shove: P({ axe: { p: [0.24, -0.14, -0.70], d: [-1, 0.10, -0.03], e: [0, 0.7, -0.7] }, wl: 1, ro: 0.02, lo: 0.40 }),
  hurt: P({ axe: { p: [0.27, -0.42, -0.36], d: [0.45, 0.55, -0.60], e: [-0.4, -0.5, -0.7] }, wl: 1, ro: 0.05, lo: -0.13 }), rip: P({ axe: { p: [0.02, -0.12, -0.44], d: [0.05, 0.95, -0.25], e: [0, -0.25, -1] }, wl: 1, ro: 0.0, lo: -0.14 }),
};
const FI = {
  idle: P({ R: { p: [0.17, -0.22, -0.34], f: [-0.25, 0.75, -0.6], n: [-0.7, -0.2, 0.6], g: 0.9 }, L: { p: [-0.15, -0.19, -0.42], f: [0.25, 0.75, -0.6], n: [0.7, -0.2, 0.6], g: 0.9 } }),
  r0: P({ R: { p: [0.25, -0.24, -0.20], f: [-0.1, 0.35, -0.9], n: [-0.9, -0.3, 0.1], g: 1 }, L: { p: [-0.13, -0.17, -0.42], f: [0.25, 0.75, -0.6], n: [0.7, -0.2, 0.6], g: 1 } }), r1: P({ R: { p: [0.02, -0.09, -0.68], f: [-0.08, 0.05, -1], n: [0, -1, 0], g: 1 }, L: { p: [-0.19, -0.24, -0.30], f: [0.25, 0.75, -0.6], n: [0.7, -0.2, 0.6], g: 1 } }),
  l0: P({ L: { p: [-0.24, -0.22, -0.24], f: [0.1, 0.35, -0.9], n: [0.9, -0.3, 0.1], g: 1 }, R: { p: [0.15, -0.20, -0.40], f: [-0.25, 0.75, -0.6], n: [-0.7, -0.2, 0.6], g: 1 } }), l1: P({ L: { p: [-0.02, -0.10, -0.68], f: [0.08, 0.05, -1], n: [0, -1, 0], g: 1 }, R: { p: [0.20, -0.25, -0.30], f: [-0.25, 0.75, -0.6], n: [-0.7, -0.2, 0.6], g: 1 } }),
  h0: P({ R: { p: [0.33, -0.10, -0.12], f: [-0.1, 0.6, -0.7], n: [-0.9, -0.3, 0.1], g: 1 }, L: { p: [-0.10, -0.15, -0.46], f: [0.25, 0.75, -0.6], n: [0.7, -0.2, 0.6], g: 0.7 } }), h1: P({ R: { p: [-0.05, -0.06, -0.72], f: [-0.45, 0.0, -0.9], n: [0.2, -1, 0], g: 1 }, L: { p: [-0.24, -0.28, -0.26], f: [0.25, 0.75, -0.6], n: [0.7, -0.2, 0.6], g: 1 } }),
  block: P({ R: { p: [0.10, -0.07, -0.30], f: [-0.30, 0.95, -0.1], n: [0, 0.1, 1], g: 0.9 }, L: { p: [-0.10, -0.06, -0.34], f: [0.30, 0.95, -0.1], n: [0, 0.1, 1], g: 0.9 } }), parry: P({ R: { p: [0.16, -0.12, -0.36], f: [-0.2, 0.9, -0.3], n: [-0.6, 0, 0.8], g: 0.9 }, L: { p: [-0.02, -0.02, -0.56], f: [0.5, 0.85, -0.2], n: [0, 0, -1], g: 0.15 } }),
  shove: P({ R: { p: [0.12, -0.12, -0.66], f: [-0.05, 0.95, -0.3], n: [0, 0.2, -1], g: 0.05 }, L: { p: [-0.12, -0.12, -0.66], f: [0.05, 0.95, -0.3], n: [0, 0.2, -1], g: 0.05 } }), hurt: P({ R: { p: [0.24, -0.34, -0.26], f: [-0.3, 0.6, -0.6], n: [-0.7, -0.2, 0.6], g: 0.5 }, L: { p: [-0.21, -0.33, -0.30], f: [0.3, 0.6, -0.6], n: [0.7, -0.2, 0.6], g: 0.5 } }),
};
const PALM = { p: [-0.055, -0.115, -0.40], f: [0.12, 0.98, -0.16], n: [0.10, 0.10, 1], g: 0.10 };
AX.palm = P({ axe: { p: [0.25, -0.40, -0.34], d: [0.10, 0.45, -0.85], e: [-0.2, -0.9, -0.3] }, wl: 0, ro: 0.05, lo: -0.13, L: PALM }); FI.palm = P({ R: { p: [0.21, -0.40, -0.26], f: [-0.3, 0.6, -0.6], n: [-0.7, -0.2, 0.6], g: 0.6 }, L: PALM });
const NO = { idle: P(), hurt: P(), block: FI.block, shove: FI.shove, mouth: P({ R: { p: [0.015, -0.135, -0.135], f: [-0.96, 0.22, -0.05], n: [0, 0.18, 1], g: 0.12 } }), caught: P({ L: { p: [-0.05, -0.20, -0.50], f: [0.1, 0.45, -0.85], n: [0.4, -0.8, 0.2], g: 0.35 } }), palm: P({ L: PALM }),
  jar: P({ R: { p: [0.116, -0.255, -0.46], f: [-0.22, 0.30, -0.93], n: [-0.97, -0.08, 0.20], g: 0.34 }, L: { p: [-0.116, -0.255, -0.46], f: [0.22, 0.30, -0.93], n: [0.97, -0.08, 0.20], g: 0.34 } }), jarUp: P({ R: { p: [0.116, -0.060, -0.42], f: [-0.20, 0.42, -0.88], n: [-0.97, -0.08, 0.20], g: 0.34 }, L: { p: [-0.116, -0.060, -0.42], f: [0.20, 0.42, -0.88], n: [0.97, -0.08, 0.20], g: 0.34 } }),
  take: P({ R: { p: [0.05, -0.14, -0.56], f: [-0.12, 0.35, -0.92], n: [-0.55, -0.75, 0.1], g: 0.25 } }), reach: P({ R: { p: [0.115, -0.120, -0.47], f: [-0.80, 0.30, -0.52], n: [-0.15, -0.90, -0.40], g: 0.48, x: 1 } }), pinch: P({ R: { p: [0.085, -0.135, -0.36], f: [-0.62, 0.62, -0.48], n: [-0.62, -0.62, -0.48], g: 0.50 } }), look: P({ R: { p: [0.03, -0.115, -0.36], f: [-0.15, 0.95, -0.22], n: [0.25, 0.1, 1], g: 0.18 } }),
  push: P({ R: { p: [0.10, -0.08, -0.60], f: [-0.05, 0.95, -0.3], n: [0, 0.15, -1], g: 0.03 } }) };
const RAISE = { p: [-0.150, -0.035, -0.50], f: [0.06, 0.98, -0.16], n: [0.02, 0.14, -1], g: 0.05 }; // the left palm, up, against glass
AX.raise = P({ axe: { p: [0.26, -0.40, -0.34], d: [0.02, 0.42, -0.88], e: [-0.2, -0.9, -0.3] }, wl: 0, ro: 0.05, lo: -0.13, L: RAISE }); FI.raise = P({ R: { p: [0.22, -0.42, -0.26], f: [-0.3, 0.6, -0.6], n: [-0.7, -0.2, 0.6], g: 0.6 }, L: RAISE }); NO.raise = P({ L: RAISE });
const WRIST = { p: [-0.045, 0.012, -0.36], f: [0.34, 0.92, -0.18], n: [0.18, 0.04, 1], g: 0.26 }; // the left wrist, turned to the light: what is tied round it?
AX.wrist = P({ axe: { p: [0.26, -0.42, -0.34], d: [0.06, 0.42, -0.88], e: [-0.2, -0.9, -0.3] }, wl: 0, ro: 0.05, lo: -0.13, L: WRIST }); FI.wrist = P({ R: { p: [0.22, -0.42, -0.26], f: [-0.3, 0.6, -0.6], n: [-0.7, -0.2, 0.6], g: 0.6 }, L: WRIST }); NO.wrist = P({ L: WRIST });
FI.down = P({ R: { p: [0.23, -0.50, -0.20], f: [-0.1, -0.2, -1], n: [-0.9, -0.3, 0], g: 0.35 }, L: { p: [-0.22, -0.50, -0.20], f: [0.1, -0.2, -1], n: [0.9, -0.3, 0], g: 0.35 } }); // he lets them hang
const SET = { none: NO, fist: FI, axe: AX, hook: FI };
/** for him who does what these hands do (src/fx/glassman.js) */
export { FI as FIST, P as newPose, mix as mixPose, EZ as EASES };

const FG = { index: 0, mid: 0, ring: 0, pinky: 0, thumb: 0 }, fing = (c) => { FG.index = c.g + (0.04 - c.g) * c.x; FG.mid = c.g * (1 - 0.25 * c.x); FG.ring = c.g; FG.pinky = c.g * (1 + 0.12 * c.x); FG.thumb = c.g * (1 - 0.45 * c.x); return FG; };
export async function createHands(ctx) {
  const { mats, assets, camera } = ctx; let arms, weap; try { [arms, weap] = await Promise.all([assets.glb('arms'), assets.glb('weapons')]); } catch (e) { console.warn('hands', e); return undefined; }
  const object = new THREE.Group(), sway = new THREE.Group(), lampAt = new THREE.Object3D(); object.name = 'hands'; object.scale.setScalar(S); object.add(sway); lampAt.position.set(0, -0.1, -0.4); camera.add(object, lampAt);
  const set = mats.lightSet(lampAt, { h: 0, wrap: 0.1 }), jobs = [], mat = (n, o) => { const m = mats.actor(n, set, { key: 'hand_' + n, ...o }); if (n === 'muskin_hand') m.color.setRGB(0.74, 0.80, 0.92); if (n === 'iron') m.color.setRGB(2.6, 2.6, 2.7); if (n === 'steel') m.color.setRGB(1.5, 1.5, 1.55); if (n === 'wood_raw') m.color.setRGB(1.5, 1.45, 1.4); jobs.push(m.userData.ready); return m; };
  // the goal is written on his left palm: ink laid on the skin from the front of the palm
  const inkC = document.createElement('canvas'); inkC.width = inkC.height = 512; const inkT = new THREE.CanvasTexture(inkC), ink = { uPalm: { value: new THREE.Matrix4() }, tInk: { value: inkT }, uInk: { value: 0 }, uMark: { value: 0 }, uMkB: { value: -9 } }; inkT.anisotropy = 4; let inked = '', up = 0;
  const INK = { uniforms: ink, vpars: '#ifdef USE_SKINNING\nuniform float uMkB; varying float vMk; varying vec3 vMp;\n#endif', vbegin: '#ifdef USE_SKINNING\nvMk = dot( vec4( lessThan( abs( skinIndex - vec4( uMkB ) ), vec4( 0.5 ) ) ), skinWeight ); vMp = position;\n#endif', fpars: 'uniform mat4 uPalm; uniform sampler2D tInk; uniform float uInk, uMark; varying float vMk; varying vec3 vMp;', fcolor: 'if ( uMark > 0.0 ) { float mk = smoothstep( 0.45, 0.85, vMk ); vec3 mp = vMp * 1000.0; float mn = 0.5 + 0.25 * sin( mp.x * 0.9 + sin( mp.y * 0.7 ) * 1.6 ) + 0.25 * sin( mp.z * 1.1 + mp.y * 0.4 ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.075, 0.020, 0.060 ), mk * uMark * ( 0.50 + 0.38 * mn ) ); } if ( uInk > 0.0 ) { vec3 q = ( uPalm * vec4( vWp, 1.0 ) ).xyz; vec2 iu = vec2( - q.y / 0.082, ( q.x + 0.013 ) / 0.088 ) + 0.5; if ( q.z > - 0.05 && q.z < 0.06 && min( iu.x, iu.y ) > 0.0 && max( iu.x, iu.y ) < 1.0 ) { float ia = smoothstep( 0.02, 0.42, texture2D( tInk, iu, - 0.8 ).a ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.008, 0.010, 0.035 ), ia * 0.92 * uInk ); } }' };
  const bones = new THREE.Group(); bones.add(arms.scene); const skins = []; arms.scene.traverse((o) => { if (o.isSkinnedMesh) skins.push(o); }); const rig = new Rig(arms.scene);
  for (const o of skins) { const n = o.material.name; o.material = mat(n, n === 'muskin_hand' ? { patch: INK } : undefined); if (n === 'jacket_wet') o.material.side = THREE.DoubleSide; o.frustumCulled = false; o.bindMode = 'detached'; o.bindMatrix.identity(); o.bindMatrixInverse.identity(); o.castShadow = false; o.receiveShadow = false; o.position.set(0, 0, 0); o.quaternion.identity(); o.scale.set(1, 1, 1); sway.add(o); }
  const things = {}; for (const n of ['axe', 'hook', 'cross']) { const g = weap.nodes.get(n); if (!g) continue; const h = new THREE.Group(); h.add(g); g.traverse((o) => { if (o.isMesh) { o.material = mat(o.material.name); o.frustumCulled = false; o.castShadow = o.receiveShadow = false; } }); h.visible = false; sway.add(h); things[n] = h; }
  await Promise.all(jobs); { const sk = skins.find((o) => o.material.userData.u?.uPalm || o.material.name === 'muskin_hand')?.skeleton, i = sk?.bones.findIndex((b) => b.name === 'indexR2') ?? -1; if (i >= 0) ink.uMkB.value = i; } rig.home({ spine1: { fwd: 0 } }); const eye = rig.world('eyeL', V(0, 0, 0)).add(rig.world('eyeR', V(0, 0, 0))).multiplyScalar(0.5); eye.y += 0.01; for (const o of skins) o.position.copy(eye).negate(); // skeleton space: eye is not the origin
  for (const o of skins) if (o.material.name === 'muskin_hand' || o.material.userData.u?.uPalm) o.onBeforeRender = () => { if (up <= 0) return; const q = rig.palm('L'); q.updateMatrix(); ink.uPalm.value.multiplyMatrices(q.parent.matrixWorld, q.matrix).premultiply(o.matrixWorld).invert(); };
  const cur = P(), base = P(), from = P(), out = P(), t1 = V(0, 0, 0), t2 = V(0, 0, 0), t3 = V(0, 0, 0), ax = new THREE.Vector3(), ay = new THREE.Vector3(); let kind = 'none', stance = 'idle', act = null, back = 1, lag = { x: 0, y: 0 }, kick = V(0, 0, 0), kv = V(0, 0, 0), ph = 0, fear = 0, t = 0; mix(NO.idle, NO.idle, 0, cur); mix(NO.idle, NO.idle, 0, base);
  // the red thread she tied round his left wrist (ctx.flags.thread): it stays with him from then on, and it breaks once for him
  const eyeM = new THREE.Matrix4().makeTranslation(-eye.x, -eye.y, -eye.z), tieL = new THREE.Matrix4().makeTranslation(-0.0665, -0.002, -0.0315).multiply(new THREE.Matrix4().makeRotationZ(-Math.PI / 2)).multiply(new THREE.Matrix4().makeScale(0.0350, 0.030, 0.0255)).multiply(new THREE.Matrix4().makeRotationY(-1.15)); let tie = null, asked = false;
  async function thread() { asked = true; const g = await assets.glb('loop4'), n = g.nodes.get('kalava')?.clone(true); if (!n) return; const m = mats.actor({ color: 0xa00808, roughness: 0.95, metalness: 0 }, set, { key: 'kalava', patch: { fcolor: PLY } }); n.updateMatrix(); tie = new THREE.Group(); tie.add(n); tie.matrixAutoUpdate = false; tie.frustumCulled = false; n.traverse((o) => { if (o.isMesh) { o.material = m; o.frustumCulled = false; o.castShadow = o.receiveShadow = false; } }); sway.add(tie); }
  const pose = (n) => (typeof n === 'string' ? SET[kind][n] ?? NO[n] ?? SET[kind].idle : n);
  const api = {
    object, rig, things, set, get kind() { return kind; }, get busy() { return !!act; }, get stance() { return stance; }, get cur() { return cur; }, fear: 0, /** fix(cur, camera) sets the hands to exact places, e.g. on a steering wheel */ fix: null, lampAt,
    /** 'none' | 'fist' | 'axe' | 'hook' */
    hold(k) { if (k === kind) return; kind = k; act = null; back = 0; mix(cur, cur, 0, from); for (const n in things) things[n].visible = n === k; if (k !== 'none') { from.ap.set(0.2, -0.8, -0.3); } },
    /** 'idle' | 'block' | 'mouth' | 'caught' | 'palm' … stays until the next call */
    stand(n = 'idle') { stance = n; },
    /** keys [[seconds, pose, ease], …], on = {time: fn} */
    play(keys, { on, done } = {}) { mix(cur, cur, 0, from); act = { keys, t: 0, on: on ? [...on] : [], done }; },
    swing(k, sec, hitAt, onHit) { // l1 l2 heavy (axe) or r l heavy (fist)
      const A = SET[kind], q = (n) => A[n], T = sec, h = hitAt; const K = kind === 'axe' ? (k === 'heavy' ? [[h * 0.72, q('h0'), 'inOut'], [h, q('h1'), 'hit'], [h + 0.11, q('h2'), 'out'], [T, q('idle'), 'inOut']] : k === 'l2' ? [[h * 0.52, q('b0'), 'out'], [h, q('b1'), 'hit'], [h + 0.10, q('b2'), 'out'], [T, q('idle'), 'inOut']] : [[h * 0.52, q('a0'), 'out'], [h, q('a1'), 'hit'], [h + 0.10, q('a2'), 'out'], [T, q('idle'), 'inOut']]) : [[h * 0.5, q(k === 'heavy' ? 'h0' : k === 'l2' ? 'l0' : 'r0'), 'out'], [h, q(k === 'heavy' ? 'h1' : k === 'l2' ? 'l1' : 'r1'), 'hit'], [T, q('idle'), 'inOut']];
      api.play(K, { on: [[h, onHit]] });
    },
    jolt(x = 0, y = 0, z = 0) { kv.x += x * 6; kv.y += y * 6; kv.z += z * 6; }, stopAct() { act = null; back = 0; mix(cur, cur, 0, from); },
    /** a joint of his hands, in the space of `sway` (camera metres) */
    joint(name, o) { return rig.world(name, o).sub(eye); }, sway, get mark() { return ink.uMark.value; }, set mark(v) { ink.uMark.value = v; },
    /** world place of a hand or the axe head */
    where(n, o) { o.copy(n === 'axe' ? t1.set(0.05, 0.5, 0).applyQuaternion(cur.aq).add(cur.ap) : cur[n].p); return sway.localToWorld(o); },
    update(dt) { if (ctx.flags?.mark && ink.uMark.value < 1) ink.uMark.value = Math.min(1, ink.uMark.value + dt * 0.5); else if (!ctx.flags?.mark && ink.uMark.value) ink.uMark.value = 0;
      t += dt; const I = ctx.input, p = ctx.player, goal = ctx.ui?.goalText ?? '', want = !!goal && stance === 'idle' && !act && !!I?.down?.('goal'); up = damp(up, want ? 1 : 0, 10, dt); if (up < 0.004) up = 0; ink.uInk.value = goal ? 1 : 0;
      if (want && inked !== goal) { inked = goal; ctx.ui.goalTexture(inkC, { shake: clamp(fear) * 0.6 }); inkT.needsUpdate = true; } ctx.ui?.showGoal?.(up);
      mix(base, pose(want ? 'palm' : stance), 1 - Math.exp(-dt * (stance === 'block' ? 22 : 9)), base);
      if (act) { act.t += dt; const K = act.keys; let i = 0; while (i < K.length - 1 && act.t >= K[i][0]) i++; const a = i ? K[i - 1] : [0, from], b = K[i], k = clamp((act.t - a[0]) / Math.max(b[0] - a[0], 1e-3)); mix(pose(a[1]), pose(b[1]), EZ[b[2] ?? 'inOut'](k), cur); while (act?.on.length && act.t >= act.on[0][0]) act.on.shift()[1]?.(); if (act && act.t >= K[K.length - 1][0]) { const d = act.done; act = null; back = 0; mix(cur, cur, 0, from); d?.(); } }
      else { back = Math.min(1, back + dt / 0.24); mix(from, base, ease(back), out); mix(out, out, 0, cur); }
      if (api.fix) { camera.updateMatrixWorld(); api.fix(cur, camera); }
      const shown = object.visible && (kind !== 'none' || act || back < 1 || cur.r.p.y > -0.6 || cur.l.p.y > -0.6 || stance !== 'idle' || up > 0); sway.visible = set.on = shown; if (!shown) return;
      // life: the arms are late behind the head, swing with the steps, breathe, tremble
      if (I) { lag.x = damp(lag.x, clamp((I.look?.x ?? 0) / Math.max(dt, 1e-3) * 0.013, -0.075, 0.075), 9, dt); lag.y = damp(lag.y, clamp((I.look?.y ?? 0) / Math.max(dt, 1e-3) * 0.011, -0.05, 0.05), 9, dt); } ph += dt * p.moving * 4.36; const mv = clamp(p.moving / 1.7, 0, 1.8), br = Math.sin(t * 1.55); fear = damp(fear, api.fear, 2, dt);
      kv.addScaledVector(kick, -190 * dt).multiplyScalar(Math.exp(-15 * dt)); kick.addScaledVector(kv, dt); const tr = fear * 0.0035; sway.position.set(-lag.x + Math.cos(ph) * 0.012 * mv + kick.x + noise(t * 13) * tr, -lag.y * 0.6 - Math.abs(Math.sin(ph)) * 0.015 * mv + br * 0.004 + kick.y + noise(t * 15 + 7) * tr, kick.z); sway.rotation.set(lag.y * 0.7 + kick.y * 1.2, lag.x * 0.8 - kick.x, lag.x * 0.5 + noise(t * 11 + 3) * tr * 3);
      if (api.fix) { sway.position.set(noise(t * 13) * tr, noise(t * 15 + 7) * tr, 0); sway.rotation.set(0, 0, 0); }
      // hands
      rig.tick(dt); ay.set(0, 1, 0).applyQuaternion(cur.aq); ax.set(1, 0, 0).applyQuaternion(cur.aq); for (const n in things) if (things[n].visible) { things[n].position.copy(cur.ap); things[n].quaternion.copy(cur.aq); }
      for (const [side, c, w, o, s] of [['R', cur.r, cur.wr, cur.ro, 1], ['L', cur.l, cur.wl, cur.lo, -1]]) { const f = t1.copy(c.f), n = t2.copy(c.n), q = t3.copy(c.p); if (w > 0) { const e = V(0, 0, 0).copy(ax), pn = V(0, 0, 0).crossVectors(ay, e).multiplyScalar(s); f.lerp(e, w).normalize(); n.lerp(pn, w).normalize(); q.lerp(V(0, 0, 0).copy(cur.ap).addScaledVector(ay, o).addScaledVector(pn, -0.013), w); } q.add(eye); rig.hand(side, { p: q, f, n, on: 'palm' }); rig.grip('hand' + side, w > 0 ? c.g + (0.86 - c.g) * w : c.x > 0.01 ? fing(c) : c.g); }
      rig.commit(); const tied = !!ctx.flags?.thread; if (tied && !asked) thread(); if (tie && (tie.visible = tied)) { const o = rig.palm('L'); o.updateWorldMatrix(true, false); tie.matrix.multiplyMatrices(eyeM, o.matrixWorld).multiply(tieL); tie.matrixWorldNeedsUpdate = true; }
    },
    dispose() { camera.remove(object, lampAt); set.dispose?.(); },
  };
  return api;
}
