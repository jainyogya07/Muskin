// Old Muskin on the balcony, with the book in which everything is written that has been. The pages after today are empty.
import * as THREE from 'three';
import { createGuest } from './guest.js';
import { createThings } from '../fx/props.js';
import { POSES } from '../core/rig.js';
import { clamp, damp, noise, smooth, yawTo } from '../core/space.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), a = V(), b = V(), c = V(), q = new THREE.Quaternion(), qq = new THREE.Quaternion(), e = new THREE.Euler(), S = POSES.bStand, EASY = { index: 0.18, mid: 0.24, ring: 0.3, pinky: 0.36, thumb: 0.12 }, POINT = { index: 0.02, mid: 0.52, ring: 0.62, pinky: 0.66, thumb: 0.3 }, RAIL = { index: 0.62, mid: 0.62, ring: 0.62, pinky: 0.64, thumb: 0.5 };
Object.assign(POSES, {
  bRead: { ...S, neck: { fwd: 20 }, head: { fwd: -2, left: 2 } },
  bLean: { ...S, at: [0, -0.05, 0.05], hips: { fwd: 30 }, spine1: { fwd: 15 }, spine2: { fwd: 15 }, chest: { fwd: 12 }, neck: { fwd: 6 }, head: { fwd: -14, left: 3 }, arm: { fwd: 56, out: 24 }, fore: { bend: 26, turn: 20 }, grip: 0.5 },
  bBack: { hips: { fwd: -3 }, spine1: { fwd: -4 }, spine2: { fwd: -6 }, chest: { fwd: -7 }, neck: { fwd: -8 }, head: { fwd: -14, left: 5 } },
});
const W = 0.158, D = 0.112, N = 10;

