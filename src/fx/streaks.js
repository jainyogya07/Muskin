// The world as seen from a platform that turns: one unrolled picture of the playground all round (tools/art/panorama.py), drawn out as far as it moves. Slow: trees, lamps, a gate. Fast: lines.
import * as THREE from 'three';
import { damp } from '../core/space.js';

/** S.speed = turns of the platform, radians per second (signed) · S.flash(k) lightning · S.volt 0..1 blue light on everything outside · S.lamp 0..1 = a lamp is passing the side where the camera stands */
export async function createStreaks(ctx, { name = 'pan_maidan', r = 21, at = [0, 0, 0], lamps = [0.086, 0.435, 0.523, 0.62, 0.678, 0.737, 0.918], group = 2, storm = 3, base = 0.6, P = null } = {}) {
  const [map, smear] = await Promise.all([ctx.assets.tex(`${name}_a`, { srgb: true }), ctx.assets.tex(`${name}_smear_a`, { srgb: false })]); for (const t of [map, smear]) { t.wrapT = THREE.ClampToEdgeWrapping; t.needsUpdate = true; }
  const u = { t: { value: map }, s: { value: smear }, uA: { value: 0 }, uB: { value: 0 }, uF: { value: 0 }, uK: { value: 0.30 }, uT: { value: 0 }, uV: { value: 0 }, uR: { value: 0 } }, m = new THREE.ShaderMaterial({ uniforms: u, side: THREE.BackSide, depthWrite: false, fog: false,
    vertexShader: 'varying vec3 vP; void main(){ vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); }',
    fragmentShader: `varying vec3 vP; uniform sampler2D t, s; uniform float uA, uB, uF, uK, uT, uV, uR; float h2(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); } float n2(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1.,0.)),f.x),mix(h2(i+vec2(0.,1.)),h2(i+vec2(1.,1.)),f.x),f.y); }
      void main(){ float y=vP.y/length(vP.xz), a=atan(vP.x,-vP.z)/6.2831853+uA, v=clamp(.5-y/1.4,.004,.996), ab=abs(uB), j=h2(gl_FragCoord.xy+fract(uT)*61.)-.5; vec3 c=texture2D(t,vec2(a,v)).rgb; c+=c*c*c*9.;
        if(ab>.0015){ vec3 q=vec3(0.); float w=0.; for(int i=0;i<8;i++){ float x=(float(i)+.5+j)/8.-.5, k=1.-.55*abs(x)*2.; vec3 e=texture2D(s,vec2(a+x*uB,v)).rgb; q+=e*e*4.*k; w+=k; } c=mix(c,q/w,smoothstep(.0015,.03,ab)); }
        float up=smoothstep(-.02,.10,y), l=dot(c,vec3(.3,.6,.1)), sky=up*smoothstep(.028,.0,l); float cl=n2(vec2(a*mix(26.,5.,smoothstep(0.,.1,ab)),y*7.+uT*.02))*.6+n2(vec2(a*mix(63.,9.,smoothstep(0.,.1,ab)),y*17.))*.4;
        c+=sky*(vec3(.0045,.0060,.0105)*(.4+1.4*cl)+vec3(.030,.016,.006)*exp(-max(y,0.)*7.)); c+=uF*(sky*vec3(.50,.60,.85)*(.25+1.5*cl*cl)+(1.-sky)*(c*7.+vec3(.010,.014,.020))); c+=uV*(1.-up)*vec3(.02,.09,.34)*(.4+cl);
        float ra=smoothstep(.965,1.,h2(vec2(floor((a-uA)*760.+y*60.),floor(y*5.-uT*7.))))*.045; c+=uR*ra*(vec3(.5,.6,.75)*(.25+8.*uF)); gl_FragColor=vec4(c*uK,1.); }` });
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(r, 48, 24), m); mesh.position.set(...at); mesh.frustumCulled = false; mesh.renderOrder = -5; mesh.name = 'streaks'; ctx.scene.add(mesh); let seq = [], t0 = 0, turn = 0;
  const S = { mesh, u, speed: 0, smear: 0.16, volt: 0, lamp: 0, rain: 1, storm, P, get turn() { return turn; }, set turn(v) { turn = v; },
    flash(k = 1) { if (ctx.settings?.get?.('flash') === false) k *= 0.25; seq = [[0, k], [0.05, 0.25 * k], [0.11, 0.9 * k], [0.18, 0.15 * k], [0.26, 0.55 * k], [0.7, 0]]; t0 = 0; return S; },
    update(dt) {
      u.uT.value += dt; turn += S.speed * dt; u.uA.value = ((turn / (Math.PI * 2)) % 1 + 1) % 1; u.uB.value = damp(u.uB.value, S.speed * S.smear / 2, 4, dt); u.uV.value = S.volt; u.uR.value = S.rain; let f = 0;
      if (seq.length) { t0 += dt; let i = 0; while (i < seq.length - 1 && t0 > seq[i + 1][0]) i++; if (i >= seq.length - 1) seq = []; else { const [a, x] = seq[i], [b, y] = seq[i + 1]; f = x + ((y - x) * (t0 - a)) / (b - a); } } u.uF.value = f;
      // a lamp goes by: its light runs over the boards
      const c = ctx.camera.position, me = Math.atan2(c.x - mesh.position.x, -(c.z - mesh.position.z)) / (Math.PI * 2) + u.uA.value; let k = 0; for (const l of lamps) { let d = Math.abs(((l - me) % 1 + 1.5) % 1 - 0.5); k += Math.exp(-((d / 0.028) ** 2)); } S.lamp = damp(S.lamp, k, 20, dt);
      if (S.P) { S.P.setLight(group, base * (0.55 + 1.9 * Math.min(1, S.lamp))); S.P.setLight(storm, f); } },
    dispose() { ctx.scene.remove(mesh); mesh.geometry.dispose(); m.dispose(); } };
  return S;
}
