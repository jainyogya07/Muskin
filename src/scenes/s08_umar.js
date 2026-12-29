// Loop 1, Umar ki line: the ink is gone, so the things inside have to say how old he was. When the row is right, the smallest door opens. It says 0, and it is empty.
import { dressKitchen, KITCHEN_SOUNDS, SLOT, COLD, at } from './kitchenkit.js';
import { look } from './roomkit.js';
import { paper, letter } from '../fx/papers.js';
import { rad } from '../core/space.js';
export default {
  id: 's08', title: 'Umar ki line', places: ['kitchen'], exposure: 17, fog: { d: 0.005, c: 0x08090a }, sounds: [...KITCHEN_SOUNDS, 's08_*', 's09_*', 'own_*', 'kids_giggle', 'glass_*'],
  async run(ctx, s) {
    const pl = ctx.player, A = ctx.audio, K = await dressKitchen(ctx, s, { open: true, worn: 1 }), { P, D } = K, easy = ctx.settings?.mode === 'kahani' || ctx.settings?.difficulty === 'kahani'; const cont = !s.from && Math.abs(pl.pos.x) < 0.7 && Math.abs(-pl.pos.z - 5.02) < 0.7; if (!cont) { s.fade(1, 0); s.put([0, 5.02, 0, 0]); pl.pitch = -0.35; s.fade(0, 1); } s.checkpoint('s08'); pl.lock('none');
    for (const g of ['double', 'owner', 'weapons']) ctx.assets?.glb?.(g).catch?.(() => {}); // the next scene needs them without a pause
    s.wait(0.6).then(() => s.say('s08_01')); s.goal('Umar ke hisaab se lagao. Sabse chhoti, sabse pehle.');
    const spot = SLOT.map((S) => at(S[0], S[1] - 0.10, S[2] + 0.11)), right = () => K.slot.filter((k, i) => k === i).length; let busy = false, moves = 0, best = right(), done = false; const tell = new Set(K.slot.filter((k, i) => k === i));
    const settled = (i) => { moves++; const k = K.slot[i]; if (k === i && !tell.has(i)) { tell.add(i); A?.play?.('ki_mem_' + i, { at: spot[i], v: 0.9 }); } else if (k !== i) tell.delete(i); const n = right(); if (n > best) best = n; if (n === 6) done = true; else if (moves === 9 || moves === 18) ctx.ui?.notice?.('Label jhooth bolte hain. Andar ki cheez dekho.', 5); };
    const peer = async () => { K.raise(true); const t = s.loop((dt, x) => { K.turn = 0.85 * Math.sin(x * 2.1); }); await s.wait(1.5); t(); s.tween(0.4, (k) => { K.turn *= 1 - k; }); K.raise(false); };
    const free = () => !busy && !done && pl.locked === 'none', act = (fn) => async () => { busy = true; await fn(); busy = false; };
    SLOT.forEach((S, i) => { const o = { r: 1.85, ang: 17, once: false };
      s.use(spot[i], 'Uthao', { ...o, when: () => free() && !K.held && K.slot[i] >= 0, on: act(async () => { K.lift(i); peer(); await s.wait(0.55); }) }); s._last.i = i;
      s.use(spot[i], 'Rakho', { ...o, when: () => free() && !!K.held && K.slot[i] < 0, on: act(async () => { await K.set(i); settled(i); }) }); s._last.i = i;
      s.use(spot[i], 'Badlo', { ...o, when: () => free() && !!K.held && K.slot[i] >= 0, on: act(async () => { await K.swap(i); settled(i); peer(); }) }); s._last.i = i; });
    if (easy) s.loop(() => { for (let i = 0; i < 6; i++) if (K.slot[i] === i) K.J[i].o.position.y = SLOT[i][2] + 0.0; });

    // ---- while he sorts, somebody comes to the door and has a look
    s.until(() => best >= 3).then(async () => { await s.wait(1.4); const h = K.head; for (let i = 0; i < 3; i++) { A?.play?.('floor_creak', { at: at(0.9 - i * 0.5, -0.8, 0), v: 1 }); await s.wait(0.55); } h.set(0.75, 1.60, 0.115, 1); await s.tween(2.6, (k) => { h.x = 0.75 - 0.92 * Math.min(1, k * 1.7) - 0.9 * Math.max(0, k - 0.8) * 5; }, 'linear'); h.w = 0; });
    s.until(() => best >= 5).then(async () => { await s.wait(0.9); D[0].v = 1.5; D[1].v = 0.5; A?.play?.('swing_push', { at: at(-0.2, 0, 1), v: 1 }); await s.wait(1.2); P.lightTo(2, 0, 0.1); A?.play?.('candle_out', { at: at(-1.6, -0.3, 1.8) }); ctx.director?.scared?.(0.35); });
    await s.until(() => done && !K.held); s.unuse(); s.goal(null); await s.wait(0.8);

    // ---- right. The machine stops, and the smallest door opens by itself
    K.hum?.stop?.(0.12); A?.play?.('fridge_die', { at: at(0, 6.4, 0.3), v: 1.2 }); A?.bed?.(null, 0.4); pl.lock('look'); await s.wait(2.6); for (const v of [0.35, 1, 0.2, 0.8]) { P.setLight(3, COLD * v); await s.wait(0.08); } const ice = P.node('ice_door_in'), iceAt = at(0, 6.42, 1.74); A?.play?.('ice_crack', { at: iceAt, v: 1.1 }); await s.wait(0.5); if (!s.isLooking(iceAt, 26)) pl.turnTo(iceAt, 0.7); await s.wait(0.6);
    const n2 = paper(ctx, 0.145, 0.20, letter('Hum teenon ki flight 6 baje hai.\n\nUsse pehle ek hi kaam baaki hai.\nGhar theek se band karna.\n\nKoi andar na reh jaaye.', { hand: 'maa' }), { seed: 12, curl: 0.010 }); n2.at(0.02, 6.52, 1.560, 12); s.keep(n2); P.lightTo(5, 1, 3); A?.play?.('ice_open', { at: iceAt, v: 1 }); s.door(ice, -104, 2.8, { ease: 'out' }); await s.wait(2.2); await s.say('s08_02', { gap: 0.6 }); pl.lock('none'); await s.wait(1.0);
    A?.play?.('ki_tunnel', { at: at(0, 7.6, 1.7), v: 1 }); s.goal('Umar 0 ke andar dekho.'); await s.use(n2.mesh, 'Uthao', { r: 1.9, ang: 30 }); s.goal(null); await look(ctx, s, n2, { sec: 6.4, dist: 0.255 }); await s.wait(0.3); await s.say('s08_03'); await s.wait(1.1); void rad; return 's09';
  },
};
