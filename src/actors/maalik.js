// The Owner as big as his house: windows for eyes, the front door for jaws, storeys for ribs, stairs for a spine, doors for hands. No clips: he leans, looks, grips the walls of the room like the sides of a box, and his hands go where they are sent.
//   const mk = await createMaalik(ctx);  mk.place(point, yaw).show();  each frame: mk.update(dt, player)
//   mk.slam('L', point, { hit })  mk.clap(point, { hit })  mk.sweep('R', a, b)  mk.plant('L', point, normal, fingers)  mk.rest()  mk.roar(2)  mk.jawTo  mk.leanTo  mk.coatTo  mk.tongue(k, point)  mk.blaze()  mk.dark()
import * as THREE from 'three';
import { NOISE } from './walker.js';
import { createBigEye } from './bigeye.js';
import { clamp, damp, lerp, noise, rand, smooth, yawTo } from '../core/space.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion(), v = V(), w = V(), a1 = V(), a2 = V(), a3 = V(), n0 = V(), mA = new THREE.Matrix4(), mB = new THREE.Matrix4(), qa = Q(), qb = Q(), qc = Q(), eu = new THREE.Euler(), X = V(1, 0, 0), UP = V(0, 1, 0), BOLT = V(0.72, 0.82, 1), NL = 48;
const COMMON = `uniform float uT, uWet, uShow, uBolt; uniform vec3 uSky, uFloor, uKey, uKeyD, uBoltD, uPC[ 2 ]; uniform vec4 uPL[ 2 ]; varying vec4 vC; varying vec3 vR, vN0; varying float vLit; ${NOISE}`;
const VP = `attribute vec4 color; uniform vec4 uQ; uniform float uLit[ ${NL} ], uT, uGust; varying vec4 vC; varying vec3 vR, vN0; varying float vLit;`;
const VB = `vC = color; vR = position * uQ.w + uQ.xyz; vN0 = normal; { int i_ = int( color.r * 255.0 + 0.5 ) - 1; vLit = i_ >= 0 ? uLit[ i_ ] : 0.0; }`;
/** light of the chandelier in his chest and of the lamp in his throat, in the pose he was built in */
const LAMPS = `for ( int i = 0; i < 2; i ++ ) { vec3 l_ = uPL[ i ].xyz - vR; float d_ = dot( l_, l_ ), n_ = max( dot( normalize( vN0 ), l_ / sqrt( d_ ) ), 0.0 ) * 0.85 + 0.15; totalEmissiveRadiance += diffuseColor.rgb * uPC[ i ] * uPL[ i ].w * n_ * mix( 0.2, 1.0, vC.a ) / ( 0.7 + d_ ); }`;
const OUT = `{ vec3 n_ = inverseTransformDirection( normal, viewMatrix ), e_ = inverseTransformDirection( normalize( vViewPosition ), viewMatrix ); float r_ = pow( 1.0 - max( dot( n_, e_ ), 0.0 ), 3.0 ), a_ = mix( 0.10, 1.0, vC.a ), o_ = smoothstep( 0.12, 0.62, vC.a ), g_ = mix( 10.0, 140.0, pow( 1.0 - roughnessFactor, 2.0 ) ), s_ = ( 1.0 - roughnessFactor ) * g_ * 0.022;
  outgoingLight -= reflectedLight.directSpecular * 0.55 + reflectedLight.indirectSpecular * 0.35;
  outgoingLight += diffuseColor.rgb * ( a_ * ( uSky * ( 0.55 + 0.45 * n_.y + 1.4 * r_ ) + uFloor * exp( - max( vWp.y, 0.0 ) * 0.10 ) * ( 0.55 - 0.45 * n_.y ) ) + o_ * ( uKey * max( dot( n_, uKeyD ), 0.0 ) + vec3( 0.72, 0.82, 1.0 ) * uBolt * ( max( dot( n_, uBoltD ), 0.0 ) + 0.12 + 0.6 * r_ ) ) )
    + o_ * s_ * ( uKey * pow( max( dot( n_, normalize( uKeyD + e_ ) ), 0.0 ), g_ ) + vec3( 0.72, 0.82, 1.0 ) * uBolt * pow( max( dot( n_, normalize( uBoltD + e_ ) ), 0.0 ), g_ ) );
  outgoingLight = ( outgoingLight - totalEmissiveRadiance ) * uShow + totalEmissiveRadiance; }`;
