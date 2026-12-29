// The television of the living room. It shows cards, snow, fire and live pictures: a second camera films real actors and rooms on a layer only the set can see,
// so the thirteen faces on it look at the player, and the picture from the ceiling camera is the room he stands in right now.
import * as THREE from 'three';
import { clamp, damp, v3, rand, rad } from '../core/space.js';

export const TVL = 5; // layer of everything that exists on television only
const v = new THREE.Vector3(), w = new THREE.Vector3(), old = new THREE.Color();
const VS = 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); }';
const FS = `varying vec2 vU; uniform sampler2D tA, tC; uniform vec4 uMix; uniform vec4 uRip[ 3 ]; uniform vec3 uTint; uniform float uTime, uOn, uGlitch, uMono, uGain, uExp, uRoll, uBurn;
float h1( float n ){ return fract( sin( n * 91.345 ) * 47453.5453 ); }
float h2( vec2 p ){ vec3 q = fract( vec3( p.xyx ) * .1031 ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.x + q.y ) * q.z ); }
float n2( vec2 p ){ vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3. - 2. * f ); return mix( mix( h2( i ), h2( i + vec2( 1, 0 ) ), f.x ), mix( h2( i + vec2( 0, 1 ) ), h2( i + vec2( 1, 1 ) ), f.x ), f.y ); }
float fb( vec2 p ){ float a = .5, s = 0.; for ( int i = 0; i < 4; i ++ ) { s += a * n2( p ); p = p * 2.07 + vec2( 3.1, 7.7 ); a *= .5; } return s; }
vec3 flame( vec2 u, float lift ){ float x = u.x * 3.6, t = uTime; float sw = fb( vec2( x * .7, u.y * 1.3 - t * .9 ) ) - .5; float n = fb( vec2( x + sw * 1.5, u.y * 1.7 - t * 1.75 ) ), m = fb( vec2( x * 2.3 - sw, u.y * 3.2 - t * 2.9 ) );
  float f = clamp( lift - u.y * 1.05 + ( n - .5 ) * 1.7 + ( m - .5 ) * .45, 0., 1.35 ); f = f * f * .85; return vec3( 1.15, .30 * f + .10, .05 * f * f + .004 ) * f; }
void main(){
  vec2 u = vU; float glow = 0.; for ( int i = 0; i < 3; i ++ ) { vec2 d = ( u - uRip[ i ].xy ) * vec2( 1.777, 1. ); float r = length( d ), a = uRip[ i ].z; u += normalize( d + 1e-4 ) * sin( r * 38. - uTime * 11. ) * exp( - r * 6.5 ) * a * .035; glow += a * ( exp( - r * r * 42. ) * .9 + .35 * exp( - r * 6. ) * ( .5 + .5 * sin( r * 38. - uTime * 11. ) ) ); }
  float o = clamp( uOn, 0., 1. ), wd = mix( .02, 1., smoothstep( 0., .45, o ) ), ht = mix( .0035, 1., smoothstep( .40, 1., o ) ); vec2 q = ( u - .5 ) / vec2( wd, ht ) + .5; if ( o <= 0. || q.x < 0. || q.x > 1. || q.y < 0. || q.y > 1. ) { gl_FragColor = vec4( vec3( .7, .8, 1. ) * glow * .02, 1. ); return; }
  float t24 = floor( uTime * 24. ), bk = floor( q.y * 11. + h1( t24 ) * 4. ), band = step( 1. - uGlitch * .42, h1( bk + t24 * 3.1 ) ), lead = uGlitch * ( h1( floor( q.y * 180. ) + t24 * 7. ) - .5 );
  vec2 s = q; s.x += band * ( h1( bk + t24 ) - .5 ) * .30 * uGlitch + lead * .016; s.y = fract( s.y + uRoll ); float bar = smoothstep( .03, .0, abs( fract( s.y + uTime * .11 ) - .5 ) - .012 );
  vec3 c = vec3( 0. );
  if ( uMix.w > .003 ) c += flame( s, 1.02 + .25 * uBurn ) * uMix.w;
  if ( uMix.x > .003 ) { vec2 z = s; if ( uMix.w > .003 ) z += ( vec2( n2( vec2( s.x * 9., s.y * 14. - uTime * 3.4 ) ), n2( vec2( s.x * 9. + 5., s.y * 14. - uTime * 3.1 ) ) ) - .5 ) * .016 * uMix.w; float ca = .0012 + .010 * uGlitch; vec4 a = texture2D( tA, z ); vec3 l = vec3( texture2D( tA, z + vec2( ca, 0. ) ).r, a.g, texture2D( tA, z - vec2( ca, 0. ) ).b ); l = 1. - exp( - min( max( l, vec3( 0. ) ), vec3( 9. ) ) * uExp ); l = pow( l, vec3( 1.12 ) ); l = mix( l, vec3( dot( l, vec3( .3, .59, .11 ) ) ), uMono ); float k = uMix.x * mix( 1., clamp( a.a, 0., 1. ), step( .003, uMix.w ) ); c = mix( c, l, k );
    if ( uMix.w > .003 ) { vec3 f = flame( s * vec2( 1.25, 1. ) + vec2( .37, 0. ), .30 + .55 * uBurn ); c = mix( c, max( c, f ), min( uMix.w, 1. ) ); } }
  vec4 k = texture2D( tC, q ); c = mix( c, k.rgb, k.a * uMix.z );
  vec2 g = floor( s * vec2( 400., 225. ) ); float sn = h2( g + vec2( h1( t24 ) * 311., h1( t24 + 4. ) * 173. ) ), sl = h2( vec2( g.x * .22, g.y ) + t24 * 1.7 ); sn = mix( sn * sn, sl, .35 ); c = mix( c, vec3( sn * ( .55 + .5 * h1( floor( s.y * 26. ) + t24 ) ) ) * vec3( .86, .95, 1.08 ), clamp( uMix.y + band * uGlitch * .5, 0., 1. ) );
  c *= 1. + bar * .22; float px = fwidth( q.y ) * 360.; c *= 1. - .20 * ( .5 + .5 * sin( q.y * 2262. ) ) * smoothstep( .9, .25, px );
  vec2 e = abs( q - .5 ) * 2.; c *= 1. - .30 * dot( e * e, e * e ) * .5; c = mix( c, vec3( 1. ), ( 1. - smoothstep( .5, 1., o ) ) * .9 ); c += glow * vec3( .8, .9, 1. );
  gl_FragColor = vec4( c * uTint * uGain, 1. ); }`;

