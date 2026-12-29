// Long gas fire under the television: one card with flames, drawn in the shader. k = 0..1.
import * as THREE from 'three';
import { damp, v3 } from '../core/space.js';
export function createHearth(ctx, P, { group = 5, level = 0.9, k = 0 } = {}) {
  const [x, y, z, w, h] = P.meta.fire, u = { uT: { value: 0 }, uK: { value: k } }, H = h * 1.15, g = new THREE.PlaneGeometry(w * 0.96, H);
  const m = new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1. ); }',
    fragmentShader: `varying vec2 vU; uniform float uT, uK; float h2( vec2 p ){ vec3 q = fract( vec3( p.xyx ) * .1031 ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.x + q.y ) * q.z ); } float n2( vec2 p ){ vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3. - 2. * f ); return mix( mix( h2( i ), h2( i + vec2( 1, 0 ) ), f.x ), mix( h2( i + vec2( 0, 1 ) ), h2( i + vec2( 1, 1 ) ), f.x ), f.y ); }
      float tongues( float s, float o ){ vec2 p = vec2( vU.x * 15. * s + o, vU.y ); float a = n2( vec2( p.x, uT * 1.6 + o ) ), b = n2( vec2( p.x * 2.6 + 3., p.y * 3.5 - uT * 3.6 + o ) ); float top = ( .20 + .62 * a * a + .22 * ( b - .5 ) ) * uK; float edge = smoothstep( 0., .05, vU.x ) * smoothstep( 1., .95, vU.x ); return smoothstep( top, top * .25, vU.y ) * edge * smoothstep( .0, .05, vU.y ); }
      void main(){ float a = tongues( 1., 0. ), b = tongues( 1.7, 9. ), f = a * .7 + b * .5; float blue = smoothstep( .16, .02, vU.y ) * uK; vec3 c = vec3( 1., .36, .07 ) * f * ( .35 + .9 * f ) + vec3( .02, .06, .20 ) * blue * ( .3 + a ); gl_FragColor = vec4( c * .085, 1. ); }` });
  const mesh = new THREE.Mesh(g, m); mesh.position.copy(v3(x, y - 0.02, z + H / 2 + 0.03)); mesh.renderOrder = 4; ctx.scene.add(mesh); const f = { mesh, k, on(k = 1) { f.k = k; }, level };
  f.update = (dt, t) => { u.uT.value = t % 900; u.uK.value = damp(u.uK.value, f.k, f.k > u.uK.value ? 3 : 7, dt); mesh.visible = P.group.visible && u.uK.value > 0.01; P.setLight(group, f.level * u.uK.value * (0.90 + 0.07 * Math.sin(t * 7.3 + Math.sin(t * 4.1) * 2) + 0.05 * Math.sin(t * 17.7))); };
  f.dispose = () => { ctx.scene.remove(mesh); g.dispose(); m.dispose(); P.setLight(group, 0); }; return f;
}
