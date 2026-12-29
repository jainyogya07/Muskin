// Loop 3 begins: the room is half a nursery now and the bed is too short. He has the axe, the car is outside. He will simply go.
import { dressBedroom, bedDoor, ROOM_SOUNDS } from './roomkit.js';
import { dressHall } from './hallkit.js';
import { v3 } from '../core/space.js';
export default {
  id: 's15', title: 'Jhoola', places: ['bedroom_b', 'hall_b'], show: ['bedroom_b'], exposure: 17, fog: { d: 0.01, c: 0x000000 }, sounds: [...ROOM_SOUNDS, 's15_*', 'jhunjhuna', 'mbox_bare', 'kids_giggle'],
  async run(ctx, s) {
    const pl = ctx.player, A = ctx.audio, R = await dressBedroom(ctx, s, { state: 'b', lamp: 1, moon: 0.09 }), D = bedDoor(ctx, s, 'hall_b'); { const { P: H } = await dressHall(ctx, s, { monster: false, bed: null }); for (let i = 0; i < 4; i++) H.setLight(i, 0.7); H.peel.value = 0.42; }
    ctx.flags.torch = true; R.P.peel.value = 0.50; R.down(); s.checkpoint('s15'); s.fade(1, 0); await s.wait(0.6); s.sound('jhunjhuna', { at: v3(-9.6, 4.8, 1.2), v: 1 }); await s.wait(1.2); A?.play?.('br_gasp'); s.fade(0, 0.6); await s.wait(1.0); s.sound('jhunjhuna', { at: v3(-9.6, 4.8, 1.2), v: 0.8 }); await R.sit(1.2, 20);
    // rabbits and moons where the damask was
    pl.turnTo(v3(-5.4, 4.4, 1.75), 1.4); s.tween(6, (k) => { R.P.peel.value = 0.50 + 0.10 * k; }); A?.play?.('paper_peel', { at: v3(-5.2, 4.3, 2.2), v: 0.9 }); await s.wait(2.3); s.sound('jhunjhuna', { at: v3(-9.6, 4.8, 1.2), v: 0.55 }); await s.wait(0.8); await R.stand();
    ctx.combat.give('axe'); A?.play?.('axe_wood', { v: 0.4, rate: 0.9 }); await s.wait(0.5); await s.say('s15_01', { gap: 0.35 });
    // the house does not want him to go. It is very polite about it
    s.use(D.node, 'Darwaza', { r: 2.0, ang: 34, when: () => talked && pl.pos.x > -5.3 }).then(() => { go = true; }); let talked = false, go = false; await R.owner('s15_02'); await s.wait(0.2); pl.turnTo(v3(-4.2, 4.3, 1.5), 0.9); await s.say('s15_03', { gap: 0.4 }); talked = true; s.goal('Car tak pahuncho.'); R.owner('s15_04');
    await s.until(() => go); await D.open(R); await s.until(() => pl.pos.x > -1.7); s.keep(() => D.set(false)); return 's16';
  },
};
