// The Carousel: a merry-go-round that gets up. No clips: two feet that look for ground, two hands that go where they are sent, chains that hang, one hundred and four eyes that find you.
import * as THREE from 'three';
import { NOISE } from './walker.js';
import { createThings } from '../fx/props.js';
import { clamp, damp, lerp, rand, smooth, wrap, yawTo, noise } from '../core/space.js';

const V = () => new THREE.Vector3(), v = V(), w = V(), a1 = V(), a2 = V(), a3 = V(), n0 = V(), mA = new THREE.Matrix4(), mB = new THREE.Matrix4(), qa = new THREE.Quaternion(), qb = new THREE.Quaternion(), eu = new THREE.Euler(), UP = new THREE.Vector3(0, 1, 0), I = new THREE.Quaternion();

export const COMMON = 'uniform float uT, uOpen, uWave, uShine, uWetC, uVolt, uBulb, uRun; uniform vec4 uRing; uniform float uBelly; uniform vec3 uEyeT; varying vec4 vC; varying vec3 vR;' + NOISE;
/** lightning that has gone into it: thin blue roads over everything, a new net ten times a second */
export const VOLT = `if ( uBulb > 0.001 ) { float r_ = length( vR.xz ), a_ = length( vec2( r_ - uRing.x, vR.y - uRing.y ) ), b_ = length( vec2( r_ - uRing.z, vR.y - uRing.w ) ); float l_ = length( vR - vec3( 0.0, 4.75, 0.0 ) ); totalEmissiveRadiance += diffuseColor.rgb * vec3( 1.0, 0.55, 0.24 ) * uBelly * step( l_, 1.35 ) * mix( 0.3, 1.0, vC.a ) * ( 0.30 + 0.90 * max( dot( normal, normalize( ( viewMatrix * vec4( 0.0, 1.0, 0.0, 0.0 ) ).xyz ) ), 0.0 ) ) * 3.2 / ( 0.15 + l_ * l_ ); totalEmissiveRadiance += diffuseColor.rgb * vec3( 1.0, 0.62, 0.30 ) * uBulb * mix( 0.10, 1.0, vC.a ) * ( 0.20 / ( 0.10 + a_ * a_ ) + 0.18 / ( 0.10 + b_ * b_ ) ) * ( 0.88 + 0.12 * sin( uT * 5.0 + vR.x * 3.0 ) ); }
  if ( uVolt > 0.001 ) { float s_ = floor( uT * 11.0 ) * 3.7; vec3 q_ = vR + 0.16 * vec3( fN( vR * 5.0 + s_ ), fN( vR * 5.0 + s_ + 9.0 ), fN( vR * 5.0 + s_ + 21.0 ) ); float a_ = abs( fN( q_ * 1.9 + s_ ) - 0.5 ), b_ = abs( fN( q_ * 4.3 - s_ ) - 0.5 ); totalEmissiveRadiance += uVolt * ( vec3( 0.55, 0.80, 1.0 ) * ( smoothstep( 0.014, 0.0, a_ ) * 2.6 + smoothstep( 0.010, 0.0, b_ ) * 0.9 ) + vec3( 0.10, 0.32, 1.0 ) * ( 0.012 + 0.16 * smoothstep( 0.09, 0.0, a_ ) ) ); }`;
