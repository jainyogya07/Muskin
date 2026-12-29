// The man out of the mirror. Where a blow lands his picture cracks like glass and grows together again; in the end he comes down as glass.
import * as THREE from 'three';
import { clamp } from '../core/space.js';

const N = 4, NET = 17, V = () => new THREE.Vector3(), M = new THREE.Matrix4(), a = V(), h3 = (x, y, z, o) => { const f = (v) => v - Math.floor(v); x = f(x * 0.1031); y = f(y * 0.1030); z = f(z * 0.0973); const d = x * (y + 33.33) + y * (x + 33.33) + z * (z + 33.33); x += d; y += d; z += d; o[0] = f((x + y) * z); o[1] = f((x + x) * y); o[2] = f((y + x) * x); return o; };
const HASH = 'vec3 ckH( vec3 p ) { p = fract( p * vec3( .1031, .1030, .0973 ) ); p += dot( p, p.yxz + 33.33 ); return fract( ( p.xxy + p.yxx ) * p.zyx ); }';

/** cracks on the skin and clothes of a figure, in the space of the resting body, so they go along with every movement */
export function glassPatch(phone = false) {
  const U = { uCk: { value: Array.from({ length: N }, () => new THREE.Vector4(0, 0, 0, 0)) }, uCg: { value: new THREE.Vector2(0.9, 0.34) } /* how far the pieces are turned, share of them that is bare silver */ };
  return {
    uniforms: U, vpars: 'varying vec3 vRp;', vbegin: 'vRp = position;',
    fpars: `uniform vec4 uCk[ ${N} ]; uniform vec2 uCg; varying vec3 vRp; float ckM, ckE, ckS; vec3 ckI; ${HASH}
void ckCell( vec3 q ) { vec3 c = floor( q ), f = q - c; float a = 9., b = 9.; ${phone ? 'vec3 s0 = step( .5, f ) - 1.; for ( int i = 0; i < 8; i ++ ) { vec3 o = s0 + vec3( float( i & 1 ), float( ( i >> 1 ) & 1 ), float( i >> 2 ) )' : 'for ( int i = 0; i < 27; i ++ ) { vec3 o = vec3( float( i % 3 ), float( ( i / 3 ) % 3 ), float( i / 9 ) ) - 1.'}, h = ckH( c + o ), d = o + h - f; float l = dot( d, d ); if ( l < a ) { b = a; a = l; ckI = h; } else if ( l < b ) b = l; } ckE = sqrt( b ) - sqrt( a ); }`,
    fcolor: `ckM = 0.; ckS = 0.; ckE = 1.; ckI = vec3( .5 ); if ( uCk[ 0 ].w + uCk[ 1 ].w + uCk[ 2 ].w + uCk[ 3 ].w > .002 ) { for ( int i = 0; i < ${N}; i ++ ) if ( uCk[ i ].w > .002 ) ckM = max( ckM, smoothstep( uCk[ i ].w, uCk[ i ].w * .82 - .004, distance( vRp, uCk[ i ].xyz ) ) );
  if ( ckM > .001 ) { ckCell( vRp * ${NET.toFixed(1)} ); float gap = smoothstep( .060, .022, ckE ) * ckM, lip = smoothstep( .17, .08, ckE ) * ckM; ckS = ckM * step( ckI.y, uCg.y ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( .62, .68, .67 ), max( ckS * .92, lip * .5 ) ); diffuseColor.rgb *= 1. - .95 * gap; } }`,
    frough: 'roughnessFactor = mix( roughnessFactor, .08, ckM * .85 ); metalnessFactor = mix( metalnessFactor, 1., ckS );', fnormal: 'if ( ckM > .001 ) normal = normalize( normal + ( ckI - .5 ) * uCg.x * ckM );',
  };
}

