// Loop 2, the end: down the stairs and into the first night. He sees who stood on the stairs, and why the man was crying.
import * as THREE from 'three';
import { dressKitchen, KITCHEN_SOUNDS, at } from './kitchenkit.js';
import { supper } from './suitekit.js';
import { createGuest } from '../actors/guest.js';
import { createOwner } from '../actors/owner.js';
import { wornLabel } from '../fx/papers.js';
import { rad, yawTo, noise } from '../core/space.js';

export default {
  id: 's14c', title: 'Bhaago', places: ['kitchen'], exposure: 17, fog: { d: 0.005, c: 0x08090a }, sounds: [...KITCHEN_SOUNDS, 's14c_*', 'su_chime', 'su_steps', 'own_*', 'glass_*', 'body_wall', 'mu_*', 'candle_out'],
  async run(ctx, s) {
    const pl = ctx.player, A = ctx.audio, K = await dressKitchen(ctx, s, { open: true, worn: 0.3, order: [0, 1, 2, 3, 4, 5], note: false }), { P, F } = K, T = P.at('top'), M = P.at('man'), v = new THREE.Vector3(), tw = ctx.flags.torch;
    P.node('ice_door_in').rotation.y = rad(-104); P.setLight(0, 0.10); P.setLight(1, 0); P.setLight(2, 0.85); P.setLight(4, 0.2); P.setLight(5, 1); K.doors(90); pl.torch(false); ctx.flags.torch = false; ctx.combat?.give?.('axe');
    // the stairs are closed in the other kitchen scenes. Here he runs down them: open them, and put rails where the walls are
    const shut = P.solids.find((c) => c.b && c.b[1] < -3.2 && c.b[3] < -1.8), rails = [[-3.5, -3.4, 3.5, -2.98], [-1, -2.0, 3.2, -1.8], [2.74, -3.05, 3.2, -1.9]].map((b) => ctx.world.add({ b, z: [0, 6], id: 'rail' })); if (shut) shut.on = false; s.keep(() => { if (shut) shut.on = true; for (const r of rails) r.remove(); });
    // the man in the kitchen: himself, two loops ago, with one of the jars in his hands
    const man = await createGuest(ctx, 'double'); ctx.actorsHS = man; man.solid = false; man.jaw = 0; man.place(at(0.02, 5.10), Math.PI); man.show(true); let eyes = ctx.camera.position; const own = await createOwner(ctx); own.show(false); own.solid = false; own.restless = 0;
    const c = document.createElement('canvas'); c.width = 256; c.height = 128; wornLabel(['Aaj raat', '2:15'], 0, 33)(c.getContext('2d'), 256, 128); const tl = new THREE.CanvasTexture(c); tl.colorSpace = THREE.SRGBColorSpace; const box = new THREE.Group(), set = ctx.mats.lightSet(box, { h: 0.06, wrap: 0.1 }), jar = supper(ctx, set, { label: tl }); box.add(jar.jar); ctx.scene.add(box);
    man.wide = 0.075; man.drop = 0; man.back = 0; man.hold = new THREE.Vector3(); let inHand = true, sh = 0.4, alive = true; const L = new THREE.Vector3(), R = new THREE.Vector3();
    s.keep(() => { alive = false; ctx.actorsHS = null; man.dispose(); own.dispose(); ctx.scene.remove(box); jar.dispose(); set.dispose(); pl.fovAdd = 0; ctx.flags.torch = tw; });
    s.loop((dt, t) => { if (!alive) return false; const sx = Math.sin(man.yaw), cz = -Math.cos(man.yaw); man.hold.set(man.pos.x + sx * 0.34 + noise(t * 13) * 0.006 * sh, 1.13 + noise(t * 15 + 4) * 0.006 * sh, man.pos.z + cz * 0.34); man.update(dt, eyes); own.update(dt, ctx.camera.position); if (inHand && man.on) { man.rig.world('midL1', L); man.rig.world('midR1', R); box.position.addVectors(L, R).multiplyScalar(0.5); box.position.y -= 0.045; box.rotation.set(0, Math.PI - man.yaw, 0); } });

    // ---- the stairs. Behind him two hundred keys, and all their shoes
    s.checkpoint('s14c'); s.fade(1, 0); s.put([T[0], T[1], T[2], 270]); pl.canRun = true; const chase = s.sound('su_steps', { at: at(3.6, T[1], 3.6), loop: true, v: 0.8 }); A?.play?.('br_winded', { v: 0.7 }); s.fade(0, 0.35); s.goal('Neeche bhaago.'); await s.until(() => pl.pos.x < 0.55, 60); chase?.vol?.(0.15, 1.2);
    // ---- the doors of the kitchen stand open. Somebody is in there with his back to the ice, and he looks up
    pl.lock('look'); s.goal(null); { const a = pl.pos.clone(), b = at(M[0] + 0.06, M[1], M[2]); s.tween(1.1, (k) => { pl.pos.lerpVectors(a, b, k); }, 'out'); } man.head(v); await pl.turnTo(v.clone(), 0.9); chase?.stop?.(1.5); ctx.hands?.stand?.('low'); A?.hush?.(4, 0.7); ctx.director?.scared?.(0.5); A?.play?.('br_hold', { v: 0.9 }); s.tween(2.2, (k) => { pl.fovAdd = -32 * k; }, 'inOut'); await s.wait(1.6);
    // ---- now it is his turn to say it. He has a mouth, and no voice
    s.goal('Use bachao.'); let tries = 0; let sat = 0; const idle = s.loop((dt) => { sat += dt; });
    while (tries < 2 && sat < 14) { const u = s.use(at(0.0, 4.95, 1.3), 'Bolo', { r: 11, ang: 24, once: true }); await Promise.race([u, s.until(() => sat >= 14 || -pl.pos.z > 0.2)]); if (sat >= 14) { s.unuse('Bolo'); break; } tries++; A?.play?.('br_gasp', { v: 0.35, rate: 1.25 }); pl.shake(0.05); if (tries === 1) { await s.say('s14c_01'); await s.wait(0.5); } else { ctx.ui?.notice?.('Awaaz nahi nikalti.', 2.6); A?.play?.('mu_effort', { v: 0.35, rate: 0.8 }); await s.wait(0.8); } sh = 0.6 + tries * 0.8; }
    idle?.(); s.goal(null);
    // ---- he only sees a man with an axe. One step back, and the elbow finds the door
    A?.play?.('br_gasp', { at: man.pos, v: 1 }); man.to('gHurt', 0.5); const a0 = man.pos.clone(), a1 = at(0.34, 5.46); s.tween(1.5, (k) => { pl.fovAdd = -32 - 7 * k; }); await s.tween(0.62, (k) => { man.pos.lerpVectors(a0, a1, k); }, 'in'); const f0 = at(1.36, 5.74); own.place(f0, yawTo(f0, a1)); own.pose = own.from = 'ownLean'; own.bt = own.bT; own.set.fresh = true;
    A?.scare?.('fridge_bang', { v: 1, at: at(0.5, 6, 1.2) }); P.lightTo(0, 0.02, 0.15); P.lightTo(3, 0, 0.26); P.lightTo(4, 0.05, 0.2); P.lightTo(5, 0, 0.2); s.tween(0.34, (k) => { F.r.rotation.y = rad(108 * (1 - k)); }, 'in'); await s.wait(0.2);
    await s.scare('bhaago', async () => { own.show(true); A?.scare?.('own_open', { v: 1 }); own.open(1, 0.22); own.come(0.03, 3); eyes = null; man.face = own.pos; man.turn = 9; A?.scare?.('ki_scream', { v: 1 }); await s.wait(0.42); A?.scare?.('own_rush', { v: 0.8 }); const b0 = own.pos.clone(); await s.tween(0.26, (k) => { own.pos.lerpVectors(b0, a1, 0.62 * k); }, 'in'); P.setLight(0, 0); P.setLight(3, 0); own.show(false); man.show(false); inHand = false; box.visible = false; A?.play?.('candle_out', { at: at(0, 5, 1.5), v: 1 }); });
    A?.hush?.(5, 0.95); pl.fovAdd = 0; P.lightTo(2, 0.12, 0.1); await s.wait(1.7); P.lightTo(2, 0.55, 0.9);
    // ---- something comes out of the dark, slowly, and stops at his shoe
    const j0 = at(-0.38, 1.35, 0.058), j1 = at(-1.30, -2.16, 0.058), dir = Math.atan2(j1.x - j0.x, j1.z - j0.z), len = j0.distanceTo(j1), lie = new THREE.Euler(0, 0, 0, 'YXZ'); box.visible = true; A?.play?.('jar_roll', { at: at(-0.8, 0, 0.1), v: 1 }); pl.turnTo(at(-0.55, -0.4, 0.0), 1.1).then(() => pl.turnTo(j1.clone(), 1.9)); await s.tween(3.1, (k) => { box.position.lerpVectors(j0, j1, k); lie.set((k - 1) * len / 0.056 + 4.5, dir, Math.PI / 2, 'YXZ'); box.quaternion.setFromEuler(lie); }, 'out'); s.tween(0.9, (k) => { lie.x = 4.5 + 0.10 * Math.sin(k * 9) * (1 - k); box.quaternion.setFromEuler(lie); }, 'linear'); s.tween(1.6, (k) => { pl.fovAdd = -42 * k; }, 'inOut'); await s.wait(2.1);
    await s.say('s14c_02', { gap: 0.8 });
    // ---- and upstairs somebody has found his hat and his keys
    s.tween(0.8, (k) => { pl.fovAdd = -42 * (1 - k); }, 'inOut'); for (let i = 0; i < 3; i++) { A?.play?.('st_wood', { at: at(3.4 - i * 0.3, T[1], 3.3 - i * 0.2), v: 1.5, rate: 0.8 }); if (i === 0) pl.turnTo(at(2.6, T[1], 3.4), 0.9); await s.wait(0.75); } A?.play?.('own_keys', { at: at(2.4, T[1], 3.2), v: 1.2 }); await s.wait(0.5); A?.play?.('lamp_click', { at: at(-1.6, -0.3, 1.9), v: 1 }); P.lightTo(2, 0, 0.04); s.fade(1, 0.25); A?.bed?.(null, 0.3); A?.hush?.(3, 1); await s.wait(1.8); await s.card('2:15', 'Loop 3. Jhoola', 3.6); return 's15';
  },
};