export const VP = 'attribute vec4 color; uniform vec4 uQ; varying vec4 vC; varying vec3 vR;', VB = 'vC = color; vR = position * uQ.w + uQ.xyz;';                    // uQ: packed positions back to metres
/** old enamel: metal or wood, primer, the colour from before, the colour of the last summer. Each layer has its own edge */
export const PAINT = (wear, dark) => ({ vpars: VP, vbegin: VB, fpars: COMMON + 'float gP, gH, gA;',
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
const BULB = { vpars: VP, vbegin: VB, fpars: COMMON + 'float gB;', fcolor: '{ float id = vC.a, r = fract( sin( id * 311.7 ) * 4373.1 ); gB = step( 0.008, id ) * mix( 0.55 + 0.45 * r, step( 0.0, sin( atan( vR.x, vR.z ) * 7.0 + vR.y * 2.0 - uT * 5.0 ) ), uRun ) * ( r > 0.80 ? step( 0.42, fN( vec3( uT * 9.0, id * 40.0, 0.0 ) ) ) : 1.0 ); diffuseColor.rgb = vC.rgb * vC.rgb * 0.30; }', frough: 'roughnessFactor = 0.12;', femissive: 'totalEmissiveRadiance += vC.rgb * vC.rgb * gB * uBulb * 5.0;' };
const POLE = { vpars: VP, vbegin: VB, fpars: COMMON, fcolor: 'diffuseColor.rgb *= mix( 0.10, 0.8, vC.a * vC.a ) * ( 0.75 + 0.25 * fN( vR * vec3( 40.0, 3.0, 40.0 ) ) );', frough: 'roughnessFactor = 0.24 + 0.22 * fN( vR * 7.0 );' };
const CLOTH = { vpars: VP, vbegin: VB, fpars: COMMON, fcolor: '{ float n = fN( vR * 5.0 ) * 0.5 + fN( vR * 19.0 ) * 0.3 + fN( vR * 70.0 ) * 0.2; diffuseColor.rgb *= mix( vec3( 0.10, 0.075, 0.05 ), vec3( 0.42, 0.38, 0.31 ), smoothstep( 0.25, 0.7, n ) ) * mix( 0.12, 1.0, vC.a ) * ( 1.0 - 0.4 * uWetC ); }', frough: 'roughnessFactor = 0.85;' };
const PLAIN = { vpars: VP, vbegin: VB, fpars: COMMON, fcolor: 'diffuseColor.rgb *= mix( 0.15, 1.0, vC.a ) * ( 1.0 - 0.4 * uWetC );', frough: 'roughnessFactor = mix( roughnessFactor, 0.30, uWetC * 0.7 );' };
const RAG = { vpars: VP + 'uniform float uT, uGust;', vbegin: VB + '{ float k = ( 1.0 - uv.y ); k *= k * 0.16 * uGust; float a = uT * 1.9 + position.x * 2.0 + position.z * 1.4; transformed.x += k * ( sin( a ) + 0.5 * sin( a * 2.7 + uv.x * 9.0 ) ); transformed.z += k * ( 0.6 + sin( a * 0.83 + 1.0 ) + 0.4 * sin( a * 3.1 + uv.x * 7.0 ) ); }', fpars: COMMON + 'float gR;', fcolor: '{ vec3 c = vC.rgb * vC.rgb; float n = fN( vR * 6.0 ) * 0.6 + fN( vR * 27.0 ) * 0.4; diffuseColor.rgb *= c * ( 0.06 + 0.34 * n ) * ( 1.0 - 0.45 * uWetC ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.035, 0.028, 0.020 ), 0.6 * smoothstep( 0.6, 0.2, vUv0.y + 0.4 * n ) ); if ( fN( vR * 15.0 ) < 0.16 + 0.12 * smoothstep( 0.5, 0.0, vUv0.y ) ) discard; diffuseColor.a = 1.0; }' };

/** big: the one that has eaten the playground (bigcar.glb, k = 1.72 times the size), with a face, a jaw, ribs that open, doors in its belly and pieces that can be torn off */
/** a piece comes off clean: what hung on these bones (numbers in the skeleton) hangs only on them from now on, the skin between is cut. Returns a function that sews it on again */
export function cutLoose(meshes, ids) {
  const own = new Set(ids), undo = [];
  for (const m of meshes) {
    const g = m.geometry, J = g.attributes.skinIndex, W = g.attributes.skinWeight, I = g.index, n = J.count, cls = new Uint8Array(n), out = new Uint8Array(n * 4); let any = false;
    for (let i = 0; i < n; i++) { let a = 0, all = 0; const w = [0, 0, 0, 0], o = []; for (let k = 0; k < 4; k++) { w[k] = W.getComponent(i, k); o[k] = own.has(J.getComponent(i, k)); all += w[k]; if (o[k]) a += w[k]; } if (a > 0) any = true; const c = a > all * 0.5; cls[i] = c ? 1 : 0; const sum = (c ? a : all - a) || 1; for (let k = 0; k < 4; k++) out[i * 4 + k] = o[k] === c ? Math.round((w[k] / sum) * 255) : 0; }
    if (!any) continue; const idx = I.array.slice(); for (let i = 0; i < idx.length; i += 3) if (cls[idx[i]] !== cls[idx[i + 1]] || cls[idx[i]] !== cls[idx[i + 2]]) idx[i + 1] = idx[i + 2] = idx[i];
    g.setAttribute('skinWeight', new THREE.BufferAttribute(out, 4, true)); g.setIndex(new THREE.BufferAttribute(idx, 1)); undo.push(() => { g.setAttribute('skinWeight', W); g.setIndex(I); });
  }
  return () => undo.forEach((f) => f());
}

/** kin: another body on the same bones: { file, tex: { material: texture set }, patches(U, meta) -> { material: patch }, own: { material: (U) => Material }, limbs: { name: [bone, bone, bone] }, tune(mesh), hook(dt, t, h) } (src/actors/teeno.js) */
export async function createCarousel(ctx, { still = true, shadow = !ctx.q.phone, big = false, kin = null } = {}) {
  const { assets, mats, scene, world } = ctx, G = (kin?.file ?? (big ? 'bigcar' : 'carousel')) + (ctx.q.phone ? '_lo' : ''), g = await assets.glb(G), K = g.meta.k ?? 1, SK = Math.sqrt(K), PLANTED = big ? 0.24 - g.meta.deck : -1.74, R = {}, B = {}, root = new THREE.Group(), meshes = [], jobs = []; root.name = 'carousel'; root.visible = false; root.add(g.scene); scene.add(root);
  for (const [k, p] of Object.entries(g.meta.joints)) R[k] = new THREE.Vector3(p[0], p[2], -p[1]);
  g.scene.traverse((o) => { if (o.isBone || R[o.name]) B[o.name] = o; if (o.isMesh) meshes.push(o); });
  const U = { uT: { value: 0 }, uOpen: { value: 0 }, uWave: { value: -1 }, uShine: { value: 0 }, uWetC: { value: 0 }, uGust: { value: 0.6 }, uVolt: { value: 0 }, uBulb: { value: 0 }, uRun: { value: 0 }, uRing: { value: new THREE.Vector4(2.62, 5.86, 2.80, 3.36) }, uBelly: { value: 0 }, uQ: { value: new THREE.Vector4(0, 0, 0, 1) }, uEyeT: { value: V() } }, set = mats.lightSet(root, { h: 2.4, wrap: 0.06 }); set.u.uEnvK.value.setScalar(0.30);
  const P = { iron: PAINT('0.42', 'vec3( 0.40, 0.30, 0.25 )'), wood_raw: PAINT('0.38', 'vec3( 0.26, 0.22, 0.18 )'), caro_eye: EYES, caro_skin: SKIN, caro_rag: RAG, linen: big ? CLOTH : PLAIN, rubber: { ...PLAIN, frough: 'roughnessFactor = mix( 0.92, 0.55, uWetC * fN( vR * 9.0 ) );' }, ground: PLAIN, chute: PLAIN, caro_bulb: BULB, caro_pole: POLE }, SH = ['iron', 'wood_raw', 'rubber', ...(kin?.shadow ?? [])], KP = kin?.patches?.(U, g.meta) ?? {};
  for (const m of meshes) { const n = m.material.name, old = m.material; m.name = n; if (kin?.own?.[n]) { m.material = kin.own[n](U, g.meta); m.frustumCulled = false; m.renderOrder = 6; old.dispose(); continue; } if (KP[n]) m.material = mats.actor(kin.tex?.[n] ?? n, set, { patch: KP[n], key: `kin_${n}`, side: KP[n].side }); else m.material = mats.actor(n, set, { patch: { ...P[n], femissive: (P[n].femissive ?? '') + (n === 'caro_bulb' ? VOLT.slice(VOLT.indexOf('if ( uVolt')) : VOLT), uniforms: U, fout: n === 'caro_eye' ? '' : 'outgoingLight -= ( reflectedLight.directSpecular * 0.80 + reflectedLight.indirectSpecular * 0.45 );' }, key: `caro_${n}`, side: n === 'chute' ? 2 : undefined }); jobs.push(m.material.userData.ready); m.castShadow = shadow && SH.includes(n); m.receiveShadow = true; m.frustumCulled = false; old.dispose(); if (kin?.tune) jobs.push(m.material.userData.ready.then(() => kin.tune(m))); }
  { const s = meshes[0].skeleton, i = s.bones.indexOf(B.torso), e = s.boneInverses[i].elements; U.uQ.value.set(e[12] + R.torso.x, e[13] + R.torso.y, e[14] + R.torso.z, e[0]); }
  await Promise.all(jobs); const mesh = (n) => meshes.find((m) => m.name === n); mesh('iron').material.metalness = 0.8;

  // ---- limbs
  const L = { armL: ['armL', 'foreL', 'handL'], armR: ['armR', 'foreR', 'handR'], legL: ['thighL', 'shinL', 'footL'], legR: ['thighR', 'shinR', 'footR'], ...kin?.limbs }, limb = {};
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

  const car = { root, meta: g.meta, B, R, U, set, meshes, F, H, on: false, pos: V(), yaw: 0, big: 1.6, speed: 0, goal: null, want: 0, turn: 0.7 / SK, face: null, radius: 1.7 * (big ? 1.5 : 1), solid: false,
    stand: still ? 0 : 1, k: K, large: big, belly: g.meta.belly, jaw: 0, jawTo: 0, nod: 0, ribs: 0, ribsTo: 0, doors: 0, doorsTo: 0, pole: V(), volt: 0, voltTo: 0, bulbs: 0, bulbsTo: 0, run: 0, riders: true, torn: {}, hunch: 0, lean: 0, leanTo: 0, bob: 0, bobV: 0, sway: 0, roll: 0, twist: 0, tremble: 0, spin: 0, spinTo: 0, deck: 0, away: still ? 1 : 0, awayTo: still ? 1 : 0, tilt: 0, tyreA: 0, look: null, lookK: 1, heads: 0, headsTo: 0, open: 0, openTo: 0, openSec: 2.2, wave: -1, wet: 0, gust: 0.6, reachK: 0, limp: 0, onStep: null, onArrive: null, side: 0,
    mesh,
    /** put it down. Feet and hands start at their rest */
    place(p, yaw = car.yaw) { car.pos.copy(p); car.pos.y = ground(p.x, p.z, p.y + 0.5); car.yaw = yaw; car.goal = null; car.speed = 0; for (const f of F) { home(f, f.p); f.t = 1; f.up = 0; f.yaw = yaw; } for (const s of 'LR') H[s].fresh = true; for (const c of CH) c.fresh = true; return car; },
    show(on = true) { car.on = root.visible = on; set.on = on; if (!on) for (let i = 0; i < 3; i++) mats.noCapsule(i); return car; },
    walkTo(p, speed = 1.3) { car.goal = (car._g ??= V()).copy(p); car.want = speed; return car; }, stop() { car.goal = null; car.want = 0; return car; },
    /** hand s goes to a place in the world (Vector3, read every frame) or a function(out); null = lets it hang */
    reach(s, at, { rate = 3, curl = 0.2, wrist = 0, snap = false } = {}) { const h = H[s]; h.kTo = at ? 1 : 0; if (at) h.at = at; h.rate = rate; h.curlTo = curl; h.wristTo = wrist; if (snap) { h.k = h.kTo; h.curl = curl; } return car; },
    eyes(k, sec = 2.2) { car.openTo = k; car.openSec = sec; return car; }, ripple() { car.wave = -0.1; }, bump(k = 1) { car.bobV -= k; for (const c of CH) { c.pv.x += (rand() - 0.5) * 2 * k; c.pv.z += (rand() - 0.5) * 2 * k; } },
    /** a point on it, in the world */
    at(bone, out, x = 0, y = 0, z = 0) { B[bone].updateWorldMatrix(true, false); return out.set(x, y, z).applyMatrix4(B[bone].matrixWorld); }, tip(s, out) { return big ? car.at(`t${s}1`, out, ...g.meta.tips[s]) : car.at(`g${s}1`, out, 0, -0.36, -0.02); },
    /** pull a piece off: spine | gym | bench. It flies to `to` (world), turns, and stays there */
    tear(name, to, { sec = 1.4, up = 3, spin = V().set(2.2, 1.4, 0.6), done, bones = { spine: ['spineA', 'spineB'], gym: ['gym'], bench: ['bench'] }[name] } = {}) { root.updateMatrixWorld(true); const from = B[bones[0]].getWorldPosition(V()), c = name === 'spine' ? V().set(0, 1.9, 0.9) : V(); car.torn[name] = { bones, from: from.add(c), c, to: to.clone(), t: 0, sec, up, spin, done, m0: bones.map((b) => B[b].matrixWorld.clone()), q: new THREE.Quaternion(), sew: cutLoose(meshes, bones.map((b) => meshes[0].skeleton.bones.indexOf(B[b]))) }; for (const b of bones) B[b].matrixWorldAutoUpdate = false; /* or the renderer puts it back */ return car; },
    mend() { for (const f of Object.values(car.torn).reverse()) { f.sew(); for (const b of f.bones) B[b].matrixWorldAutoUpdate = true; } car.torn = {}; return car; },
    /** what it has kept in its belly: small shoes, a birthday cap, a bell of a red cycle, half a form */
    async relics() {
      const lamp = { vpars: 'attribute vec4 color; varying vec4 vC;', vbegin: 'vC = color;', fpars: 'varying vec4 vC; uniform float uBelly;', fcolor: 'diffuseColor.rgb *= vC.rgb * vC.rgb * mix( 0.12, 1.0, vC.a );', femissive: 'totalEmissiveRadiance += diffuseColor.rgb * vec3( 1.0, 0.58, 0.27 ) * uBelly * ( 0.10 + 0.62 * max( dot( normal, normalize( ( viewMatrix * vec4( 0.0, 1.0, 0.0, 0.0 ) ).xyz ) ) * 0.75 + 0.25, 0.0 ) ) * mix( 0.30, 1.0, vC.a );', uniforms: { uBelly: U.uBelly } }, th = await createThings(ctx, null, 'relics', { base: lamp }), names = { shoes: 'shoes', cap: 'cap', bell: 'bell', form: 'form_torn' }; car.kept = {}; car.keptAll = th;
      for (const [k, a] of Object.entries(g.meta.belly)) { const o = th.thing(names[k], { h: 0.1, parent: B.body, cast: false }); if (!o.made.length) continue; o.root.position.set(a[0], a[2], -a[1]).sub(R.body); const y = ((a[3] ?? 0) * Math.PI) / 180; if (a[4]) o.root.rotation.set((-a[4] * Math.PI) / 180, Math.PI - y, 0); else o.root.rotation.y = -y; o.root.scale.setScalar(a[5] ?? 1); o.show(true); car.kept[k] = o; } await th.ready(); return car.kept;
    },
    update, free() { car.keptAll?.dispose(); scene.remove(root); set.dispose(); for (let i = 0; i < 3; i++) mats.noCapsule(i); for (const m of meshes) { m.geometry.dispose(); m.material.dispose(); } assets.cache.delete(`g:${G}`); },
  };
  const FX = Math.abs(R.footL.x);
  function home(f, out, lead = 0) { const x = f.sg * FX * lerp(0.84, 1.02, car.stand), z = -0.02 * K - lead; toWorld(out, x, 0, z); out.y = ground(out.x, out.z); return out; }

  function gait(dt) {
    const up = car.stand, busy = F.find((f) => f.t < 1);
    for (const f of F) if (f.t < 1) { f.t = Math.min(1, f.t + dt / f.T); const k = f.t, e = k * k * (3 - 2 * k); f.p.lerpVectors(f.from, f.to, e); f.p.y = lerp(f.from.y, f.to.y, e) + f.h * Math.sin(Math.PI * Math.min(1, k * 1.08)) * (k < 0.93 ? 1 : 0.5); f.yaw = f.y0 + wrap(f.y1 - f.y0) * e; f.up = Math.sin(Math.PI * k); if (f.t >= 1) { f.p.copy(f.to); f.up = 0; const hard = 0.6 + 0.35 * car.speed; car.bobV -= 0.55 * hard; car.onStep?.(f.p, hard); } }
    if (up < 0.98 || busy) return;
    let best = null, bd = (car.speed > 0.08 ? 0.20 : 0.30) * K; const T0 = clamp((0.98 * SK) / (0.55 + (0.42 * car.speed) / SK), 0.40 * SK, 1.05 * SK);
    for (const f of F) { home(f, v, car.speed * T0 * 0.62); const d = Math.hypot(v.x - f.p.x, v.z - f.p.z) + Math.abs(wrap(car.yaw - f.yaw)) * 0.8 * K + (car.side === f.sg ? -0.16 : 0); if (d > bd) { bd = d; best = f; } }
    if (best) { best.from.copy(best.p); home(best, best.to, car.speed * T0 * 0.72); best.y0 = best.yaw; best.y1 = car.yaw; best.t = 0; best.T = T0; best.h = (0.30 + 0.12 * Math.min(car.speed, 2)) * K; car.side = best.sg; }
  }

  const LK = V(), EY = V(), EF = V(), one = V().set(1, 1, 1);
  /** what only the big one has: the face that looks down, the jaw, the glass eye, ribs that breathe and open, two doors */
  function parts(dt, t, tr) {
    car.jaw = damp(car.jaw, car.jawTo, 16, dt); car.ribs = damp(car.ribs, car.ribsTo, 1.6, dt); car.doors = damp(car.doors, car.doorsTo, 1.2, dt); const look = car.look ?? LK;
    B.torso.updateWorldMatrix(true, false); EF.copy(look).applyMatrix4(mB.copy(B.torso.matrixWorld).invert()).sub(v.subVectors(R.face, R.torso)); const py = clamp(Math.atan2(-EF.x, -EF.z), -0.4, 0.4) * car.lookK, pp = clamp(Math.atan2(EF.y, Math.hypot(EF.x, EF.z)), -0.62, 0.3) * car.lookK; car.nod = damp(car.nod, pp * 0.62, 2, dt); car.fy = damp(car.fy ?? 0, py * 0.6, 2, dt); B.face.quaternion.setFromEuler(eu.set(car.nod + 0.012 * noise(t * 17) * (tr + 0.2), car.fy, 0.05 * Math.sin(t * 0.37), 'YXZ'));
    B.jaw.quaternion.setFromAxisAngle(w.set(1, 0, 0), -0.55 * car.jaw); const sc = Math.floor(t * 1.3), jx = (Math.sin(sc * 91.7) * 0.5) * 0.12, jy = (Math.sin(sc * 47.3) * 0.5) * 0.10; B.eyeA.quaternion.setFromEuler(eu.set(clamp(pp - car.nod, -0.45, 0.45) + jy, clamp(py - car.fy, -0.55, 0.55) + jx, 0, 'YXZ'));
    const br = 0.030 * Math.sin(t * 0.9) + 0.02 * car.tremble * noise(t * 21), o = car.ribs * 1.25; B.ribsL.quaternion.setFromAxisAngle(UP, o + br); B.ribsR.quaternion.setFromAxisAngle(UP, -o - br * 0.8); const d = car.doors * 2.1 + 0.05 * Math.max(0, noise(t * 3)) * (car.doors < 0.02 ? 0.5 : 0); B.doorL.quaternion.setFromAxisAngle(UP, d); B.doorR.quaternion.setFromAxisAngle(UP, -d); B.pole.position.subVectors(R.pole, R.body).add(car.pole);
  }
  /** pieces that were pulled off: their bones no longer listen to the body */
  function fly(dt) {
    for (const f of Object.values(car.torn)) {
      const was = f.t; f.t = Math.min(1, f.t + dt / f.sec); const e = f.t * f.t * (3 - 2 * f.t); v.lerpVectors(f.from, f.to, e); v.y += f.up * 4 * f.t * (1 - f.t); f.q.setFromEuler(eu.set(f.spin.x * e, f.spin.y * e, f.spin.z * e)); mA.compose(v, f.q, one); mB.makeTranslation(-f.from.x, -f.from.y, -f.from.z); mA.multiply(mB);
      f.bones.forEach((b, i) => { B[b].matrixWorld.multiplyMatrices(mA, f.m0[i]); }); if (was < 1 && f.t >= 1) f.done?.();
    }
  }
  function update(dt, eye) {
    U.uT.value += dt; const t = U.uT.value; if (!car.on) return; dt = Math.min(dt, 0.05);
    // walk
    let sp = 0; if (car.goal) { v.subVectors(car.goal, car.pos).y = 0; const d = v.length(); if (d < 0.25) { car.goal = null; car.onArrive?.(); } else { const dy = wrap(yawTo(car.pos, car.goal) - car.yaw); car.yaw = wrap(car.yaw + clamp(dy, -car.turn * dt, car.turn * dt)); sp = car.want * smooth(1.3, 0.35, Math.abs(dy)); } } else if (car.face) { const dy = wrap(yawTo(car.pos, car.face) - car.yaw); if (Math.abs(dy) > 0.12) car.yaw = wrap(car.yaw + clamp(dy, -car.turn * dt, car.turn * dt)); }
    car.speed = damp(car.speed, sp, sp > car.speed ? 1.6 : 3, dt); if (car.speed > 0.01) { car.pos.x += Math.sin(car.yaw) * car.speed * dt; car.pos.z -= Math.cos(car.yaw) * car.speed * dt; if (car.solid) world.move(car.pos, 0, 0, car.radius, 2.5); } if (car.stand > 0.5) car.pos.y = damp(car.pos.y, ground(car.pos.x, car.pos.z), 4, dt); gait(dt);
    // the weight
    const [fl, fr] = F, up = car.stand, st = (fl.up - fr.up) * 0.5; car.bobV += (-car.bob * 95 - car.bobV * 9) * dt; car.bob += car.bobV * dt; car.sway = damp(car.sway, st * 0.34 * up, 5, dt); car.roll = damp(car.roll, st * 0.11 * up, 5, dt); car.lean = damp(car.lean, car.leanTo + 0.05 * car.speed, 3, dt); car.hunch = clamp(car.hunch, 0, 1);
    const tr = car.tremble, br = Math.sin(t * 0.9) * 0.012 * up; pBody.set(R.body.x + car.sway * K + tr * 0.02 * noise(t * 23), R.body.y + lerp(PLANTED, 0, up) - car.hunch * 0.62 * K + car.bob * 0.3 * K + br * K + tr * 0.012 * noise(t * 31 + 5), R.body.z + 0.10 * K * car.hunch + tr * 0.02 * noise(t * 27 + 9));
    qBody.setFromEuler(eu.set(-(car.lean * 0.25 + car.hunch * 0.10) + tr * 0.008 * noise(t * 19), 0, -car.roll * 0.5 + car.tilt, 'YXZ')); root.position.copy(car.pos); root.rotation.set(0, -car.yaw, 0); B.body.position.copy(pBody); B.body.quaternion.copy(qBody);
    if (eye) LK.copy(eye); toModel(EY, car.look ?? LK); const yw = Math.atan2(EY.x, -EY.z), tw = clamp(yw, -0.55, 0.55) * car.lookK * up; car.twist = damp(car.twist, tw, 1.8, dt);
    qTor.setFromEuler(eu.set(-(car.lean + car.hunch * 0.42) + 0.012 * Math.sin(t * 0.7), -car.twist, -car.roll + 0.02 * Math.sin(t * 0.53) * up, 'YXZ')); B.torso.quaternion.copy(qTor); pTor.subVectors(R.torso, R.body).applyQuaternion(qBody).add(pBody); qTor.premultiply(qBody);
    // the deck turns, the horses go up and down, their heads follow you all together
    car.spin = damp(car.spin, car.spinTo, 1.2, dt); car.deck += car.spin * dt; B.deck.quaternion.setFromAxisAngle(UP, -car.deck); car.heads = damp(car.heads, car.headsTo, 1.6, dt);
    for (let i = 0; i < 4; i++) { const h = B[`horse${i}`], b = B[`hhead${i}`]; h.position.subVectors(R[`horse${i}`], R.deck).y += (big ? 0.15 : 0.12) * Math.sin(car.deck * 2.1 + i * 1.7) - 0.02; h.scale.setScalar(car.riders ? 1 : 1e-4); const nk = B[`hneck${i}`]; if (car.heads > 0.002) { h.updateWorldMatrix(true, false); v.copy(car.look ?? LK).applyMatrix4(mB.copy(h.matrixWorld).invert()); const f = ((35 + i * 90 + 90) * Math.PI) / 180; const ya = wrap(Math.atan2(v.x, -v.z) - (Math.PI / 2 - f)), pi = clamp(Math.atan2(v.y - 0.3, Math.hypot(v.x, v.z)), -0.5, 0.35); const y_ = clamp(ya, -1.35, 1.35) * car.heads; const u_ = nk ? 0.5 : 1; a4.setFromAxisAngle(UP, -y_ * u_); a5.setFromAxisAngle(w.set(Math.sin(f), 0, Math.cos(f)), pi * car.heads * u_); b.quaternion.copy(a4).multiply(a5); nk?.quaternion.copy(b.quaternion); } else { b.quaternion.identity(); nk?.quaternion.identity(); } }
    // the wheel
    car.away = damp(car.away, car.awayTo, 1.5, dt); car.tyreA += dt * (0.06 + 0.5 * car.spin); B.tyre.quaternion.setFromEuler(eu.set(-0.10 * up, Math.PI * car.away + 0.16 * up, 0, 'YXZ')); a4.setFromAxisAngle(w.set(0, 0, 1), 0.09 * Math.sin(car.tyreA * 2)); B.tyre.quaternion.multiply(a4);
    // legs, arms
    for (const f of F) { const l = limb[`leg${f.s}`]; A.subVectors(R[l.a], R.body).applyQuaternion(qBody).add(pBody); toModel(T, f.p); T.y += R.footL.y; if (up < 0.98) { const b = clamp((up - 0.25) / 0.6); T.y = lerp(PLANTED - 0.1, T.y, b); T.x = lerp(f.sg * 0.62 * K, T.x, b); T.z = lerp(0.1 * K, T.z, b); } pole.set(f.sg * 0.45, 0.15, -1); solve(l, A, T, pole, qBody); B[l.c].quaternion.copy(qa.copy(l.qb).invert().multiply(a4.setFromAxisAngle(UP, -wrap(f.yaw - car.yaw)))); if (f.up > 0) B[l.c].quaternion.multiply(a4.setFromAxisAngle(w.set(1, 0, 0), -0.35 * f.up)); }
    for (const s of 'LR') {
      const h = H[s], l = limb[`arm${s}`]; h.k = damp(h.k, h.kTo, h.rate, dt); h.curl = damp(h.curl, h.curlTo, 5, dt); h.wrist = damp(h.wrist, h.wristTo, 5, dt); A.subVectors(R[l.a], R.torso).applyQuaternion(qTor).add(pTor); const other = s === 'L' ? fr : fl, sw = (other.up - (s === 'L' ? fl : fr).up) * 0.30 * Math.min(1, car.speed);
      const rh = R[l.c]; rest.set(rh.x + h.sg * (0.05 * Math.sin(t * 0.8 + h.sg) - 0.04) * K, rh.y - 0.02 + (-0.28 * car.hunch + 0.05 * Math.sin(t * 0.66 + h.sg * 2) + car.bob * 0.4) * K, rh.z + (0.07 - 0.4 * car.hunch - sw * 1.5 - 0.3 * car.lean) * K); if (up < 0.98) rest.lerp(w.set(h.sg * (s === 'R' ? 2.05 : 1.72) * K, (s === 'R' ? -0.25 : -0.22) * K, (s === 'R' ? 1.0 : -0.9) * K), 1 - up);
      if (h.k > 0.001 && h.at) { if (typeof h.at === 'function') h.at(h.aim); else h.aim.copy(h.at); toModel(T, h.aim); T.lerpVectors(rest, T, h.k); T.y += 0.35 * K * Math.sin(Math.PI * h.k) * (h.kTo ? 1 : 0.3); } else T.copy(rest);
      if (h.fresh) { h.p.copy(T); h.fresh = false; } h.p.x = damp(h.p.x, T.x, 9, dt); h.p.y = damp(h.p.y, T.y, 9, dt); h.p.z = damp(h.p.z, T.z, 9, dt); pole.set(h.sg * 0.9, 0.75, 0.55); solve(l, A, h.p, pole, qTor);
      B[l.c].quaternion.setFromEuler(eu.set(h.wrist + 0.06 * Math.sin(t * 1.1 + h.sg), 0, 0)); for (let k = 0; k < (big ? 5 : 4); k++) { const c = h.curl + 0.10 * Math.sin(t * (1.1 + k * 0.23) + k * 1.9 + h.sg) * (1 - h.k * 0.6); if (k === 4) { B[`f${s}4`].quaternion.setFromEuler(eu.set(-c * 0.25, h.sg * c * 0.5, h.sg * -c * 0.35)); B[`g${s}4`].quaternion.setFromEuler(eu.set(-c * 0.5, 0, h.sg * c * 0.4)); B[`t${s}4`].quaternion.setFromAxisAngle(w.set(1, 0, 0), -c * 0.7); continue; } B[`f${s}${k}`].quaternion.setFromAxisAngle(w.set(1, 0, 0), -c * 0.9); B[`g${s}${k}`].quaternion.setFromAxisAngle(w.set(1, 0, 0), -c * 1.2); if (big) B[`t${s}${k}`].quaternion.setFromAxisAngle(w.set(1, 0, 0), -c * 0.9); }
    }
    if (big) parts(dt, t, tr); kin?.hook?.(dt, t, { car, solve, limb, R, B, qTor, pTor, toModel, look: car.look ?? LK, tr });
    root.updateMatrixWorld(true); if (big || kin) fly(dt); dangle(dt);
    // eyes: where you are in the space of the wheel, the torch in their pupils
    car.open += clamp(car.openTo - car.open, -dt / car.openSec, dt / car.openSec); if (car.wave > -1) { car.wave += dt * 0.9; if (car.wave > 1.2) car.wave = -1; } U.uOpen.value = car.open; U.uWave.value = car.wave; U.uWetC.value = car.wet; U.uGust.value = car.gust; U.uVolt.value = car.volt = damp(car.volt, car.voltTo, car.voltTo > car.volt ? 14 : 2.5, dt); U.uBulb.value = car.bulbs = damp(car.bulbs, car.bulbsTo, 2, dt); U.uRun.value = car.run; U.uBelly.value = car.doors * (0.8 + 0.2 * Math.sin(t * 7.3) * Math.sin(t * 3.1));
    mB.copy(B.tyre.matrixWorld).invert(); U.uEyeT.value.copy(car.look ?? LK).applyMatrix4(mB).add(R.tyre); const pl = ctx.player; let sh = 0; if (pl && ctx.flags.torch) { B.tyre.getWorldPosition(v).sub(ctx.camera.position); const d = v.length(); v.divideScalar(d || 1); ctx.camera.getWorldDirection(w); sh = smooth(0.72, 0.97, v.dot(w)) * clamp(1.4 - d / 26) * 0.075; } U.uShine.value = damp(U.uShine.value, sh + 0.0012, 10, dt);
    B.torso.getWorldPosition(v); w.copy(v).y += 1.3 * K; mats.capsule(0, v, w, 1.15 * K, 0.8); B.shinL.getWorldPosition(v); mats.capsule(1, v, F[0].p, 0.30 * K, 0.6); B.shinR.getWorldPosition(v); mats.capsule(2, v, F[1].p, 0.30 * K, 0.6);
  }
  return car;
}

/** only its wheel with the hundred and four eyes: it lies flat above the pole on the platform (place `ride`, meta.pt.wheel) and looks down */
export async function createWheel(ctx, { size = 1.75, shadow = false } = {}) {
  const { assets, mats, scene } = ctx, g = await assets.glb('ridewheel'), root = new THREE.Group(), hub = new THREE.Group(), meshes = [], jobs = [], p = g.meta.joints.tyre, c = new THREE.Vector3(p[0], p[2], -p[1]); root.name = 'wheel'; root.visible = false; g.scene.traverse((o) => { if (o.isMesh) meshes.push(o); }); g.scene.position.copy(c).negate(); hub.add(g.scene); hub.rotation.x = -Math.PI / 2; hub.scale.setScalar(size); root.add(hub); scene.add(root); const qT = new THREE.Quaternion(), qS = new THREE.Quaternion(), dn = V().set(0, -1, 0), to = V();
  const U = { uT: { value: 0 }, uOpen: { value: 0 }, uWave: { value: -1 }, uShine: { value: 0 }, uWetC: { value: 0 }, uGust: { value: 0 }, uVolt: { value: 0 }, uBulb: { value: 0 }, uRun: { value: 0 }, uRing: { value: new THREE.Vector4(2.62, 5.86, 2.80, 3.36) }, uBelly: { value: 0 }, uQ: { value: new THREE.Vector4(0, 0, 0, 1) }, uEyeT: { value: V() } }, set = mats.lightSet(root, { h: -0.45, wrap: 0.30 });
  { const s = meshes[0].skeleton, b = s.bones.findIndex((o) => o.name === 'tyre'), e = s.boneInverses[b].elements; U.uQ.value.set(e[12] + c.x, e[13] + c.y, e[14] + c.z, e[0]); }
  const P = { iron: PAINT('0.42', 'vec3( 0.40, 0.30, 0.25 )'), caro_eye: EYES, caro_skin: SKIN, rubber: PLAIN };
  for (const m of meshes) { const n = m.material.name; m.name = n; m.material = mats.actor(n, set, { patch: { ...P[n], femissive: (P[n].femissive ?? '') + VOLT, uniforms: U, fout: '' }, key: `wheel_${n}` }); jobs.push(m.material.userData.ready); m.frustumCulled = false; m.castShadow = shadow; }
  await Promise.all(jobs); const inv = new THREE.Matrix4();
  const W = { root, set, U, open: 1, openTo: 1, rate: 1.2, volt: 0, voltTo: 0, wave: -1, spin: 0, a: 0, tilt: 0.62, bow: 0, show(on = true) { root.visible = on; set.on = on; return W; }, place(q) { root.position.copy(q); return W; }, ripple() { W.wave = 0; },
    update(dt, eye) { U.uT.value += dt; if (!root.visible) return; W.a += W.spin * dt; // it hangs in a ball joint and bows towards whoever it looks at
      to.copy(eye).sub(root.position).setY(0); const l = Math.min(1, to.length() / 2.5); W.bow = damp(W.bow, W.tilt * l, 1.6, dt); to.normalize().multiplyScalar(Math.sin(W.bow)).y = -Math.cos(W.bow); qT.setFromUnitVectors(dn, to.normalize()); root.quaternion.slerp(qT, 1 - Math.exp(-3 * dt)); hub.quaternion.setFromAxisAngle(v.set(1, 0, 0), -Math.PI / 2).premultiply(qS.setFromAxisAngle(v.set(0, 1, 0), W.a)); W.open += clamp(W.openTo - W.open, -dt * W.rate, dt * W.rate); U.uOpen.value = W.open; if (W.wave >= 0) { W.wave += dt * 1.6; if (W.wave > 1.2) W.wave = -1; } U.uWave.value = W.wave; W.volt = damp(W.volt, W.voltTo, W.voltTo > W.volt ? 14 : 2.5, dt); U.uVolt.value = W.volt; root.updateMatrixWorld(true); U.uEyeT.value.copy(eye).applyMatrix4(inv.copy(g.scene.matrixWorld).invert()); },
    free() { scene.remove(root); set.dispose(); for (const m of meshes) { m.geometry.dispose(); m.material.dispose(); } } };
  return W;
}
