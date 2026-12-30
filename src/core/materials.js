// Materials. Rooms: light baked by Cycles in 6 groups (light map or per vertex); the shader re-colours every group live, bends it with the normal map
// using the real lamp positions, adds lamp highlights, box-projected reflections and soft capsule shadows of moving figures.
// Moving things: the same lamps through a "light set" (ambient cube from baked probes + 3 strongest lamps). Unit everywhere: irradiance / PI.
import * as THREE from 'three';
import TILE from '../data/tile.json';
const DEF = Object.assign({}, ...Object.values(import.meta.glob('../data/mat/*.json', { eager: true, import: 'default' })));

export const NCAP = 3;
const v4 = (n) => Array.from({ length: n }, () => new THREE.Vector4()), c3 = (n) => Array.from({ length: n }, () => new THREE.Vector3());

const VPARS = /* glsl */`
varying vec3 vWp; varying vec2 vUv0;
#ifdef BAKE_LM
  varying vec2 vUvL;
  #ifndef USE_UV1
    attribute vec2 uv1;
  #endif
#endif
#ifdef BAKE_VL
  attribute vec4 _vl0; attribute vec4 _vl1; varying vec3 vL0; varying vec3 vL1;
#ifdef VMIX
  varying float vMix;
#endif
#ifdef DIRT
  varying float vDirt;
#endif
#endif
uniform float uTime;
`;
const VEND = /* glsl */`
{ vec4 mwp = vec4( transformed, 1.0 );
  #ifdef USE_INSTANCING
    mwp = instanceMatrix * mwp;
  #endif
  vWp = ( modelMatrix * mwp ).xyz; }
vUv0 = uv;
#ifdef BAKE_LM
  vUvL = uv1;
#endif
#ifdef BAKE_VL
  vL0 = _vl0.xyz * _vl0.xyz * _vl0.xyz * 6.0; vL1 = _vl1.xyz * _vl1.xyz * _vl1.xyz * 6.0;
#ifdef VMIX
  vMix = _vl0.w;
#endif
#ifdef DIRT
  vDirt = _vl1.w;
#endif
#endif
`;
const FPARS = /* glsl */`
varying vec3 vWp; varying vec2 vUv0; uniform float uTime;
#if defined( BAKE_LM ) || defined( BAKE_VL )
  #define BAKED
  uniform vec4 uLp[ NF ]; uniform vec4 uLd[ NF ]; uniform vec4 uLg[ NF ]; uniform vec4 uLh[ NF ]; uniform vec3 uLc[ NF ]; uniform vec3 uGc[ 6 ];
  #if NS > 0
    uniform vec4 uCapA[ 3 ]; uniform vec4 uCapB[ 3 ];
  #endif
#endif
#ifdef BAKE_LM
  uniform sampler2D tLm0; uniform sampler2D tLm1; varying vec2 vUvL;
#endif
#ifdef BAKE_VL
  varying vec3 vL0; varying vec3 vL1;
#endif
#ifdef DYN
  uniform vec3 uCube[ 6 ]; uniform vec4 uKp[ 3 ]; uniform vec3 uKc[ 3 ]; uniform float uWrap;
#endif
uniform vec3 uBoxMin; uniform vec3 uBoxMax; uniform vec3 uBoxPos; uniform vec3 uEnvK;
#ifdef PEEL
  uniform sampler2D tB_a; uniform sampler2D tB_n; uniform sampler2D tB_r; uniform sampler2D tPeel; uniform float uPeel; uniform vec2 uPeelS; uniform vec3 uTintB;
  float mPeelK = 1.0; float mPeelE = 0.0;
#endif
#ifdef VMIX
  varying float vMix;   // how much of the under layer shows at this vertex ("a~b" soil, "a^b" plaster that breaks off)
#endif
#ifdef DIRT
  varying float vDirt;  // rain streaks, splashed earth, moss
#endif
float mAO = 1.0;
#if defined( WET ) || defined( DIRT ) || defined( PEEL )
  float mH2( vec2 p ) { vec3 q = fract( vec3( p.xyx ) * 0.1031 ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.x + q.y ) * q.z ); }
  float mN2( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( mH2( i ), mH2( i + vec2( 1.0, 0.0 ) ), f.x ), mix( mH2( i + vec2( 0.0, 1.0 ) ), mH2( i + vec2( 1.0 ) ), f.x ), f.y ); }
#endif
#ifdef WET
  uniform float uWet; uniform float uRain; uniform float uRoll; float mPud = 0.0; float mUp = 0.0;
  uniform vec4 uWeb; // lightning that runs over wet ground: x, z of where it went in, radius, strength
  float mCell( vec2 p ) { vec2 c = floor( p ), f = fract( p ); float a = 9.0, b = 9.0; for ( int i = - 1; i < 2; i ++ ) for ( int j = - 1; j < 2; j ++ ) { vec2 g = vec2( float( i ), float( j ) ), o = g + vec2( mH2( c + g ), mH2( c + g + 31.7 ) ) - f; float d = dot( o, o ); if ( d < a ) { b = a; a = d; } else b = min( b, d ); } return sqrt( b ) - sqrt( a ); }
  vec3 mWeb() { vec2 q = vWp.xz - uWeb.xy; float r = length( q ); if ( r > uWeb.z ) return vec3( 0.0 ); float s = floor( uTime * 13.0 ) * 1.73, k = smoothstep( uWeb.z, uWeb.z * 0.72, r ), fr = smoothstep( 0.55, 0.0, uWeb.z - r );
    vec2 w = vec2( mN2( q * 1.9 + s ), mN2( q * 1.9 - s + 7.0 ) ) - 0.5; float e = mCell( q * 0.62 + w * 0.42 + floor( uTime * 5.0 ) * 0.17 ), e2 = mCell( q * 2.1 + w * 0.9 + s ); float a = smoothstep( 0.055, 0.0, e ) + 0.5 * smoothstep( 0.05, 0.0, e2 ) * smoothstep( 0.5, 0.0, e );
    return ( vec3( 0.55, 0.80, 1.0 ) * a * ( 0.6 + 2.0 * fr ) + vec3( 0.05, 0.22, 0.9 ) * ( 0.35 * smoothstep( 0.40, 0.0, e ) + 0.10 + 0.5 * fr ) ) * max( k, fr ) * ( 0.35 + 0.65 * smoothstep( 0.0, 0.5, mUp ) ); }
#ifdef SOFTMIX
  #define PUDK ( 1.0 - mPeelK * 0.8 )
#elif defined( PEEL )
  #define PUDK 0.0
#else
  #define PUDK 1.0
#endif
  vec2 mRipple( vec2 p, float t ) { // rings where drops fall: slope of the water
    vec2 g = vec2( 0.0 );
    for ( int k = 0; k < 2; k ++ ) { vec2 q = p * ( k == 0 ? 5.0 : 7.3 ) + float( k ) * 11.7, c = floor( q ); float h = mH2( c ), a = fract( t * 1.25 + h ), n = floor( t * 1.25 + h ); vec2 o = vec2( mH2( c + n * 1.7 ), mH2( c - n * 2.3 ) ) * 0.4 + 0.3, d = fract( q ) - o; float r = length( d ) + 1e-4, w = r - a * 0.42; g += d / r * sin( w * 62.0 ) * smoothstep( 0.075, 0.0, abs( w ) ) * ( 1.0 - a ) * ( 1.0 - a ) * smoothstep( 0.5, 0.40, r ); }
    return g;
  }
#endif
#ifdef PANE
  uniform vec3 uPo; uniform vec3 uPu; uniform vec3 uPv; uniform vec3 uPl; uniform vec4 uPk;
  float pH( vec2 p ) { vec3 q = fract( vec3( p.xyx ) * 0.1031 ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.x + q.y ) * q.z ); }
  float mPane( vec3 P ) { // shadows of the water that runs down the windscreen
    vec3 n = cross( uPu, uPv ); float k = dot( uPo - P, n ) / dot( uPl, n ); if ( k < 0.0 ) return 1.0; vec3 r = P + uPl * k - uPo; vec2 q = vec2( dot( r, uPu ), dot( r, uPv ) ); float s = 0.0, t = uPk.x, soft = 1.0 / ( 1.0 + 2.2 * k );
    for ( int i = 0; i < 2; i ++ ) { float fi = float( i ), S = i == 0 ? 0.074 : 0.043, u = q.x / S + fi * 0.37, id = floor( u ), h = pH( vec2( id, fi * 7.0 + 3.0 ) ), h2 = pH( vec2( id + 31.0, fi ) ), x = u - id - 0.5 + 0.30 * ( h2 - 0.5 ) + 0.13 * sin( q.y * ( 17.0 + 13.0 * h ) + h * 40.0 ) + 0.05 * sin( q.y * 47.0 + h2 * 30.0 );
      float y = fract( q.y * ( 0.9 + 0.8 * h ) + t * ( 0.05 + 0.16 * h2 ) + h * 9.0 ), w = mix( 34.0, 120.0, soft ); s += exp( - x * x * w ) * ( smoothstep( 0.0, 0.025, y ) * exp( - y * 13.0 ) * 1.1 + 0.42 * ( 1.0 - y ) ) * step( h, 0.78 ) * ( 0.55 + 0.45 * soft ); }
    vec2 g = q / 0.034, c = floor( g ); vec2 o = vec2( pH( c + 3.0 ), pH( c + 17.0 ) ) - 0.5; float d = length( g - c - 0.5 - o * 0.5 ), z = 0.12 + 0.20 * pH( c + 41.0 ); s += 0.42 * soft * smoothstep( z + 0.05, z - 0.04, d ) * step( pH( c + 57.0 ), 0.62 );
    return mix( 1.0, clamp( 1.42 - 1.25 * s, 0.22, 1.42 ), uPk.y );
  }
#endif
vec3 mSpec( vec3 N, vec3 V, vec3 L, vec3 f0, float a, float grow ) {
  vec3 H = normalize( L + V ); float nl = max( dot( N, L ), 0.0 ), nv = max( dot( N, V ), 1e-3 ), nh = max( dot( N, H ), 0.0 ), vh = max( dot( V, H ), 0.0 );
  float b = clamp( a + grow, 0.0, 1.0 ), b2 = b * b, q = nh * nh * ( b2 - 1.0 ) + 1.0; float D = b2 / ( 3.14159 * q * q ) * ( a * a / max( b2, 1e-5 ) );
  float G = 0.5 / max( mix( 2.0 * nl * nv, nl + nv, a ), 1e-3 ), x = 1.0 - vh, x2 = x * x; return ( f0 + ( 1.0 - f0 ) * x2 * x2 * x ) * min( D * G * nl, 60.0 );
}
#if defined( BAKED )
  #if NS > 0
  float mCap( vec3 l, float d ) { // soft shadow of up to three moving capsules, 1 = lit
    float o = 1.0;
    #pragma unroll_loop_start
    for ( int i = 0; i < 3; i ++ ) {
      if ( uCapA[ i ].w > 0.0 ) { vec3 u = uCapB[ i ].xyz - uCapA[ i ].xyz, w = vWp - uCapA[ i ].xyz; float uu = dot( u, u ) + 1e-5, ul = dot( u, l ), uw = dot( u, w ), lw = dot( l, w ); float t = clamp( ( ul * uw - uu * lw ) / max( uu - ul * ul, 1e-3 ), 0.0, d ), s = clamp( ( uw + t * ul ) / uu, 0.0, 1.0 ); t = clamp( s * ul - lw, 0.0, d );
        float e = 0.03 + 0.10 * t; o *= smoothstep( uCapA[ i ].w * uCapB[ i ].w - e * 0.5, uCapA[ i ].w + e, length( w + t * l - s * u ) ); }
    }
    #pragma unroll_loop_end
    return o;
  }
  float mCapAO( vec3 n ) {
    float o = 1.0;
    #pragma unroll_loop_start
    for ( int i = 0; i < 3; i ++ ) {
      if ( uCapA[ i ].w > 0.0 ) { vec3 u = uCapB[ i ].xyz - uCapA[ i ].xyz; vec3 v = uCapA[ i ].xyz + u * clamp( dot( vWp - uCapA[ i ].xyz, u ) / ( dot( u, u ) + 1e-5 ), 0.0, 1.0 ) - vWp; float d2 = dot( v, v ) + 1e-4; o *= 1.0 - 0.9 * clamp( ( 0.25 + max( dot( n, v ) * inversesqrt( d2 ), 0.0 ) ) * uCapA[ i ].w * uCapA[ i ].w / d2, 0.0, 1.0 ); }
    }
    #pragma unroll_loop_end
    return o;
  }
  #endif
  void mBaked( vec3 B0, vec3 B1, vec3 N, vec3 Ng, vec3 V, float rough, vec3 f0, out vec3 dif, out vec3 spc ) {
    vec4 Ba = vec4( B0, B1.x ); vec2 Bb = B1.yz; vec4 Sa = vec4( 1e-4 ); vec2 Sb = vec2( 1e-4 ); vec3 Ld[ NF ]; float Le[ NF ]; float Lr[ NF ];
    #pragma unroll_loop_start
    for ( int i = 0; i < NF; i ++ ) {
      { vec3 q = uLp[ i ].xyz - vWp; float d2 = max( dot( q, q ), 0.004 ), d = sqrt( d2 ); q /= d; float e = uLh[ i ].z / d2 * max( uLd[ i ].w, dot( - q, uLd[ i ].xyz ) ); Ld[ i ] = q; Le[ i ] = max( e, 0.0 ); Lr[ i ] = d; float g = Le[ i ] * max( dot( Ng, q ), 0.0 ); Sa += g * uLg[ i ]; Sb += g * uLh[ i ].xy; }
    }
    #pragma unroll_loop_end
    vec4 va = smoothstep( vec4( 0.28 ), vec4( 0.85 ), Ba / Sa ); vec2 vb = smoothstep( vec2( 0.28 ), vec2( 0.85 ), Bb / Sb );
    dif = Ba.x * uGc[ 0 ] + Ba.y * uGc[ 1 ] + Ba.z * uGc[ 2 ] + Ba.w * uGc[ 3 ] + Bb.x * uGc[ 4 ] + Bb.y * uGc[ 5 ];
    vec3 base = dif * 0.10; dif *= 0.88 + 0.12 * clamp( dot( N, Ng ) * 1.4 - 0.4, 0.0, 1.0 ); spc = vec3( 0.0 ); float a = max( rough * rough, 0.012 );
    #pragma unroll_loop_start
    for ( int i = 0; i < NF; i ++ ) {
      { float vis = ( dot( va, uLg[ i ] ) + dot( vb, uLh[ i ].xy ) ) * uLh[ i ].w * smoothstep( 0.0, 0.10, dot( Ng, Ld[ i ] ) ); vec3 c = uLc[ i ] * Le[ i ] * vis; float nm = max( dot( N, Ld[ i ] ), 0.0 ), oc = 1.0;
        #if UNROLLED_LOOP_INDEX < NS
          oc = mCap( Ld[ i ], Lr[ i ] );
        #endif
        dif += c * ( nm * oc - max( dot( Ng, Ld[ i ] ), 0.0 ) ); spc += c * 3.14159 * oc * mSpec( N, V, Ld[ i ], f0, a, uLp[ i ].w / Lr[ i ] ); }
    }
    #pragma unroll_loop_end
    dif = max( dif, base );
    #if NS > 0
      dif *= mCapAO( Ng );
    #endif
  }
#endif
#ifdef DYN
  void mDyn( vec3 N, vec3 V, float rough, vec3 f0, out vec3 dif, out vec3 spc ) {
    vec3 n2 = N * N; dif = n2.x * ( N.x > 0.0 ? uCube[ 0 ] : uCube[ 1 ] ) + n2.y * ( N.y > 0.0 ? uCube[ 2 ] : uCube[ 3 ] ) + n2.z * ( N.z > 0.0 ? uCube[ 4 ] : uCube[ 5 ] ); { vec3 R = reflect( - V, N ), r2 = R * R; spc = f0 * 1.25 * ( r2.x * ( R.x > 0.0 ? uCube[ 0 ] : uCube[ 1 ] ) + r2.y * ( R.y > 0.0 ? uCube[ 2 ] : uCube[ 3 ] ) + r2.z * ( R.z > 0.0 ? uCube[ 4 ] : uCube[ 5 ] ) ); } float a = max( rough * rough, 0.012 ); // metal picks up the soft light of the room too
    #pragma unroll_loop_start
    for ( int i = 0; i < 3; i ++ ) {
      { vec3 q = uKp[ i ].xyz - vWp; float d2 = max( dot( q, q ), 0.05 ); q *= inversesqrt( d2 ); vec3 e = uKc[ i ] / d2; dif += e * max( ( dot( N, q ) + uWrap ) / ( 1.0 + uWrap ), 0.0 ); spc += e * 3.14159 * mSpec( N, V, q, f0, a, uKp[ i ].w ); }
    }
    #pragma unroll_loop_end
  }
#endif
vec3 mW( vec3 n ) { return normalize( ( vec4( n, 0.0 ) * viewMatrix ).xyz ); }
`;
const FCOLOR = /* glsl */`
#ifdef PEEL
{ vec4 b = texture2D( tB_a, vUv0 * uPeelS.y ); b.rgb *= uTintB; float m = texture2D( tPeel, vUv0 * uPeelS.x ).r;
#ifdef VMIX
  float T = vMix * 1.5 - 0.25;
#else
  float T = uPeel + ( mN2( vec2( vWp.x + vWp.y * 0.7, vWp.z + vWp.y * 1.1 ) * 0.45 + 5.3 ) - 0.5 ) * 2.8 * uPeel * ( 1.0 - uPeel );   // it lets go in some corners and holds in others
#endif
#ifdef SOFTMIX
  m += clamp( dot( diffuseColor.rgb - b.rgb, vec3( 0.5 ) ), - 0.12, 0.12 ); mPeelK = smoothstep( T - 0.11, T + 0.11, m ); diffuseColor.rgb = mix( b.rgb, diffuseColor.rgb, mPeelK ) * ( 1.0 - 0.35 * mPeelK * ( 1.0 - mPeelK ) );
#else
  mPeelK = smoothstep( T - 0.012, T + 0.012, m ); mPeelE = ( 1.0 - smoothstep( 0.0, 0.07, T - m ) ) * ( 1.0 - mPeelK );
  float lip = smoothstep( 0.05, 0.0, m - T ) * mPeelK; diffuseColor.rgb = mix( b.rgb * ( 1.0 - 0.65 * mPeelE ), diffuseColor.rgb * ( 1.0 - 0.25 * smoothstep( 0.20, 0.0, m - T ) ) + lip * 0.10, mPeelK );
#endif
}
#endif
#ifdef DIRT
{ float h = vWp.x + vWp.z, n = mN2( vec2( h * 7.0, vWp.y * 0.7 ) ) * 0.5 + mN2( vec2( h * 2.3, vWp.y * 1.9 + 7.0 ) ) * 0.35 + mN2( vec2( h * 23.0, vWp.y * 9.0 ) ) * 0.15, d = smoothstep( 0.05, 0.95, vDirt * ( 0.45 + 1.25 * n ) );
  diffuseColor.rgb = mix( diffuseColor.rgb, diffuseColor.rgb * mix( vec3( 0.30, 0.27, 0.22 ), vec3( 0.17, 0.21, 0.10 ), smoothstep( 0.45, 0.95, vDirt ) ), d ); }
#endif
`;
const FROUGH = /* glsl */`
#ifdef ORM
  metalnessFactor *= texelRoughness.b; mAO = texelRoughness.r;
#endif
#ifdef WET
  mUp = mW( normalize( vNormal ) * ( gl_FrontFacing ? 1.0 : - 1.0 ) ).y; { float w = uWet * ( 0.45 + 0.55 * max( mUp, 0.0 ) );
  #ifndef CARD
    float flatK = smoothstep( 0.965, 0.992, mUp ) * PUDK, hgt = dot( diffuseColor.rgb, vec3( 0.6 ) ) + mAO * 0.10; mPud = flatK * uWet * smoothstep( 0.50, 0.60, mN2( ( vWp.xz + vec2( uRoll, 0.0 ) ) * 0.42 + 3.1 ) * 0.66 + mN2( ( vWp.xz + vec2( uRoll, 0.0 ) ) * 1.9 ) * 0.34 - hgt * 0.22 - 0.03 );
  #endif
  diffuseColor.rgb *= mix( 1.0, 0.52, w ) * mix( 1.0, 0.42, mPud ); 
  #ifdef CARD
    roughnessFactor = max( roughnessFactor, 0.62 );
  #else
    roughnessFactor = mix( mix( roughnessFactor, roughnessFactor * 0.42 + 0.06, w ), 0.035, mPud );
  #endif
  mAO = mix( mAO, 1.0, mPud ); }
#endif
#ifdef PEEL
  { vec3 b = texture2D( tB_r, vUv0 * uPeelS.y ).rgb; roughnessFactor = mix( b.g, roughnessFactor, mPeelK ); metalnessFactor *= mPeelK; mAO = mix( b.r * ( 1.0 - 0.5 * mPeelE ), mAO, mPeelK ); }
#endif
`;
const FNORMAL = /* glsl */`
#ifdef WET
  { vec3 nn = normalize( nonPerturbedNormal ); normal = normalize( mix( normal, nn, mPud * 0.96 ) ); float nr = smoothstep( 13.0, 5.0, vViewPosition.z ) * uRain;
  #ifndef CARD
    if ( mUp > 0.9 && nr > 0.01 ) { vec2 g = mRipple( vWp.xz + vec2( uRoll, 0.0 ), uTime ) * nr * mix( 0.05, 0.22, mPud ); normal = normalize( normal + ( viewMatrix * vec4( g.x, 0.0, g.y, 0.0 ) ).xyz ); }
    else if ( nr > 0.01 && abs( mUp ) < 0.3 ) { float r = mN2( vec2( ( vWp.x + vWp.z ) * 34.0, vWp.y * 3.0 + uTime * 2.6 ) ) - mN2( vec2( ( vWp.x + vWp.z ) * 34.0 + 0.7, vWp.y * 3.0 + uTime * 2.6 ) ); normal = normalize( normal + vec3( r * 0.16 * nr, 0.0, 0.0 ) ); }
  #endif
  }
#endif
#if defined( PEEL ) && defined( USE_NORMALMAP_TANGENTSPACE )
  { vec3 b = texture2D( tB_n, vUv0 * uPeelS.y ).xyz * 2.0 - 1.0; vec3 nb = normalize( tbn * b ); normal = normalize( mix( nb, normal, mPeelK ) );
    vec2 g = vec2( dFdx( mPeelK ), dFdy( mPeelK ) ); vec3 px = dFdx( - vViewPosition ), py = dFdy( - vViewPosition ), r1 = cross( py, nonPerturbedNormal ), r2 = cross( nonPerturbedNormal, px ); float det = dot( px, r1 ); normal = normalize( abs( det ) * normal - 0.004 * sign( det ) * ( g.x * r1 + g.y * r2 ) ); }
#endif
`;
// the torch never burns a hole into the picture: strong direct light is pressed together like an eye does it
const FNEAR = '\n#ifdef CARD\n reflectedLight.directSpecular *= 0.16;\n#endif\n{ reflectedLight.directDiffuse = min( reflectedLight.directDiffuse, vec3( 400.0 ) ); reflectedLight.directSpecular = min( reflectedLight.directSpecular, vec3( 400.0 ) ); float lt = dot( reflectedLight.directDiffuse + reflectedLight.directSpecular * 0.5, vec3( 0.333 ) ); float kc = 1.0 / ( 1.0 + lt * 5.0 ); reflectedLight.directDiffuse *= kc; reflectedLight.directSpecular *= kc; }';
const FENV = /* glsl */`
#if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
{ vec3 Vw = normalize( cameraPosition - vWp ), Rw = reflect( - Vw, mW( geometryNormal ) );
  #ifdef BOXENV
    vec3 ta = ( uBoxMax - vWp ) / Rw, tb = ( uBoxMin - vWp ) / Rw, tm = max( ta, tb ); Rw = vWp + Rw * max( min( min( tm.x, tm.y ), tm.z ), 0.0 ) - uBoxPos;
  #endif
  radiance += textureLod( envMap, envMapRotation * normalize( Rw ), roughnessToMip( material.roughness ) ).rgb * uEnvK * mAO; }
#endif
`;
const FBAKE = /* glsl */`
#if defined( BAKED ) || defined( DYN )
{ vec3 md, ms, Vw = normalize( cameraPosition - vWp ), Nw = mW( geometryNormal ); float rS = material.roughness;
  #ifdef WET
    rS = max( rS, 0.34 ); // the sources outside are far and wide: no mirror picture of them
    const float ENVMAX = 0.42;
  #else
    const float ENVMAX = 1.3;
  #endif
  #ifdef BAKED
    #ifdef BAKE_LM
      vec3 B0 = texture2D( tLm0, vUvL ).rgb, B1 = texture2D( tLm1, vUvL ).rgb; B0 = B0 * B0 * B0 * 6.0; B1 = B1 * B1 * B1 * 6.0;
    #else
      vec3 B0 = vL0, B1 = vL1;
    #endif
    #ifdef PANE
      { float pn = mPane( vWp ); B0.y *= pn; B1.x *= pn; }
    #endif
    mBaked( B0, B1, Nw, mW( nonPerturbedNormal ), Vw, rS, material.specularColorBlended, md, ms );
    reflectedLight.indirectSpecular *= clamp( dot( md, vec3( 6.0 ) ), 0.10, ENVMAX );
  #else
    mDyn( Nw, Vw, rS, material.specularColorBlended, md, ms ); reflectedLight.indirectSpecular *= clamp( dot( md, vec3( 6.0 ) ), 0.10, ENVMAX );
  #endif
  #ifdef SOIL
    ms *= mix( 0.14, 0.40, mPud ); // earth and grass swallow the moon, only the puddles give it back
  #endif
  reflectedLight.indirectDiffuse += md * material.diffuseContribution * mAO; reflectedLight.directSpecular += ms * mix( 1.0, mAO, 0.8 );
  #ifdef WAXGLOW
    vec3 wg = vec3( 0.0 );
    #pragma unroll_loop_start
    for ( int i = 0; i < NF; i ++ ) { wg += uLc[ i ] * exp( - 26.0 * distance( vWp, uLp[ i ].xyz ) ); }
    #pragma unroll_loop_end
    totalEmissiveRadiance += wg * diffuseColor.rgb * 2.2;
  #endif
}
#endif
`;
// A half float picture holds 65504. A torch on wet steel at arm's length goes past it, and one such point becomes a black hole after the blur.
const FSAFE = 'if ( ! ( dot( outgoingLight, vec3( 1.0 ) ) < 1e6 ) ) outgoingLight = vec3( 0.0 ); outgoingLight = min( outgoingLight, vec3( 3.0 ) );\n#ifdef WET\noutgoingLight = min( outgoingLight, vec3( 0.55 ) + 0.1 * outgoingLight ); // one wet pixel far away is no lamp\nif ( uWeb.w > 0.001 ) outgoingLight += mWeb() * uWeb.w;\n#endif';
// level and glossy things tell the film stage (film.js) how much of a mirror they are: alpha 1 = none
const FMIRROR = /* glsl */`
#ifdef MIRR
  { float up = smoothstep( 0.965, 0.995, mW( nonPerturbedNormal ).y ); if ( up > 0.0 ) { vec3 Vm = normalize( cameraPosition - vWp ); float x = 1.0 - clamp( dot( mW( normal ), Vm ), 0.0, 1.0 ), x2 = x * x, r = material.roughness;
    #ifdef WET
      float g = max( mPud, 0.22 * uWet * smoothstep( 0.75, 0.25, r ) );
    #else
      float g = smoothstep( 0.62, 0.14, r ) * mAO;
    #endif
    gl_FragColor.a = 1.0 - up * clamp( ( 0.045 + 0.90 * x2 * x2 * x ) * g, 0.0, 0.85 ); } }
#endif
`;
const FGLASS = /* glsl */`
#ifdef GLASS
  { vec3 sp = totalSpecular; float f = clamp( max( sp.r, max( sp.g, sp.b ) ), 0.0, 1.0 ); outgoingLight = sp + totalDiffuse * 0.06 + totalEmissiveRadiance; diffuseColor.a = clamp( 0.10 + f * 0.5, 0.0, 1.0 ); }
#endif
`;

