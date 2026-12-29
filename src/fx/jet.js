// A jet of steam and fire out of a furnace door: four nested cones of running noise, one draw call. Points along -z of its group.
import * as THREE from 'three';
import { NOISE } from '../actors/walker.js';
import { rad } from '../core/space.js';

/** jet.fire(sec) blows once; jet.aim(pos, yaw, pitch) every frame; needs update(dt) (s.fx) */
export function createJet(ctx, { len = 5.4, half = 24, shells = 4 } = {}) {
  const seg = ctx.q.phone ? 14 : 24, rings = 10, P = [], N = [], A = [], I = [];
  for (let s = 0; s < shells; s++) { const k = (s + 1) / shells, base = P.length / 3; for (let j = 0; j <= rings; j++) for (let i = 0; i <= seg; i++) { const t = j / rings, a = (i / seg) * Math.PI * 2, r = (0.10 + Math.tan(rad(half)) * len * t) * k; P.push(Math.cos(a) * r, Math.sin(a) * r * 0.86, -len * t); N.push(Math.cos(a), Math.sin(a), 0); A.push(i / seg, t, k); } for (let j = 0; j < rings; j++) for (let i = 0; i < seg; i++) { const q = base + j * (seg + 1) + i; I.push(q, q + 1, q + seg + 1, q + 1, q + seg + 2, q + seg + 1); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('aU', new THREE.Float32BufferAttribute(A, 3)); g.setIndex(I);
  const U = { uT: { value: 0 }, uA: { value: 0 }, uB: { value: 0 }, uLen: { value: len } };
  const m = new THREE.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, side: THREE.DoubleSide, premultipliedAlpha: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    vertexShader: 'attribute vec3 aU; varying vec3 vU, vP; varying float vF; void main(){ vU=aU; vP=position; vec4 q=modelViewMatrix*vec4(position,1.); vec3 n=normalize(normalMatrix*normal), v=normalize(-q.xyz); vF=abs(dot(n,v)); vF=smoothstep(.05,.75,vF)*smoothstep(.15,.9,-q.z); gl_Position=projectionMatrix*q; }',
    fragmentShader: `varying vec3 vU, vP; varying float vF; uniform float uT, uA, uB, uLen; ${NOISE} void main(){ float t=vU.y, run=uT*(9.-5.*t); vec3 p=vec3(vP.xy*(3.2-1.6*t), t*uLen*1.15-run*.72)+vU.z*7.; float n=fN(p)*.55+fN(p*2.3+3.)*.30+fN(p*5.1)*.15; n=(n-.5)*2.2+.5; float e=smoothstep(uA,uA-.16,t+(n-.5)*.2)*smoothstep(uB-.02,uB+.2,t+(n-.5)*.25); float d=clamp(n*1.25-.22-t*.18,0.,1.)*e*vF*(1.-smoothstep(.62,1.,t))*mix(1.,.62,t); float hot=pow(1.-t,3.2)*(1.-.55*vU.z); vec3 st=mix(vec3(.085,.060,.044),vec3(.040,.034,.031),t)*(.65+.7*n); vec3 fi=mix(vec3(1.,.10,.006),vec3(1.,.42,.07),clamp(n*1.3-.2,0.,1.))*.17*hot*n; float a=d*.72; gl_FragColor=vec4(st*a+fi*d,a); }` });
  const mesh = new THREE.Mesh(g, m); mesh.visible = false; mesh.renderOrder = 7; mesh.frustumCulled = false; ctx.scene.add(mesh); let t = -1, sec = 1;
  return {
    mesh, fire(s = 1.3) { t = 0; sec = s; }, stop() { if (t >= 0) t = Math.max(t, sec); }, get on() { return t >= 0; },
    aim(p, yaw, pitch = -0.13) { mesh.position.copy(p); mesh.rotation.set(pitch, -yaw, 0, 'YXZ'); },
    update(dt) { if (t < 0) return; t += dt; U.uT.value += dt; U.uA.value = Math.min(1.35, t / 0.30 * 1.35); U.uB.value = t < sec ? -0.4 : -0.4 + (t - sec) / 0.6 * 1.7; mesh.visible = true; if (t > sec + 0.62) { t = -1; mesh.visible = false; } },
    dispose() { ctx.scene.remove(mesh); g.dispose(); m.dispose(); },
  };
}
