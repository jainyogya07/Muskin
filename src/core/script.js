// Scene script helper: a scene is one async function that reads like the script. Time is game time (it stops when the game is paused).
// When a scene ends or is killed, open waits simply never continue and everything it made is thrown away.
import * as THREE from 'three';
import LINES from '../data/lines.json';
import { v3, clamp, damp, ease as EASE, rad, noise } from './space.js';

const NEVER = new Promise(() => {}), tmp = new THREE.Vector3(), tmp2 = new THREE.Vector3(), ndc = new THREE.Vector3();
const toV = (ctx, p) => { if (!p) return null; if (p.isVector3) return p; if (Array.isArray(p)) return v3(p[0], p[1], p[2] ?? 0); if (typeof p === 'string') { const n = ctx.places.point(p); if (n) return v3(n[0], n[1], n[2] ?? 0); return ctx.places.node(p); } return p; };
const posOf = (o, out) => (o.isVector3 ? out.copy(o) : o.isObject3D ? centre(o, out) : out.set(0, 0, 0));
function centre(o, out) { const u = o.userData; if (!u.mid) { const b = new THREE.Box3().setFromObject(o); u.mid = b.isEmpty() ? new THREE.Vector3() : o.worldToLocal(b.getCenter(new THREE.Vector3())); } return o.localToWorld(out.copy(u.mid)); }

