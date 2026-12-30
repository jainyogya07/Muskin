// Lightning one can stand beside. strike(a, b): a crooked line between two points with side roads, a new one every few hundredths. web(p, R): the same fire runs over wet ground like a spider's web (the ground shader draws it, materials.js mWeb).
import * as THREE from 'three';
import { clamp, rand } from '../core/space.js';

const N = 34, V = () => new THREE.Vector3();
export function createBolts(ctx, { max = 10 } = {}) {
  const geo = new THREE.BufferGeometry(), nv = max * N * 2, P = new Float32Array(nv * 3), Q = new Float32Array(nv * 3), S = new Float32Array(nv * 4), I = []; for (let b = 0; b < max; b++) for (let i = 0; i < N - 1; i++) { const o = (b * N + i) * 2; I.push(o, o + 1, o + 2, o + 1, o + 3, o + 2); }
  const at = (n, a, k) => { const x = new THREE.BufferAttribute(a, k); x.setUsage(THREE.DynamicDrawUsage); geo.setAttribute(n, x); return x; }, aP = at('position', P, 3), aQ = at('dir', Q, 3), aS = at('side', S, 4); geo.setIndex(I);
  const mat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false, uniforms: { uPx: { value: 0.0016 } },
    vertexShader: 'attribute vec3 dir; attribute vec4 side; uniform float uPx; varying float vX, vK, vW; void main(){ vec4 p = modelViewMatrix * vec4( position, 1.0 ); vec3 d = normalize( ( modelViewMatrix * vec4( dir, 0.0 ) ).xyz ), n = normalize( cross( d, normalize( p.xyz ) ) ); float w = max( side.y, - p.z * uPx ); vX = side.x; vK = side.z * min( 1.0, side.y / w ); p.xyz += n * side.x * w * 9.0; gl_Position = projectionMatrix * p; }',
    fragmentShader: 'varying float vX, vK; void main(){ float x = abs( vX ) * 9.0, c = exp( - x * x * 1.1 ), h = exp( - x * 0.85 ) * smoothstep( 1.0, 0.55, abs( vX ) ); gl_FragColor = vec4( ( vec3( 0.80, 0.92, 1.0 ) * c * 7.0 + vec3( 0.12, 0.36, 1.0 ) * h * 1.5 ) * vK, 1.0 ); }' });
  const mesh = new THREE.Mesh(geo, mat); mesh.frustumCulled = false; mesh.visible = false; mesh.renderOrder = 8; mesh.name = 'bolts'; ctx.scene.add(mesh); const act = [], W = { p: null, R: 0, t: 0, sec: 0, k: 0 }, web = ctx.mats.web, a = V(), b = V(), d = V(), u = V(), w = V(), pts = Array.from({ length: N }, V);
  /** crooked way from A to B into pts: halves, each half pushed aside */
  function way(A, B, jag) { const L = A.distanceTo(B), n = N - 1, f = new Float32Array(N * 2); let step = 32, amp = jag * L * 0.5; for (let i = 0; i < N; i++) f[i * 2] = f[i * 2 + 1] = 0; while (step > 1) { const h = step / 2; for (let i = h; i < 32; i += step) for (let k = 0; k < 2; k++) f[i * 2 + k] = (f[(i - h) * 2 + k] + f[(i + h) * 2 + k]) / 2 + (rand() - 0.5) * 2 * amp; step = h; amp *= 0.55; }
    d.subVectors(B, A).normalize(); u.set(0, 1, 0); if (Math.abs(d.y) > 0.9) u.set(1, 0, 0); u.cross(d).normalize(); w.crossVectors(d, u); for (let i = 0; i < N; i++) { const j = Math.min(i, 32); pts[i].lerpVectors(A, B, Math.min(1, i / 32)).addScaledVector(u, f[j * 2]).addScaledVector(w, f[j * 2 + 1]); } return n; }
  function put(slot, width, k, taper) { for (let i = 0; i < N; i++) { const p = pts[i], q = pts[Math.min(i + 1, N - 1)], r = pts[Math.max(i - 1, 0)], e = taper ? 1 - (i / (N - 1)) ** 1.5 : 1; for (let s = 0; s < 2; s++) { const o = (slot * N + i) * 2 + s; P[o * 3] = p.x; P[o * 3 + 1] = p.y; P[o * 3 + 2] = p.z; Q[o * 3] = q.x - r.x; Q[o * 3 + 1] = q.y - r.y || 1e-4; Q[o * 3 + 2] = q.z - r.z; S[o * 4] = s ? 1 : -1; S[o * 4 + 1] = width * (0.35 + 0.65 * e); S[o * 4 + 2] = k * e; } } }
  const B = {
    mesh, act,
    /** a, b: points or functions that give a point. w = thickness of the core in metres */
    strike(A, C, { w: wd = 0.022, sec = 0.45, jag = 0.16, side = 3, k = 1 } = {}) { if (ctx.settings?.get?.('flash') === false) k *= 0.4; act.push({ A, C, wd, sec, jag, side, k, t: 0, n: 0 }); return B; },
    /** the web grows from p to radius R and dies */
    web(p, R = 9, { sec = 1.8, k = 1 } = {}) { W.p = p.clone(); W.R = R; W.t = 0; W.sec = sec; W.k = ctx.settings?.get?.('flash') === false ? k * 0.4 : k; return B; }, get webbing() { return web.w > 0.01; },
    update(dt) {
      if (W.p) { W.t += dt; const x = W.t / W.sec; if (x >= 1) { W.p = null; web.set(0, 0, 0, 0); } else web.set(W.p.x, W.p.z, W.R * Math.min(1, 1 - (1 - Math.min(1, x * 1.9)) ** 2.2) + 0.2, W.k * (1 - x) ** 0.7 * (0.75 + 0.25 * Math.sin(W.t * 61))); }
      let n = 0; for (let i = act.length - 1; i >= 0; i--) { const s = act[i]; s.t += dt; if (s.t > s.sec) act.splice(i, 1); }
      mesh.visible = act.length > 0; if (!act.length) return; let drew = false;
      for (const s of act) { s.n -= dt; const fresh = s.n <= 0; if (fresh) { s.n = 0.035 + rand() * 0.04; s.f = 0.55 + 0.45 * rand(); } drew ||= fresh; }
      if (!drew) return; S.fill(0);
      for (const s of act) { a.copy(typeof s.A === 'function' ? s.A() : s.A); b.copy(typeof s.C === 'function' ? s.C() : s.C); const k = s.k * s.f * clamp((s.sec - s.t) / (s.sec * 0.5)); if (n >= max) break; way(a, b, s.jag); const L = a.distanceTo(b), forks = Array.from({ length: s.side }, () => pts[4 + Math.floor(rand() * 24)].clone()), dir = d.clone(); put(n++, s.wd, k, false);
        for (const f of forks) { if (n >= max) break; const e = V().copy(f).addScaledVector(dir, L * (0.10 + 0.16 * rand())).add(V().set(rand() - 0.5, (rand() - 0.5) * 0.7, rand() - 0.5).multiplyScalar(L * 0.34)); way(f, e, s.jag * 1.2); put(n++, s.wd * 0.55, k * 0.6, true); } }
      aP.needsUpdate = aQ.needsUpdate = aS.needsUpdate = true;
    },
    clear() { act.length = 0; W.p = null; web.set(0, 0, 0, 0); mesh.visible = false; }, dispose() { B.clear(); ctx.scene.remove(mesh); geo.dispose(); mat.dispose(); },
  };
  return B;
}
