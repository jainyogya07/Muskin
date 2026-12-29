// The fight with the Frame-head in the hallway. Three rounds (Dhoondna, Ladna, Faisla): hurt him until he staggers, he flees into a portrait of Muskin, the portrait must be cut.
import * as THREE from 'three';
import { clamp, lerp, rad, rand, v3, wrap, yawTo } from '../core/space.js';
import { createChain } from '../fx/chain.js';

const a = new THREE.Vector3(), b = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
export async function createFrameHeadFight(ctx, s, { fh, pics, P, targets = [11, 2, 10], onEnd }) {
  const C = ctx.combat, K = C.data.framehead, A = ctx.audio, pl = ctx.player, chain = await createChain(ctx); s.keep(chain); s.loop((dt, t) => { chain.update(dt, t); });
  const B = P.meta.box, inside = (v, m = 0.55) => { v.x = clamp(v.x, B[0] + m, B[3] - m); v.z = clamp(v.z, -B[4] + m, -B[1] - m); return v; }, F = { phase: 0, dealt: 0, open: 0, tok: 0, inPic: null, cd: { throw: 3, scream: 9, swap: 14, kood: 7 }, since: 0, over: false, hinted: false, bodies: 0 };
  const T = targets.map((id, i) => ({ p: pics.get(id), cell: 13 + i, said: false })); for (const t of T) pics.set(t.p, { cell: t.cell }); const dist = () => Math.hypot(pl.pos.x - fh.pos.x, pl.pos.z - fh.pos.z), tell = () => K.tell * C.tell * (F.phase === 2 ? 0.92 : 1);
  const snd = (id, at = fh.pos, o = {}) => A?.play?.(id, { at, ...o }), front = (p, d = 0.8) => { a.copy(p.pos).addScaledVector(p.n, d); a.y = 0; return a.clone(); }, free = () => pics.small.filter((p) => p.pos.y < 2.7 && !p.dead && !T.some((t) => t.p === p));

  const E0 = s.scene?.exposure ?? 14;
  const need = () => K.stagger * [1, 1.4, 1.7][Math.min(F.phase, 2)];
  const foe = {
    pos: fh.pos, radius: 0.42, get yaw() { return fh.yaw; }, get alive() { return fh.on && !F.inPic && !F.over; },
    hit({ dmg, heavy, dir }) {
      const open = F.open > 0, d = F.deep ? 0 : open ? dmg : dmg * 0.4; F.dealt += d; F.since = 0; fh.hit(dir, heavy ? 1.6 : 0.9, 'chest'); fh.eye(a); a.y -= 0.8; a.addScaledVector(dir, -0.25); ctx.small.dust(a, { n: 7, s: 0.22, spread: 0.2, v: 0.6 }); ctx.small.burst('canvas', a, b.copy(dir).multiplyScalar(-1), heavy ? 9 : 4, 1.5); if (heavy || F.dealt >= need()) snd('glass_crack');
      if (F.deep) return 'flesh'; if (F.dealt >= need()) { if (F.phase === 1) { F.dealt = 0; F.leap = true; stagger(1.0); } else stagger(1.7, true); } else if (heavy && !F.striking && F.open <= 0) stagger(0.8); return 'flesh';
    },
    shove({ dir }) { fh.hit(dir, 0.7, 'chest'); snd('fh_coat'); if (F.open > 0) knock(dir, 0.5); },
  };
  function knock(dir, m) { const p0 = fh.pos.clone(); s.tween(0.22, (k) => { fh.pos.x = p0.x + dir.x * m * k; fh.pos.z = p0.z + dir.z * m * k; }, 'out'); }
  const go = (fn) => { const me = ++F.tok; F.striking = false; if (chain.on && !F.stuck) chain.show(false); fh.hookOut?.(false); fn(() => F.tok !== me || F.over); };
  const line = async (id, at, gap = 0.2) => s.say(id, { at, gap });

  // ------------------------------------------------ choosing what to do
  function think(sec = 0.25) { go(async (off) => {
    fh.to(dist() < 3 ? 'fhHunt' : 'fhStand', 0.4); fh.jerky(false); fh.face = pl.pos; fh.look = true; fh.faces.scream = 0; await s.wait(sec); let n = 0;
    while (!off()) {
      const d = dist(), sp = K.speed[F.phase]; F.cool = 0;
      if (F.cd.throw <= 0 && F.phase >= 1 && d > 2.4 && d < 7.5) { await hookThrow(off); if (off()) return; F.cd.throw = 5.5; continue; }
      if (F.cd.scream <= 0 && F.phase >= 1) { await scream(off); if (off()) return; F.cd.scream = 17; continue; }
      if (F.cd.swap <= 0 && F.phase >= 1 && d > 1.8) { await face(off); if (off()) return; F.cd.swap = 24; continue; }
      if (d < 2.15) { const r = rand(); if (r < 0.16 && n > 1) await seize(off); else if (r < 0.45 && F.phase > 0) await slash(off, 2); else await slash(off, 1); if (off()) return; n++; fh.to('fhHunt', 0.35); const away = rand() < 0.45; if (away) { a.subVectors(fh.pos, pl.pos).setY(0).normalize().multiplyScalar(1.4).add(fh.pos); fh.walkTo(inside(a), 1.0); } await s.wait(K.rest[F.phase] * (0.7 + rand() * 0.6)); if (off()) return; if (n >= 3 && F.cd.kood <= 0) { await jump(off); return; } continue; }
      if (F.cd.kood <= 0 && d > 5) { await jump(off); return; }
      a.subVectors(pl.pos, fh.pos).setY(0).normalize().multiplyScalar(-1.55).add(pl.pos); if (d < 3.4 ? fh.pose !== 'fhHunt' : fh.pose !== 'fhStand') fh.to(d < 3.4 ? 'fhHunt' : 'fhStand', 0.4); fh.walkTo(inside(a), sp * (d > 4 ? 1.35 : 1)); fh.jerky(F.phase === 0 && d > 3.2, 0.22); await s.until(() => off() || dist() < 2.1 || !fh.goal, 0.9); if (off()) return; if (dist() < 2.1) { fh.stop(); fh.jerky(false); }
    } }); }

  // ------------------------------------------------ attacks. Every one has its own picture and its own sound before it comes
  async function slash(off, times) {
    for (let i = 0; i < times; i++) {
      const t = tell() * (i ? 0.72 : 1); fh.stop(); fh.face = pl.pos; fh.to('fhRaise', t * 0.6); snd('fh_coat'); snd('fh_nail_one', fh.pos, { v: 0.8, delay: t * 0.25 }); await s.wait(t); if (off()) return; F.striking = true; const y = fh.yaw; fh.face = null; fh.to('fhStrike', 0.15); lunge(y, 0.62, 0.2); await s.wait(0.13); if (off()) return; const r = C.strike(foe, { reach: 2.05, arc: 62 }); F.striking = false; if (r === 'parry') return stagger(K.open); if (r === 'hit') fh.faces.smile = 1; await s.wait(r === 'dodge' ? 0.75 : 0.32); if (off()) return; fh.faces.smile = 0;
    }
  }
  function lunge(yaw, m, sec) { const x = Math.sin(yaw), z = -Math.cos(yaw), p0 = fh.pos.clone(), stop = Math.max(0, Math.min(m, dist() - 0.95)); s.tween(sec, (k) => { fh.pos.x = p0.x + x * stop * k; fh.pos.z = p0.z + z * stop * k; }, 'out'); }
  async function seize(off) { // his left hand: cannot be blocked, step aside
    const t = tell() * 1.15; fh.stop(); fh.face = pl.pos; fh.to('fhPoint', t * 0.4); snd('fh_lean'); await s.wait(t * 0.6); if (off()) return; fh.to('fhGrab', t * 0.4); await s.wait(t * 0.4); if (off()) return; lunge(fh.yaw, 0.8, 0.2); await s.wait(0.16); if (off()) return; const d = dist(), y = Math.abs(wrap(yawTo(fh.pos, pl.pos) - fh.yaw)); if (d > 1.75 || y > rad(38) || C.state.dead) { await s.wait(0.9); return; }
    ctx.audio?.play?.('hand_slap'); ctx.player.shake(0.6); fh.faces.watch = 13; await pl.turnTo(fh.eye(a.clone()), 0.18); const held = s.loop(() => { a.set(Math.sin(fh.yaw), 0, -Math.cos(fh.yaw)).multiplyScalar(1.05).add(fh.pos); pl.pos.x = lerp(pl.pos.x, a.x, 0.1); pl.pos.z = lerp(pl.pos.z, a.z, 0.1); }); line('s26_07', fh.root, 0); const ok = await C.grip({ need: 4, sec: 6.5 }); held(); fh.faces.watch = Math.floor(rand() * 13); if (C.state.dead) return; if (ok) { snd('fh_jerk'); return stagger(1.5); } C.strike(foe, { reach: 9, arc: 180, guard: false, push: 5 }); fh.to('fhStrike', 0.12); await s.wait(0.8);
  }
  async function hookThrow(off) {
    const t = tell() * 1.25; fh.stop(); fh.face = pl.pos; fh.to('fhWind', t * 0.4); snd('chain_drag', fh.pos, { loop: false, v: 0.9 }); snd('chain_spin', fh.pos); await s.wait(t * 0.82); if (off()) return; const aim = pl.pos.clone(); aim.y = 1.15; fh.face = null; await s.wait(t * 0.18); if (off()) return; fh.to('fhThrown', 0.12); snd('hook_throw'); chain.show(true); chain.slack = 0.25; fh.hook(chain.a); chain.b.copy(chain.a); const dir = aim.sub(chain.a).normalize(); let state = 0, d = 0; const keep = s.loop(() => { fh.hook(chain.a); return chain.on; });
    await s.until((dt) => { d += 13.5 * dt; chain.b.addScaledVector(dir, 13.5 * dt); if (Math.hypot(chain.b.x - pl.pos.x, chain.b.z - pl.pos.z) < 0.36 && chain.b.y < pl.pos.y + pl.height + 0.1) { state = 1; return true; } if (chain.b.x < B[0] + 0.05 || chain.b.x > B[3] - 0.05 || -chain.b.z < 0.05 || -chain.b.z > B[4] - 0.05 || chain.b.y < 0.03 || d > 14) { state = 2; return true; } return false; }, 1.6); if (off()) { keep(); chain.show(false); return; }
    if (state === 1) { const r = C.strike({ pos: fh.pos, yaw: fh.yaw }, { reach: 12, arc: 180, heavy: true, from: fh.pos, push: -5.5, sound: 'axe_flesh' }); if (r === 'parry') { ctx.small.sparks(chain.b, up, 12); await reel(off, 0.3); return stagger(1.2); } await reel(off, 0.35); return; }
    inside(chain.b, 0.0); F.stuck = true; chain.slack = 0.03; chain.shake = 1; snd('hook_wall', chain.b.clone()); ctx.small.burst('plaster', chain.b, a.copy(dir).multiplyScalar(-1), 12, 1.6); ctx.small.dust(chain.b, { n: 8, s: 0.25 }); pl.shake(0.3); let cut = false; const off2 = C.thing({ bias: 0.5, test: (e, f, r) => chain.near(e, f, r), hit: ({ weapon, dmg }) => { chain.shake = 1; chain.mid(b); ctx.small.sparks(b, up, 18); if (weapon !== 'axe') return 'metal'; F.links = (F.links ?? 0) + dmg; if (F.links >= 12) cut = true; return 'metal'; } }); F.links = 0;
    fh.to('fhPull', 0.3); const T0 = 3.1 / C.tell ** -0.5; for (let i = 0; i < 3 && !cut && !off(); i++) { snd('hook_pull'); chain.shake = 1; await s.until(() => cut || off(), T0 / 3); if (i === 1 && !cut) { fh.to('fhStand', 0.2); await s.until(() => cut || off(), 0.2); fh.to('fhPull', 0.2); } } off2(); F.stuck = false; if (off()) { keep(); chain.show(false); return; }
    if (cut) { chain.cut = 0.5; fh.faces.scream = 1; snd('fh_scream', fh.pos, { v: 0.7 }); pics.all({ scream: 0.7 }); s.after(1.1, () => { fh.faces.scream = 0; pics.all({ scream: 0 }); }); s.after(0.5, () => chain.show(false)); return stagger(2.6, true); }
    snd('hook_wall', chain.b.clone(), { v: 0.4 }); await reel(off, 0.35);
  }
  async function reel(off, sec) { const p0 = chain.b.clone(); snd('hook_pull'); chain.slack = 0.15; await s.tween(sec, (k) => { fh.hook(b); chain.b.lerpVectors(p0, b, k); }, 'in'); chain.show(false); fh.to('fhStand', 0.3); await s.wait(0.2); }
  async function scream(off) {
    const t = tell() * 1.3; fh.stop(); fh.face = pl.pos; fh.to('fhScream', t * 0.7); fh.faces.watch = 13; fh.faces.hush = 0.6; A?.hush?.(t, 0.2); snd('fh_lean'); snd('fh_inhale', fh.pos, { delay: Math.max(0, t - 1.15) }); await s.wait(t); if (off()) { fh.faces.hush = 0; fh.faces.watch = 6; return; }
    fh.faces.hush = 0; fh.faces.scream = 1; pics.all({ scream: 1 }); snd('fh_scream', fh.pos); pl.shake(0.7); ctx.post.set({ blur: 0.35 }); await s.wait(0.22); const safe = C.state.holding; if (!safe) { C.slowDown(3); ctx.post.set({ crack: 1 }); A?.play?.('glass_crack'); pl.shake(1); ctx.director?.scared?.(1); s.after(3, () => ctx.post.to({ crack: 0, blur: 0 }, 0.8)); } else ctx.post.to({ blur: 0 }, 0.6); for (let i = 0; i < 6; i++) { P.lightTo(i % 4, 0.35 + rand() * 0.8, 0.09); await s.wait(0.13); pl.shake(safe ? 0.25 : 0.5); } for (let i = 0; i < 4; i++) P.lightTo(i, 1, 0.6); fh.faces.scream = 0; fh.faces.watch = 6; pics.all({ scream: 0 }); if (off()) return; fh.to('fhStand', 0.5); await s.wait(0.6);
  }
  async function face(off) { // Chehra chori: a white light; look down
    fh.stop(); fh.face = pl.pos; fh.to('fhPoint', 0.5); snd('fh_flash'); fh.faces.watch = 13; const g = 0.8 * C.tell; s.tween(g, (k) => ctx.post.set({ exposure: E0 + 18 * k * k })); await s.wait(g); ctx.post.set({ exposure: E0 }); fh.faces.watch = 6; if (off()) return; const down = pl.pitch < -0.55; if (ctx.settings?.get?.('flash') !== false) ctx.post.flash?.([1, 1, 1], down ? 0.35 : 0.9); if (!down) { C.swapSides(5); ctx.director?.scared?.(0.7); } await s.wait(0.7); fh.to('fhStand', 0.4);
  }

  // ------------------------------------------------ Tasveer kood: into one picture, out of another. The eyes of that one open first
  async function enter(p, off, speed = 2.6) {
    fh.jerky(false); fh.face = null; fh.solid = true; const f = inside(front(p, 1.0)); fh.walkTo(f, speed); await s.until(() => off?.() || !fh.goal || fh.pos.distanceTo(f) < 0.25, 6); if (off?.()) return false; fh.stop(); const w = Math.atan2(-p.n.x, p.n.z); const y0 = fh.yaw; fh.to('fhGrab', 0.25); await s.tween(0.25, (k) => { fh.yaw = y0 + wrap(w - y0) * k; }); snd('fh_enter', p.pos.clone()); pics.set(p, { push: 0.6 }); fh.solid = false; const p0 = fh.pos.clone(), p1 = p0.clone().addScaledVector(p.n, -2.0); s.after(0.18, () => { pics.set(p, { fh: 1, push: 0 }); dim(0.25); }); await s.tween(0.42, (k) => { fh.pos.lerpVectors(p0, p1, k); }, 'in'); fh.show(false); fh.solid = true; F.inPic = p; a.copy(p.pos).addScaledVector(p.n, 0.15); ctx.small.dust(a, { n: 12, s: 0.3 }); return true;
  }
  function dim(k) { for (let i = 0; i < 4; i++) { P.lightTo(i, k + rand() * 0.2, 0.05); s.after(0.14 + rand() * 0.15, () => P.lightTo(i, 1, 0.5)); } }
  /** he bursts out of p; answer: what the blow did */
  async function burst(p, { strike = true } = {}) {
    F.inPic = null; pics.set(p, { fh: 0, push: 0.5 }); a.copy(p.pos).addScaledVector(p.n, -0.55); a.y = 0; fh.solid = false; fh.show(true); fh.place(a, Math.atan2(p.n.x, -p.n.z)); fh.pose = 'fhRaise'; fh.bt = fh.bT; fh.face = null; fh.jerky(false); snd('fh_exit', p.pos.clone()); pl.shake(0.4); a.copy(p.pos).addScaledVector(p.n, 0.3); ctx.small.dust(a, { n: 16, s: 0.35, dir: p.n }); const p0 = fh.pos.clone(), p1 = inside(front(p, 1.05), 0.75), y1 = yawTo(p1, pl.pos); fh.to('fhStrike', 0.24); const y0 = fh.yaw; await s.tween(0.24, (k) => { fh.pos.lerpVectors(p0, p1, k); fh.yaw = y0 + wrap(y1 - y0) * k; }, 'out'); fh.solid = true; pics.set(p, { push: 0 }); return strike ? C.strike(foe, { reach: 2.1, arc: 80 }) : 'far';
  }
  async function jump(off) {
    F.cd.kood = 9 - F.phase * 1.5; const from = nearestTo(fh.pos); if (!(await enter(from, off))) return; F.tok++; const me = F.tok, gone = () => F.tok !== me || F.over; pics.all({ lid: 1 }); await s.wait(0.9 + rand() * 0.9); if (gone()) return; pics.set(from, { fh: 0 });
    const list = free().filter((p) => p !== from && Math.abs(p.pos.z - pl.pos.z) < 4.2), q = list.length ? list[Math.floor(rand() * list.length)] : nearestTo(pl.pos); pics.set(q, { lid: 0, fh: 0.0 }); snd('fh_eyes', q.pos.clone()); let early = false; const cancel = C.thing(picThing(q, () => { early = true; })); await s.until(() => early, tell() * 1.05); cancel(); pics.all({ lid: 0 }); pics.set(q, { fh: 1 }); const r = await burst(q, { strike: !early }); if (F.over) return; if (early || r === 'parry') { C.stop(0.08); return stagger(K.open); } await s.wait(0.5); think(0.3);
  }
  const nearestTo = (pos) => free().sort((x, y) => x.pos.distanceToSquared(pos) - y.pos.distanceToSquared(pos))[0];
  const picThing = (p, hit) => ({ pic: p, test(eye, fwd, reach) { a.subVectors(p.pos, eye); const h = Math.hypot(a.x, a.z); if (h > reach + 0.25) return null; const k = (a.x * fwd.x + a.z * fwd.z) / Math.max(h, 1e-3) / Math.max(Math.hypot(fwd.x, fwd.z), 1e-3); return k > Math.cos(rad(52)) ? Math.max(0.05, h - 0.5) : null; }, hit(i) { a.copy(p.pos).addScaledVector(p.n, 0.1); a.y -= p.h * 0.2; ctx.small.burst('canvas', a, p.n, i.heavy ? 14 : 8, 1.8); ctx.small.burst('gold', a, p.n, 4, 1.5); ctx.small.dust(a, { n: 6, s: 0.2 }); A?.play?.('canvas_rip', { at: p.pos.clone() }); return hit(i) ?? 'wood'; } });

  // ------------------------------------------------ staggered, then hiding in one of Muskin's lives
  function stagger(sec, deep = false) { F.deep = deep; go(async (off) => {
    fh.stop(); fh.face = null; fh.jerky(false); fh.to('fhStagger', 0.16); fh.faces.hush = 0; fh.faces.scream = deep ? 0.6 : 0.2; F.open = sec; snd('fh_jerk'); if (deep) { snd('frame_crack'); F.bodies++; ctx.post.set({ warp: 0.3 }); ctx.post.to({ warp: 0 }, 0.7); } a.subVectors(fh.pos, pl.pos).setY(0).normalize(); knock(a.clone(), 0.35); await s.wait(sec * 0.75); fh.faces.scream = 0; if (off()) return; if (deep) return hide(); await s.wait(sec * 0.25); if (off()) return; F.open = 0; if (F.leap) { F.leap = false; await away(off); if (off()) return; F.cd.throw = 0; } think(0.15);
  }); }
  /** three jerks backwards, out of reach: then comes the hook */
  async function away(off) { fh.face = pl.pos; fh.to('fhStand', 0.2); a.subVectors(fh.pos, pl.pos).setY(0).normalize(); if (-fh.pos.z > B[4] - 3.5 && a.z < 0) a.z = -a.z; if (-fh.pos.z < 3.5 && a.z > 0) a.z = -a.z; const d = a.clone(); for (let i = 0; i < 3 && !off(); i++) { snd('fh_jerk'); const p0 = fh.pos.clone(), p1 = inside(p0.clone().addScaledVector(d, 1.35)); await s.tween(0.09, (k) => fh.pos.lerpVectors(p0, p1, k)); await s.wait(0.12); } }
  function hide() { go(async (off) => {
    const t = T[F.phase], real = t.p; F.open = 0; F.dealt = 0; F.deep = false; if (F.phase === 2) return lastRound(off); fh.to('fhHunt', 0.2); if (!(await enter(real, off, 3.4))) return; pics.set(real, { fh: 0, lid: 0 }); A?.play?.('fh_nails', { at: real.pos.clone(), loop: false, v: 0.7 }); ctx.emit('hiding', real); if (F.phase === 0 && !F.told) { F.told = true; ctx.ui?.goal?.('Tasveer kaato'); }
    let cuts = 0, talk = false, left = K.hide * Math.max(1, C.tell); const stop = C.thing(picThing(real, ({ heavy }) => { const n = heavy ? 2 : 1; for (let i = 0; i < n && cuts < 3; i++) { cuts++; pics.axe(real); } pics.set(real, { scream: 1 }); s.after(0.4, () => { if (cuts < 3) pics.set(real, { scream: 0 }); }); snd('glass_crack', real.pos.clone(), { v: 0.6 }); return 'wood'; }));
    await s.until((dt) => { if (off()) return true; if (!talk && s.isNear(real.pos, 2.6)) { talk = true; if (!t.said) { t.said = true; line(F.phase === 0 ? 's26_01' : 's26_02', real.pos.clone()); left += 5; } } left -= dt; return cuts >= 3 || left <= 0; }); stop(); if (off()) return; if (cuts < 3) { real.cut = 0; const q = free().filter((p) => p !== real).sort((x, y) => x.pos.distanceToSquared(pl.pos) - y.pos.distanceToSquared(pl.pos))[0]; pics.all({ lid: 1 }); pics.set(q, { lid: 0 }); snd('fh_eyes', q.pos.clone()); await s.wait(tell()); pics.all({ lid: 0 }); F.dealt = K.stagger * 0.4; const r = await burst(q); if (F.over) return; return r === 'parry' ? stagger(K.open) : think(0.5); }
    broken(real);
  }); }
  function broken(p) { go(async (off) => {
    p.dead = true; F.inPic = null; C.stop(0.12); pl.shake(0.8); snd('glass_break', p.pos.clone()); a.copy(p.pos).addScaledVector(p.n, 0.15); ctx.small.burst('glass', a, p.n, 26, 2.4); ctx.small.burst('gold', a, p.n, 14, 2.2); pics.set(p, { empty: 1, scream: 1 }, true); pics.all({ scream: 1 }); snd('fh_scream', p.pos.clone(), { v: 0.85 }); dim(0.15); await burst(p, { strike: false }); if (F.over) return; fh.to('fhStagger', 0.15); fh.faces.scream = 1; F.phase++; F.dealt = 0; F.deep = true; F.open = 1.6; ctx.emit('phase', F.phase); ctx.director?.scared?.(0.6); await s.wait(1.1); pics.all({ scream: 0 }); fh.faces.scream = 0; F.cd.throw = 0.6; F.cd.scream = F.phase === 2 ? 0 : 9; F.cd.swap = F.phase === 2 ? 5 : 15; F.cd.kood = 10; F.leap = true; if (off()) return; if (F.phase === 1) line('s26_06', fh.root, 0); await s.wait(0.6); F.open = 0; F.deep = false; if (off()) return; F.leap = false; if (F.phase === 1 && F.between) { const f = F.between; F.between = null; return f(); } await away(off); if (!off()) think(0.2);
  }); }
  async function lastRound(off) { // three frames, one is real: only that one has nails on the glass
    fh.to('fhHunt', 0.2); const three = [T[2].p, pics.get(13), pics.get(12)].filter((p) => p && !p.dead); if (!(await enter(nearestTo(fh.pos), off, 3.2))) return; const inP = F.inPic; for (let i = 0; i < 3; i++) { for (let g = 0; g < 4; g++) P.lightTo(g, 0.05, 0.03); snd('fh_jerk', pl.pos.clone(), { v: 0.5 }); await s.wait(0.12); for (let g = 0; g < 4; g++) P.lightTo(g, 0.7, 0.05); await s.wait(0.16); } pics.set(inP, { fh: 0 }, true); for (let g = 0; g < 4; g++) P.lightTo(g, 0.55, 1.2);
    for (const p of three) pics.set(p, { cell: 15, fh: 1, lid: 0 }, true); let real = three[Math.floor(rand() * three.length)], cuts = 0, wrong = null; F.real = real; const nails = s.sound('fh_nails', { at: real.pos.clone(), loop: true, v: 1 }); ctx.ui?.goal?.('Naakhun suno');
    const stops = three.map((p) => C.thing(picThing(p, () => { if (p === real) { cuts++; pics.axe(p); } else wrong = p; return 'wood'; }))), clear = () => { stops.forEach((f) => f()); nails?.stop?.(0.3); };
    for (;;) { await s.until(() => off() || cuts > 0 || wrong, 40); if (off()) return clear(); if (cuts) break; const w = wrong; wrong = null; if (w) { pics.set(w, { scream: 1 }); snd('fh_scream', w.pos.clone(), { v: 0.6 }); three.splice(three.indexOf(w), 1); w.dead = true; const r = await burst(w); if (F.over) return clear(); if (r === 'parry') { await s.wait(0.4); } await s.wait(0.5); pics.set(w, { scream: 0, fh: 0 }); fh.to('fhHunt', 0.2); if (!(await enter(real, off, 3.6))) return clear(); } else { A?.play?.('fh_nail_one', { at: real.pos.clone() }); } }
    clear(); F.over = true; F.tok++; for (const p of three) if (p !== real) pics.set(p, { fh: 0, empty: 1 }); pics.set(real, { fh: 0 }); await onEnd?.(real);
  }
  // ------------------------------------------------ beginning and clock
  s.loop((dt) => { for (const k in F.cd) F.cd[k] -= dt; F.open = Math.max(0, F.open - dt); if (!F.hold) F.since += dt; ctx.combat.state.safe = !F.hold && (!!F.inPic || dist() > 7); if (F.since > C.diff.hint && !F.hinted) { F.hinted = true; ctx.emit('hint'); ctx.ui?.notice?.('Uske vaar ke aakhri pal mein block karo. Phir maaro.', 4); } });
  ctx.pickPics = () => F.real ? [F.real] : [];
  return { F, foe, T, get phase() { return F.phase; }, get tellK() { return C.tell; }, think, stagger, burst, enter, dim, chain, picThing, near: nearestTo, start(go = true) { C.foe(foe); if (go) think(0.5); },
    /** go on after round n without playing it */
    skip(n) { for (let i = 0; i < n; i++) { const p = T[i].p; p.dead = true; T[i].said = true; pics.set(p, { empty: 1, scream: 0 }, true); } F.phase = n; F.since = 0; },
    /** he comes out of a picture near the player and it goes on */
    async again() { if (F.inPic) pics.set(F.inPic, { fh: 0 }); pics.all({ lid: 1 }); await s.wait(0.9); const q = free().filter((p) => { const d = Math.hypot(p.pos.x - pl.pos.x, p.pos.z - pl.pos.z); return d > 1.6 && d < 5; }).sort(() => rand() - 0.5)[0] ?? nearestTo(pl.pos); pics.set(q, { lid: 0 }); snd('fh_eyes', q.pos.clone()); await s.wait(tell() * 1.2); pics.all({ lid: 0 }); pics.set(q, { fh: 1 }); fh.look = true; fh.faces.hush = 0; fh.faces.watch = 6; await burst(q); if (F.over) return; await s.wait(0.5); F.open = 0; F.deep = false; F.cd.throw = 1.5; think(0.3); }, stop() { F.over = true; F.tok++; } };
}
