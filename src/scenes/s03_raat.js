// Cutscene 2, Pehli raat: the bed is soft, the lamp goes out, and then only sounds and the time.
import { dressBedroom, ROOM_SOUNDS } from './roomkit.js';
import { v3 } from '../core/space.js';
export default {
  id: 's03', title: 'Pehli raat', places: ['bedroom_a'], exposure: 17, fog: { d: 0.01, c: 0x000000 }, sounds: [...ROOM_SOUNDS, 'shoe_marble', 'woman_cry', 'beep', 'beep_long', 's03_*'],
  async run(ctx, s) {
    const pl = ctx.player, R = await dressBedroom(ctx, s, {}); R.slept(false); ctx.flags.torch = false; s.fade(1, 0); s.put('door', 270); s.wait(0.3).then(() => s.fade(0, 1.8)); s.checkpoint('s03'); s.goal('So jao.');
    s.use('window', 'Bahar dekho', { r: 1.5, ang: 60, when: () => pl.pos.z > -1.3 }).then(() => R.night.flash(1)); await s.use('bed', 'Let jao', { r: 2.6, ang: 45 }); s.goal(null); await R.lie(2.8); await s.wait(1.1); await R.lamp(false); await s.wait(3.4); R.night.auto = false; await s.fade(1, 3.2); R.rain?.vol?.(0.35, 2); ctx.audio?.bed?.('bed_empty', 3);
    // 12:00  somebody walks up and down the hallway and never stops
    const at = v3(-1.2, 1, 0.1), dark = async (t, sec, fn) => { ctx.ui?.clock?.(t); let on = true; fn?.(() => on); await s.wait(sec); on = false; ctx.ui?.clock?.(null); await s.wait(1.1); };
    await dark('12:00', 7, async (on) => { let y = -1, d = 1; while (on()) { y += 0.72 * d; if (y > 9) d = -1; at.set(-1.2, 0.1, -y); ctx.audio?.play?.('shoe_marble', { at: at.clone(), v: 1.1 }); await s.wait(0.58); } });
    await dark('2:40', 7, () => ctx.audio?.play?.('woman_cry', { at: v3(4, 16, 4), v: 1.0 }));
    await dark('4:15', 7.5, async (on) => { let g = 0.85; while (on()) { ctx.audio?.play?.('beep', { at: v3(-4.6, 6.5, 1.4), vary: false, v: 0.55 + 0.5 / g }); await s.wait(g); g *= 1.16; } });
    ctx.ui?.clock?.('5:00'); ctx.audio?.play?.('beep_long', { at: v3(-4.6, 5.4, 1.4), vary: false, v: 1.1 }); await s.wait(4.3); ctx.ui?.clock?.(null); await s.wait(1.4); await s.say('s03_01', { at: v3(-6.70, 1.60, 0.86) }); await s.wait(0.5); return 's04';
  },
};