export function createTV(ctx, P, { size } = {}) {
  const { scene, renderer, mats } = ctx, phone = !!ctx.q.phone, [W, H] = size ?? (phone ? [384, 216] : [640, 360]), M = P.meta.tv, screen = P.node('tv_screen'), frame = P.node('tv_frame'), plug = P.node('plug');
  const opt = { type: THREE.HalfFloatType, format: THREE.RGBAFormat, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false, depthBuffer: true, samples: phone ? 0 : 2 };
  const rt = [0, 1].map(() => new THREE.WebGLRenderTarget(W, H, opt)); let cur = 0, acc = 1e9, filming = false, eye = null;
  const cam = new THREE.PerspectiveCamera(40, W / H, 0.08, 40); cam.layers.set(TVL);
  const cv = document.createElement('canvas'); cv.width = 640; cv.height = 360; const g2 = cv.getContext('2d'), tC = new THREE.CanvasTexture(cv); tC.colorSpace = THREE.SRGBColorSpace; tC.generateMipmaps = false; tC.minFilter = THREE.LinearFilter;
  const U = { tA: { value: rt[0].texture }, tC: { value: tC }, uMix: { value: new THREE.Vector4() }, uRip: { value: [0, 1, 2].map(() => new THREE.Vector4()) }, uTint: { value: new THREE.Color(1, 1, 1) }, uTime: { value: 0 }, uOn: { value: 0 }, uGlitch: { value: 0 }, uMono: { value: 0 }, uGain: { value: 0.085 }, uExp: { value: 24 }, uRoll: { value: 0 }, uBurn: { value: 0 } };
  const mat = new THREE.ShaderMaterial({ uniforms: U, vertexShader: VS, fragmentShader: FS, toneMapped: false }); let src = null; screen.traverse((o) => { if (o.isMesh) src = o; });
  const glow = new THREE.Mesh(new THREE.PlaneGeometry(M[3] + 0.004, M[4] + 0.004), mat); glow.position.copy(v3(M[0], M[1] - 0.0265, M[2])); glow.rotation.y = 0; glow.name = 'tv_glow'; glow.visible = false; scene.add(glow); void src;
  const filmed = new Map(), layer = (o, k) => o.traverse((m) => { if (k === 'only') m.layers.set(TVL); else { m.layers.enable(0); if (k === 'also') m.layers.enable(TVL); else m.layers.disable(TVL); } });
  const lamps = []; scene.traverse((o) => { if (o.isLight && !(o.layers.mask & (1 << TVL))) { o.layers.enable(TVL); lamps.push(o); } }); // the same lamps for both cameras, or every shader is built twice

  const tv = {
    glow, cam, U, frame, screen, plug, power: 0, powerTo: 0, powerSec: 0.35, flick: 0, light: 1, mix: { live: 0, noise: 1, card: 0, fire: 0 }, to: { live: 0, noise: 1, card: 0, fire: 0 }, speed: 14, glitch: 0.12, _g: 0, fps: 25, bg: null, hum: null, lit: null /* {P, level: [6]}: on television the room has other lamps on */, centre: v3(M[0], M[1] - 0.0265, M[2]),
    /** what is on: any of live, noise, card, fire (0..1). sec 0 = cut */
    show(o, sec = 0.12) { for (const k in tv.to) { tv.to[k] = o[k] ?? 0; if (!sec) tv.mix[k] = tv.to[k]; } tv.speed = sec ? 3 / sec : 1e3; if (o.mono != null) U.uMono.value = o.mono; if (o.tint) U.uTint.value.setRGB(...o.tint); if (o.exp) U.uExp.value = o.exp; return tv; },
    on(sec = 0.35) { tv.powerTo = 1; tv.powerSec = sec; if (!sec) tv.power = 1; glow.visible = true; return tv; }, off(sec = 0.28) { tv.powerTo = 0; tv.powerSec = sec; if (!sec) { tv.power = 0; glow.visible = false; } return tv; },
    /** a jolt of the picture */
    hit(k = 1) { tv._g = Math.max(tv._g, k); return tv; },
    /** something pushes through the glass: point i at a world position, strength a */
    ripple(i, p, a = 1) { const q = U.uRip.value[i]; if (p) { q.x = (p.x - M[0]) / M[3] + 0.5; q.y = (p.y - M[2]) / M[4] + 0.5; } q.z = a; },
    /** who = Object3D or place or actor; how: 'only' on television, 'also' there, 'off' */
    film(who, how = 'only') { const o = who.group ?? who.root ?? who; layer(o, how); if (how === 'off') filmed.delete(o); else filmed.set(o, how); return tv; },
    /** the set itself is in the picture (a picture in a picture in a picture) */
    mirror(on) { if (on) glow.layers.enable(TVL); else glow.layers.disable(TVL); return tv; },
    /** camera: fn(cam, t) every picture, or {p, to, fov} in house numbers */
    shoot(f, fps = 25) { filming = !!f; tv.fps = fps; acc = 1e9; if (!f) { eye = null; return tv; } eye = typeof f === 'function' ? f : (c) => { c.position.copy(v3(...f.p)); c.up.set(0, 1, 0); c.lookAt(v3(...f.to)); if (c.fov !== f.fov) { c.fov = f.fov ?? 60; c.updateProjectionMatrix(); } }; return tv; },
    /** an actor stands in the studio (far outside of the house) in front of the lens */
    studio(a, { key = [1, 0.93, 0.84], k = 0.05, low = true, amb = 0.0016 } = {}) {
      const c = a.set; a.lens = cam.position; tv.film(a, 'only'); a.hang = { p: new THREE.Vector3(80, 0, 80), yaw: 0, pitch: 0, roll: 0 }; a.set.fix = (u) => { a.eye(v); for (let i = 0; i < 6; i++) u.uCube.value[i].set(amb, amb * 1.05, amb * 1.2); const f = Math.sin(a.hang.yaw), z = -Math.cos(a.hang.yaw); u.uKp.value[0].set(v.x + f * 0.75 + z * 0.35, v.y + (low ? -0.75 : 0.7), v.z + z * 0.75 - f * 0.35, 0.12); u.uKc.value[0].set(key[0] * k, key[1] * k, key[2] * k); u.uKp.value[1].set(v.x - f * 0.6 - z * 0.7, v.y + 0.5, v.z - z * 0.6 + f * 0.7, 0.1); u.uKc.value[1].set(0.35 * k, 0.5 * k, 0.75 * k); u.uKc.value[2].set(0, 0, 0); }; c.on = true; return tv;
    },
    /** back into the room */
    leave(a) { if (!a) return; tv.film(a, 'off'); a.lens = null; a.hang = null; if (a.set) { a.set.fix = null; a.set.fresh = true; } return tv; },
    /** look a filmed actor in the face from d metres */
    close(a, { d = 0.8, fov = 40, dx = 0, dy = 0, drift = 0.01, fps = 25 } = {}) { const o = { d, fov, dx, dy }; tv.lens = o; return tv.shoot((c, t) => { a.eye(v); const yaw = a.hang?.yaw ?? a.yaw, x = Math.sin(yaw), z = -Math.cos(yaw); c.position.set(v.x + x * o.d + z * o.dx, v.y + o.dy + Math.sin(t * 0.8) * drift, v.z + z * o.d - x * o.dx + Math.cos(t * 0.6) * drift); c.up.set(0, 1, 0); w.set(v.x + z * o.dx * 0.4, v.y + o.dy * 0.3, v.z - x * o.dx * 0.4); c.lookAt(w); if (c.fov !== o.fov) { c.fov = o.fov; c.updateProjectionMatrix(); } }, fps); },
    /** paint(g, w, h) on the card layer; alpha 0 lets the picture through */
    draw(fn) { g2.clearRect(0, 0, 640, 360); g2.save(); fn(g2, 640, 360); g2.restore(); tC.needsUpdate = true; return tv; },
    pass: {
      before(r) {
        if (!filming || !glow.visible || tv.power <= 0 || (tv.mix.live < 0.01 && tv.to.live < 0.01)) return; if (acc < 1 / tv.fps) return; acc = acc > 1 ? 0 : acc % (1 / tv.fps);
        eye(cam, ctx.clock.t); cam.updateMatrixWorld(); const was = r.getRenderTarget(), bg = scene.background; scene.background = null; r.getClearColor(old); const al = r.getClearAlpha(); const n = 1 - cur; U.tA.value = rt[cur].texture; r.setRenderTarget(rt[n]); if (tv.bg) r.setClearColor(tv.bg, 1); else r.setClearColor(0x000000, 0); r.clear(); const L = tv.lit, G = L?.P.u.uGc.value; if (L) { L.k ??= G.map((q) => q.clone()); G.forEach((q, i) => { L.k[i].copy(q); q.fromArray(L.color?.[i] ?? L.P.meta.colors?.[i] ?? [1, 1, 1]).multiplyScalar(L.level[i]); }); } r.render(scene, cam); if (L) G.forEach((q, i) => q.copy(L.k[i])); r.setClearColor(old, al); scene.background = bg; r.setRenderTarget(was); cur = n; U.tA.value = rt[cur].texture;
      }, after() {},
    },
    update(dt, t) {
      U.uTime.value = t % 600; acc += dt; if (tv.power !== tv.powerTo) { tv.power = clamp(tv.power + Math.sign(tv.powerTo - tv.power) * dt / tv.powerSec); if (tv.power <= 0 && tv.powerTo <= 0) glow.visible = false; } U.uOn.value = tv.power;
      const m = tv.mix; for (const k in m) m[k] = damp(m[k], tv.to[k], tv.speed, dt); U.uMix.value.set(m.live, m.noise, m.card, m.fire); tv._g = Math.max(0, tv._g - dt * 3.2); U.uGlitch.value = clamp(tv.glitch + tv._g); if (tv._g > 0.5) U.uRoll.value = (U.uRoll.value + dt * 2.2) % 1; else U.uRoll.value = damp(U.uRoll.value > 0.5 ? U.uRoll.value - 1 : U.uRoll.value, 0, 12, dt); if (U.uRoll.value < 0) U.uRoll.value += 1;
      // the light of the picture on the room
      const T = U.uTint.value, s = clamp(tv.power * 1.6 - 0.3) * tv.light, n = 0.75 + 0.35 * Math.sin(t * 61) * Math.sin(t * 23.7) + 0.2 * (rand() - 0.5), f = 0.82 + 0.16 * Math.sin(t * 9.1 + Math.sin(t * 6.3) * 1.4) + 0.10 * Math.sin(t * 21.7); tv.flick = n;
      const L = s * (m.noise * n * 0.95 + m.live * (1 - m.noise) * (0.42 - 0.3 * tv._g * n) * (1 - m.fire) + m.card * 0.75 * (1 - m.noise)), F = s * m.fire * f * (1.25 + 0.6 * U.uBurn.value), a = L + F + 1e-5; P.setLight(3, a, [(0.62 * L * T.r + 1.0 * F) / a, (0.78 * L * T.g + 0.36 * F) / a, (1.0 * L * T.b + 0.075 * F) / a]);
    },
    dispose() { ctx.passes.delete(tv.pass); ctx.fxs.delete(tv); for (const o of [...filmed.keys()]) layer(o, 'off'); filmed.clear(); scene.remove(glow); glow.geometry.dispose(); mat.dispose(); tC.dispose(); rt.forEach((r) => r.dispose()); P.setLight(3, 0, P.meta.colors?.[3] ?? [0.5, 0.7, 1]); if (frame) frame.visible = true; if (plug) { plug.position.copy(p0); plug.rotation.set(0, 0, 0); } },
  };
  const p0 = plug?.position.clone(); tv.unplug = (k) => { if (!plug) return; plug.position.set(p0.x, p0.y - 0.20 * k * k, p0.z + 0.10 * Math.min(k * 3, 1)); plug.rotation.x = 1.2 * k; };
  ctx.passes.add(tv.pass); void mats; void renderer; void rad; return tv;
}