export function createMaterials(ctx) {
  const { renderer, q, assets } = ctx, NF = q.phone ? 4 : 10, NS = q.phone ? 0 : 4;
  const G = { uTime: { value: 0 }, uWind: { value: 1 }, uHang: { value: new THREE.Vector4(0, 0, 0, 0) }, uCapA: { value: v4(NCAP) }, uCapB: { value: v4(NCAP) } };
  const pmrem = new THREE.PMREMGenerator(renderer), empty = new THREE.Scene(); empty.background = new THREE.Color(0x000000);
  const ENVSIZE = q.phone ? 64 : 128, blackEnv = pmrem.fromScene(empty, 0, 0.1, 10, { size: ENVSIZE });
  const zero = { uWeb: { value: new THREE.Vector4() }, uBoxMin: { value: new THREE.Vector3(-1e3, -1e3, -1e3) }, uBoxMax: { value: new THREE.Vector3(1e3, 1e3, 1e3) }, uBoxPos: { value: new THREE.Vector3() }, uEnvK: { value: new THREE.Vector3(1, 1, 1) } };
  const warned = new Set(), sets = new Set(), black = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); black.needsUpdate = true;

  /** adds our shader code to a MeshStandardMaterial. mode: lm | vl | dyn | plain */
  function patch(m, mode, uniforms, { defs = {}, patch: p = null, key = '' } = {}) {
    const D = { ...(mode === 'lm' ? { BAKE_LM: 1 } : mode === 'vl' ? { BAKE_VL: 1 } : mode === 'dyn' ? { DYN: 1 } : {}), ...defs }; Object.assign(m.defines ??= {}, D);
    const U = { uTime: G.uTime, uCapA: G.uCapA, uCapB: G.uCapB, ...zero, ...uniforms, ...(p?.uniforms ?? {}) }; m.userData.u = U;
    const pk = p ? hash([p.vpars, p.vbegin, p.fpars, p.fcolor, p.frough, p.fnormal, p.femissive, p.fout].join('|')) : 0;
    m.customProgramCacheKey = () => `m${mode}|${JSON.stringify(D)}|${pk}|${key}|${NF}${NS}`;
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, U); const nf = (x) => x.replace(/\bNF\b/g, NF).replace(/\bNS\b/g, NS);
      s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${VPARS}\n${p?.vpars ?? ''}`).replace('#include <begin_vertex>', `#include <begin_vertex>\n${p?.vbegin ?? ''}`).replace('#include <project_vertex>', `#include <project_vertex>\n${VEND}`);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>`).replace('#include <clipping_planes_pars_fragment>', `#include <clipping_planes_pars_fragment>\n${nf(FPARS)}\n${p?.fpars ?? ''}`)
        .replace('#include <color_fragment>', `#include <color_fragment>\n${FCOLOR}\n${p?.fcolor ?? ''}`).replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>\n${FROUGH}\n${p?.frough ?? ''}`)
        .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${FNORMAL}\n${p?.fnormal ?? ''}`).replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\n${p?.femissive ?? ''}`)
        .replace('#include <lights_fragment_maps>', FENV).replace('#include <lights_fragment_end>', `#include <lights_fragment_end>\n${FNEAR}\n${nf(FBAKE)}`).replace('#include <opaque_fragment>', `${FGLASS}\n${p?.fout ?? ''}\n${FSAFE}\n#include <opaque_fragment>\n${FMIRROR}`);
    };
    return m;
  }

  /** puts a texture set on a material as soon as it is loaded; the material is only shown after places.load() / actor.load() waited for `ready` */
  async function dress(m, name, d) {
    const jobs = []; if (!(await assets.has(name))) { if (!d.color && !d.kind && !warned.has(name)) { warned.add(name); console.warn(`no texture set "${name}"`); m.color.set('#5a554c'); } return m; }
    const put = (k, f) => jobs.push(assets.tex(`${name}_${k}`, { srgb: k === 'a', repeat: d.repeat !== false }).then(f, () => {}));
    put('a', (t) => { m.map = t; }); if (d.flat) { m.roughness = d.flat; m.metalness = 0; } else put('n', (t) => { m.normalMap = t; }); if (!d.flat) put('r', (t) => { m.roughnessMap = t; m.roughness = d.roughK ?? 1; m.metalness = 1; m.defines.ORM = 1; });
    await Promise.all(jobs); if (d.tint) m.color.setRGB(...d.tint); if (d.normalK) m.normalScale.set(d.normalK, d.normalK); m.needsUpdate = true; return m;
  }

  const base = (d) => { const m = new THREE.MeshStandardMaterial({ color: d.color && !d.tex ? d.color : '#ffffff', roughness: d.rough ?? 0.8, metalness: d.metal ?? 0, envMap: blackEnv.texture }); if (d.side === 2) m.side = THREE.DoubleSide; if (d.alpha) { m.alphaTest = d.alpha; m.alphaToCoverage = true; m.forceSinglePass = true; } return m; };

  /** material of a baked room */
  async function env(place, full) {
    const lm = full.endsWith('@lm'), name = full.replace('@lm', ''), key = full; if (place.mats.has(key)) return place.mats.get(key);
    const [top, under] = name.split(/[+~^]/), how = /[~^]/.exec(name)?.[0], d = DEF[top] ?? {}, mode = lm ? 'lm' : 'vl'; let m;   // a+b: b shows where uPeel says; a^b, a~b: every vertex says how much
    if (d.kind === 'window') m = windowGlow(place); else if (d.kind === 'shaft') m = shaft(place);
    else if (d.kind === 'stain') { m = new THREE.MeshBasicMaterial({ color: d.color, transparent: true, depthWrite: false, blending: THREE.MultiplyBlending, fog: false, toneMapped: false }); m.premultipliedAlpha = true; }   // coloured water: it takes light away from what is behind it
    else {
      m = base(d); const defs = { ...(place.box ? { BOXENV: 1 } : {}) }, U = { ...place.u }, P = { uniforms: {}, femissive: '' };
      if (place.pane) { defs.PANE = 1; Object.assign(U, place.pane); }
      if (d.glowNear) defs.WAXGLOW = 1; if (!lm && place.meta?.dirt?.includes(name)) defs.DIRT = 1;
      if (d.kind === 'glass') { defs.GLASS = 1; m.transparent = true; m.premultipliedAlpha = true; m.depthWrite = false; m.roughness = 0.06; m.color.set('#0a0d10'); m.side = THREE.DoubleSide; m.forceSinglePass = true; }
      if (d.kind === 'decal') { m.transparent = true; m.depthWrite = false; m.polygonOffset = true; m.polygonOffsetFactor = -2; m.polygonOffsetUnits = -2; }
      if (d.ink) P.fcolor = `diffuseColor = vec4( ${d.ink.map((x) => x.toFixed(3))}, smoothstep( 0.05, 0.85, diffuseColor.r ) );`; // card with only the cover in it
      if (d.glow) { P.uniforms.uGlow = place.glowFor(name, d); P.fpars = 'uniform vec3 uGlow;'; P.femissive = d.kind === 'decal' || d.glowTex ? 'totalEmissiveRadiance += uGlow * diffuseColor.a * diffuseColor.rgb;' : 'totalEmissiveRadiance += uGlow;'; }
      if (place.fam === 'out' && !d.kind && !d.glow && top !== 'black') { defs.WET = 1; if (/ground|leaves|dirt|mud|lawn|wild|litter|trail|sand|weeds/.test(top)) defs.SOIL = 1; U.uWet = place.wet; U.uRain = place.rain; U.uRoll = place.roll; }
      if (q.film > 1 && !d.alpha && !d.kind && !d.glow && !d.wind) defs.MIRR = 1; if (d.matte) defs.CARD = 1; if (d.wind) { defs.CARD = 1; P.uniforms.uWind = G.uWind; P.vpars = 'uniform float uWind;'; P.vbegin = `{ vec3 w0 = ( modelMatrix * vec4( transformed, 1.0 ) ).xyz; float k = ${d.wind === 1 ? `( 1.0 - ${d.rows ? `fract( uv.y * ${d.rows}.0 )` : 'uv.y'} ) * ( 1.0 - ${d.rows ? `fract( uv.y * ${d.rows}.0 )` : 'uv.y'} )` : '1.0'} * ${(d.windK ?? 0.1).toFixed(3)} * uWind, a = uTime * 1.7 + w0.x * 0.9 + w0.z * 0.7; k /= length( modelMatrix[ 0 ].xyz ); transformed.x += k * ( 0.7 + sin( a ) + 0.45 * sin( uTime * 5.3 + w0.x * 5.0 + w0.y * 3.0 ) ); transformed.z += k * 0.6 * sin( a * 0.8 + 1.3 + w0.y ); }`; }
      if (d.wind === 1 && d.rows) P.fcolor = `diffuseColor.rgb *= mix( 0.34, 1.0, smoothstep( 0.0, 0.62, 1.0 - fract( vUv0.y * ${d.rows}.0 ) ) );`;   // no light at the foot of a clump
      if (d.wind === 1 && !d.rows) P.fcolor = 'diffuseColor.a *= mix( 1.0, smoothstep( 0.02, 0.80, vUv0.y + 0.10 * sin( vWp.x * 9.0 + vWp.z * 7.0 ) ), smoothstep( 4.0, 15.0, vViewPosition.z ) );'; // far blades melt into one card: keep the thin tips
      if (d.hang) { P.uniforms.uHang = G.uHang; P.vpars = 'uniform vec4 uHang;'; P.vbegin = `{ vec3 w0 = ( modelMatrix * vec4( transformed, 1.0 ) ).xyz; float L = max( ${d.hang.toFixed(3)} - w0.y, 0.0 ), p = uTime * 1.92; vec2 to = uHang.xy - w0.xz; float q = length( to );
        vec2 a = to / max( q, 0.001 ) * uHang.z * smoothstep( 0.1, 1.6, q ) + ( 0.006 + uHang.w ) * vec2( sin( p + w0.x * 3.1 + w0.z * 1.7 ), sin( p * 1.07 + w0.z * 2.9 - w0.x * 1.3 ) ); transformed.xz += a * L; transformed.y += L * ( 1.0 - sqrt( max( 1.0 - dot( a, a ), 0.2 ) ) ); }`; }   // things on threads under the ceiling: they swing, and they can all be pulled towards one point
      if (under) { defs.PEEL = 1; if (how && !lm) defs.VMIX = 1; if (how === '~' && !lm) defs.SOFTMIX = 1; U.uTintB = { value: new THREE.Color(1, 1, 1) }; if (DEF[under]?.tint) U.uTintB.value.setRGB(...DEF[under].tint); const s = TILE[top] ?? 1; U.uPeel = place.peel; U.uPeelS = { value: new THREE.Vector2(s / 2.4, s / (TILE[under] ?? 1)) }; const L = await Promise.all(['a', 'n', 'r'].map((k) => assets.tex(`${DEF[under]?.tex ?? under}_${k}`, { srgb: k === 'a' }).catch(() => black))); U.tB_a = { value: L[0] }; U.tB_n = { value: L[1] }; U.tB_r = { value: L[2] }; U.tPeel = { value: await assets.tex(/^(wp_|damask|wall_|flock|silk)/.test(top) ? 'peel_a' : 'peelb_a', { srgb: false }).catch(() => black) }; } // paper comes off in strips, plaster and grass in patches
      patch(m, mode, U, { defs, patch: P.femissive || P.fcolor || P.vbegin ? P : null }); m.name = key; await dress(m, d.tex ?? top, d);
    }
    m.envMap = place.env ?? blackEnv.texture; place.mats.set(key, m); return m;
  }

  const windowGlow = (place) => new THREE.ShaderMaterial({ // lit window: curtain folds, lamp behind, and (when asked) somebody standing there
    uniforms: { uGc: place.u.uGc, uTime: G.uTime, uFig: place.fig, uSc: place.small }, vertexShader: 'varying vec2 vU; varying vec3 vW; uniform float uSc; void main(){ vU=uv; vW=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.); vW*=uSc; }',
    fragmentShader: `varying vec2 vU; varying vec3 vW; uniform vec3 uGc[6]; uniform float uTime, uFig; float h(float n){return fract(sin(n*91.7)*4373.1);}
      void main(){ float id=floor(vW.x/2.+.5)+floor(vW.y/5.)*17.; float r=h(id); vec2 u=vU; float side=abs(u.x-.5)*2.; float open=mix(.35,.8,h(id+3.));
        float fold=.5+.5*sin(u.x*70.+sin(u.y*5.+id)*1.5+r*9.); float cur=smoothstep(open-.05,open+.05,side+.10*(1.-u.y)); vec3 room=mix(vec3(1.,.62,.28),vec3(1.,.80,.52),exp(-6.*length(u-vec2(.3+.4*r,.62))))*(.55+.75*exp(-3.*length(u-vec2(.3+.4*r,.70))));
        vec3 c=mix(room,vec3(1.,.50,.20)*(.30+.35*fold)*(.5+.6*u.y),cur); c*=.75+.35*h(id+7.);
        vec2 p=vec2((u.x-.5-(r-.5)*.25)*1.1,u.y*2.3); float head=length((p-vec2(0.,1.62))*vec2(1.,.82))-.105, body=max(abs(p.x)-.23*smoothstep(1.55,1.30,p.y)-.02,p.y-1.52); float f=min(head,body); c*=mix(1.,.03,uFig*smoothstep(.02,-.02,f)); gl_FragColor=vec4(c*uGc[1]*.9,1.); }` });
  const shaft = (place) => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { uGc: place.u.uGc, uTime: G.uTime },
    vertexShader: 'varying vec2 vU; varying vec3 vW; void main(){ vU=uv; vW=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.); }',
    fragmentShader: `varying vec2 vU; varying vec3 vW; uniform vec3 uGc[6]; uniform float uTime; float n(vec3 p){ return .5+.5*sin(p.x*7.+sin(p.y*5.+uTime*.21)+sin(p.z*6.-uTime*.17)); } void main(){ float e=smoothstep(0.,.35,vU.x)*smoothstep(1.,.65,vU.x)*smoothstep(1.,.15,vU.y); gl_FragColor=vec4(uGc[1]*e*(.05+.05*n(vW*2.)),1.); }` });

  /** light set for one moving object */
  function lightSet(object, { h = 1.2, wrap = 0 } = {}) {
    const s = { object, h, on: true, u: { uCube: { value: c3(6) }, uKp: { value: v4(3) }, uKc: { value: c3(3) }, uWrap: { value: wrap }, uEnvK: { value: new THREE.Vector3(1, 1, 1) } }, env: null, mats: [], p: new THREE.Vector3() }; sets.add(s); s.dispose = () => sets.delete(s); return s;
  }
  /** material of a moving object. what = texture set name, or {map, normalMap, ormMap, color, roughness, metalness} */
  function actor(what, set, { patch: p = null, side, wrap, alpha, transparent, key = '' } = {}) {
    const d = typeof what === 'string' ? DEF[what] ?? {} : {}, m = base({ ...d, alpha: alpha ?? d.alpha }); if (side) m.side = side; if (transparent) m.transparent = true;
    const U = set ? { ...set.u } : {}; if (wrap != null) U.uWrap = { value: wrap }; let pp = p;
    if (d.glow && !p) pp = { fpars: `const vec3 kGlow = vec3(${d.glow.map((x) => (x * (d.glowK ?? 1)).toFixed(3))});`, femissive: 'totalEmissiveRadiance += kGlow;' };
    if (typeof what === 'object') { if (what.map) m.map = what.map; if (what.normalMap) m.normalMap = what.normalMap; if (what.ormMap) { m.roughnessMap = what.ormMap; m.defines = { ...m.defines, ORM: 1 }; m.metalness = 1; m.roughness = 1; } if (what.color) m.color.set(what.color); if (what.roughness != null) m.roughness = what.roughness; if (what.metalness != null) m.metalness = what.metalness; }
    patch(m, set ? 'dyn' : 'plain', U, { patch: pp, key }); m.name = typeof what === 'string' ? what : 'actor'; m.userData.ready = typeof what === 'string' ? dress(m, d.tex ?? what, d) : Promise.resolve(m); set?.mats.push(m); return m;
  }

  function hash(s) { let h = 7; for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) | 0; return h; }
  const caps = Array.from({ length: NCAP }, () => null);
  /** moving figures throw soft shadows from every candle: capsule i from a to b (world), radius r; core < 1 makes the middle darker */
  const capsule = (i, a, b, r, core = 0.7) => { G.uCapA.value[i].set(a.x, a.y, a.z, r); G.uCapB.value[i].set(b.x, b.y, b.z, core); caps[i] = 1; };
  const noCapsule = (i) => { G.uCapA.value[i].w = 0; };
  return { env, actor, lightSet, patch, capsule, noCapsule, sets, G, web: zero.uWeb.value, NF, NS, DEF, pmrem, blackEnv, ENVSIZE, black, base, dress, update(t) { G.uTime.value = t; } };
}