/** cracks that open and heal: crack(place in the world, radius), all(k) = the whole man; update every frame */
export function createCracks(g, { hold = 0.55, heal = 1.5 } = {}) {
  const C = g.glass.uniforms.uCk.value, L = C.map(() => ({ r: 0, t: 9 })); let n = 0; const B = ['head', 'chest', 'spine1', 'hips', 'foreL', 'foreR', 'handL', 'handR', 'armL', 'armR'];
  const rest = (p, o) => { let best = null, d0 = 1e9; for (const k of B) { g.rig.world(k, a); const d = a.distanceTo(p); if (d < d0) { d0 = d; best = k; } } const m = g.meshes[0].skeleton, i = m.bones.findIndex((b) => b.name === best); m.bones[i].updateWorldMatrix(true, false); M.multiplyMatrices(m.bones[i].matrixWorld, m.boneInverses[i]).invert(); return o.copy(p).applyMatrix4(M); };
  const K = {
    whole: 0, /** healed: called when the last crack is gone */ onHeal: null, get open() { return L.some((l) => l.r > 0 && l.t < hold + heal); },
    crack(p, r = 0.2) { const i = n++ % (N - 1); rest(p, a); C[i].set(a.x, a.y, a.z, 0); L[i].r = r; L[i].t = 0; return K; }, /** from here it runs over the whole body */ all(p) { rest(p, a); C[N - 1].set(a.x, a.y, a.z, 0); },
    update(dt) { let live = false; for (let i = 0; i < N - 1; i++) { const l = L[i]; if (!l.r) continue; l.t += dt; const k = l.t < hold ? clamp(l.t / 0.06) : 1 - clamp((l.t - hold) / heal) ** 2; C[i].w = l.r * k; if (k <= 0) { l.r = 0; C[i].w = 0; if (!L.some((x) => x.r)) K.onHeal?.(); } else live = true; } C[N - 1].w = K.whole; return live; },
  }; return K;
}

