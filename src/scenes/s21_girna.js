// He lies on the road. The headlights burn ten steps away. The knees give way, the edges go black. The thing that hunted him bends down and holds a broken umbrella over him.
import * as THREE from 'three';
import { createSky } from '../fx/sky.js';
import { createRain } from '../fx/rain.js';
import { createJhoola } from '../fx/jhoola.js';
import { createLamps } from '../fx/headlamps.js';
import { plant, rideSounds } from './yardkit.js';
import { v3, rad, rand, noise, clamp } from '../core/space.js';
const HOUSE = ['highway', 'grounds', 'facade', 'highway_car'], Y0 = -27.6, X0 = 4.1, REACH = 2.7, G = -1.22;
const V = () => new THREE.Vector3(), sm = (k) => k * k * (3 - 2 * k);
export default {
  id: 's21', title: 'Girna', places: HOUSE, late: () => ['sunroom'], exposure: 17, fog: { d: 0.020, c: 0x04060a }, sounds: ['s21_*', 'jhoola', 'rain_out', 'rain_far', 'thunder', 'wind', 'st_*', 'br_*', 'mu_*', 'heart', 'cloth', 'glass_*', 'drip'],
  async run(ctx, s) {
    const pl = ctx.player, A = ctx.audio, post = ctx.post, O = HOUSE.map((n) => ctx.places.get(n)); for (const P of O) { P.wet.value = 1; P.rain.value = 1; P.setLight(0, 0.4); P.setLight(1, 0.30); P.setLight(2, 0.5); P.setLight(3, 0); }
    const sky = s.fx(createSky(ctx, { places: O, level: 0.55, every: [9, 14], fog: [0.0014, 0.0019, 0.0030] })), rain = s.fx(createRain(ctx, { sky, roofs: [[-11.45, -30.2, -7.55, -28.4, 0.4]], lamps: [] })), lamp = createLamps(ctx, s, { at: v3(-7.32, -29.3, -0.50), power: 1.25, ground: -1.15, pool: 0.45 });
    const car = await plant(ctx, s, { still: false }), MB = rideSounds(ctx, s, car), J = await createJhoola(ctx, s), um = J.brolly(); await J.ready(); um.show(false); car.heads = car.headsTo = car.open = car.openTo = 1; car.show(false); s.sound('wind', { loop: true, v: 0.5 });
    ctx.combat.drop(); pl.torch(false); ctx.world.solid('car', true); s.put([X0, Y0, -1.2, 270]); s.checkpoint('s21');

    // ---- on hands and knees. W is one hand after the other
    const M = { x: 0, step: 0, k: 1, side: 0, h: 0.10, roll: 1.1, dip: 0, dead: 0, breath: 0, max: REACH, live: false }, eye = v3(X0, Y0, G + 0.12), hands = ctx.hands, want = { yaw: rad(270), pitch: 0.05 }; pl.hidden = { eye }; pl.yaw = want.yaw; pl.pitch = 0.05; pl.roll = M.roll; pl.lock('all'); s.keep(() => { pl.hidden = null; pl.roll = 0; pl.limit(null); pl.fovAdd = 0; if (hands) hands.fix = null; post?.set?.({ blur: 0, desat: 0, vignette: 0.5, crack: 0, warp: 0 }); });
    const HA = { r: { a: V(), b: V(), k: 1 }, l: { a: V(), b: V(), k: 1 }, up: 0 }, Q = new THREE.Quaternion(), p = V(), spot = (h, x) => v3(X0 - x - 0.74, Y0 + (h === 'r' ? 0.21 : -0.21), G + 0.045); for (const h of 'rl') { HA[h].a.copy(spot(h, 0)); HA[h].b.copy(HA[h].a); }
    if (hands) { hands.object.visible = true; hands.fix = (cur, cam) => { Q.copy(cam.quaternion).invert(); cur.wr = cur.wl = 0; for (const h of 'rl') { const o = cur[h], H = HA[h], sx = h === 'r' ? 1 : -1; p.lerpVectors(H.a, H.b, sm(H.k)); p.y += 0.10 * Math.sin(H.k * Math.PI) - 0.5 * (1 - HA.up); o.p.copy(p).sub(cam.position).applyQuaternion(Q); o.f.set(-0.93, -0.10, sx * -0.12).normalize().applyQuaternion(Q); o.n.set(-0.05, -1, 0).normalize().applyQuaternion(Q); o.g = 0.12 + 0.35 * Math.sin(H.k * Math.PI) + 0.3 * M.dead; } }; }
    let hb = 0, beat = 0.95, bad = 0.35; const pulse = { k: 0 };
    s.loop((dt, t) => {
      const I = ctx.input; if (M.live && M.k >= 1 && (I?.move?.y ?? 0) > 0.3 && M.x < M.max - 0.01) { M.side ^= 1; const h = M.side ? 'r' : 'l', H = HA[h]; M.k = 0; M.from = M.x; M.to = Math.min(M.max, M.x + 0.27); H.a.copy(H.b); H.b.copy(spot(h, M.to + 0.10)); H.b.z += (rand() - 0.5) * 0.06; H.k = 0; if (rand() < 0.5) A?.play?.('br_gasp', { v: 0.35, rate: 0.9 }); }
      if (M.k < 1) { M.k = Math.min(1, M.k + dt / (0.62 + 0.42 * M.x / REACH)); M.x = M.from + (M.to - M.from) * sm(M.k); for (const h of 'rl') { const q = HA[h].k; if (q < 1) { HA[h].k = M.k; if (M.k >= 0.92 && q < 0.92) { A?.step?.('mud', { at: HA[h].b, soft: true, who: 'muskin' }); } } } }
      M.breath += dt; const cr = M.h + 0.026 * Math.sin(M.breath * 2.1) + 0.030 * Math.sin(M.k * Math.PI) - M.dip; eye.set(X0 - M.x, G + Math.max(0.10, cr), -Y0 + (M.side ? -1 : 1) * 0.025 * Math.sin(M.k * Math.PI)); pl.roll = M.roll + 0.045 * (M.side ? 1 : -1) * Math.sin(M.k * Math.PI) * (M.live ? 1 : 0) + 0.02 * noise(t * 0.7);
      if ((hb -= dt) < 0) { hb = beat; pulse.k = 1; A?.play?.('heart', { v: 0.55 + 0.35 * bad }); } pulse.k *= Math.exp(-dt * 3.2); post?.set?.({ vignette: clamp(0.30 + bad * 0.62 + pulse.k * 0.10 * bad, 0, 0.985), blur: clamp(0.10 + bad * 0.32 - pulse.k * 0.08, 0, 1), desat: 0.25 + 0.45 * bad });
    });

    post?.set?.({ crack: 0.35, blur: 0.8 }); s.fade(1, 0); A?.room?.('out'); A?.bed?.('rain_out', 2.5); A?.hush?.(3.5, 0.35); await s.wait(0.9); s.fade(0.25, 1.2); await s.wait(1.4); s.fade(0.85, 0.25); await s.wait(0.5); s.tween(1.5, (k) => { post?.set?.({ crack: 0.35 * (1 - k) }); }); s.fade(0, 1.3); A?.play?.('br_gasp', { v: 0.9 }); await s.wait(1.6);
    A?.play?.('mu_effort', { v: 0.9 }); A?.play?.('cloth', { v: 0.9 }); s.tween(1.0, (k) => { HA.up = k; }, 'out'); await s.tween(1.7, (k) => { const e = sm(k); M.h = 0.12 + 0.46 * e; M.roll = 1.1 * (1 - e); pl.pitch = 0.05 - 0.21 * e; }); pl.lock('look'); pl.limit({ yaw: 0.75, pitch: 0.55 }); M.live = true; s.goal('Gaadi tak. Dus kadam.');
    // ---- three times the knees say no
    for (const [at, dip, beatTo, badTo] of [[0.8, 0.10, 1.15, 0.5], [1.7, 0.20, 1.45, 0.72], [REACH - 0.05, 0.30, 2.0, 0.92]]) {
      await s.until(() => M.x >= at || s.time > 75, 45); M.live = false; const b0 = bad, t0 = beat; s.tween(1.2, (k) => { bad = b0 + (badTo - b0) * k; beat = t0 + (beatTo - t0) * k; }); A?.play?.(at > 2 ? 'mud_fall' : 'cloth', { v: 0.9 }); A?.play?.('mu_effort', { v: 0.6, rate: 0.92 }); pl.shake(0.25); await s.tween(0.35, (k) => { M.dip = dip * sm(k); }); await s.wait(0.5 + dip * 2); if (at < 2) { await s.tween(0.9, (k) => { M.dip = dip * (1 - 0.75 * sm(k)); }); M.live = true; }
    }
    pl.lock('all'); pl.turnTo(v3(-7.3, -29.0, -0.3), 1.6); await s.wait(1.3); await s.say('s21_01', { gap: 0.7 });
    // ---- down
    const h0 = M.h - M.dip; A?.play?.('mud_fall', { v: 1.2 }); s.tween(0.5, (k) => { HA.up = 1 - k; M.dead = k; }); await s.tween(0.55, (k) => { const e = k * k; M.dip = 0; M.h = h0 + (0.13 - h0) * e; M.roll = 1.25 * e; }); pl.shake(0.35); s.tween(3, (k) => { bad = 0.92 + 0.12 * k; beat = 2.0 + 0.5 * k; }); await s.wait(1.6);
    // ---- it comes. It does not strike
    const me = v3(X0 - M.x, Y0, -1.2), st = car.onStep; car.onStep = (q, hard) => { st?.(q, hard); }; car.place(v3(-9.5, -33.2, -1.2), rad(80)).show(); MB.on(true); car.walkTo(v3(X0 - M.x - 2.5, Y0 - 0.7, -1.2), 2.5); await Promise.race([new Promise((r) => { car.onArrive = r; }), s.wait(6.5)]); car.stop(); MB.on(false); await s.wait(1.0);
    car.look = eye; s.tween(2.2, (k) => { car.hunch = 0.9 * sm(k); }); s.tween(4, (k) => { post?.set?.({ exposure: 17 + 9 * sm(k) }); }); A?.play?.('ca_groan', { at: car.pos, v: 1 }); pl.turnTo(v3(X0 - M.x - 1.9, Y0 - 0.4, 1.6), 1.8); s.tween(1.8, (k) => { M.roll = 1.25 - 0.85 * sm(k); M.h = 0.13 + 0.03 * k; bad = 1.04 - 0.64 * k; }); await s.wait(2.4); sky.flash(0.9, { line: false, delay: 2.2 }); await s.wait(0.5);
    // the umbrella: ribs broken, half the cloth gone. It holds it by the handle and pushes it into the mud
    const top = v3(X0 - M.x - 0.75, Y0 + 0.15, G + 1.55), foot = v3(X0 - M.x - 0.33, Y0 + 0.30, G - 0.02), U = { p: top.clone(), k: 0 }, grip = V(); um.show(); um.set.fix = (u) => { const f = 1 + 5 * sky.value; const c = u.uCube.value; c[0].set(0.004, 0.005, 0.007); c[1].set(0.080, 0.066, 0.046); c[2].set(0.012 * f, 0.016 * f, 0.022 * f); c[3].set(0.034, 0.032, 0.030); c[4].set(0.010, 0.010, 0.011); c[5].set(0.006, 0.007, 0.010); for (const q of u.uKc.value) q.set(0, 0, 0); }; s.loop(() => { const e = sm(U.k); U.p.lerpVectors(top, foot, e); um.root.position.copy(U.p); um.root.rotation.set(0.10 * (1 - e) - 0.10, 0.5 * (1 - e), 0.75 * (1 - e) - 0.16); um.root.updateMatrixWorld(true); }); car.reach('L', (o) => o.copy(um.root.localToWorld(grip.set(0, 0.50, 0))), { rate: 6, curl: 0.9 }); A?.play?.('brolly_open', { at: top, v: 1 }); await s.wait(0.7); A?.play?.('ca_groan', { at: top, v: 0.5, rate: 1.2 }); await s.tween(3.0, (k) => { U.k = k; }); A?.play?.('st_grass', { at: foot, v: 0.8 }); rain.amount = 0.45; s.sound('rain_brolly', { loop: true, v: 0.9, at: v3(X0 - M.x, Y0, G + 0.9) }); A?.bed?.('rain_far', 1.5); await s.wait(0.6); car.reach('L', null, { rate: 2 }); pl.turnTo(v3(X0 - M.x - 0.55, Y0 + 0.12, G + 1.15), 2.6); s.after(1.5, () => sky.flash(0.7, { line: false, delay: 3 }));
    // it stays a moment, all heads on him; then goes back into the dark
    await s.wait(2.4); car.eyes?.(0.25, 3); s.tween(3, (k) => { bad = 0.40 + 0.70 * k; beat = 2.5 + 1.2 * k; }); await s.wait(1.6); lamp.set(0.6); await s.fade(1, 3.6); A?.hush?.(4, 0); await s.wait(2.2); return 's21b';
  },
};
