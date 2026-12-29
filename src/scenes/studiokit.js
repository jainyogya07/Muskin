// Shared set dressing of the fourth loop: the red wool that runs through the house, and the painting room behind the small door of the hallway.
import { createThread } from '../fx/chain.js';
import { createNight } from '../fx/window.js';
import { v3, rad, noise } from '../core/space.js';

export const STUDIO_SOUNDS = ['rain_far', 'thunder', 'wind', 'handle', 'door_creak', 'door_shut', 'door_lock', 'st_*', 'floor_creak', 'wood_creak', 'cloth', 'br_*', 'heart', 'paper', 'glass_*', 'mu_*'];
/** from the ball beside the old woman's chair past the mirror, through the double door, up the hallway, under the small door */
const HALL = [[7.05, 4.1, 0.045], [6.6, 4.3], [5.9, 4.55], [4.7, 4.5], [3.5, 3.85], [2.75, 3.2], [1.5, 2.95], [0.35, 3.5], [-0.25, 5.3], [0.4, 7.6], [-0.25, 9.7], [-0.9, 11.5], [-1.62, 12.42], [-2.3, 12.6]], IN = [[-2.3, 12.6], [-3.4, 12.74], [-4.7, 12.2], [-5.9, 11.05], [-6.72, 10.26], [-6.93, 10.18]];
export const hallWool = (ctx, s, { from = 0 } = {}) => { const w = createThread(ctx, HALL.slice(from)); s.keep(w); s.loop((dt) => w.update(dt)); return w; };
export const studioWool = (ctx, s) => { const w = createThread(ctx, IN); s.keep(w); s.loop((dt) => w.update(dt)); return w; };

/** the small door: in the hallway it is part of the wall (always shut), the studio has a real one. open: the real one takes over */
export function cloakDoor(ctx, s, S) {
  const n = S.P.node('door_st'), leaf = ctx.places.cut('hall_b', (x, y, z) => x < -1.95 && x > -2.16 && y > 12.09 && y < 13.11 && z < 2.21, 'cloak'), at = v3(-2.0, 12.95, 1.05), W = ctx.places.get('hall_b')?.solids ?? []; let box = null; const wall = W.find((c) => c.b && Math.abs(c.b[1] - 11.04) < 0.02 && c.b[3] > 17); if (wall) wall.id = 'wall_nw';
  const D = {
    node: n, at, /** real: the painted leaf goes, the real one hangs there (both places are needed) */ real(on) { leaf(!on); ctx.world.solid('wall_nw', !on); if (on && !box) box = [ctx.world.add({ b: [-2.17, 11.04, -1.9, 12.1], z: [0, 5.2] }), ctx.world.add({ b: [-2.17, 13.1, -1.9, 17.8], z: [0, 5.2] })]; if (!on && box) { box.forEach((b) => b.remove()); box = null; } },
    async open(sec = 1.9, deg = 96) { A()?.play?.('handle', { at }); await s.wait(0.3); A()?.play?.('door_creak', { at }); ctx.world.solid('door_st', false); await s.door(n, deg, sec); }, async shut(sec = 0.9, { sound = 'door_shut', v = 1 } = {}) { await s.door(n, 0, sec, { ease: 'in' }); if (sound) A()?.play?.(sound, { at, v }); ctx.world.solid('door_st', true); }, set(deg) { n.rotation.y = rad(deg); ctx.world.solid('door_st', Math.abs(deg) < 30); },
  }; const A = () => ctx.audio; s.keep(() => { D.real(false); D.set(0); }); s.keep(ctx.places.gate(ctx.places.get('hall_b'), S.P, [-2.62, 12.1, 0, -1.9, 13.1, 2.25], { sweep: [-3.8, 11.9, 0, -1.7, 13.3, 2.4] })); D.set(0); return D;
}

export function dressStudio(ctx, s, { lamp = 0, sky = 0.35, moon = 0.75, bed = true } = {}) {
  const P = ctx.places.get('studio'), n = (k) => P.node(k), pt = (k) => P.meta.pt[k]; for (let i = 0; i < 6; i++) P.setLight(i, 0); P.setLight(0, lamp); P.setLight(3, sky);
  const night = createNight(ctx, { x: -6, y: 27, z: 9, w: 46, h: 26, dir: [0, -1], P, storm: 5 }); s.fx(night); if (bed) { ctx.audio?.room?.('hall'); ctx.audio?.bed?.(null, 2); s.sound('rain_far', { loop: true, v: 0.9 }); }
  const S = { P, night, n, pt, moon, /** which pose the little wooden man has */ lay(i) { for (let k = 0; k < 4; k++) { const o = n('lay_' + k); if (o) o.visible = k === i; } S.pose = i; }, pose: 0 }; S.lay(0); s.keep(() => S.lay(0)); s.loop((dt, t) => { P.setLight(4, S.moon * (0.62 + 0.55 * noise(t * 0.13) + 0.12 * noise(t * 0.41 + 7))); }); /* clouds */ return S;
}
