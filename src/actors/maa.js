// The woman in the white gown. She stands in the lawn in the rain and looks up. Then she is at the window: both palms flat on the glass, her mouth as wide as it goes, and nothing can be heard.
import * as THREE from 'three';
import { createGuest } from './guest.js';
import { POSES } from '../core/rig.js';
import { clamp, damp, noise, smooth } from '../core/space.js';
import { NOISE } from './walker.js';

const TW = { head: { fwd: 0, turn: 0, left: 0 }, chest: { fwd: 0 } }, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), a = V(), S = POSES.mGlass, FLAT = { index: 0.0, mid: 0.0, ring: 0.0, pinky: 0.02, thumb: 0.0, spread: 1 };
Object.assign(POSES, {
  mStand: { ...POSES.pStand, neck: { fwd: 10, left: 3 }, head: { fwd: -16, left: 5 }, arm: { fwd: 2, out: 7 }, fore: { bend: 8, turn: 18 }, hand: { bend: 3 }, grip: 0.22 },
  mScream: { ...S, hips: { fwd: 6 }, spine1: { fwd: 5 }, spine2: { fwd: 6 }, chest: { fwd: 5 }, neck: { fwd: 14 }, head: { fwd: -24 } },
});

/** M.glass(p, yaw): she is at the pane (p: a point of it at the height of her feet; yaw: where she looks through it). M.scream 0..1 (without a sound; the scene decides what is heard). M.pound(): both hands against it. M.free(): away from it.
 *  M.wind(x, z, k): wind in gown and hair. On the pane her breath stays for a while, and her hands stay longer: M.pane */