/** what a hundred years of rain have drawn on a wall, and the water that runs down it now */
const STONE = (dark, k = 1) => `{ float s_ = fN( vec3( vR.x * 2.6, vR.y * 0.55, vR.z * 2.6 ) ) * 0.55 + fN( vec3( vR.x * 8.0, vR.y * 1.6, vR.z * 8.0 ) ) * 0.45, b_ = fN( vR * 0.8 + 4.0 ) * 0.6 + fN( vR * 3.3 ) * 0.4, g_ = smoothstep( 0.24, 0.70, s_ * 0.35 + b_ * 0.65 ); diffuseColor.rgb *= mix( ${dark}, vec3( ${k.toFixed(2)} ), g_ ) * mix( 0.45, 1.0, vC.g ) * mix( 0.10, 1.0, vC.a ) * ( 1.0 - 0.42 * uWet ); }`;
const ROUGH = 'roughnessFactor = mix( roughnessFactor, 0.22, uWet * ( 0.30 + 0.55 * smoothstep( 0.42, 0.62, fN( vec3( vR.x * 7.0, vR.y * 0.9 + uT * 0.35, vR.z * 7.0 ) ) ) ) );';
const base = { vpars: VP, vbegin: VB, fpars: COMMON, frough: ROUGH, femissive: LAMPS, fout: OUT };
const P = {
  limestone: { ...base, fcolor: STONE('vec3( 0.34, 0.34, 0.33 )', 1.1) }, stonecut: { ...base, fcolor: STONE('vec3( 0.34, 0.335, 0.32 )', 1.05) }, stone_carved: { ...base, fcolor: STONE('vec3( 0.34, 0.33, 0.31 )', 1.1) }, brick: { ...base, fcolor: STONE('vec3( 0.35 )', 1.1) }, slate: { ...base, fcolor: STONE('vec3( 0.45 )', 1.25) },
  oak_dark: { ...base, fcolor: STONE('vec3( 0.55, 0.50, 0.45 )', 1.25) }, iron: { ...base, fcolor: STONE('vec3( 0.6 )', 1.3) }, brass: { ...base, fcolor: STONE('vec3( 0.30, 0.26, 0.20 )', 0.8) }, flock_red: { ...base, fcolor: STONE('vec3( 0.40 )', 1.0), frough: '' }, runner: { ...base, fcolor: STONE('vec3( 0.45 )', 1.0) },
  velvet_r: { ...base, vbegin: VB + '{ float k = color.b * uGust, a = uT * 1.6 + position.x * 9.0 + position.z * 7.0; transformed.x += k * 0.20 * ( sin( a ) + 0.5 * sin( a * 2.3 + uv.x * 6.0 ) ) / uQ.w; transformed.y += k * 0.22 / uQ.w; transformed.z += k * 0.26 * ( 0.5 + sin( a * 0.8 + 1.0 ) + 0.4 * sin( a * 2.7 + uv.x * 5.0 ) ) / uQ.w; }', fcolor: STONE('vec3( 0.35 )', 0.9) },
  // rooms, windows and lamps: one picture, every place knows which light it belongs to
  maalik: { ...base, fpars: COMMON + 'uniform float uLitK; vec3 gT;', fcolor: 'gT = diffuseColor.rgb; diffuseColor.rgb *= 0.12 * mix( 0.3, 1.0, vC.a );', frough: 'roughnessFactor = 0.35;', femissive: 'totalEmissiveRadiance += gT * ( 0.25 + gT * 0.75 ) * vLit * uLitK;' },
};

