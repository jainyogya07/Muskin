// The yard. Three ways to the car: a gate that leads back to the same yard, a wall that grows, and the hedges. A boy on the fourth swing. Then the toy behind him stands up.
import * as THREE from 'three';
import { createSky } from '../fx/sky.js';
import { createRain } from '../fx/rain.js';
import { createJhoola, seatKid } from '../fx/jhoola.js';
import { createMaze, centre, X0, Y1, P as CELL } from '../fx/maze.js';
import { plant, rise, hunt, rideSounds, RIDE } from './yardkit.js';
import { createLamps } from '../fx/headlamps.js';
import { v3, rad, rand } from '../core/space.js';
const OUT = ['highway', 'grounds', 'facade', 'highway_car'], ARCH = [20.2, -13.5];
/** what must not be walked through: fountain, trees, porch, swing frame, slide */
const ROUND = [[0, -11.6, 4.0], [17, -19, 2.0], [10.8, -23, 1.8], [-17.9, -21.3, 1.6], [-21.5, -20.6, 1.8], [-3.6, -4, 3.4], [3.6, -4, 3.4], [9.6, -11.2, 1.8], [-9.6, -11.2, 1.8], [8, -4.4, 1.8]];
export default {
  id: 's17', title: 'Teen raaste', places: [...OUT, 'hall_b'], exposure: 17, fog: { d: 0.018, c: 0x04060a }, sounds: ['s17_*', 'jhoola', 'rain_out', 'thunder', 'wind', 'swing', 'st_*', 'br_*', 'gate_iron', 'door_lock', 'door_creak', 'door_main_shut', 'mu_*', 'stone_grind', 'kids_giggle*', 'chain_*', 'heart', 'fh_scream', 'cloth'],
  async run(ctx, s) {
    const pl = ctx.player, A = ctx.audio, G = (n) => ctx.places.get(n), F = G('facade'), Y = G('grounds'), W = G('highway'), C = G('highway_car'), H = G('hall_b'), O = [F, Y, W, C], again = s.from === 'rise';
    for (const p of O) { p.wet.value = 1; p.rain.value = 1; p.setLight(0, 0.55); p.setLight(1, 0.35); p.setLight(2, 0.5); p.setLight(3, 0); } ctx.places.show('hall_b', ['door_main_l', 'door_main_r']); for (let i = 0; i < 6; i++) H.setLight(i, 0.2); F.fig.value = 0; const glow = F.node('glow_door'); if (glow) glow.visible = false; s.keep(() => { if (glow) glow.visible = true; });
    const DL = H.node('door_main_l'), DR = H.node('door_main_r'), GL = Y.node('gate_l'), GR = Y.node('gate_r'); DL.rotation.y = DR.rotation.y = GL.rotation.y = GR.rotation.y = 0; const shut = ctx.world.add({ b: [-5.1, -24.85, 5.1, -24.5], z: [-2.2, 4], id: 'gate_shut' }); ctx.world.solid('gate_back', false); ctx.world.solid('door_main', true); s.keep(() => { shut.remove(); GL.rotation.y = GR.rotation.y = 0; ctx.world.solid('gate_back', true); });
    const sky = s.fx(createSky(ctx, { places: O, level: 0.6, every: [8, 14], fog: [0.0014, 0.0019, 0.0030] })), rain = s.fx(createRain(ctx, { sky, roofs: [[-5.4, -3.05, 5.4, 0.6, 4.4], [-11.35, -30.1, -7.65, -28.5, 0.22], [ARCH[0] - 1.8, ARCH[1] - 1.2, ARCH[0] + 1.8, ARCH[1] + 1.2, 1.2]], lamps: [[-5.55, -24.7, 1.75, 0.06], [5.55, -24.7, 1.75, 0.06]] })); void rain;
    ctx.flags.torch = true; pl.torch(true); pl.canRun = true; const tp = pl.torchPower; pl.torchPower = 15; s.keep(() => { pl.torchPower = tp; ctx.scene.fog.density = 0.018; }); ctx.combat.give('axe'); A?.room?.('out'); A?.bed?.('rain_out', 1.4); s.sound('wind', { loop: true, v: 0.7 });

    const J = await createJhoola(ctx, s), M = await createMaze(ctx, s, { seed: 41, far: ctx.q.phone ? 20 : 34 }), arch = J.thing(['arch'], { h: 1.2, wrap: 0.3 }), kid = again ? null : J.kid(), F1 = J.prints({ max: 160 }), car = await plant(ctx, s, { wet: 1 }), MB = rideSounds(ctx, s, car); await J.ready(); arch.place(v3(ARCH[0], ARCH[1], -1.2), 0).show(); M.gate('in', false, true); M.group.visible = true;
    for (const y of [-1.06, 1.06]) { const w = ctx.world.add({ b: [ARCH[0] - 1.8, ARCH[1] + y - 0.22, ARCH[0] + 1.8, ARCH[1] + y + 0.22], z: [-2, 1.2] }); s.keep(() => w.remove()); } void X0; void Y1; void CELL; void centre;

    const hl = createLamps(ctx, s, { at: v3(-7.32, -29.3, -0.50), power: 1 }); void hl; // the car: ten steps behind the wall, its lamps on
    let risen = false, busy = false, music = null, K = null, H1 = null; const near = (x, y) => Math.hypot(pl.pos.x - x, -pl.pos.z - y);
    const box = () => { if (music) return; music = s.sound('mbox', { at: car.B.torso, loop: true, v: 0.9, fade: 1.2 }); ctx.director?.level?.(0.4); };

    // ---- the merry-go-round
    const wake = async () => {
      if (risen) return; risen = true; box(); if (!again) await s.wait(3.2); await s.until(() => !busy && pl.locked === 'none', 30); if (K && !s.gone) { s.gone = 1; K.free(); } s.unuse(); s.goal(null); const head = new THREE.Vector3(), far = () => Math.hypot(car.pos.x - pl.pos.x, car.pos.z - pl.pos.z); if (far() < 6.5) await s.until(() => far() > 6.5, 5);
      pl.lock('look'); let hold = true; const fz = far() > 15 ? -24 : far() > 9 ? -12 : 0; pl.turnTo(car.pos.clone().setY(1.2), 1.1); s.tween(1.4, (k) => { pl.fovAdd = fz * k; }); s.after(1.2, () => { const f = s.loop(() => { if (!hold) { f(); return; } car.at('torso', head, 0, 0.6, 0); pl.turnTo(head, 0.4); }); });
      await rise(ctx, s, car, { sky }); await s.wait(0.4); music?.stop?.(0.1); music = null; MB.on(true); await s.say('s17_05', { at: car.B.torso, gap: 0, wait: false }); await s.wait(4.6); car.ripple(); hold = false; s.tween(0.5, (k) => { pl.fovAdd = fz * (1 - k); }); s.say('s17_06', { wait: false }); await s.wait(0.5); pl.turnTo(v3(ARCH[0], ARCH[1], 0), 0.7); await s.wait(0.55); pl.lock('none'); s.checkpoint('rise'); ctx.director?.level?.(0.85); ctx.director?.scared?.(1);
      s.goal('Jhaadiyon mein chhupo.'); H1 = hunt(ctx, s, car, { pace: [2.7, 4.0], avoid: ROUND }); F1.clear(); F1.walk([[pl.pos.x, -pl.pos.z], ...path(), [ARCH[0] + 1.6, ARCH[1]]], { speed: 14, life: 40, stride: 0.6 }); ctx.ui?.notice?.(ctx.input?.mode === 'touch' ? 'Stick poora upar: bhaago.' : 'Bhaago', 3, ctx.input?.mode === 'touch' ? {} : { key: 'run' });
    };
    /** round the fountain to the hedges */
    const path = () => { const x = pl.pos.x, y = -pl.pos.z; return x > 6 ? [] : y > -9 ? [[Math.max(x, 0), -8.2], [6.4, -9.6]] : y > -19 ? [[-2, -17.6], [4.4, -16.6]] : [[4, -18.6]]; };

    if (!again) {
      s.checkpoint('s17'); s.fade(1, 0); s.put([0, -3.2, 0, 180]); K = seatKid(ctx, s, kid, Y.node('swing_3'), { a: 0.34, side: -1 }); kid.show(); ctx.world.solid('door_main', true); await s.wait(0.5); A?.play?.('door_main_shut', { at: v3(0, 0, 1.2), v: 1 }); s.fade(0, 1.0); sky.flash(0.9, { line: true, delay: 1.2 }); s.goal('Car tak pahuncho.'); await s.wait(1.4); ctx.ui?.notice?.('Gate. Deewar. Jhaadiyan.', 4.5);

      // ---- 1: the gate. No lock. On the other side stands the same house
      s.use(v3(0, -24.65, 0.05), 'Gate kholo', { r: 2.7, ang: 50 }).then(async () => {
        busy = true; pl.lock('look'); ctx.combat.drop(); ctx.hands?.stand('push'); await s.wait(0.3); A?.play?.('gate_iron', { at: v3(-1, -24.6, 0), v: 1.8 }); shut.set({ on: false }); s.after(0.5, () => { ctx.hands?.stand('idle'); ctx.combat.give('axe'); pl.lock('none'); }); s.tween(2.4, (k) => { GL.rotation.y = rad(82) * k; GR.rotation.y = -rad(76) * k; }, 'out'); const wl = ctx.world.add({ b: [-5.1, -29.4, 5.1, -29], z: [-2.2, 4] }); s.keep(() => wl.remove()); await s.until(() => -pl.pos.z < -24.9, 25) || 0;
        if (-pl.pos.z < -24.9) { const f0 = ctx.scene.fog.density; s.tween(0.9, (k) => { ctx.scene.fog.density = f0 + 0.75 * k * k; }); await s.wait(0.75); s.fade(1, 0.2, '#06080c'); await s.wait(0.25); A?.hush?.(1.6, 0.6); GL.rotation.y = GR.rotation.y = 0; shut.set({ on: true }); pl.teleport(v3(pl.pos.x * 0.4, -6.9, -1.2), 180); await s.wait(0.25); s.fade(0, 0.3); await s.tween(2.2, (k) => { ctx.scene.fog.density = f0 + 0.6 * (1 - k) ** 2; }); sky.flash(0.9, { line: true, delay: 1.1 }); await s.wait(0.6); await s.say('s17_03', { gap: 0.2 }); }
        busy = false; wake();
      });
      // ---- 2: the wall. It grows while he climbs
      const WL = [-25.2, -24.2], top = { h: 0 }, wall = await growWall(ctx, s, WL[0]); s.use(v3(WL[0], -24.45, 0.35), 'Deewar chadho', { r: 2.0, ang: 45 }).then(async () => {
        busy = true; pl.lock('all'); ctx.combat.drop(); const tq = pl.torchPower; s.tween(0.5, (k) => { pl.torchPower = tq * (1 - 0.65 * k); }); const e0 = pl.eye.clone(), E = e0.clone(), st = pl.pos.clone(); pl.hidden = { eye: E }; const off = () => { pl.hidden = null; }; s.keep(off); const g0 = -1.2; let y = 0; await s.tween(0.6, (k) => { E.x = e0.x + (WL[0] - e0.x) * k; E.z = e0.z + (-WL[1] - 0.42 + 0.0 - e0.z) * k; }); pl.turnTo(v3(WL[0], -24.6, 1.6), 0.5); ctx.hands?.stand('push'); await s.wait(0.4); const peak = v3(WL[0], -24.6, 0);
        for (let i = 0; i < 4; i++) { A?.play?.('mu_effort', { v: 0.8 }); A?.play?.('cloth'); ctx.hands?.jolt?.(0, 0.06, 0.03); const a = y, b = [0.75, 1.35, 1.75, 1.95][i], h0 = top.h, h1 = [0, 0.9, 2.6, 5.2][i]; if (h1 > h0) { s.sound('stone_grind', { at: v3(WL[0], -24.5, 1.5), v: 1.2 }); pl.shake(0.25); } await s.tween(0.7, (k) => { E.y = e0.y + a + (b - a) * k + 0.05 * Math.sin(k * Math.PI); top.h = h0 + (h1 - h0) * k; wall.rise(top.h); peak.y = -0.2 + top.h * 0.9 + 1.0; pl.turnTo(peak, 0.25); }); y = b; if (i === 1) s.say('s17_04', { wait: false }); await s.wait(0.55); }
        sky.flash(1, { line: true, delay: 0.6 }); await s.wait(0.5); A?.play?.('br_gasp'); ctx.hands?.stand('idle'); const yy = E.y; await s.tween(0.42, (k) => { E.y = yy + (st.y + 0.75 - yy) * k * k; E.z = -WL[1] - 0.42 - 0.75 * k; }, (k) => k); A?.play?.('mud_fall'); pl.shake(0.7); pl.kick(0.2, 0); const y2 = E.y; await s.wait(0.7); s.tween(0.8, (k) => { pl.torchPower = tq * (0.35 + 0.65 * k); }); await s.tween(0.8, (k) => { E.y = y2 + (st.y + 1.65 - y2) * k; }); pl.pos.set(E.x, st.y, E.z); off(); ctx.combat.give('axe'); pl.lock('none'); busy = false; wake();
      });
      // ---- the boy
      s.loop(() => { if (s.gone || !K) return false; const d = K.dist ?? 99; if (K.front && d < 4.5 && !s.isLooking(kid.root, 40, 60)) { s.gone = 1; } if (s.gone && K.on) { K.free(); s.unuse('Dhakka do'); A?.play?.('kids_giggle', { at: v3(-9.9, -17, 0), v: 0.7 }); } });
      (async () => {
        await s.until(() => (near(-9.88, -17) < 9.5 || s.time > 16) && !busy); if (s.gone || risen) return; await s.say('s17_01', { at: kid.head, gap: 0.3 }); if (s.gone || risen) return; let n = 0;
        await s.use(kid.root, 'Dhakka do', { r: 2.0, ang: 45, when: () => !s.gone && !risen && !K.front, once: true }); busy = true; pl.lock('all'); ctx.combat.drop(); const bk = K.side > 0 ? 1.18 : -1.18, p0 = pl.pos.clone(), sw = Y.node('swing_3'), bp = new THREE.Vector3(-9.88, pl.pos.y, 17 + bk); s.tween(0.7, (k) => { pl.pos.lerpVectors(p0, bp, k); }); pl.turnTo(v3(-9.88, -17, -0.05), 0.7); await s.wait(0.6); await s.until(() => { const q = Math.sin(sw.rotation.x) * 2 * -Math.sign(bk); return q < -0.1; }, 2.2); ctx.hands?.stand('push'); await s.wait(0.3);
        const shove = () => { K.push = Math.min(0.40, K.push + 0.17); A?.play?.('swing', { at: kid.root, v: 2 }); ctx.hands?.jolt?.(0, 0.02, 0.07); n++; }; shove(); await s.wait(1.2); A?.play?.('kids_giggle', { at: kid.head, v: 1.1 }); shove(); await s.wait(0.5); await s.say('s17_02', { at: kid.head, gap: 0.1, wait: false }); await s.wait(1.2); shove(); await s.wait(0.4); ctx.hands?.stand('idle'); ctx.flags.pushed = 1; await s.wait(1.4); ctx.combat.give('axe'); pl.lock('none'); busy = false;
        F1.walk([[-8.4, -17.4], [-3.4, -17.8], [4.6, -16.8], [12, -14.0], [ARCH[0] + 1.6, ARCH[1]]], { speed: 6, life: 60, stride: 0.55 }); s.goal('Pairon ke nishaan.'); s.until(() => !s.isLooking(kid.root, 45, 60), 12).then(() => { if (!s.gone) { s.gone = 1; K.free(); } }); await s.wait(5.5); if (!risen) wake();
      })();
      s.until(() => near(-9.88, -17) < 11).then(() => s.until(() => near(-9.88, -17) > 17)).then(() => { if (!ctx.flags.pushed && !s.gone) s.gone = 1; });
      s.until(() => pl.pos.x > 9 && !busy).then(() => { if (!risen) wake(); });
    } else { s.put([-1.5, -6.6, -1.2, 200]); car.toy = false; s.gone = 1; s.fade(1, 0); s.fade(0, 0.5); car.stand = 1; car.away = car.awayTo = 0; car.heads = car.headsTo = 1; car.open = car.openTo = 1; car.wall?.remove(); car.look = null; car.place(v3(RIDE[0] + 1, RIDE[1], RIDE[2]), rad(20)).show(); risen = true; MB.on(true); await s.wait(0.5); s.goal('Jhaadiyon mein chhupo.'); H1 = hunt(ctx, s, car, { pace: [2.7, 4.0], avoid: ROUND }); F1.walk([[-1.5, -6.6], [2, -8.2], [6.4, -9.6], [ARCH[0] + 1.6, ARCH[1]]], { speed: 14, life: 40, stride: 0.6 }); }

    // ---- into the leaves
    await s.until(() => risen && H1 && pl.pos.x > ARCH[0] - 0.6 && near(...ARCH) < 1.9 && !ctx.dying); H1.stop(); pl.lock('look'); s.fade(1, 0.35); A?.play?.('hedge_move', { v: 1 }); await s.wait(0.5); void rand; return 's19';
  },
};

