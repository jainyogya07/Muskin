// Loop 2, Tasveer ban jao: the only hiding place is an empty frame. Stand like a picture, hold your breath.
import { dressHall, HALL_SOUNDS, at, caught as grab, stalk } from './hallkit.js';
import { dressCorridor, halves, CORR_SOUNDS } from './corrkit.js';
import { createFloorHands } from '../fx/floorhands.js';
import { rad, clamp, v3 } from '../core/space.js';
export default {
  id: 's12', title: 'Tasveer ban jao', places: ['hall_b', 'corridor'], exposure: 17, fog: { d: 0.018, c: 0x000000 }, sounds: [...HALL_SOUNDS, 'score_low', 'score_near', 's11_*', ...CORR_SOUNDS],
  async run(ctx, s) {
    const pl = ctx.player, C = ctx.combat, { P, pics, fh } = await dressHall(ctx, s); pics.all({ empty: 1 }, true); for (let i = 0; i < 4; i++) P.setLight(i, 1); P.peel.value = 0.35; const cont = pl.pos.x < -2.1 && -pl.pos.z > 5 && !s.from; if (!cont) s.put([-2.55, 8.7, 0, 20]); dressCorridor(ctx, s, { prints: 0.3 }); halves(ctx).corridor(); s.checkpoint('s12'); s.fade(0, 0.8); const last = pics.get(13); if (last.frame) { last.frame.visible = false; s.keep(() => { last.frame.visible = true; }); }
    const arm = await createFloorHands(ctx, at(-1.70, 11.30, 1.42), { n: 1, r: 0 }); arm.object.quaternion.setFromUnitVectors(v3(0, 0, 1), at(0.20, -1, -0.04).normalize()); arm.object.visible = false; s.keep(() => { arm.dispose(); arm.object.removeFromParent(); if (ctx.hands) ctx.hands.object.visible = true; });
    fh.place(at(1.0, 15.6), rad(200)); fh.show(); fh.jerky(true, 0.5); fh.face = null; C.deathText = 'Tasveer hilti nahi.'; s.keep(() => { C.deathText = null; }); s.goal('Tasveer ban jao.'); const big = pics.big; big.hide = true;
    stalk(ctx, s, () => (fh.on ? Math.hypot(pl.pos.x - fh.pos.x, pl.pos.z - fh.pos.z) : null)); let caught = false, hid = false; const spot = P.at?.('big') ?? [-1.35, 10.42, 0, 270]; 
    const seen = s.loop(() => { if (hid || caught) return; const d = Math.hypot(pl.pos.x - fh.pos.x, pl.pos.z - fh.pos.z); if (d < 1.5 || (d < 2.6 && -pl.pos.z > 9.75)) { caught = true; kill(); } });
    // he goes from picture to picture and looks into every one
    const stops = [11, 10, 12].map((i) => pics.get(i)).sort((a, b) => a.pos.z - b.pos.z); (async () => { await s.wait(1.2); for (const p of stops) { fh.face = null; fh.walkTo(at(p.pos.x + p.n.x * 1.15, -p.pos.z), 0.85); await s.until(() => !fh.goal || caught); if (caught) return; fh.face = p.pos; await s.wait(1.9); ctx.audio?.play?.('fh_nail_one', { at: fh.root }); } walked = true; })(); let walked = false;
    s.use(at(-2.05, 10.42, 1.5), 'Tasveer ban jao', { r: 1.5, ang: 60 }).then(async () => {
      if (caught) return; hid = true; seen(); pl.lock('all'); const from = pl.pos.clone(), y0 = pl.yaw; ctx.audio?.play?.('cloth'); await s.tween(0.9, (k) => { pl.pos.lerpVectors(from, at(-1.86, 10.42, 0.10), k); pl.yaw = y0 + ((((rad(90) - y0 + Math.PI) % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2) - Math.PI) * k; pl.pitch *= 1 - k; }); pl.hidden = { eye: at(-1.72, 10.42, 1.92) }; if (ctx.hands) ctx.hands.object.visible = false; pl.lock('look'); pl.limit({ yaw: 1.0, pitch: 0.5 }); C.state.safe = false; ctx.ui?.notice?.('Hilna mat. Jab wo saamne aaye, saans roko.', 4.5, { key: 'breath' });
    });
    await s.until(() => hid || caught || walked); if (!hid && !caught) { fh.face = null; fh.walkTo(at(-0.6, 10.42), 1.1); await s.until(() => hid || caught || !fh.goal); if (!hid && !caught) { caught = true; kill(); } } if (caught) return s.wait(99); await s.until(() => walked, 30); fh.face = null; fh.walkTo(at(-0.35, 10.42), 0.8); await s.until(() => !fh.goal); fh.face = pl.eye; fh.jerky(true, 0.8);
    // his faces come close. Moving the eyes a lot or breathing gives you away
    ctx.audio?.hush?.(7, 0.8); await s.wait(1.0); fh.to('fhHunt', 1.6); fh.faces.watch = 13; pl.turnTo(at(-0.5, 10.42, 2.05), 1.2); fh.faces.out = 0.7; P.lightTo(2, 0.6, 1.5); let sus = 0, t = 0; const lean = s.tween(3.2, (k) => { fh.pos.x = -0.35 - 0.12 * k; });
    await s.until((dt) => { t += dt; const mv = Math.hypot(ctx.input?.look.x ?? 0, ctx.input?.look.y ?? 0) / Math.max(dt, 1e-3); sus += dt * ((C.state.holding ? -0.35 : t > 0.9 ? 0.85 : 0) + clamp(mv * 0.35 - 0.12, 0, 2)); sus = Math.max(0, sus); ctx.director?.scared?.(0.4 + 0.5 * clamp(sus)); fh.faces.smile = clamp(sus); return sus > 1 || t > 5.2; }); if (sus > 1) return kill(); void lean;
    fh.faces.wink = 1.0; await s.wait(1.3); fh.to('fhStand', 1.0); fh.faces.watch = 6; fh.faces.out = 0; await s.tween(1.2, (k) => { fh.pos.x = -0.47 + 0.4 * k; }); fh.face = null; fh.jerky(true, 0.5); fh.walkTo(at(0.1, 2.2), 1.0); await s.until(() => -fh.pos.z < 6.5, 14); P.lightTo(2, 1, 1); if (C.state.holding) { ctx.ui?.notice?.('Saans chhodo.', 2.5); await s.until(() => !C.state.holding, 3); } ctx.audio?.play?.('br_out'); await s.wait(1.6);
    // jumpscare 6: the neighbour breathes out too
    ctx.audio?.play?.('br_out', { at: at(-1.6, 11.6, 1.7), rate: 0.7, v: 1 }); ctx.audio?.hush?.(3, 0.6); pl.limit({ yaw: 1.3, pitch: 0.5 }); await s.wait(1.5);
    await s.scare('6', async () => {
      pl.lock('all'); arm.object.visible = true; P.lightTo(2, 1.5, 0.05); ctx.audio?.scare?.('hand_slap'); s.loop((dt) => { arm.update(dt); }); s.tween(0.13, (k) => { arm.k = k; }, 'out'); pl.turnTo(at(-1.52, 10.95, 1.46), 0.16); pl.shake(1); pl.kick(0.04, -0.06); await s.wait(0.42); // it has the wrist. Then it pulls him sideways through the wall
      const e = pl.hidden.eye, x = e.x, z = e.z; ctx.audio?.play?.('body_wall'); ctx.audio?.play?.('mu_hurt'); s.tween(0.30, (k) => { e.x = x - 0.30 * k; e.z = z - 0.55 * k; pl.roll = -0.5 * k; arm.object.position.z = -11.30 - 0.5 * k; }, 'in'); await s.wait(0.24);
    }); s.fade(1, 0.05); await s.wait(0.12); pl.hidden = null; pl.roll = 0; pl.limit(null); arm.object.visible = false; ctx.hands?.stand('idle'); await s.wait(1.1); return 's13';
    async function kill() { return grab(ctx, s, fh, 'Tasveer hilti nahi.'); }
  },
};
