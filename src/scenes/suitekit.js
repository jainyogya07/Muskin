// The master suite: a high chair for a grown man, keys that hang from the ceiling, shoes along the carpet, and a shadow that stands while its owner sits.
import * as THREE from 'three';
import { v3, rad, clamp, damp, rand } from '../core/space.js';

export const SUITE_SOUNDS = ['su_*', 'bed_suite', 'own_*', 'key_pick', 'ki_mem_2', 'candle_out', 'candle_bed', 'floor_creak', 'wood_creak', 'st_*', 'br_*', 'heart', 'cloth', 'door_main_*', 'door_creak', 'door_shut', 'door_lock', 'thunder', 'mu_*'];
export const at = (x, y, z = 0) => v3(x, y, z);
const VS = 'varying vec3 vW; varying vec2 vU; void main(){ vU = uv; vec4 w = modelMatrix * vec4( position, 1. ); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }';
const shadeMat = (U, fs, off) => { const m = new THREE.ShaderMaterial({ uniforms: U, vertexShader: VS, fragmentShader: `varying vec3 vW; varying vec2 vU; ${fs}`, transparent: true, depthWrite: false, blending: THREE.MultiplyBlending, premultipliedAlpha: true, toneMapped: false, fog: false, side: THREE.DoubleSide }); if (off) { m.polygonOffset = true; m.polygonOffsetFactor = m.polygonOffsetUnits = -off; } return m; };

