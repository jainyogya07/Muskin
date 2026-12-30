// The film look. One depth picture of the finished frame, read by three things:
//   floor  mirror pictures on glossy level things (marble, parquet, table tops, puddles): a ray through the depth picture, half size
//   focus  cutscenes: what is off the focus plane gets soft, half size
//   air    light that hangs in the air round lamps and in the beam of the torch. Lamps have a closed form, the torch takes a few steps. Runs inside the last pass
// level 2 all of it (laptop) · 1 only the air (good phone, weak laptop) · 0 nothing, and no depth picture
import * as THREE from 'three';
import { clamp, damp } from './space.js';

export const NA = 8;                                                        // lamps that make the air glow
const DEPTH = `uniform sampler2D tD; uniform vec2 uK, uNF; float vz(vec2 u){ float d = texture2D(tD, u).x; return uNF.x * uNF.y / ((uNF.y - uNF.x) * d - uNF.y); }
float ign(vec2 p){ return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }`;

export const REFL = `varying vec2 vUv; uniform sampler2D t, tA, tB, tC; uniform mat4 uV, uVi; uniform vec4 uS; ${DEPTH}   // uS: x softness, y rain, z time, w longest ray in metres
vec2 scr(vec3 p){ return p.xy / (-p.z * uK) * .5 + .5; }
float h2(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec2 ring(vec2 p, float t){ vec2 g = vec2(0.); for (int k = 0; k < 2; k++) { vec2 q = p * (k == 0 ? 5. : 7.3) + float(k) * 11.7, c = floor(q); float h = h2(c), a = fract(t * 1.25 + h), n = floor(t * 1.25 + h); vec2 o = vec2(h2(c + n * 1.7), h2(c - n * 2.3)) * .4 + .3, d = fract(q) - o; float r = length(d) + 1e-4, w = r - a * .42; g += d / r * sin(w * 62.) * smoothstep(.075, 0., abs(w)) * (1. - a) * (1. - a) * smoothstep(.5, .40, r); } return g; }
void main(){
  gl_FragColor = vec4(0.); if (texture2D(t, vUv).a > .985) return;
  float z0 = vz(vUv); if (z0 < -60.) return; vec3 P = vec3((vUv * 2. - 1.) * uK, -1.) * -z0, up = uV[1].xyz, N = up;
  if (uS.y > 0.) { vec3 w = (uVi * vec4(P, 1.)).xyz; float n = smoothstep(16., 4., -z0) * uS.y; if (n > .01) { vec2 g = ring(w.xz, uS.z) * n * .10; N = normalize(up + uV[0].xyz * g.x + uV[2].xyz * g.y); } }
  vec3 V = normalize(P), R = reflect(V, N); float len = uS.w; if (R.z > 0.) len = min(len, (-.08 - P.z) / R.z * .98); P += up * .012;
  vec3 E = P + R * len; vec2 a = scr(P), d = scr(E) - a; float ia = 1. / P.z, ib = 1. / E.z; vec2 lim = (step(vec2(0.), d) - a) / (d + step(abs(d), vec2(1e-6)) * 1e-5); float m = clamp(min(lim.x, lim.y), 0., 1.); if (m < .002) return;
  float j = ign(gl_FragCoord.xy), t0 = 0., t1 = -1., pz = P.z; const int NS = 22;
  for (int i = 0; i < NS; i++) { float q = (float(i) + .35 + .65 * j) / float(NS), tt = m * mix(q, q * q, .55), rz = 1. / mix(ia, ib, tt), e = vz(a + d * tt) - rz; if (e > 0. && e < abs(rz - pz) * 1.3 + .10 - rz * .015) { t1 = tt; break; } t0 = tt; pz = rz; }
  if (t1 < 0.) return; for (int i = 0; i < 5; i++) { float mid = (t0 + t1) * .5; if (vz(a + d * mid) > 1. / mix(ia, ib, mid)) t1 = mid; else t0 = mid; }
  vec2 h = a + d * t1; float zh = 1. / mix(ia, ib, t1), way = distance(P, vec3((h * 2. - 1.) * uK, -1.) * -zh), b = clamp(uS.x * way / (1. - z0 * .22), 0., 1.) * 3., v = b * .006;
  vec3 c0 = min(texture2D(t, h).rgb, vec3(2.2)), c1 = min(texture2D(tA, h).rgb, vec3(2.2)), c2 = (min(texture2D(tB, h + vec2(0., v)).rgb, vec3(2.2)) + min(texture2D(tB, h - vec2(0., v)).rgb, vec3(2.2))) * .5, c3 = (min(texture2D(tC, h + vec2(0., v * 1.6)).rgb, vec3(2.2)) + min(texture2D(tC, h - vec2(0., v * 1.6)).rgb, vec3(2.2))) * .5;
  vec3 c = mix(mix(mix(c0, c1, clamp(b * 2., 0., 1.)), c2, clamp(b - .5, 0., 1.)), c3, clamp(b - 1.6, 0., 1.));
  vec2 e2 = smoothstep(vec2(0.), vec2(.06, .10), h) * smoothstep(vec2(0.), vec2(.06, .10), 1. - h); gl_FragColor = vec4(c, e2.x * e2.y * (1. - smoothstep(uS.w * .6, uS.w, way)) * smoothstep(.75, .2, R.z)); }`;

