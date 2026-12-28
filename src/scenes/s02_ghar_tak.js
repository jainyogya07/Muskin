// Ghar tak: out of the car, through the gate, past the fourth swing, up to a door that opens by itself. Five hundred rupees on a silver plate.
import * as THREE from 'three';
import { createSky } from '../fx/sky.js';
import { createRain } from '../fx/rain.js';
import { createSteam } from '../fx/steam.js';
import { paper, card, money } from '../fx/papers.js';
import { look } from './roomkit.js';
import { v3, rad, rand } from '../core/space.js';
const OUT = ['highway', 'grounds', 'facade', 'highway_car'];
export default {
  id: 's02', title: 'Ghar tak', places: [...OUT, 'hall_a'], exposure: 17, fog: { d: 0.016, c: 0x04060a }, sounds: ['s02_*', 'rain_out', 'rain_far', 'rain_roof', 'thunder', 'wind', 'swing', 'drip', 'st_*', 'br_*', 'car_door', 'gate_iron', 'door_main_open', 'door_main_shut', 'door_lock', 'door_creak', 'handle', 'bed_hall', 'plate', 'paper', 'card_flip', 'notes_money', 'cloth', 'heart', 'lamp_click', 'torch_click', 'kids_giggle', 'chain_*', 'wood_creak', 'floor_creak', 'clock_tick'],
  async run(ctx, s) {
    const pl = ctx.player, A = ctx.audio, G = (n) => ctx.places.get(n), F = G('facade'), Y = G('grounds'), W = G('highway'), C = G('highway_car'), H = G('hall_a'), O = [F, Y, W, C], touch = ctx.input?.mode === 'touch' || (ctx.q.phone && !ctx.input?.mode), door = s.from === 'door', hall = s.from === 'hall';
    for (const P of O) { P.wet.value = 1; P.rain.value = 1; P.setLight(0, 0.85); P.setLight(1, 0.9); P.setLight(2, 0.5); P.setLight(3, 0); } for (let i = 0; i < 4; i++) H.setLight(i, 1); H.setLight(5, 0.5); ctx.places.show('hall_a', hall ? true : ['door_main_l', 'door_main_r']); const pg = C.node('glass_out'); if (pg) pg.visible = true; F.fig.value = 0;
    const DL = H.node('door_main_l'), DR = H.node('door_main_r'), GL = Y.node('gate_l'), GR = Y.node('gate_r'), glow = F.node('glow_door'); DL.rotation.y = DR.rotation.y = 0; GL.rotation.y = GR.rotation.y = 0; s.keep(() => { DL.rotation.y = DR.rotation.y = 0; GL.rotation.y = GR.rotation.y = 0; ctx.world.solid('door_main', true); ctx.world.solid('gate_back', true); if (glow) glow.visible = true; }); ctx.world.solid('gate_back', false); ctx.world.solid('door_main', true); const shut = ctx.world.add({ b: [-5.1, -24.85, 5.1, -24.5], z: [-2.2, 4], id: 'gate_shut' }); s.keep(() => shut.remove());
    const out = async (go) => { ctx.places.only('hall_a'); sky.auto = false; rain.amount = 0; sky.mesh.visible = false; rain.streaks.visible = rain.splash.visible = false; ctx.scene.fog.density = 0.014; sky.update = () => {}; ctx.scene.fog.color.setRGB(0.0004, 0.0004, 0.0004); ctx.scene.background.set(0x000000); if (pl.torchOn && go) { A?.play?.('torch_click'); pl.torch(false); } };
    const sky = s.fx(createSky(ctx, { places: O, level: 0.55, every: [9, 17], fog: [0.0014, 0.0019, 0.0030] })), rain = s.fx(createRain(ctx, { sky, roofs: [[-5.4, -3.05, 5.4, 0.6, 4.4], [-11.35, -30.1, -7.65, -28.5, 0.22], [-3, 0, 3, 16, 8]], lamps: [[-5.55, -24.7, 1.75, 0.07], [5.55, -24.7, 1.75, 0.07], [-5, -5.6, -0.15, 0.05], [5, -5.6, -0.15, 0.05]] }));
    ctx.flags.torch = true; pl.canRun = true; const tp = pl.torchPower; pl.torchPower = 15; s.keep(() => { pl.torchPower = tp; });

    if (!hall) {
      A?.room?.('out'); A?.bed?.('rain_out', 1.4); const wind = s.sound('wind', { loop: true, v: 0.55 }); void wind;
      // the fourth swing
      const sw = Y.node('swing_3'), SW = { t: 0, a: 0.38, h: 0, on: true }, seat = v3(-9.88, -17, -0.72); s.loop((dt) => { if (!SW.on) return; SW.t += dt; if (sw) sw.rotation.x = Math.sin(SW.t * 2.02) * SW.a; const h = Math.floor(SW.t * 2.02 / Math.PI); if (h !== SW.h) { SW.h = h; A?.play?.('swing', { at: sw, v: 1.5, rate: h % 2 ? 1 : 0.94 }); } }); const steam = s.fx(createSteam(ctx, seat)); steam.sky = sky;
      const stopSwing = async () => { if (!SW.on) return; SW.on = false; const a = sw.rotation.x; A?.play?.('chain_drag', { at: sw, v: 0.35, rate: 1.4 }); await s.tween(0.16, (k) => { sw.rotation.x = a * (1 - k); }, 'out'); A?.hush?.(3.2, 0.45); ctx.director?.level?.(0.35); steam.on(1); };

      if (!door) {
        s.checkpoint('s02'); s.fade(1, 0); const sp = C.at('door_side') ?? [-9.4, -30.9, -1.2]; s.put([sp[0], sp[1], -1.2, 52]); await s.wait(0.9); A?.play?.('car_door', { v: 1 }); await s.wait(0.5); s.fade(0, 1.2); await s.wait(1.0); s.goal('Baarish se bacho.'); sky.flash(0.8, { line: true, delay: 1.3 });
        (async () => { const p0 = pl.pos.clone(); await s.wait(4.2); if (pl.pos.distanceTo(p0) < 0.8) ctx.ui?.notice?.(touch ? 'Baayein angoothe se chalo, daayein se dekho.' : 'W A S D se chalo, mouse se dekho.', 4.5); await s.until(() => pl.pos.distanceTo(p0) > 2.2); await s.wait(2.6); if (!pl.torchOn) ctx.ui?.notice?.(touch ? 'Torch ka button dabao.' : 'Torch', 4, touch ? {} : { key: 'torch' }); await s.until(() => pl.torchOn, 30); await s.wait(3); if (pl.state !== 'run') ctx.ui?.notice?.(touch ? 'Stick poora upar: bhaago.' : 'Bhaago', 3.5, touch ? {} : { key: 'run' }); })();
        // ---- the gate
        await s.use(v3(0, -24.65, 0.05), 'Gate kholo', { r: 2.7, ang: 50 }); pl.lock('look'); ctx.hands?.stand('push'); await s.wait(0.3); A?.play?.('gate_iron', { at: v3(-1, -24.6, 0), v: 1.8 }); pl.shake(0.1); await s.wait(0.25); shut.set({ on: false }); s.after(0.5, () => { ctx.hands?.stand('idle'); pl.lock('none'); }); A?.play?.('gate_iron', { at: v3(3, -24.6, 0), v: 1.2, delay: 0.5, rate: 0.9 }); s.tween(3.0, (k) => { GL.rotation.y = rad(82) * k; GR.rotation.y = -rad(76) * k; }, 'out'); const seg = [[-5.08, -24.64, -4.4, -19.8], [5.08, -24.64, 3.9, -19.9]].map((q) => ctx.world.add({ s: q, t: 0.1, z: [-2.2, 4] })); s.keep(() => seg.forEach((q) => q.remove()));
        // it closes again behind him
        s.until(() => -pl.pos.z > -18.4).then(async () => { ctx.world.solid('gate_back', true); shut.set({ on: true }); seg.forEach((q) => q.set({ on: false })); const a = GL.rotation.y, b = GR.rotation.y; A?.play?.('gate_iron', { at: v3(-1, -24.6, 0), v: 1.6, rate: 0.86 }); await s.tween(1.9, (k) => { GL.rotation.y = a * (1 - k); GR.rotation.y = b * (1 - k); }, 'in'); A?.play?.('door_lock', { at: v3(0, -24.6, 0), v: 2.2 }); pl.shake(0.12); sky.flash(0.7, { line: false, delay: 0.8 }); });
        // ---- the swing stops when he is beside it
        const near = () => Math.hypot(pl.pos.x + 9.88, -pl.pos.z + 17); await s.until(() => near() < 3.3 || (-pl.pos.z > -16.6 && near() < 13)); await stopSwing();
        s.use(seat, 'Jhoola chhuo', { r: 1.9, ang: 34 }).then(async () => { pl.lock('look'); ctx.hands?.stand('take'); await s.wait(0.7); A?.play?.('chain_drag', { at: sw, v: 0.25, rate: 1.5 }); ctx.ui?.notice?.('Seat garam hai.', 3); A?.play?.('br_gasp', { v: 0.6 }); await s.wait(1.0); ctx.hands?.stand('idle'); pl.lock('none'); });
        await s.until(() => -pl.pos.z > -5.0 && Math.abs(pl.pos.x) < 5.3);
      } else { SW.on = false; sw.rotation.x = 0; s.put([0, -3.0, 0, 0]); s.fade(1, 0); s.fade(0, 0.8); }

      // ---- the porch: dry at last
      s.checkpoint('door'); s.unuse('Jhoola chhuo'); if (glow) glow.visible = true; await s.use(v3(0, -0.45, 1.35), 'Awaaz do', { r: 2.6, ang: 40 }); pl.lock('look'); await s.say('s02_01', { gap: 0.6 }); await s.wait(1.6); sky.flash(0.9, { line: true, delay: 1.1 }); await s.wait(0.7); ctx.places.show('hall_a', true); A?.play?.('door_lock', { at: v3(0, -0.2, 1.1), v: 1.6 }); await s.wait(1.1); A?.hush?.(2.4, 0.5);
      if (glow) glow.visible = false; A?.play?.('door_main_open', { at: v3(0, -0.1, 1.2), v: 1.2 }); ctx.world.solid('door_main', false); F.lightTo(0, 1.25, 2.4); s.tween(3.4, (k) => { DL.rotation.y = rad(94) * k; DR.rotation.y = -rad(94) * k; }); await s.wait(1.6); pl.lock('none'); s.goal('Andar jao.', { quiet: true }); await s.until(() => -pl.pos.z > 1.7 && Math.abs(pl.pos.x) < 1.9);
      // it shuts behind him
      pl.lock('look'); s.tween(0.9, (k) => { DL.rotation.y = rad(94) * (1 - k); DR.rotation.y = -rad(94) * (1 - k); }, 'in'); await s.wait(0.86); A?.play?.('door_main_shut', { at: v3(0, 0, 1.2), v: 1 }); pl.shake(0.25); ctx.world.solid('door_main', true); await out(true); A?.room?.('hall'); A?.bed?.('bed_hall', 1.6); const far = s.sound('rain_far', { loop: true, v: 0.5 }); void far; pl.lock('none');
    } else { s.put([0, 1.9, 0, 0]); await out(); A?.room?.('hall'); A?.bed?.('bed_hall', 1); s.sound('rain_far', { loop: true, v: 0.5 }); s.fade(1, 0); s.fade(0, 0.8); }
    s.checkpoint('hall'); pl.canRun = false; s.keep(() => { pl.canRun = true; });

    // ---- the plate
    const p0 = H.at('plate') ?? [1.66, 1.15, 0.86], cd = paper(ctx, 0.150, 0.100, card('Mehmaan apni', 'marzi se dein.'), { seed: 4, curl: 0.002, rough: 0.6, back: card('Shukriya.', 'Ab aap mehmaan hain.') }); s.keep(cd); cd.at(p0[0] + 0.02, p0[1] + 0.20, p0[2] + 0.052, 90); cd.mesh.rotation.order = 'YXZ'; cd.mesh.rotation.x = rad(66); const nt = paper(ctx, 0.156, 0.066, money, { seed: 7, curl: 0.010 }); s.keep(nt); nt.mesh.visible = false; nt.at(p0[0], p0[1], p0[2] + 0.018, 78);
    await s.wait(0.7); await s.say('s02_02', { gap: 0.3 }); s.goal('Plate mein kiraya rakho.'); await s.use(v3(p0[0], p0[1] + 0.1, p0[2] + 0.03), 'Card padho', { r: 1.9, ang: 30 }); A?.play?.('paper'); await look(ctx, s, cd, { sec: 2.0, dist: 0.20 });
    await s.use(v3(p0[0], p0[1], p0[2]), 'Paise rakho', { r: 1.9, ang: 32 }); pl.lock('look'); ctx.hands?.stand('take'); A?.play?.('notes_money', { v: 2 }); await s.wait(0.55); nt.mesh.visible = true; nt.set.fresh = true; A?.play?.('plate', { at: v3(...p0), v: 0.5 }); await s.wait(0.35); ctx.hands?.stand('idle'); await s.say('s02_03', { gap: 0.9 });
    // nobody touches the card: he leans in, and it turns over by itself
    pl.lock('all'); if (ctx.hands?.object) ctx.hands.object.visible = false; const c0 = [p0[0] + 0.02, p0[1] + 0.20, p0[2] + 0.060], e0 = pl.eye, h0 = [e0.x, -e0.z, e0.y], dv = [h0[0] - c0[0], h0[1] - c0[1], h0[2] - c0[2]], dl = Math.hypot(...dv), q = 0.46 / dl, near = [c0[0] + dv[0] * q, c0[1] + dv[1] * q, c0[2] + dv[2] * q], look0 = [h0[0] + pl.fwd.x * dl, h0[1] - pl.fwd.z * dl, h0[2] + pl.fwd.y * dl], fv = ctx.camera.fov, tw = pl.torchPower; pl.turnTo(v3(...c0), 0.7);
    A?.hush?.(4.2, 0.3); s.tween(1.0, (k) => { pl.torchPower = tw + (1.6 - tw) * k; }); s.keep(() => { if (ctx.hands?.object) ctx.hands.object.visible = true; }); await s.cam([{ p: h0, to: look0, fov: fv, t: 0 }, { p: near, to: c0, fov: 40, t: 1.5 }], { hand: 0.25 }); await s.wait(0.9);
    A?.play?.('card_flip', { at: v3(...p0), v: 1.6 }); const y0 = cd.mesh.position.y; await s.tween(0.46, (k) => { cd.mesh.rotation.z = Math.PI * k; cd.mesh.position.y = y0 + 0.06 * Math.sin(k * Math.PI); }); A?.play?.('paper', { at: v3(...p0), v: 0.7 }); await s.say('s02_04', { gap: 1.1 }); A?.play?.('heart', { v: 0.6 });
    s.tween(0.8, (k) => { pl.torchPower = 1.6 + (tw - 1.6) * k; }); await s.cam([{ p: near, to: c0, fov: 40, t: 0 }, { p: h0, to: c0, fov: fv, t: 0.8 }], { hand: 0.2 }); s.camOff(); if (ctx.hands?.object) ctx.hands.object.visible = true;
    // ---- one door stands open
    const bd = H.node('door_bed'); s.goal('So jao.'); pl.lock('none'); await s.wait(0.6); s.keep(() => { bd.rotation.y = 0; }); await s.door(bd, 28, 2.4, { sound: 'door_creak' }); ctx.ui?.notice?.('Baayein taraf ka kamra.', 3.2); await s.use(v3(-1.95, 2.75, 1.1), 'Andar jao', { r: 1.8, ang: 45 }); s.fade(1, 0.8); await s.wait(1.0); void THREE; void rand; return 's03';
  },
};
