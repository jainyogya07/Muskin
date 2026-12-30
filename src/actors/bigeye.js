// An eye as big as a window. Behind a broken pane, in the gable of the house, wherever something large looks in: lids that turn round the ball, a keyhole for a pupil,
// and on the wet surface the window with whoever stands in it.
//   const e = await createBigEye(ctx, { w: 1.3 });  e.place(point, yaw);  e.open(1, 0.12);  each frame: e.update(dt, player)
import * as THREE from 'three';
import { clamp, damp, rand, smooth } from '../core/space.js';
import { NOISE } from './walker.js';

const v = new THREE.Vector3(), m4 = new THREE.Matrix4();

/** o.w: metres from corner to corner of the open lids; o.win: { w, h } the window in front of it (seen as a reflection), o.gap: how far in front of the ball, o.room: colour of the light in the room behind the player */
export async function createBigEye(ctx, { w = 1.2, win = { w: 0.9, h: 1.4 }, gap = 0.25, room = [1, 0.62, 0.32] } = {}) {
  const { assets, mats, scene } = ctx, G = await assets.glb('bigeye'), meta = G.meta, root = new THREE.Group(), set = mats.lightSet(root, { h: 0, wrap: 0.05 }); root.name = 'bigeye'; root.visible = false; root.add(G.scene); G.scene.scale.setScalar(w); scene.add(root);
  const U = { uLid: { value: new THREE.Vector4(1, 0, 0, 0) } /* upper closed, lower closed, up/down of the gaze, sideways */, uCam: { value: new THREE.Vector3(0, 0, -3) }, uWin: { value: new THREE.Vector4(win.w / w / 2, win.h / w / 2, meta.r * 1.06 + gap / w, 0) } /* half sizes, distance in front, brightness */, uRoom: { value: new THREE.Vector3(...room) }, uDim: { value: 0.62 }, uT: { value: 0 } };
  // skin and lashes: every place of a lid turns round the middle of the ball, so a blink never cuts through the eye
  const lids = { uniforms: U, vpars: 'attribute vec4 _lid; uniform vec4 uLid, uWin; varying float vRim;', vbegin: `{ float up = step( 0.0, - _lid.w ), s = abs( _lid.w ), k = up > 0.5 ? uLid.x : uLid.y, a = _lid.x * k + s * uLid.z * ( up > 0.5 ? 0.62 : 0.30 ); float r = length( position.yz ) + _lid.y * clamp( k, 0.0, 1.0 ), b = atan( position.y, - position.z ) + a; if ( s > 0.001 ) transformed = vec3( position.x + _lid.z * k + s * uLid.w * 0.035, r * sin( b ), - r * cos( b ) ); vRim = s; vNormal = normalize( normalMatrix * mix( normal, normalize( vec3( transformed.x * 0.6, transformed.yz ) ), s * clamp( k, 0.0, 1.0 ) ) ); transformed.z = max( transformed.z, - uWin.z + 0.004 ); }`,
    fpars: 'uniform float uDim;', fout: 'outgoingLight = outgoingLight - reflectedLight.directDiffuse * 0.80 - reflectedLight.directSpecular * 0.86; outgoingLight *= uDim;' };
  const lashes = { uniforms: U, vpars: 'attribute vec4 _lid; attribute vec3 _root; uniform vec4 uLid, uWin;', vbegin: `{ float up = step( 0.0, - _lid.w ), s = abs( _lid.w ), k = up > 0.5 ? uLid.x : uLid.y, a = _lid.x * k + s * uLid.z * ( up > 0.5 ? 0.62 : 0.30 ), r = length( _root.yz ) + _lid.y * clamp( k, 0.0, 1.0 ), b = atan( _root.y, - _root.z ) + a, t = a + ( up > 0.5 ? -0.75 : 0.20 ) * k; vec3 o = position - _root; float c = cos( t ), n = sin( t ); transformed = vec3( _root.x + _lid.z * k + s * uLid.w * 0.035, r * sin( b ), - r * cos( b ) ) + vec3( o.x, o.y * c - o.z * n, o.z * c + o.y * n ); float w = - uWin.z + 0.012, d = w - transformed.z; if ( d > 0.0 ) { transformed.z = w; transformed.y += ( up > 0.5 ? mix( 1.0, -1.0, smoothstep( 0.3, 0.7, k ) ) : -1.0 ) * d * 0.7; } }` /* a lash that reaches the pane bends along it */, fpars: 'uniform float uDim;', fout: 'outgoingLight = outgoingLight - reflectedLight.directDiffuse * 0.80 - reflectedLight.directSpecular * 0.90; outgoingLight *= uDim;' };
  // the ball: the iris lies under the cornea, and the surface mirrors the window
  const ball = { uniforms: U, vpars: 'varying vec3 vP;', vbegin: 'vP = position;', fpars: `varying vec3 vP; uniform vec3 uCam, uRoom; uniform vec4 uWin; uniform float uDim, uT; ${NOISE}`,
    fcolor: `vec3 dv = normalize( uCam - vP ); { vec2 c = vMapUv - 0.5; float q = length( c ) / 0.27; if ( q < 1.25 ) { vec2 o = dv.xy / max( - dv.z, 0.25 ); float dp = 0.060 * ( 1.0 - smoothstep( 0.55, 1.06, q ) ) + 0.012; vec2 uv2 = vMapUv + vec2( o.x, - o.y ) * dp * vec2( -1.0, 1.0 ) * -1.0; vec3 a = texture2D( map, uv2 ).rgb; diffuseColor.rgb = mix( a, diffuseColor.rgb, smoothstep( 1.0, 1.20, q ) ); } }`,
    femissive: `{ vec3 gn = normalize( vP * vec3( 1.0, 1.0, 1.0 ) ), r = reflect( - dv, gn ); if ( r.z < -0.02 ) { vec3 h = vP + r * ( ( - uWin.z - vP.z ) / r.z ); vec2 p = h.xy / uWin.xy, d = abs( p ); float in_ = smoothstep( 1.04, 0.96, max( d.x, d.y ) ), bar = min( abs( fract( p.x * 1.0 ) - 0.0 ), abs( 1.0 - fract( p.x * 1.0 ) ) ); in_ *= smoothstep( 0.03, 0.06, abs( p.x ) ) * smoothstep( 0.03, 0.06, abs( p.y - 0.34 ) );
      vec2 s = ( h.xy - uCam.xy - vec2( 0.0, 0.02 ) ) * ${f(w)}; float man = min( length( s * vec2( 1.25, 1.0 ) ) - 0.115, max( abs( s.x ) - 0.23 * smoothstep( -0.13, -0.24, s.y ) - 0.05, s.y + 0.08 ) ); in_ *= smoothstep( -0.02, 0.05, man ); // whoever stands at the window is a dark shape in it
      float fr = 0.040 + 0.5 * pow( 1.0 - max( dot( gn, dv ), 0.0 ), 4.0 ); totalEmissiveRadiance += uRoom * in_ * uWin.w * fr * ( 0.75 + 0.25 * fN( vec3( h.xy * 5.0, 1.0 ) ) ); } }`,
    fout: 'outgoingLight = outgoingLight - reflectedLight.directDiffuse * 0.82 - reflectedLight.directSpecular * 0.84; outgoingLight *= uDim;' };
  const jobs = [], N = {}; G.scene.traverse((o) => { if (!o.isMesh) return; const n = o.material.name, old = o.material; o.material = mats.actor(n, set, { patch: n === 'bigball' ? ball : n === 'biglash' ? lashes : lids, key: 'big_' + n }); jobs.push(o.material.userData.ready); old.dispose(); o.frustumCulled = false; o.castShadow = false; o.receiveShadow = false; N[n] = o; }); await Promise.all(jobs); N.bigball.material.roughness = 0.5;
  const eye = G.node('ball'), rest = Math.atan2((meta.open[2] + meta.open[3]) / 2, meta.r); let sac = 1, sx = 0, sy = 0, gx = 0, gy = 0, bl = 3, bt = 9;
  const e = {
    root, U, meta, on: false, pos: root.position, big: w, /** 0 shut .. 1 open .. 1.25 torn open */ lid: 0, lidTo: 0, sp: 8, /** he follows the player */ look: 1, blinks: 1, tremble: 0,
    /** front of the ball in the middle of the opening at p, looking along yaw (0 = to -z, like every figure). The window belongs o.gap in front of it */
    place(p, yaw = 0) { root.position.copy(p); root.rotation.set(0, -yaw, 0); root.updateMatrixWorld(true); G.scene.position.set(0, -(meta.open[2] + meta.open[3]) / 2 * w, meta.r * 1.06 * w); return e; },
    show(on = true) { e.on = root.visible = set.on = on; return e; }, open(k = 1, sec = 0.2) { e.lidTo = k; e.sp = 3 / Math.max(sec, 0.03); return e; }, blink() { bt = 0; return e; },
    /** light of the room in the window, 0..1 */ mirror(k) { U.uWin.value.w = k; return e; },
    update(dt, player) {
      U.uT.value += dt; if (!e.on) return; e.lid = damp(e.lid, e.lidTo, e.sp, dt); eye.updateWorldMatrix(true, false);
      if (player) { v.copy(player); G.scene.worldToLocal(v); const d = Math.max(-v.z, 0.3), k = e.look; sac -= dt; if (sac < 0) { sac = 0.25 + rand() * 1.4; const a = rand() < 0.6 ? 0.02 : 0.10; sx = (rand() - 0.5) * a; sy = (rand() - 0.5) * a * 0.6; } gx = damp(gx, clamp(Math.atan2(v.x, d), -0.42, 0.42) * k + sx, 26, dt); gy = damp(gy, clamp(Math.atan2(v.y - (meta.open[2] + meta.open[3]) / 2, d), -0.26, 0.22) * k + sy, 26, dt); }
      const t = U.uT.value, tr = e.tremble * 0.006; eye.rotation.set(rest * 0.85 + gy + tr * Math.sin(t * 61), -gx + tr * Math.sin(t * 53), 0, 'YXZ');
      if (e.blinks && e.lid > 0.5) { bl -= dt; if (bl < 0) { bl = 2.2 + rand() * 5; bt = 0; } } bt += dt; const b = bt < 0.34 ? smooth(0, 0.10, bt) * smooth(0.34, 0.14, bt) : 0, c = 1 - e.lid * (1 - b); U.uLid.value.set(c, c * 0.9, gy * 0.8, -gx); N.bigeye.visible = true;
      eye.updateWorldMatrix(true, false); v.copy(player ?? ctx.camera.position); m4.copy(N.bigball.matrixWorld).invert(); U.uCam.value.copy(v).applyMatrix4(m4);
    },
    dispose() { scene.remove(root); set.dispose(); for (const n in N) { N[n].geometry.dispose(); N[n].material.dispose(); } assets.cache.delete('g:bigeye'); },
  };
  return e.show(false);
}
const f = (x) => x.toFixed(5);
