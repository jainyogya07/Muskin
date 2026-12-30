// The Owner. A very tall host in a frock coat cut from the wallpaper of his own corridor: keyholes for eyes with somebody behind them, keys for fingertips, and a face that
// opens like a double door. His coat opens the same way (own.unlock(), own.coat(k)), and in his chest stands this very house, a light in every window and a tiny Muskin waving.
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
  ownKey: { hips: { fwd: 0 }, spine1: { fwd: 2 }, spine2: { fwd: 3 }, chest: { fwd: 2 }, neck: { fwd: 14 }, head: { fwd: 16, left: -7 }, armL: { fwd: 8, out: 12, turn: 14 }, foreL: { bend: 22, turn: 26 }, armR: { fwd: 22, out: 20, turn: 40 }, foreR: { bend: 100, turn: 40 }, hand: { bend: 0 }, gripL: { index: 0.06, mid: 0.12, ring: 0.16, pinky: 0.2, thumb: 0, spread: 0.5 }, gripR: { index: 0, mid: 0.62, ring: 0.74, pinky: 0.82, thumb: 0.45, spread: 0 } },
  ownOpen: { hips: { fwd: -2 }, spine1: { fwd: -3 }, spine2: { fwd: -4 }, chest: { fwd: -6 }, neck: { fwd: 10 }, head: { fwd: 2, left: 12 }, arm: { fwd: 26, out: 34, turn: 24 }, fore: { bend: 88, turn: 44 }, hand: { bend: 4 }, grip: { index: 0.22, mid: 0.30, ring: 0.36, pinky: 0.42, thumb: 0.25, spread: 0.25 } },
  ownSit: { seat: 0.52, hips: { fwd: -4 }, spine1: { fwd: 0 }, spine2: { fwd: 0 }, chest: { fwd: 2 }, neck: { fwd: 10 }, head: { fwd: -8, left: 6 }, thigh: { fwd: 84, out: 6 }, shin: { bend: 84 }, armL: { fwd: 26, out: 14 }, armR: { fwd: 26, out: 14 }, fore: { bend: 58, turn: 40 }, hand: { bend: -10 }, grip: { index: 0.05, mid: 0.08, ring: 0.1, pinky: 0.12, thumb: 0, spread: 0.7 } },
};
Object.assign(POSES, OWN_POSES);

const v = new THREE.Vector3(), w = new THREE.Vector3(), q = new THREE.Quaternion(), NW = 11, POINT = { index: 0.02, mid: 0.55, ring: 0.68, pinky: 0.78, thumb: 0.35, spread: 0 };

