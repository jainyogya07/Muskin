// contact sheet of first person poses: ?kind=axe&poses=idle,a0,a1,…&torch=1
import { stage } from './stage.js';
import { createHands } from '../src/actors/hands.js';
const U = new URLSearchParams(location.search), ctx = await stage({ place: 'hall_b', cam: [0, 5, 1.65], to: [0, 9, 1.7] }); ctx.pauseStage(); window.__ready = false;
const h = window.h = await createHands(ctx), names = (U.get('poses') ?? 'idle').split(','), w = innerWidth, H = innerHeight, cols = +(U.get('cols') ?? 3), sheet = document.createElement('canvas'), W = Math.floor(w / cols), hh = Math.floor(W * 9 / 16); sheet.width = w; sheet.height = H; sheet.style.cssText = 'position:fixed;inset:0;z-index:99'; const g = sheet.getContext('2d'); g.font = '16px sans-serif'; g.fillStyle = '#fff';
if (U.has('thread')) { ctx.flags = { ...(ctx.flags ?? {}), thread: true }; } h.hold(U.get('kind') ?? 'axe'); ctx.advance(0.4); for (let k = 0; k < 5; k++) { h.update(1 / 30); await new Promise((r) => setTimeout(r, 120)); }
for (let i = 0; i < names.length; i++) { h.stand(names[i]); for (let k = 0; k < 30; k++) h.update(1 / 30); ctx.draw(); const c = ctx.renderer.domElement, sw = Math.min(c.width, c.height * 16 / 9), sh = sw * 9 / 16; g.drawImage(c, (c.width - sw) / 2, (c.height - sh) / 2, sw, sh, (i % cols) * W, Math.floor(i / cols) * hh, W, hh); g.fillText(names[i], (i % cols) * W + 8, Math.floor(i / cols) * hh + 20); }
document.body.appendChild(sheet); window.__ready = true;
