// What a picture has to draw. Every room is one mesh per material: few draws, but then the vertex shader would also run for everything behind his back.
// So the triangles of the long meshes lie sorted in cells, and each picture (his eye, his torch, a mirror) draws only the stretch from the first to the last cell that it sees.
// A gate is a door between two rooms: from one of them, the other is only what the opening shows. Neither costs a single extra draw.
import * as THREE from 'three';

const MIN = 900, LONG = 4.5, WIDE = 7.5, PAD = 0.25;
export function createCells(ctx) {
  const V = THREE.Vector3, gates = new Set(), cams = new WeakMap(), m4 = new THREE.Matrix4(), bx = new THREE.Box3(), a = new V(), b = new V(), e = new V(), mid = new V(), q = Array.from({ length: 4 }, () => new V()), sp = new THREE.Sphere(), off = []; let live = false, hidden = [];

  /** sorts the triangles of one mesh. Its place in the house must be known; group = what may be pushed about later as a whole (the road) */
  function split(o, group) {
    const g = o.geometry, ix = g.index, p = g.attributes.position; if (!ix || o.userData.cells || g.userData.cut || ix.count < MIN * 3 || o.isSkinnedMesh || o.isInstancedMesh) return;
    if (!g.boundingBox) g.computeBoundingBox(); bx.copy(g.boundingBox).applyMatrix4(o.matrixWorld); const X = bx.max.x - bx.min.x, Z = bx.max.z - bx.min.z, L = Math.max(X, Z); if (L < LONG) return;
    const ax = X > Z, CELL = Math.max(1.9, L / 100), rows = Math.max(2, Math.ceil(L / CELL)), two = Math.min(X, Z) > WIDE, n = rows * (two ? 2 : 1), o0 = ax ? bx.min.x : bx.min.z, half = ax ? (bx.min.z + bx.max.z) / 2 : (bx.min.x + bx.max.x) / 2, W = new Float32Array(p.count * 3);
    for (let i = 0; i < p.count; i++) { a.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld); W[i * 3] = a.x; W[i * 3 + 1] = a.y; W[i * 3 + 2] = a.z; }
    const src = ix.array, T = src.length / 3, cell = new Uint8Array(T), num = new Uint32Array(n + 1), box = new Float32Array(n * 6); for (let c = 0; c < n; c++) for (let k = 0; k < 3; k++) { box[c * 6 + k] = 1e9; box[c * 6 + 3 + k] = -1e9; }
    for (let t = 0; t < T; t++) { let x = 0, z = 0; for (let k = 0; k < 3; k++) { const i = src[t * 3 + k] * 3; x += W[i]; z += W[i + 2]; } const r = Math.min(rows - 1, Math.max(0, Math.floor(((ax ? x : z) / 3 - o0) / CELL))), c = (cell[t] = two && (ax ? z : x) / 3 > half ? n - 1 - r : r); num[c + 1]++; for (let k = 0; k < 3; k++) { const i = src[t * 3 + k] * 3; for (let d = 0; d < 3; d++) { const v = W[i + d]; if (v < box[c * 6 + d]) box[c * 6 + d] = v; if (v > box[c * 6 + 3 + d]) box[c * 6 + 3 + d] = v; } } }
    for (let c = 0; c < n; c++) num[c + 1] += num[c]; const at = num.slice(), out = new src.constructor(src.length); for (let t = 0; t < T; t++) { const w = at[cell[t]]++ * 3; out[w] = src[t * 3]; out[w + 1] = src[t * 3 + 1]; out[w + 2] = src[t * 3 + 2]; } src.set(out);
    for (let i = 0; i < box.length; i++) box[i] += i % 6 < 3 ? -PAD : PAD; const C = (o.userData.cells = { n, box, full: num.slice(), num }); hook(o, C, group);
  }
  /** a part of the mesh was cut out (places.cut): keep(t) = is triangle t still there? */
  function refit(o, keep) { const C = o.userData.cells; if (!C) return; let k = 0; for (let c = 0, t = 0; c < C.n; c++) { C.num[c] = k; for (; t < C.full[c + 1]; t++) if (keep(t)) k++; } C.num[C.n] = k; }

  const view = (cam) => { let c = cams.get(cam); if (!c) cams.set(cam, (c = { f: new THREE.Frustum(), t: -1 })); const t = ctx.renderer.info.render.frame; if (c.t !== t) { c.t = t; c.f.setFromProjectionMatrix(m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); } return c.f.planes; };
  const seen = (pl, n, B, i, m, d) => { for (let k = 0; k < n; k++) { const p = pl[k], N = p.normal; if (N.dot(d) + N.x * (N.x > 0 ? B[i + 3] : B[i]) + N.y * (N.y > 0 ? B[i + 4] : B[i + 1]) + N.z * (N.z > 0 ? B[i + 5] : B[i + 2]) + p.constant < -m) return false; } return true; };
  function range(o, C, cam, sh, d) { if (api.off) return; const pl = view(cam), slit = live && o.userData.slit?.on ? o.userData.slit : null; let lo = -1, hi = -1; for (let c = 0; c < C.n; c++) { if (C.num[c + 1] === C.num[c] || !seen(pl, sh ? 5 : 6, C.box, c * 6, 0, d) || (slit && !seen(slit.pl, 5, C.box, c * 6, sh ? 0.3 : 0, d))) continue; if (lo < 0) lo = c; hi = c; } const g = o.geometry; if (lo < 0) { g.drawRange.start = 0; g.drawRange.count = 0; } else { g.drawRange.start = C.num[lo] * 3; g.drawRange.count = (C.num[hi + 1] - C.num[lo]) * 3; } }
  function hook(o, C, group) { const d = group.position; const back = () => { o.geometry.drawRange.start = 0; o.geometry.drawRange.count = C.num[C.n] * 3; }; o.onBeforeRender = (r, s, cam) => range(o, C, cam, false, d); o.onBeforeShadow = (r, x, cam, sc) => range(o, C, sc, true, d); o.onAfterRender = o.onAfterShadow = back; back(); }

  /** a door between the places A and B. box = the opening [x0,y0,z0,x1,y1,z1] in house numbers (thin along x or y), sweep = where its leaves can be, open() = can one look through? */
  function gate(A, B, box, { sweep = box, open = () => true } = {}) { const G = { A, B, box, open, sw: new THREE.Box3(new V(sweep[0], sweep[2], -sweep[4]), new V(sweep[3], sweep[5], -sweep[1])), pl: Array.from({ length: 5 }, () => new THREE.Plane()), on: false }; gates.add(G); return () => { gates.delete(G); for (const P of [A, B]) for (const m of P.meshes ?? []) if (m.userData.slit === G) m.userData.slit = null; }; }
  /** before his own picture: the rooms behind doors */
  function cull(cam) {
    live = true; hidden.length = 0; if (!gates.size || api.off) return; cam.updateMatrixWorld(); const here = ctx.places.placeAt(cam.position), x = cam.position.x, y = -cam.position.z, f = new THREE.Frustum().setFromProjectionMatrix(m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    for (const G of gates) {
      G.on = false; const P = here === G.A ? G.B : here === G.B ? G.A : null, B = G.box; if (!P || !P.group.visible || P.part) continue; if (x > B[0] - 0.4 && x < B[3] + 0.4 && y > B[1] - 0.3 && y < B[4] + 0.3) continue;
      if (!f.intersectsBox(G.sw) || !G.open()) { P.group.visible = false; hidden.push(P); continue; }
      const thin = B[3] - B[0] < B[4] - B[1]; e.copy(cam.position); if (thin) { const w = x < (B[0] + B[3]) / 2 ? B[3] : B[0]; q[0].set(w, B[2], -B[1]); q[1].set(w, B[2], -B[4]); q[2].set(w, B[5], -B[4]); q[3].set(w, B[5], -B[1]); } else { const w = -(y < (B[1] + B[4]) / 2 ? B[4] : B[1]); q[0].set(B[0], B[2], w); q[1].set(B[3], B[2], w); q[2].set(B[3], B[5], w); q[3].set(B[0], B[5], w); }
      mid.copy(q[0]).add(q[2]).multiplyScalar(0.5); for (let i = 0; i < 4; i++) { const p = G.pl[i]; p.setFromCoplanarPoints(e, q[i], q[(i + 1) % 4]); if (p.distanceToPoint(mid) < 0) p.negate(); } a.set(thin ? Math.sign(mid.x - e.x) : 0, 0, thin ? 0 : Math.sign(mid.z - e.z)); G.pl[4].setFromNormalAndCoplanarPoint(a, b.copy(mid).addScaledVector(a, -0.45)); G.on = true; for (const m of P.meshes) { if (m.userData.cells) { m.userData.slit = G; continue; } if (!m.visible) continue; if (!m.geometry.boundingSphere) m.geometry.computeBoundingSphere(); sp.copy(m.geometry.boundingSphere).applyMatrix4(m.matrixWorld); if (a.dot(b.copy(sp.center).sub(mid)) < -0.2) continue; /* a leaf that stands open on his side */ for (let i = 0; i < 4; i++) if (G.pl[i].distanceToPoint(sp.center) < -sp.radius - 0.15) { m.visible = false; off.push(m); break; } }
    }
  }
  function uncull() { live = false; for (const P of hidden) P.group.visible = true; for (const m of off) m.visible = true; hidden.length = off.length = 0; }
  const api = { split, refit, gate, cull, uncull, gates, /** true = draw everything (for tests) */ off: false }; return api;
}
