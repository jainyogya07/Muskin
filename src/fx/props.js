// Loose things of a pack (one .glb): every call of thing() builds its own copy with its own light. loop4.glb: a dead creeper with one blue flower, the old woman's chair, wool, a very small sweater, two gilded mirrors, the key of the car, a red thread.
import * as THREE from 'three';

/** butterfly pea: deep blue, dark veins, pale at the heart */
const PEA = { vpars: 'varying vec2 vQ;', vbegin: 'vQ = uv;', fpars: 'varying vec2 vQ;', fcolor: `{ vec2 q = vec2( vQ.x * 2.0 - 1.0, 1.0 - vQ.y ); float an = atan( q.x, q.y + 0.10 ), ra = length( vec2( q.x * 0.9, q.y ) ), ve = 0.5 + 0.5 * cos( an * 34.0 + 2.0 * sin( ra * 7.0 ) ); vec3 c = mix( vec3( 0.030, 0.045, 0.46 ), vec3( 0.010, 0.008, 0.21 ), smoothstep( 0.35, 0.98, ra ) ); c *= 0.70 + 0.42 * pow( ve, 0.6 );
  float w = 1.0 - smoothstep( 0.10, 0.44, length( vec2( q.x * 1.9, ( q.y - 0.17 ) * 1.15 ) ) ); c = mix( c, vec3( 0.86, 0.84, 0.62 ), w * w ); diffuseColor.rgb = c; }`, femissive: 'totalEmissiveRadiance += diffuseColor.rgb * uShine;' };

/** packs with baked occlusion: colour attribute rgb squared = tint, a = occlusion */
const OCC = { vpars: 'attribute vec4 color; varying vec4 vC;', vbegin: 'vC = color;', fpars: 'varying vec4 vC;', fcolor: 'diffuseColor.rgb *= vC.rgb * vC.rgb * mix( 0.12, 1.0, vC.a );' };
/** carvings and coal burn blue where the picture's alpha says so. uGlow 0..1.5 = how much; along the blade a heartbeat runs from the hand (uBeat 0) to the point (1); below 0 = none */
const RELIC = { ...OCC, fpars: OCC.fpars + 'uniform float uGlow, uBeat;', femissive: `{ float k = diffuseColor.a, x = vMapUv.x, b = exp( - pow( ( x - uBeat ) * 11.0, 2.0 ) ) * 2.6 + step( x, uBeat ) * exp( ( x - uBeat ) * 5.0 ) * 0.9; b = mix( 1.0, 0.16 + b, step( vMapUv.y, 0.1955 ) );
  totalEmissiveRadiance += mix( vec3( 0.02, 0.13, 0.95 ), vec3( 0.42, 0.72, 1.0 ), smoothstep( 0.35, 1.0, k ) ) * k * k * b * uGlow * 5.0 * mix( 0.5, 1.0, vC.a ); }` };

/** film held against a lamp: the light comes through it. uLit = how bright the lamp behind it is */
const FILM = { ...OCC, fpars: OCC.fpars + 'uniform float uLit;', femissive: 'totalEmissiveRadiance += diffuseColor.rgb * uLit;' };
/** the last picture of the strip is black with one white dot. It is the pupil of an eye, so near that nothing else fits, and the dot is the lamp in it. uBlink 1 = lid shut; uFar 0..1 = the eye goes back and its iris comes into the picture */
const FILMEYE = { ...OCC, vpars: OCC.vpars + 'varying vec2 vQ;', vbegin: OCC.vbegin + 'vQ = uv;', fpars: OCC.fpars + 'uniform float uLit, uBlink, uFar; varying vec2 vQ; float hE( vec2 p ){ return fract( sin( dot( p, vec2( 41.3, 289.1 ) ) ) * 43758.5453 ); } float nE( vec2 p ){ vec2 i = floor( p ), f = fract( p ); f *= f * ( 3.0 - 2.0 * f ); return mix( mix( hE( i ), hE( i + vec2( 1, 0 ) ), f.x ), mix( hE( i + vec2( 0, 1 ) ), hE( i + 1.0 ), f.x ), f.y ); }',
  fcolor: `{ vec2 p = vec2( vQ.y - 0.5, 0.5 - vQ.x ) * vec2( 1.33, 1.0 ) * mix( 0.60, 2.1, uFar ); float r = length( p ), an = atan( p.y, p.x ); float fib = nE( vec2( an * 26.0, r * 3.0 ) ) * 0.6 + nE( vec2( an * 71.0, r * 5.0 + 9.0 ) ) * 0.4;
  vec3 iris = mix( vec3( 0.10, 0.045, 0.016 ), vec3( 0.42, 0.21, 0.07 ), fib ) * ( 0.45 + 0.9 * smoothstep( 0.55, 0.95, r ) ) * smoothstep( 1.30, 1.06, r ), wh = vec3( 0.62, 0.55, 0.47 ) * ( 0.75 + 0.25 * nE( p * 9.0 ) ); vec3 c = mix( vec3( 0.004 ), iris, smoothstep( 0.565, 0.625, r + 0.02 * nE( vec2( an * 9.0, 1.0 ) ) ) ); c = mix( c, wh, smoothstep( 1.16, 1.28, r ) );
  c += vec3( 0.95, 0.97, 1.0 ) * ( smoothstep( 0.050, 0.030, length( p - vec2( 0.06, 0.07 ) ) ) + 0.05 * smoothstep( 0.16, 0.03, length( p - vec2( 0.06, 0.07 ) ) ) );
  float bow = 0.16 * p.x * p.x, up = mix( mix( 0.80, 1.02, uFar ), -0.30, uBlink ) - bow, lo = mix( mix( -0.95, -0.92, uFar ), -0.34, uBlink ) + bow * 0.7, l = max( p.y - up, lo - p.y ), sk = nE( p * vec2( 7.0, 19.0 ) ) * 0.5 + nE( p * 43.0 ) * 0.5, fold = smoothstep( 0.035, 0.0, abs( p.y - up - 0.16 - 0.03 * sk ) );
  vec3 skin = mix( vec3( 0.16, 0.075, 0.045 ), vec3( 0.34, 0.18, 0.11 ), sk ) * ( 1.0 - 0.6 * fold ) * ( 0.35 + 0.65 * smoothstep( 0.0, 0.30, l ) ); float lash = step( 0.55, hE( vec2( floor( ( p.x + 0.12 * ( p.y - up ) * sign( p.x ) ) * 34.0 ), 3.0 ) ) ) * smoothstep( up - 0.02 - 0.20 * hE( vec2( floor( p.x * 34.0 ), 8.0 ) ), up, p.y ); c *= 1.0 - 0.9 * lash; c = mix( c, skin, smoothstep( -0.006, 0.010, l ) );
  float g = hE( floor( vQ * vec2( 150.0, 210.0 ) ) + floor( uLit * 37.0 ) ); c *= 0.80 + 0.4 * g; c += 0.10 * step( 0.9975, hE( vec2( floor( vQ.y * 160.0 ), 2.0 ) ) ); diffuseColor.rgb = c; }`, femissive: 'totalEmissiveRadiance += diffuseColor.rgb * uLit;' };

