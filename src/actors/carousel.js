// The Carousel: a merry-go-round that gets up. No clips: two feet that look for ground, two hands that go where they are sent, chains that hang, one hundred and four eyes that find you.
import * as THREE from 'three';
import { NOISE } from './walker.js';
import { clamp, damp, lerp, rand, smooth, wrap, yawTo, noise } from '../core/space.js';

const V = () => new THREE.Vector3(), v = V(), w = V(), a1 = V(), a2 = V(), a3 = V(), n0 = V(), mA = new THREE.Matrix4(), mB = new THREE.Matrix4(), qa = new THREE.Quaternion(), qb = new THREE.Quaternion(), eu = new THREE.Euler(), UP = new THREE.Vector3(0, 1, 0), I = new THREE.Quaternion();
const PLANTED = -1.74;                                                                        // how far it sinks when it is still a toy: the deck is at knee height, the legs are under the grass

const COMMON = 'uniform float uT, uOpen, uWave, uShine, uWetC; uniform vec3 uEyeT; varying vec4 vC; varying vec3 vR;' + NOISE;
const VP = 'attribute vec4 color; varying vec4 vC; varying vec3 vR;', VB = 'vC = color; vR = position;';
/** old enamel: metal or wood, primer, the colour from before, the colour of the last summer. Each layer has its own edge */
const PAINT = (wear, dark) => ({ vpars: VP, vbegin: VB, fpars: COMMON + 'float gP, gH, gA;',
  fcolor: `{ gA = vC.a; float n = fN( vR * 2.3 ) * 0.36 + fN( vR * 7.1 + 3.0 ) * 0.30 + fN( vR * 23.0 ) * 0.21 + fN( vR * 71.0 ) * 0.13, pa = step( 0.03, vC.r + vC.g + vC.b ), l = n - ${wear} - 0.10 * ( 1.0 - gA );
    vec3 top = vC.rgb * vC.rgb, old = mix( top.brg, vec3( 0.030, 0.085, 0.080 ), 0.7 ); float k0 = smoothstep( 0.0, 0.012, l ), k1 = smoothstep( 0.040, 0.050, l ), k2 = smoothstep( 0.075, 0.085, l );
    float cr = smoothstep( 0.030, 0.0, abs( fN( vR * 31.0 + 5.0 ) - 0.5 ) ) * k2; vec3 c = mix( mix( vec3( 0.14, 0.12, 0.09 ), old, k1 ), top * ( 1.0 - 0.55 * cr ), k2 ); float gr = fN( vR * vec3( 9.0, 1.6, 9.0 ) ) * 0.65 + fN( vR * 3.1 + 9.0 ) * 0.35; c *= mix( 0.08, 0.80, smoothstep( 0.15, 0.85, gr ) ); c = mix( c, vec3( dot( c, vec3( 0.34 ) ) ) * vec3( 1.1, 0.92, 0.7 ), 0.10 );
    diffuseColor.rgb *= ${dark}; gP = k0 * pa; gH = ( k0 * 0.4 + k1 * 0.3 + k2 * 0.3 - cr * 0.3 ) * pa; diffuseColor.rgb = mix( diffuseColor.rgb, c, gP ); diffuseColor.rgb *= mix( 0.06, 1.0, gA * gA ); diffuseColor.rgb *= 0.78 * ( 1.0 - 0.30 * uWetC ); diffuseColor.rgb = pow( diffuseColor.rgb, vec3( 1.12 ) ); }`,
  frough: 'metalnessFactor *= 1.0 - gP; roughnessFactor = mix( roughnessFactor, 0.46, gP ); roughnessFactor = mix( roughnessFactor, 0.32, uWetC * ( 0.35 + 0.5 * fN( vR * vec3( 14.0, 3.0, 14.0 ) + vec3( 0.0, uT * 0.35, 0.0 ) ) ) );',
  fnormal: '{ vec3 sx = dFdx( - vViewPosition ), sy = dFdy( - vViewPosition ), r1 = cross( sy, normal ), r2 = cross( normal, sx ); float dt_ = dot( sx, r1 ); vec3 gr = sign( dt_ ) * ( dFdx( gH ) * r1 + dFdy( gH ) * r2 ) * 0.0016; normal = normalize( abs( dt_ ) * normal - gr ); }' });
