// The Kaanta: a brass hook on a chain. Links hang in a curve between two points; and the red wool thread on the floor.
import * as THREE from 'three';
import { clamp, noise } from '../core/space.js';
const a = new THREE.Vector3(), b = new THREE.Vector3(), d = new THREE.Vector3(), q = new THREE.Quaternion(), r = new THREE.Quaternion(), m = new THREE.Matrix4(), one = new THREE.Vector3(1, 1, 1), DN = new THREE.Vector3(0, -1, 0), Y = new THREE.Vector3(0, 1, 0);
export async function createChain(ctx, { max = 150 } = {}) {
  const g = await ctx.assets.glb('weapons'), { mats, scene } = ctx, holder = new THREE.Object3D(); scene.add(holder); const set = mats.lightSet(holder, { h: 0, wrap: 0.1 }); let geo = null; g.nodes.get('link').traverse((o) => { if (o.isMesh) geo = o.geometry; });
  const mat = mats.actor('brass', set, { key: 'chain' }), mesh = new THREE.InstancedMesh(geo, mat, max); mesh.count = 0; mesh.frustumCulled = false; mesh.castShadow = true; scene.add(mesh); const hook = g.nodes.get('hook').clone(true); hook.traverse((o) => { if (o.isMesh) { o.material = mats.actor('brass', set, { key: 'chain' }); o.castShadow = true; } }); scene.add(hook); const local = new THREE.Matrix4(); g.nodes.get('link').updateMatrix(); await mat.userData.ready; const STEP = 0.031, c = { a: new THREE.Vector3(), b: new THREE.Vector3(), slack: 0, on: false, hook, mesh, shake: 0, cut: 0 };
  c.show = (on) => { c.on = on; mesh.visible = hook.visible = set.on = on; c.cut = 0; }; c.show(false);
  /** distance from a line eye -> eye + fwd * reach to the chain, null when it is out of reach */
  c.near = (eye, fwd, reach) => { let best = 1e9; for (let i = 0; i <= 14; i++) { curve(i / 14, a); d.subVectors(a, eye); const t = d.dot(fwd); if (t < 0.1 || t > reach + 0.3) continue; const y = d.y - fwd.y * t; d.addScaledVector(fwd, -t); d.y *= 0.35; best = Math.min(best, d.length() + t * 0.0); void y; } return best < 0.55 ? 0.3 : null; };
  function curve(t, o) { return o.lerpVectors(c.a, c.b, t).setY(c.a.y + (c.b.y - c.a.y) * t - 4 * t * (1 - t) * c.slack); }
  c.mid = (o) => curve(0.5, o);
  c.update = (dt, t) => {
    if (!c.on) return; const L = c.a.distanceTo(c.b), n = Math.min(max, Math.floor((L + c.slack * 0.8) / STEP)); holder.position.copy(c.b).lerp(c.a, 0.4); c.shake = Math.max(0, c.shake - dt * 2); mesh.count = n; curve(0, a); const len = c.cut ? 0.35 : 1;
    for (let i = 0; i < n; i++) { const k = (i + 1) / n; if (c.cut && Math.abs(k - c.cut) > 0.5) break; curve(k * len + (c.cut ? 1 - len : 0), b); if (c.shake) b.y += noise(k * 9 + (t ?? 0) * 40) * 0.05 * c.shake * Math.sin(k * 3.14); d.subVectors(b, a); if (d.lengthSq() < 1e-8) d.set(0, -1, 0); q.setFromUnitVectors(Y, d.normalize()); if (i & 1) q.multiply(r.setFromAxisAngle(Y, Math.PI / 2)); m.compose(a.add(b).multiplyScalar(0.5), q, one); mesh.setMatrixAt(i, m); a.copy(b); } mesh.instanceMatrix.needsUpdate = true;
    hook.position.copy(c.b); d.subVectors(c.b, c.a).normalize(); hook.quaternion.setFromUnitVectors(DN, d);
  };
  c.dispose = () => { scene.remove(mesh, hook, holder); mesh.dispose(); set.dispose(); }; return c;
}

/** red wool from place to place on the floor: points [[x, y]…] in house numbers, a point may have a height. pull 0..1: somebody at the other end draws it in, it trembles and runs along itself */
export function createThread(ctx, pts, { r = 0.0042, h = 0.5 } = {}) {
  const v = pts.map((p) => new THREE.Vector3(p[0], p[2] ?? 0.016, -p[1])), curve = new THREE.CatmullRomCurve3(v, false, 'centripetal'), len = curve.getLength(), n = Math.ceil(len * 9), P = []; for (let i = 0; i <= n; i++) { const p = curve.getPoint(i / n); if (p.y < 0.1) { p.x += noise(i * 0.35) * 0.05; p.z += noise(i * 0.31 + 40) * 0.05; } P.push(p); }
  const U = { uPull: { value: 0 }, uRun: { value: 0 }, uThT: { value: 0 }, uLen: { value: len } }, way = new THREE.CatmullRomCurve3(P), geo = new THREE.TubeGeometry(way, n * 2, r, 5), holder = new THREE.Object3D(); holder.position.copy(v[Math.floor(v.length / 2)]); ctx.scene.add(holder);
  const set = ctx.mats.lightSet(holder, { h, wrap: 0.6 }), mat = ctx.mats.actor({ color: 0x9c0a0a, roughness: 0.9, metalness: 0 }, set, { key: 'wool', patch: { uniforms: U, vpars: 'uniform float uPull, uThT, uLen; varying float vTh;', vbegin: 'vTh = uv.x * uLen; { float w = uPull * smoothstep( 0.0, 0.03, uv.x ) * smoothstep( 1.0, 0.97, uv.x ); transformed.y += w * 0.030 * ( 0.5 + 0.5 * sin( vTh * 5.1 - uThT * 11.0 ) ); transformed.x += w * 0.014 * sin( vTh * 7.7 + uThT * 23.0 ); transformed.z += w * 0.014 * sin( vTh * 6.3 - uThT * 27.0 ); }', fpars: 'uniform float uRun; varying float vTh;', fcolor: 'diffuseColor.rgb *= 0.62 + 0.62 * smoothstep( 0.2, 0.8, abs( fract( ( vTh - uRun ) * 85.0 ) - 0.5 ) * 2.0 );', femissive: 'totalEmissiveRadiance += vec3( 0.010, 0.0006, 0.0006 );' } }), mesh = new THREE.Mesh(geo, mat); ctx.scene.add(mesh); let to = 0;
  return { mesh, U, way, len, /** run metres along itself */ run: 0, pull(k) { to = k; }, show(on) { mesh.visible = set.on = on; }, update(dt) { U.uThT.value += dt; const w = U.uPull.value += (to - U.uPull.value) * Math.min(1, dt * 9); U.uRun.value += dt * w * 0.9; }, dispose() { ctx.scene.remove(mesh, holder); geo.dispose(); mat.dispose(); set.dispose(); } };
}