/** B.read: his eyes are in the book (else on you). B.turnPage(), B.laugh(sec), B.lean(height of the rail, distance), B.show_(p): he turns the book to you. B.scream 0..1. B.has: the book is with him (false: B.book stays where it lies) */
export async function createOldMan(ctx, s) {
  const g = await createGuest(ctx, 'boodha'), T = await createThings(ctx, s, 'relics'), book = T.thing('oldbook', { h: 0 }), hd = { L: { p: V(), f: V(), n: V(), k: 0, g: EASY }, R: { p: V(), f: V(), n: V(), k: 0, g: EASY } }; await T.ready(); g.hand.L = hd.L; g.hand.R = hd.R; g.solid = false; s?.keep?.(() => B.dispose());
  // one leaf on its way from the right to the left
  const pg = new THREE.PlaneGeometry(W, 2 * D, N, 1).rotateX(-Math.PI / 2).translate(W / 2, 0, 0), leaf = new THREE.Mesh(pg, ctx.mats.actor({ color: 0xa8946c, roughness: 0.95 }, book.set, { side: THREE.DoubleSide, key: 'leaf' })); leaf.visible = false; leaf.castShadow = true; leaf.frustumCulled = false; leaf.position.y = 0.030; book.root.add(leaf); const X0 = pg.attributes.position.array.slice(); await leaf.material.userData.ready;
  let turn = 0, laugh = 0, rail = null, off = 0, offTo = 0, t = 0, own = 1; const eye = V();
  const at = (r, f, u, o) => { const y = g.yaw, sn = Math.sin(y), cs = Math.cos(y); return o.set(g.pos.x + cs * r + sn * f, g.pos.y + u, g.pos.z + sn * r - cs * f); }, loc = (x, y, z, o) => o.set(x, y, z).applyQuaternion(qq);
  const B = {
    g, book, leaf, read: false, scream: 0, has: true, get on() { return g.on; }, get pos() { return g.pos; }, get yaw() { return g.yaw; }, big: 0.1, onLeaf: null,
    show(on = true) { g.show(on); book.show(on || !B.has); return B; }, place(p, yaw) { g.place(p, yaw); return B; }, walkTo(p, v) { g.walkTo(p, v ?? 0.45); return B; },
    turnPage() { if (!turn) { turn = 1e-4; leaf.visible = true; B.onLeaf?.(); } return B; }, laugh(sec = 2.5) { laugh = sec; return B; }, show_(p) { offTo = 1; eye.copy(p); return B; },
    /** over the rail: h = its height above his feet, d = how far in front of him it is */ lean(h = 0.95, d = 0.34) { rail = { h, d }; if (B.has) book.show(false); g.to('bLean', 0.7); return B; }, rest() { rail = null; offTo = 0; laugh = 0; B.scream = 0; if (B.has) book.show(g.on); g.to('bStand', 0.6); return B; },
    update(dt, target) {
      t += dt; if (turn > 0) { turn += dt / 0.95; const k = clamp(turn), w = Math.PI * smooth(0, 1, k), P = pg.attributes.position, A = P.array, bow = Math.sin(k * Math.PI) * 0.55; for (let i = 0; i < P.count; i++) { const x = X0[i * 3], u = x / W, h = w - bow * u * u * (k < 0.5 ? 1 : 0.6); A[i * 3] = Math.cos(h) * x; A[i * 3 + 1] = Math.sin(h) * x + 0.0008; } P.needsUpdate = true; pg.computeVertexNormals(); if (turn >= 1) { turn = 0; leaf.visible = false; } }
      if (!g.on) return; const reading = B.read && !rail; if (g.pose === 'bStand' && reading) g.to('bRead', 0.8); else if (g.pose === 'bRead' && !reading) g.to('bStand', 0.6);
      // he laughs with his whole chest, without breath left at the end
      let ha = 0; if (laugh > 0) { laugh = Math.max(0, laugh - dt); const env = Math.min(1, laugh * 1.4); ha = env * (0.35 + 0.65 * Math.max(0, Math.sin(t * 27))); g.extra = [['bBack', 0.8 * env]]; g.smile = 1; } else { g.extra = null; g.smile = damp(g.smile, 0, 2, dt); } g.jaw = Math.max(damp(g.jaw, 0, 14, dt), 0.20 * (laugh > 0) + 0.28 * ha, B.scream); g.lids = B.scream > 0.5 ? -0.2 : 0;
      off = damp(off, offTo, 4, dt); own = damp(own, B.has && !rail ? 1 : 0, 9, dt); const sway = 0.004 * noise(t * 0.8), shake = 0.004 * noise(t * 7) /* old hands */;
      if (B.has && !rail) { // open on his left arm, a little below the breast; turned round to him who asks
        at(-0.02 + 0.10 * off, 0.335 + 0.10 * off, 1.075 + sway + 0.012 * ha + 0.06 * off, a); e.set(0.62 + shake - 1.95 * off, -g.yaw, 0.02 * noise(t * 0.6 + 4), 'YXZ'); qq.setFromEuler(e); if (off > 0.001) { q.setFromAxisAngle(V(0, 1, 0), Math.PI * off); qq.multiply(q); } book.root.position.copy(a); book.root.quaternion.copy(qq); book.set.fresh = false;
        const f = turn > 0 ? smooth(0.05, 0.85, turn) : 0, li = turn > 0 ? Math.sin(clamp(turn) * Math.PI) : 0; hd.L.p.copy(a).add(loc(-0.02, -0.014, 0.05, b)); loc(0, 1, 0, hd.L.n); loc(0.72, 0.0, -0.55, hd.L.f).normalize(); hd.L.g = EASY; hd.L.k = own * (1 - off * 0);
        hd.R.p.copy(a).add(loc(turn > 0 ? 0.135 - 0.24 * f : 0.118 + 0.012 * noise(t * 0.5), 0.052 + 0.10 * li, 0.075, b)); loc(0, -1, 0.1, hd.R.n).normalize(); loc(-0.55, -0.12, -0.82, hd.R.f).normalize(); hd.R.g = POINT; hd.R.k = own * (1 - 0.9 * off);
      } else if (rail) for (const [h, sd] of [[hd.L, -1], [hd.R, 1]]) { at(sd * 0.27, rail.d, rail.h + 0.012, h.p); h.n.set(0, -1, 0); at(sd * -0.1, 1, 0, b).sub(g.pos).setY(-0.25).normalize(); h.f.copy(b); h.g = RAIL; h.k = damp(h.k, 1, 6, dt); } else { hd.L.k = damp(hd.L.k, 0, 6, dt); hd.R.k = damp(hd.R.k, 0, 6, dt); }
      if (reading && target) { c.copy(book.root.position); } g.update(dt, reading ? c : target); void yawTo;
    },
    dispose() { book.root.remove(leaf); pg.dispose(); leaf.material.dispose(); g.dispose(); },
  };
  return B;
}
