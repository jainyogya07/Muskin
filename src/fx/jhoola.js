// The things of the third loop: a pram that follows, a hand one year old, a child on the swing, a broken umbrella, a red cycle, and small feet that shine.
import * as THREE from 'three';
import { NOISE } from '../actors/walker.js';
import { clamp, damp, rad, wrap, v3 } from '../core/space.js';

const VP = 'attribute vec4 color; varying vec4 vC; varying vec3 vR;', VB = 'vC = color; vR = position;';
const LOOK = (u = '', v = '', c = '') => ({ vpars: VP + u, vbegin: VB + v, fpars: 'varying vec4 vC; varying vec3 vR; uniform float uWetC;' + NOISE, fcolor: `{ diffuseColor.rgb *= vC.rgb * vC.rgb * mix( 0.12, 1.0, vC.a ) * ( 1.0 - 0.45 * uWetC ) * ( 0.80 + 0.34 * fN( vR * 9.0 ) ); ${c} }`, frough: 'roughnessFactor = mix( roughnessFactor, 0.34, uWetC * ( 0.35 + 0.5 * fN( vR * 16.0 ) ) );' });
/** what moves under the sheet: two round things */
const SHEET = LOOK('uniform vec4 uB1, uB2;', '{ float a = length( position.xz - uB1.xy ), b = length( position.xz - uB2.xy ), t = smoothstep( 0.35, 0.8, normal.y ); transformed.y += t * ( uB1.z * exp( - a * a / ( uB1.w * uB1.w ) ) + uB2.z * exp( - b * b / ( uB2.w * uB2.w ) ) ); }');
const GRIP = LOOK('attribute vec3 _grip; uniform float uGrip, uCold;', 'transformed += _grip * 0.125 * uGrip;', 'float ti = smoothstep( 0.075, 0.108, - vR.z ), mo = fN( vR * 95.0 ) * 0.6 + fN( vR * 260.0 ) * 0.4, ve = smoothstep( 0.07, 0.0, abs( fN( vR * vec3( 70.0, 70.0, 26.0 ) ) - 0.5 ) ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.20, 0.235, 0.29 ) * vC.a, 0.62 ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.09, 0.075, 0.13 ), 0.6 * ti ); diffuseColor.rgb *= 0.62 + 0.62 * mo; diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.07, 0.08, 0.13 ), 0.30 * ve ); diffuseColor.rgb *= smoothstep( 0.056, 0.012, vR.z );');

/** make(): each call builds one thing out of jhoola.glb. All of them have {root, set, place(p, yaw), show(on), wet, dispose()} */
export async function createJhoola(ctx, s) {
  const { assets, mats, scene } = ctx, g = await assets.glb('jhoola'), jobs = [], all = [], shadow = !ctx.q.phone;
  function thing(names, { h = 0.5, wrap: w = 0.08, patch = {}, uniforms = {}, big = 0.1 } = {}) {
    const root = new THREE.Group(), U = { uWetC: { value: 0 }, ...uniforms }, set = mats.lightSet(root, { h, wrap: w }), nodes = {}, made = []; root.visible = false; scene.add(root);
    for (const n of names) { const src = g.nodes.get(n); if (!src) { console.warn('jhoola: no', n); continue; } const o = src.clone(true), pv = g.meta?.piv?.[n]; if (pv) o.position.set(...pv); nodes[n] = o; root.add(o); o.traverse((m) => { if (!m.isMesh) return; const k = m.material.name, p = patch[`${n}:${k}`] ?? patch[n] ?? LOOK(); m.material = mats.actor(k, set, { patch: { ...p, uniforms: U, fout: k === 'kidhair' ? 'outgoingLight -= ( reflectedLight.directSpecular * 0.93 + reflectedLight.indirectSpecular * 0.90 );' : 'outgoingLight -= ( reflectedLight.directSpecular * 0.60 + reflectedLight.indirectSpecular * 0.70 );' }, key: `jh_${patch[n] ? n : ''}_${k}` }); jobs.push(m.material.userData.ready); m.castShadow = shadow; m.receiveShadow = true; made.push(m); }); }
    const T = { root, set, nodes, U, big, pos: root.position, get on() { return root.visible; }, get wet() { return U.uWetC.value; }, set wet(v) { U.uWetC.value = v; }, show(on = true) { root.visible = on; set.on = on; set.fresh = true; return T; }, place(p, yaw) { root.position.copy(p); if (yaw != null) root.rotation.y = -yaw; set.fresh = true; return T; }, dispose() { root.parent?.remove(root); for (const m of made) m.material.dispose(); set.dispose(); } }; set.on = false; all.push(T); (ctx.close ??= []).push(T); return T;
  }
  const J = {
    ready: () => Promise.all(jobs), thing, dispose() { for (const t of all) t.dispose(); ctx.close = (ctx.close ?? []).filter((t) => !all.includes(t)); },
    /** front looks along yaw; the handle is behind it. roll(m) turns the wheels, one of them is bent and squeaks */
    pram() {
      const b1 = new THREE.Vector4(0, 0, 0, 0.07), b2 = new THREE.Vector4(0, 0, 0, 0.07), T = thing(['pram', 'wheel_0', 'wheel_1', 'wheel_2', 'wheel_3', 'blanket', 'band'], { h: 0.6, patch: { blanket: SHEET }, uniforms: { uB1: { value: b1 }, uB2: { value: b2 } } }), W = [0, 1, 2, 3].map((i) => T.nodes['wheel_' + i]), R = [0.30, 0.30, 0.255, 0.255]; let d = 0;
      T.b1 = b1; T.b2 = b2; T.vel = 0; T.yaw = 0; T.onSqueak = null; const body = [T.nodes.pram, T.nodes.blanket, T.nodes.band]; let shake = 0;
      T.roll = (m) => { d += m; W.forEach((w, i) => { w.rotation.x = -d / R[i]; if (i === 1) { w.rotation.z = 0.09 * Math.sin(d / R[i]); w.rotation.y = 0.10 * Math.sin(d / R[i] + 1.2); } }); };
      T.jolt = (k = 1) => { shake = Math.max(shake, k); };
      T.update = (dt) => { shake = damp(shake, 0, 3.5, dt); const q = d / 0.30, z = 0.0035 * Math.sin(q) * clamp(Math.abs(T.vel) * 3) + shake * 0.012 * Math.sin(ctx.clock.t * 41), y = shake * 0.006 * Math.sin(ctx.clock.t * 57); for (const b of body) { b.rotation.z = z; b.position.y = y; } };
      return T;
    },
    /** wrist at the origin, fingers along -z (north) when not turned */
    tiny() { const T = thing(['tiny'], { h: 0.02, wrap: 0.35, patch: { tiny: GRIP }, uniforms: { uGrip: { value: 0 }, uCold: { value: 1 } } }); T.nodes.tiny.traverse((m) => { if (m.isMesh) m.frustumCulled = false; }); Object.defineProperty(T, 'grip', { get: () => T.U.uGrip.value, set: (v) => { T.U.uGrip.value = v; } }); return T; },
    brolly() { return thing(['brolly'], { h: 0.7, wrap: 0.25 }); },
    cycle() { return thing(['cycle'], { h: 0.4 }); },
    /** the child: origin = middle of the seat. Never shows a face: head(yaw) turns away from the eye */
    kid() { const T = thing(['kid', 'kid_head'], { h: 0.35, wrap: 0.16 }); T.head = T.nodes.kid_head; T.h0 = T.head.rotation.clone(); return T; },
    /** small wet feet that shine: walk(points, {stride, at}) lays them, k of the way is lit */
    prints: (o) => createPrints(ctx, s, o),
  };
  s.keep(() => J.dispose()); return J;
}

