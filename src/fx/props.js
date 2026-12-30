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

export async function createThings(ctx, s, file = 'loop4', looks = {}) {
  const { assets, mats, scene } = ctx, g = await assets.glb(file), jobs = [], all = [], shadow = !ctx.q.phone, shine = { value: 0.02 }, glow = { value: 0 }, beat = { value: -1 }, baked = g.meta.baked ? OCC : null; looks = { relic: { ...RELIC, uniforms: { uGlow: glow, uBeat: beat } }, aparajita: { ...PEA, uniforms: { uShine: shine }, fpars: PEA.fpars + 'uniform float uShine;' }, ...looks };
  const O = {
    meta: g.meta, shine, glow, beat, ready: () => Promise.all(jobs), all,
    /** names of the pack's nodes -> { root, nodes, set, place(p, yaw), show(on), pos, dispose() } */
    thing(names, { h = 0.3, wrap = 0.12, big = 0.1, cast = true, mat = {}, parent = scene } = {}) {
      const root = new THREE.Group(), set = mats.lightSet(root, { h, wrap }), nodes = {}, made = []; root.visible = false; parent.add(root);
      for (const n of [names].flat()) { const src = g.nodes.get(n); if (!src) { console.warn(file + ': no', n); continue; } const o = src.clone(true); nodes[n] = o; root.add(o); o.traverse((m) => { if (!m.isMesh) return; const k = mat[m.material.name] ?? m.material.name; m.material = mats.actor(k, set, { patch: looks[k] ?? baked, key: `th_${file}_${k}` }); jobs.push(m.material.userData.ready); m.castShadow = shadow && cast; m.receiveShadow = true; made.push(m); }); }
      const T = {
        root, set, nodes, made, big, pos: root.position, unseen: true, get on() { return root.visible; }, show(on = true) { root.visible = on; set.on = on; set.fresh = true; return T; }, place(p, yaw) { root.position.copy(p); if (yaw != null) root.rotation.set(0, -yaw, 0); set.fresh = true; return T; }, layer(n) { root.traverse((o) => o.layers.set(n)); return T; },
        dispose() { root.parent?.remove(root); for (const m of made) m.material.dispose(); set.dispose(); all.splice(all.indexOf(T), 1); },
      }; set.on = false; all.push(T); return T;
    },
    dispose() { for (const t of [...all]) t.dispose(); },
  };
  s?.keep?.(() => O.dispose()); return O;
}
