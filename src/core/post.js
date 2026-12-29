// One picture target (half float, 4x MSAA) and one full screen pass: exposure, AgX, contrast, vignette, grain, hurt, blur, cracks, mirror swap, flash, dither.
// A small blur chain (1/4, 1/8, 1/16) feeds both the soft glow round candles and the dizzy blur. The canvas never changes size when the governor
// changes the resolution; only this target does, so nothing flickers.
import * as THREE from 'three';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
import { clamp } from './space.js';
import { createFilm, pars, main as filmMain } from './film.js';

const VS = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';
const DOWN = `varying vec2 vUv; uniform sampler2D t; uniform vec2 px; uniform float uCut;
  void main(){ vec3 c = texture2D(t, vUv).rgb * 4.0; c += texture2D(t, vUv + px * vec2(-1.,-1.)).rgb; c += texture2D(t, vUv + px * vec2(1.,-1.)).rgb; c += texture2D(t, vUv + px * vec2(-1.,1.)).rgb; c += texture2D(t, vUv + px * vec2(1.,1.)).rgb; c *= 0.125; gl_FragColor = vec4(min(c, vec3(uCut)), 1.0); }`;
const UP = `varying vec2 vUv; uniform sampler2D t; uniform sampler2D t2; uniform vec2 px; uniform float k;
  void main(){ vec3 c = texture2D(t, vUv + px * vec2(-1.,0.)).rgb + texture2D(t, vUv + px * vec2(1.,0.)).rgb + texture2D(t, vUv + px * vec2(0.,1.)).rgb + texture2D(t, vUv + px * vec2(0.,-1.)).rgb; c += 2.0 * (texture2D(t, vUv + px * vec2(-.5,.5)).rgb + texture2D(t, vUv + px * vec2(.5,.5)).rgb + texture2D(t, vUv + px * vec2(.5,-.5)).rgb + texture2D(t, vUv + px * vec2(-.5,-.5)).rgb); c /= 12.0; gl_FragColor = vec4(mix(texture2D(t2, vUv).rgb, c, k), 1.0); }`;
const FS = `#include <common>
#include <tonemapping_pars_fragment>
varying vec2 vUv; uniform sampler2D t, tB; uniform vec2 px; uniform float uTime, uVig, uHurt, uGrain, uBlur, uDesat, uCrack, uSwap, uWarp, uGlow, uAspect, uSharp, uBright, uContrast; uniform vec3 uTint; uniform vec4 uFlash; uniform vec3 uBlind;
float h12(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec2 h22(vec2 p){ vec3 q = fract(vec3(p.xyx) * vec3(.1031,.1030,.0973)); q += dot(q, q.yzx + 33.33); return fract((q.xx + q.yz) * q.zy); }
float crack(vec2 p, out vec2 off){ // broken glass: distance to the borders of random cells, finer near the hit point
  float r = length(p); vec2 q = p * (3.2 + 2.2 / (r + .35)); vec2 n = floor(q), f = fract(q), mg = vec2(0.), mr = vec2(0.); float md = 8.; for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { vec2 g = vec2(float(i), float(j)), o = h22(n + g), d = g + o - f; float e = dot(d, d); if (e < md) { md = e; mr = d; mg = g; } }
  md = 8.; for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) { vec2 g = mg + vec2(float(i), float(j)), o = h22(n + g), d = g + o - f; if (dot(mr - d, mr - d) > 1e-5) md = min(md, dot(.5 * (mr + d), normalize(d - mr))); } off = (h22(n + mg + 7.) - .5); return md; }
#ifdef FILM
FILMPARS
#endif
void main(){
  vec2 uv = vUv, c0 = (uv - .5) * vec2(uAspect, 1.); if (uSwap > .5) uv.x = 1. - uv.x;
  if (uWarp > 0.) uv += uWarp * vec2(sin(uv.y * 9. + uTime * 1.7) + .5 * sin(uv.y * 21. - uTime * 2.3), cos(uv.x * 7. + uTime * 1.3)) * .006;
  float ck = 0.; if (uCrack > 0.) { vec2 o; float d = crack(c0 - vec2(.12, .06), o), reach = smoothstep(uCrack * 1.5, uCrack * 1.5 - .25, length(c0 - vec2(.12, .06))); uv += o * .022 * reach; ck = smoothstep(.035, .0, d) * reach; }
  vec4 c4 = texture2D(t, uv); vec3 c = c4.rgb; float ma = c4.a;
  if (uSharp > 0.) { vec3 a = texture2D(t, uv + vec2(px.x, 0.)).rgb, b = texture2D(t, uv - vec2(px.x, 0.)).rgb, d = texture2D(t, uv + vec2(0., px.y)).rgb, e = texture2D(t, uv - vec2(0., px.y)).rgb; vec3 mn = min(c, min(min(a, b), min(d, e))), mx = max(c, max(max(a, b), max(d, e))); c = clamp(c + (4. * c - a - b - d - e) * uSharp, mn, mx); }
#ifdef FILM
FILMMAIN
#endif
  vec3 bl = texture2D(tB, uv).rgb; c = mix(c, bl, uGlow); c += max(bl - .55, 0.) * vec3(.075, .016, .003); float edge = dot(c0, c0); float bb = clamp(uBlur + uHurt * .55 * smoothstep(.05, .6, edge), 0., 1.); c = mix(c, bl, bb); c += ck * (c * .7 + bl * 1.1 + .0015);
  c = AgXToneMapping(max(c, 0.) * uTint);                                    // tone mapping and exposure
  float l = dot(c, vec3(.2126,.7152,.0722)); c = mix(vec3(l), c, 1.22 * (1. - uDesat)); c = max(c, 0.); c = pow(c, vec3(uContrast));   // AgX is soft; a horror picture needs real black
  c *= 1. - uVig * smoothstep(.12, 1.05, edge * 1.25); if (uHurt > 0.) { float v = smoothstep(.10, .75, edge + .10 * sin(uTime * 5.6) * uHurt) * uHurt; c = mix(c, vec3(l * .5 + .05, l * .05, l * .04), v * .85); }
  c = mix(c, uFlash.rgb, uFlash.a); c = c * uBright; c = mix(c, vec3(1.) - exp(-c * 1.6), clamp(uBright - 1., 0., 1.) * .5);
  c = pow(clamp(c, 0., 1.), vec3(1. / 2.2));
#ifndef FILM
  const vec4 uFl = vec4(1.);
#endif
  { float q = dot(c, vec3(.25, .62, .13)), w = 1. - q; c += uFl.w * (w * w * q * 2.2 * vec3(-.026, .003, .022) + q * sqrt(q) * vec3(.014, .003, -.020)); c = max(c, 0.); }   // film: cold shadows, warm lights
  float g = h12(gl_FragCoord.xy + fract(uTime * 7.13) * 619.) + h12(gl_FragCoord.xy + fract(uTime * 3.71) * 1031. + 17.) - 1.;
  c += g * (uGrain * .055 * (1. - .65 * l) + 1. / 255.); gl_FragColor = vec4(c, 1.); }`;

