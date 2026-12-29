// Morning outside a glasshouse: grey blue sky, trees that rain has made soft, water on every pane. No picture is taken: each drop bends the same painted world.
import * as THREE from 'three';
import { DROPS } from './car.js';

const WORLD = /* glsl */`uniform float uDay, uTime; float dh( vec2 p ) { return fract( sin( dot( p, vec2( 127.1, 311.7 ) ) ) * 43758.5453 ); } float dn( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3. - 2. * f ); return mix( mix( dh( i ), dh( i + vec2( 1, 0 ) ), f.x ), mix( dh( i + vec2( 0, 1 ) ), dh( i + vec2( 1, 1 ) ), f.x ), f.y ); }
float df( vec2 p ) { return dn( p ) * .5 + dn( p * 2.1 + 3. ) * .27 + dn( p * 4.3 + 7. ) * .15 + dn( p * 9.1 ) * .08; }
/** the world in direction d; soft = how blurred */
vec3 dawn( vec3 d, float soft ) { float a = atan( d.x, - d.z ), y = d.y, c = df( vec2( a * 1.6, y * 3.2 ) + uTime * .006 ); vec3 sky = mix( vec3( .56, .70, .86 ), vec3( .27, .42, .66 ), smoothstep( - .05, .85, y ) ); sky *= .74 + .55 * c; sky += vec3( .30, .24, .15 ) * exp( - pow( ( a - .55 ) / .5, 2. ) - pow( ( y - .16 ) / .16, 2. ) );
  for ( int i = 0; i < 3; i ++ ) { float k = float( i ), h = .34 - k * .12 + ( df( vec2( a * ( 2.2 + k * 1.3 ) + k * 9., k ) ) - .5 ) * ( .52 - k * .10 ), n = df( vec2( a * 14., y * 16. ) + k * 5. ); float m = smoothstep( soft, - soft, y - h - ( n - .5 ) * .10 ); vec3 g = mix( vec3( .20, .28, .30 ), vec3( .050, .092, .075 ), k * .5 ) * ( .55 + .9 * n ); sky = mix( sky, g, m * ( .55 + .20 * k ) ); }
  sky = mix( sky, vec3( .20, .25, .26 ), smoothstep( - .05, - .5, y ) ); return sky * uDay; }`;

export function createDawn(ctx, P, { day = 0.13, amt = 0.85 } = {}) {
  const U = { uDay: { value: day }, uTime: { value: 20 }, uAmt: { value: amt }, uC: { value: new THREE.Vector3() }, uSpec: { value: 1 } }, made = [];
  const dome = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: U, vertexShader: 'varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * mat4( mat3( viewMatrix ) ) * vec4( position, 1. ); gl_Position = p.xyww; }', fragmentShader: `varying vec3 vD; ${WORLD} void main(){ gl_FragColor = vec4( dawn( normalize( vD ), .10 ), 1. ); }` })); dome.frustumCulled = false; dome.renderOrder = -5; ctx.scene.add(dome); made.push(dome.material);
  const pane = (roof) => { const m = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: U, vertexShader: 'varying vec3 vP, vN; void main(){ vec4 w = modelMatrix * vec4( position, 1. ); vP = w.xyz; vN = normalize( mat3( modelMatrix ) * normal ); gl_Position = projectionMatrix * viewMatrix * w; }', fragmentShader: `varying vec3 vP, vN; uniform float uAmt, uSpec; ${WORLD} ${DROPS}
    void main(){ vec3 d = normalize( vP - cameraPosition ), n = normalize( vN ); if ( dot( n, d ) > 0. ) n = - n; bool end = abs( n.z ) > .7; vec2 q = ${roof ? 'vec2( vP.z, atan( abs( vP.x ), vP.y - 2.4 ) * 1.55 )' : 'end ? vec2( vP.x, vP.y ) : vec2( vP.z, vP.y )'}; ${roof ? 'q.y = - q.y;' : ''}
      vec4 R = runs( q + vec2( 3., 0. ), vec2( .050, .34 ), uTime * .10, 3., 9. ), Q = runs( q + vec2( 7.3, .4 ), vec2( .033, .23 ), uTime * .13 + 4., 11., 9. ); vec3 A = net( q, .019, 9., 1., .26 ), B = net( q + .37, .0095, 9., 5., .20 ); float way = max( R.w, Q.w ); A.z *= 1. - way; B.z *= 1. - way; vec2 s = vec2( 0. ); float k = 0.; if ( B.z > .01 ) { s = B.xy; k = B.z; } if ( A.z > .01 ) { s = A.xy; k = A.z; } if ( Q.z > .01 ) { s = Q.xy; k = Q.z; } if ( R.z > .01 ) { s = R.xy; k = R.z; }
      float dist = length( vP - cameraPosition ); k *= smoothstep( 6., 1.6, dist ); float film = .5 + .5 * dn( q * 2.3 ); vec3 c = dawn( d, .17 + .10 * film ) * ( .88 + .10 * film ); c *= 1. - .18 * way; vec3 side = normalize( cross( n, vec3( 0., 1., 0. ) ) + 1e-4 ), up = cross( side, n );
      if ( k > .01 ) { float r = min( length( s ), 1. ); vec3 e = dawn( normalize( d - ( side * s.x + up * s.y ) * ( .25 + .75 * r * r ) ), .10 ); e *= mix( 1.22, .42, smoothstep( .5, 1., r ) ); e += uDay * uSpec * .8 * smoothstep( .42, .0, length( s - vec2( -.25, .45 ) ) ); c = mix( c, e, k ); }
      gl_FragColor = vec4( c, 1. ); }` }); made.push(m); return m; };
  for (const [n, roof] of [['glass_wall', false], ['glass_roof', true]]) { const m = pane(roof); P.node(n)?.traverse((o) => { if (o.isMesh) { o.material = m; o.renderOrder = 1; o.castShadow = o.receiveShadow = false; } }); }
  return { U, dome, update(dt) { U.uTime.value += dt; }, dispose() { ctx.scene.remove(dome); dome.geometry.dispose(); for (const m of made) m.dispose(); } };
}
/** colours of the three lights: sky, sun behind cloud, the lamp behind the door */
export function dawnLight(P, k = 1) { P.setLight(0, 1.0 * k, [0.66, 0.84, 1.06]); P.setLight(1, 0.42 * k, [1.0, 0.86, 0.66]); P.setLight(2, 0); }