const EYES = { vpars: VP + 'attribute vec4 _eye; varying vec4 vE;', vbegin: VB + 'vE = _eye;', fpars: COMMON + 'varying vec4 vE; float gL, gS; vec3 gE; float h1( float n ){ return fract( sin( n * 91.7 ) * 4373.1 ); }',
  fcolor: `{ float id = floor( vE.x * 103.0 + 0.5 ), r = h1( id + 1.0 ), r2 = h1( id + 40.0 ), an = vE.w * 6.2831853; vec2 p = vE.yz;
    float bl = min( smoothstep( 0.0, 0.03, abs( fract( uT * ( 0.13 + 0.12 * r ) + r2 ) - 0.5 ) ), smoothstep( 0.0, 0.045, abs( vE.x - uWave ) ) ), o = smoothstep( vE.x * 0.8, vE.x * 0.8 + 0.2, uOpen ) * mix( 0.06, 1.0, bl ) * ( 0.78 + 0.35 * r2 );
    float lid = abs( p.y + 0.05 * p.x ) - ( 1.0 - p.x * p.x * 1.18 ) * 0.66 * o; gL = smoothstep( - 0.03, 0.03, lid );
    vec3 d = normalize( uEyeT - vR ); vec2 g = vec2( d.x, d.y ); g = vec2( cos( an ) * g.x - sin( an ) * g.y, sin( an ) * g.x + cos( an ) * g.y ); float sc = floor( uT * ( 0.7 + r ) + r2 * 9.0 ); g += ( vec2( h1( sc + id ), h1( sc + id + 7.0 ) ) - 0.5 ) * 0.10; g *= min( 1.0, 0.62 / max( length( g ), 0.01 ) );
    vec2 q = p - g * 0.62; float ir = length( q ), R = 0.36 + 0.05 * r, pu = 0.13 + 0.07 * r2; vec3 ic = r < 0.62 ? vec3( 0.050, 0.022, 0.010 ) : r < 0.82 ? vec3( 0.10, 0.12, 0.13 ) : r < 0.93 ? vec3( 0.12, 0.075, 0.02 ) : vec3( 0.30, 0.31, 0.30 );
    vec3 wh = mix( vec3( 0.36, 0.30, 0.22 ), vec3( 0.28, 0.055, 0.04 ), 0.75 * smoothstep( 0.35, 1.0, abs( p.x ) ) + 0.35 * smoothstep( 0.52, 0.60, fN( vec3( p * vec2( 5.0, 13.0 ), id ) ) ) * smoothstep( 0.3, 0.7, ir ) );
    float ray = 0.6 + 0.8 * fN( vec3( normalize( q + 1e-4 ) * 9.0, id + ir * 2.0 ) ); vec3 e = mix( ic * ray * ( 0.7 + 1.1 * smoothstep( 0.12, R, ir ) ), wh, smoothstep( R - 0.05, R + 0.02, ir ) ); e *= mix( 0.35, 1.0, smoothstep( 0.0, 0.07, abs( ir - R ) + 0.02 ) ); e *= smoothstep( pu - 0.03, pu + 0.02, ir ) * 0.98 + 0.02; e *= smoothstep( 0.02, - 0.26, lid ) * 0.85 + 0.15;
    float n = fN( vR * 60.0 ) * 0.6 + fN( vR * 170.0 ) * 0.4, fold = smoothstep( 0.045, 0.0, abs( lid - 0.13 - 0.05 * n ) ) + 0.7 * smoothstep( 0.03, 0.0, abs( lid - 0.26 - 0.05 * n ) ); vec3 sk = mix( vec3( 0.050, 0.020, 0.019 ), vec3( 0.090, 0.046, 0.040 ), n ) * ( 1.0 - 0.55 * fold ); sk = mix( sk, vec3( 0.12, 0.018, 0.016 ), 0.7 * smoothstep( 0.07, 0.0, lid ) );
    diffuseColor.rgb = mix( e, sk * mix( 0.35, 1.0, vC.a ), gL ) * 0.62; gS = ( 1.0 - gL ) * smoothstep( pu + 0.03, pu - 0.04, ir ); gE = mix( vec3( 1.0, 0.20, 0.06 ), vec3( 1.0, 0.55, 0.32 ), smoothstep( pu, 0.0, ir ) ) * ( 0.6 + 0.8 * r ); }`,
  frough: 'roughnessFactor = mix( 0.09, 0.42, gL );', femissive: 'totalEmissiveRadiance += gE * gS * uShine;' };