/** o.lamp: one real light in his chest, for scenes in which the coat opens near walls and people. It must exist before the first picture of the scene */
export async function createOwner(ctx, { lamp: real = false } = {}) {
  const U = { uWin: { value: new Float32Array(NW).fill(1) }, uRect: { value: Array.from({ length: NW }, () => new THREE.Vector4()) }, uEye: { value: new THREE.Vector4(-1, 0, 0, 0) }, uWave: { value: 0 }, uMan: { value: 1 }, uGrow: { value: 1 }, uLamp: { value: new THREE.Vector4() }, uLampN: { value: new THREE.Vector3(0, 0, 1) },
    uT: { value: 0 }, uOpen: { value: 0 }, uFig: { value: 1 }, uGaze: { value: new THREE.Vector2() }, uLid: { value: 0 }, uPeep: { value: 1 }, uGlow: { value: 1 } }, file = ctx.q.phone ? 'owner_lo' : 'owner', meta = (await ctx.assets.glb(file)).meta, D = meta.door, f = (x) => x.toFixed(5);
  const W = meta.windows, HOLE = meta.hole, MID = new THREE.Vector3(0, (HOLE.z0 + HOLE.z1 + HOLE.arc) / 2, -W[0][4] - 0.09); W.forEach((r, i) => U.uRect.value[i].set((r[0] + r[1]) / 2, (r[2] + r[3]) / 2, (r[1] - r[0]) / 2, (r[3] - r[2]) / 2));
  // the shape of the door, cut to the pixel: what is inside belongs to the leaves, what is outside to the head
  const cut = `float dx = abs( vR.x ), dy = vR.y - ${f(meta.eyes)}; bool inD = vR.z < - ${f(meta.cut)} && dx < ${f(D.a)} && dy > ${f(D.z0)} && ( dy < ${f(D.z1)} || dx * dx / ${f(D.a * D.a)} + ( dy - ${f(D.z1)} ) * ( dy - ${f(D.z1)} ) / ${f(D.arc * D.arc)} < 1.0 ); if ( abs( vS ) < 0.5 ? inD : ( ! inD || vR.x * vS < 0.0 ) ) discard;`;
  const quilt = (p, m) => `{ vec2 q = ${p}, c = abs( fract( vec2( q.x + q.y * 0.5, q.x - q.y * 0.5 ) / ${m} ) - 0.5 ); float e = max( c.x, c.y ); QU = smoothstep( 0.5, 0.40, e ) * ( 0.80 + 0.20 * smoothstep( 0.45, 0.0, e ) ); }`;
  const rest = { vpars: 'varying vec3 vR;', vbegin: 'vR = position;', fpars: 'varying vec3 vR;' };
  // he stands close: a torch at arm's length must not bleach him. The light of the little house falls on whatever of him is in front of it
  const GLOW = 'uniform vec4 uLamp; uniform vec3 uLampN;', near = `outgoingLight -= reflectedLight.directDiffuse * 0.74 + reflectedLight.directSpecular * 0.90; if ( uLamp.w > 0.001 ) { vec3 l = uLamp.xyz - vWp, gn = inverseTransformDirection( normal, viewMatrix ); float d2 = dot( l, l ), d = sqrt( d2 ); outgoingLight += diffuseColor.rgb * vec3( 1.0, 0.56, 0.22 ) * uLamp.w * max( dot( gn, l ) / d, 0.0 ) * max( 0.15 - dot( uLampN, l ) / d, 0.0 ) * 0.020 / ( d2 + 0.03 ); }`;
  const patches = {
    owner: { uniforms: U, vpars: 'attribute float _sid; varying float vS; varying vec3 vR;', vbegin: 'vS = _sid; vR = position;', fpars: 'varying float vS; varying vec3 vR;', fcolor: cut + ' diffuseColor.rgb *= vec3( 0.66, 0.63, 0.57 );' },
    own_in: { uniforms: U, ...rest, fpars: rest.fpars + ' uniform float uOpen, uT;', fcolor: `float QU; ${quilt('vR.xy', '0.021')} diffuseColor.rgb *= 0.25 + 0.75 * QU;`, femissive: 'totalEmissiveRadiance += vec3( 0.0009, 0.00008, 0.00003 ) * uOpen;' },
    ownerc: { uniforms: U, ...rest, fcolor: `diffuseColor.rgb *= vec3( 0.48, 0.44, 0.38 ); if ( ! gl_FrontFacing ) { float QU; ${quilt('vR.xy', '0.050')} diffuseColor.rgb = vec3( 0.060, 0.0060, 0.0065 ) * ( 0.35 + 0.65 * QU ); }` },
    cravat: { uniforms: U, fcolor: 'diffuseColor.rgb *= vec3( 0.20, 0.10, 0.10 );' }, brass: { uniforms: U }, iron: { uniforms: U },
    // the padded walls of his chest: red leather in the light of the house, darker towards the bottom of the niche
    own_chest: { uniforms: U, vpars: 'varying vec3 vR, vRn; varying vec2 vQu;', vbegin: 'vR = position; vRn = normal; vQu = uv;', fpars: 'varying vec3 vR, vRn; varying vec2 vQu; uniform float uWin[ 11 ]; uniform vec4 uRect[ 11 ];',
      fcolor: `float QU; ${quilt('vQu', '0.30')} diffuseColor.rgb *= 0.30 + 0.70 * QU;`,
      femissive: `{ vec3 e = vec3( 0.0 ), n = normalize( vRn ); for ( int i = 0; i < 11; i ++ ) { vec3 l = vec3( uRect[ i ].xy, ${f(-W[0][4] - 0.012)} ) - vR; float d2 = dot( l, l ); e += max( uWin[ i ], 0.0 ) * uRect[ i ].z * uRect[ i ].w * ( max( dot( n, l ) / sqrt( d2 ), 0.0 ) + 0.12 ) / ( d2 + 0.0006 ); } totalEmissiveRadiance += diffuseColor.rgb * vec3( 1.0, 0.55, 0.20 ) * e * 1.6; }` },
    own_house: { uniforms: U, vpars: 'attribute vec3 _wav; varying vec3 vR; varying vec2 vPane; flat varying int vId; uniform float uWave, uGrow, uMan; uniform vec4 uRect[ 11 ];',
      vbegin: `vR = position; vId = -1; vPane = vec2( 0.0 ); if ( abs( position.z + ${f(W[0][4])} ) < 0.0004 ) for ( int i = 0; i < 11; i ++ ) { vec2 p = ( position.xy - uRect[ i ].xy ) / uRect[ i ].zw; if ( max( abs( p.x ), abs( p.y ) ) < 1.25 ) { vId = i; vPane = p; } } transformed += _wav * ( 0.02 * uWave ); if ( uv.x > 0.932 ) transformed = uMan < 0.5 ? vec3( 0.0, -9.0, 0.0 ) : transformed; else { vec3 pv = vec3( 0.0, ${f(HOLE.z0)}, 0.05 ); transformed = pv + ( transformed - pv ) * uGrow; }`,
      fpars: `varying vec3 vR; varying vec2 vPane; flat varying int vId; uniform float uWin[ 11 ], uT; uniform vec4 uEye, uRect[ 11 ]; ${NOISE} ${EYE}`,
      fcolor: 'vec4 pic = diffuseColor; diffuseColor = vec4( pic.rgb * 0.30, 1.0 );',
      femissive: `{ if ( vId < 0 ) { float all = 0.0; for ( int i = 0; i < 11; i ++ ) all += max( uWin[ i ], 0.0 ) * uRect[ i ].z * uRect[ i ].w; totalEmissiveRadiance += ( pow( pic.rgb, vec3( 1.25 ) ) * vec3( 1.0, 0.93, 0.86 ) + vec3( 0.004, 0.005, 0.007 ) ) * ( 0.010 + 25.0 * all ) * ( 1.0 - pic.a ); } else { float k = uWin[ vId ], id = float( vId ); float fl = 0.93 + 0.07 * sin( uT * ( 5.0 + id ) + id * 4.0 ) * sin( uT * 2.3 + id );
        float s = ( fract( uT * 0.055 + id * 0.373 ) - 0.5 ) * 9.0, who = smoothstep( 0.55, 0.35, abs( vPane.x - s ) + 0.5 * max( vPane.y - 0.05, 0.0 ) ) * smoothstep( 0.42, 0.30, vPane.y ); if ( vId == 6 ) who = 0.0; // somebody walks past behind the curtains
        vec3 c = pic.rgb * max( k, 0.0 ) * fl * mix( 1.0, 0.30, who * pic.a ) * mix( vec3( 0.12 ), vec3( 0.40, 0.235, 0.095 ), pic.a );
        if ( k < 0.0 ) { vec2 b = vPane - vec2( 0.08, -0.06 ); float a = atan( b.y, b.x ) * 2.1 + id * 1.7, n = fH( vec3( floor( a ), id, 3.0 ) ), m = fract( a ), hole = 0.34 + 0.62 * n * ( 0.4 + 1.2 * abs( m - 0.5 ) ), r = length( b ); c = r > hole ? pic.rgb * 0.004 + 0.0025 * smoothstep( 0.03, 0.0, r - hole ) : vec3( 0.0 ); if ( vId == int( uEye.x ) && r < hole + 0.02 ) c = bigEye( vPane * vec2( 1.0, uRect[ vId ].w / uRect[ vId ].z ) * 0.92, uEye.zw, uEye.y ) * 0.055; }
        diffuseColor.rgb = vec3( 0.0 ); totalEmissiveRadiance += c; } }` },
  };
  for (const n in patches) { patches[n].fpars = (patches[n].fpars ?? '') + ' ' + GLOW; patches[n].fout = near; } patches.own_house.fout = patches.own_chest.fout = 'outgoingLight -= reflectedLight.directDiffuse * 0.82 + reflectedLight.directSpecular * 0.95;';
  const LEAF = { faceL: { turn: 0 }, faceR: { turn: 0 }, coatL: { turn: 0, left: 0 }, coatR: { turn: 0, left: 0 }, tailL: [0, 0, 0], tailR: [0, 0, 0] }, SIDES = ['L', 'R'], SG = { L: 1, R: -1 };
  const lamp = real ? new THREE.PointLight(0xff8a3a, 0, 9, 1.7) : null; if (lamp) ctx.scene.add(lamp);
  const body = await createWalker(ctx, 'owner', { file, scale: 1.0, stand: 'ownStand', walk: 'ownWalk', home: POSES.ownStand, patches, own: { own_hall: () => hallMat(U, meta), own_eye: () => eyeMat(U, meta) }, shadow: ['ownerc', 'owner', 'cravat'], width: 0.07, lift: 0.03, skirt: false, breathe: [0, 13, 0], look: { head: 0.75, neck: 0.25, chest: 0, eyes: 0, max: 85 },
    extra: (rig, a, dt) => { LEAF.faceL.turn = 112 * own.leaf[0]; LEAF.faceR.turn = -112 * own.leaf[1]; coats(rig, dt); rig.add(LEAF, 1); hands(rig); } }), { rig } = body, SZ = rig.size;
  const inside = ['own_chest', 'own_house'].map((n) => body.mesh(n)); for (const m of inside) { m.visible = false; m.castShadow = false; }
  /** a place of the resting body (model metres: x, y up, z back) where it is now, carried by a bone */
  const carried = (n, p, out) => { const j = rig.i[n] * 3, M = rig.M; return rig.point(n, (p.x - M[j]) / SZ, (p.y - M[j + 1]) / SZ, (p.z - M[j + 2]) / SZ, out); };
  // ---- the two fronts of the coat: they swing, overshoot a little, and the skirts below follow late and move with the legs
  const cv = [0, 0], tl = [0, 0], tw = [0, 0];
  function coats(rig, dt) {
    for (let j = 0; j < 2; j++) {
      const s = SIDES[j], w0 = own.coatW, x = own.fronts[j], to = own.coatTo; cv[j] += ((to - x) * w0 * w0 - cv[j] * 2 * (to > 0 ? 0.62 : 0.85) * w0) * dt; own.fronts[j] = Math.max(0, x + cv[j] * dt); if (own.fronts[j] === 0 && cv[j] < 0) cv[j] = 0;
      const k = own.fronts[j], t = U.uT.value; LEAF['coat' + s].turn = SG[s] * (104 * k + (k > 0.05 ? 1.2 * Math.sin(t * 1.9 + j) : 0)); tl[j] = damp(tl[j], k, 5, dt);
      rig.world('hips', v); rig.world('shin' + s, w); w.sub(v); const fw = (w.x * Math.sin(own.yaw) - w.z * Math.cos(own.yaw)) / 0.52; tw[j] = damp(tw[j], Math.max(fw, -0.1), 12, dt); const T = LEAF['tail' + s]; T[0] = 34 * Math.max(tw[j] - 0.08, 0); T[1] = SG[s] * (58 * tl[j] + 10 * Math.max(tw[j], 0)); T[2] = 0;
    }
  }
  // ---- his hands: the key to the lock, then both fronts are held open like the doors of a cupboard
  const GR = { L: new THREE.Vector3(meta.grab.L[0], meta.grab.L[2], -meta.grab.L[1]), R: new THREE.Vector3(meta.grab.R[0], meta.grab.R[2], -meta.grab.R[1]) }, LOCK = new THREE.Vector3(0, meta.lock[2], -meta.lock[1]), H = { p: new THREE.Vector3(), f: new THREE.Vector3(), n: new THREE.Vector3(), on: 'palm' };
  function hands(rig) {
    for (const s of SIDES) { const k = own.hold * (own.tap && own.tap.s === s ? 1 - own.tap.k : 1); if (k < 0.003) continue; carried('coat' + s, GR[s], H.p); rig.quat('coat' + s, q); H.f.set(SG[s] * 0.80, 0.55, 0.05).normalize().applyQuaternion(q); H.n.set(0, 0, 1).applyQuaternion(q); H.p.addScaledVector(H.f, -0.055).addScaledVector(H.n, -0.020); H.on = 'palm'; rig.hand(s, H, k); }
    if (own.keyK > 0.003) { carried('chest', LOCK, H.p); rig.quat('chest', q); H.f.set(-0.30, 0.16, 1).normalize().applyQuaternion(q); const a = own.keyTurn * 1.35; H.n.set(-Math.cos(a), -Math.sin(a), -0.2).applyQuaternion(q); H.p.addScaledVector(H.f, -0.030 - 0.10 * (1 - own.keyIn)); H.on = 'index'; rig.hand('R', H, own.keyK); }
    const tp = own.tap; if (tp && tp.k > 0.003) { own.window(tp.i, H.p); rig.quat('chest', q); H.f.set(SG[tp.s] * 0.20, 0.42, 0.88).normalize().applyQuaternion(q); H.n.set(0, -0.90, 0.43).applyQuaternion(q); H.p.addScaledVector(H.f, -0.045); H.on = 'index'; rig.hand(tp.s, H, tp.k); rig._grip(tp.s === 'L' ? 0 : 1, POINT, tp.k, false); }
  }
  let blink = 1, knock = 2, kick = 0, sac = 0; const g = new THREE.Vector2();
  const own = Object.assign(body, {
    /** the coat: how far each front is open, where it goes, how quick */ fronts: [0, 0], coatTo: 0, coatW: 6, /** 0..1 his hands hold the fronts */ hold: 0, holdTo: 0, keyK: 0, keyIn: 0, keyTurn: 0, /** {i, s, k, to}: finger on window i */ tap: null, act: null, lamp, waving: 1, waveT: 0, onLock: null,
    /** coat open 0..1 in about sec seconds; hold: he keeps his hands on it */
    coat(k, sec = 0.7, hold = k > 0.1) { own.coatTo = k; own.coatW = 3.4 / Math.max(sec, 0.08); own.holdTo = hold ? 1 : 0; return own; },
    /** he turns the key in the lock over his stomach, takes both fronts and opens. done() when they stand open */
    unlock(done) { own.act = { t: 0, done, s: 0 }; own.to('ownKey', 0.7); return own; },
    /** place of window i (0 the big one over the balcony, 1 2 ground floor, 3 4 upper floor, 5 gable, 6 over the door, 7 8 round, 9 10 roof) */
    window(i, out) { const r = meta.windows[i]; w.set((r[0] + r[1]) / 2, (r[2] + r[3]) / 2, -r[4]); return carried('chest', w, out); },
    /** how bright: 1 lit, 0 dark, 2 flares, -1 broken */
    light(i, k) { U.uWin.value[i] = k; return own; }, lights(k, but = -1, kb = 1) { for (let i = 0; i < NW; i++) if (U.uWin.value[i] >= 0) U.uWin.value[i] = i === but ? kb : k; return own; },
    /** a finger goes to window i (null: back to the coat) */
    touch(i, side = null) { if (i == null) { if (own.tap) own.tap.to = 0; } else own.tap = { i, s: side ?? (meta.windows[i][0] + meta.windows[i][1] > 0.02 ? 'R' : 'L'), k: own.tap?.k ?? 0, to: 1 }; return own; },
    /** a window goes to pieces; look: behind it opens an eye as big as the window */
    smash(i, look = false) { U.uWin.value[i] = -1; if (i === 0) U.uMan.value = 0; /* nobody waves from a dark house */ own.window(i, v); ctx.small?.burst?.('glass', v, own.front(w), 26, 0.7); if (look) { U.uEye.value.set(i, 0, 0, 0); own.eyeT = -0.9; } return own; }, eyeT: 9,
    front(out) { return out.set(Math.sin(own.yaw), 0, -Math.cos(own.yaw)); },
    U, leaf: [0, 0], door: 0, speed_: 5, fig: 1.05, figTo: 1.05, figV: 0.4, restless: 1, peep: 1, onKnock: null,
    /** face open 0..1 in about sec seconds */
    open(k, sec = 0.5) { own.door = k; own.speed_ = 3 / Math.max(sec, 0.05); return own; },
    /** the one in the corridor comes nearer: depth 1.05 far away, 0.03 right behind the frame */
    come(z, v = 0.5) { own.figTo = z; own.figV = v; return own; },
    eye(out) { return rig.world('faceL', out); },
    update(dt, player) {
      U.uT.value += dt; if (!own.on) { if (lamp) lamp.intensity = 0; return; } const T = U.uT.value; act(dt); own.hold = damp(own.hold, own.holdTo, 7, dt); if (own.tap) { own.tap.k = damp(own.tap.k, own.tap.to, 6, dt); if (own.tap.to === 0 && own.tap.k < 0.01) own.tap = null; } own.move(dt, player); chest(dt, T, player);
      own.leaf[0] = damp(own.leaf[0], own.door, own.speed_, dt); own.leaf[1] = damp(own.leaf[1], own.door * (0.90 + 0.05 * Math.sin(T * 1.3)), own.speed_ * 0.8, dt);
      if (own.door < 0.01 && own.restless) { knock -= dt * own.restless; if (knock < 0) { knock = rand() < 0.4 ? 0.16 : 2 + rand() * 5; kick = 1; own.onKnock?.(); } kick = Math.max(0, kick - dt * 9); const q = 0.045 * Math.sin(kick * Math.PI); own.leaf[0] = Math.max(own.leaf[0], q); own.leaf[1] = Math.max(own.leaf[1], q * 0.6); }
      U.uOpen.value = own.leaf[0]; own.fig += Math.max(-own.figV * dt, Math.min(own.figV * dt, own.figTo - own.fig)); U.uFig.value = own.fig;
      sac -= dt; if (sac < 0) { sac = 0.3 + rand() * 1.8; g.set((rand() - 0.5) * 1.4, (rand() - 0.5) * 0.8); if (rand() < 0.6) g.set(0, 0); } U.uGaze.value.x = damp(U.uGaze.value.x, g.x, 22, dt); U.uGaze.value.y = damp(U.uGaze.value.y, g.y, 22, dt);
      blink -= dt; if (blink < -0.16) blink = 1.2 + rand() * 4; U.uLid.value = blink < 0 ? Math.sin(-blink / 0.16 * Math.PI) : 0; U.uPeep.value = damp(U.uPeep.value, own.peep, 6, dt); U.uGlow.value = 0.85 + 0.15 * smooth(-0.4, 0.6, Math.sin(T * 7) + Math.sin(T * 2.3));
    },
    dispose() { if (lamp) ctx.scene.remove(lamp); own.free(); },
  });
  function act(dt) { // unlocking, in seconds: reach .0-.7, in .7-.95, turn 1.05-1.45, both hands 1.7-2.2, open 2.25-3.2
    const a = own.act; if (!a) return; a.t += dt; const t = a.t, k = (x, y) => smooth(x, y, t); own.keyK = k(0, 0.7) * (1 - k(1.55, 1.95)); own.keyIn = k(0.70, 0.95); own.keyTurn = k(1.05, 1.42);
    if (a.s === 0 && t > 0.92) { a.s = 1; own.onLock?.('in'); } if (a.s === 1 && t > 1.34) { a.s = 2; own.onLock?.('turn'); } if (a.s === 2 && t > 1.6) { a.s = 3; own.to('ownOpen', 0.7); own.holdTo = 1; } if (a.s === 3 && t > 2.25) { a.s = 4; own.coat(1, 0.9); own.onLock?.('open'); } if (a.s === 4 && t > 3.3) { const d = a.done; own.act = null; d?.(); }
  }
  function chest(dt, T, player) {
    const k = Math.max(own.fronts[0], own.fronts[1]), open = k > 0.012; for (const m of inside) m.visible = open; const X = U.uWin.value; let sum = 0, all = 0; for (let i = 0; i < NW; i++) { const r = U.uRect.value[i], a = r.z * r.w; all += a; sum += a * Math.max(X[i], 0); }
    const g = open ? sum / all * smooth(0.02, 0.5, k) : 0; carried('chest', MID, v); rig.quat('chest', q); U.uLampN.value.set(0, 0, -1).applyQuaternion(q); U.uLamp.value.set(v.x, v.y, v.z, g); if (lamp) { lamp.position.copy(v).addScaledVector(U.uLampN.value, 0.22); lamp.intensity = g * 0.55 * (0.94 + 0.06 * Math.sin(T * 9) * Math.sin(T * 3.7)); }
    if (!open) return; own.waveT += dt; const c = own.waveT % 5.2, e = own.waving * smooth(0, 0.35, c) * smooth(3.6, 3.1, c); U.uWave.value = damp(U.uWave.value, e * (0.5 - 0.5 * Math.cos(c * 8.6)), 16, dt);
    const E = U.uEye.value; if (E.x >= 0) { own.eyeT += dt; const t = own.eyeT; let o = smooth(0, 0.10, t); const b = (t + 0.4) % 3.1; if (t > 1 && b < 0.2) o *= 1 - Math.sin(b / 0.2 * Math.PI); E.y = o; if (player) { own.window(E.x, v); w.copy(player).sub(v).applyQuaternion(q.invert()); E.z = damp(E.z, Math.max(-1, Math.min(1, w.x / Math.max(-w.z, 0.2) * 1.3)), 14, dt); E.w = damp(E.w, Math.max(-0.8, Math.min(0.8, w.y / Math.max(-w.z, 0.2) * 1.3)), 14, dt); } }
  }
  return own;
}

