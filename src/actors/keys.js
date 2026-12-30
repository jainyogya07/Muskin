// Keys instead of teeth. For one flash of lightning, in every mouth at the table: small old keys, each in the place of one tooth.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { rand } from '../core/space.js';

const m4 = new THREE.Matrix4(), p = new THREE.Vector3(), q = new THREE.Quaternion(), s = new THREE.Vector3(), X = new THREE.Vector3(), Y = new THREE.Vector3(), Z = new THREE.Vector3(); let KEY = null;
/** 10 mm long, out of the gum along +y: shank with two rings, and at its end the bit with its cuts */
function key() {
  if (KEY) return KEY; const u = 0.001, c = (r, h, y, n = 7) => new THREE.CylinderGeometry(r * u, r * u, h * u, n, 1).translate(0, y * u, 0), b = (w, h, t, x, y) => new THREE.BoxGeometry(w * u, h * u, t * u).translate(x * u, y * u, 0);
  KEY = mergeGeometries([c(0.85, 14, 4.5), c(1.45, 0.9, 0.2), c(1.25, 0.7, 1.6), c(1.05, 1.0, 11.3), b(3.4, 1.15, 0.75, 2.0, 10.4), b(2.5, 1.0, 0.75, 1.6, 9.2), b(3.6, 1.25, 0.75, 2.1, 7.9), b(1.5, 0.8, 0.75, 1.2, 6.8)].map((g) => g.toNonIndexed())); return KEY;
}
/** the teeth of a face of people.py: [{ c middle, o outwards, up (its row: +1 above), n } …] in metres from the joint of the head, and how the jaw carries the lower ones */
export function teethOf(g) {
  const m = g.meshes.find((x) => x.name === g.root.name), G = m.geometry, P = G.attributes.position, F = G.attributes._fid, J = G.attributes._jaw, U = G.attributes.uv, I = G.index, Q = g.uQ.value, n = P.count, par = new Int32Array(n).map((_, i) => i), f = (i) => { while (par[i] !== i) i = par[i] = par[par[i]]; return i; }, at = new Map();
  const is = (i) => F.getX(i) > 0.6 && F.getX(i) < 0.9 && U.getX(i) > 0.7505 && U.getX(i) < 0.8435; for (let i = 0; i < n; i++) if (is(i)) { const k = `${P.getX(i).toFixed(4)},${P.getY(i).toFixed(4)},${P.getZ(i).toFixed(4)}`; if (at.has(k)) par[f(i)] = f(at.get(k)); else at.set(k, i); }
  for (let i = 0; i < I.count; i += 3) { const a = I.getX(i), b = I.getX(i + 1), c = I.getX(i + 2); if (is(a) && is(b) && is(c)) { par[f(a)] = f(b); par[f(b)] = f(c); } }
  const T = new Map(), j = g.rig.i.head * 3, H = [g.rig.M[j], g.rig.M[j + 1], g.rig.M[j + 2]]; for (let i = 0; i < n; i++) if (is(i)) { const r = f(i); let t = T.get(r); if (!t) T.set(r, t = { c: new THREE.Vector3(), d: new THREE.Vector3(), n: 0 }); t.c.x += P.getX(i) * Q.w + Q.x - H[0]; t.c.y += P.getY(i) * Q.w + Q.y - H[1]; t.c.z += P.getZ(i) * Q.w + Q.z - H[2]; t.d.x += J.getX(i) * 0.05; t.d.y += J.getY(i) * 0.05; t.d.z += J.getZ(i) * 0.05; t.n++; }
  const L = [...T.values()].filter((t) => t.n > 8); let zb = -1; for (const t of L) { t.c.divideScalar(t.n); t.d.divideScalar(t.n); zb = Math.max(zb, t.c.z); } for (const t of L) { t.up = t.d.y < -0.004 ? -1 : 1; t.o = new THREE.Vector3(t.c.x, 0, t.c.z - zb - 0.004).normalize(); } return L;
}
/** K.show(on): the teeth go, the keys are there. Call K.update() after g.update() while they are shown */
export async function createKeys(ctx, g) {
  const L = teethOf(g), mat = ctx.mats.actor({ color: 0x8d6a35, roughness: 0.42, metalness: 1 }, g.set, { key: 'toothkey' }), mesh = new THREE.InstancedMesh(key(), mat, L.length), bone = g.rig.bone('head'), col = new THREE.Color(); await mat.userData.ready; mesh.visible = false; mesh.frustumCulled = false; mesh.castShadow = false; bone.add(mesh);
  L.forEach((t, i) => { t.a = (rand() - 0.5) * 1.5 + (rand() < 0.35 ? Math.PI : 0); t.k = 0.86 + rand() * 0.34; t.w = (rand() - 0.5) * 0.24; const v = 0.55 + rand() * 0.75, iron = rand() < 0.4; mesh.setColorAt(i, col.setRGB(...(iron ? [0.42 * v, 0.40 * v, 0.40 * v] : [v, 0.80 * v, 0.62 * v]))); });
  const K = { mesh, on: false, n: L.length, show(on = true) { K.on = mesh.visible = on; g.keys = on ? 1 : 0; if (on) K.update(); return K; },
    update() { if (!K.on) return; const jw = g.uFace.value.x; L.forEach((t, i) => { Y.set(t.o.x * 0.16 + t.w, -t.up, t.o.z * 0.16 + t.w * 0.5).normalize(); X.copy(t.o).addScaledVector(Y, -t.o.dot(Y)).normalize(); Z.crossVectors(X, Y); m4.makeBasis(X, Y, Z); q.setFromRotationMatrix(m4).multiply(new THREE.Quaternion().setFromAxisAngle(s.set(0, 1, 0), t.a + Math.PI / 2)); p.copy(t.c).addScaledVector(t.d, jw).addScaledVector(Y, -0.0045); mesh.setMatrixAt(i, m4.compose(p, q, s.setScalar(t.k))); }); mesh.instanceMatrix.needsUpdate = true; },
    dispose() { bone.remove(mesh); mat.dispose(); mesh.dispose(); g.keys = 0; } };
  return K;
}