const SKIN = { vpars: VP, vbegin: VB, fpars: COMMON, fcolor: '{ float n = fN( vR * 38.0 ) * 0.55 + fN( vR * 120.0 ) * 0.45, vein = smoothstep( 0.05, 0.0, abs( fN( vR * 11.0 ) - 0.5 ) ); diffuseColor.rgb = mix( vec3( 0.034, 0.012, 0.012 ), vec3( 0.075, 0.036, 0.031 ), n ) * ( 1.0 - 0.5 * vein ) * mix( 0.2, 1.0, vC.a ) * 0.6; }', frough: 'roughnessFactor = 0.24 + 0.25 * fN( vR * 80.0 );' };
const PLAIN = { vpars: VP, vbegin: VB, fpars: COMMON, fcolor: 'diffuseColor.rgb *= mix( 0.15, 1.0, vC.a ) * ( 1.0 - 0.4 * uWetC );', frough: 'roughnessFactor = mix( roughnessFactor, 0.30, uWetC * 0.7 );' };
const RAG = { vpars: VP + 'uniform float uT, uGust;', vbegin: VB + '{ float k = ( 1.0 - uv.y ); k *= k * 0.16 * uGust; float a = uT * 1.9 + position.x * 2.0 + position.z * 1.4; transformed.x += k * ( sin( a ) + 0.5 * sin( a * 2.7 + uv.x * 9.0 ) ); transformed.z += k * ( 0.6 + sin( a * 0.83 + 1.0 ) + 0.4 * sin( a * 3.1 + uv.x * 7.0 ) ); }', fpars: COMMON + 'float gR;', fcolor: '{ vec3 c = vC.rgb * vC.rgb; float n = fN( vR * 6.0 ) * 0.6 + fN( vR * 27.0 ) * 0.4; diffuseColor.rgb *= c * ( 0.06 + 0.34 * n ) * ( 1.0 - 0.45 * uWetC ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.035, 0.028, 0.020 ), 0.6 * smoothstep( 0.6, 0.2, vUv0.y + 0.4 * n ) ); if ( fN( vR * 15.0 ) < 0.16 + 0.12 * smoothstep( 0.5, 0.0, vUv0.y ) ) discard; diffuseColor.a = 1.0; }' };

