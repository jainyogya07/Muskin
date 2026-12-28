// Loop 1, Mehmaan: six in the morning on the wrist, quarter past two on the wall, night in the window. The biscuit is salt.
import { dressBedroom, bedDoor, ROOM_SOUNDS } from './roomkit.js';
import { dressHall } from './hallkit.js';
import { v3 } from '../core/space.js';
export default {
  id: 's04', title: 'Mehmaan', places: ['bedroom_a', 'hall_a'], show: ['bedroom_a'], exposure: 17, fog: { d: 0.01, c: 0x000000 }, sounds: [...ROOM_SOUNDS, 'watch_alarm', 's04_*', 'bed_hall', 'kids_giggle'],
  async run(ctx, s) {
    const pl = ctx.player, R = await dressBedroom(ctx, s, { lamp: 0, moon: 0.10 }), D = bedDoor(ctx, s, 'hall_a'); { const { P: H } = await dressHall(ctx, s, { hall: 'hall_a', monster: false, bed: null }); for (let i = 0; i < 4; i++) H.setLight(i, 1); H.setLight(5, 0.6); } ctx.flags.torch = true; R.down(); s.checkpoint('s04'); s.fade(1, 0); await s.wait(0.6); ctx.audio?.play?.('watch_alarm', { v: 0.8 }); ctx.ui?.clock?.('6:00 AM'); s.fade(0, 1.6); await s.wait(1.6); await R.sit(1.8, 60); await R.lamp(true); await s.wait(0.5);
    await pl.turnTo(v3(...R.P.meta.clock), 1.1); ctx.audio?.play?.('clock_tick', { at: v3(...R.P.meta.clock), v: 2 }); await s.wait(1.5); ctx.ui?.clock?.(null); await pl.turnTo(v3(-5.37, 0, 1.75), 1.3); R.night.flash(0.7); await s.wait(0.5); await s.say('s04_01'); await R.stand(); s.goal('Bag dekho.', { quiet: true });
    // the packet on the bedside table
    s.use('window', 'Bahar dekho', { r: 1.5, ang: 60, once: false, when: () => pl.pos.z > -1.3, on: () => R.night.flash(0.9) }); s.use('drawer', 'Drawer', { r: 1.4, ang: 20, when: () => bit }).then(async () => { ctx.audio?.play?.('drawer', { at: R.P.node('drawer') }); await s.tween(0.7, (k) => { R.P.node('drawer').position.x = dx + 0.24 * k; }); }); const dx = R.P.node('drawer')?.position.x ?? 0; s.keep(() => { const d = R.P.node('drawer'); if (d) d.position.x = dx; }); let bit = false;
    const bis = R.P.node('biscuit'), bb = R.P.node('biscuit_bitten'); if (bis) bis.visible = true; if (bb) bb.visible = false; await s.use('packet', 'Biscuit', { r: 1.7, ang: 24 }); pl.lock('all'); ctx.audio?.play?.('paper'); ctx.hands?.stand('take'); await s.wait(0.55); if (bis) bis.visible = false; ctx.hands?.stand('mouth'); await s.wait(0.45); ctx.audio?.play?.('biscuit_bite'); await s.wait(0.75); pl.kick(-0.06, 0.02); ctx.audio?.play?.('spit'); ctx.hands?.stand('idle'); pl.shake(0.18); ctx.small?.burst?.('salt', pl.eye.clone().addScaledVector(pl.fwd, 0.35), pl.fwd, 14, 1.2); await s.wait(0.5); if (bb) bb.visible = true; await s.say('s04_02'); pl.lock('none'); bit = true; ctx.flags.salt = 1; s.goal('Kuch khaane ko dhoondo.');
    await s.use(D.node, 'Darwaza', { r: 2.0, ang: 34, when: () => pl.pos.x > -4.4 }); await D.open(R); await s.until(() => pl.pos.x > -1.7); return 's05';
  },
};
