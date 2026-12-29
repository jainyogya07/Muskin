// Loop 2, the yard: rain, a stump, and an axe that only comes out while the thunder covers the noise. Then round the corner, back into the house.
import * as THREE from 'three';
import { createSky } from '../fx/sky.js';
import { createRain } from '../fx/rain.js';
import { at } from './hallkit.js';
import { rad, clamp, v3, rand } from '../core/space.js';
export default {
  id: 's14', title: 'Kate ped mein axe', places: ['yard'], exposure: 17, fog: { d: 0.030, c: 0x05070b }, sounds: ['s14_*', 'rain_out', 'rain_far', 'rain_roof', 'thunder', 'wind', 'swing', 'drip', 'st_*', 'br_*', 'wood_creak', 'door_creak', 'door_shut', 'door_lock', 'axe_*', 'kids_giggle', 'kids_giggle_b', 'key_pick', 'glass_crack', 'heart', 'candle_out', 'mu_*', 'bed_empty', 'lamp_click', 'floor_creak', 'fh_nails'],
  async run(ctx, s) {
    const pl = ctx.player, A = ctx.audio, P = ctx.places.get('yard'), C = ctx.combat; P.setLight(0, 0.75); P.setLight(1, 0); P.setLight(2, 0.5); P.setLight(3, 0); P.setLight(4, 0); P.wet.value = 1; P.rain.value = 1; A?.room?.('out'); A?.bed?.('rain_out', 1.2);
    const sky = s.fx(createSky(ctx, { places: [P], level: 0.5, every: [8, 15], fog: [0.0016, 0.0021, 0.0032] })), rain = s.fx(createRain(ctx, { sky, roofs: [[-1.75, 11.5, 1.75, 17.75, 3.0], [-18, 4, 5, 15.8, 11]], lamps: [[0, 16.9, 2.4, 0.05]] })); s.sound('wind', { loop: true, v: 0.7 }); ctx.flags.torch = true; pl.canRun = true; const tp = pl.torchPower; pl.torchPower = 13; s.keep(() => { pl.torchPower = tp; });
    // the swing moves although nobody sits on it; the shirt and the lamp move with the wind
    const sw = P.node('swing_y'), shirt = P.node('shirt'), SW = { a: 0.34, t: 0, on: true, w: 0 }; s.loop((dt) => { SW.t += dt; const a0 = Math.sin(SW.t * 2.29) * SW.a; if (sw) sw.rotation.z = a0; if (SW.on) { const h = Math.floor(SW.t * 2.29 / Math.PI); if (h !== SW.w) { SW.w = h; A?.play?.('swing', { at: sw, v: 0.35 + SW.a, rate: h % 2 ? 1 : 0.94 }); } } if (shirt) { shirt.rotation.x = 0.10 + 0.09 * Math.sin(SW.t * 1.7) + 0.05 * Math.sin(SW.t * 4.1); } });
    // somebody behind the only lit window upstairs
    const figure = (k, sec = 0.4) => { const a = P.fig.value; return s.tween(sec, (q) => { P.fig.value = a + (k - a) * q; }); }; P.fig.value = 0; s.keep(() => { P.fig.value = 0; });

    // ---- the axe in the wood
    const g = await ctx.assets.glb('weapons'), holder = new THREE.Object3D(), ax = P.at?.('axe') ?? s.at('axe'), set = ctx.mats.lightSet(holder, { h: 0, wrap: 0.15 }), axe = g.nodes.get('axe').clone(true); axe.traverse((o) => { if (o.isMesh) { o.material = ctx.mats.actor(o.material.name, set, { key: 'yardaxe' }); o.castShadow = true; } }); holder.add(axe); axe.position.set(0, 0, 0); axe.rotation.set(0, 0, 0); axe.scale.setScalar(1); ctx.scene.add(holder); s.keep(() => ctx.scene.remove(holder));
    // handle +y, edge +x: the edge goes into the wood, the handle comes up towards the path
    const REST = { tilt: 0, out: 0 }, base = v3(ax[0], ax[1], ax[2]), Ex = new THREE.Vector3(0.55, -0.80, -0.10).normalize(), Ey = new THREE.Vector3(-0.78, -0.58, 0.20), Ez = new THREE.Vector3(), mm = new THREE.Matrix4(), q0 = new THREE.Quaternion(), q1 = new THREE.Quaternion(), ZZ = new THREE.Vector3(); Ey.addScaledVector(Ex, -Ey.dot(Ex)).normalize(); Ez.crossVectors(Ex, Ey); q0.setFromRotationMatrix(mm.makeBasis(Ex, Ey, Ez)); ZZ.copy(Ez).negate();
    const setAxe = () => { q1.setFromAxisAngle(ZZ, REST.tilt); holder.quaternion.copy(q1).multiply(q0); const blade = new THREE.Vector3(0.085, 0.50, 0).applyQuaternion(holder.quaternion); holder.position.copy(base).sub(blade); holder.position.y += REST.out; holder.updateMatrixWorld(true); }; setAxe(); const grip = () => holder.localToWorld(new THREE.Vector3(0, -0.02, 0));

    const again = s.from === 'axe'; s.checkpoint(again ? 'axe' : 's14');
    if (!again) {
      s.put([-18.6, 10.65, 0, 270]); s.fade(1, 0); await s.wait(0.5); A?.play?.('door_shut', { at: v3(-18, 10.65, 1) }); s.fade(0, 1.1); await s.wait(0.9); A?.play?.('door_lock', { at: v3(-18, 10.65, 1), v: 0.8 }); sky.flash(0.8, { line: true, delay: 1.1 }); await s.wait(1.8); s.goal('Yard se axe lao. Uski nazar mein mat aana.'); ctx.director?.level?.(0.25);
      await s.until(() => s.isNear([-24.6, 12.3], 2.6) || s.isLooking([-24.6, 12.3, -0.6], 9, 5), 60); sky.flash(0.6, { line: false, delay: 0.7 });
    } else { s.put([-23.4, 12.1, -1.2, 285]); s.fade(1, 0); s.fade(0, 0.7); s.goal('Yard se axe lao. Uski nazar mein mat aana.', { quiet: true }); }

    // ---- three pulls. The lightning says when: the thunder follows and hides the noise
    let pulls = 0, loud = 0, cover = 0, busy = false, seen = 0, told = false; sky.auto = false; let nextF = 2.5; ctx.on?.('lightning', () => {}); const stopF = s.loop((dt) => { cover -= dt; if (pulls >= 3) return; if ((nextF -= dt) < 0) { const d = 0.9 + rand() * 0.5; sky.flash(0.85, { line: rand() < 0.6, delay: d }); s.after(d, () => { cover = 2.1; }); nextF = 5.6 + rand() * 2.4; } }); void stopF;
    const win = P.at?.('win') ?? s.at('win') ?? [-3.4, 15.8, 8.4]; void win;
    s.use(grip(), 'Kheencho', { r: 2.1, ang: 30, once: false, when: () => !busy && pulls < 3 && pl.locked === 'none', on: async () => {
      busy = true; pl.lock('look'); ctx.hands?.stand('take'); await s.wait(0.25); const quiet = cover > 0 || cover > -0.1; A?.play?.('mu_effort', { v: quiet ? 0.9 : 0.6 }); const t0 = REST.tilt; await s.tween(0.45, (k) => { REST.tilt = t0 + 0.05 * Math.sin(k * 22) * (1 - k) + 0.045 * k; setAxe(); }); A?.play?.('wood_creak', { at: grip(), v: 1.3, rate: 0.8 }); pl.shake(0.25);
      if (quiet) { pulls++; const t1 = REST.tilt, o1 = REST.out; A?.play?.('axe_wood', { at: grip(), v: 0.55, rate: 0.7 }); await s.tween(0.28, (k) => { REST.tilt = t1 + 0.10 * k; REST.out = o1 + 0.022 * k; setAxe(); }, 'out'); ctx.small?.burst?.('splinter', base, new THREE.Vector3(0, 1, 0), 8, 1.2); if (pulls === 1) ctx.ui?.notice?.('Aur zor se. Garaj ke saath.', 2.6); }
      else { loud++; A?.play?.('axe_wood', { at: grip(), v: 1.1 }); const t1 = REST.tilt; await s.tween(0.2, (k) => { REST.tilt = t1 - 0.045 * k; setAxe(); }); noise(); }
      ctx.hands?.stand('idle'); pl.lock('none'); await s.wait(0.25); busy = false;
    } }); s.after(3.5, () => { if (!told && pulls === 0) { told = true; ctx.ui?.notice?.('Garaj ke saath kheencho. Awaaz chhup jaayegi.', 4.5); } });
    async function noise() { // heard: the window lights up, somebody stands in it
      if (seen) return; seen = 1; A?.hush?.(2.2, 0.55); P.lightTo(1, 1, 0.08); A?.play?.('lamp_click', { at: v3(-11.6, 15.9, 8.2), v: 1.4 }); await s.wait(0.5); await figure(1, 0.5); ctx.director?.level?.(0.5); A?.play?.('heart', { v: 0.8 }); if (!told) { told = true; } ctx.ui?.notice?.(loud > 1 ? 'Garaj ka intezaar karo.' : 'Kisi ne suna.', 3); await s.wait(3.6); await figure(0, 1.2); await s.wait(0.8); P.lightTo(1, 0, 0.1); A?.play?.('lamp_click', { at: v3(-11.6, 15.9, 8.2), v: 1 }); seen = 0;
    }
    await s.until(() => pulls >= 3 && !busy); s.unuse('Kheencho');

    // ---- it is his. The letter in the handle, seen by lightning
    pl.lock('all'); ctx.hands && (ctx.hands.object.visible = false); const cam = ctx.camera, p0 = holder.position.clone(), qa = holder.quaternion.clone(), pp = new THREE.Vector3(), qb = new THREE.Quaternion(), F = new THREE.Vector3(), U = new THREE.Vector3(), Rr = new THREE.Vector3(); A?.play?.('axe_wood', { at: grip(), v: 0.9, rate: 0.85 }); ctx.small?.burst?.('splinter', base, new THREE.Vector3(0, 1, 0), 16, 1.8); pl.shake(0.5); SW.on = false; const a0 = SW.a; s.tween(0.5, (k) => { SW.a = a0 * (1 - k); }); pl.turnTo(base.clone().setY(base.y + 0.25), 0.9); let fol = 0; const follow = s.loop(() => { if (!fol) return; cam.getWorldDirection(F); U.set(0, 1, 0).applyQuaternion(cam.quaternion); Rr.crossVectors(F, U); /* handle upright, letter towards the eye */ const hy = U.clone().multiplyScalar(0.94).addScaledVector(Rr, 0.33).normalize(), hz = F.clone().multiplyScalar(-1).addScaledVector(hy, F.dot(hy)).normalize(), hx = new THREE.Vector3().crossVectors(hy, hz); qb.setFromRotationMatrix(mm.makeBasis(hx, hy, hz)); pp.copy(cam.position).addScaledVector(F, 0.20).addScaledVector(hy, -0.10); holder.position.lerpVectors(p0, pp, fol); holder.quaternion.slerpQuaternions(qa, qb, fol); }); void follow;
    A?.play?.('st_grass'); await s.tween(1.3, (k) => { fol = Math.max(0.001, k); }); await s.wait(0.5); sky.level = 1.0; sky.flash(1.6, { line: false, delay: 1.0 }); A?.hush?.(2.6, 0.5); await s.wait(0.75); sky.flash(1.3, { line: false, delay: 1.5 }); await s.wait(1.7); sky.level = 0.5; s.tween(0.5, (k) => { fol = 1 - 0.0 * k; }); s.fade(0, 0); await s.tween(0.35, (k) => { holder.scale.setScalar(1 - 0.0 * k); }); holder.visible = false; set.on = false; ctx.hands && (ctx.hands.object.visible = true); C.give('axe'); ctx.hands?.stand('idle'); pl.lock('none'); A?.play?.('kids_giggle_b', { at: v3(-27.4, 15.6, 0), v: 0.7 }); s.checkpoint('axe2');

    // ---- something was behind him: the plank door stands open
    const out = P.node('door_out'); await s.wait(0.6); s.door(out, 74, 2.6, { sound: 'door_creak' }); await s.until(() => s.isLooking([-18.2, 10.65, 0.9], 20, 20), 4.5); sky.flash(0.9, { line: true, delay: 1.3 }); s.goal('Peeche ke darwaze se andar jao.'); sky.auto = true; ctx.director?.level?.(0.35);
    await s.until(() => pl.pos.x > -20.4 && -pl.pos.z > 16.6, 120); P.lightTo(1, 1, 0.1); A?.play?.('lamp_click', { at: v3(-11.6, 15.9, 8.2) }); figure(1, 0.6); await s.until(() => pl.pos.x > -10.5, 60); figure(0, 0.2); P.lightTo(1, 0, 0.12);
    await s.until(() => s.isNear([0, 17], 3.4)); for (let i = 0; i < 3; i++) { P.lightTo(0, 0.2, 0.05); await s.wait(0.07 + rand() * 0.08); P.lightTo(0, 0.8, 0.06); await s.wait(0.12 + rand() * 0.2); }

    // ---- inside: the kitchen light is on. Children speak from inside the wall
    await s.use(at(0.45, 15.75, 1.05), 'Darwaza', { r: 1.9 }); P.lightTo(4, 0.55, 0.5); const bd = P.node('door_back_out'); ctx.world.solid('door_back_out', false); await s.door(bd, 96, 1.7, { sound: 'door_creak' }); await s.until(() => -pl.pos.z < 14.75 && Math.abs(pl.pos.x) < 1.4); pl.lock('look'); ctx.hands?.stand('low'); P.rain.value = 0; A?.room?.('corridor'); A?.bed?.('rain_roof', 0.8); s.door(bd, 0, 0.35, {}); await s.wait(0.33); A?.scare?.('door_shut', { v: 0.7 }); ctx.world.solid('door_back_out', true); pl.shake(0.3); await s.wait(1.2);
    for (let i = 0; i < 4; i++) { A?.play?.('key_pick', { at: v3(0.4 - i * 0.5, 13.4 - i * 0.2, 4.4), v: 0.8, rate: 0.86 + 0.08 * (i % 2) }); await s.wait(0.42); } A?.play?.('floor_creak', { at: v3(-0.6, 13, 3.4), v: 1 }); await s.wait(0.9); const wall = v3(-1.7, 13.4, 0.8); A?.hush?.(7, 0.5); pl.turnTo(wall.clone().setY(1.3), 1.3); await s.say('s14_01', { at: wall, gap: 0.5 }); await s.say('s14_02', { gap: 0.6 }); P.lightTo(4, 0.3, 0.1); await s.say('s14_03', { at: wall, gap: 0.5 });
    A?.play?.('lamp_click'); P.lightTo(4, 0, 0.04); P.lightTo(0, 0, 0.04); s.fade(1, 0.15); await s.wait(1.4); await s.card('2:15', 'Loop 3. Jhoola', 3.6); void clamp; void rad; return 's15';
  },
};