/** the swing with the child on it. He is always turned away; he turns round only while nobody can see it */
export function seatKid(ctx, s, kid, swing, { a = 0.42, w = 2.02, drop = -2.0, sound = true, side = 1 } = {}) {
  const K = { kid, on: true, a, aTo: a, w, t: 0, side, push: 0, turnHead: 0, onTurn: null }, seat = new THREE.Object3D(), p = new THREE.Vector3(), f = new THREE.Vector3(); kid.pos = p; kid.big = -0.35; seat.position.y = drop; swing.add(seat); seat.add(kid.root); kid.root.position.set(0, 0, 0); kid.root.rotation.set(0, side > 0 ? 0 : Math.PI, 0); let half = 0, ph = 0;
  s.loop((dt) => {
    if (!K.on) return; K.a = damp(K.a, K.aTo, 0.7, dt); K.push = damp(K.push, 0, 0.35, dt); ph += K.w * dt; swing.rotation.x = Math.sin(ph) * (K.a + K.push); const h = Math.floor(ph / Math.PI); if (h !== half) { half = h; if (sound) ctx.audio?.play?.('swing', { at: swing, v: 1.5 * clamp((K.a + K.push) * 2.6), rate: h % 2 ? 1 : 0.94 }); }
    seat.getWorldPosition(p); const cam = ctx.camera; cam.getWorldDirection(f); const dx = cam.position.x - p.x, dz = cam.position.z - p.z, l = Math.hypot(dx, dz), seen = -(dx * f.x + dz * f.z) / Math.max(l, 0.01) > Math.cos(rad(cam.fov * 0.5 * Math.max(1, cam.aspect * 0.8) + 10)); K.dist = l;
    // side = 1: he looks to -z (north). The eye must be on the other side
    const want = dz > 0 ? 1 : -1; if (want !== K.side && !seen && Math.abs(dz) > 0.2) { K.side = want; kid.root.rotation.y = want > 0 ? 0 : Math.PI; } K.front = want !== K.side && Math.abs(dz) > 0.35;
    // the head keeps the back of the hair to the eye
    const e = Math.atan2(dx, dz), my = K.side > 0 ? 0 : Math.PI, off = wrap(e - my); K.turnHead = damp(K.turnHead, clamp(off * 0.55, -0.75, 0.75), 3, dt); kid.head.rotation.y = kid.h0.y + K.turnHead; kid.head.rotation.x = kid.h0.x - swing.rotation.x * 0.35 * K.side;
  });
  K.free = () => { K.on = false; kid.show(false); seat.parent?.remove(seat); }; s.keep(() => { seat.parent?.remove(seat); swing.rotation.x = 0; }); return K;
}