export async function createCarousel(ctx, { still = true, shadow = !ctx.q.phone } = {}) {
  const { assets, mats, scene, world } = ctx, G = ctx.q.phone ? 'carousel_lo' : 'carousel', g = await assets.glb(G), R = {}, B = {}, root = new THREE.Group(), meshes = [], jobs = []; root.name = 'carousel'; root.visible = false; root.add(g.scene); scene.add(root);
  for (const [k, p] of Object.entries(g.meta.joints)) R[k] = new THREE.Vector3(p[0], p[2], -p[1]);
  g.scene.traverse((o) => { if (o.isBone || R[o.name]) B[o.name] = o; if (o.isMesh) meshes.push(o); });
  const U = { uT: { value: 0 }, uOpen: { value: 0 }, uWave: { value: -1 }, uShine: { value: 0 }, uWetC: { value: 0 }, uGust: { value: 0.6 }, uEyeT: { value: V() } }, set = mats.lightSet(root, { h: 2.4, wrap: 0.06 }); set.u.uEnvK.value.setScalar(0.30);
  const P = { iron: PAINT('0.42', 'vec3( 0.40, 0.30, 0.25 )'), wood_raw: PAINT('0.38', 'vec3( 0.26, 0.22, 0.18 )'), caro_eye: EYES, caro_skin: SKIN, caro_rag: RAG, linen: PLAIN, rubber: { ...PLAIN, frough: 'roughnessFactor = mix( 0.92, 0.55, uWetC * fN( vR * 9.0 ) );' }, ground: PLAIN }, SH = ['iron', 'wood_raw', 'rubber'];
  for (const m of meshes) { const n = m.material.name, old = m.material; m.name = n; m.material = mats.actor(n, set, { patch: { ...P[n], uniforms: U, fout: n === 'caro_eye' ? '' : 'outgoingLight -= ( reflectedLight.directSpecular * 0.80 + reflectedLight.indirectSpecular * 0.45 );' }, key: `caro_${n}` }); jobs.push(m.material.userData.ready); m.castShadow = shadow && SH.includes(n); m.receiveShadow = true; m.frustumCulled = false; old.dispose(); }
  await Promise.all(jobs); const mesh = (n) => meshes.find((m) => m.name === n); mesh('iron').material.metalness = 0.8;

  // ---- limbs
  const L = { armL: ['armL', 'foreL', 'handL'], armR: ['armR', 'foreR', 'handR'], legL: ['thighL', 'shinL', 'footL'], legR: ['thighR', 'shinR', 'footR'] }, limb = {};
  for (const [k, [a, b, c]] of Object.entries(L)) { const d1 = V().subVectors(R[b], R[a]), d2 = V().subVectors(R[c], R[b]), n = V().crossVectors(d1, d2).normalize(), base = (d) => { const x = d.clone().normalize(), z = V().crossVectors(x, n); return new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, n.clone(), z)).invert(); }; limb[k] = { a, b, c, la: d1.length(), lb: d2.length(), ia: base(d1), ib: base(d2), qa: new THREE.Quaternion(), qb: new THREE.Quaternion(), end: V() }; }
  /** two bones from A to T (model space), the joint bends towards pole; qp = rotation of the parent */
  function solve(l, A, T, pole, qp) {
    a1.subVectors(T, A); let d = a1.length(); a1.divideScalar(d || 1); const mx = (l.la + l.lb) * 0.998; d = clamp(d, Math.abs(l.la - l.lb) + 0.05, mx); const ca = clamp((l.la * l.la + d * d - l.lb * l.lb) / (2 * l.la * d), -1, 1), sa = Math.sqrt(1 - ca * ca); a2.copy(pole).addScaledVector(a1, -pole.dot(a1)); if (a2.lengthSq() < 1e-5) a2.set(0, 0, -1).addScaledVector(a1, a1.z); a2.normalize();
    v.copy(a1).multiplyScalar(ca * l.la).addScaledVector(a2, sa * l.la); w.copy(a1).multiplyScalar(d).sub(v); l.end.copy(A).addScaledVector(a1, d); n0.crossVectors(v, w).normalize();
    v.normalize(); a3.crossVectors(v, n0); l.qa.setFromRotationMatrix(mA.makeBasis(v, n0, a3)).multiply(l.ia); w.normalize(); a3.crossVectors(w, n0); l.qb.setFromRotationMatrix(mA.makeBasis(w, n0, a3)).multiply(l.ib);
    B[l.a].quaternion.copy(qa.copy(qp).invert().multiply(l.qa)); B[l.b].quaternion.copy(qa.copy(l.qa).invert().multiply(l.qb));
  }

  // ---- what hangs swings: two points per chain, in the world
  const CH = g.meta.chains.map(([p, l], i) => ({ i, l: l * 0.5, a: V(), p: V(), q: V(), pv: V(), qv: V(), up: B[p], fresh: true, off: V().subVectors(R[`ch${i}`], R[p]) }));
  function dangle(dt) {
    for (const c of CH) {
      c.up.updateWorldMatrix(false, false); c.a.copy(c.off).applyMatrix4(c.up.matrixWorld); if (c.fresh) { c.p.copy(c.a).y -= c.l; c.q.copy(c.p).y -= c.l; c.pv.set(0, 0, 0); c.qv.set(0, 0, 0); c.fresh = false; }
      const step = (p, vel, top, k) => { vel.y -= 9.8 * dt; vel.multiplyScalar(Math.exp(-k * dt)); a1.copy(p); p.addScaledVector(vel, dt); v.subVectors(p, top).setLength(c.l); p.copy(top).add(v); vel.subVectors(p, a1).divideScalar(Math.max(dt, 1e-4)); if (vel.lengthSq() > 60) vel.setLength(7.7); };
      step(c.p, c.pv, c.a, 0.8); step(c.q, c.qv, c.p, 1.4); c.up.getWorldQuaternion(qa); const b = B[`ch${c.i}`], e = B[`cd${c.i}`];
      const turn = (from, to, out) => { v.subVectors(to, from).normalize(); out.setFromUnitVectors(w.set(0, -1, 0), v); }; turn(c.a, c.p, qb); b.quaternion.copy(a4.copy(qa).invert().multiply(qb).multiply(qa2.setFromAxisAngle(UP, -car.yaw))); turn(c.p, c.q, a5); e.quaternion.copy(a4.copy(qb).invert().multiply(a5)); e.quaternion.premultiply(a4.setFromAxisAngle(UP, car.yaw)).multiply(qa2);
    }
  }
  const a4 = new THREE.Quaternion(), a5 = new THREE.Quaternion(), qa2 = new THREE.Quaternion(), qBody = new THREE.Quaternion(), qTor = new THREE.Quaternion(), pBody = V(), pTor = V(), A = V(), T = V(), pole = V(), rest = V();

  const foot = (s) => ({ s, sg: s === 'L' ? -1 : 1, p: V(), from: V(), to: V(), t: 1, T: 0.8, up: 0, yaw: 0, y0: 0, y1: 0, h: 0.42 }), hand = (s) => ({ s, sg: s === 'L' ? -1 : 1, p: V(), k: 0, kTo: 0, rate: 3, at: null, aim: V(), curl: 0.2, curlTo: 0.2, wrist: 0, wristTo: 0, fresh: true });
  const F = [foot('L'), foot('R')], H = { L: hand('L'), R: hand('R') };
  const toWorld = (out, x, y, z) => { const c = Math.cos(car.yaw), s = Math.sin(car.yaw); return out.set(car.pos.x + c * x - s * z, car.pos.y + y, car.pos.z + s * x + c * z); }, toModel = (out, p) => { const c = Math.cos(car.yaw), s = Math.sin(car.yaw), x = p.x - car.pos.x, z = p.z - car.pos.z; return out.set(c * x + s * z, p.y - car.pos.y, -s * x + c * z); };
  const ground = (x, z, y) => world.floor(x, z, y ?? car.pos.y + 0.5).y;

  const car = { root, meta: g.meta, B, R, U, set, meshes, F, H, on: false, pos: V(), yaw: 0, big: 1.6, speed: 0, goal: null, want: 0, turn: 0.7, face: null, radius: 1.7, solid: false,
    stand: still ? 0 : 1, hunch: 0, lean: 0, leanTo: 0, bob: 0, bobV: 0, sway: 0, roll: 0, twist: 0, tremble: 0, spin: 0, spinTo: 0, deck: 0, away: still ? 1 : 0, awayTo: still ? 1 : 0, tilt: 0, tyreA: 0, look: null, lookK: 1, heads: 0, headsTo: 0, open: 0, openTo: 0, openSec: 2.2, wave: -1, wet: 0, gust: 0.6, reachK: 0, limp: 0, onStep: null, onArrive: null, side: 0,
    mesh,
    /** put it down. Feet and hands start at their rest */
    place(p, yaw = car.yaw) { car.pos.copy(p); car.pos.y = ground(p.x, p.z, p.y + 0.5); car.yaw = yaw; car.goal = null; car.speed = 0; for (const f of F) { home(f, f.p); f.t = 1; f.up = 0; f.yaw = yaw; } for (const s of 'LR') H[s].fresh = true; for (const c of CH) c.fresh = true; return car; },
    show(on = true) { car.on = root.visible = on; set.on = on; if (!on) for (let i = 0; i < 3; i++) mats.noCapsule(i); return car; },
    walkTo(p, speed = 1.3) { car.goal = (car._g ??= V()).copy(p); car.want = speed; return car; }, stop() { car.goal = null; car.want = 0; return car; },
    /** hand s goes to a place in the world (Vector3, read every frame) or a function(out); null = lets it hang */
    reach(s, at, { rate = 3, curl = 0.2, wrist = 0, snap = false } = {}) { const h = H[s]; h.kTo = at ? 1 : 0; if (at) h.at = at; h.rate = rate; h.curlTo = curl; h.wristTo = wrist; if (snap) { h.k = h.kTo; h.curl = curl; } return car; },
    eyes(k, sec = 2.2) { car.openTo = k; car.openSec = sec; return car; }, ripple() { car.wave = -0.1; }, bump(k = 1) { car.bobV -= k; for (const c of CH) { c.pv.x += (rand() - 0.5) * 2 * k; c.pv.z += (rand() - 0.5) * 2 * k; } },
    /** a point on it, in the world */
    at(bone, out, x = 0, y = 0, z = 0) { B[bone].updateWorldMatrix(true, false); return out.set(x, y, z).applyMatrix4(B[bone].matrixWorld); }, tip(s, out) { return car.at(`g${s}1`, out, 0, -0.36, -0.02); },
    update, free() { scene.remove(root); set.dispose(); for (let i = 0; i < 3; i++) mats.noCapsule(i); for (const m of meshes) { m.geometry.dispose(); m.material.dispose(); } assets.cache.delete(`g:${G}`); },
  };
  function home(f, out, lead = 0) { const x = f.sg * lerp(0.86, 1.04, car.stand), z = -0.02 - lead; toWorld(out, x, 0, z); out.y = ground(out.x, out.z); return out; }

  function gait(dt) {
    const up = car.stand, busy = F.find((f) => f.t < 1);
    for (const f of F) if (f.t < 1) { f.t = Math.min(1, f.t + dt / f.T); const k = f.t, e = k * k * (3 - 2 * k); f.p.lerpVectors(f.from, f.to, e); f.p.y = lerp(f.from.y, f.to.y, e) + f.h * Math.sin(Math.PI * Math.min(1, k * 1.08)) * (k < 0.93 ? 1 : 0.5); f.yaw = f.y0 + wrap(f.y1 - f.y0) * e; f.up = Math.sin(Math.PI * k); if (f.t >= 1) { f.p.copy(f.to); f.up = 0; const hard = 0.6 + 0.35 * car.speed; car.bobV -= 0.55 * hard; car.onStep?.(f.p, hard); } }
    if (up < 0.98 || busy) return;
    let best = null, bd = car.speed > 0.08 ? 0.20 : 0.30; const T0 = clamp(0.98 / (0.55 + 0.42 * car.speed), 0.40, 1.05);
    for (const f of F) { home(f, v, car.speed * T0 * 0.62); const d = Math.hypot(v.x - f.p.x, v.z - f.p.z) + Math.abs(wrap(car.yaw - f.yaw)) * 0.8 + (car.side === f.sg ? -0.16 : 0); if (d > bd) { bd = d; best = f; } }
    if (best) { best.from.copy(best.p); home(best, best.to, car.speed * T0 * 0.72); best.y0 = best.yaw; best.y1 = car.yaw; best.t = 0; best.T = T0; best.h = 0.30 + 0.12 * Math.min(car.speed, 2); car.side = best.sg; }
  }

  const LK = V(), EY = V();
  function update(dt, eye) {
    U.uT.value += dt; const t = U.uT.value; if (!car.on) return; dt = Math.min(dt, 0.05);
    // walk
    let sp = 0; if (car.goal) { v.subVectors(car.goal, car.pos).y = 0; const d = v.length(); if (d < 0.25) { car.goal = null; car.onArrive?.(); } else { const dy = wrap(yawTo(car.pos, car.goal) - car.yaw); car.yaw = wrap(car.yaw + clamp(dy, -car.turn * dt, car.turn * dt)); sp = car.want * smooth(1.3, 0.35, Math.abs(dy)); } } else if (car.face) { const dy = wrap(yawTo(car.pos, car.face) - car.yaw); if (Math.abs(dy) > 0.12) car.yaw = wrap(car.yaw + clamp(dy, -car.turn * dt, car.turn * dt)); }
    car.speed = damp(car.speed, sp, sp > car.speed ? 1.6 : 3, dt); if (car.speed > 0.01) { car.pos.x += Math.sin(car.yaw) * car.speed * dt; car.pos.z -= Math.cos(car.yaw) * car.speed * dt; if (car.solid) world.move(car.pos, 0, 0, car.radius, 2.5); } if (car.stand > 0.5) car.pos.y = damp(car.pos.y, ground(car.pos.x, car.pos.z), 4, dt); gait(dt);
    // the weight
    const [fl, fr] = F, up = car.stand, st = (fl.up - fr.up) * 0.5; car.bobV += (-car.bob * 95 - car.bobV * 9) * dt; car.bob += car.bobV * dt; car.sway = damp(car.sway, st * 0.34 * up, 5, dt); car.roll = damp(car.roll, st * 0.11 * up, 5, dt); car.lean = damp(car.lean, car.leanTo + 0.05 * car.speed, 3, dt); car.hunch = clamp(car.hunch, 0, 1);
    const tr = car.tremble, br = Math.sin(t * 0.9) * 0.012 * up; pBody.set(R.body.x + car.sway + tr * 0.02 * noise(t * 23), R.body.y + lerp(PLANTED, 0, up) - car.hunch * 0.62 + car.bob * 0.3 + br + tr * 0.012 * noise(t * 31 + 5), R.body.z + 0.10 * car.hunch + tr * 0.02 * noise(t * 27 + 9));
    qBody.setFromEuler(eu.set(-(car.lean * 0.25 + car.hunch * 0.10) + tr * 0.008 * noise(t * 19), 0, -car.roll * 0.5 + car.tilt, 'YXZ')); root.position.copy(car.pos); root.rotation.set(0, -car.yaw, 0); B.body.position.copy(pBody); B.body.quaternion.copy(qBody);
    if (eye) LK.copy(eye); toModel(EY, car.look ?? LK); const yw = Math.atan2(EY.x, -EY.z), tw = clamp(yw, -0.55, 0.55) * car.lookK * up; car.twist = damp(car.twist, tw, 1.8, dt);
    qTor.setFromEuler(eu.set(-(car.lean + car.hunch * 0.42) + 0.012 * Math.sin(t * 0.7), -car.twist, -car.roll + 0.02 * Math.sin(t * 0.53) * up, 'YXZ')); B.torso.quaternion.copy(qTor); pTor.subVectors(R.torso, R.body).applyQuaternion(qBody).add(pBody); qTor.premultiply(qBody);
    // the deck turns, the horses go up and down, their heads follow you all together
    car.spin = damp(car.spin, car.spinTo, 1.2, dt); car.deck += car.spin * dt; B.deck.quaternion.setFromAxisAngle(UP, -car.deck); car.heads = damp(car.heads, car.headsTo, 1.6, dt);
    for (let i = 0; i < 4; i++) { const h = B[`horse${i}`], b = B[`hhead${i}`]; h.position.subVectors(R[`horse${i}`], R.deck).y += 0.12 * Math.sin(car.deck * 2.1 + i * 1.7) - 0.02; if (car.heads > 0.002) { h.updateWorldMatrix(true, false); v.copy(car.look ?? LK).applyMatrix4(mB.copy(h.matrixWorld).invert()); const f = ((35 + i * 90 + 90) * Math.PI) / 180; const ya = wrap(Math.atan2(v.x, -v.z) - (Math.PI / 2 - f)), pi = clamp(Math.atan2(v.y - 0.3, Math.hypot(v.x, v.z)), -0.5, 0.35); const y_ = clamp(ya, -1.35, 1.35) * car.heads; a4.setFromAxisAngle(UP, -y_); a5.setFromAxisAngle(w.set(Math.sin(f), 0, Math.cos(f)), pi * car.heads); b.quaternion.copy(a4).multiply(a5); } else b.quaternion.identity(); }
    // the wheel
    car.away = damp(car.away, car.awayTo, 1.5, dt); car.tyreA += dt * (0.06 + 0.5 * car.spin); B.tyre.quaternion.setFromEuler(eu.set(-0.10 * up, Math.PI * car.away + 0.16 * up, 0, 'YXZ')); a4.setFromAxisAngle(w.set(0, 0, 1), 0.09 * Math.sin(car.tyreA * 2)); B.tyre.quaternion.multiply(a4);
    // legs, arms
    for (const f of F) { const l = limb[`leg${f.s}`]; A.subVectors(R[l.a], R.body).applyQuaternion(qBody).add(pBody); toModel(T, f.p); T.y += 0.16; if (up < 0.98) { const b = clamp((up - 0.25) / 0.6); T.y = lerp(PLANTED - 0.1, T.y, b); T.x = lerp(f.sg * 0.62, T.x, b); T.z = lerp(0.1, T.z, b); } pole.set(f.sg * 0.45, 0.15, -1); solve(l, A, T, pole, qBody); B[l.c].quaternion.copy(qa.copy(l.qb).invert().multiply(a4.setFromAxisAngle(UP, -wrap(f.yaw - car.yaw)))); if (f.up > 0) B[l.c].quaternion.multiply(a4.setFromAxisAngle(w.set(1, 0, 0), -0.35 * f.up)); }
    for (const s of 'LR') {
      const h = H[s], l = limb[`arm${s}`]; h.k = damp(h.k, h.kTo, h.rate, dt); h.curl = damp(h.curl, h.curlTo, 5, dt); h.wrist = damp(h.wrist, h.wristTo, 5, dt); A.subVectors(R[l.a], R.torso).applyQuaternion(qTor).add(pTor); const other = s === 'L' ? fr : fl, sw = (other.up - (s === 'L' ? fl : fr).up) * 0.30 * Math.min(1, car.speed);
      rest.set(h.sg * (2.18 + 0.05 * Math.sin(t * 0.8 + h.sg)), 1.40 - 0.28 * car.hunch + 0.05 * Math.sin(t * 0.66 + h.sg * 2) + car.bob * 0.4, -0.95 - 0.4 * car.hunch - sw * 1.5 - 0.3 * car.lean); if (up < 0.98) rest.lerp(w.set(h.sg * (s === 'R' ? 2.05 : 1.72), s === 'R' ? -0.25 : -0.22, s === 'R' ? 1.0 : -0.9), 1 - up);
      if (h.k > 0.001 && h.at) { if (typeof h.at === 'function') h.at(h.aim); else h.aim.copy(h.at); toModel(T, h.aim); T.lerpVectors(rest, T, h.k); T.y += 0.35 * Math.sin(Math.PI * h.k) * (h.kTo ? 1 : 0.3); } else T.copy(rest);
      if (h.fresh) { h.p.copy(T); h.fresh = false; } h.p.x = damp(h.p.x, T.x, 9, dt); h.p.y = damp(h.p.y, T.y, 9, dt); h.p.z = damp(h.p.z, T.z, 9, dt); pole.set(h.sg * 0.9, 0.75, 0.55); solve(l, A, h.p, pole, qTor);
      B[l.c].quaternion.setFromEuler(eu.set(h.wrist + 0.06 * Math.sin(t * 1.1 + h.sg), 0, 0)); for (let k = 0; k < 4; k++) { const c = h.curl + 0.10 * Math.sin(t * (1.1 + k * 0.23) + k * 1.9 + h.sg) * (1 - h.k * 0.6); B[`f${s}${k}`].quaternion.setFromAxisAngle(w.set(1, 0, 0), -c * 0.9); B[`g${s}${k}`].quaternion.setFromAxisAngle(w.set(1, 0, 0), -c * 1.2); }
    }
    root.updateMatrixWorld(true); dangle(dt);
    // eyes: where you are in the space of the wheel, the torch in their pupils
    car.open += clamp(car.openTo - car.open, -dt / car.openSec, dt / car.openSec); if (car.wave > -1) { car.wave += dt * 0.9; if (car.wave > 1.2) car.wave = -1; } U.uOpen.value = car.open; U.uWave.value = car.wave; U.uWetC.value = car.wet; U.uGust.value = car.gust;
    mB.copy(B.tyre.matrixWorld).invert(); U.uEyeT.value.copy(car.look ?? LK).applyMatrix4(mB).add(R.tyre); const pl = ctx.player; let sh = 0; if (pl && ctx.flags.torch) { B.tyre.getWorldPosition(v).sub(ctx.camera.position); const d = v.length(); v.divideScalar(d || 1); ctx.camera.getWorldDirection(w); sh = smooth(0.72, 0.97, v.dot(w)) * clamp(1.4 - d / 26) * 0.075; } U.uShine.value = damp(U.uShine.value, sh + 0.0012, 10, dt);
    B.torso.getWorldPosition(v); w.copy(v).y += 1.3; mats.capsule(0, v, w, 1.15, 0.8); B.shinL.getWorldPosition(v); mats.capsule(1, v, F[0].p, 0.30, 0.6); B.shinR.getWorldPosition(v); mats.capsule(2, v, F[1].p, 0.30, 0.6);
  }
  return car;
}
