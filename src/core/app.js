// The game: start, title, scene after scene, pause, death, the frame loop.
import { createCtx, quality } from './ctx.js';
import { createScript } from './script.js';
import { clamp } from './space.js';
import SCENES, { order, scene as sceneOf } from '../scenes/index.js';

export async function boot({ mount, bar }) {
  const U = new URLSearchParams(location.search), ctx = await createCtx({ mount, q: quality(U.has('phone') ? { phone: true, tier: 1, shadow: false, pixelRatio: 1, rain: 200, fps: 30 } : {}) }), ui = ctx.ui, dir = ctx.director;
  let script = null, run = 0, paused = false, now = null, playing = false, last = 0; window.ctx = ctx;
  const load = (k, text) => { bar?.(k, text); ui?.loading?.(k, text); };
  ctx.assets.progress.on = (k) => { if (!playing) load(k); };

  async function need(sc, from = null) { // everything the scene must have before the first picture: no pop-in, no shader hitch
    const names = (sc.places ?? []).filter((n) => !sc.late?.(from)?.includes(n)); await Promise.all(names.map((n) => ctx.places.load(n).catch((e) => console.error('place', n, e)))); if (sc.sounds) await ctx.audio?.load?.(sc.sounds)?.catch?.(() => {}); await sc.preload?.(ctx);
  }
  async function play(id, from = null) {
    const me = ++run; script?.kill(); script = null; ctx.actors.clear(); let first = true;
    while (id && me === run) {
      const sc = await sceneOf(id); if (!sc) { console.error('no scene', id); break; } if (me !== run) return; const slow = setTimeout(() => { if (me === run) load(0, null); }, 350); playing = false; await need(sc, first ? from : null); clearTimeout(slow); if (me !== run) return;
      now = id; ctx.sceneId = id; if (sc.show !== false) ctx.places.only(...(sc.show ?? sc.places ?? [])); ctx.fxs.clear(); ctx.player.lock('none'); ctx.player.limit(null); ctx.player.hidden = null; ctx.player.sink = 0; ctx.combat?.end?.(); ctx.small?.clear(); ctx.camera.fov = ctx.player.fov; ctx.post.set({ hurt: 0, blur: 0, crack: 0, swap: 0, warp: 0, desat: 0, vignette: 0.5, exposure: sc.exposure ?? 14, tint: [1, 1, 1] }); if (ctx.scene.fog) { ctx.scene.fog.density = sc.fog?.d ?? 0; ctx.scene.fog.color.set(sc.fog?.c ?? 0x000000); ctx.scene.background.set(sc.fog?.c ?? 0x000000); }
      script = ctx.script = createScript(ctx, sc); script.from = first ? from : null; playing = true; ctx.input?.enable?.(true); ctx.hands && (ctx.hands.object.visible = true); load(1, null); ui?.loading?.(null); if (!first || from == null) dir?.save?.(id); ctx.governor?.mark?.('scene ' + id);
      const next = SCENES[SCENES.indexOf(id) + 1]; if (next && !U.has('nopre')) setTimeout(() => { if (me === run) sceneOf(next).then((n) => { for (const p of n?.places ?? []) ctx.places.load(p).catch(() => {}); if (n?.sounds) ctx.audio?.load?.(n.sounds); }, () => {}); }, 4000);
      let to; try { to = await sc.run(ctx, script); } catch (e) { console.error('scene', id, e); ctx.ui?.notice?.('Scene mein galti: ' + e.message, 6); } if (me !== run) return; script.kill(); script = null; first = false; from = null; for (const n of [...ctx.places.all.keys()]) { const nx = to === null ? [] : [...(sc.places ?? []), ...((await sceneOf(typeof to === 'string' ? to : next).catch(() => null))?.places ?? [])]; if (ctx.places.all.size > (ctx.q.phone ? 3 : 6) && !nx.includes(n)) ctx.places.drop(n); }
      id = to === null ? null : typeof to === 'string' ? to : next;
    }
    if (me === run) title();
  }

  async function title() {
    const me = ++run; playing = false; ctx.input?.enable?.(false); script?.kill(); script = null; now = null; const T = await sceneOf('title').catch(() => null); if (T) { await need(T); if (me !== run) return; ctx.places.only(...(T.places ?? [])); script = createScript(ctx, T); script.from = null; ctx.post.set({ exposure: T.exposure ?? 14 }); ctx.scene.fog.density = T.fog?.d ?? 0; ctx.scene.fog.color.set(T.fog?.c ?? 0); ctx.scene.background.set(T.fog?.c ?? 0); T.run(ctx, script); setTimeout(async () => { if (me !== run || U.has('nopre')) return; const sv = dir?.load?.(), n = await sceneOf(sv?.scene ?? SCENES[0]).catch(() => null); for (const p of n?.places ?? []) if (me === run && !n.late?.(sv?.at ?? null)?.includes(p)) await ctx.places.load(p).catch(() => {}); }, 2500); /* what comes after the menu */ }
    load(1, null); ui?.loading?.(null); if (!ui?.title) return play(U.get('scene') ?? SCENES[0]); const chapters = await Promise.all(SCENES.map(async (id) => ({ id, title: (await sceneOf(id).catch(() => null))?.title ?? id })));
    const c = await ui.title({ hasSave: !!dir?.load?.(), chapters }); if (me !== run) return; await ctx.audio?.init?.(); if (c.diff) ctx.settings?.set?.('diff', c.diff); ctx.input?.lock?.();
    if (c.do === 'continue') { const s = dir?.load?.(); if (s) { Object.assign(ctx.flags, s.flags ?? {}); return play(s.scene, s.at ?? null); } } if (c.do === 'chapter') return play(c.id); dir?.clear?.(); for (const k in ctx.flags) delete ctx.flags[k]; return play(SCENES[0]);
  }

  const setPause = (on, menu = true) => { if (on === paused || (on && !playing)) return; paused = on; ctx.paused = on; ctx.audio?.pause?.(on); if (on) { ctx.input?.unlock?.(); if (menu) ui?.pause?.(); } else { ctx.input?.lock?.(); last = performance.now(); } ctx.emit('paused', on); };
  ctx.on('pause', () => setPause(true, false)); ctx.on('askpause', () => setPause(true)); ctx.on('resume', () => setPause(false)); ctx.on('restart', () => { setPause(false); if (now) play(now, dir?.at ?? null); }); ctx.on('menu', () => { paused = false; ctx.paused = false; ctx.audio?.pause?.(false); ctx.combat?.end?.(); title(); }); document.addEventListener('visibilitychange', () => { if (document.hidden && playing) setPause(true); });
  ctx.on('death', async (text) => { const id = now, me = run; ctx.player.lock('all'); ctx.post.to({ desat: 1, vignette: 1, exposure: 4 }, 1.2); await ui?.death?.(typeof text === 'string' ? text : ''); if (me === run) play(id, dir?.at ?? null); });
  ctx.goto = play; ctx.toTitle = title;
  /** tests: run game time as fast as the computer can, no pictures */
  ctx.sim = async (sec, each) => { ctx.simOn = true; for (let t = 0; t < sec; t += 1 / 30) { ctx.step(1 / 30, script); await null; await null; await null; await new Promise((r) => { const c = new MessageChannel(); c.port1.onmessage = r; c.port2.postMessage(0); }); if (each?.(t) === false) break; } ctx.draw(); ctx.simOn = false; last = performance.now(); return ctx.sceneId; };

  const G = ctx.governor, frame = (t) => {
    requestAnimationFrame(frame); if (paused || document.hidden || ctx.simOn || window.__hold) return; if (G?.shouldRender && !G.shouldRender(t)) return; const dt = clamp((t - last) / 1000, 0, 0.05); if (dt <= 0) return; last = t; const c0 = performance.now(); G?.begin?.();
    ctx.step(dt, script); ctx.draw(); G?.end?.(); G?.frame?.(performance.now() - c0);
  };
  requestAnimationFrame((t) => { last = t; frame(t); });
  if (U.has('scene')) { await ctx.audio?.init?.().catch?.(() => {}); play(U.get('scene'), U.get('from')); } else title(); return ctx;
}