export const FOCUS = `varying vec2 vUv; uniform sampler2D t; uniform vec2 uP, uF; ${DEPTH}   // uF: distance in metres, blur in pixels for one dioptre
float coc(float z){ return min(abs(1. / uF.x - 1. / z) * uF.y, 11.); }
void main(){ float zc = -vz(vUv), sc = coc(zc), tot = 1., rad = 1.2, fg = 0., a0 = ign(gl_FragCoord.xy) * 6.2832; vec3 col = min(texture2D(t, vUv).rgb, vec3(6.));
  for (int i = 0; i < 34; i++) { float an = a0 + float(i) * 2.39996; vec2 u = vUv + vec2(cos(an), sin(an)) * rad * uP; float z = -vz(u), s = coc(z); if (z > zc) s = min(s, sc * 2.); float m = smoothstep(rad - .7, rad + .7, s); if (z < zc - .15) fg = max(fg, m * (1. - rad * .05)); col += mix(col / tot, min(texture2D(t, u).rgb, vec3(6.)), m); tot += 1.; rad += 1.75 / rad; }
  gl_FragColor = vec4(col / tot, max(smoothstep(.5, 1.6, sc), fg)); }`;

export const LINE = `varying vec2 vUv; uniform sampler2D t; uniform vec2 px; float hot(vec2 u){ vec3 c = texture2D(t, u).rgb; float l = max(c.r, max(c.g, c.b)); return min(max(l - .9, 0.), 5.); }
void main(){ float s = hot(vUv); for (int i = 1; i <= 11; i++) { float x = float(i) * (1. + float(i) * .16), w = exp(-float(i) * .30); s += w * (hot(vUv + vec2(px.x * x, 0.)) + hot(vUv - vec2(px.x * x, 0.))); } gl_FragColor = vec4(vec3(s * .16), 1.); }`;

/** goes into the last pass: declarations, and the code after the picture was read into c with its alpha in ma */
export const pars = (level) => `${DEPTH}
uniform vec4 uAp[${NA}]; uniform vec3 uAc[${NA}]; uniform vec4 uTp, uTd; uniform vec3 uTc; uniform mat4 uVi; uniform vec4 uFl;   // uFl: x mirror strength, y focus on, z lines, w grade
${level > 1 ? 'uniform sampler2D tR, tF, tL;' : ''}
vec3 airlight(vec2 uv, float z){
  vec3 d = vec3((uv * 2. - 1.) * uK, -1.); float l = length(d), D = min(-z * l, 40.); d /= l; vec3 s = vec3(0.);
  for (int i = 0; i < ${NA}; i++) { if (uAp[i].w <= 0.) continue; float b = dot(uAp[i].xyz, d), h = sqrt(max(dot(uAp[i].xyz, uAp[i].xyz) - b * b, uAp[i].w)); s += uAc[i] * (atan((D - b) / h) + atan(b / h)) / h * exp(-h * 1.15); }
  if (uTp.w > 0.) { float e = min(D, 7.), j = ign(gl_FragCoord.xy + uTd.w), q0 = 0., g = 0.; for (int i = 0; i < ${level > 1 ? 8 : 5}; i++) { float q = (float(i) + j) / ${level > 1 ? '8.' : '5.'}; q = e * q * sqrt(q); vec3 p = d * q, k = p - uTp.xyz, w = (uVi * vec4(p, 1.)).xyz; float r2 = dot(k, k), c = dot(k, uTd.xyz) / sqrt(r2);
      float n = .62 + .62 * sin(w.x * 2.1 + sin(w.y * 2.9 + uTime * .23) * 1.4 + uTime * .11) * sin(w.z * 2.3 + sin(w.x * 1.7 - uTime * .19) * 1.5 + w.y * 1.3); g += smoothstep(.735, .93, c) / (r2 + 4.) * max(n, .08) * (q - q0); q0 = q; } s += uTc * g; }
  return s; }
`;
export const main = (level) => `
  { float z = vz(uv);
  ${level > 1 ? 'if (uFl.y > 0.) { vec4 f = texture2D(tF, uv); c = mix(c, f.rgb, f.a * uFl.y); } { vec4 r = texture2D(tR, uv); c = mix(c, r.rgb, clamp(r.a * (1. - ma) * uFl.x, 0., .82)); } c += texture2D(tL, uv).rgb * vec3(.45, .72, 1.) * uFl.z;' : ''}
  c = c * exp(max(z, -30.) * .016 * uFl.w) + airlight(uv, z); }
`;

