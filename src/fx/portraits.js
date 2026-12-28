// All paintings of a hall in one draw call. Every picture has: who is in it, eyes (gaze and lids), a mouth that can scream, a person who can melt out of it,
// the Frame-head looking out, cuts from an axe, and a glow of "hands pushing from behind".
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { clamp, damp, v3 } from '../core/space.js';
import { PARS, EYES } from './paintglsl.js';

const N = 18, v = new THREE.Vector3();
export async function createPortraits(ctx, P, who = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 18]) {
  const { mats, assets } = ctx, meta = P.meta.portraits ?? [], big = P.meta.big, geos = [], L = [];
  const take = (n, i) => { const node = P.node(n); if (!node) return false; node.updateWorldMatrix(true, true); let ok = false; node.traverse((o) => { if (!o.isMesh || !/canvas/.test(o.material.name)) return; const g = o.geometry.clone(); for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv', '_vl0', '_vl1'].includes(k)) g.deleteAttribute(k); for (const k of ['position', 'normal', 'uv']) { const a = g.attributes[k], f = new Float32Array(a.count * a.itemSize); for (let j = 0; j < a.count; j++) for (let c = 0; c < a.itemSize; c++) f[j * a.itemSize + c] = a.getComponent(j, c); g.setAttribute(k, new THREE.BufferAttribute(f, a.itemSize)); } g.applyMatrix4(o.matrixWorld); g.setAttribute('aPic', new THREE.BufferAttribute(new Float32Array(g.attributes.position.count).fill(i), 1)); geos.push(g); o.visible = false; ok = true; }); return ok; };
  const nm = (i) => `pic_${String(i).padStart(2, '0')}`; meta.forEach((m, k) => { const i = k; if (take(nm(m.i ?? k), i)) L.push({ i, id: m.i ?? k, pos: v3(...m.pos), n: v3(...m.n), w: m.w, h: m.h, cell: who[k % who.length], frame: P.node(`frm_${String(m.i ?? k).padStart(2, '0')}`) }); });
  if (big && take('pic_big', 16)) L.push({ i: 16, id: 'big', pos: v3(big[0], big[1], big[2] + big[4] / 2), n: v3(1, 0, 0), w: big[3], h: big[4], cell: 19, frame: P.node('frm_big') });
  if (!geos.length) return null; const geo = mergeGeometries(geos, false); geos.forEach((g) => g.dispose());
  const uA = { value: Array.from({ length: N }, () => new THREE.Vector4(19, 0, 0, 0)) }, uB = { value: Array.from({ length: N }, () => new THREE.Vector4(0, 0, 0, 0)) }, uC = { value: Array.from({ length: N }, () => new THREE.Vector4(0, 0, 0, 0)) };
  const [a, n, r, s] = await Promise.all([assets.tex('paint_a', { srgb: true, repeat: false }), assets.tex('paint_n', { srgb: false, repeat: false }), assets.tex('paint_r', { srgb: false, repeat: false }), assets.tex('paint2_a', { srgb: true, repeat: false })]);
  const m = mats.base({ rough: 1, metal: 0 }); m.map = a; m.normalMap = n; m.roughnessMap = r; m.normalScale.set(0.8, 0.8);
  const patch = { uniforms: { uA, uB, uC, uEyes: { value: EYES }, tPaint2: { value: s } }, vpars: `attribute float aPic; flat varying int vPic; uniform vec4 uC[ ${N} ];`,
    vbegin: 'vPic = int( aPic + 0.5 ); { vec4 q = uC[ vPic ]; float d = length( ( uv - q.xy ) * vec2( 0.8, 1.0 ) ); transformed += normal * q.z * smoothstep( 0.42, 0.0, d ) * 0.10; if ( q.w > 0.5 ) transformed = vec3( 0.0, -60.0, 0.0 ); }', // cloth pushed out from behind
    fpars: PARS + `flat varying int vPic; uniform vec4 uA[ ${N} ]; uniform vec4 uB[ ${N} ]; vec2 gU; float gCut = 0.0; float gWet = 0.0;`,
    fcolor: `{ vec4 A = uA[ vPic ], B = uB[ vPic ]; vec2 u = vUv0; vec3 e = pEyes( u, A.x, B.xy ); vec2 p = e.xy; float t = float( vPic );
      float col = pNoise( u.x * 23.0 + t * 7.0 ) * 0.6 + pNoise( u.x * 71.0 + t ) * 0.25, run = A.y * ( 0.7 + 1.1 * col ); p.y = max( p.y - run * run * 0.75, u.y * 0.02 ); // he runs down the cloth like wet paint
      vec4 ey = uEyes[ int( A.x + 0.5 ) ]; if ( A.w > 0.001 && e.z > 0.0 && A.y < 0.5 ) { vec2 c = abs( u.x - ey.x ) < abs( u.x - ey.z ) ? ey.xy : ey.zw; float q = ( u.y - c.y ) / 0.017; float shut = step( q, -1.0 + 2.0 * A.w ); p.y = mix( p.y, c.y - 0.024 + 0.003 * q, shut * e.z ); }
      vec2 c0 = pCell( A.x, p ); vec3 a = textureGrad( map, c0, dFdx( u ) * vec2( 0.25, 0.2 ), dFdy( u ) * vec2( 0.25, 0.2 ) ).rgb; if ( A.z > 0.001 ) a = mix( a, textureGrad( tPaint2, c0, dFdx( u ) * vec2( 0.25, 0.2 ), dFdy( u ) * vec2( 0.25, 0.2 ) ).rgb, A.z );
      float who = texture2D( roughnessMap, c0 ).b; float mm = mod( A.x, 3.0 ); vec3 back = textureGrad( map, pCell( 19.0, u ), dFdx( u ) * vec2( 0.25, 0.2 ), dFdy( u ) * vec2( 0.25, 0.2 ) ).rgb * ( mm < 0.5 ? vec3( 1.25, 1.0, 0.75 ) : mm < 1.5 ? vec3( 0.9, 1.05, 1.0 ) : vec3( 1.5, 0.9, 0.75 ) );
      float gone = smoothstep( 0.35, 1.0, A.y + 0.25 * ( col - 0.4 ) * step( 0.001, A.y ) ); a = mix( a, back + a * who * 0.10 * ( 1.0 - A.y ), gone ); gWet = A.y * ( 1.0 - A.y ) * 4.0 * who;
      if ( B.z > 0.001 ) { vec2 q = ( u - vec2( 0.5, 0.40 ) ) * vec2( 1.0, 1.25 ); float fr = max( abs( q.x ) - 0.30, abs( q.y ) - 0.23 ), sh = min( max( abs( q.x ) - 0.10, abs( q.y - 0.30 ) - 0.12 ), length( ( q - vec2( 0.0, 0.62 ) ) * vec2( 1.0, 0.9 ) ) - 0.40 ); float body = smoothstep( 0.012, -0.012, sh ), head = smoothstep( 0.008, -0.008, fr ), rim = smoothstep( 0.035, 0.020, abs( fr + 0.022 ) ) * head; a = mix( a, vec3( 0.006, 0.005, 0.005 ), max( body, head ) * B.z * 0.96 ); a = mix( a, vec3( 0.42, 0.25, 0.08 ), rim * B.z * 0.55 ); }
      if ( B.w > 0.001 ) { for ( int i = 0; i < 3; i ++ ) { float fi = float( i ); if ( B.w <= fi ) break; float an = 0.55 + 1.25 * pHash( t * 3.1 + fi * 7.7 ); vec2 d = vec2( cos( an ), sin( an ) ), o = u - vec2( 0.35 + 0.3 * pHash( t + fi ), 0.35 + 0.3 * pHash( t * 2.0 + fi * 3.0 ) ); float along = dot( o, d ), side = dot( o, vec2( - d.y, d.x ) ) + 0.012 * sin( along * 40.0 + fi ) + 0.006 * sin( along * 131.0 ), wd = 0.020 * smoothstep( 0.44, 0.05, abs( along ) ) * min( B.w - fi, 1.0 ); gCut = max( gCut, smoothstep( 0.0, -0.004, abs( side ) - wd ) ); a = mix( a, a * 0.35 + vec3( 0.30, 0.25, 0.16 ) * 0.5, smoothstep( wd + 0.016, wd + 0.002, abs( side ) ) * step( 0.002, wd ) ); } a = mix( a, vec3( 0.002 ), gCut ); }
      gU = c0; diffuseColor.rgb = a * 1.55; }`,
    frough: 'metalnessFactor = 0.0; roughnessFactor = mix( mix( 0.42, 0.10, gWet ), 1.0, gCut ); mAO = 1.0;', fnormal: '{ vec3 mp = texture2D( normalMap, gU ).xyz * 2.0 - 1.0; mp.xy *= 0.7; normal = normalize( tbn * mp ); }' };
  mats.patch(m, 'vl', { ...P.u }, { defs: P.box ? { BOXENV: 1 } : {}, patch, key: 'portraits' }); m.envMap = P.env ?? mats.blackEnv.texture; m.name = 'portraits'; P.mats.set('portraits', m);
  const mesh = new THREE.Mesh(geo, m); mesh.name = 'portraits'; mesh.frustumCulled = false; mesh.receiveShadow = true; P.group.add(mesh);
  for (const p of L) { p.A = uA.value[p.i]; p.B = uB.value[p.i]; p.C = uC.value[p.i]; p.A.set(p.cell, 0, 0, 0); p.empty = 0; p.scream = 0; p.lid = 0; p.fh = 0; p.cut = 0; p.follow = 1; p.push = 0; p.t = { empty: 0, scream: 0, lid: 0, fh: 0, push: 0 }; p.speed = { empty: 0.45, scream: 7, lid: 9, fh: 3, push: 5 }; p.right = new THREE.Vector3(p.n.z, 0, -p.n.x); p.eye = p.pos.clone().addScaledVector(p.n, 0.05); p.eye.y += p.h * 0.14; p.blink = 2 + Math.random() * 5; p.C.set(0.5, 0.55, 0, 0); }
  for (const p of L) p.cell0 = p.cell;
  const api = {
    /** everybody back in his frame */ reset() { for (const p of L) { for (const k in p.t) p[k] = p.t[k] = 0; p.cut = 0; p.cutV = 0; p.follow = 1; p.gone = false; p.hide = false; p.cell = p.cell0; p.A.x = p.cell0; } },
    list: L, mesh, mat: m, get: (id) => L.find((p) => p.id === id) ?? null, big: L.find((p) => p.id === 'big') ?? null, small: L.filter((p) => p.id !== 'big'), eyes: true,
    /** set({ cell, empty, scream, lid (1 shut), fh, push }) goes there smoothly; now = at once */
    set(p, o, now = false) { if (typeof p === 'number' || typeof p === 'string') p = api.get(p); if (!p) return; for (const k in o) if (k in p.t) { p.t[k] = o[k]; if (now) p[k] = o[k]; } else p[k] = o[k]; if (o.cell != null) p.A.x = o.cell; return p; },
    all(o, now) { for (const p of api.small) api.set(p, o, now); }, axe(p) { p.cut = Math.min(3, p.cut + 1); p.cutT = p.cut; },
    nearest(pos, not) { let b = null, d = 1e9; for (const p of api.small) { if (p === not || p.cut >= 3) continue; const q = p.pos.distanceTo(pos); if (q < d) { d = q; b = p; } } return b; },
    update(dt) {
      const C = ctx.camera.position; for (const p of L) {
        for (const k in p.t) p[k] = k === 'empty' ? p[k] + clamp(p.t[k] - p[k], -dt * p.speed.empty * 2, dt * p.speed.empty) : damp(p[k], p.t[k], p.speed[k], dt); v.subVectors(C, p.eye); const f = v.dot(p.n), x = v.dot(p.right) / Math.max(Math.abs(f), 0.5), y = -v.y / Math.max(Math.abs(f), 0.5), g = api.eyes ? p.follow : 0; p.B.x = damp(p.B.x, clamp(x * 0.9, -1, 1) * g, 7, dt); p.B.y = damp(p.B.y, clamp(y * 1.2, -1, 1) * g, 7, dt);
        p.blink -= dt; let l = p.lid; if (p.blink < 0) { l = Math.max(l, Math.sin(clamp(-p.blink / 0.2) * Math.PI)); if (p.blink < -0.2) p.blink = 4 + Math.random() * 9; } p.A.y = p.empty; p.A.z = p.scream; p.A.w = l; p.B.z = p.fh; p.cutV = damp(p.cutV ?? 0, p.cut, 22, dt); p.B.w = p.cutV; p.C.z = p.push; p.C.w = p.hide ? 1 : 0;
      }
    },
    dispose() { P.group.remove(mesh); geo.dispose(); P.mats.delete('portraits'); m.dispose(); for (const p of L) { const n = P.node(p.id === 'big' ? 'pic_big' : nm(p.id)); n?.traverse((o) => { if (o.isMesh) o.visible = true; }); } P.pics = null; },
  };
  P.pics = api; return api;
}
