// The hole in the corridor wall: a rough round view into the hallway. And the eye that comes to it from the other side.
import * as THREE from 'three';
import { clamp, damp } from '../core/space.js';
const FS = `varying vec2 vP; uniform float uOpen, uEye, uLid, uPupil, uT, uK; uniform vec2 uGaze, uOff;
float h1(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float ns(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h1(i), h1(i + vec2(1., 0.)), f.x), mix(h1(i + vec2(0., 1.)), h1(i + 1.), f.x), f.y); }
float fb(vec2 p){ return ns(p) * .5 + ns(p * 2.1 + 3.) * .25 + ns(p * 4.3 + 7.) * .125 + ns(p * 8.7 + 1.) * .0625; }
vec3 eye(vec2 p){ // p: hole radius = 1. An eyeball of 12 mm seen from a few centimetres
  const float R = 1.32; vec2 q = p; float r2 = dot(q, q); vec3 n = vec3(q, sqrt(max(R * R - r2, .02))) / R, g = normalize(vec3(uGaze, 1.)); float a = acos(clamp(dot(n, g), -1., 1.)); vec3 ux = normalize(cross(vec3(0., 1., 0.), g)), uy = cross(g, ux); vec2 d = vec2(dot(n, ux), dot(n, uy)); float th = atan(d.y, d.x);
  float vn = fb(q * 3.1 + 9.), v1 = 1. - abs(fb(q * 4.2 + vn * 1.6) * 2. - .94), v2 = 1. - abs(fb(q * 9.5 + vn * 2.2 + 20.) * 2. - .94); float ves = smoothstep(.955, 1., v1) * .75 + smoothstep(.965, 1., v2) * .4; ves *= smoothstep(.5, 1.0, a);
  vec3 c = mix(vec3(.56, .47, .38), vec3(.40, .22, .16), smoothstep(.55, 1.25, a + .25 * vn)); c = mix(c, vec3(.34, .035, .02), clamp(ves, 0., 1.));
  float ir = .47, k = a / ir; float fib = fb(vec2(th * 9., a * 5.)) * .6 + fb(vec2(th * 26., a * 9. + 4.)) * .55, col = smoothstep(.50, .62, k + .10 * fb(vec2(th * 5., 2.))); vec3 I = mix(vec3(.30, .17, .06), vec3(.13, .13, .11), col) * (.35 + 1.25 * fib); I *= 1. - .75 * smoothstep(.80, 1., k); I *= 1. - smoothstep(uPupil + .035, uPupil - .01, a);
  c = mix(I, c, smoothstep(ir - .018, ir + .030, a)); c *= .55 + .45 * n.z;
  // window light from the candles behind him and a wet film
  vec3 L = normalize(vec3(.62, .35, .55)); float df = .35 + .75 * max(dot(n, L), 0.); vec3 H = normalize(L + vec3(0., 0., 1.)); float sp = pow(max(dot(n, H), 0.), 900.) * 3.2 + pow(max(dot(n, normalize(vec3(-.30, .42, 1.))), 0.), 1600.) * 1.2 + pow(max(dot(n, H), 0.), 60.) * .05; c = c * df + sp;
  // lids: skin with folds that follow the edge, a wet red rim, lashes
  float up = mix(.60 - .30 * q.x * q.x + .05 * q.x, -.34 + .22 * q.x * q.x, uLid), lo = mix(-.60 + .24 * q.x * q.x, -.36 + .22 * q.x * q.x, uLid * .8), du = q.y - up, dl = lo - q.y, e = max(du, dl); c *= mix(.30, 1., smoothstep(.0, -.34, du)) * mix(.55, 1., smoothstep(0., -.20, dl));
  float un = du > dl ? du : dl; vec2 sk = vec2(q.x, un); float fold = .5 + .5 * sin(un * 46. + 5. * fb(q * 5.) + q.x * 2.), pore = fb(q * 26.); vec3 S = vec3(.23, .125, .075) * (.55 + .5 * pore + .22 * fold); S = mix(S, vec3(.12, .055, .040), smoothstep(.10, .55, un) * .8); S *= .55 + .75 * max(0., .55 + .5 * q.x + .25 * q.y);
  float rim = smoothstep(.075, .02, un); S = mix(S, vec3(.42, .13, .09), rim * .8) + rim * pow(max(0., 1. - abs(un - .035) * 40.), 3.) * vec3(.55, .42, .34) * (.4 + .6 * h1(floor(q.xx * 60.))); c = mix(c, S, smoothstep(-.008, .010, e));
  float s = q.x * 11. + (q.x * 9.) * clamp(-du, 0., .4) * 1.2, id = floor(s), ff = fract(s) - .5 + (h1(vec2(id, 3.)) - .5) * .5, ll = .16 + .16 * h1(vec2(id, 9.)), t = -du / ll; float lash = step(0., -du + .02) * step(t, 1.) * smoothstep(.16 * (1. - t) + .02, .02 * (1. - t), abs(ff + t * t * .5 * sign(q.x))); c = mix(c, vec3(.006, .004, .003), lash * .92);
  return c; }
void main(){ float r = length(vP), an = atan(vP.y, vP.x), ro = 1. + .10 * (ns(vec2(an * 3. + 9., 1.)) - .5) + .07 * (ns(vec2(an * 11., 5.)) - .5) + .03 * (ns(vec2(an * 37., 8.)) - .5); float k = r / (ro * max(uOpen, .001)); float in_ = 1. - smoothstep(.985, 1.015, k);
  vec3 wood = vec3(.040, .024, .013) * (.4 + fb(vP * vec2(5., 26.))) * smoothstep(1.55, 1.0, k); vec3 c = wood * uK; float al = 1. - in_;
  float tun = smoothstep(.78, 1.0, k) * in_; c = mix(c, wood * .5 * uK, 0.); al = max(al, tun * .85);
  if (uEye > .001 && in_ > 0.) { vec2 p = vP / ro + uOff * (1. - uEye); vec3 e = eye(p) * uK * (.18 + .82 * smoothstep(1.02, .35, k)); c = mix(c, e, in_); al = 1.; }
  gl_FragColor = vec4(c, al); }`;