export function createScript(ctx, scene) {
  let dead = false; const jobs = new Set(), trash = [], uses = new Set(), actors = new Set(); let now = 0, aim = null, lensK = 0, lensD = 3, cam = null, best = null, promptOn = null;
  const job = (fn) => { jobs.add(fn); return () => jobs.delete(fn); };
  let began = false; const promise = (f) => (began = true, dead ? NEVER : new Promise((ok) => f((v) => { if (!dead) ok(v); })));
  const s = {
    ctx, scene, get time() { return now; }, get dead() { return dead; }, /** has the scene started to run (everything is loaded)? */ get began() { return began; }, get uses() { return uses; }, v3,
    pos: (p) => { const o = toV(ctx, p); return o ? posOf(o, new THREE.Vector3()) : null; },
    wait: (sec) => promise((ok) => { let t = 0; const stop = job((dt) => { t += dt; if (t >= sec) { stop(); ok(); } }); }),
    until: (fn, timeout = Infinity) => promise((ok) => { let t = 0; const stop = job((dt) => { t += dt; let v = false; v = fn(dt); if (v) { stop(); ok(v); } else if (t >= timeout) { stop(); ok(false); } }); }),
    loop(fn) { let t = 0; return job((dt) => { t += dt; if (fn(dt, t) === false) return true; }); },
    tween: (sec, fn, e = 'inOut') => promise((ok) => { let t = 0; const E = typeof e === 'function' ? e : EASE[e]; fn(E(0)); const stop = job((dt) => { t += dt; const k = clamp(t / Math.max(sec, 1e-3)); fn(E(k)); if (k >= 1) { stop(); ok(); } }); }),
    after(sec, fn) { let t = 0; const stop = job((dt) => { t += dt; if (t >= sec) { stop(); fn(); } }); return stop; },
    /** one line of dialogue: voice, lips, subtitle; ends when it has been said */
    async say(id, { at, gap = 0.25, wait = true, sub = true } = {}) {
      const l = LINES[id]; if (!l) { console.warn('no line', id); return; } if (dead) return NEVER; const h = l.silent ? null : ctx.audio?.voice?.(id, { at: at ?? undefined }); const guess = 0.7 + l.t.split(/\s+/).length * 0.36; const len = h?.length > 0 ? h.length : guess;
      if (sub) ctx.ui?.subtitle?.(l.who, l.t, len + 0.5); ctx.emit('say', { id, line: l, voice: h, len }); if (!wait) return h; await s.wait(len + gap); return h;
    },
    goal(text, o) { ctx.ui?.goal?.(text, o); ctx.emit('goal', text); },
    isNear(p, r = 1.5) { const o = toV(ctx, p); if (!o) return false; posOf(o, tmp); return Math.hypot(tmp.x - ctx.player.pos.x, tmp.z - ctx.player.pos.z) < r; },
    near: (p, r = 1.5, timeout) => s.until(() => s.isNear(p, r), timeout),
    /** is the player looking at it? ang in degrees */
    isLooking(p, ang = 14, far = 40) { const o = toV(ctx, p); if (!o) return false; posOf(o, tmp).sub(ctx.camera.position); const d = tmp.length(); if (d > far || d < 1e-3) return false; ctx.camera.getWorldDirection(tmp2); return tmp.dot(tmp2) / d > Math.cos(rad(ang)); },
    looking: (p, ang, { sec = 0, far, timeout } = {}) => { let k = 0; return s.until((dt) => { k = s.isLooking(p, ang, far) ? k + dt : 0; return k > sec; }, timeout); },
    /** wait until the player uses a thing (E or tap): nearest thing to the middle of the view wins */
    use: (p, label, { r = 1.7, hold = 0, ang = 26, once = true, when, on } = {}) => promise((ok) => { const u = { o: toV(ctx, p), label, r, hold, ang, when, t: 0, fire() { if (once) uses.delete(u); on ? on(u) : 0; ok(u); } }; if (!u.o) { console.warn('use: nothing called', p); return; } uses.add(u); s._last = u; }),
    unuse(label) { for (const u of uses) if (!label || u.label === label) uses.delete(u); },
    /** camera path: keys {p:[x,y,z], to:[x,y,z], fov, t} with t = seconds from the start of the shot */
    cam(keys, { ease = 'inOut', hand = 0.4, end = 'hold', lens = 0.75 } = {}) {
      if (dead) return NEVER; const K = keys.map((k, i) => ({ p: v3(...k.p), to: v3(...k.to), fov: k.fov ?? 50, roll: rad(k.roll ?? 0), f: k.focus ?? null, t: k.t ?? i * 3 })); const total = K[K.length - 1].t - K[0].t;
      return new Promise((ok) => { cam = { K, t: 0, total, ease: EASE[ease] ?? EASE.inOut, hand, end, lens, ok: () => { if (!dead) ok(); } }; if (total <= 0) { stepCam(1); const f = cam.ok; f(); } });
    },
    camOff() { cam = null; ctx.player.apply(0); },
    /** where the lens is sharp while no camera path runs; without it the lens follows the figure in view as long as the player cannot walk. focus(null) lets go, lens 0 = everything sharp */
    focus(p, lens = 0.8) { aim = p || lens === 0 ? { o: p ? toV(ctx, p) : null, lens: p ? lens : 0 } : null; },
    cut(on) { ctx.ui?.letterbox?.(on); ctx.player.lock(on ? 'all' : 'none'); if (ctx.hands?.object) ctx.hands.object.visible = !on; if (!on) cam = null; ctx.emit('cut', on); if (on) { uses.size; ctx.ui?.prompt?.(null); } },
    fade: (k, sec = 1, color) => { ctx.ui?.fade?.(k, sec, color); return s.wait(sec); },
    async scare(id, fn) { ctx.governor?.mark?.('scare ' + id); ctx.governor?.hold?.(4); ctx.director?.scare?.(id); ctx.emit('scare', id); if (fn) await fn(); },
    sound(id, o = {}) { if (dead) return null; const at = o.at ? toV(ctx, o.at) : undefined, h = ctx.audio?.play?.(id, { ...o, at }); if (h && (o.loop || o.keep !== true)) trash.push(() => h.stop?.(0.4)); return h; },
    card: async (big, small, sec = 3.5) => { ctx.ui?.card?.(big, small, sec); await s.wait(sec); },
    async spawn(C, o = {}) { const a = await C.load(ctx, o); if (dead) { a.dispose?.(); return NEVER; } if (a.object && !a.object.parent) ctx.scene.add(a.object); actors.add(a); ctx.actors.add(a); return a; },
    remove(a) { actors.delete(a); ctx.actors.delete(a); a.object?.parent?.remove(a.object); a.dispose?.(); },
    keep(d) { trash.push(typeof d === 'function' ? d : () => d.dispose?.()); return d; },
    fx(f) { ctx.fxs.add(f); if (f.object && !f.object.parent) ctx.scene.add(f.object); trash.push(() => { ctx.fxs.delete(f); f.object?.parent?.remove(f.object); f.dispose?.(); }); return f; },
    /** swing a door (or any hinged node) to an angle in degrees round its vertical axis */
    door(name, deg, sec = 1.2, { ease = 'inOut', axis = 'y', sound } = {}) { const n = typeof name === 'string' ? ctx.places.node(name) : name; if (!n) { console.warn('no door', name); return Promise.resolve(); } const a = n.rotation[axis], b = rad(deg); if (sound) s.sound(sound, { at: n }); if (sec <= 0) { n.rotation[axis] = b; return Promise.resolve(); } return s.tween(sec, (k) => { n.rotation[axis] = a + (b - a) * k; }, ease); },
    at: (n) => ctx.places.point(n), node: (n) => ctx.places.node(n), checkpoint(name) { ctx.director?.save?.(name ?? scene.id); ctx.emit('checkpoint', name ?? scene.id); },
    put(p, yaw) { const n = typeof p === 'string' ? ctx.places.point(p) : p; if (!n) return console.warn('put: no point', p); ctx.player.teleport(v3(n[0], n[1], n[2] ?? 0), yaw ?? n[3] ?? 0); },
    kill() { if (dead) return; dead = true; jobs.clear(); uses.clear(); cam = null; ctx.ui?.prompt?.(null); promptOn = null; for (const a of actors) { ctx.actors.delete(a); a.object?.parent?.remove(a.object); a.dispose?.(); } actors.clear(); for (const f of trash.reverse()) try { f(); } catch (e) { console.warn(e); } trash.length = 0; },
    /** called by the app every frame */
    update(dt) { if (dead) return; now += dt; for (const f of [...jobs]) { if (dead) return; if (jobs.has(f)) { const r = f(dt); if (r === true) jobs.delete(f); } } interact(dt); if (cam) stepCam(0, dt); else autoLens(dt); },
  };
  function interact(dt) {
    const I = ctx.input; if (!I) return; let b = null, bs = 1e9; if (ctx.player.locked === 'none' || ctx.player.locked === 'look') for (const u of uses) { if (u.when && !u.when()) continue; posOf(u.o, tmp); const dx = tmp.x - ctx.camera.position.x, dy = tmp.y - ctx.camera.position.y, dz = tmp.z - ctx.camera.position.z, flat = Math.hypot(dx, dz), d = Math.hypot(flat, dy); if (flat > u.r) continue; ctx.camera.getWorldDirection(tmp2); const c = (dx * tmp2.x + dy * tmp2.y + dz * tmp2.z) / Math.max(d, 1e-3); if (c < Math.cos(rad(u.ang)) && d > 0.5) continue; const sc = (1 - c) * 4 + d * 0.2; if (sc < bs) { bs = sc; b = u; } }
    // a tap straight on a thing (phone) counts even when it is not in the middle
    if (I.tap?.direct && uses.size) for (const u of uses) { if (u.when && !u.when()) continue; posOf(u.o, tmp); const d = tmp.distanceTo(ctx.camera.position); if (d > u.r + 0.8) continue; ndc.copy(tmp).project(ctx.camera); if (ndc.z < 1 && Math.hypot(ndc.x - I.tap.x, ndc.y - I.tap.y) < 0.28) { b = u; u.tapped = true; } }
    if (b !== best) { if (best) best.t = 0; best = b; } const label = b?.label ?? null; if (label !== promptOn) { promptOn = label; ctx.ui?.prompt?.(label, { hold: b?.hold > 0 ? b.hold : undefined }); I.layout?.({ use: label }); }
    if (!b) return; if (b.hold > 0) { b.t = I.down('use') ? b.t + dt : Math.max(0, b.t - dt * 2); ctx.ui?.promptProgress?.(b.t / b.hold); if (b.t < b.hold) return; } else if (!I.hit('use') && !b.tapped) return; b.tapped = false; b.t = 0; ctx.ui?.prompt?.(null); promptOn = null; best = null; ctx.audio?.play?.('ui_use', { v: 0.4 }); b.fire();
  }
  function autoLens(dt) { // focus like a person behind a film camera: on the one who matters
    const V = ctx.post?.val; if (!V || (ctx.post.film?.level ?? 0) < 2) return; let d = 0, k = 0; const C = ctx.camera;
    if (aim) { if (aim.o) { d = posOf(aim.o, tmp).distanceTo(C.position); k = aim.lens; } }
    else if (ctx.player.locked !== 'none' && !ctx.combat?.state?.fighting) { C.getWorldDirection(tmp2); let best = 0.90; for (const o of [ctx.actorsHS, ctx.actorsOW, ctx.guest, ctx.actorsFH, ctx.actorsFU, ctx.actorsCA]) { if (!o?.on || o.unseen || !o.pos) continue; tmp.set(o.pos.x, o.pos.y + 1.4, o.pos.z).sub(C.position); const l = tmp.length(), c = tmp.dot(tmp2) / Math.max(l, 0.01); if (l < 10 && c > best) { best = c; d = Math.max(0.35, l - (o.big ?? 0)); k = 0.6; } } }
    lensK = damp(lensK, k, 4, dt); if (k > 0) lensD = lensK < 0.06 ? d : damp(lensD, d, 6, dt); if (lensK > 0.05) { V.focus = lensD; V.lens = lensK; }
  }
  const cr = (a, b, c, d, t) => 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t);
  function stepCam(jump, dt = 0) {
    const c = cam, K = c.K; c.t = jump ? c.total : c.t + dt; const g = K.length < 3 ? c.ease(clamp(c.t / Math.max(c.total, 1e-3))) * c.total : clamp(c.t, 0, c.total); let i = 0; while (i < K.length - 2 && g + K[0].t > K[i + 1].t) i++; const a = K[i], b = K[Math.min(i + 1, K.length - 1)], p0 = K[Math.max(i - 1, 0)], p3 = K[Math.min(i + 2, K.length - 1)]; let k = b.t > a.t ? clamp((g + K[0].t - a.t) / (b.t - a.t)) : 1;
    const C = ctx.camera; C.position.set(cr(p0.p.x, a.p.x, b.p.x, p3.p.x, k), cr(p0.p.y, a.p.y, b.p.y, p3.p.y, k), cr(p0.p.z, a.p.z, b.p.z, p3.p.z, k)); tmp.set(cr(p0.to.x, a.to.x, b.to.x, p3.to.x, k), cr(p0.to.y, a.to.y, b.to.y, p3.to.y, k), cr(p0.to.z, a.to.z, b.to.z, p3.to.z, k)).sub(C.position);
    const h = c.hand * 0.008, t = now; C.rotation.set(Math.atan2(tmp.y, Math.hypot(tmp.x, tmp.z)) + noise(t * 0.9) * h + noise(t * 2.7 + 5) * h * 0.4, -Math.atan2(tmp.x, -tmp.z) + noise(t * 0.7 + 40) * h + noise(t * 2.3 + 9) * h * 0.4, a.roll + (b.roll - a.roll) * k + noise(t * 0.5 + 80) * h * 0.6); const f = a.fov + (b.fov - a.fov) * k; if (Math.abs(C.fov - f) > 1e-3) { C.fov = f; C.updateProjectionMatrix(); }
    if (c.lens > 0 && ctx.post?.val) { const fa = a.f ?? a.p.distanceTo(a.to), fb = b.f ?? b.p.distanceTo(b.to); ctx.post.val.focus = fa + (fb - fa) * k; ctx.post.val.lens = c.lens; }   // the lens is sharp where the camera looks
    if (c.t >= c.total && !c.done) { c.done = true; c.ok(); if (c.end === 'free') cam = null; }
  }
  return s;
}
export { LINES };