export function createFilm(ctx, target, chain, mk, U) {
  const level = target.depthTexture ? ctx.q.film : 0; if (!level) return null; const { renderer, camera } = ctx, V3 = THREE.Vector3, V4 = THREE.Vector4;
  const half = { type: THREE.HalfFloatType, format: THREE.RGBAFormat, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false }, full = level > 1, rt = () => new THREE.WebGLRenderTarget(4, 4, half), black = ctx.mats.black;
  const rR = full && rt(), rF = full && rt(), rL = full && rt(), uK = new THREE.Vector2(), uNF = new THREE.Vector2(), D = { tD: target.depthTexture, uK, uNF }, view = new THREE.Matrix4(), inv = new THREE.Matrix4();
  const refl = full && mk(REFL, { ...D, t: target.texture, tA: chain[0].texture, tB: chain[1].texture, tC: chain[2].texture, uV: view, uVi: inv, uS: new V4(0.4, 0, 0, 18) }), focus = full && mk(FOCUS, { ...D, t: target.texture, uP: new THREE.Vector2(), uF: new THREE.Vector2(3, 0) }), line = full && mk(LINE, { t: chain[1].texture, px: new THREE.Vector2() });
  Object.assign(U, { tD: { value: target.depthTexture }, uK: { value: uK }, uNF: { value: uNF }, uAp: { value: Array.from({ length: NA }, () => new V4()) }, uAc: { value: Array.from({ length: NA }, () => new V3()) }, uTp: { value: new V4() }, uTd: { value: new V4() }, uTc: { value: new V3() }, uVi: { value: inv }, uFl: { value: new V4(1, 0, 0.05, 1) }, ...(full ? { tR: { value: black }, tF: { value: black }, tL: { value: black } } : {}) });
  const near = new Map(), pick = Array.from({ length: 64 }, () => ({ s: 0, x: 0, y: 0, z: 0, w: 0, r: 0, g: 0, b: 0 })), a = new V3(), b = new V3(); let on = 1, n = 0, soft = 0.4, rain = 0, far = 18, last = 0;
  /** lamps that hang close together count as one (a chandelier, a pair of candles) */
  function groups(P) {
    const out = []; for (const l of P.lights) { if (l.size > 0.5 || l.point < 0.5) continue; const k = Math.min(l.k, 2), c = out.find((o) => o.g === l.g && o.p.distanceTo(l.pos) < 0.8); if (c) { c.p.lerp(l.pos, k / (c.k + k)); c.k += k; c.r = Math.max(c.r, 0.16); } else out.push({ g: l.g, p: l.pos.clone(), k, r: Math.max(l.size, 0.11) }); } return (P.airL = out);
  }
  /** the lamps of the room the camera is in; walls keep the light of the next room out, so other rooms do not count. A lamp right beside the eye would only wash the picture out */
  function lamps(dt, k) {
    const here = ctx.places.placeAt(camera.position), P0 = U.uAp.value, C0 = U.uAc.value, cp = camera.position; n = 0;
    for (const P of ctx.places.all.values()) {
      const w0 = near.get(P) ?? 0, w = dt > 0.4 ? +(P === here) : damp(w0, P === here && P.group.visible ? 1 : 0, 5, dt); if (w !== w0) near.set(P, w); if (w < 0.01 || !P.group.visible) continue; if (P === here) { soft = P.meta.gloss ?? (P.fam === 'out' ? 0.05 : 0.14); rain = P.fam === 'out' ? P.rain.value * P.wet.value : 0; far = P.fam === 'out' ? 60 : 22; }
      for (const l of P.airL ?? groups(P)) { const f = P.level[l.g] * P.flick[l.g]; if (f <= 0 || n >= pick.length) continue; const d = l.p.distanceTo(cp), c = P.color[l.g], v = l.k * f, e = v / (1 + v * 4) * w * (P.meta.air ?? 1) * (0.12 + 0.88 * clamp((d - 1) / 3.5)); const q = pick[n]; q.s = e / (d + 3); if (q.s < 1e-4) continue; n++; q.x = l.p.x; q.y = l.p.y; q.z = l.p.z; q.w = l.r * l.r; q.r = c[0] * e; q.g = c[1] * e; q.b = c[2] * e; }
    }
    if (near.size > 12) for (const P of near.keys()) if (!ctx.places.all.has(P.name)) near.delete(P);
    let cut = 0; for (let i = 0; i <= NA; i++) { let m = i; for (let j = i + 1; j < n; j++) if (pick[j].s > pick[m].s) m = j; if (i >= n) break; const q = pick[m]; pick[m] = pick[i]; pick[i] = q; if (i === NA) cut = q.s; }   // the strongest first; the ninth sets the level at which the others fade in
    for (let i = 0; i < NA; i++) { if (i >= n) { P0[i].w = 0; continue; } const q = pick[i], f = k * (cut > 0 ? clamp((q.s / cut - 1) * 2) : 1); a.set(q.x, q.y, q.z).applyMatrix4(view); P0[i].set(a.x, a.y, a.z, q.w); C0[i].set(q.r * f, q.g * f, q.b * f); }
  }
  return {
    level, get on() { return on > 0.01; },
    resize(w, h) { if (!full) return; const x = Math.max(2, w >> 1), y = Math.max(2, h >> 1); rR.setSize(x, y); rF.setSize(x, y); rL.setSize(chain[1].width, chain[1].height); const k = Math.max(h, 360) / 1080; focus.material.uniforms.uP.value.set(k / w * 1.9, k / h * 1.9); line.material.uniforms.px.value.set(1 / chain[1].width, 1 / chain[1].height); },
    /** val: numbers of post.js; ok = the governor allows extra passes */
    update(dt, val, ok) {
      on = clamp(on + (ok ? dt : -dt) / 0.8); const y = Math.tan(camera.fov * Math.PI / 360) / (camera.zoom || 1); uK.set(y * camera.aspect, y); uNF.set(camera.near, camera.far); U.uFl.value.set(val.mirror * on, 0, 0.055 * on * val.air, val.grade);
    },
    /** before the last pass: the extra pictures */
    draw(blit, val, t, chainOk) {
      const dt = Math.min(Math.max(t - last, 0), 1); last = t; camera.updateMatrixWorld(); view.copy(camera.matrixWorldInverse); inv.copy(camera.matrixWorld); lamps(dt, 0.020 * val.air * on);
      const T = ctx.player?.light, TP = U.uTp.value; if (T?.visible && T.intensity > 0.01 && on > 0) { a.copy(T.position).applyMatrix4(view); b.copy(T.target.position).applyMatrix4(view).sub(a).normalize(); TP.set(a.x, a.y, a.z, 1); U.uTd.value.set(b.x, b.y, b.z, (t * 61.7) % 97); const k = 0.00018 * T.intensity * val.air * on; U.uTc.value.set(T.color.r * k, T.color.g * k, T.color.b * k); } else TP.w = 0;
      if (!full) return; const live = chainOk && on > 0.01;
      if (live && val.mirror > 0) { refl.material.uniforms.uS.value.set(val.soft ?? soft, rain, t % 500, far); blit(refl, rR); U.tR.value = rR.texture; } else U.tR.value = black;
      if (live) { blit(line, rL); U.tL.value = rL.texture; } else U.tL.value = black;
      if (live && val.lens > 0.05) { focus.material.uniforms.uF.value.set(clamp(val.focus, 0.25, 60), val.lens * 14); blit(focus, rF); U.tF.value = rF.texture; U.uFl.value.y = on; } else { U.tF.value = black; U.uFl.value.y = 0; } val.lens = 0;
    },
    dispose() { rR?.dispose?.(); rF?.dispose?.(); rL?.dispose?.(); }, renderer,
  };
}
