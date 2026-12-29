// Shared dressing of the kitchen: swing doors that give way to the body, frosted portholes, the fridge with its cold breath, six jars whose ink can fade, the note.
import * as THREE from 'three';
import { paper, wornLabel } from '../fx/papers.js';
import { createSteam } from '../fx/steam.js';
import { v3, rad, clamp, damp, noise } from '../core/space.js';

export const KITCHEN_SOUNDS = ['fridge_*', 'jar_*', 'ice_*', 'swing_*', 'ki_*', 'bed_kitchen', 'drip', 'clock_tick', 'floor_creak', 'wood_creak', 'st_*', 'br_*', 'heart', 'cloth', 'paper', 'card_flip', 'door_creak', 'lamp_click'];
export const COLD = 0.15;   // the light inside the fridge
export const at = (x, y, z = 0) => v3(x, y, z);
/** the six places, upper shelf first, from left to right */
export const SLOT = [[-0.575, 6.455, 0.97], [0, 6.455, 0.97], [0.575, 6.455, 0.97], [-0.575, 6.455, 0.44], [0, 6.455, 0.44], [0.575, 6.455, 0.44]];
export const AGE = [['Umar 7', 'pehli cycle'], ['Umar 13', 'school ki tie'], ['Umar 19', 'pehla pyaar'], ['Umar 30', 'beti ka janam'], ['Umar 45', 'chashma'], ['Umar 70', 'lathi']];
const p = new THREE.Vector3(), q = new THREE.Quaternion(), e = new THREE.Vector3();