export async function createWindowWoman(ctx, s) {
  const g = await createGuest(ctx, 'maa'), hd = { L: { p: V(), f: V(), n: V(), k: 0, g: FLAT }, R: { p: V(), f: V(), n: V(), k: 0, g: FLAT } }, W = 1.30, H = 1.0; g.pose = g.from = 'mStand'; g.hand.L = hd.L; g.hand.R = hd.R; g.solid = false; s?.keep?.(() => M.dispose());
  const U = { uT: { value: 0 }, uFog: { value: 0 }, uPr: { value: new THREE.Vector2() }, uL: { value: new THREE.Color(0.10, 0.125, 0.16) }, uHand: { value: new THREE.Vector4(-0.25, 0.02, 0.25, 0.02) } };
  const pane = new THREE.Mesh(new THREE.PlaneGeometry(W, H), new THREE.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1, vertexShader: 'varying vec2 vP; void main(){ vP=position.xy; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec2 vP; uniform float uT, uFog; uniform vec2 uPr; uniform vec3 uL; uniform vec4 uHand; ${NOISE}
    float cap(vec2 p, vec2 a, vec2 b, float r){ vec2 q=p-a, d=b-a; return length(q-d*clamp(dot(q,d)/dot(d,d),0.,1.))-r; }
    float hand(vec2 p, float s){ p.x*=s; float d=length((p-vec2(0.,-.012))*vec2(1.,.86))-.038; d=min(d,cap(p,vec2(-.030,.030),vec2(-.052,.082),.0075)); d=min(d,cap(p,vec2(-.012,.036),vec2(-.019,.104),.0080)); d=min(d,cap(p,vec2(.008,.036),vec2(.012,.106),.0080)); d=min(d,cap(p,vec2(.027,.030),vec2(.041,.090),.0075)); d=min(d,cap(p,vec2(.034,-.018),vec2(.075,.020),.0085)); return d; }
    void main(){ float n=fN(vec3(vP*9.,1.))*.6+fN(vec3(vP*31.,2.))*.4; float r=length((vP-vec2(0.,.055))*vec2(1.,1.18)); float f=uFog*smoothstep(.06+.30*uFog,.02,r+(n-.5)*.11); float dr=smoothstep(.50,.62,fN(vec3(vP.x*60.,vP.y*3.+uT*.03,4.)))*smoothstep(.0,.25,f); f*=1.-.55*dr;
      vec2 q=(vP-uHand.xy)*1.14, w=(vP-uHand.zw)*1.14; float a=hand(q,1.), b=hand(w,-1.), g=.55+.45*fN(vec3(vP*160.,7.)); float pr=uPr.x*smoothstep(.004,-.006,a)+uPr.y*smoothstep(.004,-.006,b); float sm=(uPr.x*smoothstep(.02,-.01,cap(q,vec2(0.,-.02),vec2(.006,-.17),.026))+uPr.y*smoothstep(.02,-.01,cap(w,vec2(0.,-.02),vec2(-.006,-.15),.026)))*.35*smoothstep(.4,.6,fN(vec3(vP.x*70.,vP.y*6.,9.)));
      float k=max(f*.42,(pr*.42+sm)*g); if(k<.004) discard; gl_FragColor=vec4(uL*(.75+.5*n),k); }` })); pane.visible = false; pane.renderOrder = 7; ctx.scene.add(pane);
  let at = null, k = 0, kTo = 0, hit = 0, t = 0; const u = V(), r = V(), sp = [V(), V()];
  const M = {
    g, pane, scream: 0, get on() { return g.on; }, get pos() { return g.pos; }, get yaw() { return g.yaw; }, /** colour of the light on her breath */ light: U.uL.value, big: 0.1, onPound: null,
    show(on = true) { g.show(on); return M; }, place(p, yaw) { g.place(p, yaw); return M; }, wind(x, z, w = 1) { g.wind.set(x, 0, z); g.windy = w; return M; },
    glass(p, yaw, { d = 0.40, high = 1.47, wide = 0.25 } = {}) { at = p.clone(); u.set(Math.sin(yaw), 0, -Math.cos(yaw)); r.set(Math.cos(yaw), 0, Math.sin(yaw)); a.copy(p).addScaledVector(u, -d); g.pos.copy(a); g.yaw = yaw; g.pos.y = p.y; g.goal = null; g.pose = g.from = 'mScream'; g.bt = g.bT; k = kTo = 1; for (const [h, sd] of [[hd.L, -1], [hd.R, 1]]) { h.home = V().copy(p).addScaledVector(r, sd * wide).addScaledVector(u, -0.012); h.home.y = p.y + high + (sd > 0 ? 0.02 : -0.015); h.f.copy(r).multiplyScalar(sd * 0.16); h.f.y = 0.98; h.f.normalize(); h.n.copy(u); h.p.copy(h.home); }
      pane.position.copy(p).addScaledVector(u, -0.004); pane.position.y = p.y + high; pane.rotation.set(0, Math.PI - yaw, 0); U.uHand.value.set(wide, -0.035, -wide, 0.0); pane.visible = true; hit = 0; return M; },
    pound() { hit = 1e-3; return M; }, free() { at = null; kTo = 0; g.to('mStand', 0.4); return M; }, /** nothing of her stays on the glass */ wipe() { U.uFog.value = 0; U.uPr.value.set(0, 0); pane.visible = false; return M; },
    update(dt, target) {
      t += dt; U.uT.value = t; const sc = M.scream; k = damp(k, kTo, 8, dt); let press = 0;
      if (g.on) {
        // she screams with everything she has: it shakes her
        g.jaw = damp(g.jaw, sc, 12, dt); g.lids = sc > 0.5 ? -0.22 : 0; g.extra = null;
        if (hit > 0) { hit += dt / 0.34; if (hit >= 1) hit = 0; } const back = hit > 0 ? (hit < 0.55 ? smooth(0, 0.5, hit) : 1 - smooth(0.55, 0.68, hit)) : 0; if (hit > 0.66 && hit - dt / 0.34 <= 0.66) M.onPound?.(at);
        for (const [i, h] of [hd.L, hd.R].entries()) { h.k = k; if (!at) continue; const q = sc * 0.0035; h.p.copy(h.home).addScaledVector(u, -back * 0.13 - 0.0).add(sp[i].set(q * noise(t * 17 + i * 5), q * noise(t * 19 + i * 9), 0)); }
        press = at && back < 0.05 ? 1 : 0; if (sc > 0.02) { const h = TW.head, c = TW.chest; h.fwd = sc * (-3 + 1.8 * noise(t * 23)); h.turn = 2.8 * sc * noise(t * 21 + 3); h.left = 2.4 * sc * noise(t * 19 + 7); c.fwd = 0.8 * sc * noise(t * 16 + 2); g.tweak = TW; } else g.tweak = null;
        if (at) { g.rig.point('head', 0, 0.045, -0.138, a); const gap = (at.x - a.x) * u.x + (at.z - a.z) * u.z; if (gap > -0.3 && gap < 0.6) g.pos.addScaledVector(u, (gap - 0.022) * Math.min(1, dt * 14)); } // the tip of her nose stays a finger from the glass
        g.update(dt, target);
      }
      if (pane.visible) { U.uFog.value = damp(U.uFog.value, at && g.on ? 0.35 + 0.65 * sc * (0.86 + 0.14 * Math.sin(t * 2.1)) : 0, at && g.on ? 1.6 : 0.16, dt); const v = U.uPr.value; v.x = press ? 1 : Math.max(0, v.x - dt * 0.035); v.y = press ? 1 : Math.max(0, v.y - dt * 0.03); if (!at && U.uFog.value < 0.01 && v.x + v.y <= 0) pane.visible = false; }
    },
    dispose() { ctx.scene.remove(pane); pane.geometry.dispose(); pane.material.dispose(); g.dispose(); },
  };
  void clamp; return M;
}