/** an eye that fills a window: yellowed, wet, and the pupil is a keyhole. p: 1 = half its width, open 0..1 */
export const EYE = `vec3 bigEye( vec2 p, vec2 g, float open ){ float a = max( 1.0 - p.x * p.x * 0.82, 0.0 ), up = open * 0.60 * pow( a, 0.62 ) - 0.02, lo = - open * 0.40 * pow( a, 0.75 ) - 0.02; float r1 = length( p ); vec2 q = ( p - g * vec2( 0.30, 0.20 ) ) * ( 1.0 + 0.10 * r1 * r1 ); float r = length( q );
  vec3 c = mix( vec3( 0.66, 0.55, 0.40 ), vec3( 0.42, 0.20, 0.13 ), smoothstep( 0.45, 1.05, r1 ) ); float vn = 0.0, am = 1.0; vec2 vq = p * 5.0; for ( int i = 0; i < 3; i ++ ) { float n = fN( vec3( vq + 1.6 * fN( vec3( vq * 0.7, 4.0 ) ), float( i ) ) ); vn += am * smoothstep( 0.055, 0.0, abs( n - 0.5 ) ); vq *= 2.1; am *= 0.6; } c = mix( c, vec3( 0.36, 0.022, 0.014 ), min( vn, 1.0 ) * 0.75 * smoothstep( 0.36, 0.95, r1 ) );
  float t = atan( q.y, q.x ), fb = fN( vec3( t * 11.0, r * 5.0, 0.0 ) ) * 0.6 + fN( vec3( t * 31.0, r * 14.0, 2.0 ) ) * 0.4; vec3 ir = mix( vec3( 0.62, 0.40, 0.12 ), vec3( 0.13, 0.075, 0.030 ), smoothstep( 0.12, 0.40, r + 0.10 * ( fb - 0.5 ) ) ) * ( 0.45 + 1.1 * fb ); ir *= 1.0 - 0.75 * smoothstep( 0.34, 0.41, r ); c = mix( ir, c, smoothstep( 0.395, 0.425, r ) );
  float hd = length( q - vec2( 0.0, 0.045 ) ) - 0.095, sl = max( abs( q.x ) - ( 0.030 + 0.16 * max( 0.03 - q.y, 0.0 ) ), max( - 0.225 - q.y, q.y - 0.03 ) ); c = mix( vec3( 0.0 ), c, smoothstep( 0.0, 0.016, min( hd, sl ) ) );
  c *= 0.42 + 0.58 * smoothstep( 0.0, 0.26, up - p.y ); c += vec3( 1.0, 0.92, 0.78 ) * ( 0.95 * smoothstep( 0.050, 0.030, length( ( p - vec2( - 0.13, 0.17 ) ) * vec2( 1.0, 1.35 ) ) ) + 0.25 * smoothstep( 0.03, 0.01, length( p - vec2( 0.16, - 0.12 ) ) ) );
  float e = min( up - p.y, p.y - lo ); vec3 sk = vec3( 0.30, 0.22, 0.17 ) * ( 0.65 + 0.35 * fN( vec3( p * 7.0, 8.0 ) ) ) * ( 1.0 - 0.45 * smoothstep( 0.035, 0.0, abs( p.y - up - 0.16 - 0.05 * p.x * p.x ) ) ); sk = mix( sk, vec3( 0.42, 0.13, 0.10 ), smoothstep( - 0.075, - 0.01, e ) * 0.8 ); sk += 0.35 * smoothstep( 0.014, 0.0, abs( e + 0.012 ) ); return mix( sk, c, smoothstep( - 0.004, 0.010, e ) ); }`;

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
