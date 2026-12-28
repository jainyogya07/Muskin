// Loop 1, Hallway: three tickets where the money was, a voice that knows the name, the Owner on the intercom, crayon under the stairs.
import { dressHall, HALL_SOUNDS, at } from './hallkit.js';
import { dressBedroom, bedDoor, look } from './roomkit.js';
import { paper, ticket, crayon } from '../fx/papers.js';
import { v3, rand, rad } from '../core/space.js';
export default {
  id: 's05', title: 'Hallway', places: ['hall_a', 'bedroom_a'], exposure: 17, fog: { d: 0.014, c: 0x020202 }, sounds: [...HALL_SOUNDS, 's05_*', 'intercom_*', 'door_*', 'handle', 'paper', 'plate', 'floor_creak', 'candle_out', 'fh_scream', 'rain_far', 'thunder', 'clock_tick', 'gate_iron'],
  async run(ctx, s) {
    const pl = ctx.player, H = ctx.places.get('hall_a'); await dressHall(ctx, s, { hall: 'hall_a', monster: false }); for (let i = 0; i < 4; i++) H.setLight(i, 1); H.setLight(5, 0.6); const R = await dressBedroom(ctx, s, { hall: 1, bed: false }), D = bedDoor(ctx, s, 'hall_a'); D.set(true); const cont = pl.pos.x > -2.4 && pl.pos.x < 0 && Math.abs(-pl.pos.z - 2.75) < 1 && !s.from; if (!cont) { s.fade(1, 0); s.put([-1.45, 2.75, 0, 60]); s.fade(0, 1); } s.checkpoint('s05');
    // tickets on the plate
    const p0 = H.at('plate') ?? [1.66, 1.15, 0.86], T = [['MUSKIN KI MAA', '12A', 1], ['MUSKIN KE PAPA', '12B', 2], ['INFANT', '12B', 3]].map(([w, a, i], k) => { const t = paper(ctx, 0.19, 0.082, ticket(w, a, i), { seed: i }); t.at(p0[0] - 0.03 + k * 0.012, p0[1] - 0.05 + k * 0.05, p0[2] + 0.012 + k * 0.004, 78 + k * 13); s.keep(t); return t; });
    const crumb = paper(ctx, 0.62, 0.42, crayon('Do baar pe chup.\nTeesri baar Maa.', '#9a4334'), { alpha: true, curl: 0, rough: 0.9 }); crumb.mesh.position.copy(v3(-1.884, 7.02, 0.62)); crumb.mesh.rotation.set(Math.PI / 2, 0, -Math.PI / 2, 'YXZ'); crumb.mesh.rotation.y = Math.PI / 2; crumb.mesh.visible = false; s.keep(crumb);
    s.until(() => pl.pos.x > -0.5 || -pl.pos.z > 4.6).then(() => D.shut(R, 2.6)); // it closes by itself
    await s.use(v3(p0[0], p0[1], p0[2]), 'Dekho', { r: 1.7, ang: 26 }); ctx.audio?.play?.('plate', { at: v3(...p0), v: 0.6 }); await look(ctx, s, T[0], { sec: 1.9, dist: 0.23 }); await look(ctx, s, T[1], { sec: 1.6, dist: 0.23 }); await look(ctx, s, T[2], { sec: 2.6, dist: 0.21 }); await s.say('s05_01'); s.goal('Kitchen kahan hai?', { quiet: true });
    // the voice. Twice, never three times
    await s.wait(2.4); const up = v3(-3.2, 9.5, 4.6); ctx.audio?.hush?.(7, 0.7); await s.wait(1.6); await s.say('s05_02', { at: up }); let said = false; const ask = async (sec) => { ctx.ui?.answer?.(true); ctx.input?.layout?.({ answer: true }); const r = await s.until(() => ctx.input?.hit('answer'), sec); ctx.ui?.answer?.(false); ctx.input?.layout?.({ answer: false }); return !!r; }; s.keep(() => { ctx.ui?.answer?.(false); ctx.input?.layout?.({ answer: false }); });
    said = await ask(3.2); if (!said) { await s.say('s05_03', { at: v3(-2.9, 8.6, 3.2), gap: 0 }); said = await ask(4.2); } if (said) return pull();
    await s.wait(1.4); const box = R.P.node('intercom'), own = async (id) => { ctx.audio?.play?.('intercom_on', { at: D.node, v: 1.4 }); const b = s.sound('intercom_bed', { at: D.node, loop: true }); await s.wait(0.3); await s.say(id, { at: D.node }); b?.stop?.(0.3); ctx.audio?.play?.('intercom_off', { at: D.node }); }; void box;
    await own('s05_04'); await s.say('s05_05'); await own('s05_06'); await s.say('s05_07'); await s.wait(2.6); await own('s05_08'); s.goal('Upar kitchen mein jao.');
    // written low on the wall beside the stairs; look away once and it is gone
    crumb.mesh.visible = true; crumb.set.fresh = true; await s.until(() => s.isNear(crumb.mesh, 2.6)); ctx.audio?.play?.('kids_giggle', { at: v3(-2.4, 7, 1), v: 0.35 }); s.looking(crumb.mesh, 20, { sec: 1.1 }).then(async () => { await s.until(() => !s.isLooking(crumb.mesh, 46)); crumb.mesh.visible = false; }); await s.until(() => -pl.pos.z > 5.4 && s.isNear(crumb.mesh, 3.4)); await s.wait(1.5); return 's06';

    // he answered: the lights die, hands come out of the floor
    async function pull() {
      pl.lock('all'); ctx.audio?.hush?.(1.2, 0.2); for (let i = 0; i < 4; i++) H.lightTo(i, 0.04, 0.10); H.setLight(5, 0); ctx.audio?.play?.('candle_out'); await s.wait(0.9); const { createFloorHands } = await import('../fx/floorhands.js'); const F = await createFloorHands(ctx, pl.pos); s.fx(F); ctx.audio?.scare?.('hand_slap'); for (let i = 0; i < 4; i++) H.lightTo(i, 0.22, 0.4); pl.turnTo(at(pl.pos.x + Math.sin(pl.yaw) * 0.5, -pl.pos.z + Math.cos(pl.yaw) * 0.5, 0.1), 0.5); pl.shake(0.8); s.tween(0.5, (k) => { F.k = k; }, 'out'); await s.wait(0.75); ctx.audio?.play?.('crowd_whisper', { v: 0.8, loop: false }); const e = pl.eye.clone(); ctx.post.to({ blur: 0.4, vignette: 1 }, 1.4); for (let i = 0; i < 3; i++) s.after(i * 0.35, () => { ctx.audio?.play?.('hand_slap'); pl.shake(0.7); }); s.after(0.9, () => s.fade(1, 0.35)); await s.tween(1.5, (k) => { pl.hidden = { eye: e.clone().setY(e.y - 1.75 * k * k) }; pl.roll = 0.25 * k; F.pull = k; }); pl.hidden = null; pl.roll = 0; await s.wait(1); ctx.post.set({ blur: 0, vignette: 0.5 }); await s.card('2:15', 'Dobara', 3); return 's04';
    }
    void rand; void rad;
  },
};
