// What the garden scenes share: the merry-go-round, still a toy. It never moves while you look at it.
import * as THREE from 'three';
import { createCarousel } from '../actors/carousel.js';
import { v3, rad } from '../core/space.js';

export const RIDE = [-12.6, -21.7, -1.2, 62]; // where it stands in the grass behind the swings, and which way it looks

/** the merry-go-round as it is on the first night. The heads of the horses are turned to you each time you look again */
export async function plant(ctx, s, { wet = 1, still = true } = {}) {
  const car = await createCarousel(ctx, { still }), wall = still ? ctx.world.add({ c: [RIDE[0], RIDE[1], 1.78], z: [-2.2, 3] }) : null; car.wall = wall; s.keep(() => { wall?.remove(); ctx.actorsCA = null; car.free(); }); ctx.actorsCA = car;
  car.place(v3(RIDE[0], RIDE[1], RIDE[2]), rad(RIDE[3])).show(); car.wet = wet; car.gust = 1.1; const eye = new THREE.Vector3(), d = new THREE.Vector3(), f = new THREE.Vector3(); car.toy = still; car.look = eye;
  s.loop((dt) => { const cam = ctx.camera; if (car.toy) { cam.getWorldDirection(f); d.copy(car.pos).setY(car.pos.y + 1.4).sub(cam.position); const l = d.length(), seen = d.dot(f) / l > Math.cos(rad(cam.fov * 0.5 * Math.max(1, cam.aspect * 0.8) + 14)); if (!seen) { eye.copy(cam.position); car.heads = car.headsTo = l < 26 ? 1 : 0; } if (l > 42) return; } else if (car.look === eye) eye.copy(cam.position); car.update(dt, cam.position); });
  return car;
}

const T1 = new THREE.Vector3(), T2 = new THREE.Vector3(), T3 = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0);
const ringMud = (ctx, p, n = 5, r = 1.5, pow = 3) => { for (let i = 0; i < n; i++) { const a = Math.random() * 6.283; T1.set(p.x + Math.cos(a) * r, p.y + 0.1, p.z + Math.sin(a) * r); ctx.small?.burst?.(i % 2 ? 'mud' : 'leaf', T1, T2.set(Math.cos(a) * 0.5, 1, Math.sin(a) * 0.5), 6, pow); } ctx.small?.dust?.(p, { n: 8, c: [0.10, 0.09, 0.075], s: 0.8, spread: r * 1.6, v: 0.7, life: 2.4 }); };

/** its steps: weight, mud, the ground under your feet */
export function rideSounds(ctx, s, car) {
  const A = ctx.audio, pl = ctx.player; car.onStep = (p, hard) => { const d = Math.hypot(p.x - pl.pos.x, p.z - pl.pos.z); A?.play?.('ca_step', { at: p.clone(), v: 0.8 + 0.5 * hard }); pl.shake(0.30 * Math.min(1, 5 / Math.max(d, 2.2)) * hard); ctx.small?.burst?.('mud', T1.copy(p).setY(p.y + 0.08), UP, d < 16 ? 7 : 0, 1.8); };
  const M = { h: null, groan: 5 }; /* on(): the music box in its chest. Silence = it listens */
  M.on = (v, sec = 0.12) => { if (v === !!M.h) return; if (v) { M.h = s.sound('mbox', { at: car.B.torso, loop: true, v: 1.0 }); } else { M.h?.stop?.(sec); M.h = null; A?.play?.('mbox_stop', { at: car.B.torso, v: 0.8 }); } };
  s.loop((dt) => { if (!car.on) return; const d = Math.hypot(car.pos.x - pl.pos.x, car.pos.z - pl.pos.z); /* nearer = faster */ M.h?.rate?.((0.90 + 0.34 * Math.max(0, 1 - d / 16)) * (1 + 0.02 * Math.sin(ctx.clock.t * 0.9) + 0.012 * Math.sin(ctx.clock.t * 5.1)), 0.3); if (car.stand > 0.9 && (M.groan -= dt) < 0) { M.groan = 4 + Math.random() * 5; A?.play?.('ca_groan', { at: car.B.torso, v: 0.9 }); } }); return M;
}

