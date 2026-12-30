// Arms that reach out of the dark: a hundred children in the wardrobes, the old guests under the bed. One arm, drawn many times; elbow, wrist and fingers move in the shader, every arm by itself, and all of them after you.
import * as THREE from 'three';
import { clamp, damp, rand } from '../core/space.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), X = V(), Y = V(), Z = V(), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), qr = new THREE.Quaternion(), S = V(), MAT = { c: ['reachc'], g: ['reachg', 'suit', 'linen'] };
const PARS = `attribute vec3 _clw; attribute vec3 _seg; attribute vec4 iR; uniform vec4 uQ, uA; uniform vec3 uAim, uLen; varying vec2 vAl;
mat3 rR( vec2 a ) { float p = sin( a.x ), c = cos( a.x ), s = sin( a.y ), d = cos( a.y ); return mat3( d, 0., - s, s * p, c, d * p, s * c, - p, d * c ); }`;
/** the arm points along -z. uA: x how far they are out, y how much they grasp, z time, w how much they turn to uAim */
const BEGIN = `{ float sd = iR.x, t = uA.z * iR.z + sd * 37., k = smoothstep( 0., 1., clamp( uA.x * 1.6 - iR.y, 0., 1. ) ), gr = clamp( .42 + .75 * sin( t * 3.3 + 2. * sin( t * .7 ) ), 0., 1. ) * uA.y; vec3 p = position * uQ.w + uQ.xyz + _clw * .1 * gr, n = objectNormal, C;
  vec3 L = transpose( mat3( instanceMatrix ) ) * ( uAim - instanceMatrix[ 3 ].xyz ); float f = max( .25 * length( L ), - L.z ); vec2 a = clamp( vec2( atan( L.y, f ), - atan( L.x, f ) ), -.85, .85 ) * uA.w;
  mat3 R = rR( ( vec2( .32 * sin( t * 2.9 + 1. ) - .30 * gr, .30 * sin( t * 2.3 + 2.4 ) ) + a * .25 ) * _seg.y ); C = vec3( 0., 0., - uLen.y ); p = C + R * ( p - C ); n = R * n;
  R = rR( ( vec2( .30 * sin( t * 1.45 + 3. ) - .10, .34 * sin( t * 1.75 + 4. ) ) + a * .45 ) * _seg.x ); C = vec3( 0., 0., - uLen.x ); p = C + R * ( p - C ); n = R * n;
  R = rR( vec2( .10 * sin( t * 1.1 + 5. ), .12 * sin( t * .9 + 6. ) ) + a * .45 ); p = R * p; n = R * n; p.z += uLen.z * ( 1.04 - k * ( .90 + .10 * sin( t * 1.9 + 7. ) ) ); transformed = p; vNormal = normalize( normalMatrix * ( mat3( instanceMatrix ) * n ) ); vAl = vec2( _seg.z, iR.w ); }`;

