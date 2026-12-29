// Shared set dressing of the living room: the double door to the hallway, the night behind the tall windows, chandelier, fire, television.
import { createNight } from '../fx/window.js';
import { createTV } from '../fx/tv.js';
import { v3, rad } from '../core/space.js';

export const LOUNGE_SOUNDS = ['tv_*', 'remote_click', 'plug_pull', 'crystal', 'fire_*', 'piano_*', 'sheet_fall', 'doors_burst', 'rain_far', 'thunder', 'handle', 'door_main_open', 'door_shut', 'door_creak', 'door_lock', 'blanket', 'cloth', 'plate', 'paper', 'st_carpet', 'br_*', 'heart', 'wood_creak'];
export const at = (x, y, z = 0) => v3(x, y, z);

export async function dressLounge(ctx, s, { state = 'a', hall = 'hall_a', tv = true, moon = 0.45, storm = 0.9 } = {}) {
  const P = ctx.places.get('baithak_' + state), H = ctx.places.get(hall), pt = (k) => P.meta.pt[k], n = (k) => P.node(k); for (let i = 0; i < 6; i++) P.setLight(i, 0); let w = moon;
  const night = createNight(ctx, { x: 7.2, y: -7, z: 4.2, w: 40, h: 14, dir: [0, 1], P: { setLight: (i, v) => P.setLight(4, w + v * storm) }, storm: 4 }); night.mesh.visible = false; s.fx(night); s.loop(() => { night.mesh.visible = P.group.visible; });
  const L = H.node('door_lounge_l'), R = H.node('door_lounge_r'), l2 = n('door_in_l'), r2 = n('door_in_r'), sync = () => { if (l2) l2.rotation.y = L.rotation.y; if (r2) r2.rotation.y = R.rotation.y; }; s.loop(sync); s.keep(() => { L.rotation.y = R.rotation.y = 0; sync(); ctx.world.solid('door_lounge', true); });
  const T = tv ? s.fx(createTV(ctx, P)) : null, mid = at(2.05, 3.0, 1.2);
  const K = {
    P, H, night, tv: T, pt, n, mid, get moon() { return w; }, set moon(v) { w = v; P.setLight(4, v); },
    door: {
      l: L, r: R, set(k) { L.rotation.y = rad(88) * k; R.rotation.y = -rad(88) * k; sync(); ctx.world.solid('door_lounge', k < 0.5); }, get k() { return L.rotation.y / rad(88); },
      async open(sec = 2.6, { sound = 'door_main_open', v = 0.7, rate = 1.15, e = 'inOut' } = {}) { ctx.places.show(P.name, true); if (sound) ctx.audio?.play?.(sound, { at: mid, v, rate }); const a = K.door.k; ctx.world.solid('door_lounge', false); await s.tween(sec, (k) => { K.door.set(Math.max(0.51, 0) && a + (1 - a) * k); ctx.world.solid('door_lounge', false); }, e); },
      async shut(sec = 1.6, { sound = 'door_shut', v = 1, lock = false, hide = null, e = 'inOut' } = {}) { const a = K.door.k; await s.tween(sec, (k) => { L.rotation.y = rad(88) * a * (1 - k); R.rotation.y = -rad(88) * a * (1 - k); }, e); sync(); ctx.world.solid('door_lounge', true); if (sound) ctx.audio?.play?.(sound, { at: mid, v }); if (lock) ctx.audio?.play?.('door_lock', { at: mid, delay: 0.35 }); if (hide) ctx.places.show(hide, false); },
    },
    /** many lights at once: {group: level} */
    lights(o, sec = 1) { for (const k in o) sec ? P.lightTo(+k, o[k], sec) : P.setLight(+k, o[k]); },
    /** which side of the door is he on? */
    inside: () => ctx.player.pos.x > 2.45, inHall: () => ctx.player.pos.x < 1.75,
  };
  s.keep(ctx.places.gate(H, P, [1.9, 2.3, 0, 2.2, 3.7, 2.62], { sweep: [1.8, 2.2, 0, 3.0, 3.8, 2.7], open: () => K.door.k > 0.004 })); K.door.set(0); return K;
}
