// Small test stage for one module. const ctx = await stage({ place:'hall_b', cam:[x,y,z], to:[x,y,z], lights:{0:1}, modules:['audio','input'] }); ctx.tick((dt,t) => …)
// URL switches: ?place= &cam=x,y,z &to=x,y,z &fov= &ev= (exposure) &lights=0:1,4:.3 &peel=.4 &torch=1 &post=air:0,mirror:3 &film=0 &phone=1 &t=seconds to run first &still=1 (stop after three frames, for pictures)
import { createCtx, quality } from '../src/core/ctx.js';
import { v3, yawTo, rad } from '../src/core/space.js';

window.__ready = false; // tools/shot.mjs waits for true
/** what the address asks for. A page opened by its bare name (no v=) takes the rest from d, so that everybody can look at it */
export function asked(d = {}) { const U = new URLSearchParams(location.search); if (!U.has('v')) for (const k in d) if (!U.has(k) && d[k] != null) U.set(k, d[k]); return U; }

export async function stage(o = {}) {
  const U = new URLSearchParams(location.search), num = (k, d) => (U.has(k) ? U.get(k).split(',').map(Number) : d); document.documentElement.style.cssText = document.body.style.cssText = 'margin:0;height:100%;background:#000;overflow:hidden'; const st = document.createElement('style'); st.textContent = 'canvas.game{position:fixed;inset:0;width:100%;height:100%;display:block}'; document.head.append(st);
  const phone = U.has('phone'), ctx = await createCtx({ q: quality({ phone, auto: false, keep: true, ...(phone ? { shadow: false, tier: 1 } : { shadow: true, tier: 2 }), ...o.q, pixelRatio: devicePixelRatio }), modules: o.modules ?? [] });
  const place = U.get('place') ?? o.place; for (const n of place ? place.split('+') : []) { const P = await ctx.places.load(n); ctx.places.show(n); if (U.has('peel')) P.peel.value = +U.get('peel'); }
  const L = U.has('lights') ? Object.fromEntries(U.get('lights').split(',').map((s) => s.split(':').map(Number))) : o.lights; if (L) for (const P of ctx.places.all.values()) for (let i = 0; i < 6; i++) if (P.used[i]) P.setLight(i, L[i] ?? 0);
  const cam = num('cam', o.cam ?? [0, 1.5, 1.65]), to = num('to', o.to ?? [0, 8, 1.6]), a = v3(...cam), b = v3(...to); ctx.player.free = !!o.free || U.has('free'); ctx.player.teleport(v3(cam[0], cam[1], cam[2] - 1.65), 0); ctx.player.yaw = yawTo(a, b); ctx.player.pitch = Math.atan2(b.y - a.y, Math.hypot(b.x - a.x, b.z - a.z)); if (U.has('fov') || o.fov) ctx.player.fov = +(U.get('fov') ?? o.fov); ctx.camera.fov = ctx.player.fov; if (U.has('ev') || o.ev) ctx.post.set({ exposure: +(U.get('ev') ?? o.ev) }); if (U.has('torch')) ctx.player.torch(true); if (U.has('post')) ctx.post.set(Object.fromEntries(U.get('post').split(',').map((x) => { const [k, v] = x.split(':'); return [k, +v]; })));
  if (!o.modules?.includes('input')) ctx.player.lock('all'); ctx.camera.updateProjectionMatrix(); const fns = []; ctx.tick = (f) => { fns.push(f); return ctx; }; let last = performance.now(), run = true, frames = 0; ctx.pauseStage = () => { run = false; };
  ctx.advance = (sec, dt = 1 / 30) => { for (let t = 0; t < sec - 1e-6; t += dt) { ctx.step(dt); for (const f of fns) f(dt, ctx.clock.t); } ctx.draw(); }; // for exact pictures: page.evaluate('ctx.advance(2)')
  const loop = (n) => { if (!run) return; requestAnimationFrame(loop); const dt = Math.min(Math.max(n - last, 0) / 1000, 0.05); last = n; ctx.step(dt); for (const f of fns) f(dt, ctx.clock.t); ctx.draw(); if (++frames === 3) { window.__ready = true; if (U.has('still') || o.still) run = false; } };
  window.ctx = ctx; if (U.has('t')) ctx.advance(+U.get('t')); requestAnimationFrame(loop); return ctx;
}