/** spectacles: only what the glass throws back is drawn, the rest is what lies behind it */
const LENS = { fout: 'float hi = max( outgoingLight.r, max( outgoingLight.g, outgoingLight.b ) ); diffuseColor.a = clamp( 0.05 + hi, 0.0, 1.0 ); outgoingLight /= diffuseColor.a;' };

export async function createThings(ctx, s, file = 'loop4', looks = {}) {
  const { assets, mats, scene } = ctx, g = await assets.glb(file), jobs = [], all = [], shadow = !ctx.q.phone, shine = { value: 0.02 }, glow = { value: 0 }, beat = { value: -1 }, lit = { value: 0 }, blink = { value: 0 }, far = { value: 0 }, baked = looks.base ?? (g.meta.baked ? OCC : null);                       // looks.base: this patch for everything in the pack that has no look of its own
  looks = { lens_e: LENS, film5: { ...FILM, uniforms: { uLit: lit } }, filmeye: { ...FILMEYE, uniforms: { uLit: lit, uBlink: blink, uFar: far } }, relic: { ...RELIC, uniforms: { uGlow: glow, uBeat: beat } }, aparajita: { ...PEA, uniforms: { uShine: shine }, fpars: PEA.fpars + 'uniform float uShine;' }, ...looks };
  const O = {
    meta: g.meta, shine, glow, beat, lit, blink, far, ready: () => Promise.all(jobs), all,
    /** names of the pack's nodes -> { root, nodes, set, place(p, yaw), show(on), pos, dispose() } */
    thing(names, { h = 0.3, wrap = 0.12, big = 0.1, cast = true, mat = {}, parent = scene } = {}) {
      const root = new THREE.Group(), set = mats.lightSet(root, { h, wrap }), nodes = {}, made = []; root.visible = false; parent.add(root);
      for (const n of [names].flat()) { const src = g.nodes.get(n); if (!src) { console.warn(file + ': no', n); continue; } const o = src.clone(true); nodes[n] = o; root.add(o); o.traverse((m) => { if (!m.isMesh) return; const k = mat[m.material.name] ?? m.material.name; m.material = mats.actor(k, set, { patch: looks[k] ?? baked, key: `th_${file}_${k}`, transparent: k === 'lens_e' }); if (k === 'lens_e') { m.material.depthWrite = false; m.material.color.setRGB(0.01, 0.01, 0.012); m.material.roughness = 0.05; } jobs.push(m.material.userData.ready); m.castShadow = shadow && cast; m.receiveShadow = true; made.push(m); }); }
      const T = {
        root, set, nodes, made, big, pos: root.position, unseen: true, get on() { return root.visible; }, show(on = true) { root.visible = on; set.on = on; set.fresh = true; return T; }, place(p, yaw) { root.position.copy(p); if (yaw != null) root.rotation.set(0, -yaw, 0); set.fresh = true; return T; }, layer(n) { root.traverse((o) => o.layers.set(n)); return T; },
        dispose() { root.parent?.remove(root); for (const m of made) m.material.dispose(); set.dispose(); all.splice(all.indexOf(T), 1); },
      }; set.on = false; all.push(T); return T;
    },
    dispose() { for (const t of [...all]) t.dispose(); },
  };
  s?.keep?.(() => O.dispose()); return O;
}