/** places for n arms in an opening: middle, half axes (Vector3) to the right and up, and the way out */
export function opening(mid, right, up, out, n, { wild = 0.5, scale = [0.9, 1.12] } = {}) {
  const L = [], w = right.length() * 2, h = up.length() * 2; let gap = Math.sqrt((w * h) / n) * 0.85; for (let i = 0, t = 0; i < n && t < 4000; t++) { if (t % 200 === 199) gap *= 0.9; const a = rand() * 2 - 1, b = rand() * 2 - 1, p = mid.clone().addScaledVector(right, a).addScaledVector(up, b); if (L.some((o) => o.p.distanceTo(p) < gap)) continue; L.push({ p, d: out.clone().normalize().addScaledVector(right, ((rand() - 0.5) * wild - a * 0.10) / (w / 2)).addScaledVector(up, ((rand() - 0.5) * wild - b * 0.10) / (h / 2)).normalize(), r: (rand() - 0.5) * 2.6, s: scale[0] + rand() * (scale[1] - scale[0]) }); i++; } return L;
}
/** A.out 0..1 (A.k follows it, A.speed), A.grab, A.aim (a point they turn to, or null), A.pace of their movements. list: [{ p shoulder, d direction, r roll, s size }] */
export async function createReach(ctx, s, { kind = 'c', list, tint = null, lo = ctx.q.phone } = {}) {
  const { assets, mats, scene } = ctx, G = await assets.glb('reach'), M = G.meta?.['arm_' + kind] ?? (await (await fetch('m/reach.json')).json())['arm_' + kind], node = G.nodes.get('arm_' + kind + (lo ? '_lo' : '')), n = list.length, grp = new THREE.Group(), box = new THREE.Box3(), I = [], jobs = []; for (const o of list) box.expandByPoint(o.p); box.getCenter(grp.position); scene.add(grp); grp.updateMatrixWorld();
  const set = mats.lightSet(grp, { h: 0, wrap: 0.22 }), U = { uA: { value: new THREE.Vector4(0, 1, 0, 1) }, uAim: { value: V(0, 1, 0) }, uLen: { value: V(M.elbow, M.wrist, M.tip) } }, ball = new THREE.Sphere(V(), box.getSize(S).length() / 2 + M.tip * 1.25), R = new Float32Array(n * 4), D = [];
  list.forEach((o, i) => { R.set([rand(), rand() * 0.6, 0.75 + rand() * 0.6, 0.70 + rand() * 0.38], i * 4); Z.copy(o.d).negate(); X.crossVectors(Math.abs(Z.y) > 0.95 ? Y.set(1, 0, 0) : Y.set(0, 1, 0), Z).normalize(); Y.crossVectors(Z, X); q.setFromRotationMatrix(m4.makeBasis(X, Y, Z)).multiply(qr.setFromAxisAngle(S.set(0, 0, 1), o.r ?? 0)); D.push(new THREE.Matrix4().compose(V().subVectors(o.p, grp.position), q, V(1, 1, 1).multiplyScalar(o.s ?? 1))); });
  node.updateMatrixWorld(true); node.traverse((o) => {
    if (!o.isMesh) return; const nm = o.material.name, g = o.geometry.clone(), e = o.matrixWorld.elements, uQ = { value: new THREE.Vector4(e[12], e[13], e[14], e[0]) }; g.setAttribute('iR', new THREE.InstancedBufferAttribute(R, 4));
    const m = mats.actor(nm, set, { patch: { uniforms: { ...U, uQ }, vpars: PARS, vbegin: BEGIN, fpars: 'varying vec2 vAl;', fcolor: 'diffuseColor.rgb *= vAl.y;', /* the dark they come from */ fout: 'outgoingLight *= smoothstep( .06, .52, vAl.x );' }, key: 'reach', side: kind === 'g' ? THREE.DoubleSide : THREE.FrontSide }); jobs.push(m.userData.ready); if (nm.startsWith('reach')) m.color.setRGB(...(tint ?? [0.82, 0.84, 0.86])); const im = new THREE.InstancedMesh(g, m, n); D.forEach((d, i) => im.setMatrixAt(i, d)); im.boundingSphere = ball; im.receiveShadow = true; im.castShadow = false; grp.add(im); I.push(im);
  }); await Promise.all(jobs);
  const A = { group: grp, set, list, out: 0, k: 0, speed: 1.4, grab: 1, aim: null, turn: 1, pace: 1, t: rand() * 50, big: 0.2, get on() { return grp.visible; }, get pos() { return grp.position; },
    update(dt) { A.k = A.out > A.k ? Math.min(A.out, A.k + dt * A.speed) : Math.max(A.out, A.k - dt * A.speed * 1.6); A.t += dt * A.pace; const u = U.uA.value; grp.visible = set.on = A.k > 0.001; u.set(A.k, damp(u.y, A.grab, 5, dt), A.t, damp(u.w, A.aim ? A.turn : 0, 4, dt)); if (A.aim) U.uAim.value.lerp(S.subVectors(A.aim, grp.position), 1 - Math.exp(-dt * 6)); },
    dispose() { scene.remove(grp); set.dispose?.(); for (const im of I) { im.geometry.dispose(); im.material.dispose(); im.dispose(); } } };
  A.update(0); s?.keep?.(() => A.dispose()); void clamp; return A;
}
