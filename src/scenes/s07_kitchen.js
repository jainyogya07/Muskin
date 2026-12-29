// Loop 1, Kitchen: white light, everything polished. What was his is kept in the fridge, and his own hand has written the labels.
import { dressKitchen, KITCHEN_SOUNDS, SLOT, at } from './kitchenkit.js';
import { look } from './roomkit.js';
import { rad } from '../core/space.js';
export default {
  id: 's07', title: 'Kitchen', places: ['kitchen'], exposure: 17, fog: { d: 0.005, c: 0x08090a }, sounds: [...KITCHEN_SOUNDS, 's07_*'],
  async run(ctx, s) {
    const pl = ctx.player, A = ctx.audio, K = await dressKitchen(ctx, s), { P, F } = K, P0 = P.at('start');
    s.fade(1, 0); s.put([...P0]); s.checkpoint('s07'); ctx.director?.level?.(0.15); s.fade(0, 1.6); await s.wait(1.4); s.goal('Kitchen mein jao.');
    // through the doors: the eyes need a second for so much white
    await s.until(() => -pl.pos.z > 0.12); ctx.post.set({ exposure: 40 }); ctx.post.to({ exposure: 17 }, 2.4); await s.wait(2.2); s.goal('Khaana dhoondo.');
    await s.until(() => -pl.pos.z > 4.2 && Math.abs(pl.pos.x) < 1.5 || s.isLooking(at(0, 6.1, 1.4), 12, 3.4)); s.goal(null);
    await s.use(K.look.mesh, 'Padho', { r: 1.7, ang: 32 }); await look(ctx, s, K.look, { sec: 2.8, dist: 0.24, down: 0.0 }); F.r.attach(K.look.mesh); s.goal('Fridge kholo.');
    // ---- it opens like a mouth: cold air, white light, six jars
    await s.use(at(0, 6.08, 1.2), 'Kholo', { r: 1.6, ang: 36 }); s.goal(null); pl.lock('all'); { const a = pl.pos.clone(), b = at(0, 5.02), y0 = pl.yaw; ctx.hands?.stand('take'); await s.wait(0.32); F.swing(true, 1.9); s.after(0.35, () => ctx.hands?.stand('idle')); await s.tween(1.0, (k) => { pl.pos.lerpVectors(a, b, k); pl.yaw = y0 * (1 - k); }); } pl.turnTo(at(0, 6.4, 0.86), 1.2); await s.wait(1.9);
    const spot = (k) => { const S = SLOT[K.slot.indexOf(k)]; return at(S[0], S[1] - 0.05, S[2] + 0.10); }; pl.fovAdd = 0; s.keep(() => { pl.fovAdd = 0; }); s.tween(1.4, (k) => { pl.fovAdd = -16 * k; });
    for (const [k, id] of [[0, 's07_01'], [2, 's07_02'], [3, 's07_03']]) { pl.turnTo(spot(k), 0.7); await s.wait(0.55); await s.say(id, { gap: 0.35 }); } await s.wait(0.9); s.tween(0.9, (k) => { pl.fovAdd = -16 * (1 - k); });
    // ---- the first one
    pl.lock('look'); const i0 = K.slot.indexOf(0); await s.use(spot(0), 'Uthao', { r: 1.9, ang: 40 }); pl.lock('all'); pl.turnTo(at(SLOT[i0][0] * 0.4, 6.4, 1.05), 0.6); K.lift(i0); K.raise(true); K.shake = 0.25; await s.wait(1.5); K.shake = 1; ctx.hands && (ctx.hands.fear = 1); A?.play?.('br_hold', { v: 0.7 }); await s.wait(0.6); await s.say('s07_04'); await s.wait(1.5);
    s.tween(6, (k) => { K.turn = 0.75 * Math.sin(k * 5.2); }, 'linear'); await s.say('s07_05'); A?.bed?.(null, 0.8); K.hum?.vol?.(1.7, 2.5); await s.wait(4.2); // nothing answers. Only the fridge
    // the ink leaves the labels, one after the other, while he looks
    A?.play?.('ki_ink', { at: at(0, 6.4, 0.9), v: 1 }); s.tween(4.2, (k) => { for (const o of K.ink) o.draw(Math.min(1, Math.max(0, k * 1.9 - (o.k * 0.31) % 0.9))); }, 'linear'); await s.wait(1.5); A?.play?.('br_gasp', { v: 0.6 }); await s.say('s07_06'); await s.wait(2.2); K.hum?.vol?.(1, 1.5);
    pl.turnTo(at(SLOT[i0][0] * 0.6, 6.4, 0.95), 0.5); K.shake = 0.4; await K.set(i0); ctx.hands && (ctx.hands.fear = 0.2); await s.wait(0.6); void rad; return 's08';
  },
};