/** a piece of the wall that can get higher than it is */
async function growWall(ctx, s, x) {
  const { mats, scene } = ctx, hold = new THREE.Object3D(); hold.position.copy(v3(x, -23.4, 0.5)); scene.add(hold); const set = mats.lightSet(hold, { h: 0.4, wrap: 0.1 }), W = 7.2, HT = 9, g = new THREE.BoxGeometry(W, HT, 0.62, 1, 12, 1), uv = g.attributes.uv, ps = g.attributes.position; for (let i = 0; i < uv.count; i++) uv.setXY(i, (ps.getX(i) + ps.getZ(i)) / 1.6, -ps.getY(i) / 1.6); const c = new Float32Array(ps.count * 4).fill(0.72); g.setAttribute('color', new THREE.BufferAttribute(c, 4));
  const m = mats.actor('ashlar', set, { key: 'growwall' }), cap = mats.actor('stonecut', set, { key: 'growcap' }), a = new THREE.Mesh(g, m), g2 = new THREE.BoxGeometry(W + 0.12, 0.16, 0.86), b = new THREE.Mesh(g2, cap); await Promise.all([m.userData.ready, cap.userData.ready]); const o = new THREE.Group(); o.add(a, b); a.position.y = -HT / 2; b.position.y = 0.06; o.position.copy(v3(x, -24.72, 1.13)); o.visible = false; a.receiveShadow = b.receiveShadow = true; scene.add(o); set.on = false; s.keep(() => { scene.remove(o, hold); g.dispose(); g2.dispose(); set.dispose(); });
  return { rise(h) { o.visible = set.on = h > 0.001; o.position.y = 1.13 + h; } };
}
