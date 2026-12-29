// The Owner. A very tall host in a perfect suit: keyholes for eyes with somebody behind them, keys for fingertips, and a face that opens like a double door.
import * as THREE from 'three';
import { POSES } from '../core/rig.js';
import { damp, rand, smooth } from '../core/space.js';
import { createWalker, NOISE } from './walker.js';

export const OWN_POSES = {
  ownStand: { hips: { fwd: 0 }, spine1: { fwd: -2 }, spine2: { fwd: -2 }, chest: { fwd: -3 }, neck: { fwd: 4 }, head: { fwd: -2, left: 9 }, arm: { fwd: 6, out: 9, turn: 12 }, fore: { bend: 14, turn: 26 }, hand: { bend: 4 }, gripL: { index: 0.06, mid: 0.12, ring: 0.16, pinky: 0.2, thumb: 0, spread: 0.6 }, gripR: { index: 0.1, mid: 0.08, ring: 0.14, pinky: 0.22, thumb: 0, spread: 0.6 }, thigh: { out: 1 } },
  ownWalk: { hips: { fwd: 1 }, spine1: { fwd: 0 }, spine2: { fwd: 0 }, chest: { fwd: -2 }, neck: { fwd: 8 }, head: { fwd: -8, left: -12 }, arm: { fwd: 2, out: 10, turn: 8 }, fore: { bend: 18, turn: 20 }, hand: { bend: 0 }, grip: { index: 0.06, mid: 0.1, ring: 0.14, pinky: 0.18, thumb: 0, spread: 0.6 } },
  ownBow: { hips: { fwd: 26 }, spine1: { fwd: 10 }, spine2: { fwd: 8 }, chest: { fwd: 8 }, neck: { fwd: 0 }, head: { fwd: -34 }, armL: { fwd: -16, out: 26, turn: 0 }, foreL: { bend: 40, turn: -10 }, armR: { fwd: 32, out: 4, turn: 40 }, foreR: { bend: 92, turn: 40 }, hand: { bend: 0 }, grip: { index: 0.06, mid: 0.08, ring: 0.1, pinky: 0.12, thumb: 0, spread: 0.3 } },
  ownLean: { hips: { fwd: 30 }, spine1: { fwd: 14 }, spine2: { fwd: 14 }, chest: { fwd: 12 }, neck: { fwd: 14 }, head: { fwd: -58, left: 24 }, arm: { fwd: 20, out: 16, turn: 10 }, fore: { bend: 26, turn: 30 }, hand: { bend: -10 }, grip: { index: 0.04, mid: 0.08, ring: 0.1, pinky: 0.14, thumb: 0, spread: 0.8 } },
  ownFace: { hips: { fwd: 4 }, spine1: { fwd: 0 }, spine2: { fwd: 2 }, chest: { fwd: 4 }, neck: { fwd: 14 }, head: { fwd: -14, left: 0 }, arm: { fwd: 60, out: 26, turn: 20 }, fore: { bend: 136, turn: 50 }, hand: { bend: -30 }, grip: { index: 0.10, mid: 0.14, ring: 0.20, pinky: 0.26, thumb: 0.1, spread: 0.7 } },
  ownReach: { hips: { fwd: 20 }, spine1: { fwd: 12 }, spine2: { fwd: 12 }, chest: { fwd: 10 }, neck: { fwd: 10 }, head: { fwd: -52 }, armL: { fwd: 84, out: 10 }, armR: { fwd: 76, out: 16 }, fore: { bend: 10, turn: 50 }, hand: { bend: -24 }, grip: { index: 0, mid: 0.02, ring: 0.04, pinky: 0.06, thumb: 0, spread: 1 } },
  ownSit: { seat: 0.52, hips: { fwd: -4 }, spine1: { fwd: 0 }, spine2: { fwd: 0 }, chest: { fwd: 2 }, neck: { fwd: 10 }, head: { fwd: -8, left: 6 }, thigh: { fwd: 84, out: 6 }, shin: { bend: 84 }, armL: { fwd: 26, out: 14 }, armR: { fwd: 26, out: 14 }, fore: { bend: 58, turn: 40 }, hand: { bend: -10 }, grip: { index: 0.05, mid: 0.08, ring: 0.1, pinky: 0.12, thumb: 0, spread: 0.7 } },
};
Object.assign(POSES, OWN_POSES);