export async function dressSuite(ctx, s) {
  const P = ctx.places.get('suite'), A = ctx.audio, n = (k) => P.node(k), t = ctx.mats.G.uTime; ctx.places.show('suite'); P.lean?.set(0, 0, 0); ctx.mats.G.uHang.value.set(0, -6.9, 0, 0); s.keep(() => { ctx.mats.G.uHang.value.set(0, 0, 0, 0); P.lean?.set(0, 0, 0); });
  A?.room?.('suite'); A?.bed?.('bed_suite', 2); for (const k of ['keys', 'luggage', 'rack', 'curtains', 'vestibule', 'carpet']) n(k)?.traverse((o) => { if (o.isMesh) o.castShadow = false; });
  for (const i of [0, 1, 3]) { let a = 1; s.loop((dt, T) => { a = damp(a, 0.90 + 0.10 * Math.sin(T * 7.3 + i * 2.1) * Math.sin(T * 3.1 + i) + 0.05 * Math.sin(T * 17 + i * 5), 14, dt); P.flick[i] = a; }); } s.keep(() => P.flick.fill(1));

  // ---- his shadow on the wall. It has eight pictures between standing and pointing, and it is never quite still
  const tS = await ctx.assets.light('owner_shade'); tS.wrapS = tS.wrapT = THREE.ClampToEdgeWrapping;
  const uS = { tS: { value: tS }, uTime: t, uK: { value: 0 }, uP: { value: 0 }, uB: { value: 0 } }, CX = 2.72, SX = 1.28, SZ = 1.90, D = 0.48, x0 = CX - 1.62 * SX, x1 = CX + 1.18 * SX, z0 = D - 0.08 * SZ, z1 = D + 2.72 * SZ;
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, z1 - z0), shadeMat(uS, `uniform sampler2D tS; uniform float uTime, uK, uP, uB; vec2 cell( float i ){ return vec2( mod( i, 4. ), floor( i / 4. ) ); }
    float pic( vec2 u, float l ){ float f = clamp( uP, 0., 1. ) * 7., i = floor( f ), k = f - i; u = clamp( vec2( u.x, 1. - u.y ), .012, .988 ); return mix( textureLod( tS, ( cell( i ) + u ) * vec2( .25, .5 ), l ).r, textureLod( tS, ( cell( min( i + 1., 7. ) ) + u ) * vec2( .25, .5 ), l ).r, k ); }
    void main(){ vec2 u = vU; float h = u.y; u.x += ( .006 * sin( uTime * 1.3 + h * 3. ) + .003 * sin( uTime * 7.1 + h * 9. ) ) * h - uB * .16 * h * h; u.y += .004 * sin( uTime * .9 ) * h; float l = 1.2 + 2.0 * h * h, r = .006 + .012 * h, m = 0.;
      for ( int i = 0; i < 6; i ++ ) { float a = float( i ) * 1.0472; m += pic( u + vec2( cos( a ), sin( a ) ) * r, l ); } m = smoothstep( .10, .80, ( m / 6. + pic( u, l ) ) * .5 ); vec2 e = smoothstep( vec2( 0. ), vec2( .05 ), vU ) * smoothstep( vec2( 0. ), vec2( .05 ), 1. - vU ); m *= e.x * smoothstep( 0., .012, vU.y ) * e.y * uK; gl_FragColor = vec4( mix( vec3( 1. ), vec3( .13, .10, .09 ), m ), 1. ); }`, 2));
  wall.position.copy(at((x0 + x1) / 2, 12.452, (z0 + z1) / 2)); wall.renderOrder = 3; wall.name = 'shade_wall'; ctx.scene.add(wall);

  // ---- and its arm, which comes down from the wall, over the steps, towards whoever stands there
  const FROM = [2.35, 12.45], uA = { uTime: t, uA: { value: new THREE.Vector4(FROM[0], -FROM[1], 0, -7) }, uG: { value: 0 }, uK: { value: 0 } }, pos = [], idx = [], quad = (a, b, c, d) => { const i = pos.length / 3; for (const q of [a, b, c, d]) pos.push(q[0], q[2], -q[1]); idx.push(i, i + 1, i + 2, i, i + 2, i + 3); };
  const LV = [[3.6, 9.05, 0.015], [9.05, 9.42, 0.175], [9.42, 9.79, 0.335], [9.79, 12.44, 0.495]]; LV.forEach(([a, b, z], i) => { quad([-3, a, z], [3, a, z], [3, b, z], [-3, b, z]); if (i) quad([-3, a - 0.013, LV[i - 1][2]], [3, a - 0.013, LV[i - 1][2]], [3, a - 0.013, z], [-3, a - 0.013, z]); });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(pos.length / 3 * 2), 2)); g.setIndex(idx); g.computeVertexNormals();
  const arm = new THREE.Mesh(g, shadeMat(uA, `uniform vec4 uA; uniform float uTime, uG, uK; float cap( vec2 p, vec2 a, vec2 b, float r0, float r1 ){ vec2 q = p - a, e = b - a; float h = clamp( dot( q, e ) / dot( e, e ), 0., 1. ); return length( q - e * h ) - mix( r0, r1, h ); }
    void main(){ vec2 a = uA.xy, d = uA.zw - a; float L = length( d ) - .28; d = normalize( d ); vec2 q = vW.xz - a; float s = dot( q, d ), v = dot( q, vec2( - d.y, d.x ) ), T = uG * L; if ( uK < .002 || s > T + .3 ) { gl_FragColor = vec4( 1. ); return; }
      float w = clamp( s / max( L, .1 ), 0., 1. ); v += .16 * sin( s * 1.25 + uTime * .5 ) * w * ( 1. - w ) * 4. * .55 + .012 * sin( uTime * 2.3 + s * 3. ); float y = T - s;                                   // y: way back from the tip
      float body = cap( vec2( y, v ), vec2( .62, 0. ), vec2( max( T, .7 ) + .6, 0. ), .060, .20 ), palm = length( ( vec2( y, v ) - vec2( .47, .004 ) ) * vec2( .62, 1. ) ) - .072;
      float k = min( body, palm ); k = min( k, cap( vec2( y, v ), vec2( .40, - .030 ), vec2( 0., - .030 ), .021, .011 ) ); k = min( k, max( abs( y - .035 ) - .010, abs( v + .058 ) - .020 ) ); k = min( k, max( abs( y - .072 ) - .009, abs( v + .053 ) - .015 ) );             // the finger is a key
      for ( float i = 0.; i < 3.; i ++ ) k = min( k, cap( vec2( y, v ), vec2( .41, .006 + i * .030 ), vec2( .315 + i * .022, .022 + i * .036 ), .020, .013 ) ); k = min( k, cap( vec2( y, v ), vec2( .47, - .06 ), vec2( .36, - .115 ), .024, .013 ) );
      float soft = .010 + .055 * clamp( y / 3.5, 0., 1. ), m = ( 1. - smoothstep( - soft, soft, k ) ) * uK * smoothstep( 0., .5, s ); gl_FragColor = vec4( mix( vec3( 1. ), vec3( .10, .07, .06 ), m ), 1. ); }`, 3)); arm.frustumCulled = false; arm.renderOrder = 3; arm.name = 'shade_arm'; arm.visible = false; ctx.scene.add(arm);
  s.keep(() => { for (const m of [wall, arm]) { ctx.scene.remove(m); m.geometry.dispose(); m.material.dispose(); } });

  // ---- the empty place in the row of shoes has a name already
  { const c = document.createElement('canvas'); c.width = 512; c.height = 152; const q = c.getContext('2d'); q.fillStyle = '#8c6630'; q.fillRect(0, 0, 512, 152); const gr = q.createLinearGradient(0, 0, 512, 152); gr.addColorStop(0, 'rgba(255,230,170,.35)'); gr.addColorStop(0.5, 'rgba(255,230,170,0)'); gr.addColorStop(1, 'rgba(40,20,0,.45)'); q.fillStyle = gr; q.fillRect(0, 0, 512, 152); q.strokeStyle = 'rgba(30,16,4,.75)'; q.lineWidth = 5; q.strokeRect(12, 12, 488, 128); q.fillStyle = '#1b0f05'; q.textAlign = 'center'; q.textBaseline = 'middle'; q.font = '600 84px "Cormorant Garamond", Georgia, serif'; q.fillText('M U S K I N', 256, 82); for (const [x, y] of [[26, 26], [486, 26], [26, 126], [486, 126]]) { q.beginPath(); q.arc(x, y, 6, 0, 7); q.fill(); }
    const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8; const b = new THREE.Mesh(new THREE.PlaneGeometry(0.17, 0.0505).rotateX(-Math.PI / 2)), set = ctx.mats.lightSet(b, { h: 0.1, wrap: 0.1 }); b.material.dispose(); b.material = ctx.mats.actor({ map: tx, roughness: 0.34, metalness: 0.7 }, set, { key: 'su_plate' }); b.position.copy(at(1.10, 8.445, 0.0078)); b.name = 'su_plate'; ctx.scene.add(b); s.keep(() => { ctx.scene.remove(b); b.geometry.dispose(); b.material.dispose(); tx.dispose(); set.dispose(); }); }

  const K = { P, wall, arm, uS, uA, lean: 0, stir: 0, eye: at(0, 11, 3.2),
    /** the shadow: how dark, and how far it has raised its arm */
    shade(k, sec = 0) { const a = uS.uK.value; return sec ? s.tween(sec, (q) => { uS.uK.value = a + (k - a) * q; }) : (uS.uK.value = k); },
    point(k, sec = 0, ease = 'inOut') { const a = uS.uP.value; return sec ? s.tween(sec, (q) => { uS.uP.value = a + (k - a) * q; }, ease) : (uS.uP.value = k); },
    /** the arm on the floor: 0 nothing .. 1 at his feet */
    reach(k, sec = 1, ease = 'inOut') { arm.visible = k > 0 || uA.uG.value > 0; const a = uA.uG.value; uA.uK.value = 1; return s.tween(sec, (q) => { uA.uG.value = a + (k - a) * q; }, ease); },
    /** everything that hangs or burns leans towards the player */
    bend(k, sec = 1) { const a = K.lean; return s.tween(sec, (q) => { K.lean = a + (k - a) * q; }, 'inOut'); }, };
  s.loop((dt) => { const pl = ctx.player.pos, h = ctx.mats.G.uHang.value; h.x = damp(h.x, pl.x, 4, dt); h.y = damp(h.y, pl.z, 4, dt); h.z = K.lean * 0.34; h.w = K.stir = Math.max(0, damp(K.stir, 0, 0.5, dt)); P.lean?.set((pl.x) * K.lean, 0, (pl.z + 9.96) * K.lean * 0.5); if (P.lean) { const L = P.lean.length(); if (L > 1.4) P.lean.multiplyScalar(1.4 / L); } uA.uA.value.z = pl.x; uA.uA.value.w = pl.z; uS.uB.value = K.lean * 0.5; });
  // walking under them makes them ring
  let w = 0; s.loop((dt) => { const pl = ctx.player, v = Math.hypot(pl.vel.x, pl.vel.z), y = -pl.pos.z; if (y < 2.4) return; w += v * dt; if (w > 1.15) { w = 0; K.stir = Math.min(0.05, K.stir + 0.012 + v * 0.003); A?.play?.('su_chime', { at: at(pl.pos.x + (rand() - 0.5) * 2, y + 0.6, 3.0), v: 0.35 + 0.12 * v, rate: 0.92 + rand() * 0.16 }); } });
  void clamp; void rad; return K;
}

