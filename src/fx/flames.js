// Candle flames of a place: one small card for each, all in one draw call. A tear of light, blue at the wick, that breathes with its lamp group and can be made to lean.
import * as THREE from 'three';

const VS = `attribute vec4 iP; attribute float iG; uniform vec4 uLv0, uLv1; uniform vec3 uLean; varying vec2 vP; varying vec3 vK;
void main(){ float k = iG < 3.5 ? ( iG < 1.5 ? ( iG < .5 ? uLv0.x : uLv0.y ) : ( iG < 2.5 ? uLv0.z : uLv0.w ) ) : ( iG < 4.5 ? uLv1.x : uLv1.y );
  vec3 c = ( modelMatrix * vec4( iP.xyz, 1. ) ).xyz, f = cameraPosition - c; f.y = 0.; f = normalize( f ); vec3 r = vec3( f.z, 0., - f.x ); vP = position.xy * vec2( .17, .21 ) + vec2( 0., .050 ); vK = vec3( k, iP.w, dot( uLean.xz, r.xz ) );
  gl_Position = k < .004 ? vec4( 2., 2., 2., 1. ) : projectionMatrix * viewMatrix * vec4( c + r * vP.x + vec3( 0., vP.y, 0. ) + f * .010, 1. ); }`;
const FS = `varying vec2 vP; varying vec3 vK; uniform float uTime, uGain; float h( float n ){ return fract( sin( n * 91.345 ) * 4745.545 ); } float n1( float x ){ float i = floor( x ), f = fract( x ); f = f * f * ( 3. - 2. * f ); return mix( h( i ), h( i + 1. ), f ); }
void main(){ float s = vK.y * 37., on = min( vK.x, 1.1 ), H = ( .020 + .032 * on ) * ( .90 + .20 * n1( uTime * 4.6 + s ) ), y = vP.y / H; float cx = ( ( n1( uTime * 1.6 + s ) - .5 ) * .009 + ( n1( uTime * 6.1 + s * 2. ) - .5 ) * .0035 + vK.z * .034 ) * y * abs( y );
  float w = .0128 * ( .55 + .45 * on ) * pow( clamp( y + .09, 0., 1. ), .55 ) * pow( clamp( 1. - y, 0., 1. ), .80 ) + 1e-5, d = abs( vP.x - cx ) / w, in_ = step( - .09, y ) * step( y, 1. ), px = fwidth( vP.x ) / w;
  float body = ( 1. - smoothstep( .35, 1. + px, d ) ) * in_; vec3 c = mix( vec3( 1., .40, .075 ), vec3( 1., .74, .34 ), ( 1. - smoothstep( .1, .9, d ) ) * ( 1. - smoothstep( .35, 1., y ) ) ) * body * smoothstep( - .04, .34, y );
  c += vec3( .04, .10, .42 ) * .30 * ( 1. - smoothstep( .4, 1.25, d ) ) * ( 1. - smoothstep( 0., .32, y ) ) * in_; float r = length( ( vP - vec2( cx * .5, H * .45 ) ) * vec2( 1., .85 ) ); c += vec3( 1., .40, .11 ) * ( .085 * exp( - r * 105. ) + .016 * exp( - r * 42. ) ) * on;
  c *= smoothstep( .084, .050, abs( vP.x ) ) * smoothstep( - .054, - .030, vP.y ) * smoothstep( .154, .105, vP.y ); gl_FragColor = vec4( c * uGain, 1. ); }`;

/** flames [{pos, group}] of place P. P.lean (world vector): all of them bend that way */
export function createFlames(P, uTime) {
  const n = P.flames.length, g = new THREE.InstancedBufferGeometry(), q = new THREE.PlaneGeometry(1, 1); g.index = q.index; g.setAttribute('position', q.attributes.position); const p = new Float32Array(n * 4), k = new Float32Array(n);
  P.flames.forEach((f, i) => { p[i * 4] = f.pos.x; p[i * 4 + 1] = f.pos.y; p[i * 4 + 2] = f.pos.z; p[i * 4 + 3] = (i * 0.618034) % 1; k[i] = f.group; }); g.setAttribute('iP', new THREE.InstancedBufferAttribute(p, 4)); g.setAttribute('iG', new THREE.InstancedBufferAttribute(k, 1)); g.instanceCount = n;
  const U = { uTime, uGain: { value: 0.55 }, uLean: { value: (P.lean = new THREE.Vector3()) }, uLv0: { value: new THREE.Vector4() }, uLv1: { value: new THREE.Vector4() } };
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: U, vertexShader: VS, fragmentShader: FS, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, toneMapped: false, fog: false })); m.frustumCulled = false; m.renderOrder = 5; m.name = 'flames'; m.castShadow = m.receiveShadow = false;
  m.userData.flames = U; P.flameSet = (level, flick) => { const a = (i) => level[i] * flick[i]; U.uLv0.value.set(a(0), a(1), a(2), a(3)); U.uLv1.value.set(a(4), a(5), 0, 0); }; return m;
}