export function createPeep(ctx, { half = 13 } = {}) {
  const D = 0.12, R = D * Math.tan((half * Math.PI) / 180), geo = new THREE.PlaneGeometry(2, 2), u = { uOpen: { value: 0 }, uEye: { value: 0 }, uLid: { value: 0 }, uPupil: { value: 0.3 }, uT: { value: 0 }, uK: { value: 0.05 }, uGaze: { value: new THREE.Vector2(0, 0) }, uOff: { value: new THREE.Vector2(-2.4, 0.5) } };
  const m = new THREE.ShaderMaterial({ uniforms: u, vertexShader: 'varying vec2 vP; uniform float uS; void main(){ vP = position.xy * uS; gl_Position = projectionMatrix * modelViewMatrix * vec4( position.xy, 0., 1. ); }', fragmentShader: FS, transparent: true, depthTest: false, depthWrite: false, toneMapped: false }); u.uS = { value: 14 };
  const mesh = new THREE.Mesh(geo, m); mesh.frustumCulled = false; mesh.renderOrder = 50; mesh.scale.setScalar(R * 14); mesh.name = 'peep'; mesh.visible = false; ctx.scene.add(mesh);
  const F = { object: mesh, u, open: 0, eye: 0, lid: 0, pupil: 0.30, on(v) { mesh.visible = v; }, update(dt) { if (!mesh.visible) return; const c = ctx.camera; mesh.position.set(0, 0, -D).applyQuaternion(c.quaternion).add(c.position); mesh.quaternion.copy(c.quaternion); u.uT.value += dt; u.uOpen.value = F.open; u.uEye.value = F.eye; u.uLid.value = clamp(F.lid); u.uPupil.value = damp(u.uPupil.value, F.pupil, 9, dt); }, dispose() { geo.dispose(); m.dispose(); } };
  return F;
}