export async function dressKitchen(ctx, s, { order = [3, 0, 4, 2, 5, 1], worn = 0, open = false, note = true, hum: running = true } = {}) {
  const P = ctx.places.get('kitchen'), n = (k) => P.node(k), A = ctx.audio; ctx.places.show('kitchen'); P.setLight(0, 1); P.setLight(1, 1); P.setLight(2, 0.8); P.setLight(3, open ? COLD : 0); P.setLight(4, 0.35); P.setLight(5, 0);
  A?.room?.('kitchen'); A?.bed?.('bed_kitchen', 2); let tick = 0, k0 = 0, tap = 1.5; const clock = at(-0.2, 0.06, 2.8), sink = at(2.86, 3.3, 0.95);
  s.loop((dt) => { if ((tick -= dt) < 0) { tick = 1; A?.play?.('clock_tick', { at: clock, v: 0.7, rate: k0++ & 1 ? 0.94 : 1 }); } if ((tap -= dt) < 0) { tap = 2.6 + 1.6 * Math.abs(noise(k0)); A?.play?.('drip', { at: sink, v: 0.6 }); } });
  const hum = running ? s.sound('fridge_hum', { at: at(0, 6.4, 0.4), loop: true, v: 1 }) : null;

  // ---- doors that open both ways: the body pushes them, the spring brings them back, twice, three times
  const D = ['door_in_l', 'door_in_r'].map((k) => { const o = n(k); return { o, x: o.position.x, y: -o.position.z, u: o.position.x > -0.2 ? -1 : 1, a: 0, v: 0, side: 0, on: 0, hold: null, w: 0.616 }; });
  s.loop((dt) => {
    const px = ctx.player.pos.x, py = -ctx.player.pos.z;
    for (const d of D) {
      const along = (px - d.x) * d.u, dy = py - d.y, near = along > -0.30 && along < d.w + 0.24 && Math.abs(dy) < 0.86; if (Math.abs(dy) > 0.40 && !near) d.side = 0; if (!d.side && Math.abs(dy) < 1.2) d.side = dy < 0 ? 1 : -1;
      let push = 0; if (near && d.hold == null) { const need = dy * d.side + 0.36; if (need > 0) push = Math.min(rad(98), Math.atan2(need, Math.max(0.16, Math.min(along, d.w)))); if (need > d.w + 0.1) push = 0; }
      if (d.hold != null) { d.v += ((d.hold - d.a) * 9 - d.v * 4.2) * dt; d.a += d.v * dt; }
      else if (push > d.a * d.side) { if (!d.on) { d.on = 1; A?.play?.('swing_push', { at: d.o, v: 0.9 }); } d.v = d.side * Math.min(3, (push - d.a * d.side) / Math.max(dt, 1e-3)) * 0.25; d.a = d.side * damp(d.a * d.side, push, 22, dt); }
      else { const a0 = d.a; d.v += (-26 * d.a - 1.9 * d.v) * dt; d.a += d.v * dt; if (a0 * d.a < 0 && Math.abs(d.v) > 0.35) A?.play?.('swing_pass', { at: d.o, v: Math.min(1, Math.abs(d.v) * 0.4) }); if (Math.abs(d.a) < 0.004 && Math.abs(d.v) < 0.03) { d.a = d.v = 0; d.on = 0; } }
      d.o.rotation.y = d.u * d.a;
    }
  });
  // frosted glass in the portholes: the lamp behind it, and sometimes a head
  const uW = { uIn: { value: new THREE.Vector3() }, uOut: { value: new THREE.Vector3() }, uHead: { value: new THREE.Vector4(9, 0, 0.13, 0) } }; const frosted = new THREE.ShaderMaterial({ uniforms: uW, vertexShader: 'varying vec3 vW; varying vec3 vN; void main(){ vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; vN=normal; gl_Position=projectionMatrix*viewMatrix*w; }',
    fragmentShader: `varying vec3 vW; varying vec3 vN; uniform vec3 uIn,uOut; uniform vec4 uHead; float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); } float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
      void main(){ vec3 toEye=normalize(cameraPosition-vW); float inside=smoothstep(-.02,.06,vW.z-toEye.z*.35); vec2 u=vW.xy; float g=n(u*170.)*.5+n(u*420.)*.5; vec3 c=mix(uIn,uOut,inside); vec2 d=(u+(g-.5)*.035-uHead.xy); float head=smoothstep(uHead.z*1.25,uHead.z*.75,length(d*vec2(1.12,.86))); float sh=smoothstep(.05,-.06,abs(d.x)-.30+.25*smoothstep(-.42,-.14,d.y))*smoothstep(-.10,-.20,d.y); c*=mix(1.,.06,max(head,sh)*uHead.w*inside); c*=.72+.42*g; c+=.02*pow(1.-abs(toEye.z),3.); gl_FragColor=vec4(c,1.); }` });
  for (const d of D) d.o.traverse((o) => { if (o.isMesh && (o.userData.pane || /^mirror/.test(o.material.name))) { if (o.userData.pane) o.material.dispose(); o.userData.pane = true; o.material = frosted; } }); 
  s.loop(() => { const a = P.level[0] * P.flick[0], b = P.level[2] * P.flick[2]; uW.uIn.value.set(0.052 * a, 0.047 * a, 0.040 * a); uW.uOut.value.set(0.0075 * b, 0.0040 * b, 0.0016 * b); });

  // ---- the fridge
  const FL = n('fridge_door_in_l'), FR = n('fridge_door_in_r'), IC = n('ice_door_in'), SOLID = { l: { b: [-1.32, 5.26, -0.90, 6.16], z: [0, 2.1], id: 'fridge_l' }, r: { b: [0.90, 5.26, 1.32, 6.16], z: [0, 2.1], id: 'fridge_r' } }; let sl = null, sr = null; IC.rotation.y = 0;
  const mist = s.fx(createSteam(ctx, at(0, 6.02, 0.92), { n: ctx.q.phone ? 10 : 20, r: 0.62, h: -0.85, wind: [0.02, 0.24] })); mist.sky = { value: 0 }; let cold = 0;
  const F = {
    get open() { return !!sl; }, get l() { return FL; }, get r() { return FR; },
    async swing(on, sec = 1.5) {
      if (on) { A?.play?.('fridge_open', { at: at(0, 6.1, 1.2), v: 1.1 }); await s.wait(0.18); s.tween(0.9, (k) => P.setLight(3, COLD * (k > 0.12 ? (k > 0.2 && k < 0.3 ? 0.15 : 1) : 0)), 'linear'); cold = 1; mist.on(1); s.after(5, () => { cold = 0.30; mist.on(0.45); }); }
      s.door(FL, on ? -108 : 0, sec, { ease: on ? 'out' : 'inOut' }); await s.door(FR, on ? 108 : 0, sec * 1.08, { ease: on ? 'out' : 'inOut' });
      if (on) { sl ??= ctx.world.add(SOLID.l); sr ??= ctx.world.add(SOLID.r); } else { F.free(); mist.on(0); P.setLight(3, 0); A?.play?.('fridge_shut', { at: at(0, 6.1, 1.2) }); }
    },
    free() { for (const o of [sl, sr]) o?.remove(); sl = sr = null; },
    set(on) { FL.rotation.y = on ? rad(-108) : 0; FR.rotation.y = on ? rad(108) : 0; P.setLight(3, on ? COLD : 0); if (on) { sl ??= ctx.world.add(SOLID.l); sr ??= ctx.world.add(SOLID.r); mist.on(0.45); } else F.free(); },
  }; s.keep(() => F.free()); s.loop((dt) => { mist.sky.value = damp(mist.sky.value, 0.5 * cold * P.level[3] / COLD, 2, dt); }); F.set(open);

  // ---- six jars. slot[i] = which jar stands in place i
  const ink = P.ink ??= AGE.map((t, k) => { const c = document.createElement('canvas'); c.width = 512; c.height = 288; const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.flipY = false; tex.anisotropy = 4; const o = { k, c, tex, worn: -1, draw(w) { w = Math.round(w * 24) / 24; if (w === o.worn) return; o.worn = w; wornLabel(t, w, k)(c.getContext('2d'), 512, 288); tex.needsUpdate = true; } }; return o; });
  const J = AGE.map((_, k) => { const o = n('jar' + k), m = P.mats.get('label' + k); if (m) { m.map = ink[k].tex; m.color.set('#ffffff'); m.needsUpdate = true; } o.userData.home ??= { parent: o.parent }; return { k, o, slot: -1 }; });   // everything here stays as it is when the scene ends, so the next one in this room begins with the same picture
  if (!P.zero) { const zero = document.createElement('canvas'); zero.width = 512; zero.height = 170; const zt = P.zero = new THREE.CanvasTexture(zero); zt.colorSpace = THREE.SRGBColorSpace; zt.flipY = false; wornLabel(['Umar 0'], 0, 9)(zero.getContext('2d'), 512, 170); const m = P.mats.get('label6'); if (m) { m.map = zt; m.color.set('#ffffff'); m.needsUpdate = true; } }
  s.keep(() => { for (const j of J) if (j.o.parent !== j.o.userData.home.parent) { j.o.userData.home.parent.add(j.o); put(j, j.k); } });
  const slot = new Array(6).fill(-1); function put(j, i) { const S = SLOT[i]; j.o.userData.home.parent.add(j.o); j.o.position.copy(at(...S)); j.o.quaternion.identity(); j.o.rotation.y = 0.10 * Math.sin(j.k * 5 + i); j.o.scale.setScalar(1); j.slot = i; }
  order.forEach((k, i) => { slot[i] = k; put(J[k], i); }); ink.forEach((i) => i.draw(worn));

  // ---- a jar in both hands. It hangs in the space of the arms, so the fingers and the glass fit together and nothing goes through the shelf
  let held = null, up = 0, want = 0, from = null, tk = 0; const hands = () => ctx.hands;
  s.loop((dt, t) => {
    if (!held) return; const H = hands(), c = H?.cur; up = damp(up, want, 7, dt); tk = Math.min(1, tk + dt / 0.55); const k = tk * tk * (3 - 2 * tk), sh = K.shake * 0.004;
    if (c) p.addVectors(c.r.p, c.l.p).multiplyScalar(0.5); else p.set(0, -0.20, -0.5); p.y -= 0.115; p.x += noise(t * 17) * sh; p.y += noise(t * 15 + 9) * sh; e.set(0.16 + 0.14 * (1 - up), 0.10 * Math.sin(t * 0.7) * up + K.turn, noise(t * 9) * sh * 3); q.setFromEuler(new THREE.Euler(e.x, e.y, e.z));
    if (from) { held.o.position.lerpVectors(from.p, p, k); held.o.quaternion.slerpQuaternions(from.q, q, k); if (k >= 1) from = null; } else { held.o.position.copy(p); held.o.quaternion.copy(q); }
  });
  const K = ctx.jars = {
    P, F, D, J, ink, slot, hum, shake: 0, turn: 0, mist, head: uW.uHead.value, get held() { return held; }, look: null,
    /** both leaves to an angle in degrees and they stay there, or null: they belong to the spring again */
    doors(deg) { for (const d of D) { d.hold = deg == null ? null : rad(deg); } },
    lift(i) { const j = J[slot[i]]; slot[i] = -1; j.slot = -1; held = j; const H = hands(); H?.stand('jar'); want = 1; up = 0; tk = 0; K.turn = 0; const home = H?.sway ?? ctx.camera; home.updateWorldMatrix(true, false); // from the shelf into the space of the arms: the picture does not change in this moment
      const cam = ctx.camera; cam.updateMatrixWorld(true); j.o.updateWorldMatrix(true, false); const w = j.o.getWorldPosition(new THREE.Vector3()), wq = j.o.getWorldQuaternion(new THREE.Quaternion()); cam.worldToLocal(w); const cq = cam.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(wq); home.add(j.o); j.o.position.copy(w); j.o.quaternion.copy(cq); j.o.scale.setScalar(1); from = { p: w.clone(), q: cq.clone() }; A?.play?.('jar_lift', { at: at(...SLOT[i]) }); return j; },
    async set(i, sec = 0.42, given = null) { const j = given ?? held; if (!j) return; if (!given) { held = null; hands()?.stand('idle'); } const aside = given ? 0.16 : 0; const cam = ctx.camera; cam.updateMatrixWorld(true); const c0 = j.o.position.clone(), q0 = j.o.quaternion.clone(); cam.localToWorld(c0); q0.premultiply(cam.getWorldQuaternion(new THREE.Quaternion())); j.o.userData.home.parent.add(j.o); const a = at(...SLOT[i]), qa = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0.10 * Math.sin(j.k * 5 + i), 0)); slot[i] = j.k; j.slot = i;
      await s.tween(sec, (k) => { j.o.position.lerpVectors(c0, a, k); j.o.position.y += 0.05 * Math.sin(Math.PI * k); j.o.position.x -= aside * Math.sin(Math.PI * k); j.o.quaternion.slerpQuaternions(q0, qa, k); }, 'inOut'); A?.play?.('jar_set', { at: a }); put(j, i); return j; },
    /** the one in his hands goes in, the one that stands there comes out */
    async swap(i) { const old = J[slot[i]], into = held; held = null; const w = K.set(i, 0.55, into); const keep = slot[i]; slot[i] = old.k; K.lift(i); slot[i] = keep; into.slot = i; await w; return into; },
    /** hold it up to the eyes, or low while walking */
    raise(on) { want = on ? 1 : 0; if (held) hands()?.stand(on ? 'jarUp' : 'jar'); },
  };
  if (note) { const t = K.look = paper(ctx, 0.15, 0.105, wornLabel(['Jo tumhara tha,', 'wo yahan rakha hai.'], 0, 4, true), { seed: 5, curl: 0.006 }); t.mesh.position.copy(at(0.30, 6.066, 1.60)); t.mesh.rotation.set(Math.PI / 2, 0, 0.05); s.keep(t); if (open) { FR.rotation.y = 0; FR.updateWorldMatrix(true, true); FR.attach(t.mesh); FR.rotation.y = rad(108); } }
  s.keep(() => { ctx.jars = null; }); return K;
}
