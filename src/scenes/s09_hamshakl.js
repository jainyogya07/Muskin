// Loop 1, cutscene 3, Hamshakl: a man comes down the stairs with an axe. The same jacket, the same walk. He has been here before, and he is crying.
import { dressKitchen, KITCHEN_SOUNDS, at } from './kitchenkit.js';
import { createGuest } from '../actors/guest.js';
import { createOwner } from '../actors/owner.js';
import { rad, clamp, damp, yawTo } from '../core/space.js';
export default {
  id: 's09', title: 'Hamshakl', places: ['kitchen'], exposure: 17, fog: { d: 0.005, c: 0x08090a }, sounds: [...KITCHEN_SOUNDS, 's09_*', 'own_*', 'glass_*', 'body_wall', 'mu_*', 'candle_out'],
  async run(ctx, s) {
    const pl = ctx.player, A = ctx.audio, cont = !s.from && Math.abs(pl.pos.x) < 1.6 && -pl.pos.z > 4.0; const K = await dressKitchen(ctx, s, { open: true, worn: 1, order: [0, 1, 2, 3, 4, 5], hum: false }), { P, F } = K; P.node('ice_door_in').rotation.y = rad(-104); P.setLight(5, 1); P.setLight(2, 0);
    if (!cont) { s.fade(1, 0); s.put([0.05, 5.15, 0, 0]); s.fade(0, 1); } s.checkpoint('s09'); pl.lock('look');
    const man = await createGuest(ctx, 'double'); await man.armed(); ctx.actorsHS = man; let eyes = null; man.solid = false; man.jaw = 0; man.show(false); s.loop((dt) => man.update(dt, eyes)); const own = await createOwner(ctx); own.show(false); own.solid = false; own.restless = 0; s.loop((dt) => own.update(dt, ctx.camera.position)); const tp = pl.torchPower; s.keep(() => { ctx.actorsHS = null; man.dispose(); own.dispose(); pl.fovAdd = 0; pl.torchPower = tp; });
    man.onStep = () => { A?.play?.('st_wood', { at: man.pos, v: 1.5 }); if (stairs) A?.play?.('wood_creak', { at: man.pos, v: 0.6 }); }; let stairs = true;
    // ---- steps, high up. They take their time
    const T = P.at('top'), M = P.at('man'); for (let i = 0; i < 4; i++) { A?.play?.('st_wood', { at: at(4.2 - i * 0.26, T[1], 3.4 - i * 0.18), v: 1.5 }); if (i === 1) { A?.play?.('lamp_click', { at: at(-2.4, 3.3, 2) }); P.lightTo(1, 0, 0.05); } if (i === 2) { A?.play?.('candle_out', { at: at(0, 3.1, 2.6) }); P.lightTo(0, 0.10, 0.9); P.lightTo(4, 0.20, 0.9); } await s.wait(0.68 - i * 0.02); }
    P.lightTo(2, 0.85, 0.3); K.doors(90); A?.play?.('swing_push', { at: at(-0.2, 0, 1), v: 1 }); A?.play?.('door_creak', { at: at(-0.2, 0, 1), v: 1 }); man.show(true); man.place(at(T[0], T[1], T[2]), rad(270)); man.pos.y = T[2]; const goal = at(M[0], M[1], M[2]); man.walkTo(goal, 0.52);
    pl.lock('all'); const b0 = pl.pos.clone(), b1 = at(0.02, 5.10); s.tween(1.3, (k) => { pl.pos.lerpVectors(b0, b1, k); }); await pl.turnTo(at(-0.12, -2.4, 1.25), 1.25); let zoom = 0; s.loop((dt) => { pl.fovAdd = damp(pl.fovAdd ?? 0, zoom, 1.1, dt); }); zoom = -34; ctx.director?.scared?.(0.5); A?.play?.('br_hold', { v: 0.8 });
    // feet, axe, jacket
    await s.until(() => !man.goal, 9); stairs = false; await s.wait(1.5); A?.hush?.(7, 0.85);
    // and slowly, the face
    eyes = ctx.camera.position; zoom = -41; await s.wait(1.1); man.face = pl.pos; man.turn = 0.75; await s.wait(1.9); A?.play?.('heart', { v: 0.8 }); await s.wait(0.8);
    { const V = [0, 0.05, 0.5, 0.15, 0.55, 0.1, 0, 0.45, 0.2, 0, 0.6, 0.25, 0, 0.35, 0.65, 0.1, 0.5, 0.15, 0]; let t = 0; s.loop((dt) => { t += dt * 6.2; man.jaw = V[Math.min(V.length - 1, Math.floor(t))] ?? 0; if (t > V.length + 1) return false; }); } await s.say('s09_01'); await s.wait(1.2);
    // ---- back, away from him. The elbow finds the door
    zoom = 0; A?.play?.('br_gasp', { v: 1 }); const c0 = pl.pos.clone(), c1 = at(0.34, 5.46), yb = pl.yaw; await s.tween(0.62, (k) => { pl.pos.lerpVectors(c0, c1, k); pl.yaw = yb + 0.10 * Math.sin(k * 3.14); }, 'in'); A?.scare?.('body_wall', { v: 0.45 }); pl.shake(0.5); A?.scare?.('fridge_bang', { v: 0.9 });
    const f0 = at(1.36, 5.74, 0); own.place(f0, yawTo(f0, pl.pos)); own.pose = 'ownLean'; P.lightTo(0, 0.03, 0.2); P.lightTo(2, 0, 0.3); P.lightTo(3, 0, 0.3); P.lightTo(4, 0.05, 0.3); own.bt = own.bT; own.leaf[0] = own.leaf[1] = 0; own.show(true); own.set.fresh = true; const swing = s.tween(0.34, (k) => { F.r.rotation.y = rad(108 * (1 - k)); }, 'in'); await s.wait(0.10);
    const e = at(0, 0, 0); s.loop(() => { own.eye(e); }); own.eye(e); pl.turnTo(e, 0.22); await swing; pl.shake(0.35); pl.torchPower = 2.6; pl.torch(true);
    // an inch away. For a moment it only smiles
    s.loop(() => { own.eye(e); pl.turnTo(e, 0.05); }); await s.wait(0.42);
    await s.scare('4', async () => { A?.scare?.('own_rush'); A?.scare?.('own_open', { v: 1 }); own.open(1, 0.22); own.come?.(0.03, 3); pl.shake(1); ctx.post.set({ blur: 0.12 }); const g0 = own.pos.clone(), g1 = pl.pos.clone().add(g0.clone().sub(pl.pos).setY(0).normalize().multiplyScalar(0.86)); s.tween(0.4, (k) => { own.pos.lerpVectors(g0, g1, k); pl.fovAdd = -14 * k; }, 'in'); await s.wait(0.56); s.fade(1, 0); });
    own.show(false); man.show(false); pl.fovAdd = 0; ctx.post.set({ blur: 0 }); A?.bed?.(null, 0.1); A?.hush?.(4, 1); void clamp; await s.wait(2.4); await s.card('2:15', 'Loop 2. Hamshakl', 3.6); return 's10';
  },
};
