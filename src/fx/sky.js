// Storm sky: running clouds, a hidden moon, lightning. One dome. The flash also drives the baked lightning light, the fog and the thunder.
import * as THREE from 'three';
import { rand } from '../core/space.js';
export function createSky(ctx, { places = [], storm = 3, fog = [0.0016, 0.0021, 0.0032], every = [9, 22], from = [-0.55, 0.42], level = 0.5, thunder = true } = {}) {
  const u = { uT: { value: rand() * 50 }, uF: { value: 0 }, uB: { value: new THREE.Vector3(0, 0, 0) }, uFog: { value: new THREE.Vector3(...fog) }, uK: { value: 1 }, uD: { value: new THREE.Vector2(...from).normalize() } };
  const m = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: u, vertexShader: 'varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * mat4( mat3( viewMatrix ) ) * vec4( position, 1. ); gl_Position = p.xyww; }',
    fragmentShader: `varying vec3 vD; uniform float uT, uF, uK; uniform vec3 uB, uFog; uniform vec2 uD; float h2(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); } float n2(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); } float fb(vec2 p){ float a=0.,k=.5; for(int i=0;i<5;i++){ a+=k*n2(p); p=mat2(.8,.6,-.6,.8)*p*2.03+3.1; k*=.5; } return a; }
      void main(){ vec3 d=normalize(vD); float y=max(d.y,0.); vec2 p=d.xz/(y+.16); float a=fb(p*.55+vec2(uT*.018,uT*.007)), b=fb(p*1.5+vec2(uT*.035,-uT*.012)+a*1.4); float c=smoothstep(.25,.85,a*.62+b*.45); vec3 mo=normalize(vec3(.42,.62,-.50)); float mg=pow(max(dot(d,mo),0.),9.);
        vec3 col=mix(vec3(.0008,.0011,.0020),vec3(.0034,.0046,.0074),c*(1.-.35*b))+mg*vec3(.0065,.0092,.0140)*(1.15-c); vec2 az=normalize(d.xz+1e-4); float near=.35+.65*pow(.5+.5*dot(az,uD),2.); float under=smoothstep(.2,.8,b)*.8+.35;
        col+=uF*near*vec3(.17,.21,.30)*under*(.35+.65*exp(-y*2.2));
        if(uB.z>0.){ float ang=atan(az.x*uD.y-az.y*uD.x,dot(az,uD)), h=y; float x=ang-uB.x-(n2(vec2(h*13.,uB.y))-.5)*.16-(n2(vec2(h*47.,uB.y+4.))-.5)*.035; float w=mix(.0016,.0035,h); float l=exp(-abs(x)/w)*step(h,.62)*1.; float x2=ang-uB.x-(n2(vec2(h*17.,uB.y+9.))-.5)*.30-.10*(.38-h); l+=.5*exp(-abs(x2)/(w*.6))*step(h,.38)*step(.12,h); float gl=exp(-abs(x)*22.); col+=uB.z*(l*vec3(3.,3.4,4.2)+gl*vec3(.05,.06,.09)); }
        col=mix(uFog*(1.+uF*7.),col,smoothstep(-.02,.22,d.y)); gl_FragColor=vec4(col*uK,1.); }` });
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 16), m); mesh.name = 'sky'; mesh.frustumCulled = false; mesh.renderOrder = 5; ctx.scene.add(mesh); const f0 = ctx.scene.fog?.color.clone(); let next = every[0] * (0.4 + rand() * 0.5), seq = null, t0 = 0, bolt = 0, ks = 1;
  const K = {
    mesh, u, auto: true, value: 0, level, places,
    /** k = strength, bolt = with the line of the lightning itself. Returns the delay of the thunder */
    flash(k = 1, { line = rand() < 0.5, delay = 0.4 + rand() * 1.8, quiet = false } = {}) { ks = ctx.settings?.get?.('flash') === false ? 0.25 : 1; seq = [[0, 0], [0.03, k], [0.07, 0.3 * k], [0.13, 0.95 * k], [0.21, 0.2 * k], [0.29, 0.6 * k], [0.42, 0.22 * k], [0.9, 0]]; t0 = 0; bolt = line ? k : 0; u.uB.value.set((rand() - 0.5) * 0.9, rand() * 90, 0); if (thunder && !quiet) ctx.audio?.play?.('thunder', { v: 0.5 + 0.5 * k, delay }); ctx.emit?.('lightning', k); return delay; },
    update(dt) { u.uT.value += dt; if (K.auto && (next -= dt) < 0) { next = every[0] + rand() * (every[1] - every[0]); K.flash(0.45 + rand() * 0.55); } let f = 0; if (seq) { t0 += dt; let i = 0; while (i < seq.length - 1 && t0 >= seq[i + 1][0]) i++; if (i >= seq.length - 1) seq = null; else { const [a, x] = seq[i], [b, y] = seq[i + 1]; f = x + (y - x) * (t0 - a) / (b - a); } } f *= ks; K.value = f; u.uF.value = f; u.uB.value.z = bolt * ks * (seq && t0 < 0.34 ? Math.min(1, f * 1.4) : 0); for (const P of K.places) P.setLight(storm, f * K.level); if (ctx.scene.fog) ctx.scene.fog.color.setRGB(fog[0] * (1 + f * 7), fog[1] * (1 + f * 7), fog[2] * (1 + f * 7)); },
    dispose() { ctx.scene.remove(mesh); mesh.geometry.dispose(); m.dispose(); for (const P of K.places) P.setLight(storm, 0); if (f0 && ctx.scene.fog) ctx.scene.fog.color.copy(f0); },
  };
  return K;
}
