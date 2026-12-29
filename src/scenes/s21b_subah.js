// Morning, or something like it. A glasshouse, plants, rain on the panes. For the first time no sound comes from anywhere. A note lies on his chest and goes up and down with his breath.
import * as THREE from 'three';
import { createDawn, dawnLight } from '../fx/dawn.js';
import { paper, letter } from '../fx/papers.js';
import { look } from './roomkit.js';
import { v3, rad, noise } from '../core/space.js';
const NOTE = 'Umeed tujhe kabhi akela nahi chhodegi. Bas saans leta reh.', sm = (k) => k * k * (3 - 2 * k);
export default {
  id: 's21b', title: 'Subah', places: ['sunroom'], exposure: 17, fog: { d: 0, c: 0x0a0d10 }, sounds: ['s21_*', 'paper', 'cloth', 'clock_tick', 'heart', 'blanket', 'score_fight_a'],
  async run(ctx, s) {
    const pl = ctx.player, A = ctx.audio, P = ctx.places.get('sunroom'), [x, y, z] = P.meta.pt.lie, c = P.meta.pt.chest; dawnLight(P, 1); const D = s.fx(createDawn(ctx, P)); void D; ctx.combat.drop(); pl.torch(false); if (ctx.hands) ctx.hands.object.visible = false;
    A?.bed?.(null, 0.1); A?.room?.('bedroom'); A?.hush?.(60, 0.0); const eye = v3(x, y, z + 0.06), base = eye.clone(), B = { t: 0, k: 1 }; pl.pos.copy(v3(x, y, 0)); pl.hidden = { eye }; pl.yaw = rad(6); pl.pitch = 0.95; pl.lock('all'); s.keep(() => { pl.hidden = null; pl.roll = 0; pl.limit(null); ctx.post?.set?.({ blur: 0, desat: 0, grain: 0.5 }); });
    const note = paper(ctx, 0.105, 0.148, letter(`${NOTE}\n\nGOD`, { ink: '#0f2148' }), { curl: 0.010, seed: 6 }); s.keep(note); const N = note.mesh, held = { on: false }; let rise = 0; s.loop((dt, t) => { B.t += dt * 1.25; rise = 0.5 + 0.5 * Math.sin(B.t); eye.copy(base); eye.y += 0.004 * rise + 0.001 * noise(t); pl.roll = 0.006 * Math.sin(B.t * 0.5); if (!held.on) { N.position.copy(v3(c[0] + 0.01, c[1] + 0.02, c[2] + 0.030 + 0.011 * rise)); N.rotation.set(0.42 - 0.05 * rise, 0.12, 0.03, 'YXZ'); } });
    s.checkpoint('s21b'); s.fade(1, 0); ctx.post?.set?.({ blur: 0.9, desat: 0.3, grain: 0.22 }); await s.wait(1.2); s.tween(6, (k) => { ctx.post?.set?.({ blur: 0.9 * (1 - sm(k)), desat: 0.3 * (1 - k) }); }); await s.fade(0, 4.5); await s.wait(2.2); pl.lock('look'); pl.limit({ yaw: 1.35, pitch: 1.25 }); s.after(6, () => { if (!held.on && pl.pitch > 0.1) { pl.lock('all'); pl.turnTo(v3(c[0], c[1] + 0.35, c[2] + 0.02), 2.6); s.after(2.7, () => { if (!held.on) pl.lock('look'); }); } });
    await s.use(N, 'Note padho', { r: 2, ang: 24 }); held.on = true; await look(ctx, s, note, { sec: 6.5, dist: 0.24, down: 0.01, back: false }); (ctx.flags.notes ||= []).push({ title: 'Seene pe', body: `${NOTE}\n\nGOD`, hand: 'maa' }); if (ctx.hands) ctx.hands.object.visible = false; held.on = true;
    // very long nothing: glass, leaves, light
    pl.lock('look'); pl.turnTo(v3(0.1, 2.6, 2.7), 3.4); await s.wait(9.5); A?.hush?.(0.1, 1); A?.play?.('blanket', { v: 0.35 }); await s.say('s21_02', { gap: 1.6 });
    // the watch runs again, and his heart has found a beat
    const tick = s.sound('clock_tick', { loop: true, v: 0.9 }); void tick; s.after(1.2, () => s.sound('score_fight_a', { loop: true, v: 0.55, fade: 3 })); await s.wait(3.2); pl.lock('all'); await s.fade(1, 1.6); await s.card('2:15', 'Loop 4. Umeed', 4.2); void THREE; return 's22';
  },
};
