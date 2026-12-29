// Loop 2: the same bed. The wallpaper comes off, and there was a nursery under it. A label in the fist: Umar 7.
import { dressBedroom, bedDoor, look, ROOM_SOUNDS } from './roomkit.js';
import { paper, label } from '../fx/papers.js';
import { dressHall } from './hallkit.js';
import { v3 } from '../core/space.js';
export default {
  id: 's10', title: 'Hamshakl', places: ['bedroom_b', 'hall_b'], show: ['bedroom_b'], exposure: 17, fog: { d: 0.01, c: 0x000000 }, sounds: [...ROOM_SOUNDS, 's10_*', 'kids_giggle', 'fh_nail_one'],
  async run(ctx, s) {
    const pl = ctx.player, R = await dressBedroom(ctx, s, { state: 'b', lamp: 1, moon: 0.08, stump: true }), D = bedDoor(ctx, s, 'hall_b'); { const { P: H } = await dressHall(ctx, s, { monster: false, bed: null }); for (let i = 0; i < 4; i++) H.setLight(i, 1); H.peel.value = 0.35; } R.P.peel.value = 0.12; ctx.flags.torch = true; R.down(); s.checkpoint('s10'); s.fade(1, 0); await s.wait(0.5); ctx.audio?.play?.('br_gasp'); s.fade(0, 0.5); await s.wait(0.9); await R.sit(1.3, 70); s.say('s10_01', { wait: false }); await s.wait(1.5);
    // the paper lets go of the wall while he watches
    await pl.turnTo(v3(-4.4, 4.4, 1.9), 1.0); s.tween(9, (k) => { R.P.peel.value = 0.12 + 0.33 * k; }); for (let i = 0; i < 4; i++) s.after(0.3 + i * 1.5, () => ctx.audio?.play?.('paper_peel', { at: v3(-3.6 - i * 1.1, 4.3, 2.4), v: 1.2 })); await s.wait(2.6); ctx.audio?.play?.('kids_giggle', { at: v3(-6, 4.8, 1.2), v: 0.3 }); await s.wait(2.4);
    const lb = paper(ctx, 0.105, 0.062, label('Umar 7'), { curl: 0.006, seed: 4 }); s.keep(lb); lb.mesh.position.copy(pl.eye).add(v3(0.1, 0.1, -0.5)); ctx.audio?.play?.('paper'); await look(ctx, s, lb, { sec: 2.6, dist: 0.24, back: false }); (ctx.flags.notes ||= []).push?.({ title: 'Jar ka label', body: 'Umar 7', hand: 'muskin' }); await s.say('s10_02'); await R.stand(); await s.wait(0.3); await R.owner('s10_03');
    // the yard, and the axe in the stump
    s.goal('Khidki se dekho.', { quiet: true }); await s.until(() => pl.pos.z > -2.5 && s.isLooking([-5.37, 0, 1.6], 40), 40); pl.lock('look'); await pl.turnTo(v3(-6.3, -8, 1.0), 0.9); pl.fovAdd = -16; R.night.flash(1.1); await s.wait(1.9); R.night.flash(0.9); await s.say('s10_04'); pl.fovAdd = 0; pl.lock('none'); s.goal('Yard se axe lao. Uski nazar mein mat aana.'); s.keep(() => { pl.fovAdd = 0; });
    await s.use(D.node, 'Darwaza', { r: 2.0, ang: 34, when: () => pl.pos.x > -4.4 }); await D.open(R); await s.until(() => pl.pos.x > -1.7); s.keep(() => { D.set(false); }); return 's10b';
  },
};