// ---- what the family used to watch ------------------------------------------------------------------------------------------------------
const F1 = '"Teko","Arial Narrow",sans-serif', two = (n) => String(n).padStart(2, '0');
export const CARDS = {
  weather(t = 0) { return (g, w, h) => { const a = g.createLinearGradient(0, 0, 0, h); a.addColorStop(0, '#0b2036'); a.addColorStop(1, '#1d4a63'); g.fillStyle = a; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(180,215,235,.35)'; g.lineWidth = 2; for (let i = 0; i < 90; i++) { const x = (i * 97 + t * 260) % (w + 80) - 40, y = (i * 53 + t * 620) % h; g.beginPath(); g.moveTo(x, y); g.lineTo(x - 6, y + 20); g.stroke(); } g.fillStyle = '#dfe9ee'; for (const [x, y, r] of [[150, 118, 34], [190, 98, 46], [238, 112, 38], [196, 126, 34]]) { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); } g.fillStyle = '#ffffff'; g.font = `600 64px ${F1}`; g.fillText('Aaj raat', 330, 100); g.font = `400 38px ${F1}`; g.fillText('Bhaari baarish. 11°', 330, 144); g.fillText('Bahar na niklein.', 330, 184); g.fillStyle = '#8c1f22'; g.fillRect(0, 292, w, 44); g.fillStyle = '#fff'; g.font = `500 28px ${F1}`; const s = 'Highway 2 baje tak band   •   Mehmaan apna saamaan apne paas rakhein   •   Ghar mein sabhi surakshit hain   •   '; const L = g.measureText(s).width; for (let x = -((t * 90) % L); x < w; x += L) g.fillText(s, x, 323); g.fillStyle = '#ffd27a'; g.font = `600 26px ${F1}`; g.fillText('MAUSAM 24', 30, 44); }; },
  song(t = 0) { return (g, w, h) => { const a = g.createLinearGradient(0, 0, 0, h); a.addColorStop(0, '#2b1436'); a.addColorStop(1, '#a4543a'); g.fillStyle = a; g.fillRect(0, 0, w, h); g.fillStyle = '#ffe3a8'; g.beginPath(); g.arc(500, 92, 40, 0, 7); g.fill(); g.fillStyle = '#1a0d22'; g.beginPath(); g.moveTo(0, h); for (let x = 0; x <= w; x += 20) g.lineTo(x, 270 + 22 * Math.sin(x * 0.012 + 1) + 6 * Math.sin(x * 0.05)); g.lineTo(w, h); g.fill(); g.fillRect(238, 170, 160, 110); g.beginPath(); g.moveTo(222, 172); g.lineTo(318, 100); g.lineTo(414, 172); g.fill(); g.fillStyle = '#ffcf74'; for (const x of [262, 344]) g.fillRect(x, 200, 30, 34); g.fillStyle = '#1a0d22'; const b = 9 * Math.abs(Math.sin(t * 3)); for (const [x, s] of [[120, 1], [168, 0.72], [500, 1]]) { g.beginPath(); g.arc(x, 236 - b * s, 15 * s, 0, 7); g.fill(); g.fillRect(x - 11 * s, 246 - b * s, 22 * s, 48 * s); } g.fillStyle = '#fff'; g.font = `600 34px ${F1}`; g.textAlign = 'center'; g.fillText('So ja re, ghar tujhe dekh raha hai', w / 2, 336); }; },
  colour() { return (g, w, h) => { ['#c9c9c9', '#c4bd1c', '#1cbcc0', '#1cb726', '#c01cba', '#bf1d1d', '#1c22bd'].forEach((c, i) => { g.fillStyle = c; g.fillRect((i * w) / 7, 0, w / 7 + 1, h * 0.72); }); g.fillStyle = '#0d0d0d'; g.fillRect(0, h * 0.72, w, h); g.fillStyle = '#e6e6e6'; g.font = `600 44px ${F1}`; g.textAlign = 'center'; g.fillText('PRASARAN SAMAPT', w / 2, h * 0.89); }; },
  cctv(name, h0, m0, s0) { return (g, w, h) => { g.fillStyle = 'rgba(0,0,0,.45)'; g.fillRect(16, 14, 250, 34); g.fillRect(w - 196, h - 50, 180, 34); g.fillStyle = '#e8f1ea'; g.font = '600 22px ui-monospace,Menlo,monospace'; g.fillText(name, 26, 38); g.fillText(`${two(h0)}:${two(m0)}:${two(s0)}`, w - 160, h - 26); if (s0 % 2) { g.fillStyle = '#d8342b'; g.beginPath(); g.arc(w - 40, 32, 8, 0, 7); g.fill(); } }; },
};
