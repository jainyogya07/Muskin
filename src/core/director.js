// Memory of the game: where the player was (save), which scares have been, how frightened Muskin is (heart, breath, hands).
import { clamp, damp } from './space.js';
const KEY = 'muskin.save';
export function createDirector(ctx) {
  let mem = null; const seen = new Set(), rd = () => { try { return JSON.parse(localStorage.getItem(KEY)); } catch { return mem; } }; let calm = 0;
  const d = {
    at: null, fear: 0, base: 0, last: -99,
    save(name) { const id = ctx.sceneId; d.at = name === id ? null : name; const s = { scene: id, at: d.at, flags: { ...ctx.flags } }; mem = s; try { localStorage.setItem(KEY, JSON.stringify(s)); } catch { /* no storage: it lasts until the page is closed */ } },
    load() { const s = rd() ?? mem; return s?.scene ? s : null; }, clear() { mem = null; d.at = null; seen.clear(); try { localStorage.removeItem(KEY); } catch { /* same */ } },
    scare(id) { seen.add(id); d.last = ctx.clock.t; d.fear = 1; calm = 4; }, seen: (id) => seen.has(id),
    /** 0 calm .. 1 terror: stays for a while, then falls to the level of the scene */
    scared(k) { d.fear = Math.max(d.fear, k); calm = Math.max(calm, 1.5); }, level(k) { d.base = k; },
    update(dt) {
      calm = Math.max(0, calm - dt); if (!calm) d.fear = damp(d.fear, d.base, 0.35, dt); const c = ctx.combat?.state, hurt = c ? 1 - c.hp / c.max : 0, k = clamp(Math.max(d.fear, hurt * 0.9)); d.now = k;
      ctx.audio?.heart?.(k > 0.12 ? k : 0); if (ctx.hands) ctx.hands.fear = k; if (!c || (!c.holding && !c.winded)) { const b = k > 0.55 ? 'scared' : k > 0.22 ? 'calm' : 'none'; if (b !== d.br) { d.br = b; ctx.audio?.breath?.(b); } } else d.br = null;
    },
  };
  return d;
}
