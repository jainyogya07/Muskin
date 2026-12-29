// Real mirrors. The room is drawn a second time from the place of the eye behind the glass, so every picture in it is right from every side.
// Old silver, dust that only shows in the beam, cracks, and in the end the glass flies. The man in it is half a second late.
import * as THREE from 'three';
import { clamp, damp, rand, wrap, noise } from '../core/space.js';

export const MIR = 6, SHADE = 7;                                            // layers: what exists behind the glass only; what only throws a shadow from the torch (nobody there, but there is his shadow)
const FL = {}, F2 = {}, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), e = V(), p = V(), q = V(), t0 = V(), t1 = V(), fw = V(), X = V(), Z = V(), old = new THREE.Color(), FR = new THREE.Frustum(), M4 = new THREE.Matrix4(), SPH = new THREE.Sphere();

const NOISE = `float h2(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
float fb(vec2 p){ float a = .5, s = 0.; for (int i = 0; i < 4; i ++) { s += a * n2(p); p = p * 2.07 + vec2(3.1, 7.7); a *= .5; } return s; }`;
// uCr: x how far the cracks have run (metres), y how much the pieces have turned, z lost silver, w waves in the old glass
const GLASS = `varying vec2 vU; varying vec3 vW; uniform sampler2D tM, tK, tR; uniform vec2 uSz; uniform vec4 uCr, uHit, uFog; uniform vec3 uTp, uTd, uTc, uAmb; uniform float uTime, uGain, uArr; uniform vec4 uRc; ${NOISE}
vec3 pic(vec2 u){ u = (u - uRc.xy) * uRc.zw; return texture2D(tM, vec2(1. - u.x, u.y)).rgb; }
vec3 beam(vec3 P){ vec3 l = P - uTp; float d2 = dot(l, l), c = dot(l, uTd) / sqrt(d2 + 1e-5); return uTc * smoothstep(.70, .97, c) / (d2 + .2); }
void main(){
  vec2 m = vU * uSz, u = vU; u += uCr.w * (vec2(n2(m * 2.3), n2(m * 2.1 + 7.)) - .5); float line = 0., shade = 1.;
  if (uCr.x > 0.) { vec3 k = texture2D(tK, vU).rgb; float dk = texture2D(tK, vU + vec2(.0022, -.0016)).r, r = min(distance(m, uHit.xy), distance(m, uHit.zw)), on = smoothstep(.02, -.02, r - uCr.x + .10 * (n2(m * 9.) - .5)); line = k.r * on * (.25 + .9 * n2(m * 27.)); u += (k.gb - .502) * uCr.y * on; shade = 1. + (k.g - k.b) * 1.5 * on; shade *= 1. - .8 * clamp(dk * on * 1.4 - k.r, 0., 1.); }
  float ar = 0.; if (uArr > 0.) { vec2 k = texture2D(tR, vU).rg; ar = k.r * smoothstep(.02, -.02, k.g - uArr); u += vec2(n2(m * 60.), n2(m * 60. + 9.)) * ar * .02; }
  vec3 c = pic(u) * uGain * shade; float ed = min(min(vU.x, 1. - vU.x) * uSz.x, min(vU.y, 1. - vU.y) * uSz.y), f = fb(m * 5.), g = fb(m * 23. + 3.);
  float spot = smoothstep(0., .14, f - .73 + max(.17 - ed, 0.) * 2.5 + (g - .5) * .24) * uCr.z; c *= mix(vec3(.90, .945, .915), vec3(.055, .048, .040), spot * .94);
  vec3 b = beam(vW) + uAmb * .55; float run = smoothstep(.52, .80, fb(vec2(m.x * 11., m.y * 1.6) + 11.)), dust = .30 * fb(m * 46.) + .55 * run * fb(m * vec2(60., 9.)) + .35 * smoothstep(.10, .0, ed); c += b * dust * .0065;
  if (uFog.z > 0.) { float d = length((m - uFog.xy) * vec2(1., .82)) / uFog.w, k = smoothstep(1., .25, d + .35 * (fb(m * 14.) - .5)) * uFog.z; vec3 s = (pic(u + .02) + pic(u - .02) + pic(u + vec2(.02, -.02)) + pic(u + vec2(-.02, .02))) * .25; c = mix(c, s * .55 + b * .055 + .0012, k * .86); }
  vec3 far = pic(clamp(u + vec2(.23, .31) * (g - .5), 0., 1.)); c = mix(c, c * .22 + far * .75 + b * .060 + .0010, clamp(line, 0., 1.));
  c = mix(c, c * .10 + far * 1.3 + b * .15 + .0028, clamp(ar, 0., 1.)); gl_FragColor = vec4(c, 1.); }`;
