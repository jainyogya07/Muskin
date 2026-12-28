// The hidden corridor behind the hallway wall: swinging bulb, light through the cracks, hand prints of children.
import { v3 } from '../core/space.js';
export const CORR_SOUNDS = ['bed_corridor', 'wood_creak', 'kids_giggle', 'kids_giggle_b', 'panel_open', 'panel_shut', 'crowd_whisper'];
export function dressCorridor(ctx, s, { bulb = 1, cracks = 0.5, prints = 0.5, yard = 0.5, swing = 0.16, bed = true } = {}) {
  const P = ctx.places.get('corridor'), n = P.node('bulb'), C = { P, bulb, swing, t: 0, buzz: 0 }; if (bed) { ctx.audio?.room?.('corridor'); ctx.audio?.bed?.('bed_corridor', 1.5); } P.setLight(3, cracks); P.setLight(4, prints); P.setLight(5, yard);
  // three baked places of the bulb are mixed, so the light and its shadows really swing
  s.loop((dt) => { C.t += dt; C.swing += (0.10 - C.swing) * dt * 0.05; const a = C.swing * Math.cos(C.t * 3.98) / 0.42 * 0.42, x = Math.max(-1, Math.min(1, a / 0.42)); if (n) n.rotation.z = Math.asin(Math.max(-0.9, Math.min(0.9, a / 0.62))); C.buzz = Math.max(0, C.buzz - dt); const k = C.bulb * (C.buzz > 0 ? 0.35 + 0.65 * (Math.sin(C.t * 71) > 0) : 0.96 + 0.04 * Math.sin(C.t * 47)); P.level[0] = k * Math.max(0, -x); P.level[1] = k * (1 - Math.abs(x)); P.level[2] = k * Math.max(0, x); });
  C.kids = (y = 6, x = -3.0, z = 0.8) => v3(x, y, z); return C;
}
/** the panel in the hallway wall: sinks in, slides away */
export function wallPanel(ctx, s) {
  const H = ctx.places.get('hall_b'), n = H.node('panel_n'), x0 = n.position.x, z0 = n.position.z, at = v3(-1.95, 4.45, 1.1), set = (k) => { const a = Math.min(1, k * 4), b = Math.max(0, (k - 0.25) / 0.75); n.position.x = x0 - 0.115 * a; n.position.z = z0 - 0.83 * b; }; s.keep(() => { set(0); ctx.world.solid('panel', true); });
  return { at, set, async open(sec = 1.5) { ctx.audio?.play?.('panel_open', { at }); ctx.places.show('corridor', true); ctx.world.solid('panel', false); await s.tween(sec, set); }, async shut(sec = 0.7) { ctx.audio?.play?.('panel_shut', { at }); await s.tween(sec, (k) => set(1 - k)); ctx.world.solid('panel', true); } };
}

/** the corridor runs through the place where the stairs are: only one of them is there at a time */
export function halves(ctx) { const st = ctx.places.cut('hall_b', (x, y) => x < -2.19 && y > 7 && y < 9.3), co = ctx.places.cut('corridor', (x, y) => y > 6.9); return { hall() { st(true); co(false); }, corridor() { st(false); co(true); } }; }
