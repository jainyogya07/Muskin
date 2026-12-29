// First person body: walking, running, crouching, head movement, looking limits, torch in the left hand, camera shake.
import * as THREE from 'three';
import { clamp, damp, wrap, noise, rad } from './space.js';

const EYE = 1.65, LOW = 1.0, WALK = 1.7, RUN = 3.6, SNEAK = 0.9, STRIDE = 0.72;

export function createPlayer(ctx) {
  const { camera, scene, q } = ctx, p = {
    pos: new THREE.Vector3(), eye: new THREE.Vector3(0, EYE, 0), vel: new THREE.Vector3(), fwd: new THREE.Vector3(0, 0, -1), yaw: 0, pitch: 0, roll: 0, state: 'still', noise: 0, hidden: null, sink: 0, height: EYE, radius: 0.3, slow: 1, free: false, fov: 60, fovAdd: 0, moving: 0, crouched: false, canRun: true,
  };
  camera.rotation.order = 'YXZ'; let still = 0, locked = 'none', lim = null, lim0 = 0, turn = null, dist = 0, foot = 0, trauma = 0, bobK = 0, t = 0, kp = 0, ky = 0, vkp = 0, vky = 0, crouchT = false, yS = 0, lean = 0, wind = 0; const pushV = new THREE.Vector3(), a = new THREE.Vector3(), off = new THREE.Vector3(), tgt = new THREE.Vector3();
  // ---- torch: phone light, lags a little behind the head
  const torch = new THREE.SpotLight(0xdfeaff, 0, 18, rad(46), 0.9, 1.75); torch.visible = false; torch.position.set(0, 1.4, 0); scene.add(torch, torch.target);
  if (q.shadow) { torch.castShadow = true; torch.shadow.mapSize.set(1024, 1024); torch.shadow.camera.near = 0.12; torch.shadow.camera.far = 14; torch.shadow.bias = -0.0006; torch.shadow.normalBias = 0.012; torch.shadow.radius = 3; torch.shadow.autoUpdate = false; } torch.map = cookie();
  p.light = torch; let near = 1, torchOn = false, tYaw = 0, tPitch = 0, torchK = 0; p.torchPower = 34;
  function cookie() { const n = 256, c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d'), im = g.createImageData(n, n); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const u = (x + 0.5) / n * 2 - 1, v = (y + 0.5) / n * 2 - 1, r = Math.hypot(u, v), an = Math.atan2(v, u); let k = Math.exp(-r * r * 22) * 0.50 + 0.36 * Math.exp(-r * r * 4.2) + 0.14 * Math.exp(-r * r * 1.6) + 0.035 * Math.exp(-((r - 0.50) ** 2) * 190) - 0.02 * Math.exp(-((r - 0.38) ** 2) * 260); k *= 1 + 0.035 * Math.sin(an * 3 + 1) + 0.025 * Math.sin(an * 7 + r * 9); { const e = clamp((1 - r) / 0.62); k *= e * e * (3 - 2 * e) * e; } const o = (y * n + x) * 4, w = 255 * clamp(k); im.data[o] = w; im.data[o + 1] = w * 0.99; im.data[o + 2] = Math.min(255, w * (0.97 + 0.08 * r)); im.data[o + 3] = 255; } g.putImageData(im, 0, 0); const x = new THREE.CanvasTexture(c); return x; }

  Object.defineProperties(p, Object.getOwnPropertyDescriptors({
    get locked() { return locked; }, get torchOn() { return torchOn; },
    lock(m = 'none') { locked = m; if (m !== 'none') p.vel.set(0, 0, 0); },
    torch(on) { if (on === torchOn) return; torchOn = on; if (on) { tYaw = p.yaw; tPitch = p.pitch; torch.visible = true; } ctx.emit?.('torch', on); },
    teleport(v, yawDeg) { p.pos.set(v.x, v.y, v.z); p.vel.set(0, 0, 0); yS = v.y; if (yawDeg != null) { p.yaw = rad(yawDeg); p.pitch = 0; } turn = null; lim = null; place(0); },
    turnTo(v, sec = 0.6) { a.subVectors(v, p.eye); const y = Math.atan2(a.x, -a.z), x = Math.atan2(a.y, Math.hypot(a.x, a.z)); return new Promise((done) => { turn = { y0: p.yaw, x0: p.pitch, dy: wrap(y - p.yaw), dx: x - p.pitch, t: 0, sec: Math.max(sec, 0.01), done }; }); },
    shake(amp = 0.5) { trauma = Math.min(1, Math.max(trauma, amp) + amp * 0.25); },
    kick(x = 0, y = 0) { vkp += x * 14; vky += y * 14; },
    push(v) { pushV.add(v); },
    limit(l) { lim = l; lim0 = p.yaw; },
    crouch(on) { crouchT = on; p.crouched = on; },
    get trauma() { return trauma; },
    update(dt) {
      t += dt; const I = ctx.input, look = locked !== 'all' && !turn, walk = locked === 'none' && !p.hidden; still = walk || I?.mode !== 'touch' ? 0 : still + dt; I?.walks?.(still < 0.7);
      if (I && look) { p.yaw += I.look.x; p.pitch = clamp(p.pitch + I.look.y, -1.45, 1.45); if (lim) { p.yaw = lim0 + clamp(wrap(p.yaw - lim0), -(lim.yaw ?? 3.2), lim.yaw ?? 3.2); p.pitch = clamp(p.pitch, -(lim.pitch ?? 1.45), lim.pitch ?? 1.45); } }
      if (turn) { turn.t += dt; const k = clamp(turn.t / turn.sec), e = k * k * (3 - 2 * k); p.yaw = turn.y0 + turn.dy * e; p.pitch = turn.x0 + turn.dx * e; if (k >= 1) { const d = turn.done; turn = null; d(); } }
      if (I?.hit?.('torch') && locked === 'none' && ctx.flags?.torch !== false) p.torch(!torchOn);
      if (walk && I) crouchT = !!I.down('crouch'); p.crouched = crouchT;
      let mx = walk && I ? I.move.x : 0, my = walk && I ? I.move.y : 0; const m = Math.hypot(mx, my); if (m > 1) { mx /= m; my /= m; }
      const run = walk && I?.down('run') && my > 0.3 && !crouchT && p.canRun, top = (crouchT ? SNEAK : run ? RUN : WALK) * p.slow * (my < -0.2 ? 0.75 : 1), s = Math.sin(p.yaw), c = Math.cos(p.yaw);
      const wx = (mx * c + my * s) * top, wz = (mx * s - my * c) * top, rate = m > 0.05 ? 9 : 13; p.vel.x = damp(p.vel.x, wx, rate, dt); p.vel.z = damp(p.vel.z, wz, rate, dt);
      let dx = p.vel.x * dt + pushV.x, dz = p.vel.z * dt + pushV.z; pushV.set(0, 0, 0); const ox = p.pos.x, oz = p.pos.z;
      if (!p.hidden && locked !== 'all' && Math.abs(dx) + Math.abs(dz) > 1e-7) { if (ctx.world && !p.free) ctx.world.move(p.pos, dx, dz, p.radius, crouchT ? 1.1 : 1.75); else { p.pos.x += dx; p.pos.z += dz; } }
      const sp = Math.hypot(p.pos.x - ox, p.pos.z - oz) / Math.max(dt, 1e-4); p.moving = damp(p.moving, sp, 12, dt); const f = ctx.world?.floor(p.pos.x, p.pos.z, p.pos.y); if (f?.ok && locked !== 'all' && !p.hidden) p.pos.y = f.y; yS = damp(yS, p.pos.y, 14, dt);
      p.state = sp < 0.15 ? 'still' : crouchT ? 'crouch' : run ? 'run' : 'walk'; p.noise = damp(p.noise, p.state === 'still' ? 0 : p.state === 'crouch' ? 0.12 : p.state === 'run' ? 1 : 0.45, 6, dt);
      dist += sp * dt; const stride = STRIDE * (run ? 1.45 : crouchT ? 0.8 : 1); if (sp > 0.25 && dist - foot > stride) { foot = dist; ctx.audio?.step?.(f?.ok ? f.m : 'marble', { at: p.pos, run, who: 'muskin', soft: crouchT }); ctx.emit?.('step', p); }
      p.height = damp(p.height, crouchT ? LOW : EYE, 7, dt); place(dt);
    },
  }));
  function place(dt) {
    const S = ctx.settings, bob = S?.get?.('bob') !== false, sh = S?.get?.('shake') ?? 1; bobK = damp(bobK, clamp(p.moving / WALK, 0, 1.7), 8, dt); const ph = dist / STRIDE * Math.PI, k = bob ? bobK : 0; // two steps = one full side sway
    const by = -Math.abs(Math.sin(ph)) * 0.021 * k + 0.0105 * k, bx = Math.cos(ph) * 0.012 * k, br = Math.sin(t * 1.55) * 0.0028 * (1 + wind * 2);
    trauma = Math.max(0, trauma - dt * 1.5); const q2 = trauma * trauma * sh; vkp += (-kp * 160 - vkp * 18) * dt; vky += (-ky * 160 - vky * 18) * dt; kp += vkp * dt; ky += vky * dt;
    p.eye.set(p.pos.x, yS + p.height - (p.sink || 0), p.pos.z); if (p.hidden?.eye) p.eye.copy(p.hidden.eye);
    camera.position.set(p.eye.x + Math.cos(p.yaw) * bx, p.eye.y + by + br, p.eye.z + Math.sin(p.yaw) * bx); camera.rotation.set(p.pitch + kp + noise(t * 17) * q2 * 0.05 + Math.sin(ph * 2) * 0.0016 * k, -(p.yaw + ky + noise(t * 15 + 50) * q2 * 0.05), p.roll - Math.cos(ph) * 0.0032 * k + noise(t * 19 + 90) * q2 * 0.045);
    p.fwd.set(Math.sin(p.yaw) * Math.cos(p.pitch), Math.sin(p.pitch), -Math.cos(p.yaw) * Math.cos(p.pitch)); const want = p.fov + p.fovAdd + (p.state === 'run' ? 3.5 : 0); if (Math.abs(camera.fov - want) > 0.02) { camera.fov = damp(camera.fov, want, 5, dt); camera.updateProjectionMatrix(); }
    if (p.beam) { const b = p.beam; torch.position.copy(b.pos); torch.target.position.copy(b.to); torch.target.updateMatrixWorld(); torch.visible = b.power > 0; torch.intensity = b.power; if (torch.castShadow) torch.shadow.needsUpdate = true; }
    else if (torch.visible) {
      torchK = damp(torchK, torchOn ? 1 : 0, 26, dt); if (!torchOn && torchK < 0.02) { torch.visible = false; torch.intensity = 0; torchK = 0; } tYaw += wrap(p.yaw - tYaw) * (1 - Math.exp(-dt * 11)); tPitch = damp(tPitch, p.pitch, 11, dt);
      const jx = noise(t * 1.3 + 9) * 0.012 + bx * 0.9, jy = noise(t * 1.1 + 31) * 0.010 + by * 0.8, cy = Math.cos(p.yaw), sy = Math.sin(p.yaw); off.set(-0.17 * cy + 0.10 * sy, -0.20 + by, -0.17 * sy - 0.10 * cy); torch.position.copy(p.eye).add(off); const y = tYaw + jx + 0.045, x = tPitch + jy + 0.035; tgt.set(Math.sin(y) * Math.cos(x), Math.sin(x), -Math.cos(y) * Math.cos(x)); torch.target.position.copy(torch.position).addScaledVector(tgt, 4); torch.target.updateMatrixWorld(); near = damp(near, Math.min(close(), wall()), 7, dt); torch.intensity = p.torchPower * near * torchK * (0.98 + 0.02 * noise(t * 9)); if (torch.castShadow) torch.shadow.needsUpdate = true;
    }
  }
  /** eyes adapt: with a figure close in the beam the lamp counts for less, or the figure would turn white */
  function close() { let k = 1; for (const o of [ctx.actorsFH, ctx.guest, ctx.actorsFU, ctx.actorsOW, ctx.actorsCA, ...(ctx.close ?? [])]) { if (!o?.on || o.unseen) continue; const h = o.hang?.p ?? o.pos, dx = h.x - p.eye.x, dz = h.z - p.eye.z, d = Math.max(0.01, Math.hypot(dx, dz) - (o.big ?? 0)); if (d > 4.5) continue; const c = (dx * Math.sin(p.yaw) - dz * Math.cos(p.yaw)) / Math.max(Math.hypot(dx, dz), 0.01); if (c < 0.45 && d > 0.6) continue; k = Math.min(k, Math.max(0.14, Math.pow(Math.max(0, d - 0.35) / 3.6, 1.15))); } return k; }
  /** the same for a pale wall or a tree right in front of the lamp: every sixth picture a short feeler */
  const WD = [0.45, 0.75, 1.1, 1.5, 2.0], probe = new THREE.Vector3(); let wk = 1, wn = 0;
  function wall() { if (ctx.world?.blocked && (wn = (wn + 1) % 6) === 0) { let d = 9; for (const x of WD) if (ctx.world.blocked(p.eye, probe.copy(p.eye).addScaledVector(p.fwd, x))) { d = x; break; } wk = d > 2 ? 1 : Math.max(0.2, Math.pow(d / 2.3, 0.95)); } return wk; }
  p.apply = place; return p;
}