export async function createOwner(ctx) {
  const U = { uT: { value: 0 }, uOpen: { value: 0 }, uFig: { value: 1 }, uGaze: { value: new THREE.Vector2() }, uLid: { value: 0 }, uPeep: { value: 1 }, uGlow: { value: 1 } }, meta = (await ctx.assets.glb('owner')).meta, D = meta.door, f = (x) => x.toFixed(5);
  // the shape of the door, cut to the pixel: what is inside belongs to the leaves, what is outside to the head
  const cut = `float dx = abs( vR.x ), dy = vR.y - ${f(meta.eyes)}; bool inD = vR.z < - ${f(meta.cut)} && dx < ${f(D.a)} && dy > ${f(D.z0)} && ( dy < ${f(D.z1)} || dx * dx / ${f(D.a * D.a)} + ( dy - ${f(D.z1)} ) * ( dy - ${f(D.z1)} ) / ${f(D.arc * D.arc)} < 1.0 ); if ( abs( vS ) < 0.5 ? inD : ( ! inD || vR.x * vS < 0.0 ) ) discard;`;
  const patches = {
    owner: { uniforms: U, vpars: 'attribute float _sid; varying float vS; varying vec3 vR;', vbegin: 'vS = _sid; vR = position;', fpars: 'varying float vS; varying vec3 vR;', fcolor: cut },
    own_in: { uniforms: U, vpars: 'varying vec3 vR;', vbegin: 'vR = position;', fpars: 'varying vec3 vR; uniform float uOpen, uT;', fcolor: '{ vec2 q = vec2( vR.x + vR.y * 0.5, vR.x - vR.y * 0.5 ) / 0.021; vec2 c = abs( fract( q ) - 0.5 ); float seam = smoothstep( 0.5, 0.40, max( c.x, c.y ) ); diffuseColor.rgb *= 0.25 + 0.75 * seam; }', femissive: 'totalEmissiveRadiance += vec3( 0.0009, 0.00008, 0.00003 ) * uOpen;' },
  };
  const near = 'outgoingLight -= reflectedLight.directDiffuse * 0.74 + reflectedLight.directSpecular * 0.90;'; for (const n of ['suit', 'linen', 'cravat', 'brass', 'iron', 'shoeblack']) patches[n] = {}; patches.suit.fcolor = 'diffuseColor.rgb *= 0.14;'; patches.cravat.fcolor = 'diffuseColor.rgb *= vec3( 0.20, 0.10, 0.10 );'; patches.linen.fcolor = 'diffuseColor.rgb *= 0.35;'; patches.owner.fcolor += ' diffuseColor.rgb *= vec3( 0.66, 0.63, 0.57 );'; for (const n in patches) patches[n].fout = near; // he stands close: a torch at arm's length must not bleach him
  const LEAF = { faceL: { turn: 0 }, faceR: { turn: 0 } };
  const body = await createWalker(ctx, 'owner', { scale: 1.0, stand: 'ownStand', walk: 'ownWalk', home: POSES.ownStand, patches, own: { own_hall: () => hallMat(U, meta), own_eye: () => eyeMat(U, meta) }, shadow: ['suit', 'owner', 'cravat'], width: 0.07, lift: 0.03, skirt: false, breathe: [0, 13, 0], look: { head: 0.75, neck: 0.25, chest: 0, eyes: 0, max: 85 },
    extra: (rig) => { LEAF.faceL.turn = 112 * own.leaf[0]; LEAF.faceR.turn = -112 * own.leaf[1]; rig.add(LEAF, 1); } }), { rig } = body;
  let blink = 1, knock = 2, kick = 0, sac = 0; const g = new THREE.Vector2();
  const own = Object.assign(body, {
    U, leaf: [0, 0], door: 0, speed_: 5, fig: 1.05, figTo: 1.05, figV: 0.4, restless: 1, peep: 1, onKnock: null,
    /** face open 0..1 in about sec seconds */
    open(k, sec = 0.5) { own.door = k; own.speed_ = 3 / Math.max(sec, 0.05); return own; },
    /** the one in the corridor comes nearer: depth 1.05 far away, 0.03 right behind the frame */
    come(z, v = 0.5) { own.figTo = z; own.figV = v; return own; },
    eye(out) { return rig.world('faceL', out); },
    update(dt, player) {
      U.uT.value += dt; if (!own.on) return; const T = U.uT.value; own.move(dt, player);
      own.leaf[0] = damp(own.leaf[0], own.door, own.speed_, dt); own.leaf[1] = damp(own.leaf[1], own.door * (0.90 + 0.05 * Math.sin(T * 1.3)), own.speed_ * 0.8, dt);
      if (own.door < 0.01 && own.restless) { knock -= dt * own.restless; if (knock < 0) { knock = rand() < 0.4 ? 0.16 : 2 + rand() * 5; kick = 1; own.onKnock?.(); } kick = Math.max(0, kick - dt * 9); const q = 0.045 * Math.sin(kick * Math.PI); own.leaf[0] = Math.max(own.leaf[0], q); own.leaf[1] = Math.max(own.leaf[1], q * 0.6); }
      U.uOpen.value = own.leaf[0]; own.fig += Math.max(-own.figV * dt, Math.min(own.figV * dt, own.figTo - own.fig)); U.uFig.value = own.fig;
      sac -= dt; if (sac < 0) { sac = 0.3 + rand() * 1.8; g.set((rand() - 0.5) * 1.4, (rand() - 0.5) * 0.8); if (rand() < 0.6) g.set(0, 0); } U.uGaze.value.x = damp(U.uGaze.value.x, g.x, 22, dt); U.uGaze.value.y = damp(U.uGaze.value.y, g.y, 22, dt);
      blink -= dt; if (blink < -0.16) blink = 1.2 + rand() * 4; U.uLid.value = blink < 0 ? Math.sin(-blink / 0.16 * Math.PI) : 0; U.uPeep.value = damp(U.uPeep.value, own.peep, 6, dt); U.uGlow.value = 0.85 + 0.15 * smooth(-0.4, 0.6, Math.sin(T * 7) + Math.sin(T * 2.3));
    },
    dispose() { own.free(); },
  });
  return own;
}