/** it tears itself out of the ground. The music goes on all the time. About 6 s */
export async function rise(ctx, s, car, { sky, M } = {}) {
  const A = ctx.audio, pl = ctx.player, p = car.pos.clone(); car.toy = false; car.wall?.remove(); car.wall = null; car.heads = car.headsTo = 0; car.open = car.openTo = 0; car.look = null; const shake = s.loop(() => { pl.shake(0.05 * car.tremble); }); s.tween(0.8, (k) => { car.tremble = k; }); s.sound('ca_rise', { at: car.root, v: 1 }); await s.wait(0.55); ringMud(ctx, p, 6, 1.7, 3); sky?.flash?.(0.9, { line: true, delay: 1.6 }); car.spinTo = 1.3;
  s.tween(1.1, (k) => { car.tilt = 0.10 * k; }, 'out').then(() => s.tween(1.4, (k) => { car.tilt = 0.10 - 0.16 * k; })).then(() => s.tween(1.1, (k) => { car.tilt = -0.06 * (1 - k); }));
  await s.tween(1.3, (k) => { car.stand = 0.34 * k; }); ringMud(ctx, p, 8, 1.4, 4); pl.shake(0.35); await s.wait(0.25); await s.tween(1.1, (k) => { car.stand = 0.34 + 0.28 * k; }); ringMud(ctx, p, 6, 1.2, 4); pl.shake(0.4); car.awayTo = 0; car.spinTo = 0.35; sky?.flash?.(1.0, { line: false, delay: 1.2 }); await s.tween(1.25, (k) => { car.stand = 0.62 + 0.38 * k; }, 'out'); car.stand = 1; s.tween(0.6, (k) => { car.tremble = 1 - k; }); shake();
  await s.wait(0.35); A?.play?.('ca_heads', { at: car.B.torso, v: 1.3 }); car.heads = 0.25; car.headsTo = 1; await s.wait(0.55); car.eyes(1, 0.9); sky?.flash?.(1.1, { line: true, delay: 0.9 }); void M;
}

/** the hand closes. He is lifted to the wheel of eyes; one seat is free and it has his name */
export async function seat(ctx, s, car, side = 'R', text = 'Ek seat khaali thi. Us pe naam likha tha: Muskin.') {
  const A = ctx.audio, pl = ctx.player; if (ctx.dying) return; ctx.dying = true; s.keep(() => { ctx.dying = false; pl.hidden = null; }); s.unuse(); pl.lock('all'); ctx.hands?.stand('caught'); const e0 = pl.eye.clone(), E = e0.clone(), face = new THREE.Vector3(), P = new THREE.Vector3(); car.stop(); car.eyes(1, 0.3); car.headsTo = 1; const up = (out) => out.copy(E).setY(E.y - 0.95); car.reach(side, up, { rate: 14, curl: 1.0, snap: false }); pl.hidden = { eye: E }; A?.scare?.('fh_scream', { v: 0.55 }); A?.play?.('ca_groan', { at: car.B.torso, v: 1.5 }); pl.shake(0.7); ctx.post?.to?.({ hurt: 0.5 }, 0.2);
  await s.tween(1.25, (k) => { car.at('tyre', face, 0, 0, -0.1); T3.subVectors(e0, face).setY(0).normalize(); P.copy(face).addScaledVector(T3, 1.55); P.y -= 0.12; E.lerpVectors(e0, P, k); pl.turnTo(face, 0.05); }); s.loop(() => { car.at('tyre', face, 0, 0, -0.1); T3.subVectors(e0, face).setY(0).normalize(); E.copy(face).addScaledVector(T3, 1.55); E.y -= 0.12; }); car.ripple(); await s.wait(1.5); A?.play?.('mbox_stop', { v: 1 }); s.fade(1, 0.25); await s.wait(0.5); ctx.emit('death', text);
}