/** bare feet of a child of seven, cold blue: the only light in the game that tells the truth */
export function createPrints(ctx, s, { max = 90, size = 0.19, power = 1 } = {}) {
  const geo = new THREE.InstancedBufferGeometry(), q = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2); geo.index = q.index; geo.setAttribute('position', q.attributes.position); geo.setAttribute('uv', q.attributes.uv); const A = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4), B = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4); A.setUsage(THREE.DynamicDrawUsage); B.setUsage(THREE.DynamicDrawUsage); geo.setAttribute('aP', A); geo.setAttribute('aT', B); geo.instanceCount = 0;
  const u = { uT: { value: 0 }, uK: { value: power }, uS: { value: size } }, m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: u, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4,
    vertexShader: 'attribute vec4 aP, aT; uniform float uT, uS; varying vec2 vU; varying float vK, vD; void main(){ float c = cos( aP.w ), s = sin( aP.w ); vec3 p = position; p.x *= aT.z * 2.1; p.z *= 2.6; p.xz = vec2( c * p.x - s * p.z, s * p.x + c * p.z ) * uS; vec4 w = vec4( p + aP.xyz, 1. ); vU = ( uv - .5 ) * vec2( 2.1, 2.6 ); float t = uT - aT.x; vK = smoothstep( 0., .16, t ) * smoothstep( aT.y, aT.y * .45, t ); vK *= 1. + 1.6 * exp( - t * 5. ); vec4 q = viewMatrix * w; vD = - q.z; gl_Position = projectionMatrix * q; }',
    fragmentShader: 'varying vec2 vU; varying float vK, vD; uniform float uK; float el( vec2 p, vec2 c, vec2 r ){ return ( length( ( p - c ) / r ) - 1. ) * min( r.x, r.y ); } void main(){ if ( vK < .002 ) discard; vec2 p = vU; float d = el( p, vec2( .02, .16 ), vec2( .185, .20 ) ); d = min( d, el( p, vec2( .06, - .10 ), vec2( .105, .24 ) ) ); d = min( d, el( p, vec2( .0, - .33 ), vec2( .135, .145 ) ) ); d = min( d, el( p, vec2( - .145, .435 ), vec2( .072, .090 ) ) ); d = min( d, el( p, vec2( - .035, .465 ), vec2( .046, .062 ) ) ); d = min( d, el( p, vec2( .055, .445 ), vec2( .043, .056 ) ) ); d = min( d, el( p, vec2( .130, .405 ), vec2( .038, .050 ) ) ); d = min( d, el( p, vec2( .190, .345 ), vec2( .034, .044 ) ) ); float a = smoothstep( .018, - .03, d ), h = exp( - max( d, 0. ) * 7.5 ); vec3 c = vec3( .30, .58, 1. ) * ( a * .55 + h * .16 ) * vK * uK * .20 / ( 1. + vD * .035 ); gl_FragColor = vec4( c * smoothstep( 1.3, .9, length( p ) ), 1. ); }' });
  const mesh = new THREE.Mesh(geo, m); mesh.frustumCulled = false; mesh.renderOrder = 6; ctx.scene.add(mesh); let n = 0;
  const F = { mesh, u, get t() { return u.uT.value; }, clear() { n = 0; geo.instanceCount = 0; },
    /** one foot: place, direction, when (from now), life, side */
    foot(x, y, z, yaw, wait = 0, life = 6, side = 1) { const i = n % max; n++; A.setXYZW(i, x, y, z, yaw); B.setXYZW(i, u.uT.value + wait, life, side, 0); A.needsUpdate = B.needsUpdate = true; geo.instanceCount = Math.min(n, max); },
    /** feet along points [[x, y], …] (house numbers). speed m/s, returns seconds */
    walk(pts, { stride = 0.42, speed = 4.5, life = 6, wait = 0, len = Infinity, on = null, lift = 0.03 } = {}) { let d = 0, next = 0.1, k = 0; for (let i = 1; i < pts.length && d < len; i++) { const [ax, ay] = pts[i - 1], [bx, by] = pts[i], l = Math.hypot(bx - ax, by - ay); if (l < 1e-4) continue; const ux = (bx - ax) / l, uy = (by - ay) / l; while (next < d + l && next < len) { const q = next - d, sd = k++ % 2 ? 1 : -1, x = ax + ux * q + uy * 0.075 * sd, y = ay + uy * q - ux * 0.075 * sd, f = ctx.world.floor(x, -y, ctx.player.pos.y + 0.6); F.foot(x, (f?.ok ? f.y : ctx.player.pos.y) + lift, -y, Math.atan2(ux, uy) + sd * 0.10, wait + next / speed, life, sd); on?.(x, y, wait + next / speed); next += stride; } d += l; } return wait + d / speed; },
    update(dt) { u.uT.value += dt; }, dispose() { ctx.scene.remove(mesh); geo.dispose(); m.dispose(); } };
  s.loop((dt) => F.update(dt)); s.keep(F); return F;
}
export { v3 };