const VS = 'varying vec2 vU; varying vec3 vW; void main(){ vU = uv; vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }';

/** pieces of a pane w x h: long rays run out from every blow, short arcs join them. Between two blows the net is cut where the cracks meet. Each piece = { c: centre, P: corners, r: distance to the blow } in metres from the lower left corner */
export function shatter(w, h, hits, { seed = 7, rays = 13 } = {}) {
  let s = seed; const R = () => { s = (s * 16807) % 2147483647; return s / 2147483647; }, out = [], area = (P) => { let a = 0; for (let i = 0; i < P.length; i++) { const p = P[i], q = P[(i + 1) % P.length]; a += p[0] * q[1] - q[0] * p[1]; } return Math.abs(a / 2); };
  const clip = (P, nx, ny, d) => { const Q = []; for (let i = 0; i < P.length; i++) { const A = P[i], B = P[(i + 1) % P.length], da = A[0] * nx + A[1] * ny - d, db = B[0] * nx + B[1] * ny - d; if (da <= 0) Q.push(A); if (da < 0 !== db < 0 && Math.abs(da - db) > 1e-9) { const k = da / (da - db); Q.push([A[0] + (B[0] - A[0]) * k, A[1] + (B[1] - A[1]) * k]); } } return Q; };
  for (const [hx, hy] of hits) {
    const cut = [[-1, 0, 0], [1, 0, w], [0, -1, 0], [0, 1, h]]; for (const [a, b] of hits) if (a !== hx || b !== hy) { const nx = a - hx, ny = b - hy, l = Math.hypot(nx, ny); cut.push([nx / l, ny / l, (a * a + b * b - hx * hx - hy * hy) / 2 / l]); }
    const A = Array.from({ length: rays }, (_, i) => (i + 0.75 * (R() - 0.5)) / rays * 6.2832 + 0.3), bend = A.map(() => (R() - 0.5) * 0.16);
    for (let i = 0; i < rays; i++) {
      const a = A[i], b = i + 1 < rays ? A[i + 1] : A[0] + 6.2832, ba = bend[i], bb = bend[(i + 1) % rays], at = (g, k, r0) => { const t = g + k * Math.min(r0, 1.2); return [hx + Math.cos(t) * r0, hy + Math.sin(t) * r0]; }, rs = [[0, 0]]; let r0 = 0.018 + 0.014 * R(); while (r0 < 3) { const j = r0 * 0.22 * (R() - 0.5); rs.push([r0 + j, r0 - j]); r0 *= 1.55 + 0.9 * R(); } rs.push([4, 4]);
      for (let k = 0; k < rs.length - 1; k++) { let P = k ? [at(a, ba, rs[k][0]), at(a, ba, rs[k + 1][0]), at(b, bb, rs[k + 1][1]), at(b, bb, rs[k][1])] : [[hx, hy], at(a, ba, rs[1][0]), at(b, bb, rs[1][1])]; for (const c of cut) { P = clip(P, ...c); if (P.length < 3) break; } if (P.length < 3 || area(P) < 2e-5) continue; const c = P.reduce((o, v) => [o[0] + v[0] / P.length, o[1] + v[1] / P.length], [0, 0]); out.push({ c, P, r: Math.hypot(hx - c[0], hy - c[1]) }); }
    }
  }
  return out;
}

