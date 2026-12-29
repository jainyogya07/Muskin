// Muskin in a fight: life, breath, swings, block, parry, dodge, shove, the grip that must be broken on the heartbeat. Enemies register themselves.
//   foe = { pos (feet), radius, height, alive, hit(info) -> material name for the sound }      thing = { test(eye, fwd, reach) -> distance | null, hit(info) }
import * as THREE from 'three';
import F from '../data/fight.json';
import { clamp, damp, rad, rand } from '../core/space.js';

const a = new THREE.Vector3(), b = new THREE.Vector3(), flat = new THREE.Vector3();
export function createCombat(ctx) {
  const S = { hp: 4, max: 4, breath: 1, weapon: null, weapons: [], fighting: false, winded: 0, holding: false, blocking: false, blockT: 9, stun: 0, slow: 0, swap: 0, healT: 0, dead: false, safe: false }, foes = new Set(), things = new Set(); let act = null, combo = 0, comboT = 0, dodge = null, grab = null, hitstop = 0, hurtK = 0, lastSay = 0;
  /** what his hands did last. Somebody in a mirror remembers it */ const note = (c) => { if (ctx.flags) ctx.flags.habit = ((ctx.flags.habit ?? '') + c).slice(-14); };
  const D = () => F.diff[ctx.settings?.get?.('diff') ?? 'darr'] ?? F.diff.darr, au = (id, o) => ctx.audio?.play?.(id, o), H = () => ctx.hands;
  const kind = () => S.weapon ?? 'fist', spend = (v) => { S.breath -= v; S.rest = 0; if (S.breath <= 0) { S.breath = 0; S.winded = F.breath.winded; S.blocking = false; ctx.audio?.breath?.('winded'); H()?.stand('hurt'); } };
  const c = {
    state: S, foes, things, data: F, get diff() { return D(); }, get tell() { return D().tell; },
    begin({ weapon = S.weapon, full = true } = {}) { S.max = D().hits; if (full) { S.hp = S.max; S.breath = 1; } S.dead = false; S.fighting = true; S.winded = S.stun = S.slow = S.swap = 0; c.give(weapon); ctx.input?.layout?.({ fight: true, weapon: S.weapon ?? 'fist' }); H()?.hold(kind()); H()?.stand('idle'); ctx.post.set({ swap: 0 }); },
    end() { S.fighting = false; act = null; dodge = null; c.release(true); ctx.player.slow = 1; ctx.input?.layout?.({ fight: false }); H()?.stand('idle'); H()?.hold(S.weapon ?? 'none'); foes.clear(); things.clear(); ctx.post.set({ swap: 0 }); },
    give(w) { S.weapon = w ?? null; if (w && !S.weapons.includes(w)) S.weapons.push(w); H()?.hold(S.fighting ? kind() : w ?? 'none'); }, drop() { S.weapon = null; S.weapons.length = 0; H()?.hold('none'); },
    foe(f) { foes.add(f); return () => foes.delete(f); }, thing(t) { things.add(t); return () => things.delete(t); },
    /** an enemy's blow arrives now. Answer: 'far' 'dodge' 'parry' 'block' 'hit' */
    strike(foe, { dmg = 1, reach = 2, arc = 70, heavy = false, guard = true, from = foe.pos, push = 2.4, sound = 'hurt_body' } = {}) {
      if (S.dead || !S.fighting) return 'far'; const p = ctx.player; flat.set(p.pos.x - from.x, 0, p.pos.z - from.z); const d = flat.length(); if (d > reach) return dodge ? 'dodge' : 'far'; if (foe.yaw != null && arc < 180) { b.set(Math.sin(foe.yaw), 0, -Math.cos(foe.yaw)); if (flat.dot(b) / Math.max(d, 1e-3) < Math.cos(rad(arc))) return 'dodge'; } if (dodge && dodge.t < 0.34) return 'dodge';
      flat.multiplyScalar(1 / Math.max(d, 1e-3)); const facing = -(flat.x * Math.sin(p.yaw) - flat.z * Math.cos(p.yaw)) > 0.25;
      if (guard && facing && S.blocking && S.blockT < D().parry) { H()?.play([[0.06, 'parry', 'out'], [0.22, 'parry'], [0.42, 'idle']]); H()?.jolt(0, 0.05, 0.12); au('parry'); p.shake(0.35); c.stop(0.09); S.breath = Math.min(1, S.breath + 0.15); a.copy(ctx.camera.position).addScaledVector(p.fwd, 0.8); ctx.small?.sparks(a, flat, 22); ctx.input?.rumble?.(0.5, 90); ctx.emit('parry', foe); S.blocking = false; return 'parry'; }
      if (guard && facing && S.blocking && S.breath > 0) { spend(F.breath.block * (heavy ? 1.9 : 1)); H()?.jolt(0, -0.08, 0.22); au('block'); p.shake(heavy ? 0.6 : 0.4); p.push(a.copy(flat).multiplyScalar(heavy ? 0.24 : 0.13)); ctx.input?.rumble?.(0.4, 80); if (S.breath <= 0 && heavy) { c.hurt(dmg, flat, sound, push); return 'hit'; } return 'block'; }
      if (dmg <= 0) { au(sound); return 'hit'; } c.hurt(dmg, flat, sound, push); return 'hit';
    },
    hurt(dmg = 1, dir = null, sound = 'hurt_body', push = 2) {
      if (S.dead) return; S.hp -= dmg; S.healT = 0; hurtK = 1; act = null; S.stun = 0.35; au(sound); if (S.hp > 0) ctx.audio?.play?.('mu_hurt', { bus: 'voice' }); H()?.stopAct(); H()?.play([[0.08, 'hurt', 'out'], [0.4, 'idle']]); const p = ctx.player; p.shake(0.85); p.kick(-0.05, (rand() - 0.5) * 0.09); if (dir) kb.copy(dir).setY(0).normalize().multiplyScalar(push); ctx.input?.rumble?.(0.9, 220); ctx.director?.scared?.(0.8); ctx.emit('hurt', S);
      if (S.hp <= 0) { S.dead = true; S.hp = 0; c.release(true); ctx.player.lock('all'); ctx.audio?.play?.('body_wall'); ctx.emit('fallen'); setTimeout(() => ctx.emit('death', c.deathText ?? 'Muskin... tumhara frame taiyaar hai.'), 500); }
    },
    /** heartbeat grip: press on the beat, need times. Resolves true (free) or false (time over) */
    grip({ need = 4, sec = 9, at = 0.95, by = null } = {}) { act = null; H()?.stopAct(); H()?.stand('caught'); ctx.player.lock('look'); return new Promise((ok) => { grab = { need, got: 0, t: 0, sec, per: at, ph: 0, ok, by, cool: 0 }; ctx.input?.layout?.({ grab: true }); }); },
    release(quiet) { if (!grab) return; const g = grab; grab = null; ctx.ui?.grab?.(null); ctx.input?.layout?.({ grab: false }); H()?.stand('idle'); if (!S.dead) ctx.player.lock('none'); g.ok(!quiet && g.got >= g.need); },
    get grabbed() { return !!grab; }, stop(sec) { hitstop = Math.max(hitstop, sec); }, get frozen() { return hitstop > 0; },
    slowDown(sec) { S.slow = Math.max(S.slow, sec); }, swapSides(sec) { S.swap = sec; ctx.post.to({ swap: 1 }, 0.05); }, deathText: null,
    update(dt) {
      const I = ctx.input, p = ctx.player, B = F.breath; hurtK = damp(hurtK, 0, 1.6, dt); if (hitstop > 0) { hitstop -= dt; }
      if (kb.lengthSq() > 1e-4) { p.push(a.copy(kb).multiplyScalar(dt)); kb.multiplyScalar(Math.exp(-7 * dt)); }
      // breath: holding it (Space), running, resting
      const can = !S.dead && !S.winded && p.locked !== 'all', hold = !!(I?.down?.('breath') && can && !grab); if (hold !== S.holding) { S.holding = hold; if (hold) { ctx.audio?.breath?.('none'); au('br_hold', { v: 0.6 }); if (kind() === 'fist' || !S.fighting) H()?.stand('mouth'); } else { au('br_out', { v: 0.6 }); if (H()?.stance === 'mouth') H().stand('idle'); } }
      if (S.holding) { S.breath -= B.hold * dt; if (S.breath <= 0) { S.holding = false; spend(0); if (H()?.stance === 'mouth') H().stand('hurt'); ctx.emit('gasp'); } } else if (p.state === 'run') spend(B.run * dt); else if (!S.winded) { S.rest = (S.rest ?? 0) + dt; S.breath = Math.min(1, S.breath + (S.rest > 0.8 ? B.rest : B.back) * dt * (S.blocking ? 0.25 : 1)); }
      if (S.winded > 0) { S.winded -= dt; if (S.winded <= 0) { S.winded = 0; S.breath = 0.35; if (H()?.stance === 'hurt') H().stand('idle'); } } p.canRun = !S.winded && S.breath > 0.02; S.stun = Math.max(0, S.stun - dt); if (S.slow > 0) S.slow -= dt; if (S.swap > 0) { S.swap -= dt; if (S.swap <= 0) ctx.post.to({ swap: 0 }, 0.25); }
      p.slow = (S.winded ? 0.4 : 1) * (S.slow > 0 ? 0.35 : 1) * (S.blocking ? 0.55 : 1) * (act ? 0.75 : 1) * (S.pace ?? 1);
      if (S.hp < S.max && S.safe && !S.dead) { S.healT += dt * (S.holding || p.state === 'still' ? 1 : 0.25); if (S.healT >= 5) { S.healT = 0; S.hp++; au('br_out', { v: 0.7 }); ctx.emit('healed'); } }
      const low = 1 - S.hp / S.max; if (!S.dead) ctx.post.set({ hurt: clamp(hurtK * 0.9 + (S.fighting || low > 0 ? low * low * 0.55 : 0)) });
      comboT -= dt; if (grab) return grip(dt); if (dodge) { dodge.t += dt; const k = dodge.t / 0.30; if (k < 1) p.push(a.copy(dodge.d).multiplyScalar(6.2 * (1 - k) * dt)); if (dodge.t > 0.45) dodge = null; }
      if (act) { act.t += dt; if (act.t >= act.sec) act = null; } if (!S.fighting || !can || S.stun > 0 || p.locked === 'all' || !I) { S.blocking = false; if (S.fighting && H()?.stance === 'block') H().stand('idle'); return; }
      const bl = I.down('block') && !act && !S.holding; if (bl && !S.blocking) { note('b'); S.blockT = 0; H()?.stand('block'); au('cloth', { v: 0.5 }); } else if (!bl && S.blocking) H()?.stand('idle'); S.blocking = bl; S.blockT += dt;
      if (I.hit('push') && !act) return shove(); if (I.hit('dodge') && !dodge && S.breath > 0.05) { const m = I.dodgeDir ?? { x: 0, y: -1 }, s = Math.sin(p.yaw), k = Math.cos(p.yaw), l = Math.hypot(m.x, m.y) || 1; dodge = { t: 0, d: new THREE.Vector3((m.x * k + m.y * s) / l, 0, (m.x * s - m.y * k) / l) }; spend(B.dodge); note('d'); ctx.emit('dodge', dodge.d); act = null; H()?.stopAct(); au('cloth'); au('st_marble', { v: 0.6 }); p.kick(0, 0); p.shake(0.12); }
      const hv = I.hit('heavy'), li = I.hit('attack'); if ((hv || li) && !act && !dodge && !S.holding) swing(hv ? 'heavy' : 'light');
    },
  };
  const kb = new THREE.Vector3();
  function swing(k) {
    const M = F.moves[kind()][k]; spend(M.breath); if (S.winded) return; act = { t: 0, sec: M.sec, k }; combo = comboT > 0 ? combo ^ 1 : 0; comboT = 1.1; note(k === 'heavy' ? 'h' : 'l'); ctx.emit('swing', { k, side: combo ? 'l' : 'r', at: M.at, sec: M.sec }); const axe = kind() === 'axe'; H()?.swing(k === 'heavy' ? 'heavy' : combo ? 'l2' : 'l1', M.sec, M.at, () => land(M, k)); au(axe ? (k === 'heavy' ? 'axe_heavy' : 'axe_swing') : 'punch_swing', { delay: Math.max(0, M.at - 0.16) }); if (k === 'heavy' || rand() < 0.3) ctx.audio?.play?.('mu_effort', { v: 0.7, bus: 'voice', delay: Math.max(0, M.at - 0.1) });
  }
  function aim(reach) { // nearest thing in front that the blow can touch
    const p = ctx.player; let best = null, bd = 1e9; for (const f of foes) { if (f.alive === false) continue; a.subVectors(f.pos, p.pos).setY(0); const d = a.length() - (f.radius ?? 0.35); if (d > reach) continue; const k = (a.x * Math.sin(p.yaw) - a.z * Math.cos(p.yaw)) / Math.max(a.length(), 1e-3); if (k < Math.cos(rad(48)) && d > 0.25) continue; if (d < bd) { bd = d; best = f; } }
    for (const t of things) { const d = t.test(ctx.camera.position, p.fwd, reach); if (d != null && d - (t.bias ?? 0) < bd) { bd = d - (t.bias ?? 0); best = t; } } return best;
  }
  function land(M, k) {
    const p = ctx.player, t = aim(M.reach), axe = kind() === 'axe'; p.kick(k === 'heavy' ? -0.035 : -0.012, combo ? -0.02 : 0.02);
    if (!t) { a.copy(ctx.camera.position); b.copy(a).addScaledVector(p.fwd, Math.min(1.0, M.reach * 0.7)); if (axe && ctx.world?.blocked?.(a, b)) { au('axe_wood', { v: 0.8 }); H()?.jolt(0, 0.1, 0.25); p.shake(0.3); ctx.small?.burst('wood', b, a.copy(p.fwd).multiplyScalar(-1), 7, 1.4); ctx.emit('noise', { at: p.pos.clone(), r: 12 }); } return; }
    const r = t.hit?.({ dmg: M.dmg, heavy: k === 'heavy', weapon: kind(), dir: b.copy(p.fwd).setY(0).normalize().clone(), kind: k }) ?? 'flesh'; c.stop(k === 'heavy' ? 0.10 : 0.055); p.shake(k === 'heavy' ? 0.5 : 0.28); H()?.jolt(0, 0.03, k === 'heavy' ? 0.28 : 0.14); ctx.input?.rumble?.(k === 'heavy' ? 0.7 : 0.35, 70); if (r) au(axe ? (r === 'flesh' ? 'axe_flesh' : r === 'metal' ? 'chain_cut' : 'axe_wood') : 'punch_hit');
  }
  function shove() { note('s'); ctx.emit('shove'); spend(F.breath.shove); act = { t: 0, sec: 0.55, k: 'shove' }; H()?.play([[0.10, S.weapon === 'axe' ? 'block' : 'block', 'in'], [0.19, 'shove', 'hit'], [0.30, 'shove'], [0.55, 'idle']], { on: [[0.18, () => { const t = aim(1.35); au('shove'); ctx.player.shake(0.2); if (t?.pos) t.shove?.({ dir: a.copy(ctx.player.fwd).setY(0).normalize().clone() }); }]] }); }
  function grip(dt) {
    const g = grab, I = ctx.input; g.t += dt; g.ph += dt / g.per; g.cool -= dt; const k = g.ph % 1; if (g.ph >= 1) { g.ph -= 1; au('heart', { v: 1, bus: 'body' }); ctx.player.shake(0.16); } const near = k > 0.80 || k < 0.14; ctx.ui?.grab?.({ k: k < 0.14 ? 1 : clamp(k / 0.97), got: g.got, need: g.need });
    if (I?.hit('use') || I?.hit('attack')) { if (near && g.cool <= 0) { g.got++; g.cool = 0.4; H()?.jolt(0, -0.1, 0.3); ctx.player.shake(0.35); au('cloth'); if (g.got >= g.need) return c.release(false); } else { g.cool = 0.25; g.t += 0.6; H()?.jolt(0.1, 0, -0.1); } } if (g.t > g.sec) c.release(false);
  }
  return c;
}