const VERT = (z0) => `#include <common>
#include <skinning_pars_vertex>
varying vec3 vO, vD; varying vec2 vU;
void main(){ vU = uv; vO = position;
#include <skinbase_vertex>
#include <begin_vertex>
#include <skinning_vertex>
mat4 sm = bindMatrixInverse * ( skinWeight.x * boneMatX + skinWeight.y * boneMatY + skinWeight.z * boneMatZ + skinWeight.w * boneMatW ) * bindMatrix; vec4 wp = modelMatrix * vec4( transformed, 1.0 );
vD = ( wp.xyz - cameraPosition ) * mat3( modelMatrix * sm ); vO.z -= ${z0}; gl_Position = projectionMatrix * viewMatrix * wp; }`;

/** the corridor behind his face: a real one, drawn by following the ray. Its lamps go out one by one where somebody is coming */
function hallMat(U, meta) {
  return new THREE.ShaderMaterial({ uniforms: U, vertexShader: VERT(`( - ${(meta.plane).toFixed(5)} )`), fragmentShader: `varying vec3 vO, vD; uniform float uT, uOpen, uFig; ${NOISE}
    float lampOn( float i ){ float z = ( i + 0.5 ) * 0.16; float f = 0.72 + 0.28 * sin( uT * ( 9.0 + i ) + i * 7.0 ) * sin( uT * 3.1 + i ); return smoothstep( uFig + 0.06, uFig - 0.02, z ) * f; }
    float cap( vec2 p, vec2 a, vec2 b, float r0, float r1 ){ vec2 q = p - a, e = b - a; float h = clamp( dot( q, e ) / dot( e, e ), 0.0, 1.0 ); return length( q - e * h ) - mix( r0, r1, h ); }
    float sm( float a, float b ){ float h = clamp( 0.5 + 0.5 * ( b - a ) / 0.007, 0.0, 1.0 ); return mix( b, a, h ) - 0.007 * h * ( 1.0 - h ); }
    float man( vec2 q ){ float d = length( ( q - vec2( 0.0, 0.055 ) ) * vec2( 1.3, 0.86 ) ) - 0.0125, x = abs( q.x ); d = sm( d, cap( q, vec2( 0.0, 0.046 ), vec2( 0.0, 0.022 ), 0.0036, 0.0055 ) ); d = sm( d, cap( vec2( x, q.y ), vec2( 0.0, 0.019 ), vec2( 0.0185, 0.012 ), 0.0060, 0.0042 ) ); d = sm( d, cap( q, vec2( 0.0, 0.010 ), vec2( 0.0, - 0.032 ), 0.0150, 0.0105 ) ); d = min( d, cap( vec2( x, q.y ), vec2( 0.0205, 0.011 ), vec2( 0.0250, - 0.028 ), 0.0042, 0.0028 ) ); d = min( d, cap( vec2( x, q.y ), vec2( 0.0250, - 0.028 ), vec2( 0.0232, - 0.072 ), 0.0028, 0.0018 ) ); return sm( d, cap( vec2( x, q.y ), vec2( 0.0055, - 0.034 ), vec2( 0.0066, - 0.106 ), 0.0066, 0.0034 ) ); }
    void main(){ vec3 d = normalize( vD ), o = vO; o.y -= ${meta.eyes.toFixed(5)}; if ( d.z < 0.02 ) { gl_FragColor = vec4( 0.0, 0.0, 0.0, 1.0 ); return; }
      const float W = 0.066, Y0 = -0.112, Y1 = 0.118, L = 0.16, E = 1.28; float tx = ( ( d.x > 0.0 ? W : - W ) - o.x ) / d.x, ty = ( ( d.y > 0.0 ? Y1 : Y0 ) - o.y ) / d.y, tz = ( E - o.z ) / d.z, t = min( min( tx, ty ), tz ); vec3 h = o + d * t; vec3 c; vec3 n;
      if ( t == tz ) { n = vec3( 0, 0, -1 ); c = vec3( 0.05, 0.03, 0.02 ); float dr = max( abs( h.x ) - 0.030, h.y - 0.03 ); c = mix( vec3( 0.03, 0.012, 0.006 ), c, smoothstep( 0.0, 0.003, dr ) ); }
      else if ( t == tx ) { n = vec3( - sign( d.x ), 0, 0 ); float u = fract( h.z / L ), w = abs( u - 0.5 ) * L; float dd = max( w - 0.026, h.y - 0.034 ); vec3 paper = mix( vec3( 0.075, 0.085, 0.050 ), vec3( 0.20, 0.17, 0.08 ), smoothstep( 0.45, 0.6, fN( vec3( h.zy * 190.0, 1.0 ) ) ) ), wood = vec3( 0.10, 0.035, 0.014 ) * ( 0.6 + 0.6 * fN( vec3( h.z * 40.0, h.y * 300.0, 2.0 ) ) ); c = h.y < - 0.045 ? wood : paper; c = mix( vec3( 0.16, 0.06, 0.022 ), c, smoothstep( 0.004, 0.0052, dd ) ); c = mix( wood * 0.5, c, smoothstep( 0.0, 0.0012, dd ) ); }
      else if ( d.y < 0.0 ) { n = vec3( 0, 1, 0 ); vec2 q = floor( h.xz / 0.0165 ); c = mix( vec3( 0.42, 0.37, 0.29 ), vec3( 0.02 ), mod( q.x + q.y, 2.0 ) ); c = mix( vec3( 0.24, 0.018, 0.012 ) * ( 0.7 + 0.5 * fN( vec3( h.xz * 260.0, 0.0 ) ) ), c, smoothstep( 0.024, 0.0245, abs( h.x ) ) ); }
      else { n = vec3( 0, -1, 0 ); c = vec3( 0.05, 0.02, 0.01 ); }
      float i0 = floor( h.z / L ); vec3 e = vec3( 0.0 ); for ( float k = -1.0; k < 2.0; k ++ ) { float i = i0 + k; if ( i < 0.0 ) continue; vec3 l = vec3( 0.0, 0.092, ( i + 0.5 ) * L ) - h; float r2 = dot( l, l ); e += vec3( 1.0, 0.36, 0.13 ) * lampOn( i ) * max( dot( n, l ) / sqrt( r2 ), 0.0 ) * 0.0075 / ( r2 + 0.0015 ); }
      vec3 col = c * ( e + 0.012 ) * exp( - h.z * 1.1 );
      for ( float i = 0.0; i < 7.0; i ++ ) { vec3 l = vec3( 0.0, 0.092, ( i + 0.5 ) * L ); float s = ( l.z - o.z ) / d.z; if ( s < t ) { vec2 q = o.xy + d.xy * s - l.xy; col += vec3( 1.0, 0.45, 0.16 ) * lampOn( i ) * ( smoothstep( 0.0065, 0.004, length( q ) ) * 1.2 + 0.00004 / ( dot( q, q ) + 0.0004 ) ); } }
      float s = ( uFig - o.z ) / d.z; if ( uFig < 1.0 && s > 0.0 && s < t ) { vec2 q = o.xy + d.xy * s; q.x += 0.006 * sin( uT * 5.0 ) * smoothstep( 0.05, 0.2, uFig ); q.y += 0.002 * abs( sin( uT * 5.0 ) ); float m = man( q ); col = mix( vec3( 0.0006 ), col, smoothstep( 0.0, 0.0016, m ) ); vec2 y = vec2( abs( q.x ) - 0.0046, q.y - 0.054 ); col += vec3( 1.0, 0.92, 0.75 ) * smoothstep( 0.0017, 0.0008, length( y ) ) * 0.5; }
      gl_FragColor = vec4( col * 0.24 * smoothstep( 0.0, 0.25, uOpen ), 1.0 ); }` });
}