/** the jar in his lap and the spoon. A spoonful of somebody's memory glows a little, until it is gone */
export function supper(ctx, set, { label } = {}) {
  const M = (d, key) => ctx.mats.actor(d, set, { key: 'su_' + key }), jar = new THREE.Group(), spoon = new THREE.Group(), all = [], add = (p, g, m, ro = 0) => { const o = new THREE.Mesh(g, m); o.castShadow = false; o.frustumCulled = false; o.renderOrder = ro; p.add(o); all.push(o); return o; }, L = (q, n = 24) => new THREE.LatheGeometry(q.map(([x, y]) => new THREE.Vector2(x, y)), n);
  add(jar, L([[0, 0.004], [0.046, 0.004], [0.050, 0.012], [0.050, 0.082], [0.047, 0.088], [0, 0.088]]), M({ color: '#6e2a34', roughness: 0.25 }, 'jam')); const gl = new THREE.MeshBasicMaterial({ color: '#1a2024', transparent: true, opacity: 0.35, depthWrite: false, fog: false }); add(jar, L([[0.030, 0], [0.052, 0], [0.056, 0.008], [0.056, 0.108], [0.050, 0.122], [0.044, 0.130], [0.044, 0.142]]), gl, 4); add(jar, new THREE.TorusGeometry(0.044, 0.0035, 6, 28).rotateX(Math.PI / 2).translate(0, 0.142, 0), M({ color: '#8d9aa0', roughness: 0.15 }, 'rim'));
  if (label) { const m = M({ map: label, roughness: 0.9 }, 'label'); add(jar, new THREE.CylinderGeometry(0.0568, 0.0568, 0.052, 20, 1, true, -0.95, 1.9).translate(0, 0.055, 0), m); }
  const sil = M({ color: '#c9c6bd', roughness: 0.22, metalness: 1 }, 'silver'); add(spoon, new THREE.TubeGeometry(new THREE.CatmullRomCurve3([v3(0, 0, 0), v3(0, -0.07, 0.004), v3(0, -0.13, 0.002), v3(0, -0.150, -0.004)]), 14, 0.0028, 6), sil); const bowl = add(spoon, new THREE.SphereGeometry(0.015, 14, 8, 0, Math.PI * 2, 0, Math.PI / 2), sil); bowl.scale.set(0.82, 0.42, 1.25); bowl.rotation.x = -Math.PI / 2; bowl.position.set(0, -0.168, -0.004);
  const uG = { value: 0 }, bit = new THREE.Mesh(new THREE.PlaneGeometry(0.30, 0.30), new THREE.ShaderMaterial({ uniforms: { uK: uG, uTime: ctx.mats.G.uTime }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false, fog: false, vertexShader: 'varying vec2 vU; void main(){ vU = uv - .5; vec4 c = modelViewMatrix * vec4( 0., 0., 0., 1. ); c.xy += position.xy; c.z += .03; gl_Position = projectionMatrix * c; }', fragmentShader: 'varying vec2 vU; uniform float uK, uTime; void main(){ float r = length( vU ) * .30, b = 1. - smoothstep( .008, .015, r ); vec3 c = vec3( 1., .52, .42 ) * b * .22 + vec3( 1., .36, .28 ) * ( .055 * exp( - r * 70. ) + .010 * exp( - r * 24. ) ); c *= smoothstep( .15, .09, r ) * uK * ( .92 + .08 * sin( uTime * 5. ) ); gl_FragColor = vec4( c, 1. ); }' })); bit.position.set(0, -0.170, -0.012); bit.frustumCulled = false; bit.renderOrder = 6; spoon.add(bit);
  return { jar, spoon, glow: uG, dispose() { jar.removeFromParent(); spoon.removeFromParent(); for (const o of all) { o.geometry.dispose(); o.material.dispose(); } bit.geometry.dispose(); bit.material.dispose(); label?.dispose?.(); } };
}