/** the figure as it stands now, cut into the pieces its cracks show. prep() early (its shaders must be ready), build() while he stands still, go() lets it rain */
export function createRain(ctx, g, { floor = 0 } = {}) {
  const GL = g.glass, U = { ...GL.uniforms, uCk: { value: Array.from({ length: N }, () => new THREE.Vector4(0, 1, 0, 0)) }, uCg: { value: new THREE.Vector2(0.9, 0.55) }, uT: { value: -1 } }, box = new THREE.Group(), parts = [], jobs = []; U.uCk.value[0].w = 9; box.visible = false; ctx.scene.add(box); const colour = {}; for (const m of g.meshes) colour[m.name] = m.material.color;
  const VP = 'attribute vec3 aC; attribute vec4 aS; attribute vec3 aR; uniform float uT; varying vec3 vRp; varying float vFly;', VB = `vRp = aR; vFly = 0.; if ( uT > aS.w ) { float t = uT - aS.w, y0 = max( aC.y - .006, 0. ); vec3 v = vec3( ( aS.x - .5 ) * 1.1, .30 * aS.y, ( aS.z - .5 ) * 1.1 ); float th = ( v.y + sqrt( v.y * v.y + 19.62 * y0 ) ) / 9.81, s = min( t, th ), ld = smoothstep( 0., .09, t - th ), sl = 1. - exp( - max( t - th, 0. ) * 6. ); vec3 o = ( transformed - aC ) * .93, ax = normalize( aS.zxy - .4999 ); float an = ( aS.y * 16. - 8. ) * s, c = cos( an ), sn = sin( an ); o = o * c + cross( ax, o ) * sn + ax * dot( ax, o ) * ( 1. - c ); o.y *= 1. - .90 * ld;
  vec3 q = aC + v * s; q.y = aC.y + v.y * s - 4.905 * s * s; if ( t > th ) { q.xz += v.xz * .45 * sl; q.y = .004 + .010 * aS.x + .06 * aS.z * max( 0., sin( min( ( t - th ) * 11., 3.1416 ) ) ); } transformed = q + o; vFly = min( t * 4., 1. ); }`;
  const FN = GL.fnormal + ' if ( vFly > .01 ) { vec3 fn = normalize( cross( dFdx( vViewPosition ), dFdy( vViewPosition ) ) ); normal = normalize( mix( normal, fn, vFly ) + ( ckI - .5 ) * .25 ); }';
  for (const m of g.meshes) { const mat = ctx.mats.actor(m.name, g.set, { key: 'rain_' + m.name, side: THREE.DoubleSide, patch: { uniforms: U, vpars: VP, vbegin: VB, fpars: GL.fpars + ' varying float vFly;', fcolor: GL.fcolor, frough: GL.frough, fnormal: FN } }); mat.color.copy(colour[m.name]); jobs.push(mat.userData.ready); const o = new THREE.Mesh(shell(), mat); o.frustumCulled = false; o.castShadow = false; o.receiveShadow = true; o.name = 'rain_' + m.name; box.add(o); parts.push({ m, o }); }
  function shell(n = 3, ix = [0, 1, 2]) { const q = new THREE.BufferGeometry(), s = (k, w) => q.setAttribute(k, new THREE.BufferAttribute(new Float32Array(n * w), w)); s('position', 3); s('normal', 3); s('uv', 2); s('aC', 3); s('aS', 4); s('aR', 3); q.setIndex(ix); return q; }
  // which piece does a point of the resting body belong to? the same net as in the shader
  const lo = [-20, -4, -14], sz = [41, 40, 28], seed = new Float32Array(sz[0] * sz[1] * sz[2] * 3), t3 = [0, 0, 0]; { let k = 0; for (let z = 0; z < sz[2]; z++) for (let y = 0; y < sz[1]; y++) for (let x = 0; x < sz[0]; x++) { const X = x + lo[0], Y = y + lo[1], Z = z + lo[2]; h3(X, Y, Z, t3); seed[k++] = X + t3[0]; seed[k++] = Y + t3[1]; seed[k++] = Z + t3[2]; } }
  const piece = (x, y, z) => { x *= NET; y *= NET; z *= NET; const cx = Math.floor(x) - lo[0], cy = Math.floor(y) - lo[1], cz = Math.floor(z) - lo[2]; let b = -1, d0 = 1e9; for (let k = -1; k < 2; k++) for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++) { const X = clamp(cx + i, 0, sz[0] - 1), Y = clamp(cy + j, 0, sz[1] - 1), Z = clamp(cz + k, 0, sz[2] - 1), q = (Z * sz[1] + Y) * sz[0] + X, dx = seed[q * 3] - x, dy = seed[q * 3 + 1] - y, dz = seed[q * 3 + 2] - z, d = dx * dx + dy * dy + dz * dz; if (d < d0) { d0 = d; b = q; } } return b; };
  let next = 0; const P = new Map(); /* piece -> { c, n, s } shared by all materials, so that skin and cloth of one piece fall together */
  const cut = ({ m, o }) => { // one mesh: skin it as the graphics card does, then hand every triangle to its piece
    const G = m.geometry, A = G.attributes, n = A.position.count, bm = m.skeleton.boneMatrices, w = new Float32Array(n * 3), r = new Float32Array(n * 3), nn = new Float32Array(n * 3), F = g.uFace.value, face = !!A._jaw; m.skeleton.update();
    for (let i = 0; i < n; i++) { let x = A.position.getX(i), y = A.position.getY(i), z = A.position.getZ(i); r[i * 3] = x; r[i * 3 + 1] = y; r[i * 3 + 2] = z; if (face && A._fid.getY(i) < 0.5) { x += (A._jaw.getX(i) * F.x + A._blk.getX(i) * F.y + A._sml.getX(i) * F.z) * 0.05; y += (A._jaw.getY(i) * F.x + A._blk.getY(i) * F.y + A._sml.getY(i) * F.z) * 0.05; z += (A._jaw.getZ(i) * F.x + A._blk.getZ(i) * F.y + A._sml.getZ(i) * F.z) * 0.05; }
      const nx = A.normal.getX(i), ny = A.normal.getY(i), nz = A.normal.getZ(i); let X = 0, Y = 0, Z = 0, I = 0, J = 0, K = 0; for (let k = 0; k < 4; k++) { const v = A.skinWeight.getComponent(i, k); if (v <= 0) continue; const b = A.skinIndex.getComponent(i, k) * 16; X += v * (bm[b] * x + bm[b + 4] * y + bm[b + 8] * z + bm[b + 12]); Y += v * (bm[b + 1] * x + bm[b + 5] * y + bm[b + 9] * z + bm[b + 13]); Z += v * (bm[b + 2] * x + bm[b + 6] * y + bm[b + 10] * z + bm[b + 14]); I += v * (bm[b] * nx + bm[b + 4] * ny + bm[b + 8] * nz); J += v * (bm[b + 1] * nx + bm[b + 5] * ny + bm[b + 9] * nz); K += v * (bm[b + 2] * nx + bm[b + 6] * ny + bm[b + 10] * nz); } nn[i * 3] = I; nn[i * 3 + 1] = J; nn[i * 3 + 2] = K; w[i * 3] = X - g.pos.x; w[i * 3 + 1] = Y - floor; w[i * 3 + 2] = Z - g.pos.z; }
    const ix = G.index.array, T = ix.length / 3, id = new Int32Array(T), key = new Map(), src = [], own = [], out = new (n * 3 > 65000 ? Uint32Array : Uint32Array)(ix.length);
    for (let t = 0; t < T; t++) { const p = ix[t * 3], q = ix[t * 3 + 1], u = ix[t * 3 + 2], c = piece((r[p * 3] + r[q * 3] + r[u * 3]) / 3, (r[p * 3 + 1] + r[q * 3 + 1] + r[u * 3 + 1]) / 3, (r[p * 3 + 2] + r[q * 3 + 2] + r[u * 3 + 2]) / 3); id[t] = c; let e = P.get(c); if (!e) P.set(c, e = { x: 0, y: 0, z: 0, n: 0, s: [Math.random(), Math.random(), Math.random(), 0] }); for (const v of [p, q, u]) { e.x += w[v * 3]; e.y += w[v * 3 + 1]; e.z += w[v * 3 + 2]; e.n++; const kk = c * 65536 + v; let j = key.get(kk); if (j === undefined) { j = src.length; key.set(kk, j); src.push(v); own.push(c); } out[t * 3 + (v === p ? 0 : v === q ? 1 : 2)] = j; } }
    o.userData.cut = { src, own, out, w, r, nn, A };
  };
  const pour = ({ o }) => { const { src, own, out, w, r, nn, A } = o.userData.cut, n = src.length, q = shell(n, new THREE.BufferAttribute(out, 1)), B = q.attributes; for (let i = 0; i < n; i++) { const v = src[i], e = P.get(own[i]); B.position.setXYZ(i, w[v * 3], w[v * 3 + 1], w[v * 3 + 2]); B.aR.setXYZ(i, r[v * 3], r[v * 3 + 1], r[v * 3 + 2]); B.uv.setXY(i, A.uv.getX(v), A.uv.getY(v)); B.normal.setXYZ(i, nn[v * 3], nn[v * 3 + 1], nn[v * 3 + 2]); B.aC.setXYZ(i, e.x / e.n, e.y / e.n, e.z / e.n); B.aS.setXYZW(i, ...e.s); } o.geometry.dispose(); o.geometry = q; delete o.userData.cut; };
  const R = {
    box, U, t: 0, live: false, built: false, sec: 3.4, ready: () => Promise.all(jobs), /** draw it once, tiny and out of the way, while the screen is black */ prep(on) { box.visible = on; box.position.set(g.pos.x, floor - 40, g.pos.z); },
    /** call every frame until it returns true: one mesh at a time. order(x, y, z) = when a piece lets go, seconds */
    build(order) { if (R.built) return true; const k = parts.length; if (next < k) cut(parts[next]); else if (next === k) for (const e of P.values()) { e.s[3] = order(e.x / e.n, e.y / e.n, e.z / e.n) + 0.22 * Math.random(); } else if (next <= 2 * k) pour(parts[next - k - 1]); else R.built = true; next++; return R.built; },
    go() { g.root.visible = false; for (let i = 0; i < 2; i++) ctx.mats.noCapsule(i); box.position.set(g.pos.x, floor, g.pos.z); box.visible = true; R.live = true; R.t = 0; },
    update(dt) { if (!R.live) return; R.t += dt; U.uT.value = R.t; }, dispose() { ctx.scene.remove(box); for (const { o } of parts) { o.geometry.dispose(); o.material.dispose(); } },
  }; return R;
}
