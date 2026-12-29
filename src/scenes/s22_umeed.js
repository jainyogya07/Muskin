// Loop 4, Umeed: his watch is loud, the music has drums for the first time, and the creeper that came in through the window years ago and died has one flower. Blue. In this house blue is what is true.
import * as THREE from 'three';
import { dressBedroom, bedDoor, ROOM_SOUNDS } from './roomkit.js';
import { dressHall } from './hallkit.js';
import { hallWool } from './studiokit.js';
import { createThings } from '../fx/props.js';
import { v3, rad, damp, noise } from '../core/space.js';
export default {
  id: 's22', title: 'Umeed', places: ['bedroom_b', 'hall_b'], show: ['bedroom_b'], exposure: 17, fog: { d: 0.01, c: 0x000000 }, sounds: [...ROOM_SOUNDS, 's22_*', 'score_low', 'score_fight_a', 'axe_wood', 'hand_slap', 'body_wall', 'um_*'],
  async run(ctx, s) {
    const pl = ctx.player, A = ctx.audio, C = ctx.combat, R = await dressBedroom(ctx, s, { state: 'b', lamp: 0, moon: 0.62, soft: 0.42 }), D = bedDoor(ctx, s, 'hall_b'), T = await createThings(ctx, s), W = await createThings(ctx, s, 'weapons'); { const { P: H } = await dressHall(ctx, s, { monster: false, bed: null }); [0.9, 0.5, 0.3, 0.45].forEach((v, i) => H.setLight(i, v)); H.peel.value = 0.5; } R.P.peel.value = 0.62; C.drop(); ctx.flags.torch = true;
    // over the sill, up the frame, and at the end of it something that is alive
    const SC = 1.28, vine = T.thing('vine', { h: 0.7 }).place(v3(-5.37 + 0.72, 0, 0.55), 0).show(), bloom = T.thing('bloom', { h: 0, wrap: 0.5 }), tip = T.meta.tip, bp = vine.pos.clone().add(v3(tip[0], -tip[2], tip[1]).multiplyScalar(SC)), B = { a: 0, v: 0, face: 0 }; vine.root.scale.setScalar(SC); bloom.place(bp, 0).show(); bloom.root.scale.setScalar(1.75); T.shine.value = 0.09; await T.ready(); await W.ready();
    s.loop((dt, t) => { B.v += (-B.a * 60 - B.v * 3.2) * dt; B.a += B.v * dt; const e = Math.atan2(pl.eye.x - bp.x, pl.eye.z - bp.z); B.face = damp(B.face, Math.max(-0.7, Math.min(0.7, e)), 0.5, dt); /* it turns after him, like others turn after the sun */ bloom.root.rotation.set(B.a + 0.03 * noise(t * 0.7), B.face, 0.05 * noise(t * 0.5 + 9)); bloom.set.fresh = false; });
    // the axe stands where he will see it: beside the door
    const axe = W.thing('axe', { h: 0, wrap: 0.15 }), ap = v3(-3.32, 1.98, 0.575); axe.root.position.copy(ap); axe.root.rotation.set(0, rad(50), 0); axe.nodes.axe.rotation.set(Math.PI, 0, 0); axe.root.quaternion.premultiply(new THREE.Quaternion().setFromAxisAngle(v3(0, 1, 0), rad(-13))); axe.show(); const wool = hallWool(ctx, s);
    R.down(); s.checkpoint('s22'); s.fade(1, 0); pl.torch(false); s.sound('clock_tick', { loop: true, v: 0.9 }); A?.music?.(['score_low', 'score_fight_a'], { sec: 4, v: [0.7, 0.22] }); s.keep(() => { A?.music?.(null, { sec: 2 }); pl.fovAdd = 0; }); await s.wait(1.1); s.fade(0, 2.6); await s.wait(2.8);
    // he sits up, and it is the first thing he sees
    let zoom = 0; s.loop((dt) => { pl.fovAdd = damp(pl.fovAdd ?? 0, zoom, 1.0, dt); }); await R.sit(1.9, 158); zoom = -38; s.focus(bp, 0.85); await pl.turnTo(bp, 1.5); s.after(0.7, () => R.night.flash(0.5)); A?.layer?.(1, 0.34, 3); await s.wait(2.7); await s.say('s22_03', { gap: 0.5 }); zoom = 0; s.focus(null); await R.stand(); s.after(16, () => { if (!C.state.weapon) s.goal('Axe uthao.', { quiet: true }); });
    s.use(bp, 'Phool', { r: 1.35, ang: 20 }).then(async () => { pl.lock('all'); await pl.turnTo(bp, 0.5); ctx.hands?.play?.([[0.45, 'reach', 'out'], [1.5, 'reach'], [2.1, 'idle']]); await s.wait(0.42); B.v += 2.6; A?.play?.('um_bloom', { at: bp, v: 0.8 }); s.tween(2.4, (k) => { T.shine.value = 0.09 + 0.22 * Math.sin(k * Math.PI); }, 'linear'); await s.wait(1.1); pl.lock('none'); });
    // the drawer: two fingers wide, then somebody in there pulls it shut
    let busy = false; const dn = R.P.node('drawer'), dx = dn.position.x; s.keep(() => { dn.position.x = dx; }); s.use('drawer', 'Drawer', { r: 1.35, ang: 22 }).then(async () => { busy = true; pl.lock('look'); A?.play?.('drawer', { at: dn, v: 0.7, rate: 0.8 }); await s.tween(0.5, (k) => { dn.position.x = dx + 0.035 * k; }, 'out'); await s.wait(0.9); A?.play?.('br_hold', { at: dn, v: 0.7, rate: 0.8 }); await s.wait(0.8); await s.scare('s22', async () => { A?.scare?.('um_slam', { at: dn }); pl.shake(0.45); await s.tween(0.07, (k) => { dn.position.x = dx + 0.035 * (1 - k); }, 'in'); }); await s.wait(1.0); pl.lock('none'); await s.say('s22_04'); busy = false; });
    await s.use(v3(-3.30, 1.98, 0.8), 'Axe uthao', { r: 1.7, ang: 34, when: () => !busy }); A?.play?.('axe_wood', { v: 0.35, rate: 0.9 }); axe.show(false); C.give('axe'); pl.torch(true); A?.play?.('lamp_click', { v: 0.35, rate: 1.4 }); A?.layer?.(1, 0.5, 2); await s.wait(0.7);
    // the intercom. For once he has an answer
    pl.lock('look'); pl.turnTo(R.P.node('intercom').getWorldPosition(v3(0, 0, 0)), 0.9); await R.owner('s22_01'); await s.say('s22_02', { gap: 0.2 }); pl.lock('none'); s.goal('Frame-head ko roko. Car key lo.'); await s.wait(0.4);
    await s.use(D.node, 'Darwaza', { r: 2.0, ang: 34, when: () => pl.pos.x > -4.6 }); await D.open(R); wool.pull(0.5); s.after(1.6, () => wool.pull(0)); await s.until(() => pl.pos.x > -1.62); s.keep(() => { D.set(false); }); return 's23';
  },
};
