// The hedges. While the music plays it walks; when the music stops it listens. Every lightning moves the hedges, and for as long as the flash lasts small feet show the way.
import * as THREE from 'three';
import { createSky } from '../fx/sky.js';
import { createRain } from '../fx/rain.js';
import { createJhoola } from '../fx/jhoola.js';
import { createMaze, centre, cellOf, IN, OUT } from '../fx/maze.js';
import { plant, rideSounds, seat, ringMud } from './yardkit.js';
import { v3, rad, rand, clamp } from '../core/space.js';
const V = () => new THREE.Vector3();
export default {
  id: 's19', title: 'Jhaadiyan', places: ['maze'], exposure: 17, fog: { d: 0.034, c: 0x04060a }, sounds: ['s19_*', 'jhoola', 'rain_out', 'thunder', 'wind', 'st_*', 'br_*', 'mu_*', 'kids_giggle*', 'heart', 'fh_scream', 'floor_creak'],
  async run(ctx, s) {
    const pl = ctx.player, A = ctx.audio, P = ctx.places.get('maze'), half = s.from === 'half', diff = ctx.settings?.get?.('diff') ?? 'darr', pushed = !!ctx.flags.pushed, touch = ctx.input?.mode === 'touch';
    P.wet.value = 1; P.rain.value = 1; P.setLight(0, 0); P.setLight(1, 0.15); P.setLight(2, 0.55); P.setLight(3, 0); const ai = [20.2, -13.5], ao = [centre(...OUT)[0], -24.4];
    const sky = s.fx(createSky(ctx, { places: [P], level: 0.6, every: [99, 99], fog: [0.0013, 0.0017, 0.0026] })), rain = s.fx(createRain(ctx, { sky, roofs: [[ai[0] - 1.8, ai[1] - 1.2, ai[0] + 1.8, ai[1] + 1.2, 1.2], [ao[0] - 1.2, ao[1] - 1.8, ao[0] + 1.2, ao[1] + 1.8, 1.2]], lamps: [] })); void rain; sky.auto = false;
    ctx.flags.torch = true; pl.torch(true); pl.canRun = true; const tp = pl.torchPower; pl.torchPower = 12; s.keep(() => { pl.torchPower = tp; }); ctx.combat.give('axe'); A?.room?.('out'); A?.bed?.('rain_out', 1.0); s.sound('wind', { loop: true, v: 0.5 });
    const J = await createJhoola(ctx, s), M = await createMaze(ctx, s, { gap: 0.05 }), F = J.prints({ max: 140 }), cyc = J.cycle(), A1 = J.thing(['arch'], { h: 1.2, wrap: 0.3 }), A2 = J.thing(['arch'], { h: 1.2, wrap: 0.3 }), car = await plant(ctx, s, { still: false }), MB = rideSounds(ctx, s, car); await J.ready(); A1.place(v3(ai[0], ai[1], -1.2), 0).show(); A2.place(v3(ao[0], ao[1], -1.2), rad(90)).show(); ctx.maze = M; s.keep(() => { ctx.maze = null; });
    const wall = (b) => { const w = ctx.world.add({ b, z: [-2, 1.4] }); s.keep(() => w.remove()); return w; }; for (const q of [-1.06, 1.06]) { wall([ai[0] - 1.8, ai[1] + q - 0.22, ai[0] + 1.8, ai[1] + q + 0.22]); wall([ao[0] + q - 0.22, ao[1] - 1.8, ao[0] + q + 0.22, ao[1] + 1.8]); } wall([ai[0] - 2.2, ai[1] - 1.3, ai[0] - 1.7, ai[1] + 1.3]);
    const here = () => [pl.pos.x, -pl.pos.z], S = { ph: 'music', t: 0, dur: 8.5, bolt: 2.2, heard: 0, warned: 0, n: 0, first: true, done8: half, busy: false, ang: 0, rad: 6.5, dir: 1, lives: { kahani: 3, darr: 1, 215: 0 }[diff] ?? 1 }; ctx.mazeState = S;
    M.onMove = (ch) => { const [x, y] = here(), L = ch.slice(0, 3); L.forEach((e, i) => A?.play?.('hedge_move', { at: v3(e.x, e.y, 0), v: i ? 0.6 : 1.1, delay: i * 0.12, rate: 0.92 + 0.16 * rand() })); if (L[0] && M.near(L[0], x, y) < 3.4) { pl.shake(0.16); ctx.small?.burst?.('leaf', v3(L[0].x, L[0].y, 0.6), V().set(0, 1, 0), 10, 2); } };

    // ---- lightning: the hedges change places, and the way out can be seen
    const strike = () => { const [x, y] = here(); sky.flash(1.25, { line: true, delay: 0.5 + rand() * 0.6 }); M.change(x, y, { want: S.done8 ? 6 : [13, 11, 9, 7][Math.min(S.n, 3)], gap: 0.05, tries: 14 }); const w = M.way(x, y); S.way = w; if (w) { const lf = (pushed ? 3.2 : 1.5) * (diff === 'kahani' ? 1.6 : 1); F.walk(w, { speed: 60, life: lf, stride: 0.5 }); } S.n++; };
    const lenOf = () => { const c = cellOf(...here()); const r = c && M.route(c); return r ? r.length : 99; };
    // ---- it wades through the hedges. You hear it more than you see it
    const go = V(); s.loop((dt) => {
      if (S.busy || !car.on) return; const dx = car.pos.x - pl.pos.x, dz = car.pos.z - pl.pos.z, d = Math.hypot(dx, dz); S.d = d; if (S.ph === 'music') { S.ang += S.dir * dt * 0.30; S.rad += ((3.9 + 1.6 * (0.5 + 0.5 * Math.sin(ctx.clock.t * 0.23))) - S.rad) * dt * 0.4; go.set(pl.pos.x + Math.cos(S.ang) * S.rad, car.pos.y, pl.pos.z + Math.sin(S.ang) * S.rad); go.x = clamp(go.x, 20.5, 41); go.z = clamp(go.z, 4, 25.5); car.walkTo(go, d > 9 ? 3.4 : 1.7); } if (d < 3.4) { const m = Math.min(3.4 - d, dt * 2.5); car.pos.x += (dx / d) * m; car.pos.z += (dz / d) * m; }
    });
    /** the arm comes down through the leaves */
    const slam = async (kill) => {
      S.busy = true; const c = Math.cos(car.yaw), q = Math.sin(car.yaw), dx = pl.pos.x - car.pos.x, dz = pl.pos.z - car.pos.z, side = c * dx + q * dz > 0 ? 'R' : 'L', from = V(), to = V(), aim = V(); car.stop(); A?.play?.('ca_heads', { at: car.B.torso, v: 1.2 }); A?.play?.('ca_arm', { at: car.B.torso, v: 1.4 }); if (kill) { await s.wait(0.25); car.place(V().set(pl.pos.x - (dx / Math.hypot(dx, dz)) * 2.9, pl.pos.y, pl.pos.z - (dz / Math.hypot(dx, dz)) * 2.9), Math.atan2(dx, -dz)).show(); car.hunch = 0.7; seat(ctx, s, car, side, 'Jab gaana ruke, tab ruk jao.'); return; }
      // a warning: beside him
      const L = Math.hypot(dx, dz) || 1, sg = rand() < 0.5 ? 1 : -1; to.set(pl.pos.x + (-dz / L) * 1.25 * sg - (dx / L) * 0.2, pl.pos.y + 0.15, pl.pos.z + (dx / L) * 1.25 * sg - (dz / L) * 0.2); if (L > 4.6) { car.place(V().set(pl.pos.x - (dx / L) * 4.2, pl.pos.y, pl.pos.z - (dz / L) * 4.2), Math.atan2(dx, -dz)).show(); } from.copy(to).setY(to.y + 3.4); aim.copy(from); car.hunch = 0.6; car.reach(side, (o) => o.copy(aim), { rate: 9, curl: 0 }); await s.wait(0.42); car.reach(side, (o) => o.copy(aim), { rate: 18, curl: 0.4 }); await s.tween(0.2, (k) => { aim.lerpVectors(from, to, k); }, 'in');
      A?.scare?.('ca_slam', { v: 0.8 }); ctx.director?.scared?.(1); pl.shake(0.9); pl.kick(0.10, 0.08 * sg); ringMud(ctx, to, 6, 0.6, 3.6); ctx.small?.burst?.('leaf', to.clone().setY(to.y + 1), V().set(0, 1, 0), 24, 3); A?.play?.('mu_hurt', { v: 0.7 }); await s.wait(1.4); car.reach(side, null, { rate: 2.5 }); s.tween(1.2, (k) => { car.hunch = 0.6 * (1 - k); }); S.heard = 0; S.busy = false; S.t = Math.max(S.t, S.dur - 1.6);
    };

    // ---- JUMPSCARE 8
    const js8 = async () => {
      S.done8 = true; S.busy = true; MB.on(false); S.ph = 'hush'; S.t = 0; car.stop(); pl.lock('all'); const f = V(), r = V(), c0 = cellOf(...here()); ctx.camera.getWorldDirection(f).setY(0).normalize();
      // look along the path (or the longest free way), so that the arm crosses the picture
      const w = M.way(...here()); const rt = c0 && M.route(c0); if (rt && rt[1]) f.set(rt[1][0] - c0[0], 0, rt[1][1] - c0[1]); else { for (const [dx, dy] of [[-1, 0], [1, 0], [0, -1]]) { const n = [c0[0] + dx, c0[1] + dy]; if (n[0] >= 0 && n[0] < 7 && n[1] >= 0 && M.between(c0, n).to === 0) { f.set(dx, 0, dy); break; } } } void w; const p1 = pl.pos.clone(), mid = v3(...centre(...c0), -1.2); mid.y = p1.y; s.tween(0.9, (k) => { pl.pos.lerpVectors(p1, mid, k); }); pl.turnTo(mid.clone().addScaledVector(f, 3).setY(mid.y + 1.55), 0.9); r.set(-f.z, 0, f.x);
      const up = (sg) => { const x = mid.x + r.x * sg * 1.3, y = -(mid.z + r.z * sg * 1.3); for (const e of M.E.values()) if (e.to > 0 && Math.hypot(e.x - x, e.y - y) < 0.5) return true; return false; }, sg = up(1) ? 1 : up(-1) ? -1 : 1; await s.wait(1.0); A?.hush?.(5, 0.8); const bs = mid.clone().addScaledVector(r, sg * 3.55).addScaledVector(f, 1.35), yw = Math.atan2(mid.x + f.x * 0.9 - bs.x, -(mid.z + f.z * 0.9 - bs.z)); car.place(bs, yw).show(); car.hunch = 0.95; car.eyes(0, 0.1); await s.wait(1.9);
      const side = sg > 0 ? 'R' : 'L', a = V(), b = V(), aim = V(); a.copy(mid).addScaledVector(r, sg * 1.35).addScaledVector(f, 0.95).setY(mid.y + 1.75); b.copy(mid).addScaledVector(r, -sg * 0.75).addScaledVector(f, 0.80).setY(mid.y + 1.42); aim.copy(a); let k0 = 0;
      await s.scare('8', async () => { car.reach(side, (o) => o.copy(aim), { rate: 30, curl: -0.15, snap: true }); A?.scare?.('hedge_burst'); sky.flash(1.3, { line: false, quiet: true }); const h = a.clone().addScaledVector(r, -sg * 0.35); for (let i = 0; i < 4; i++) ctx.small?.burst?.('leaf', h.clone().setY(mid.y + 0.7 + i * 0.4), r.clone().multiplyScalar(-sg), 22, 3.4); pl.shake(1); pl.kick(-0.06, 0.12 * sg); await s.tween(0.16, (k) => { k0 = k; aim.lerpVectors(a, b, k); }, 'out'); }); ctx.director?.scared?.(1); A?.play?.('br_gasp', { v: 1 }); void k0;
      // the hand opens. It has brought him something
      const c1 = mid.clone().addScaledVector(f, 1.45).addScaledVector(r, -sg * 0.30), yy = car.yaw + 0.6; await s.wait(0.55); car.reach(side, (o) => o.copy(aim), { rate: 6, curl: -0.6 }); cyc.show(); let vy = 0, y = 1.05, ro = 0, hit = 0; cyc.place(c1.clone().setY(mid.y + y), yy); cyc.root.rotation.order = 'YXZ'; const fall = s.loop((dt) => { vy -= 9.8 * dt; y += vy * dt; ro = Math.min(1.42, ro + dt * 3.2); if (y < 0.02) { y = 0.02; if (Math.abs(vy) > 0.7 && hit < 4) { vy = -vy * 0.30; hit++; } else vy = 0; } cyc.root.position.y = mid.y + y; cyc.root.rotation.z = ro * sg; if (hit > 0 && vy === 0 && ro >= 1.42) return false; }); void fall; s.after(0.40, () => { A?.play?.('cycle_drop', { at: cyc.root, v: 1.2 }); ctx.small?.burst?.('mud', c1, V().set(0, 1, 0), 12, 1.6); }); await s.wait(1.1); car.reach(side, null, { rate: 1.3 }); await s.wait(0.6); s.tween(2, (k) => { car.hunch = 0.95 * (1 - k); }); go.copy(mid).addScaledVector(r, sg * 11).addScaledVector(f, -3); car.walkTo(go, 1.4);
      // seven seconds with nothing in them
      await s.wait(2.2); pl.lock('none'); await s.wait(2.4); await s.say('s19_03', { gap: 0.3 }); s.checkpoint('half'); s.use(cyc.root, 'Seat dekho', { r: 2.2, ang: 40 }).then(async () => { const sv = cyc.root.localToWorld(V().set(0, 0.44, 0.12)), e0 = pl.eye.clone(), E = e0.clone(); pl.lock('all'); pl.hidden = { eye: E }; const off = () => { pl.hidden = null; }; s.keep(off); const e1 = sv.clone().add(V().subVectors(e0, sv).setY(0).normalize().multiplyScalar(0.42)).setY(sv.y + 0.52); pl.turnTo(sv, 0.8); await s.tween(0.9, (k) => { E.lerpVectors(e0, e1, k); }); await s.wait(1.9); await s.tween(0.7, (k) => { E.lerpVectors(e1, e0, k); }); off(); pl.lock('none'); });
      M.gate('out', false); S.ph = 'music'; S.t = 0; S.dur = 9; S.bolt = 2.4; S.ang = Math.atan2(car.pos.z - pl.pos.z, car.pos.x - pl.pos.x); MB.on(true); S.busy = false; ctx.director?.level?.(0.6);
    };

    // ---- in
    if (half) { const c = centre(3, 3); s.put([c[0], c[1], -1.2, 120]); M.gate('in', true, true); M.gate('out', false, true); M.change(...c, { now: true }); } else { s.put([19.1, -13.5, -1.2, 90]); M.gate('in', false, true); M.gate('out', true, true); s.checkpoint('s19'); }
    const [px, py] = here(); car.place(v3(half ? px + 6 : 22.5, half ? py + 3 : -7.6, -1.2), rad(120)).show(); car.heads = car.headsTo = 1; car.open = car.openTo = 1; s.fade(1, 0); s.fade(0, 0.7); MB.on(true); ctx.director?.level?.(0.6); s.goal('Bahar ka raasta. Car.'); await s.wait(0.2);
    if (!half) { await s.until(() => pl.pos.x > 22.95); M.gate('in', true); A?.play?.('hedge_move', { at: v3(22, -13.5, 0), v: 1.3 }); pl.shake(0.2); await s.wait(0.7); }
    let total = Math.max(6, lenOf()); S.t = 0; S.dur = 8.5; S.bolt = 1.6;
    (async () => { await s.until(() => S.n > 0); await s.wait(0.7); ctx.ui?.notice?.(pushed ? 'Bijli mein uske pairon ke nishaan.' : 'Bijli mein dekho.', 4); })();
    s.loop((dt) => {
      if (S.busy || ctx.dying) return; S.t += dt; const L = (S.len = lenOf());
      if (S.ph === 'music') { if (S.bolt > 0 && (S.bolt -= dt) <= 0) { strike(); S.bolt = -1; total = Math.max(total, lenOf()); } if (S.t > S.dur) { S.ph = 'hush'; S.t = 0; S.dur = 4.6 + rand() * 1.6; S.heard = 0; car.stop(); MB.on(false); A?.hush?.(S.dur, 0.5); car.eyes(1, 0.8); if (S.first) { S.first = false; s.after(0.7, () => s.say('s19_01', { wait: false })); s.after(3.0, () => ctx.ui?.notice?.(touch ? 'Ruk jao. Ya jhuk kar chalo.' : 'Ruk jao. Ya jhuk kar chalo.', 3.5, touch ? {} : { key: 'crouch' })); S.dur = 6.4; } } }
      else { if (S.t > (S.n < 2 ? 1.5 : 0.8) && pl.noise > 0.3 && pl.moving > 0.2) { S.heard += dt; if (S.heard > 0.5) { S.heard = -9; S.warned++; slam(S.warned > S.lives); return; } } if (!S.done8 && S.t > 0.5 && ((L <= Math.ceil(total * 0.62) && S.n >= 2) || L <= 2 || S.n >= 4) && cellOf(...here())) { js8(); return; } if (S.t > S.dur) { S.ph = 'music'; S.t = 0; S.dur = 7.5 + rand() * 3; S.bolt = 1.2 + rand() * 1.4; S.dir = rand() < 0.5 ? 1 : -1; S.ang = Math.atan2(car.pos.z - pl.pos.z, car.pos.x - pl.pos.x); MB.on(true); if (S.n === 1) s.say('s19_02', { at: car.B.torso, wait: false }); } }
      if (!S.done8 && L <= 2 && S.ph === 'music' && S.t < S.dur - 0.4) S.t = S.dur; // nobody leaves without his present
    });
    await s.until(() => S.done8 && !S.busy && -pl.pos.z < ao[1] - 0.6 && Math.abs(pl.pos.x - ao[0]) < 1.2); S.busy = true; pl.lock('look'); s.fade(1, 0.35); await s.wait(0.45); void IN; return 's20';
  },
};
