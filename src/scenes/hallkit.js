// Shared set dressing of the portrait hallway: pictures, the Frame-head, his own sounds.
import { createPortraits } from '../fx/portraits.js';
import { createFrameHead } from '../actors/framehead.js';
import { v3, rand } from '../core/space.js';

export const HALL_SOUNDS = ['fh_*', 'chain_*', 'hook_*', 'axe_*', 'punch_*', 'block', 'parry', 'shove', 'canvas_rip', 'glass_*', 'frame_*', 'hand_slap', 'hurt_body', 'body_wall', 'mu_*', 'br_*', 'heart', 'st_*', 'cloth', 'bed_hall'];
export async function dressHall(ctx, s, { who, hall = 'hall_b', monster = true, bed = 'bed_hall' } = {}) {
  const P = ctx.places.get(hall), pics = P.pics ?? await createPortraits(ctx, P, who); pics.reset(); s.loop((dt) => pics.update(dt)); if (bed) { ctx.audio?.room?.('hall'); ctx.audio?.bed?.(bed, 2); } let fh = null;
  if (monster) { fh = await createFrameHead(ctx); ctx.actorsFH = fh; s.keep(() => fh.dispose()); fh.onStep = (j, f, sp) => ctx.audio?.step?.('marble', { at: fh.pos, who: 'framehead', v: 0.7 + Math.min(sp, 2) * 0.25 }); s.loop((dt) => { fh.update(dt, fh.lens ?? ctx.camera.position); }); let nail = 3; const br = s.sound('fh_breath', { at: fh.root, loop: true, v: 0.0 }); s.loop((dt) => { br?.vol?.(fh.on ? 0.9 * (1 - 0.8 * fh.faces.scream) : 0, 0.3); if (fh.on && (nail -= dt) < 0) { nail = 2.5 + rand() * 4; if (fh.faces.scream < 0.1) ctx.audio?.play?.('fh_nail_one', { at: fh.root, v: 0.7 }); } }); }
  ctx.director?.level?.(0.25); return { P, pics, fh };
}
/** both ends of the hall and the side doors, for shots */
export const EYE = 1.65, at = (x, y, z = 0) => v3(x, y, z);

/** the Frame-head has him: one inhale, all the mouths, black. Then the same place again */
export async function caught(ctx, s, fh, text) {
  const pl = ctx.player; pl.lock('all'); s.unuse(); ctx.ui?.prompt?.(null); fh.jerky(false); fh.k = 1.4; fh.goal = null; fh.face = pl.pos; fh.solid = false; const to = fh.eye(v3(0, 0, 0)); pl.turnTo(to, 0.2); fh.faces.watch = 13; ctx.audio?.play?.('fh_inhale'); fh.to('fhRaise', 0.3); await s.wait(0.55);
  ctx.audio?.scare?.('fh_scream'); fh.faces.scream = 1; fh.to('fhGrab', 0.15); const e = pl.eye, d = Math.hypot(fh.pos.x - e.x, fh.pos.z - e.z) || 1, g = v3(0, 0, 0).set(e.x + ((fh.pos.x - e.x) / d) * 0.78, fh.pos.y, e.z + ((fh.pos.z - e.z) / d) * 0.78); await s.tween(0.18, (k) => { fh.pos.lerp(g, k * 0.5); }); pl.shake(1); await s.wait(0.5); s.fade(1, 0.05); ctx.emit('death', text); await s.wait(999);
}

/** the hum of the house, and thin strings that come nearer with him. near() -> metres, or null when he cannot be near. Returns {k: 0..1 volume of the strings} */
export function stalk(ctx, s, near, { far = 10, close = 2.2 } = {}) {
  const A = ctx.audio, o = { k: 1 }; A?.music?.(['score_low', 'score_near'], { sec: 3, v: [1, 0] }); s.keep(() => A?.music?.(null, { sec: 2.2 })); let t = 0, was = 0;
  s.loop((dt) => { if ((t -= dt) > 0) return; t = 0.5; const d = near(), v = d == null ? 0 : Math.min(1, Math.max(0, (far - d) / (far - close))) ** 1.4 * o.k; if (Math.abs(v - was) > 0.03 || (v === 0 && was > 0)) { A?.layer?.(1, v, v > was ? 0.9 : 2.2); was = v; } }); return o;
}
