// Loop 4, Umeed: the whole fight. Red wool leads to the pictures in which he hides: Muskin at 10, at 30, at 70.
import { dressHall, HALL_SOUNDS, at } from './hallkit.js';
import { createFrameHeadFight } from '../fight/framehead.js';
import { createThread } from '../fx/chain.js';
import { finale } from './s27_tootna.js';
import { rad, rand } from '../core/space.js';
export default {
  id: 's26', title: 'Teen portraits', places: ['hall_b'], exposure: 17, fog: { d: 0.016, c: 0x020202 }, sounds: [...HALL_SOUNDS, 's22_*', 's26_*', 's27_*', 'intercom_*', 'door_creak', 'squeeze', 'faces_fall'],
  async run(ctx, s) {
    const pl = ctx.player, C = ctx.combat, { P, pics, fh } = await dressHall(ctx, s); for (let i = 0; i < 4; i++) P.setLight(i, 1); P.peel.value = 0.15; const fight = await createFrameHeadFight(ctx, s, { fh, pics, P, onEnd: last }); ctx.fight = fight; const wool = createThread(ctx, [[-0.9, 0.7], [0.3, 2.6], [-0.2, 5], [0.4, 7.4], [-0.3, 9.6], [0.2, 11.8], [-0.7, 13.4], [-1.5, 14.3], [-1.84, 14.5, 1.0], [-1.86, 14.5, 1.98]]); s.keep(wool);
    C.give('axe'); C.deathText = 'Muskin... tumhara frame taiyaar hai.'; s.keep(() => { C.deathText = null; });
    if (s.from !== 'fight') {
      s.put([-1.2, 2.75, 0, 60]); s.fade(1, 0); s.fade(0, 1.4); await s.wait(1); ctx.audio?.play?.('intercom_on'); await s.say('s22_01'); await s.say('s22_02'); ctx.audio?.play?.('intercom_off'); s.goal('Dhaage ke peeche jao.');
      await s.until(() => -pl.pos.z > 6.2, 25); ctx.audio?.hush?.(4, 0.5); for (const g of [3, 2]) { P.lightTo(g, 0.04, 0.12); ctx.audio?.play?.('candle_out', { at: at(0, 6 + g * 3, 2) }); await s.wait(0.7); } fh.place(at(0, 15.2), rad(180)); fh.show(); fh.faces.watch = 13; await s.wait(0.9); P.lightTo(3, 0.8, 0.9); ctx.audio?.play?.('fh_nails', { at: fh.root, loop: false }); pl.turnTo(at(0, 15.2, 2.1), 0.7); await s.wait(1.6); fh.jerky(true, 0.35); fh.walkTo(at(0, 12.2), 1.0); await s.wait(1.4); P.lightTo(2, 1, 1); await s.say('s26_06', { at: fh.root }); fh.stop(); fh.faces.watch = 6; s.checkpoint('fight');
    } else { s.put([0, 6.2, 0, 0]); fh.place(at(0, 12.2), rad(180)); fh.show(); s.fade(1, 0); s.fade(0, 0.7); await s.wait(0.5); }
    s.goal('Frame-head ko roko.', { quiet: true }); C.begin({ weapon: 'axe' }); ctx.director?.level?.(0.35); fight.start(); teach(); await s.until(() => fight.done, Infinity); return null;

    async function teach() { // told once, never while he strikes
      if (ctx.flags.taught) return; const d = ctx.input?.mode !== 'touch'; await s.wait(1.2); ctx.ui?.notice?.(d ? 'Left click: vaar. Daba ke: bhaari vaar.' : 'Vaar: tap. Daba ke: bhaari vaar.', 3.2); await s.wait(4.2); ctx.ui?.notice?.(d ? 'Right click: block. Aakhri pal mein: parry.' : 'Block aakhri pal mein: parry.', 3.2); await s.wait(4.4); ctx.ui?.notice?.(d ? 'Q aur direction: bacho.' : 'Vaar pe swipe: bacho.', 3); ctx.flags.taught = true;
    }
    // the picture of the old man: he asks. Then a hand comes through the canvas
    async function last(p) {
      ctx.director?.level?.(0.6); C.state.pace = 0.6; const front = at(p.pos.x + p.n.x * 0.95, -p.pos.z); ctx.audio?.hush?.(3, 0.8); pics.set(p, { scream: 0, lid: 0, fh: 0 }); p.cut = 1; await s.say('s26_03', { at: p.pos.clone() }); pl.lock('all'); ctx.hands?.stand('low'); const from = pl.pos.clone(); s.tween(1.1, (k) => { pl.pos.lerpVectors(from, front, k); }); await pl.turnTo(p.pos, 1.1); await s.say('s26_04', { gap: 0.6 }); await s.say('s26_05', { at: p.pos.clone(), gap: 0 }); ctx.audio?.hush?.(2.4, 0.3); await s.wait(2.0); // jumpscare 12
      await s.scare('12', async () => { ctx.audio?.scare?.('canvas_rip'); ctx.audio?.play?.('hand_slap'); pics.set(p, { push: 1 }); fh.solid = false; fh.show(true); fh.place(at(p.pos.x - p.n.x * 0.35, -p.pos.z), Math.atan2(p.n.x, -p.n.z)); fh.pose = 'fhGrab'; fh.bt = fh.bT; fh.face = null; fh.faces.watch = 13; fh.faces.scream = 0.7; ctx.small.burst('canvas', p.pos, p.n, 22, 2.4); ctx.small.burst('gold', p.pos, p.n, 8, 2); pl.shake(1); pl.kick(0.05, 0.03); P.lightTo(2, 0.35, 0.05); P.lightTo(3, 0.35, 0.05); await s.tween(0.14, (k) => { fh.pos.x = p.pos.x + p.n.x * (-0.35 + 0.33 * k); }, 'out'); await s.wait(0.35); });
      fh.faces.scream = 0; await pl.turnTo(at(fh.pos.x + p.n.x * 0.4, -fh.pos.z, 2.05), 0.25); const near = s.loop((dt, t) => { fh.pos.x = p.pos.x + p.n.x * (-0.02 + 0.05 * Math.sin(t * 5)); }); s.goal('Haath chhudao', { quiet: true }); const free = await C.grip({ need: 6, sec: 11, at: 0.9 }); near(); if (!free) { C.strike({ pos: fh.pos, yaw: null }, { dmg: 99, reach: 9, arc: 180, guard: false }); return s.wait(999); }
      ctx.audio?.play?.('fh_jerk'); fh.faces.scream = 0.5; pl.lock('all'); ctx.hands?.stand('idle'); await s.tween(0.35, (k) => { pl.pos.x = front.x + p.n.x * 0.55 * k; pl.pos.z = front.z; }, 'out'); pl.lock('none'); C.state.pace = 1; s.goal('Aakhri vaar', { quiet: true }); fh.to('fhStagger', 0.4); await new Promise((ok) => { const off = C.thing({ bias: 1, test: (e, f, r) => { const dx = fh.pos.x - e.x, dz = fh.pos.z - e.z, h = Math.hypot(dx, dz); return h < r + 0.7 && (dx * f.x + dz * f.z) / h > 0.5 ? 0.1 : null; }, hit() { off(); ok(); return 'wood'; } }); }); if (s.dead) return;
      C.stop(0.2); ctx.audio?.scare?.('frame_crack'); fh.eye(front); ctx.small.burst('gold', front, p.n, 26, 2.6); pl.shake(1); if (ctx.settings?.get?.('flash') !== false) ctx.post.flash([1, 0.95, 0.85], 0.5, 0.25); pics.set(p, { empty: 1, push: 0 }, true); p.cut = 3; await s.wait(0.25); C.end(); await finale(ctx, s, { P, pics, fh }); fight.done = true;
    }
  },
};
