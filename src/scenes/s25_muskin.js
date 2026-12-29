// Loop 4, Aaine wala Muskin: the glass bursts and he climbs out. The axe stays in there. He fights exactly as Muskin has fought all these nights: every blow comes back as the same blow.
// There is one thing he does not know: hands that hang down.
import * as THREE from 'three';
import { dressStudio, cloakDoor, hallWool, studioWool, STUDIO_SOUNDS } from './studiokit.js';
import { createGuest } from '../actors/guest.js';
import { FIST, newPose, mixPose, EASES } from '../actors/hands.js';
import { createMirror, glare } from '../fx/mirror.js';
import { createSheet } from '../fx/sheet.js';
import { createThings } from '../fx/props.js';
import { createCracks, createRain } from '../fx/glassman.js';
import { HITS, ARROW } from './s24_aaina.js';
import { v3, rad, damp, clamp, noise, yawTo, wrap } from '../core/space.js';

const LAG = 0.12, BOX = { x0: -8.35, x1: -3.2, z0: -14.2, z1: -10.95 };
export default {
  id: 's25', title: 'Aaine wala Muskin', places: ['hall_b', 'studio'], show: ['studio'], exposure: 17, fog: { d: 0.012, c: 0x010102 }, sounds: [...STUDIO_SOUNDS, 's25_*', 'mir_*', 'score_low', 'score_near', 'score_fight_a', 'punch_*', 'hurt_body', 'body_wall', 'shove', 'block', 'parry', 'axe_wood', 'rain_roof', 'lamp_click', 'key_pick'],
  async run(ctx, s) {
    const pl = ctx.player, A = ctx.audio, K = ctx.combat, again = s.from === 'mukke', S = dressStudio(ctx, s, { lamp: 0, sky: 0.34, moon: 0.62, bed: false }), D = cloakDoor(ctx, s, S), sheet = await createSheet(ctx), m = S.P.meta.mirror, face = (z = 1.52) => v3(m.c[0], m.c[1], z);
    const g = await createGuest(ctx, 'aaina'); s.keep(() => g.dispose()); const M = createMirror(ctx, { c: v3(...m.c), n: v3(...m.n), w: m.w, h: m.h }); s.fx(M); s.fx(sheet); await sheet.ready(); sheet.jump(); M.crack(HITS, { arrow: ARROW }); M.run(1.9, 0.10); M.aim(1); const rain = createRain(ctx, g); s.fx(rain); await rain.ready(); const T = await createThings(ctx, s, 'weapons'), axe = T.thing('axe', { h: 0.3 }), axeAt = v3(0, 0, 0); await T.ready(); const Ck = createCracks(g);
    A?.room?.('hall'); s.sound('rain_roof', { at: v3(-6, 14.4, 3.2), loop: true, v: 0.5 }); S.lay(3); ctx.flags.torch = true; K.drop(); D.real(true); D.set(0); ctx.guest = g; s.keep(() => { ctx.guest = null; pl.hidden = null; pl.roll = 0; pl.fovAdd = 0; K.deathText = null; K.state.safe = false; }); K.deathText = 'Wo wahi karta hai, jo tu karta hai.'; studioWool(ctx, s);
    let lampK = 0, flick = 0; s.loop((dt) => { flick = Math.max(0, flick - dt); S.P.setLight(0, 0.36 * lampK * (0.95 + 0.05 * noise(s.time * 11)) * (flick > 0 ? 0.35 + 0.65 * (noise(s.time * 37) > 0 ? 1 : 0) : 1)); });
    // his phone lies on the floor and lights them from below
    const phone = floorPhone(ctx, s, v3(-5.05, 11.22, 0), v3(-7.9, 12.95, 1.45)); s.keep(() => { pl.beam = null; });
    // glass under every step
    { let run = 0; const p = pl.pos.clone(); s.loop(() => { run += Math.hypot(pl.pos.x - p.x, pl.pos.z - p.z); p.copy(pl.pos); if (run > 0.72) { run = 0; if (pl.pos.x < -5.4 && Math.abs(pl.pos.z + 12.6) < 1.5) A?.play?.('mir_step', { v: 0.45 }); } }); }
    g.onStep = () => A?.play?.('mir_step', { at: g.pos, v: 0.9 }); s.loop((dt) => { g.update(dt, eyes ?? pl.eye); Ck.update(dt); }); let eyes = null;

    // ---- out of the frame
    g.place(v3(-8.86, 12.62, 0), rad(90)); g.solid = false; g.show(); g.pose = g.from = 'dStand'; rain.prep(true); s.fade(1, 0); s.put([-5.6, 12.55, 0, 270]); pl.torch(true); M.on = true; M.mesh.visible = true; await s.wait(0.1); rain.prep(false); s.checkpoint('mukke');
    if (!again) {
      const e = v3(-5.75, 12.55, 0.34); pl.lock('all'); pl.hidden = { eye: e }; pl.pitch = 0.20; pl.roll = -0.42; pl.torch(false); s.after(1.15, () => { phone.on(true, 0.6); A?.play?.('mir_flick', { at: phone.at, v: 1 }); }); M.burst({ power: 1.15, keep: 0.42 }); M.bits.t = 0.10; g.root.visible = false; Ck.all(g.rig.world('chest', v3(0, 0, 0))); Ck.whole = 1.9; s.fade(0, 0.35); pl.shake(1); A?.play?.('body_wall', { v: 0.9 }); s.after(0.25, () => A?.play?.('br_gasp', { v: 0.9, bus: 'voice' })); s.after(0.9, () => A?.play?.('mu_hurt', { v: 0.7, bus: 'voice' }));
      // in the dark something steps over the lower edge. Lightning shows who
      await s.wait(1.9); A?.play?.('mir_step', { at: face(0.1), v: 1 }); await s.wait(0.9); g.root.visible = true; g.walkTo(v3(-7.55, 12.62, 0), 0.62); await s.wait(0.55); S.night.flash(1); A?.hush?.(3, 0.5); await s.wait(1.5);
      lampK = 1; flick = 0.7; A?.play?.('lamp_click', { at: v3(-5.2, 11, 2.4), v: 0.8 }); await s.wait(0.5);
      // he has hands. He looks at them as at something that was lent to him
      const RH = hand('R'), LH = hand('L'), look = v3(0, 0, 0); g.hand.R = RH; g.hand.L = LH; g.to('dHands', 0.9); let turn = 0, open = 1; const stopH = s.loop((dt, t) => { const f = fwd(g.yaw, F1), r = right(g.yaw, R1); for (const [h, q] of [[RH, 1], [LH, -1]]) { h.p.copy(g.pos).addScaledVector(f, 0.36).addScaledVector(r, 0.13 * q); h.p.y += 1.26 + 0.012 * noise(t * 1.3 + q); const a = turn * Math.PI + q * 0.12; h.f.copy(f).multiplyScalar(0.55).addScaledVector(r, -0.12 * q); h.f.y = 0.80; h.f.normalize(); h.n.copy(f).multiplyScalar(-Math.cos(a)).addScaledVector(r, -Math.sin(a) * q); h.n.y = 0.35 * Math.cos(a); h.n.normalize(); h.g = 0.12 + 0.88 * (1 - open) + 0.06 * noise(t * 2 + q * 5); h.k = damp(h.k, 1, 4, dt); } look.copy(RH.p).add(LH.p).multiplyScalar(0.5); });
      eyes = look; s.focus(g.pos.clone().setY(1.4), 0.6); await s.wait(1.3); Ck.all(g.rig.world('handR', v3(0, 0, 0))); A?.play?.('mir_heal', { at: g.pos, v: 1.3 }); s.after(0.9, () => A?.play?.('mir_heal', { at: g.pos, v: 1 })); s.after(1.7, () => A?.play?.('mir_heal', { at: g.pos, v: 0.8 })); s.tween(2.7, (k) => { Ck.whole = 1.35 * (1 - k); }, 'linear'); await s.wait(0.5); await s.tween(1.1, (k) => { turn = k; }); await s.wait(0.35); await s.tween(0.8, (k) => { turn = 1 - k; }); A?.play?.('gu_joint', { at: g.pos, v: 0.25 }); await s.tween(0.35, (k) => { open = 1 - k; }, 'in'); A?.play?.('squeeze', { at: g.pos, v: 0.6 }); await s.wait(0.45);
      eyes = null; g.to('dStand', 0.5); s.tween(0.8, (k) => { g.smile = 0.75 * k; }); await s.wait(0.6); talk(2.9); s.say('s25_01', { at: g.root, wait: false }); await s.wait(1.3);
      // Muskin gets up, his own hands are all he has left
      A?.play?.('cloth', { v: 0.8 }); A?.play?.('mu_effort', { v: 0.6, bus: 'voice' }); s.tween(0.7, () => { RH.k *= 0.93; LH.k *= 0.93; }).then(() => { stopH(); g.hand.R = g.hand.L = null; }); await s.tween(1.5, (k) => { e.set(-5.75 - 0.05 * k, 0.34 + 1.31 * k, -12.55); pl.pitch = 0.20 * (1 - k); pl.roll = -0.42 * (1 - k) + 0.07 * Math.sin(k * 6); }); pl.roll = 0; s.put([-5.8, 12.55, 0, 270]); pl.hidden = null; pl.height = 1.65; s.focus(null);
    } else { pl.torch(false); phone.on(true, 0); M.burst({ power: 1.15, keep: 0.42 }); M.bits.t = 4; lampK = 1; s.put([-4.9, 12.6, 0, 270]); g.place(v3(-7.4, 12.6, 0), rad(90)); s.fade(0, 0.7); g.smile = 0.6; }

    // ---- the fight: he does what Muskin does, an eighth of a second later, and between two blows he does what Muskin did last
    pl.lock('none'); K.begin({ weapon: null }); K.state.safe = true; s.goal('Aaine wale ko roko.', { quiet: true }); A?.music?.(['score_near', 'score_fight_a'], { sec: 2.5, v: [0.5, 0] }); ctx.director?.level?.(0.4); g.to('dFight', 0.5);
    const Q = Array.from({ length: 96 }, () => ({ t: -1, vx: 0, vz: 0, p: newPose() })), pa = newPose(), pb = newPose(), cur = newPose(), H = { L: hand('L'), R: hand('R') }, tw = [['dTwL', 0], ['dTwR', 0]], drive = { pos: g.pos.clone(), yaw: g.yaw, speed: 0 }, EY = v3(0, 0, 0), U = v3(0, 0, 0), last = pl.pos.clone(); g.hand.L = H.L; g.hand.R = H.R; g.extra = tw; g.drive = drive; g.solid = true;
    let qi = 0, own = null, ownK = 0, tok = 0, busy = null, cd = 1.7, trades = 0, met = false, calm = 0, down = false, stop = false, dead = false, step = 0, open = 0, clock = 0, handsK = 0, told = 0; const dist = () => Math.hypot(pl.pos.x - g.pos.x, pl.pos.z - g.pos.z), snd = (id, o) => A?.play?.(id, { at: g.pos, ...o });
    s.loop((dt) => {
      if (dead) return; clock += dt; const c = Q[qi = (qi + 1) % 96]; c.t = clock; c.vx = clamp((pl.pos.x - last.x) / Math.max(dt, 1e-3), -5, 5); c.vz = clamp((pl.pos.z - last.z) / Math.max(dt, 1e-3), -5, 5); last.copy(pl.pos); if (ctx.hands?.cur) mixPose(ctx.hands.cur, ctx.hands.cur, 0, c.p);
      let b = qi; for (let k = 0; k < 95; k++) { const j = (qi - k + 96) % 96; if (Q[j].t < 0) break; b = j; if (Q[j].t <= clock - LAG) break; } const P = Q[b]; drive.pos.copy(g.pos);
      U.set(pl.pos.x - g.pos.x, 0, pl.pos.z - g.pos.z); const d = U.length(); U.multiplyScalar(1 / Math.max(d, 1e-3));
      if (!stop) { // he comes when Muskin comes, he goes when Muskin goes, and to the same side
        const f = -(P.vx * U.x + P.vz * U.z), sx = -U.z, sz = U.x, sd = P.vx * sx + P.vz * sz; let w = d > 1.0 || f < 0 ? f : 0; if (d < 0.90) w = -(0.90 - d) * 7; else if (step > 0 && d > 1.02) w = Math.max(w, 1.75); else if (d > 2.7) w = Math.max(w, 1.0); if (open > 0) w = -0.35; drive.pos.x += (U.x * w + sx * sd) * dt; drive.pos.z += (U.z * w + sz * sd) * dt; drive.speed = Math.hypot(w, sd);
      } else drive.speed = 0; step -= dt; open -= dt;
      drive.pos.x = clamp(drive.pos.x, BOX.x0, BOX.x1); drive.pos.z = clamp(drive.pos.z, BOX.z0, BOX.z1); if (d < 0.72) pl.push(v3(0, 0, 0).set(U.x, 0, U.z).multiplyScalar(Math.min(0.72 - d, 0.05))); drive.yaw = wrap(g.yaw + clamp(wrap(yawTo(g.pos, pl.pos) - g.yaw) * 9, -7, 7) * dt);
      // hands: the picture of Muskin's own, or a blow of his own
      mixPose(P.p, P.p, 0, pa); if (own) { own.t += dt; const L = own.keys; let i = 0; while (i < L.length - 1 && own.t >= L[i][0]) i++; const a = i ? L[i - 1] : [0, own.from], z = L[i]; mixPose(FIST[a[1]] ?? a[1], FIST[z[1]] ?? z[1], EASES[z[2] ?? 'inOut'](clamp((own.t - a[0]) / Math.max(z[0] - a[0], 1e-3))), pb); if (own.t >= L[L.length - 1][0]) own = null; } ownK = damp(ownK, own ? 1 : 0, own ? 26 : 9, dt); mixPose(pa, pb, ownK, cur); handsK = damp(handsK, stop ? 0 : 1, 5, dt);
      g.rig.world('head', EY); fwd(g.yaw, F1); right(g.yaw, R1); EY.y += 0.075; EY.addScaledVector(F1, 0.07); for (const [h, q] of [[H.L, cur.r], [H.R, cur.l]]) { if (h.free) continue; put(h.p, q.p, EY); put(h.f, q.f); put(h.n, q.n); h.g = q.g; h.k = handsK * (0.35 + 0.65 * clamp((q.p.y + 0.62) / 0.2)); } const lean = clamp((cur.l.p.z - cur.r.p.z) / 0.42, -1, 1) * handsK; tw[0][1] = Math.max(0, lean); tw[1][1] = Math.max(0, -lean);
      // hands that hang, long enough
      const I = ctx.input, any = ['attack', 'heavy', 'block', 'push', 'dodge', 'breath'].some((k) => I?.down?.(k) || I?.hit?.(k)) || pl.moving > 0.3; if (!stop) { if (any || K.state.stun > 0) { calm = 0; if (down) { down = false; ctx.hands?.stand?.('idle'); } } else if (met) { calm = Math.min(1, calm + dt / 2.8); if (calm > 0.36 && !down) { down = true; ctx.hands?.stand?.('down'); A?.play?.('cloth', { v: 0.4 }); } } }
      // who leads
      if (K.state.dead) { calm = 0; own = null; tok++; return; } if (stop || busy) return; cd -= dt; if (cd < 0 && open <= 0) lead();
    });
    function put(o, p, at) { const f = F1, r = R1; const x = -p.x, y = p.y, z = -p.z; o.set(r.x * x + f.x * z, y, r.z * x + f.z * z); if (at) o.add(at); return o; }
    s.keep(ctx.on('swing', (e) => { if (stop || dead) return; tok++; busy = null; own = null; cd = Math.max(cd, 1.0); s.after(e.at + LAG, () => answer(e.k)); s.after(LAG + e.at - 0.10, () => { if (!stop) snd('punch_swing', { v: 0.8 }); }); }));
    s.keep(ctx.on('shove', () => { if (stop) return; tok++; busy = null; own = null; cd = Math.max(cd, 1.0); s.after(0.18 + LAG, () => { if (stop || dist() > 1.5) return; snd('shove', { v: 0.7 }); pl.shake(0.4); pl.push(v3(0, 0, 0).copy(U).multiplyScalar(0.05)); K.strike(foe, { dmg: 0, reach: 1.6, arc: 80, guard: false, push: 3, sound: 'shove' }); }); }));
    function answer(k) { if (stop || dead || K.state.dead) return; const h = k === 'heavy'; if (dist() > (h ? 1.62 : 1.5)) return; const r = K.strike(foe, { dmg: h ? 0.75 : 0.34, reach: 1.65, arc: 80, heavy: h, guard: false, push: h ? 2.6 : 1.4, sound: 'punch_hit' }); if (r === 'hit') { K.stop(h ? 0.09 : 0.05); trade(); } }
    const TA = ['s25_04', 's25_05', 's25_07']; let said = -9; function trade() { met = true; trades++; const id = clock - said > 4.2 ? TA.shift() : null; if (id) said = clock; if (id) s.after(0.55, () => { if (!stop) { s.say(id, { at: g.root, wait: false }); talk(1.4); g.smile = 1; s.after(1.6, () => { if (!stop) g.smile = 0.5; }); } }); if (trades > 2 && clock > 8) hint(); if (trades === 2) A?.layer?.(1, 0.55, 3); }
    function hint() { if (told) return; told = clock; s.after(0.9, () => { if (!stop) { s.say('s25_06', { wait: false }); s.after(2.2, () => { if (!stop) s.goal('Kuch naya karo.', { quiet: true }); }); } }); }
    const foe = { pos: g.pos, radius: 0.26, get yaw() { return g.yaw; }, get alive() { return !stop; },
      hit({ heavy, dir }) { const p = v3(0, 0, 0), hi = pl.pitch > -0.13; g.rig.world(hi ? 'head' : 'chest', p); p.y += hi ? 0.05 : 0.02; p.addScaledVector(dir, hi ? -0.085 : -0.13); Ck.crack(p, heavy ? 0.36 : 0.21); snd('mir_hit', { v: heavy ? 1.15 : 0.9 }); if (heavy) snd('glass_crack', { v: 0.7 }); ctx.small?.burst('glass', p, v3(0, 0, 0).copy(dir).multiplyScalar(-1), heavy ? 11 : 6, 1.3); g.hit(dir, heavy ? 0.8 : 0.4, hi ? 'head' : 'chest'); return ''; },
      shove({ dir }) { g.hit(dir, 0.6); step = 0; open = 0.35; } }; K.foe(foe); Ck.onHeal = () => { if (!stop) snd('mir_heal', { v: 0.8 }); };

    // his own blows: what Muskin did last, in the same order
    const pattern = () => { const h = (ctx.flags.habit ?? '').replace(/[^lhsbd]/g, ''), L = h.slice(0, -1).match(/[lhs]/g) ?? [], q = L.slice(-6), n = 1 + Math.floor(Math.random() * 2) + (trades > 2 ? 1 : 0), i = Math.floor(Math.random() * Math.max(1, q.length - n)); return q.length ? q.slice(i, i + n) : ['l', 'l', 'h'].slice(0, n); };
    async function lead() {
      const me = ++tok; busy = 'lead'; for (const c of pattern()) {
        step = 1.4; await s.until(() => dist() < 1.22 || me !== tok || stop, 1.3); if (me !== tok || stop) return; const side = c === 'h' ? 'h' : Math.random() < 0.5 ? 'r' : 'l', T = (c === 'h' ? 0.74 : c === 's' ? 0.60 : 0.48) * (0.55 + 0.45 * K.tell); const from = newPose(); mixPose(cur, cur, 0, from);
        own = { t: 0, from, keys: c === 's' ? [[T * 0.7, 'block', 'inOut'], [T, 'shove', 'hit'], [T + 0.16, 'shove'], [T + 0.45, 'idle']] : [[T * 0.62, side + '0', 'inOut'], [T * 0.78, side + '0'], [T, side + '1', 'hit'], [T + 0.10, side + '1'], [T + (c === 'h' ? 0.5 : 0.34), 'idle']] }; step = T; snd('cloth', { v: 1 }); snd('mir_flick', { v: 0.8 }); if (c === 'h') snd('mu_effort', { v: 0.5, rate: 0.96, delay: T - 0.15 });
        await s.wait(T * 0.78); if (me !== tok || stop) return; if (calm > 0.72) return finale(side === 'l' ? 'R' : 'L'); snd('punch_swing', { v: 0.9 }); await s.wait(T * 0.22); if (me !== tok || stop) return;
        const r = K.strike(foe, { dmg: c === 'h' ? 0.75 : c === 's' ? 0 : 0.34, reach: 1.5, arc: 60, heavy: c === 'h', push: c === 's' ? 3 : 1.7, sound: c === 's' ? 'shove' : 'punch_hit' }); met = true; if (r === 'hit' && c !== 's') trade(); if (r === 'parry') { const p = g.rig.world(side === 'l' ? 'handR' : 'handL', v3(0, 0, 0)); Ck.crack(p, 0.30); snd('mir_hit', { v: 1 }); snd('glass_crack', { v: 0.8 }); ctx.small?.burst('glass', p, null, 9, 1.4); g.hit(U.clone().multiplyScalar(-1), 1.1); own = null; open = 1.0; cd = 1.4; busy = null; return; }
        await s.wait(c === 'h' ? 0.55 : 0.30); if (me !== tok || stop) return;
      } busy = null; cd = 1.0 + 0.7 * Math.random();
    }
    // the way out, when he is told
    const chest = v3(0, 0, 0); s.loop(() => { chest.set(g.pos.x, 1.35, g.pos.z); }); s.use(chest, 'Haath neeche karo', { r: 3.4, ang: 55, once: false, when: () => !stop && !down && told > 0 && clock - told > 3.4, on: () => { met = true; calm = 0.8; down = true; ctx.hands?.stand?.('down'); A?.play?.('cloth', { v: 0.5 }); cd = Math.min(cd, 0.5); } });
    s.loop(() => { if (told || stop) return false; if (clock > 17 && met) hint(); });

    let over = null; const ended = new Promise((r) => { over = r; });
    async function finale(side) { // two centimetres
      stop = true; tok++; own = null; busy = 'stop'; pl.lock('look'); pl.limit({ yaw: 0.35, pitch: 0.25 }); K.foes.delete(foe); const h = H[side], a0 = h.p.clone(), f0 = h.f.clone(), n0 = h.n.clone(), t0 = v3(0, 0, 0), f1 = v3(0, 0, 0), n1 = v3(0, -1, 0); h.free = true; const aim = () => { f1.set(pl.eye.x - g.pos.x, 0, pl.eye.z - g.pos.z).normalize(); t0.copy(pl.eye).addScaledVector(f1, -0.235); t0.y -= 0.045; }; aim(); snd('punch_swing', { v: 1.2 }); if (dist() > 1.08) { const q0 = g.pos.clone(), n = dist() - 1.02; s.tween(0.10, (k) => { drive.pos.copy(q0).addScaledVector(f1, n * k); g.pos.copy(drive.pos); }); }
      A?.music?.(null, { sec: 0.05 }); await s.tween(0.085, (k) => { aim(); h.p.lerpVectors(a0, t0, k); h.f.lerpVectors(f0, f1, k).normalize(); h.n.lerpVectors(n0, n1, k).normalize(); h.g = 1; h.k = 1; }, 'in'); pl.kick(0.012, 0); A?.hush?.(1.2, 0.15); flick = 0.25; const ring = s.sound('mir_ring', { at: g.root, loop: true, v: 1 }); let shake = 1; const hold = s.loop((dt, t) => { aim(); h.p.copy(t0); h.p.x += 0.0022 * shake * noise(t * 31); h.p.y += 0.0022 * shake * noise(t * 29 + 4); h.f.copy(f1); h.n.copy(n1); h.k = 1; });
      s.focus(h.p, 1); pl.turnTo(headAt(), 0.7); s.tween(0.8, (k) => { pl.fovAdd = -5 * k; }); g.smile = 0; await s.wait(1.5); s.focus(headAt(), 0.75); await s.wait(0.9); ctx.combat.end(); ctx.hands?.stand?.('idle'); K.state.hp = Math.max(K.state.hp, 1); A?.play?.('br_out', { v: 0.7 }); await s.wait(0.5); await s.say('s25_02', { gap: 0.7 });
      // and he puts it down as well
      hold(); shake = 0; const p1 = h.p.clone(), other = H[side === 'L' ? 'R' : 'L']; g.to('dStand', 1.6); snd('cloth', { v: 0.8 }); s.tween(1.5, (k) => { h.p.lerpVectors(p1, v3(0, 0, 0).copy(g.pos).addScaledVector(fwd(g.yaw, F1), 0.22).setY(0.95), k); h.g = 1 - 0.7 * k; h.k = 1 - k * k; other.free = true; other.k *= 0.9; }).then(() => { g.hand.L = g.hand.R = null; }); s.tween(1.5, () => { tw[0][1] *= 0.92; tw[1][1] *= 0.92; }); await s.wait(2.6);
      g.to('dTilt', 1.5); s.tween(1.8, (k) => { g.smile = 0.95 * k; }); await s.wait(1.2); talk(2.0); await s.say('s25_03', { at: g.root, gap: 0.9 });
      // from the heart outwards
      const c = g.rig.world('chest', v3(0, 0, 0)).addScaledVector(fwd(g.yaw, F1), 0.12); Ck.all(c); snd('mir_run', { v: 0.8 }); ring?.vol?.(1.6, 1.2); g.blink = false; s.tween(1.7, (k) => { Ck.whole = 1.75 * k * k; }, 'linear'); await s.wait(1.75); ring?.stop?.(0.12); dead = true; g.look = false; await s.wait(0.25); const y1 = g.rig.world('neck', v3(0, 0, 0)).y, hy = g.rig.world('handL', v3(0, 0, 0)).y, hx = 0.30; await s.until(() => rain.build((x, y, z) => { const a = Math.hypot(Math.abs(Math.hypot(x, z)) - hx, y - hy); return 0.10 + 2.15 * clamp(a / 0.85) * (0.80 + 0.25 * y / 1.7) + (y > y1 - 0.02 ? 0.75 : 0); }), 4);
      rain.go(); g.solid = false; A?.play?.('mir_rain', { at: g.pos.clone().setY(1), v: 1.1 }); s.after(2.35, () => { axe.show(true); fall(); }); await s.wait(4.6); over();
    }
    await ended; pl.lock('none'); pl.limit(null); s.tween(1.2, (k) => { pl.fovAdd = -5 * (1 - k); }); A?.music?.(['score_low'], { sec: 5, v: [0.45] });

    // ---- the axe lies between the pieces
    s.goal('Axe uthao.', { quiet: true }); await Promise.all([s.use(axeAt, 'Axe uthao', { r: 1.9, ang: 40 }).then(() => { axe.show(false); A?.play?.('key_pick', { v: 0.5 }); A?.play?.('mir_flick', { v: 1 }); K.give('axe'); }), s.use(phone.at, 'Phone uthao', { r: 1.9, ang: 40 }).then(() => { phone.take(); A?.play?.('mir_flick', { v: 0.8 }); A?.play?.('cloth', { v: 0.6 }); pl.torch(true); })]); await s.wait(1.1);
    // the door was never locked
    hallWool(ctx, s, {}); ctx.places.show('hall_b', true); const H2 = ctx.places.get('hall_b'); [0.9, 0.5, 0.3, 0.3].forEach((v, i) => H2.setLight(i, v * 0.7)); s.goal('Dhaage ke peeche jao.'); A?.play?.('door_lock', { at: D.at, v: 0.9 }); await s.wait(0.5); await D.open(2.2); await s.until(() => pl.pos.x > -1.75); return 's26';

    function headAt() { return g.rig.world('head', v3(0, 0, 0)).add(v3(0, 0, 0).set(0, 0.03, 0)); }
    function talk(sec) { let t = 0; s.loop((dt) => { t += dt; g.jaw = t < sec ? 0.12 + 0.26 * Math.abs(Math.sin(t * 9.1) * Math.sin(t * 5.3)) : 0; return t < sec ? undefined : false; }); }
    function fall() { // out of the middle of him
      const p = v3(0, 0, 0).copy(g.pos), q0 = new THREE.Quaternion().setFromEuler(new THREE.Euler(0.3, 0.8, 0.5)), q1 = new THREE.Quaternion().setFromEuler(new THREE.Euler(Math.PI / 2, 0, rad(72), 'YXZ')), h = 1.15, t1 = Math.sqrt(2 * h / 9.81), n = axe.root; let t = 0, hit = false; const x = p.x + 0.34 * U.x - 0.16 * U.z, z = p.z + 0.34 * U.z + 0.16 * U.x; s.loop((dt) => { t += dt; const k = clamp(t / t1), o = Math.max(0, t - t1); n.position.set(p.x + (x - p.x) * k, 0.03 + h * (1 - k * k) + 0.045 * Math.abs(Math.sin(o * 13)) * Math.exp(-o * 8), p.z + (z - p.z) * k); n.quaternion.slerpQuaternions(q0, q1, k * k); axeAt.copy(n.position).setY(0.25); if (k >= 1 && !hit) { hit = true; A?.play?.('axe_wood', { at: n.position, v: 0.7 }); A?.play?.('mir_flick', { at: n.position, v: 1.2 }); } return t < t1 + 0.7 ? undefined : false; });
    }
  },
};
/** a phone that fell and still shines: the beam of the torch comes from the floor until he picks it up */
function floorPhone(ctx, s, p, to) {
  const root = new THREE.Group(), set = ctx.mats.lightSet(root, { h: 0.1 }), black = ctx.mats.actor({ color: 0x0b0c0e, roughness: 0.22, metalness: 0.2 }, set, { key: 'phone_f' }), slab = new THREE.Mesh(new THREE.BoxGeometry(0.076, 0.009, 0.156), black), tube = new THREE.Mesh(new THREE.CylinderGeometry(0.017, 0.014, 0.11, 14), ctx.mats.actor({ color: 0x8c8a84, roughness: 0.42, metalness: 0.7 }, set, { key: 'phone_t' })), G = glare(), d = to.clone().sub(p).setY(0).normalize(); root.position.copy(p); root.rotation.y = Math.atan2(-d.x, -d.z);
  slab.position.set(0, 0.026, 0); slab.rotation.x = 0.30; tube.rotation.z = Math.PI / 2; tube.position.set(0.004, 0.0165, -0.062); slab.castShadow = tube.castShadow = false; G.layers.set(0); G.position.set(0.024, 0.056, -0.066); root.add(slab, tube, G); ctx.scene.add(root); root.visible = false; G.visible = false; const at = p.clone().setY(0.12), beam = { pos: new THREE.Vector3(), to: to.clone(), power: 0 }, B = new THREE.Vector3(), V = new THREE.Vector3(); let k = 0, want = 0;
  s.keep(() => { ctx.scene.remove(root); slab.geometry.dispose(); tube.geometry.dispose(); black.dispose(); tube.material.dispose(); G.geometry.dispose(); G.material.dispose(); set.dispose(); });
  s.loop((dt) => { if (!want) return; k = Math.min(1, k + dt * 2.2); const f = k < 1 ? (noise(s.time * 41) > -0.1 ? 1 : 0.1) * k : 1; root.updateMatrixWorld(); G.getWorldPosition(beam.pos); beam.power = 15 * f; ctx.player.beam = beam; B.subVectors(beam.to, beam.pos).normalize(); V.subVectors(ctx.camera.position, beam.pos).normalize(); const c = Math.max(0, B.dot(V)); G.material.uniforms.uK.value = f * (0.10 + 1.4 * c * c * c * c); });
  return { at, on(v, sec) { root.visible = G.visible = v; want = v ? 1 : 0; k = sec ? 0 : 1; }, take() { want = 0; root.visible = false; if (ctx.player.beam === beam) ctx.player.beam = null; } };
}
const F1 = new THREE.Vector3(), R1 = new THREE.Vector3(), fwd = (y, o) => o.set(Math.sin(y), 0, -Math.cos(y)), right = (y, o) => o.set(Math.cos(y), 0, Math.sin(y));
const hand = () => ({ p: new THREE.Vector3(), f: new THREE.Vector3(0, 1, 0), n: new THREE.Vector3(1, 0, 0), k: 0, g: 0.3 });
