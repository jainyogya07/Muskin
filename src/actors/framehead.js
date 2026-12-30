// The Frame-head: 2.7 m of him. Body and coat hang on the rig, 13 faces live in one draw call, he moves like a picture that skips frames.
import * as THREE from 'three';
import { Rig, Gait, Skirt, POSES, EASE } from '../core/rig.js';
import { clamp, damp, lerp, smooth, wrap, yawTo, rand } from '../core/space.js';
import { PARS, EYES } from '../fx/paintglsl.js';
import { hang, hold } from './walker.js';

const NFACE = 13, WINKER = 5, v = new THREE.Vector3(), w = new THREE.Vector3(), q = new THREE.Quaternion();

const K05 = (s) => (0.05 * s).toFixed(5);
/** he comes close: a torch in his face must not turn him white */
export const nearTorch = (a, L0, b) => `{ float cl = dot( reflectedLight.directDiffuse, vec3( 0.33 ) ) / max( dot( diffuseColor.rgb, vec3( 0.33 ) ), 0.02 ); outgoingLight -= reflectedLight.directDiffuse * ( 1.0 - ${a} / ( 1.0 + cl / ${L0} ) ) + reflectedLight.directSpecular * ${b}; }`;
/** own: the model was moved and grown (s times), _own remembers where every point was. jaw, lids, smile and gaze of up to 16 faces in one draw call (attributes from tools/art/framehead.py) */
export const fleshPatch = (uFace, uLook, { own = false, s = 1 } = {}) => ({ uniforms: { uFace, uLook }, vpars: 'attribute vec3 _jaw; attribute vec3 _blk; attribute vec3 _sml; attribute vec2 _fid; uniform vec4 uFace[ 16 ]; uniform vec3 uLook[ 16 ]; varying float vIn;' + (own ? 'attribute vec3 _own;' : ''),
      vbegin: `{ int f = int( _fid.x * 16.0 + 0.5 ); vec4 s = uFace[ f ]; vec3 l = uLook[ f ]; vIn = f < 13 ? clamp( ( - 0.045 - ${own ? '_own.z * 3.0' : 'transformed.z'} ) * 9.0, 0.0, 1.0 ) : 1.0;
        if ( _fid.y < 0.5 ) transformed += ( _jaw * s.x + _blk * s.y + _sml * s.z ) * ${K05(s)};
        else { vec3 c = _jaw * ${K05(s)}, p = c; float a = cos( l.x ), b = sin( l.x ); p = vec3( a * p.x + b * p.z, p.y, a * p.z - b * p.x ); a = cos( l.y ); b = sin( l.y ); p = vec3( p.x, a * p.y - b * p.z, b * p.y + a * p.z ); transformed += p - c; }
        if ( f < 13 ) { transformed.z -= ( s.w * 0.05 + min( l.z, 1.0 ) * 0.10 ) * ${s.toFixed(3)}; transformed.y -= l.z * ${s.toFixed(3)}; } }`,
      fpars: 'varying float vIn;', fcolor: 'diffuseColor.rgb = pow( diffuseColor.rgb, vec3( 1.45 ) ) * 1.35; diffuseColor.rgb *= mix( vec3( 0.06, 0.025, 0.02 ), vec3( 1.0 ), vIn * vIn );' });