export function createPost(ctx) {
  const { renderer, q } = ctx, mk = (fs, u, defs) => new FullScreenQuad(new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: fs, uniforms: Object.fromEntries(Object.entries(u).map(([k, v]) => [k, { value: v }])), depthTest: false, depthWrite: false, toneMapped: false, defines: defs ?? {} }));
  const half = { type: THREE.HalfFloatType, format: THREE.RGBAFormat, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false };
  const main = new THREE.WebGLRenderTarget(4, 4, { ...half, depthBuffer: true, samples: 4 }), chain = [0, 1, 2].map(() => new THREE.WebGLRenderTarget(4, 4, half)), ups = [0, 1].map(() => new THREE.WebGLRenderTarget(4, 4, half));
  const down = mk(DOWN, { t: null, px: new THREE.Vector2(), uCut: 40 }), up = mk(UP, { t: null, t2: null, px: new THREE.Vector2(), k: 0.6 });
  if (q.film) { main.depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType); main.depthTexture.minFilter = main.depthTexture.magFilter = THREE.NearestFilter; }
  const FS1 = q.film ? FS.replace('FILMPARS', pars(q.film)).replace('FILMMAIN', filmMain(q.film)) : FS;
  const fin = mk(FS1, { t: main.texture, tB: ups[0].texture, px: new THREE.Vector2(), toneMappingExposure: 1, uTime: 0, uVig: 0.5, uHurt: 0, uGrain: 0.5, uBlur: 0, uDesat: 0, uCrack: 0, uSwap: 0, uWarp: 0, uGlow: 0.045, uAspect: 1.7, uSharp: 0.12, uBright: 1, uContrast: 1.18, uTint: new THREE.Vector3(1, 1, 1), uFlash: new THREE.Vector4(1, 1, 1, 0), uBlind: new THREE.Vector3() }, q.film ? { FILM: 1 } : null);
  const U = fin.material.uniforms, KEY = { vignette: 'uVig', hurt: 'uHurt', grain: 'uGrain', blur: 'uBlur', desat: 'uDesat', crack: 'uCrack', swap: 'uSwap', warp: 'uWarp', glow: 'uGlow', contrast: 'uContrast' };
  const val = { vignette: 0.5, hurt: 0, grain: 0.5, blur: 0, exposure: 14, desat: 0, crack: 0, swap: 0, warp: 0, glow: 0.045, contrast: 1.18, tint: [1, 1, 1], air: 1, mirror: 2.2, grade: 1, lens: 0, focus: 3 }, tw = [];
  let W = 0, H = 0, scale = 1, flash = null, bloom = true, boost = 1; const film = q.film ? createFilm(ctx, main, chain, mk, U) : null;
  function alloc() { const w = Math.max(16, Math.round(W * scale)), h = Math.max(16, Math.round(H * scale)); main.setSize(w, h); let a = w, b = h; chain.forEach((r) => { a = Math.max(2, a >> (r === chain[0] ? 2 : 1)); b = Math.max(2, b >> (r === chain[0] ? 2 : 1)); r.setSize(a, b); }); ups[0].setSize(chain[0].width, chain[0].height); ups[1].setSize(chain[1].width, chain[1].height); U.px.value.set(1 / w, 1 / h); U.uAspect.value = W / H; film?.resize(w, h); }
  const setOne = (k, v) => { if (k === 'tint') { val.tint[0] = v[0]; val.tint[1] = v[1]; val.tint[2] = v[2]; } else val[k] = v; };
  const blit = (quad, target) => { renderer.setRenderTarget(target); quad.render(renderer); };
  const post = {
    target: main, val, film,
    /** css size, canvas pixel ratio, inner scale 0..1 (governor) */
    resize(w, h, ratio) { W = Math.round(w * ratio); H = Math.round(h * ratio); renderer.setPixelRatio(ratio); renderer.setSize(w, h, false); alloc(); }, scale(k) { if (Math.abs(k - scale) > 1e-3) { scale = k; alloc(); } }, bloom(on) { bloom = on; },
    set(o) { for (const k in o) { setOne(k, o[k]); for (let i = tw.length - 1; i >= 0; i--) if (tw[i].k === k) tw.splice(i, 1); } },
    to(o, sec) { for (const k in o) { for (let i = tw.length - 1; i >= 0; i--) if (tw[i].k === k) tw.splice(i, 1); tw.push({ k, a: k === 'tint' ? [...val.tint] : val[k], b: o[k], t: 0, sec: Math.max(sec, 1e-3) }); } },
    flash(rgb, k = 1, sec = 0.3) { const soft = ctx.settings?.get?.('flash') === false; flash = { rgb, k: soft ? k * 0.25 : k, t: 0, sec: soft ? Math.max(sec, 0.6) : sec }; },
    boost(k) { boost = k; },
    update(dt, t) {
      for (let i = tw.length - 1; i >= 0; i--) { const w = tw[i]; w.t += dt; const k = clamp(w.t / w.sec), e = k * k * (3 - 2 * k); if (w.k === 'tint') for (let j = 0; j < 3; j++) val.tint[j] = w.a[j] + (w.b[j] - w.a[j]) * e; else val[w.k] = w.a + (w.b - w.a) * e; if (k >= 1) tw.splice(i, 1); }
      for (const k in KEY) U[KEY[k]].value = val[k]; U.toneMappingExposure.value = val.exposure * boost; U.uTint.value.fromArray(val.tint); U.uTime.value = t % 1000; const br = ctx.settings?.get?.('bright') ?? 1; U.uBright.value = br;
      film?.update(dt, val, bloom);
      if (flash) { flash.t += dt; const k = 1 - clamp(flash.t / flash.sec); U.uFlash.value.set(flash.rgb[0], flash.rgb[1], flash.rgb[2], flash.k * k * k); if (k <= 0) flash = null; } else U.uFlash.value.w = 0;
    },
    render(scene, camera) {
      renderer.setRenderTarget(main); renderer.clear(); renderer.render(scene, camera); ctx.drawn = renderer.info.render.calls; ctx.tris = renderer.info.render.triangles;
      if (bloom || val.blur > 0 || val.hurt > 0) {
        let src = main; for (const r of chain) { down.material.uniforms.t.value = src.texture; down.material.uniforms.px.value.set(1 / src.width, 1 / src.height); if (r === chain[0]) down.material.uniforms.px.value.multiplyScalar(1.5); blit(down, r); src = r; }
        up.material.uniforms.t.value = chain[2].texture; up.material.uniforms.t2.value = chain[1].texture; up.material.uniforms.px.value.set(1 / chain[2].width, 1 / chain[2].height); up.material.uniforms.k.value = 0.65; blit(up, ups[1]);
        up.material.uniforms.t.value = ups[1].texture; up.material.uniforms.t2.value = chain[0].texture; up.material.uniforms.px.value.set(1 / ups[1].width, 1 / ups[1].height); up.material.uniforms.k.value = 0.6; blit(up, ups[0]);
      } else U.uGlow.value = 0;
      film?.draw(blit, val, U.uTime.value, bloom); blit(fin, null);
    },
    dispose() { main.dispose(); chain.forEach((r) => r.dispose()); ups.forEach((r) => r.dispose()); },
  };
  return post;
}
