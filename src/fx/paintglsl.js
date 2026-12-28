// GLSL for painted people: eyes that follow, lids, screaming mouths, somebody who melts out of the picture, axe cuts, the Frame-head looking out of it.
import PAINT from '../data/paint.json';
import { Vector4 } from 'three';
export const CELLS = [PAINT.cols, PAINT.rows];
export const EYES = PAINT.eyes.map((e) => (e ? new Vector4(e[0][0], e[0][1], e[1][0], e[1][1]) : new Vector4(-9, -9, -9, -9)));
export const PARS = /* glsl */`
uniform vec4 uEyes[ ${EYES.length} ]; uniform sampler2D tPaint2;
vec2 pCell( float c, vec2 u ) { u = clamp( u, vec2( 0.006 ), vec2( 0.994 ) ); return ( vec2( mod( c, ${CELLS[0]}.0 ), floor( c / ${CELLS[0]}.0 ) ) + u ) / vec2( ${CELLS[0]}.0, ${CELLS[1]}.0 ); }
float pHash( float n ) { return fract( sin( n * 91.345 ) * 47453.5453 ); }
float pNoise( float x ) { float i = floor( x ), f = fract( x ); return mix( pHash( i ), pHash( i + 1.0 ), f * f * ( 3.0 - 2.0 * f ) ); }
// moves the look of both eyes; returns how far inside an eye we are (for the lids) in z
vec3 pEyes( vec2 u, float c, vec2 gaze ) {
  vec4 e = uEyes[ int( c + 0.5 ) ]; vec2 a = ( u - e.xy ) * vec2( 0.8, 1.0 ), b = ( u - e.zw ) * vec2( 0.8, 1.0 ), d = dot( a, a ) < dot( b, b ) ? a : b; float r = length( d / vec2( 0.034, 0.017 ) ), k = smoothstep( 1.0, 0.35, r );
  return vec3( u - gaze * vec2( 0.0125, 0.006 ) * k, smoothstep( 1.25, 0.95, r ) );
}
`;