/** the hunt over open ground: it walks at you, lifts a hand, and the hand comes down where you were */
export function hunt(ctx, s, car, { pace = [2.5, 3.7], avoid = [], lives = null, text } = {}) {
  const A = ctx.audio, pl = ctx.player, diff = ctx.settings?.get?.('diff') ?? 'darr', H = { on: true, lives: lives ?? { kahani: 3, darr: 1, 215: 0 }[diff] ?? 1, st: 'walk', t: 0, cool: 1.4, side: 'R', aim: new THREE.Vector3(), hits: 0, d: 99, k: { kahani: 0.86, darr: 1, 215: 1.08 }[diff] ?? 1 }, go = new THREE.Vector3(), lift = new THREE.Vector3();
  s.loop((dt) => {
    if (!H.on || ctx.dying) return; const dx = pl.pos.x - car.pos.x, dz = pl.pos.z - car.pos.z, d = (H.d = Math.hypot(dx, dz)); H.t += dt; H.cool -= dt;
    if (H.st === 'walk') { const k = Math.min(1, Math.max(0, (d - 5) / 11)); go.copy(pl.pos); car.walkTo(go, (pace[0] + (pace[1] - pace[0]) * k) * H.k); car.hunch += (Math.max(0, 1 - d / 7) * 0.55 - car.hunch) * Math.min(1, dt * 2); if (d < 4.7 && H.cool < 0) { H.st = 'up'; H.t = 0; const c = Math.cos(car.yaw), q = Math.sin(car.yaw); H.side = c * dx + q * dz > 0 ? 'R' : 'L'; A?.play?.('ca_arm', { at: car.B.torso, v: 1.3 }); car.walkTo(go, 0.5); lift.set(0, 0, 0); car.reach(H.side, (o) => o.copy(H.aim), { rate: 5, curl: -0.1 }); } }
    if (H.st === 'up') { H.aim.set(pl.pos.x - dx * 0.25, pl.pos.y + 3.1, pl.pos.z - dz * 0.25); if (H.t > 0.80 / H.k) { H.st = 'down'; H.t = 0; lift.copy(H.aim); go.copy(pl.pos).addScaledVector(pl.vel ?? T1.set(0, 0, 0), 0.10); go.y = pl.pos.y + 0.12; car.stop(); car.reach(H.side, (o) => o.copy(H.aim), { rate: 16, curl: 0.35 }); } }
    if (H.st === 'down') { const k = Math.min(1, H.t / 0.24); H.aim.lerpVectors(lift, go, k * k); if (k >= 1) { H.st = 'rest'; H.t = 0; A?.play?.('ca_slam', { at: go.clone(), v: 1 }); ringMud(ctx, go, 5, 0.6, 3.4); const m = Math.hypot(pl.pos.x - go.x, pl.pos.z - go.z); pl.shake(0.8 * Math.min(1, 1.6 / Math.max(m, 0.8))); if (m < 1.12 && !pl.hidden) { H.hits++; if (H.hits > H.lives) { H.on = false; seat(ctx, s, car, H.side, text); return; } A?.play?.('mu_hurt'); T1.set(pl.pos.x - car.pos.x, 0, pl.pos.z - car.pos.z).normalize(); pl.push?.(T1.multiplyScalar(5.5)); pl.kick(0.12, 0.08); ctx.director?.scared?.(1); ctx.post?.set?.({ hurt: 0.75 }); ctx.post?.to?.({ hurt: 0.25 }, 3); ctx.input?.rumble?.(220, 1); } } }
    if (H.st === 'rest' && H.t > 0.55) { H.st = 'walk'; H.cool = 1.5 / H.k; car.reach(H.side, null, { rate: 3 }); }
    for (const [x, y, r] of avoid) { const ax = car.pos.x - x, az = car.pos.z + y, l = Math.hypot(ax, az); if (l < r && l > 1e-3) { const m = Math.min(r - l, dt * 3.2); car.pos.x += (ax / l) * m; car.pos.z += (az / l) * m; /* round it, not against it */ const cr = Math.sign(ax * dz - az * dx) || 1; car.pos.x += (-az / l) * cr * dt * 1.6; car.pos.z += (ax / l) * cr * dt * 1.6; } }
  }); H.stop = () => { H.on = false; car.reach('L', null); car.reach('R', null); }; return H;
}
export { ringMud, rad };
