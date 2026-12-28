// Loop 2, Frame-head: every picture loses its face as you walk past. The last one lifts its head.
import { dressHall, HALL_SOUNDS, at } from './hallkit.js';
import { rad } from '../core/space.js';
export default {
  id: 's11', title: 'Frame-head', places: ['hall_b'], exposure: 17, fog: { d: 0.018, c: 0x020202 }, sounds: [...HALL_SOUNDS, 's11_*', 'crowd_whisper', 'handle', 'bed_empty'],
  async run(ctx, s) {
    const pl = ctx.player, { P, pics, fh } = await dressHall(ctx, s); for (let i = 0; i < 4; i++) P.setLight(i, 1); P.peel.value = 0.35; const last = pics.get(13); s.put([0, 1.0, 0, 0]); s.fade(1, 0); s.goal('Yard se axe lao. Uski nazar mein mat aana.');
    fh.place(at(1.50, 15.9), rad(270)); fh.rig && (fh.pose = 'fhStand'); fh.look = false; pics.set(last, { cell: 19 }, true); last.frame && (last.frame.visible = false); s.keep(() => { last.frame && (last.frame.visible = true); }); last.A.w = 0; await s.wait(0.4); fh.show(); fh.faces.watch = -1; fh.faces.hush = 1; P.setLight(3, 0.10); s.fade(0, 1.6);
    // one after the other the faces run out of the frames, in step with him
    const row = pics.small.filter((p) => p !== last).sort((a, b) => b.pos.z - a.pos.z); let n = 0; const run = s.loop(() => { for (const p of row) if (!p.gone && -p.pos.z < -pl.pos.z + 0.9) { p.gone = true; n++; pics.set(p, { empty: 1, scream: 0.25 }); ctx.audio?.play?.('fh_enter', { at: p.pos.clone(), v: 0.35 }); ctx.audio?.play?.('crowd_whisper', { at: p.pos.clone(), v: 0.4, loop: false }); ctx.director?.scared?.(0.2 + n * 0.03); } });
    await s.until(() => -pl.pos.z > 9.2); fh.faces.scream = 0.9; fh.faces.hush = 0; await s.until(() => -pl.pos.z > 11.3 || s.isLooking([1.5, 15.9, 2.3], 12)); run(); ctx.audio?.hush?.(4.2, 0.6); await s.until(() => -pl.pos.z > 10.6, 6);
    // jumpscare 4: four seconds of nothing. Then the picture lifts its head
    await s.wait(1.6); await s.until(() => s.isLooking([1.5, 15.9, 2.3], 22), 5); pl.lock('look'); fh.faces.scream = 0; fh.faces.hush = 1; ctx.audio?.play?.('fh_nails', { at: fh.root, loop: false, v: 0.8 }); await s.wait(2.2); ctx.audio?.scare?.('fh_inhale'); await s.wait(0.9);
    await s.scare('4', async () => { P.lightTo(3, 1.2, 0.05); fh.look = true; fh.faces.watch = 13; fh.jerky(true, 0.2); fh.face = pl.pos; fh.turn = 7; ctx.audio?.play?.('fh_jerk', { at: fh.root }); pl.shake(0.5); pl.turnTo(at(1.2, 15.6, 2.2), 0.25); await s.wait(0.5); fh.to('fhHunt', 0.2); ctx.audio?.scare?.('fh_scream', { v: 0.75 }); fh.faces.scream = 1; ctx.post.set({ blur: 0.3 }); ctx.post.to({ blur: 0 }, 1.4); pl.shake(0.9); await s.wait(1.2); });
    fh.faces.scream = 0; fh.faces.hush = 0; fh.faces.watch = 6; fh.turn = 2.4; fh.to('fhStand', 0.8); await s.wait(0.6); s.say('s11_01', { at: fh.root, wait: false }); await s.wait(1.6); s.say('s11_02', { at: fh.root, wait: false }); await s.wait(1.5); s.say('s11_03', { at: fh.root, wait: false }); pl.lock('none'); return 's12';
  },
};
