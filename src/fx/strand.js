// Wool in the air: a thread from a to b that hangs a little. The tube is bent in the shader, so it costs three numbers a frame.
import * as THREE from 'three';
import { PLY } from '../actors/guest.js';

const tube = (n, m) => { const g = new THREE.BufferGeometry(), p = [], u = [], ix = []; for (let i = 0; i <= n; i++) for (let j = 0; j <= m; j++) { const a = j / m * 6.2832; p.push(Math.cos(a), Math.sin(a), 0); u.push(i / n, j / m); if (i < n && j < m) { const k = i * (m + 1) + j; ix.push(k, k + 1, k + m + 1, k + 1, k + m + 2, k + m + 1); } } g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); g.setIndex(ix); return g; };
/** n threads. T.set(i, a, b, sag, bow): from a to b (world), hanging `sag` metres, pushed aside by the vector bow. r = radius */
export function createStrands(ctx, n, { r = 0.0013, seg = 20, h = 0, color = 0x9c0a0a } = {}) {
  const geo = tube(seg, 5), holder = new THREE.Object3D(), set = ctx.mats.lightSet(holder, { h, wrap: 0.6 }), box = new THREE.Group(), L = []; ctx.scene.add(holder, box); set.on = false; box.visible = false;
  for (let i = 0; i < n; i++) {
    const U = { uA: { value: new THREE.Vector3() }, uB: { value: new THREE.Vector3() }, uM: { value: new THREE.Vector3() }, uW: { value: new THREE.Vector4(r, 0, i * 7.7, 0) } };
    const mat = ctx.mats.actor({ color, roughness: 0.95, metalness: 0 }, set, { key: 'strand', patch: { uniforms: U, vpars: 'uniform vec3 uA, uB, uM; uniform vec4 uW;', vbegin: '{ float t = uv.x, s = 1. - t; vec3 c = uM * 2. - ( uA + uB ) * .5, p = uA * s * s + c * 2. * s * t + uB * t * t, d = normalize( ( c - uA ) * s + ( uB - c ) * t + vec3( 1e-5 ) ), e = normalize( cross( d, abs( d.y ) > .95 ? vec3( 1., 0., 0. ) : vec3( 0., 1., 0. ) ) ), f = cross( e, d ); float w = s * t * 4.; p += ( e * sin( t * 17. + uW.z ) + f * cos( t * 13. + uW.z * 1.7 ) ) * .004 * w + ( e * sin( uW.w * 21. + t * 9. ) ) * uW.y * w; vec3 q = e * position.x + f * position.y; transformed = p + q * uW.x; vNormal = normalize( normalMatrix * q ); }', fcolor: PLY, femissive: 'totalEmissiveRadiance += vec3( 0.0030, 0.0002, 0.0002 );' } });
    const m = new THREE.Mesh(geo, mat); m.frustumCulled = false; m.castShadow = false; m.receiveShadow = true; m.name = 'strand'; box.add(m); L.push({ m, U });
  }
  const T = {
    group: box, light: set, list: L, get on() { return box.visible; }, show(on = true) { box.visible = set.on = on; return T; }, one(i, on) { L[i].m.visible = on; },
    set(i, a, b, sag = 0.03, bow = null) { const u = L[i].U; u.uA.value.copy(a); u.uB.value.copy(b); u.uM.value.addVectors(a, b).multiplyScalar(0.5); u.uM.value.y -= sag; if (bow) u.uM.value.add(bow); holder.position.copy(u.uM.value); }, /** trembles by so many metres */ shiver(i, k) { L[i].U.uW.value.y = k; },
    update(dt) { for (const l of L) l.U.uW.value.w += dt; }, dispose() { ctx.scene.remove(holder, box); geo.dispose(); for (const l of L) l.m.material.dispose(); set.dispose(); },
  };
  return T;
}