export async function createFrameHead(ctx) {
  const { assets, mats, scene, world } = ctx, g = await assets.glb('framehead'), root = new THREE.Group(); root.name = 'framehead'; root.visible = false; const holder = g.scene; root.add(holder); scene.add(root);
  const set = mats.lightSet(root, { h: 1.7, wrap: 0.12 }), jobs = [];
  const uFace = { value: Array.from({ length: 16 }, () => new THREE.Vector4()) }, uLook = { value: Array.from({ length: 16 }, () => new THREE.Vector3()) }, uCoat = { value: new THREE.Vector4() }, uMelt = { value: 0 }, uGold = { value: 0 };
  const paint2 = assets.tex('paint2_a', { srgb: true, repeat: false }).catch(() => null);
  const patches = {
    fh_flesh: fleshPatch(uFace, uLook),
    fh_paint: { uniforms: { uCoat, uEyes: { value: EYES }, tPaint2: { value: null } }, fpars: PARS + 'uniform vec4 uCoat;',
      fcolor: `{ vec2 g = vUv0 * vec2( 4.0, 5.0 ); vec2 id = floor( g ); float c = id.y * 4.0 + id.x; vec3 e = pEyes( g - id, c, uCoat.xy ); vec2 u = pCell( c, e.xy ); vec3 a = texture2D( map, u ).rgb; a = mix( a, texture2D( tPaint2, pCell( c, g - id ) ).rgb, uCoat.z ); diffuseColor.rgb = a * 1.25; }`, frough: 'metalnessFactor = 0.0;' },
  };
  const close = nearTorch; patches.fh_flesh.fout = close('0.62', '0.055', '0.80'); patches.coat = { fout: close('0.50', '0.12', '0.90') }; patches.suit = { fout: close('0.50', '0.12', '0.90') }; patches.linen = { fout: close('0.22', '0.025', '0.92') }; patches.canvas = { fcolor: 'diffuseColor.rgb *= vec3( 0.20, 0.13, 0.10 );', fout: close('0.45', '0.06', '0.92') }; patches.fh_paint.fout = close('0.60', '0.12', '0.85'); patches.cart_gold = patches.trim_gold = { fout: close('0.65', '0.16', '0.55') }; // he comes close: a torch in his face must not turn him white
  const meshes = []; holder.traverse((o) => { if (o.isMesh) meshes.push(o); });
  for (const m of meshes) { const n = m.material.name, old = m.material; m.material = mats.actor(n, set, { patch: patches[n] ?? null, key: n }); jobs.push(m.material.userData.ready); old.dispose(); m.castShadow = n !== 'linen'; m.receiveShadow = true; m.name = n; if (n === 'coat') { m.material.color.setRGB(2.9, 2.55, 2.3); jobs.push(m.material.userData.ready.then(() => { m.material.roughness = 0.72; })); } if (n === 'suit') m.material.color.setRGB(1.1, 1.08, 1.05); if (n === 'fh_flesh') m.material.normalScale.set(1.35, 1.35); }
  await Promise.all(jobs); const p2 = await paint2; for (const m of meshes) if (m.name === 'fh_paint') { m.material.userData.u.tPaint2.value = p2 ?? m.material.map; }
  const rig = new Rig(holder), steps = [], gait = new Gait(rig, { floor: world.floor, width: 0.10, lift: 0.055, onStep: (j, f, sp) => fh.onStep?.(j, f, sp) }), skirt = new Skirt(rig); rig.home(POSES.fhStand);

  // ---- faces: everybody breathes on their own; one always looks at the player, one winks, sometimes one more wakes up
  const F = Array.from({ length: NFACE }, (_, i) => ({ i, ph: rand() * 10, rate: 0.16 + rand() * 0.12, jaw: 0, blink: 0, smile: 0, out: 0, bt: 1 + rand() * 4, bk: 0, x: 0, y: 0, tx: 0, ty: 0, st: rand() * 3, dead: 0 }));
  const faces = { scream: 0, hush: 0, watch: 6, smile: 0, speak: -1, out: 0, blood: 0, calm: 1, wink: 0, still: false, eyes: null };
  function stepFaces(dt, eye) {
    rig.quat('head', q).invert(); rig.world('frame', v); w.copy(eye).sub(v).applyQuaternion(q); const lx = clamp(Math.atan2(-w.x, -w.z), -0.62, 0.62), ly = clamp(Math.atan2(w.y, Math.hypot(w.x, w.z)), -0.42, 0.42); // where the player is, seen from the frame
    for (const f of F) {
      const u = uFace.value[f.i], l = uLook.value[f.i]; f.ph += dt * f.rate * (1 + 2.5 * faces.scream); const br = 0.5 + 0.5 * Math.sin(f.ph * 6.283), all = faces.watch >= NFACE, me = all || f.i === faces.watch;
      f.st -= dt; if (f.st <= 0) { f.st = 0.7 + rand() * 3.2; if (rand() < 0.4) { f.tx = lx; f.ty = ly; } else { f.tx = (rand() - 0.5) * 0.9; f.ty = (rand() - 0.5) * 0.4; } }
      const tx = me ? lx : f.tx, ty = me ? ly : f.ty, kk = 1 - Math.exp(-dt * 26); f.x += (tx - f.x) * kk; f.y += (ty - f.y) * kk; l.set(f.x, f.y, f.fall ?? 0);
      f.bt -= dt; if (f.bt <= 0) { f.bt = 1.6 + rand() * 5; f.bk = 0.16; } f.bk = Math.max(0, f.bk - dt); let bl = f.bk > 0 ? Math.sin((f.bk / 0.16) * Math.PI) : 0; if (me && !all && faces.scream < 0.1) bl *= 0.0; if (f.i === WINKER && faces.wink > 0) { faces.wink -= dt; bl = Math.max(bl, smooth(0, 0.12, faces.wink) * smooth(0.9, 0.7, faces.wink)); }
      const sp = faces.speak === f.i || faces.speak === 99 ? 0.12 + 0.55 * Math.abs(Math.sin(f.ph * 31) * Math.sin(ctx.clock.t * 7.3 + f.i)) : 0; const jaw = lerp(0.03 + 0.10 * br, 1.05 + 0.08 * Math.sin(ctx.clock.t * (17 + f.i) + f.i), faces.scream) * (1 - 0.8 * faces.hush) + sp + (f.i === 6 ? 0.12 : 0);
      f.jaw = damp(f.jaw, jaw * (1 - f.dead), 16, dt); f.smile = damp(f.smile, faces.smile * (1 - faces.scream), 3, dt); f.out = damp(f.out, faces.out * (0.6 + 0.4 * br) + 0.05 * br, 7, dt); u.set(f.jaw, clamp(bl * (1 - 0.9 * faces.scream) - 0.5 * faces.scream + f.dead * 0.9, -0.6, 1), f.smile, f.out);
    }
  }

  // ---- movement: `tempo` runs his own clock. Creeping he stands like a picture and then skips three frames
  const M = { mode: 'smooth', hold: 0, burst: 0, bank: 0 };
  const fh = {
    root, rig, F, gait, skirt, faces, set, meshes, uCoat, pos: new THREE.Vector3(), yaw: 0, speed: 0, goal: null, path: [], turn: 2.4, face: null, look: true, on: false, visible: false, pose: 'fhStand', walkPose: 'fhWalk', eyeH: 2.32,
    clip: null, onStep: null, onArrive: null, radius: 0.42, hidden: 0, k: 1,
    place(p, yaw = fh.yaw) { fh.pos.copy(p); fh.pos.y = world.floor(p.x, p.z, p.y).y; fh.yaw = yaw; gait.place(fh.pos, yaw); skirt.fresh = true; fh.goal = null; fh.path.length = 0; return fh; },
    show(on = true) { fh.on = fh.visible = root.visible = on; set.on = on; if (!on) for (let i = 0; i < 3; i++) mats.noCapsule(i); return fh; },
    walkTo(p, speed = 0.8) { fh.goal = fh._g.copy(p); fh.want = speed; return fh; }, _g: new THREE.Vector3(), want: 0, stop() { fh.goal = null; fh.want = 0; },
    jerky(on, hold = 0.55) { M.mode = on ? 'jerk' : 'smooth'; M.len = hold; },
    /** [[time, pose name, ease], …] played on his own clock; done(true) at the end */
    play(clip, done) { fh.clip = { c: clip, t: 0, done }; return fh; },
    to(pose, sec = 0.35) { fh.from = fh.pose; fh.pose = pose; fh.bt = 0; fh.bT = sec; return fh; }, from: 'fhStand', bt: 1, bT: 1,
    hit(dir, power = 1, where = 'chest') { rig.hit(where, dir, power); },
    eye(out) { return rig.world('frame', out); }, hook(out) { return rig.world('hook', out); }, handL(out) { return rig.point('handL', 0, -0.06, 0, out); },
    capsules() { rig.world('hips', v); rig.world('neck', w); mats.capsule(0, v, w, 0.22, 0.5); rig.world('footL', w); w.y -= 0.02; v.y -= 0.02; mats.capsule(1, w, v, 0.17, 0.5); rig.world('footR', w); mats.capsule(2, w, v, 0.17, 0.5); },
    update(dt, player) {
      if (!fh.on) return; let own = dt * fh.k;
      if (M.mode === 'jerk') { M.bank += dt; if (M.burst > 0) { M.burst--; own = M.step; } else { M.hold -= dt; own = 0; if (M.hold <= 0) { M.step = Math.min(M.bank, 1.1) / 3; M.burst = 3; M.bank = 0; M.hold = (M.len ?? 0.55) * (0.6 + rand() * 0.9); } } }
      const n = Math.max(1, Math.ceil(own / 0.04)); for (let i = 0; i < n; i++) sim(own / n, player); stepFaces(dt, player);
      rig.world('frame', v); w.copy(player).sub(v).normalize(); const e = 1 - Math.exp(-dt * 8); uCoat.value.x += (clamp(w.x * Math.cos(fh.yaw) + w.z * Math.sin(fh.yaw), -1, 1) - uCoat.value.x) * e; uCoat.value.y += (clamp(-w.y * 1.4 - 0.4, -1, 1) - uCoat.value.y) * e; uCoat.value.z = damp(uCoat.value.z, faces.scream > 0.4 ? 1 : 0, 10, dt); if (ctx.q.shadow !== false || !ctx.q.phone) fh.capsules();
    },
    dispose() { scene.remove(root); set.dispose(); for (const m of meshes) { m.geometry.dispose(); m.material.dispose(); } assets.cache.delete('g:framehead'); },
  };
  function sim(dt, player) {
    let sp = 0; if (fh.goal) { v.subVectors(fh.goal, fh.pos); v.y = 0; const d = v.length(); if (d < 0.05 + fh.want * dt) { fh.goal = null; fh.onArrive?.(); } else { const y = yawTo(fh.pos, fh.goal), dy = wrap(y - fh.yaw); fh.yaw = wrap(fh.yaw + clamp(dy, -fh.turn * dt, fh.turn * dt)); sp = fh.want * smooth(1.6, 0.4, Math.abs(dy)); } }
    else if (fh.face) { const dy = wrap(yawTo(fh.pos, fh.face) - fh.yaw); fh.yaw = wrap(fh.yaw + clamp(dy * 6, -fh.turn, fh.turn) * dt); }
    fh.speed = damp(fh.speed, sp, sp > fh.speed ? 5 : 9, dt); if (fh.speed > 0.01) { fh.pos.x += Math.sin(fh.yaw) * fh.speed * dt; fh.pos.z -= Math.cos(fh.yaw) * fh.speed * dt; } if (!fh.hang) { if (fh.solid !== false) world.move(fh.pos, 0, 0, fh.radius, 2.6); fh.pos.y = world.floor(fh.pos.x, fh.pos.z, fh.pos.y).y; }
    // pose first (it is what the frame starts from), then the feet on top
    if (fh.clip) { const c = fh.clip; c.t += dt; if (rig.play(c.c, c.t)) { fh.pose = c.c[c.c.length - 1][1]; fh.clip = null; fh.bt = fh.bT = 1; c.done?.(); } }
    else { fh.bt = Math.min(fh.bt + dt, fh.bT); const k = EASE.inOut(fh.bT ? fh.bt / fh.bT : 1), wk = smooth(0.05, 0.5, fh.speed), base = fh.speed > 2.0 ? 'fhHunt' : fh.walkPose; if (k < 1) rig.blend(fh.from, fh.pose, k); else rig.pose(fh.pose); if (wk > 0 && fh.pose === 'fhStand') rig.pose(base, wk); else if (wk > 0 && fh.pose === 'fhHunt') rig.add(SWAY, wk * Math.sin(ctx.clock.t * 5)); }
    if (fh.hang) hang(rig, fh, dt); else gait.update(dt, fh.pos, fh.yaw); rig.breathe(1, 9, 1.3); if (fh.look && player) rig.look(player, LOOK, fh.lookK ?? 1); else rig.look(null); if (fh.hang) hold(rig, fh); skirt.update(dt); rig.commit();
  }
  const SWAY = { chest: { turn: 5 }, armL: { fwd: 8 }, armR: { fwd: -8 } };
  const LOOK = { head: 0.62, neck: 0.22, chest: 0.12, eyes: 0, max: 82 };
  return fh;
}