/** behind each keyhole: lamp light, and an eye that is not his */
function eyeMat(U, meta) {
  return new THREE.ShaderMaterial({ uniforms: U, vertexShader: VERT('0.0'), fragmentShader: `varying vec3 vO, vD; varying vec2 vU; uniform float uT, uLid, uPeep, uGlow; uniform vec2 uGaze; ${NOISE}
    void main(){ vec3 d = normalize( vD ); vec2 p = vec2( abs( vO.x ) - ${meta.eyex.toFixed(5)}, vO.y - ${meta.eyes.toFixed(5)} - 0.0045 ); if ( vO.x < 0.0 ) p.x = - p.x; p += d.xy / max( d.z, 0.2 ) * 0.006;
      vec3 col = vec3( 1.0, 0.42, 0.10 ) * ( 0.030 + 0.020 * exp( - dot( p, p ) * 9000.0 ) ) * uGlow; float r = length( p ); vec2 q = p - uGaze * 0.0022; float ir = length( q );
      vec3 e = vec3( 0.60, 0.44, 0.30 ) * ( 1.0 - 0.5 * smoothstep( 0.003, 0.0085, r ) ); e = mix( e, vec3( 0.45, 0.04, 0.02 ), 0.6 * smoothstep( 0.60, 0.75, fN( vec3( p * 1500.0, 3.0 ) ) ) * smoothstep( 0.003, 0.006, r ) );
      vec3 iris = mix( vec3( 0.62, 0.66, 0.60 ), vec3( 0.16, 0.20, 0.18 ), smoothstep( 0.0012, 0.0036, ir ) ) * ( 0.65 + 0.5 * fN( vec3( atan( q.y, q.x ) * 9.0, ir * 900.0, 0.0 ) ) ); e = mix( iris, e, smoothstep( 0.0034, 0.0038, ir ) ); e = mix( vec3( 0.0 ), e, smoothstep( 0.0009, 0.0012, ir ) ); e += smoothstep( 0.0007, 0.0003, length( p - vec2( 0.0012, 0.0014 ) ) ) * 1.5;
      float lid = 0.0062 * ( 1.0 - uLid ) * sqrt( max( 1.0 - p.x * p.x / 0.0001, 0.0 ) ); e = mix( e, vec3( 0.10, 0.035, 0.020 ), smoothstep( lid - 0.0004, lid + 0.0004, abs( p.y ) ) ); float k = uPeep * smoothstep( 0.0100, 0.0086, r ); col = mix( col, e * 0.075, k ); gl_FragColor = vec4( col, 1.0 ); }` });
}
