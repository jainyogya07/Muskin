// Shared set dressing of the left bedroom: made or slept-in bed, lamp, night behind the window, lying down and getting up, holding a paper in front of the eyes.
import * as THREE from 'three';
import { createNight } from '../fx/window.js';
import { v3, rad, clamp } from '../core/space.js';

export const ROOM_SOUNDS = ['bed_bedroom', 'rain_far', 'thunder', 'bed_creak', 'blanket', 'lamp_click', 'clock_tick', 'door_*', 'handle', 'paper', 'paper_peel', 'biscuit_bite', 'spit', 'bag', 'drawer', 'intercom_*', 'br_*', 'heart', 'st_*', 'cloth', 'squeeze', 'floor_creak', 'wood_creak'];
export async function dressBedroom(ctx, s, { state = 'a', lamp = 1, moon = 0.07, hall = 0, soft = 0.15, slept = false, stump = false, bed = true } = {}) {
  const P = ctx.places.get('bedroom_' + state), n = (k) => P.node(k), pt = (k) => P.meta.pt[k]; const show = (k, on) => { const o = n(k); if (o) o.visible = on; };
  P.setLight(0, lamp); P.setLight(1, moon); P.setLight(2, hall); P.setLight(3, soft); P.setLight(4, 0); if (bed) { ctx.audio?.room?.('bedroom'); ctx.audio?.bed?.('bed_bedroom', 2); }
  const night = createNight(ctx, { x: -5.4, y: -8, dir: [0, 1], stump, P, storm: 4 }), wx = pt('win'); s.fx(night); const rain = s.sound('rain_far', { loop: true, v: 1 }); let tick = 0, k = 0; s.loop((dt) => { if (P.group.visible && (tick -= dt) < 0) { tick = 1; ctx.audio?.play?.('clock_tick', { at: v3(...P.meta.clock), v: 0.8, rate: k++ & 1 ? 0.94 : 1 }); } });
  const R = {
    P, night, rain, wx, slept(on) { if (n('bedding_slept')) { show('bedding', !on); show('quilt', !on); show('bedding_slept', on); show('quilt_slept', on); } },
    /** head on the pillow, looking at the ceiling */
    lieEye: v3(...pt('lie')), sitEye: v3(...pt('sit')),
    async lie(sec = 2.2) { const pl = ctx.player; pl.lock('all'); pl.crouch(false); const from = pl.eye.clone(), mid = R.sitEye, e = new THREE.Vector3(); ctx.audio?.play?.('bed_creak'); const y0 = pl.yaw, p0 = pl.pitch, dy = Math.atan2(Math.sin(rad(90) - y0), Math.cos(rad(90) - y0)); await s.tween(sec, (q) => { const a = clamp(q * 2), b = clamp(q * 2 - 1); e.lerpVectors(from, mid, a).lerp(R.lieEye, b * b * (3 - 2 * b)); pl.hidden = { eye: e }; pl.yaw = y0 + dy * clamp(q * 1.5); pl.pitch = p0 * (1 - q) + 1.12 * q * q; pl.roll = 0.10 * Math.sin(q * 3.14); }); ctx.audio?.play?.('blanket'); R.slept(true); },
    down() { const pl = ctx.player; pl.lock('all'); pl.yaw = rad(90); pl.pitch = 1.12; pl.hidden = { eye: R.lieEye.clone() }; R.slept(true); },
    async sit(sec = 1.6, yaw = 55) { const pl = ctx.player, a = pl.eye.clone(), e = new THREE.Vector3(), y0 = pl.yaw, p0 = pl.pitch; ctx.audio?.play?.('bed_creak'); ctx.audio?.play?.('blanket'); await s.tween(sec, (q) => { e.lerpVectors(a, R.sitEye, q); e.y += 0.10 * Math.sin(q * 3.14); pl.hidden = { eye: e }; pl.pitch = p0 * (1 - q); pl.yaw = y0 + (rad(yaw) - y0) * q; pl.roll = -0.08 * Math.sin(q * 3.14); }); pl.roll = 0; },
    async stand(sec = 1.0) { const pl = ctx.player, a = pl.eye.clone(), to = pt('bed_side'), b = v3(to[0], to[1], 1.65), e = new THREE.Vector3(); ctx.audio?.play?.('bed_creak'); await s.tween(sec, (q) => { e.lerpVectors(a, b, q); e.y -= 0.05 * Math.sin(q * 3.14); pl.hidden = { eye: e }; }); const y = pl.yaw * 180 / Math.PI, p = pl.pitch; pl.teleport(v3(to[0], to[1], 0), y); pl.pitch = p; pl.hidden = null; pl.height = 1.65; pl.lock('none'); ctx.audio?.step?.('wood', { at: pl.pos, who: 'muskin' }); },
    async lamp(on) { ctx.audio?.play?.('lamp_click', { at: n('lamp') }); if (on) { P.setLight(0, 0.7); await s.wait(0.05); P.setLight(0, 0.1); await s.wait(0.06); } P.lightTo(0, on ? 1 : 0, 0.06); },
    /** the old intercom on the wall talks */
    async owner(id) { const at = n('intercom'), d = n('lamp_dot'); ctx.audio?.play?.('intercom_on', { at }); const b = s.sound('intercom_bed', { at, loop: true, v: 0.7 }); void d; await s.wait(0.35); await s.say(id, { at }); b?.stop?.(0.3); ctx.audio?.play?.('intercom_off', { at }); },
  };
  s.keep(() => { ctx.player.hidden = null; ctx.player.roll = 0; }); return R;
}