export async function createMaalik(ctx, { eyes = true } = {}) {
  const { assets, mats, scene } = ctx, file = ctx.q.phone ? 'maalik_lo' : 'maalik', G = await assets.glb(file), M = G.meta, root = new THREE.Group(), B = {}, R = {}, meshes = [], jobs = []; root.name = 'maalik'; root.visible = false; root.add(G.scene); scene.add(root);
  for (const [k, p] of Object.entries(M.joints)) R[k] = V(p[0], p[2], -p[1]);
  G.scene.traverse((o) => { if (R[o.name]) B[o.name] = o; if (o.isMesh) meshes.push(o); });
  const lit = new Float32Array(NL), want = new Float32Array(NL).fill(1), U = { uT: { value: 0 }, uWet: { value: 0.8 }, uShow: { value: 1 }, uGust: { value: 0.7 }, uBolt: { value: 0 }, uBoltD: { value: V(0.4, 0.7, 0.6).normalize() }, uSky: { value: new THREE.Vector3(0.042, 0.058, 0.092) }, uFloor: { value: new THREE.Vector3(0.26, 0.145, 0.072) }, uKey: { value: new THREE.Vector3(0.26, 0.33, 0.47) }, uKeyD: { value: V(-0.55, 0.62, 0.56).normalize() }, uPL: { value: [new THREE.Vector4(), new THREE.Vector4()] }, uPC: { value: [V(1, 0.58, 0.26), V(1, 0.26, 0.07)] }, uLit: { value: lit }, uLitK: { value: 0.30 }, uQ: { value: new THREE.Vector4(0, 0, 0, 1) } };
  const set = mats.lightSet(root, { h: 4, wrap: 0.1 }); set.u.uEnvK.value.setScalar(0.25);
  for (const m of meshes) { const n = m.material.name, old = m.material; m.name = n; m.material = mats.actor(n, set, { patch: { ...(P[n] ?? base), uniforms: U }, key: 'mk_' + n, side: n === 'velvet_r' || n === 'runner' ? THREE.DoubleSide : undefined }); jobs.push(m.material.userData.ready); old.dispose(); m.castShadow = false; m.receiveShadow = false; m.frustumCulled = false; }
  { const s = meshes[0].skeleton, i = s.bones.indexOf(B.chest), e = s.boneInverses[i].elements; U.uQ.value.set(e[12] + R.chest.x, e[13] + R.chest.y, e[14] + R.chest.z, e[0]); }
  await Promise.all(jobs);
  const L = M.lights, of = (kind) => L.map((l, i) => (l.kind === kind ? i : -1)).filter((i) => i >= 0), HEART = of('heart')[0], THROAT = of('throat')[0], ROOMS = of('room'), WINS = of('win'), off = L.map((l) => (l.b ? V(l.p[0], l.p[2], -l.p[1]).sub(R[l.b]) : V()));
  U.uPL.value[0].set(L[HEART].p[0], L[HEART].p[2], -L[HEART].p[1], 0); { const q = L[THROAT].p; U.uPL.value[1].set(q[0], q[2] - 0.1, -q[1] - 0.6, 0); }

  // ---- eyes: the same pair of lids that looks in at a window
  const eye = []; if (eyes) for (const [i, e] of M.eyes.entries()) { const E = await createBigEye(ctx, { w: M.eye.w * 0.98, win: { w: 3.2, h: 2.6 }, gap: 0.34, room: [1, 0.55, 0.25], parent: B.head, back: 0.50, file: 'bigeye_lo' }); E.root.position.set(e.p[0], e.p[2], -e.p[1]).sub(R.head); E.root.rotation.set(0, (-e.yaw * Math.PI) / 180, 0); E.seat(); E.U.uDim.value = 0.8; eye.push(E); }

  // ---- hands: where the palm is, which way it looks, which way the fingers point
  const LA = R.armL.y - R.foreL.y, LB = R.foreL.y - R.handL.y, PALM = V(0, -0.86, -0.10);
  const pose = (o = {}) => ({ p: o.p?.clone?.() ?? V(), n: (o.n?.clone() ?? V(0, -1, 0)).normalize(), f: (o.f?.clone() ?? V(0, 0, -1)).normalize(), curl: o.curl ?? 0.25, thumb: o.thumb ?? 0.3, spread: o.spread ?? 0.06, at: typeof o.p === 'function' ? o.p : null });
  const hand = (s) => ({ s, sg: s === 'L' ? -1 : 1, cur: pose(), from: pose(), to: null, t: 1, T: 1, arc: 0, ease: null, cb: null, q: [], world: false, speed: 0, last: V() }), H = { L: hand('L'), R: hand('R') };
  const mix = (o, a, b, k, arc) => { o.p.lerpVectors(a.p, b.p, k); o.p.y += arc * 4 * k * (1 - k); o.n.lerpVectors(a.n, b.n, k); if (o.n.lengthSq() < 0.05) o.n.set(0, 0, -1); o.n.normalize(); o.f.lerpVectors(a.f, b.f, k); if (o.f.lengthSq() < 0.05) o.f.set(0, 1, 0); o.f.normalize(); for (const c of ['curl', 'thumb', 'spread']) o[c] = lerp(a[c], b[c], k); };
  const EASE = { io: (k) => k * k * (3 - 2 * k), in: (k) => k * k * k, out: (k) => 1 - (1 - k) ** 3 };
  /** a list of [pose, seconds, ease, callback, arc]; places in the world */
  const play = (s, list) => { const h = H[s]; h.q = list; h.t = 1; h.to = null; h.cb = null; return mk; };
  const local = (p, out = V()) => root.localToWorld(out.copy(p)), dir = (d, out = V()) => out.copy(d).transformDirection(root.matrixWorld);

  const mk = {
    root, meta: M, B, R, U, H, meshes, set, eye, lit, want, on: false, pos: root.position, big: 4, /** Vector3 he looks at (null = the player) */ look: null, lookK: 1, jaw: 0, jawTo: 0, lean: 0, leanTo: 0.2, coat: 0, coatTo: 0, brow: 0, browTo: 0.3, ribs: 0, ribsTo: 0, tremble: 0, lids: 1, beat: 0, heart: 1, sway: 1, haunt: 1, wind: 0.7,
    place(p, yaw = 0) { root.position.copy(p); root.rotation.set(0, -yaw, 0); root.updateMatrixWorld(true); for (const s of 'LR') { const r = resting(s); H[s].cur = r; H[s].from = pose(r); H[s].q = []; H[s].t = 1; H[s].to = null; } for (const c of CH) c.fresh = true; return mk; },
    show(on = true) { mk.on = root.visible = set.on = on; for (const e of eye) { e.show(on); e.open(on ? mk.lids : 0, 0.3); } return mk; }, /** 0 shut .. 1 .. 1.25 torn open */ eyes(k, sec = 0.4) { mk.lids = k; for (const e of eye) e.open(k, sec); return mk; },
    /** both hands on the walls of the room again; at = { L, R } places for the palms in his own metres */
    walls: { L: V(-5.1, 3.2, -4.3), R: V(5.1, 3.2, -4.3) }, rest(s, sec = 1.2) { for (const k of s ? [s] : ['L', 'R']) play(k, [[() => resting(k), sec, 'io', null, 0.8]]); return mk; },
    plant(s, p, n = V(0, 1, 0), f = null, { sec = 0.8, curl = 0.1, spread = 0.10, ease = 'io', arc = 0.6, done } = {}) { play(s, [[pose({ p: v.copy(p).addScaledVector(n, 0.12).clone(), n: n.clone().negate(), f: f ?? dir(V(0, 0, -1)), curl, spread }), sec, ease, done, arc]]); return mk; },
    /** hand high over a place (it can move: a Vector3 that is read until it falls), then down */
    slam(s, at, { up = 4.2, lift = 0.9, hold = 0.45, fall = 0.15, stay = 1.0, hit, done } = {}) {
      const h = H[s], f = dir(V(-h.sg * 0.25, 0, -1)).normalize(), n = V(0, -1, 0), high = () => pose({ p: v.copy(at).setY(at.y + up).clone(), n: V(0, -1, 0), f: f.clone().setY(0.35), curl: -0.12, spread: 0.16, thumb: 0 }); let to = null;
      return play(s, [[high, lift, 'out', null, 0.6], [high, hold, 'io', () => { to = at.clone(); }], [() => pose({ p: v.copy(to ?? at).setY((to ?? at).y + 0.14).clone(), n, f, curl: 0.04, spread: 0.13, thumb: 0.05 }), fall, 'in', () => { mk.shock(1); hit?.(to ?? at, s); }], [() => pose({ p: v.copy(to ?? at).setY((to ?? at).y + 0.14).clone(), n, f, curl: 0.12, spread: 0.10 }), stay, 'io'], [() => resting(s), 1.1, 'io', done, 1.6]]);
    },
    /** two doors that shut like jaws, left and right of a place */
    clap(at, { wide = 2.6, lift = 1.0, hold = 0.5, fall = 0.16, stay = 0.7, height = 1.1, hit, done } = {}) {
      let to = null, k = 0; for (const s of 'LR') { const h = H[s], side = dir(V(h.sg, 0, 0)), f = dir(V(0, 0.18, -1)).normalize(), p = (d) => { const a = to ?? at; return pose({ p: v.copy(a).addScaledVector(side, d).setY(a.y + height).clone(), n: side.clone().negate(), f, curl: 0, spread: 0.10, thumb: -0.2 }); };
        play(s, [[() => p(wide), lift, 'io', null, 0.8], [() => p(wide + 0.3), hold, 'io', () => { to ??= at.clone(); }], [() => p(0.14), fall, 'in', () => { mk.shock(0.8); if (!k++) hit?.(to); }], [() => p(0.16), stay, 'io'], [() => resting(s), 1.2, 'io', s === 'L' ? done : null, 1.2]]); }
      return mk;
    },
    /** the edge of the hand goes over the floor from a to b */
    sweep(s, a, b, { sec = 0.9, lift = 0.8, height = 0.55, done, hit } = {}) { const d = v.subVectors(b, a).setY(0).normalize().clone(), f = dir(V(0, -0.12, -1)).normalize(), p = (q, c) => pose({ p: v.copy(q).setY(q.y + height).clone(), n: d.clone(), f, curl: c, spread: 0.02, thumb: 0.1 }); return play(s, [[p(a, 0.05), lift, 'io', null, 0.8], [p(b, 0.35), sec, 'io', hit], [() => resting(s), 1.1, 'io', done, 1.0]]); },
    /** fingers close round a place, held until rest() */
    grab(s, at, { sec = 0.5, up = V(0, 1, 0), hit } = {}) { const n = dir(V(-H[s].sg, 0, -0.2)).normalize(); return play(s, [[pose({ p: v.copy(at).addScaledVector(n, -0.5).clone(), n, f: dir(V(0, -0.15, -1)).normalize(), curl: 0.1, spread: 0.2 }), sec, 'out', null, 0.4], [pose({ p: v.copy(at).addScaledVector(n, -0.32).clone(), n, f: dir(V(0, -0.15, -1)).normalize(), curl: 1.15, thumb: 1.0, spread: 0.02 }), 0.22, 'in', hit]]); },
    play, pose, dir, local,
    /** a push that runs through all of him */
    shock(k = 1) { mk.tremble = Math.max(mk.tremble, k); for (const c of CH) { c.pv.x += (rand() - 0.5) * 3 * k; c.pv.z += (rand() - 0.5) * 3 * k; } return mk; },
    roar(sec = 1.6, k = 1) { rr = sec; rk = k; return mk; },
    /** the carpet: 0 behind the teeth .. 1 at a place in the world */
    tongue(k, at = null, sec = 0.5) { tg.to = k; tg.sec = sec; if (at) tg.at.copy(at); return mk; },
    light(i, k, now = false) { want[i] = k; if (now) lit[i] = k; return mk; }, lights(k, kind = null) { L.forEach((l, i) => { if (!kind || l.kind === kind) want[i] = k; }); return mk; }, dark() { want.fill(0); mk.heart = 0; return mk; }, /** every window at once, as at the end */ blaze(k = 6) { want.fill(k); mk.heart = k * 0.8; return mk; },
    rooms: ROOMS, windows: WINS, /** where light i is now, in the world */ where(i, out = V()) { const l = L[i]; return l.b ? out.copy(off[i]).applyMatrix4(B[l.b].matrixWorld) : out.setFromMatrixPosition(root.matrixWorld); },
    /** a window goes out and bursts */
    smash(i) { want[i] = 0; lit[i] = 0; mk.where(i, v); ctx.small?.burst?.('glass', v.clone(), dir(V(0, 0.1, -1)), 26, 3.2); mk.shock(0.35); return mk; },
    palm(s, out = V()) { return out.copy(PALM).applyMatrix4(B['hand' + s].matrixWorld); }, tip(s, k, out = V()) { return out.set(0, -M.tips[s], 0).applyMatrix4(B[`t${s}${k}`].matrixWorld); }, mouth(out = V()) { return out.set(0, -1.35, -2.2).applyMatrix4(B.head.matrixWorld); }, chimney(i, out = V()) { const c = M.chimneys[i]; return out.set(c[0], c[2], -c[1]).sub(R.head).applyMatrix4(B.head.matrixWorld); }, heartAt(out = V()) { return mk.where(HEART, out); }, busy(s) { return H[s].t < 1 || H[s].q.length > 0; },
    update, dispose() { for (const e of eye) e.dispose(); scene.remove(root); set.dispose(); for (const m of meshes) { m.geometry.dispose(); m.material.dispose(); } assets.cache.delete(`g:${file}`); },
  };
  function resting(s) { const h = H[s]; return pose({ p: local(mk.walls[s]), n: V(0, -1, 0), f: dir(V(-h.sg * 0.80, -0.05, -0.60)).normalize(), curl: 0.62, thumb: 0.35, spread: 0.08 }); }
  let rr = 0, rk = 0; const tg = { k: 0, to: 0, sec: 0.5, at: V() };

  // ---- two bones and a hinge as thick as a man
  const pole = V(), T = V(), A = V(), M0 = new THREE.Matrix4().makeBasis(V(0, -1, 0), X, V(0, 0, 1)), M0i = M0.clone().invert();
  const turn = (d, h, out) => { a3.crossVectors(d, h); return out.setFromRotationMatrix(mA.makeBasis(d, h, a3).multiply(M0i)); };
  function arm(h, dt, t) {
    if (h.t >= 1 && h.q.length) { const [p, sec, e, cb, arc] = h.q.shift(); h.from = { ...h.cur, p: h.cur.p.clone(), n: h.cur.n.clone(), f: h.cur.f.clone() }; h.to = p; h.T = Math.max(sec, 1e-3); h.t = 0; h.ease = EASE[e ?? 'io']; h.cb = cb; h.arc = arc ?? 0; }
    if (h.t < 1) { h.t = Math.min(1, h.t + dt / h.T); const to = typeof h.to === 'function' ? h.to() : h.to; mix(h.cur, h.from, to, h.ease(h.t), h.arc); if (h.t >= 1) { const c = h.cb; h.cb = null; c?.(); } }
    const c = h.cur, s = h.s, tr = mk.tremble; h.speed = damp(h.speed, v.subVectors(c.p, h.last).length() / Math.max(dt, 1e-3), 20, dt); h.last.copy(c.p);
    // orientation of the hand in the world
    a1.copy(c.f).negate(); a2.copy(c.n).negate(); a2.addScaledVector(a1, -a2.dot(a1)).normalize(); a3.crossVectors(a1, a2); qc.setFromRotationMatrix(mA.makeBasis(a3, a1, a2)); T.copy(PALM).applyQuaternion(qc); T.subVectors(c.p, T); T.x += tr * 0.05 * noise(t * 23 + h.sg); T.y += tr * 0.05 * noise(t * 29 + h.sg) + 0.02 * Math.sin(t * 0.8 + h.sg);
    // shoulder rises with the hand
    const cl = B['cla' + s]; mB.copy(root.matrixWorld).invert(); v.copy(T).applyMatrix4(mB); const up = clamp((v.y - R['arm' + s].y) / 5, -0.8, 0.9); h.sh = damp(h.sh ?? 0, up, 5, dt); cl.quaternion.setFromEuler(eu.set(0, h.sg * 0.10 * clamp((-v.z - 2) / 5, -0.5, 1), h.sg * (-0.16 + 0.34 * (h.sh + 0.35)))); cl.updateWorldMatrix(true, true);
    const ar = B['arm' + s], fo = B['fore' + s], ha = B['hand' + s]; A.setFromMatrixPosition(ar.matrixWorld); a1.subVectors(T, A); let d = a1.length(); a1.divideScalar(d || 1); d = clamp(d, 0.8, (LA + LB) * 0.998); const ca = clamp((LA * LA + d * d - LB * LB) / (2 * LA * d), -1, 1), sa = Math.sqrt(1 - ca * ca);
    dir(v.set(h.sg * 0.85, 0.35, 0.55), pole); a2.copy(pole).addScaledVector(a1, -pole.dot(a1)).normalize(); v.copy(a1).multiplyScalar(ca * LA).addScaledVector(a2, sa * LA); w.copy(a1).multiplyScalar(d).sub(v); n0.crossVectors(v, w); if (n0.lengthSq() < 1e-6) n0.copy(X); n0.normalize(); v.normalize(); w.normalize();
    cl.getWorldQuaternion(qa).invert(); turn(v, n0, qb); ar.quaternion.multiplyQuaternions(qa, qb); qa.copy(qb).invert(); turn(w, n0, qb); fo.quaternion.multiplyQuaternions(qa, qb); qa.copy(qb).invert(); ha.quaternion.multiplyQuaternions(qa, qc);
    for (let k = 0; k < 4; k++) { const i = 0.10 * Math.sin(t * (0.7 + k * 0.13) + k * 1.7 + h.sg) * (h.t < 1 ? 0.3 : 1), cu = c.curl + i * 0.35, sp = (k - 1.5) * c.spread * -h.sg * -1; B[`f${s}${k}`].quaternion.setFromEuler(eu.set(cu * 0.75, 0, sp)); B[`g${s}${k}`].quaternion.setFromAxisAngle(X, Math.max(cu, -0.05) * 1.05 + 0.04); B[`t${s}${k}`].quaternion.setFromAxisAngle(X, Math.max(cu, -0.05) * 0.8 + 0.04); }
    v.set(0.716, h.sg * 0.697, 0).normalize(); B[`f${s}4`].quaternion.setFromAxisAngle(v, c.thumb * 0.8).multiply(qa.setFromAxisAngle(w.set(0, 0, 1), -h.sg * c.thumb * 0.35)); B[`g${s}4`].quaternion.setFromAxisAngle(v, c.thumb * 0.9);
  }

  // ---- chains: two points each, in the world
  const CH = M.chains.map(([p, l], i) => ({ i, l: l * 0.5, a: V(), p: V(), q: V(), pv: V(), qv: V(), up: B[p], off: V().subVectors(R[`ch${i}`], R[p]), fresh: true }));
  const DOWN = V(0, -1, 0), swing = (p, vel, top, l, k, dt) => { vel.y -= 9.8 * dt; vel.x += mk.wind * 0.9 * noise(U.uT.value * 0.9 + l * 7) * dt; vel.multiplyScalar(Math.exp(-k * dt)); a1.copy(p); p.addScaledVector(vel, dt); v.subVectors(p, top).setLength(l); p.copy(top).add(v); vel.subVectors(p, a1).divideScalar(Math.max(dt, 1e-4)); if (vel.lengthSq() > 90) vel.setLength(9.5); };
  function dangle(dt) { root.getWorldQuaternion(qc); for (const c of CH) { c.a.copy(c.off).applyMatrix4(c.up.matrixWorld); if (c.fresh || c.p.distanceToSquared(c.a) > 9) { c.p.copy(c.a).y -= c.l; c.q.copy(c.p).y -= c.l; c.pv.set(0, 0, 0); c.qv.set(0, 0, 0); c.fresh = false; } swing(c.p, c.pv, c.a, c.l, 0.7, dt); swing(c.q, c.qv, c.p, c.l, 1.3, dt); c.up.getWorldQuaternion(qa).invert(); qb.setFromUnitVectors(DOWN, v.subVectors(c.p, c.a).normalize()).multiply(qc); B[`ch${c.i}`].quaternion.multiplyQuaternions(qa, qb); qa.copy(qb).invert(); qb.setFromUnitVectors(DOWN, v.subVectors(c.q, c.p).normalize()).multiply(qc); B[`cd${c.i}`].quaternion.multiplyQuaternions(qa, qb); } }

  // ---- the stair carpet as a tongue
  const TB = [0, 1, 2, 3, 4, 5].map((i) => B[`tg${i}`]), TR = [0, 1, 2, 3, 4, 5].map((i) => R[`tg${i}`]), TD = TR.map((p, i) => V().subVectors(TR[Math.min(i + 1, 5)], TR[Math.min(i, 4)]).normalize()), P0 = V(), P1 = V(), P2 = V(), pt = V(), dt0 = V();
  function lick(dt, t) {
    tg.k = clamp(tg.k + clamp(tg.to - tg.k, -dt / tg.sec, dt / tg.sec)); const k = smooth(0, 1, tg.k); TB.forEach((b, i) => { b.position.subVectors(TR[i], i ? TR[i - 1] : R.jaw); b.quaternion.setFromEuler(eu.set((i > 3 ? 0.07 : 0.015) * Math.sin(t * 1.3 - i * 0.7) * (1 + mk.jaw * 2), 0, i > 3 ? 0.05 * Math.sin(t * 0.9 + i) : 0)); }); B.jaw.updateWorldMatrix(true, true); if (k < 0.002) return;
    TB[0].getWorldPosition(P0); P2.copy(tg.at); mk.mouth(P1); P1.lerp(P2, 0.35).y += 1.2 + 0.5 * Math.sin(t * 5); B.jaw.getWorldQuaternion(qa);
    for (let i = 0; i < 6; i++) { const u = (i / 5) * lerp(0.4, 1, k), g = 1 - u; pt.set(0, 0, 0).addScaledVector(P0, g * g).addScaledVector(P1, 2 * g * u).addScaledVector(P2, u * u); dt0.set(0, 0, 0).addScaledVector(P0, -2 * g).addScaledVector(P1, 2 * (g - u)).addScaledVector(P2, 2 * u).normalize(); TB[i].getWorldPosition(v); pt.lerpVectors(v, pt, k); TB[i].getWorldQuaternion(qb); v.copy(TD[i]).applyQuaternion(root.getWorldQuaternion(qc)); qc.premultiply(new THREE.Quaternion().setFromUnitVectors(v, dt0)); qb.slerp(qc, k); const par = TB[i].parent; mB.copy(par.matrixWorld).invert(); TB[i].position.copy(pt).applyMatrix4(mB); par.getWorldQuaternion(qc).invert(); TB[i].quaternion.multiplyQuaternions(qc, qb); TB[i].updateMatrixWorld(true); }
  }

  let yaw = 0, pit = 0; const fl = Array.from({ length: NL }, () => ({ t: rand() * 6, k: 1 }));
  function update(dt, player) {
    U.uT.value += dt; if (!mk.on) return; dt = Math.min(dt, 0.05); const t = U.uT.value; root.updateMatrixWorld(true);
    mk.lean = damp(mk.lean, mk.leanTo, 1.7, dt); mk.coat = damp(mk.coat, mk.coatTo, 1.9, dt); mk.brow = damp(mk.brow, mk.browTo + (rr > 0 ? 0.7 : 0), 6, dt); mk.ribs = damp(mk.ribs, mk.ribsTo, 2, dt); mk.tremble = damp(mk.tremble, rr > 0 ? 0.45 * rk : 0, 3, dt); rr -= dt; mk.jaw = damp(mk.jaw, Math.max(mk.jawTo, rr > 0 ? rk * (0.86 + 0.14 * noise(t * 13)) : 0), rr > 0 ? 9 : 5, dt);
    const tr = mk.tremble, br = Math.sin(t * 0.75), sw = mk.sway; U.uGust.value = mk.wind;
    // body
    B.belly.quaternion.setFromEuler(eu.set(-0.13 * mk.lean + 0.010 * br, 0.03 * sw * Math.sin(t * 0.31), 0.020 * sw * Math.sin(t * 0.43))); B.chest.quaternion.setFromEuler(eu.set(-0.42 * mk.lean + 0.016 * br + tr * 0.012 * noise(t * 19), 0.04 * sw * Math.sin(t * 0.27 + 1), 0.022 * sw * Math.sin(t * 0.37 + 2) + tr * 0.01 * noise(t * 17)));
    for (let i = 0; i < 6; i++) { const g = i % 2 ? 1 : -1, l = i >> 1; B[`rib${i}`].quaternion.setFromEuler(eu.set(0, g * (0.03 * mk.ribs + 0.006 * br), g * (0.022 * Math.sin(t * 0.75 - l * 0.5) + mk.ribs * (0.07 + 0.08 * (l - 1)) + tr * 0.012 * noise(t * 21 + i * 5)))); }
    const cl = (1 - mk.coat) * 0.94; B.coatL.quaternion.setFromAxisAngle(UP, -cl + 0.015 * Math.sin(t * 0.8)); B.coatR.quaternion.setFromAxisAngle(UP, cl + 0.015 * Math.sin(t * 0.7 + 1)); B.heart.quaternion.setFromEuler(eu.set(0.35 * mk.lean + 0.05 * Math.sin(t * 1.1) + tr * 0.12 * noise(t * 5), 0.2 * Math.sin(t * 0.3), 0.05 * Math.sin(t * 0.9 + 1) + tr * 0.12 * noise(t * 6 + 3)));
    // he looks: neck, then head, slowly, like a crane
    const look = mk.look ?? player; B.chest.updateWorldMatrix(true, false); if (look) { v.copy(R.head).sub(R.chest).applyMatrix4(B.chest.matrixWorld); a1.subVectors(look, v); qa.setFromRotationMatrix(mA.extractRotation(root.matrixWorld)).invert(); a1.applyQuaternion(qa); const y = clamp(Math.atan2(-a1.x, -a1.z), -0.85, 0.85) * mk.lookK, p = clamp(Math.atan2(a1.y, Math.hypot(a1.x, a1.z)) + 0.10, -1.0, 0.35) * mk.lookK; yaw = damp(yaw, y, 1.8, dt); pit = damp(pit, p + 0.55 * mk.lean, 1.8, dt); }
    const nod = pit + mk.jaw * 0.16, rl = 0.05 * Math.sin(t * 0.33) + tr * 0.02 * noise(t * 23); B.neck1.quaternion.setFromEuler(eu.set(nod * 0.26 + 0.01 * br, yaw * 0.26, rl * 0.4, 'YXZ')); B.neck2.quaternion.setFromEuler(eu.set(nod * 0.30, yaw * 0.32, rl * 0.3, 'YXZ')); B.head.quaternion.setFromEuler(eu.set(nod * 0.44 + tr * 0.02 * noise(t * 27), yaw * 0.42 + tr * 0.02 * noise(t * 25 + 4), rl, 'YXZ'));
    B.jaw.quaternion.setFromAxisAngle(X, -0.66 * mk.jaw - 0.012 * (1 + br)); for (const s of 'LR') { const g = s === 'L' ? -1 : 1; B['brow' + s].quaternion.setFromAxisAngle(w.set(0, 0, 1), g * 0.15 * mk.brow); B['brow' + s].position.subVectors(R['brow' + s], R.head).y += -0.10 * mk.brow + 0.03 * noise(t * 0.6 + g * 3); }
    root.updateMatrixWorld(true); arm(H.L, dt, t); arm(H.R, dt, t); root.updateMatrixWorld(true); dangle(dt); lick(dt, t);
    // lamps: some of them are never quite sure
    const hb = Math.exp(-((((t * 0.9) % 1) / 0.13) ** 2)) + 0.6 * Math.exp(-(((((t * 0.9) % 1) - 0.27) / 0.13) ** 2)); mk.pulse = hb; for (let i = 0; i < L.length; i++) { const f = fl[i]; f.t -= dt; if (f.t < 0) { const bad = i % 7 === 3 && L[i].kind !== 'heart'; f.k = bad ? (rand() < 0.5 ? 0.15 : 1) : 0.92 + 0.12 * rand(); f.t = bad ? 0.05 + rand() * 1.2 * (rand() < 0.3 ? 3 : 0.3) : 0.1 + rand() * 0.5; if (rr > 0 && rand() < 0.4) f.k *= 0.35; } const k = L[i].kind === 'heart' ? mk.heart * (0.55 + 0.75 * hb) : L[i].kind === 'throat' ? (0.10 + 1.5 * mk.jaw) * want[i] : want[i] * lerp(1, f.k, mk.haunt); lit[i] = damp(lit[i], k, k > lit[i] ? 14 : 9, dt); }
    U.uPL.value[0].w = lit[HEART] * (1.4 + 2.2 * mk.coat); U.uPL.value[1].w = lit[THROAT] * 2.6;
    root.updateMatrixWorld(true); for (const e of eye) { e.look = mk.lookK; e.U.uSelf.value.copy(U.uFloor.value).multiplyScalar(0.55).addScaledVector(U.uSky.value, 0.8).addScaledVector(U.uKey.value, 0.12).addScaledVector(BOLT, U.uBolt.value * 0.35).multiplyScalar(U.uShow.value); e.update(dt, look ?? player); }
  }
  return mk;
}