/** c = middle of the glass (three.js), n = its normal into the room, w x h metres, px = height of the picture. seen: only these meshes throw a shadow from the torch that comes back out of the glass */
export function createMirror(ctx, { c, n, w, h, px = 800, silver = 1, wave = 0.006, gain = 0.86, far = 14, casters = null } = {}) {
  const { scene, mats } = ctx, phone = !!ctx.q.phone, H = Math.round(phone ? px * 0.55 : px), W = Math.round(H * w / h), rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false, depthBuffer: true, samples: phone ? 0 : 4 });
  const up = V(0, 1, 0), right = V().crossVectors(up, n).normalize(); n = n.clone().normalize(); const cam = new THREE.PerspectiveCamera(50, w / h, 0.05, far); cam.layers.enable(MIR); cam.matrixAutoUpdate = false;
  const kc = document.createElement('canvas'); kc.width = phone ? 512 : 1024; kc.height = Math.round(kc.width * h / w); const tK = new THREE.CanvasTexture(kc); tK.generateMipmaps = false; tK.minFilter = THREE.LinearFilter; tK.wrapS = tK.wrapT = THREE.ClampToEdgeWrapping; let tR = null;
  const holder = new THREE.Object3D(); holder.position.copy(c).addScaledVector(n, 0.4); scene.add(holder); const set = mats.lightSet(holder, { h: 0 });
  const U = { tM: { value: rt.texture }, tK: { value: tK }, uSz: { value: new THREE.Vector2(w, h) }, uCr: { value: new THREE.Vector4(0, 0, silver, wave) }, uHit: { value: new THREE.Vector4() }, uFog: { value: new THREE.Vector4(0, 0, 0, 0.2) }, uTp: { value: V() }, uTd: { value: V(0, 0, -1) }, uTc: { value: V() }, uAmb: { value: V() }, uTime: { value: 0 }, uGain: { value: gain }, uArr: { value: 0 }, tR: { value: mats.black }, uRc: { value: new THREE.Vector4(0, 0, 1, 1) } /* the part of the glass that is in the picture: corner, 1 / size */ };
  const mat = new THREE.ShaderMaterial({ uniforms: U, vertexShader: VS, fragmentShader: GLASS, toneMapped: false, fog: false }), geo = new THREE.PlaneGeometry(w, h), mesh = new THREE.Mesh(geo, mat); mesh.name = 'mirror_glass'; mesh.position.copy(c); mesh.quaternion.setFromRotationMatrix(M4.makeBasis(right, up, n)); mesh.updateMatrixWorld(); scene.add(mesh);
  SPH.set(c, Math.hypot(w, h) / 2); const ball = SPH.clone(); let bits = null, tick = 0, cells = null;
  /** place on the glass, metres from the middle: x to the right of him who looks, y up */
  const M = {
    mesh, cam, rt, U, set, c: c.clone(), n, right, up, w, h, on: true, before: null, after: null /* the room is different in the glass: set it before, put it back after */, every: phone ? 2 : 1, live: 0, bounce: 0, dim: 1 /* of the lamp behind the glass */, hide: new Set(), casters,
    point: (x, y, o = V(), out = 0) => o.copy(c).addScaledVector(right, x).addScaledVector(up, y).addScaledVector(n, out),
    /** where on the glass (metres from the middle) does a line from a to b go through? */
    flat(P, o = {}) { q.subVectors(P, c); o.x = q.dot(right); o.y = q.dot(up); o.d = q.dot(n); return o; },
    /** only behind glass, everywhere, or only in the room */
    film(o, how = 'only') { o = o.group ?? o.root ?? o; o.traverse((m) => { if (how === 'only') m.layers.set(MIR); else { m.layers.set(0); if (how === 'both') m.layers.enable(MIR); } }); return o; },
    fog(x, y, k, r = 0.2) { U.uFog.value.set(x + w / 2, y + h / 2, k, r); },
    /** hits = [[x, y], …] metres from the middle; draws the net of cracks, and long ones where the arrow is. run(r) lets them grow */
    crack(hits, { arrow = null, seed = 7 } = {}) {
      const hs = hits.map(([x, y]) => [x + w / 2, y + h / 2]), g = kc.getContext('2d'), k = kc.width / w, Y = (y) => (h - y) * k; cells = shatter(w, h, hs, { seed }); U.uHit.value.set(hs[0][0], hs[0][1], (hs[1] ?? hs[0])[0], (hs[1] ?? hs[0])[1]); g.globalCompositeOperation = 'source-over'; g.fillStyle = 'rgb(0,128,128)'; g.fillRect(0, 0, kc.width, kc.height); let s = seed * 31; const R = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
      const path = (P, close) => { g.beginPath(); P.forEach(([x, y], i) => (i ? g.lineTo(x * k, Y(y)) : g.moveTo(x * k, Y(y)))); if (close) g.closePath(); }; for (const q1 of cells) { q1.tilt = [R() - 0.5, R() - 0.5]; g.fillStyle = `rgb(0,${128 + Math.round(q1.tilt[0] * 250)},${128 + Math.round(q1.tilt[1] * 250)})`; g.strokeStyle = g.fillStyle; g.lineWidth = 1; path(q1.P, true); g.fill(); g.stroke(); }
      g.globalCompositeOperation = 'lighter'; g.lineJoin = 'round'; for (const q1 of cells) for (const [lw, a] of [[0.0042, 26], [0.0009, 200]]) { g.strokeStyle = `rgb(${a},0,0)`; g.lineWidth = Math.max(lw * k, 0.9) * (0.7 + 0.7 * R()); path(q1.P, true); g.stroke(); }
      if (arrow) { // every stroke is one long crack with splinters; green = when it gets there
        const a2 = document.createElement('canvas'), ka = (phone ? 420 : 900) / w; a2.width = Math.round(w * ka); a2.height = Math.round(h * ka); const f = a2.getContext('2d'); f.fillStyle = '#000'; f.fillRect(0, 0, a2.width, a2.height); f.globalCompositeOperation = 'lighten'; f.lineCap = 'round'; const seg = (p0, p1, lw, v, t) => { f.strokeStyle = `rgb(${v},${Math.round(clamp(t, 0.01, 0.99) * 255)},0)`; f.lineWidth = Math.max(lw * ka, 0.9); f.beginPath(); f.moveTo(p0[0] * ka, (h - p0[1]) * ka); f.lineTo(p1[0] * ka, (h - p1[1]) * ka); f.stroke(); };
        const n0 = arrow.reduce((o, A) => o + Math.hypot(A[1][0] - A[0][0], A[1][1] - A[0][1]), 0); let run = 0; for (const A of arrow) { const [a, b] = A.map(([x, y]) => [x + w / 2, y + h / 2]), L = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / L, uy = (b[1] - a[1]) / L, m = Math.ceil(L / 0.09), P = []; for (let i = 0; i <= m; i++) { const j = i % m ? (R() - 0.5) * 0.013 : 0; P.push([a[0] + ux * L * i / m - uy * j, a[1] + uy * L * i / m + ux * j]); }
          for (let i = 0; i < m; i++) { const t = (run + L * i / m) / n0; for (const [lw, v] of [[0.017, 34], [0.0070, 95], [0.0026, 255]]) seg(P[i], P[i + 1], lw * (1 - 0.35 * i / m), v, t); for (let q1 = 0; q1 < 3; q1++) { if (R() < 0.45) continue; const an = Math.atan2(uy, ux) + (R() < 0.5 ? -1 : 1) * (0.4 + 0.8 * R()), l = 0.012 + 0.10 * R() * R() * R(); seg(P[i], [P[i][0] + Math.cos(an) * l, P[i][1] + Math.sin(an) * l], 0.0010, 150, t + 0.02); } } run += L; }
        tR?.dispose(); tR = new THREE.CanvasTexture(a2); tR.generateMipmaps = false; tR.minFilter = THREE.LinearFilter; U.tR.value = tR; }
      for (const [x, y] of hs) { const gr = g.createRadialGradient(x * k, Y(y), 0, x * k, Y(y), 0.045 * k); gr.addColorStop(0, 'rgb(190,0,0)'); gr.addColorStop(0.3, 'rgb(90,0,0)'); gr.addColorStop(1, 'rgb(0,0,0)'); g.fillStyle = gr; g.fillRect(x * k - 0.05 * k, Y(y) - 0.05 * k, 0.1 * k, 0.1 * k); } tK.needsUpdate = true; return M;
    },
    run(r, turn = U.uCr.value.y) { U.uCr.value.x = r; U.uCr.value.y = turn; return M; }, /** the arrow grows, 0..1 */ aim(k) { U.uArr.value = k; },
    /** the glass flies into the room; keep = share of the pieces at the border that stay in the frame. from: the middle of the blow */
    burst({ power = 1, keep = 0.4, floor = 0 } = {}) {
      cells ??= shatter(w, h, [[w / 2, h / 2]], { rays: 17 }); const A = { p: [], c: [], v: [], a: [], k: [], n: [] }, ix = [], hx = U.uHit.value.x || w / 2, hy = U.uHit.value.y || h / 2; let nv = 0; const T = 0.004;
      for (const q1 of cells) {
        const edge = q1.P.some(([x, y]) => x < 1e-3 || y < 1e-3 || x > w - 1e-3 || y > h - 1e-3), stay = edge && rand() < keep, dx = q1.c[0] - hx, dy = q1.c[1] - hy, r = Math.hypot(dx, dy) + 0.05, f = power * (2.6 / (0.6 + r * 1.6)) * (0.7 + 0.6 * rand()), v = [dx / r * f * 0.55 + (rand() - 0.5) * 0.5, dy / r * f * 0.40 + 0.5 * rand(), f * (0.75 + 0.5 * rand())], an = rand() * 6.28, cz = rand() * 2 - 1, sz = Math.sqrt(1 - cz * cz), ax = [Math.cos(an) * sz, Math.sin(an) * sz, cz, (2 + 9 * rand()) * (rand() < 0.5 ? -1 : 1)], tl = q1.tilt ?? [0, 0], kk = [stay ? 1e6 : r * 0.035, rand(), tl[0], tl[1]];
        const add = (x, y, z, nm) => { A.p.push(x - q1.c[0], y - q1.c[1], z); A.c.push(q1.c[0], q1.c[1]); A.v.push(...v); A.a.push(...ax); A.k.push(...kk); A.n.push(...nm); return nv++; }, P = q1.P, f0 = nv; P.forEach(([x, y]) => add(x, y, 0, [0, 0, 1])); for (let i = 1; i < P.length - 1; i++) ix.push(f0, f0 + i, f0 + i + 1);
        const b0 = nv; P.forEach(([x, y]) => add(x, y, -T, [0, 0, -1])); for (let i = 1; i < P.length - 1; i++) ix.push(b0, b0 + i + 1, b0 + i); for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nm = [(b[1] - a[1]) / l, -(b[0] - a[0]) / l, 0], s0 = add(a[0], a[1], 0, nm), s1 = add(b[0], b[1], 0, nm), s2 = add(b[0], b[1], -T, nm), s3 = add(a[0], a[1], -T, nm); ix.push(s0, s3, s2, s0, s2, s1); }
      }
      const G = new THREE.BufferGeometry(), at = (k, a, m) => G.setAttribute(k, new THREE.Float32BufferAttribute(a, m)); at('position', A.p, 3); at('aC', A.c, 2); at('aV', A.v, 3); at('aA', A.a, 4); at('aK', A.k, 4); at('normal', A.n, 3); G.setIndex(ix); G.boundingSphere = new THREE.Sphere(V(0, 0, 1.5), 6);
      const u = { ...U, uT: { value: 0 }, uFl: { value: c.y - h / 2 - floor }, uDim: { value: 1 }, tS: { value: rt.texture } };
      const m = new THREE.ShaderMaterial({ uniforms: u, toneMapped: false, fog: false, side: THREE.DoubleSide, vertexShader: `attribute vec2 aC; attribute vec3 aV; attribute vec4 aA, aK; uniform vec2 uSz; uniform float uT, uFl; varying vec2 vU; varying vec3 vN, vW, vL; varying float vF;
        vec3 rot(vec3 v, vec3 k, float a){ float c = cos(a), s = sin(a); return v * c + cross(k, v) * s + k * dot(k, v) * (1. - c); }
        void main(){ float t = max(uT - aK.x, 0.), y0 = aC.y + uFl - .006, th = (aV.y + sqrt(max(aV.y * aV.y + 19.62 * y0, 0.))) / 9.81, s = min(t, th), land = smoothstep(0., .16, t - th), sl = 1. - exp(-max(t - th, 0.) * 5.); float hop = max(0., sin(min((t - th) * 9., 3.1416))) * .05 * step(0., t - th);
          vec3 q = rot(position, aA.xyz, aA.w * s), nn = rot(normal, aA.xyz, aA.w * s); float yw = aK.y * 6.283 + sl; vec3 lie = vec3(position.x * cos(yw) - position.y * sin(yw), .004 + position.z * .8, position.x * sin(yw) + position.y * cos(yw)), nl = vec3(normal.x * cos(yw) - normal.y * sin(yw), normal.z, normal.x * sin(yw) + normal.y * cos(yw)); q = mix(q, lie, land); nn = normalize(mix(nn, nl, land));
          vec3 g = vec3(aC, 0.) + aV * s + vec3(0., -4.905 * s * s, 0.); if (t > th) { g.xz += aV.xz * .22 * sl; g.y = -uFl + .004 + hop; } g += q; vec4 w = modelMatrix * vec4(g - vec3(uSz * .5, 0.), 1.); vU = (aC + position.xy) / uSz; vF = clamp(t * 4., 0., 1.); vL = normal; vN = normalize((modelMatrix * vec4(nn, 0.)).xyz); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
        fragmentShader: `varying vec2 vU; varying vec3 vN, vW, vL; varying float vF; uniform sampler2D tS; uniform vec3 uTp, uTd, uTc, uAmb; uniform float uDim, uGain; uniform vec2 uSz; uniform vec4 uRc; vec2 mp(vec2 u){ u = (u - uRc.xy) * uRc.zw; return vec2(1. - u.x, u.y); } void main(){ vec3 V = normalize(cameraPosition - vW), N = normalize(vN), R = reflect(-V, N); vec3 l = vW - uTp; float d2 = dot(l, l), b = smoothstep(.70, .97, dot(l, uTd) / sqrt(d2 + 1e-5)) / (d2 + .25), sp = pow(max(dot(reflect(l / sqrt(d2 + 1e-5), N), V), 0.), 90.);
          vec2 e2 = vec2(R.z - R.x, R.y) * .35 + .5; vec3 a = texture2D(tS, mp(vU)).rgb, m = texture2D(tS, clamp(e2, .03, .97)).rgb, c = mix(a, m, vF) * uGain * uDim; if (vL.z < -.5) c = vec3(.004) + uAmb * .05; if (abs(vL.z) < .5) c = c * .5 + uAmb * vec3(.10, .16, .13) + uTc * b * vec3(.05, .09, .07); c += uTc * (b * .010 + sp * b * 2.2) + uAmb * (.05 + .62 * pow(max(dot(R, vec3(.20, .60, -.775)), 0.), 2.5) * step(-.5, vL.z)); gl_FragColor = vec4(min(c, vec3(3.)), 1.); }` });
      const o = new THREE.Mesh(G, m); o.position.copy(c); o.quaternion.copy(mesh.quaternion); o.name = 'mirror_bits'; scene.add(o); bits = { o, u, t: 0 }; M.bits = bits; M.on = false; mesh.visible = false; return bits;
    },
    whole() { if (bits) { scene.remove(bits.o); bits.o.geometry.dispose(); bits.o.material.dispose(); bits = M.bits = null; } M.on = true; mesh.visible = true; U.uCr.value.x = U.uArr.value = 0; U.uGain.value = gain; },
    pass: {
      before(r) {
        if (!M.on || !mesh.visible) return; const C = ctx.camera; C.updateMatrixWorld(); e.setFromMatrixPosition(C.matrixWorld); const d = p.subVectors(e, c).dot(n); M.live = 0; if (d < 0.05) return; FR.setFromProjectionMatrix(M4.multiplyMatrices(C.projectionMatrix, C.matrixWorldInverse)); if (!FR.intersectsSphere(ball)) return; if (M.every > 1 && (tick = (tick + 1) % M.every)) return; M.live = 1;
        // the eye behind the glass looks out through it as through a window: the glass is the near plane
        q.copy(e).addScaledVector(n, -2 * d); X.copy(right).negate(); Z.copy(n).negate(); cam.matrix.makeBasis(X, up, Z).setPosition(q); cam.matrixWorldNeedsUpdate = true; cam.updateMatrixWorld(true); p.subVectors(c, q); const x = -p.dot(right), y = p.dot(up); // only what the eye can see of the glass gets the whole picture: sharper when he is near or looks closely
        let a0 = 1e9, a1 = -1e9, b0 = 1e9, b1 = -1e9; for (let i = 0; i < 4; i++) { fw.set(i & 1 ? 1 : -1, i & 2 ? 1 : -1, 0.5).unproject(C).sub(e); const k = -fw.dot(n) / fw.length(); if (k < 0.06) { const gx = Math.sign(fw.dot(right)) * 99, gy = Math.sign(fw.dot(up)) * 99; a0 = Math.min(a0, gx); a1 = Math.max(a1, gx); b0 = Math.min(b0, gy); b1 = Math.max(b1, gy); continue; } fw.multiplyScalar(-d / fw.dot(n)).add(e).sub(c); const gx = fw.dot(right), gy = fw.dot(up); a0 = Math.min(a0, gx); a1 = Math.max(a1, gx); b0 = Math.min(b0, gy); b1 = Math.max(b1, gy); }
        const mg = 0.04; a0 = Math.max(a0 - mg, -w / 2); a1 = Math.min(a1 + mg, w / 2); b0 = Math.max(b0 - mg, -h / 2); b1 = Math.min(b1 + mg, h / 2); if (a1 - a0 < 0.05 || b1 - b0 < 0.05) { a0 = -w / 2; a1 = w / 2; b0 = -h / 2; b1 = h / 2; } U.uRc.value.set(a0 / w + 0.5, b0 / h + 0.5, w / (a1 - a0), h / (b1 - b0));
        cam.projectionMatrix.makePerspective(x - a1, x - a0, y + b1, y + b0, d, d + far); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
        // his own hands, things of the eye. And the torch: its light comes back out of the glass
        const hd = ctx.hands?.object, hv = hd?.visible, T = ctx.player.light, ti = T.intensity; if (hd) hd.visible = false; mesh.visible = false; const hid = []; for (const o of M.hide) if (o.visible) { o.visible = false; hid.push(o); }
        t0.copy(T.position); t1.copy(T.target.position); let turned = false; const B = [];
        if (T.visible && ti > 0.01) {
          fw.subVectors(t1, t0).normalize(); const dn = -fw.dot(n), a = p.subVectors(t0, c).dot(n); let k = 0; if (dn > 0.15 && a > 0.05) { p.addScaledVector(fw, a / dn); const ox = Math.max(0, Math.abs(p.dot(right)) - w / 2), oy = Math.max(0, Math.abs(p.dot(up)) - h / 2); k = clamp(1.15 - Math.hypot(ox, oy) / (0.25 + a * 0.55)); } M.bounce = k;
          if (k > 0.5) { turned = true; T.position.addScaledVector(n, -2 * a); T.target.position.addScaledVector(n, -2 * p.subVectors(t1, c).dot(n)); T.target.updateMatrixWorld(); T.updateMatrixWorld(); T.intensity = ti * 0.80 * (k - 0.5) * 2 * M.dim; if (T.castShadow) { T.shadow.needsUpdate = true; if (M.casters) scene.traverseVisible((o) => { if (o.isMesh && o.castShadow && !M.casters(o)) { o.castShadow = false; B.push(o); } }); } } else T.intensity = ti * (1 - 2 * k);
        }
        const sl = T.shadow?.camera?.layers, sm = sl?.mask; if (sl) sl.mask = cam.layers.mask; M.before?.(); const was = r.getRenderTarget(), bg = scene.background; scene.background = null; r.getClearColor(old); const al = r.getClearAlpha(); r.setClearColor(0x000000, 1); r.setRenderTarget(rt); r.clear(); r.render(scene, cam); r.setClearColor(old, al); scene.background = bg; r.setRenderTarget(was); M.after?.(); if (sl) sl.mask = sm;
        if (turned) { T.position.copy(t0); T.target.position.copy(t1); T.target.updateMatrixWorld(); T.updateMatrixWorld(); if (T.castShadow) T.shadow.needsUpdate = true; for (const o of B) o.castShadow = true; } T.intensity = ti; if (hd) hd.visible = hv; mesh.visible = true; for (const o of hid) o.visible = true;
      }, after() {},
    },
    update(dt, t) {
      U.uTime.value = t % 600; const T = ctx.player.light, k = T.visible ? T.intensity * 0.05 : 0; U.uTp.value.copy(T.position); U.uTd.value.subVectors(T.target.position, T.position).normalize(); U.uTc.value.set(T.color.r * k, T.color.g * k, T.color.b * k); const A = U.uAmb.value.set(0, 0, 0); for (const o of set.u.uCube.value) A.addScaledVector(o, 1 / 6); if (bits) { bits.t += dt; bits.u.uT.value = bits.t; }
    },
    dispose() { ctx.passes.delete(M.pass); ctx.fxs.delete(M); M.whole(); scene.remove(mesh, holder); geo.dispose(); mat.dispose(); tK.dispose(); tR?.dispose(); rt.dispose(); set.dispose(); },
  };
  ctx.passes.add(M.pass); return M;
}

/** the man in the glass: g (guest.js, 'aaina') does what the player does, `lag` seconds later. free = true: he does what he wants */
export function createReflection(ctx, M, g, { lag = 0.5 } = {}) {
  const pl = ctx.player, N = 160, B = Array.from({ length: N }, () => ({ t: -1, x: 0, y: 0, z: 0, yaw: 0, pitch: 0, low: 0, sp: 0 })), cur = { x: 0, y: 0, z: 0, yaw: 0, pitch: 0, low: 0, sp: 0 }, L = V(), D = { pos: V(), yaw: 0, speed: 0 }; let i = 0, t = 0; g.solid = false; g.look = true; g.blink = true;
  const lamp = glare(ctx); ctx.scene.add(lamp);
  const R = {
    g, lag, free: false, lookAt: null, lamp, lit: 0.2, /** of the lamp on his bag */ glare: 1, cur, drive: D,
    update(dt) {
      t += dt; const s = B[i = (i + 1) % N]; s.t = t; s.x = pl.pos.x; s.y = pl.pos.y; s.z = pl.pos.z; s.yaw = pl.yaw; s.pitch = pl.pitch; s.low = clamp((1.65 - pl.height) / 0.65); s.sp = pl.moving;
      const T = t - R.lag; let a = i, b = i; for (let k = 0; k < N - 1; k++) { const o = B[(i - k + N) % N]; if (o.t < 0) break; a = (i - k + N) % N; if (o.t <= T) break; b = a; } const A = B[a], C = B[b], k = C.t > A.t ? clamp((T - A.t) / (C.t - A.t)) : 1;
      if (!R.free) { cur.x = A.x + (C.x - A.x) * k; cur.y = A.y + (C.y - A.y) * k; cur.z = A.z + (C.z - A.z) * k; cur.yaw = wrap(A.yaw + wrap(C.yaw - A.yaw) * k); cur.pitch = A.pitch + (C.pitch - A.pitch) * k; cur.low = A.low + (C.low - A.low) * k; cur.sp = A.sp + (C.sp - A.sp) * k; }
      D.pos.set(cur.x, cur.y, cur.z); D.yaw = cur.yaw; D.speed = R.free ? 0 : cur.sp; g.drive = D; g.low = damp(g.low ?? 0, cur.low, 12, dt); const c = Math.cos(cur.pitch); g.head(L); L.x += Math.sin(cur.yaw) * c * 3; L.y += 0.07 + Math.sin(cur.pitch) * 3; L.z -= Math.cos(cur.yaw) * c * 3; g.update(dt, R.lookAt ?? L);
      // the lamp of the glass on him: less when he is near, or he would turn white
      { const o = M.flat(D.pos, FL), a = M.flat(pl.light.position, F2), d = Math.hypot(o.x - a.x, o.d + a.d); M.dim = damp(M.dim, Math.max(0.10, Math.pow(Math.max(0, d - 0.35) / 3.6, 1.15)) * R.lit, 9, dt); }
      // the phone on the strap of his bag
      const on = pl.light.visible && g.on; lamp.visible = on; if (on) { const y = g.yaw, h = g.rig.point('chest', -0.13, 0.03, -0.16, L); lamp.position.copy(h); fw.set(Math.sin(y), 0, -Math.cos(y)); e.setFromMatrixPosition(M.cam.matrixWorld); q.subVectors(e, h).normalize(); const f = Math.max(0, fw.dot(q)); lamp.material.uniforms.uK.value = pl.light.intensity * 0.05 * f * f * f * R.glare; }
    },
    dispose() { ctx.scene.remove(lamp); lamp.geometry.dispose(); lamp.material.dispose(); g.drive = null; },
  };
  return R;
}
/** a lamp that looks into the eye: a small white point in a soft ring. Only behind glass */
export function glare() {
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false, uniforms: { uK: { value: 1 } }, vertexShader: 'varying vec2 vU; void main(){ vU = uv * 2. - 1.; vec4 c = modelViewMatrix * vec4(0., 0., 0., 1.); c.xyz += vec3(position.xy, 0.) - normalize(c.xyz) * .05; gl_Position = projectionMatrix * c; }',
    fragmentShader: 'varying vec2 vU; uniform float uK; void main(){ float r = length(vU), a = atan(vU.y, vU.x); float c = smoothstep(.085, .05, r) * 5. + .30 * exp(-r * r * 60.) + .06 * exp(-r * 5.) * (1. + .35 * sin(a * 6. + .7)) * smoothstep(1., .5, r); gl_FragColor = vec4(vec3(.86, .94, 1.) * c * uK, 1.); }' });
  const o = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.42), m); o.layers.set(MIR); o.frustumCulled = false; o.renderOrder = 6; void noise; return o;
}