/** door between the bedroom and the hallway */
export function bedDoor(ctx, s, hall) {
  const H = ctx.places.get(hall), d = H.node('door_bed'), back = [...ctx.places.all.values()].filter((p) => p.fam === 'bedroom' && p.node('door_in')).map((p) => p.node('door_in')); s.loop(() => { for (const b of back) b.rotation.y = d.rotation.y; }); for (const R of ctx.places.all.values()) if (R.fam === 'bedroom') s.keep(ctx.places.gate(H, R, [-3.17, 2.25, 0, -1.9, 3.25, 2.45], { sweep: [-4.3, 2.1, 0, -0.8, 3.4, 2.6] })); d.rotation.y = 0; if (!H.group.visible) ctx.places.show(hall, ['door_bed']); ctx.world.solid('door_bed', true);
  return {
    node: d, async open(R) { ctx.audio?.play?.('handle', { at: d }); await s.wait(0.25); ctx.places.show(hall, true); ctx.world.solid('door_bed', false); R?.P.lightTo(2, 1, 1.2); await s.door(d, 92, 1.5, { sound: 'door_creak' }); },
    async shut(R, slow = 2.2) { await s.door(d, 0, slow, { sound: 'door_creak' }); ctx.audio?.play?.('door_shut', { at: d }); ctx.world.solid('door_bed', true); R?.P.setLight(2, 0); if (R) ctx.places.show(R.P.name, false); },
    set(on) { d.rotation.y = on ? rad(92) : 0; ctx.world.solid('door_bed', !on); },
  };
}

const q0 = new THREE.Quaternion(), q1 = new THREE.Quaternion(), p0 = new THREE.Vector3(), p1 = new THREE.Vector3(), tilt = new THREE.Quaternion().setFromEuler(new THREE.Euler(1.32, 0, 0));
/** take a paper from where it lies, look at it, and put it back (or keep it) */
export async function look(ctx, s, paper, { sec = 2.6, dist = 0.34, down = 0.035, back = true, flip = null, wait = null } = {}) {
  const m = paper.mesh, cam = ctx.camera, was = ctx.player.locked; ctx.player.lock('all'); m.updateMatrixWorld(true); m.getWorldPosition(p0); m.getWorldQuaternion(q0); const a = p0.clone(), qa = q0.clone(); let turn = 0; ctx.audio?.play?.('paper', { v: 0.8 }); ctx.hands && (ctx.hands.object.visible = false);
  const step = (k) => { p1.set(0, -down, -dist).applyMatrix4(cam.matrixWorld); q1.copy(cam.quaternion).multiply(tilt); if (turn) q1.multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), turn)); m.position.lerpVectors(a, p1, k); m.quaternion.slerpQuaternions(qa, q1, k); };
  await s.tween(0.55, step); const hold = s.loop(() => step(1)); if (flip) { await s.wait(flip.after ?? 1.2); ctx.audio?.play?.('card_flip'); await s.tween(0.5, (k) => { turn = Math.PI * k; }); } if (wait) await wait(); else await s.wait(sec); hold(); if (back) await s.tween(0.45, (k) => step(1 - k)); else m.visible = false; ctx.hands && (ctx.hands.object.visible = true); ctx.player.lock(was);
}
