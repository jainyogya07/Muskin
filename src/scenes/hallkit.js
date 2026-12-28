// Shared set dressing of the portrait hallway: pictures, the Frame-head, his own sounds.
import { createPortraits } from '../fx/portraits.js';
import { createFrameHead } from '../actors/framehead.js';
import { v3, rand } from '../core/space.js';

export const HALL_SOUNDS = ['fh_*', 'chain_*', 'hook_*', 'axe_*', 'punch_*', 'block', 'parry', 'shove', 'canvas_rip', 'glass_*', 'frame_*', 'hand_slap', 'hurt_body', 'body_wall', 'mu_*', 'br_*', 'heart', 'st_*', 'cloth', 'bed_hall'];
export async function dressHall(ctx, s, { who, hall = 'hall_b', monster = true, bed = 'bed_hall' } = {}) {
  const P = ctx.places.get(hall), pics = P.pics ?? await createPortraits(ctx, P, who); pics.reset(); s.loop((dt) => pics.update(dt)); if (bed) { ctx.audio?.room?.('hall'); ctx.audio?.bed?.(bed, 2); } let fh = null;
  if (monster) { fh = await createFrameHead(ctx); ctx.actorsFH = fh; s.keep(() => fh.dispose()); fh.onStep = (j, f, sp) => ctx.audio?.step?.('marble', { at: fh.pos, who: 'framehead', v: 0.7 + Math.min(sp, 2) * 0.25 }); s.loop((dt) => { fh.update(dt, ctx.camera.position); }); let nail = 3; const br = s.sound('fh_breath', { at: fh.root, loop: true, v: 0.0 }); s.loop((dt) => { br?.vol?.(fh.on ? 0.9 * (1 - 0.8 * fh.faces.scream) : 0, 0.3); if (fh.on && (nail -= dt) < 0) { nail = 2.5 + rand() * 4; if (fh.faces.scream < 0.1) ctx.audio?.play?.('fh_nail_one', { at: fh.root, v: 0.7 }); } }); }
  ctx.director?.level?.(0.25); return { P, pics, fh };
}
/** both ends of the hall and the side doors, for shots */
export const EYE = 1.65, at = (x, y, z = 0) => v3(x, y, z);
