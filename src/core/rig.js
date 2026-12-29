// core/rig.js: procedural animation for every body in the game. Plain three.js, no clips, no allocation per frame.
//
//   const rig = new Rig(glb.scene), gait = new Gait(rig, { floor: world.floor }), face = new Face(glb.scene, { rig });
//   each frame:  gait.update(dt, pos, yawDeg);  rig.look(player.eye);  face.update(dt);  rig.commit();  coat.update(dt);
//   without a gait:  rig.tick(dt);  rig.pose(POSES.sit);  rig.breathe();  rig.look(v);  rig.commit();
//   Order: pose, gait, breathe, look, then ik / hand. commit() is optional: the rig commits itself when three.js draws it.
//   Layers (look, breathe, add, ik, hit, gait) never pile up: each frame starts again from the last pose() / reset().
//
// AXES (checked on the mesh of tools/art/human.py): forward -Z, up +Y, the character's left = -X, soles on y = 0. Rest pose = MakeHuman base
// pose: arms 45° out, ELBOWS ALREADY BENT 47°, feet 38 cm apart. All rest rotations are identity, so bone axes = body axes there.
//
// TWO WAYS TO WRITE A POSE, free to mix in one map:
//   armL: [x, y, z]              degrees about the body axes, 0 = rest pose (the contract). +x looks up / swings forward, +y turns left, +z leans left.
//   armL: { fwd, out, turn }     words, 0 = standing straight, arms hanging, elbows straight, palms at the thighs. Left and right use the same signs:
//     arm thigh { fwd: forward, out: away from the body, turn: inward }     fore shin { bend, turn (palm down) }
//     hand { bend: to the palm, side: to the thumb, turn }    clav { up, fwd }    foot toe { up, out, roll }    jaw { open }    eye { up, left }
//     hips spine1 spine2 chest neck head frame { fwd: bend forward, left: lean left, turn: turn left }          fingers { curl, spread }
//   A key without L/R sets both sides: arm: { out: 8 }.  grip / gripL / gripR: 0 flat .. .25 relaxed .. 1 fist, or { index, mid, ring, pinky, thumb, spread }.
//   at: [x, y, z] hips moved from standing, seat: height of a seat in metres, feet: { L: [x, z, out, pitch] } soles fixed on the floor,
//   hands: { R: { ref: bone, p, f: finger direction, n: palm direction, on: 'wrist' | 'palm' | 'index' } }. Lengths are metres of a 1.74 m man and
//   scale with the body, so one pose fits the 2.7 m Frame-head too.
import { Bone, CapsuleGeometry, BufferGeometry, Float32BufferAttribute, Uint16BufferAttribute, MeshStandardMaterial, Object3D, Skeleton, SkinnedMesh, Sphere, Vector3 } from 'three';

const D = Math.PI / 180, TAU = Math.PI * 2, { sin, cos, sqrt, abs, min, max, exp, atan2, acos, asin, pow, ceil } = Math;
const clamp = (x, a = 0, b = 1) => (x < a ? a : x > b ? b : x), lerp = (a, b, k) => a + (b - a) * k, frac = (x) => x - Math.floor(x), wrap = (a) => a - TAU * Math.round(a / TAU);
const smooth = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); }, rnd = (a, b) => a + Math.random() * (b - a);
const F64 = (n) => new Float64Array(n), E = F64(4), T = F64(4), U = F64(4), G = F64(4), K4 = F64(4), W1 = F64(4), W2 = F64(4), FT = F64(3), FQ = F64(4), V3 = new Vector3(), SIDE = [-1, 1], ID = F64(4); ID[3] = 1;

// ---------------------------------------------------------------- quaternions in flat arrays: out, offset, inputs with offsets
function qmul(o, k, a, i, b, j) { const x = a[i], y = a[i + 1], z = a[i + 2], w = a[i + 3], X = b[j], Y = b[j + 1], Z = b[j + 2], W = b[j + 3]; o[k] = x * W + w * X + y * Z - z * Y; o[k + 1] = y * W + w * Y + z * X - x * Z; o[k + 2] = z * W + w * Z + x * Y - y * X; o[k + 3] = w * W - x * X - y * Y - z * Z; }
function qmulc(o, k, a, i, b, j) { const x = -a[i], y = -a[i + 1], z = -a[i + 2], w = a[i + 3], X = b[j], Y = b[j + 1], Z = b[j + 2], W = b[j + 3]; o[k] = x * W + w * X + y * Z - z * Y; o[k + 1] = y * W + w * Y + z * X - x * Z; o[k + 2] = z * W + w * Z + x * Y - y * X; o[k + 3] = w * W - x * X - y * Y - z * Z; } // a⁻¹ b
function qrot(o, k, q, i, x, y, z) { const a = q[i], b = q[i + 1], c = q[i + 2], w = q[i + 3], X = 2 * (b * z - c * y), Y = 2 * (c * x - a * z), Z = 2 * (a * y - b * x); o[k] = x + w * X + b * Z - c * Y; o[k + 1] = y + w * Y + c * X - a * Z; o[k + 2] = z + w * Z + a * Y - b * X; }
function qrotc(o, k, q, i, x, y, z) { const a = -q[i], b = -q[i + 1], c = -q[i + 2], w = q[i + 3], X = 2 * (b * z - c * y), Y = 2 * (c * x - a * z), Z = 2 * (a * y - b * x); o[k] = x + w * X + b * Z - c * Y; o[k + 1] = y + w * Y + c * X - a * Z; o[k + 2] = z + w * Z + a * Y - b * X; }
function qslerp(o, k, a, i, b, j, t) {
  let c = a[i] * b[j] + a[i + 1] * b[j + 1] + a[i + 2] * b[j + 2] + a[i + 3] * b[j + 3], s = 1; if (c < 0) { c = -c; s = -1; } let u = 1 - t, v = t;
  if (c < 0.9995) { const h = acos(c), r = 1 / sin(h); u = sin(u * h) * r; v = sin(v * h) * r; } v *= s;
  const x = a[i] * u + b[j] * v, y = a[i + 1] * u + b[j + 1] * v, z = a[i + 2] * u + b[j + 2] * v, w = a[i + 3] * u + b[j + 3] * v, n = 1 / sqrt(x * x + y * y + z * z + w * w); o[k] = x * n; o[k + 1] = y * n; o[k + 2] = z * n; o[k + 3] = w * n;
}
function qaxes(o, k, a, b, c, d, e, f, g, h, i) { // columns X (a,b,c) Y (d,e,f) Z (g,h,i)
  const t = a + e + i; let x, y, z, w, s;
  if (t > 0) { s = sqrt(t + 1) * 2; w = s / 4; x = (f - h) / s; y = (g - c) / s; z = (b - d) / s; } else if (a > e && a > i) { s = sqrt(1 + a - e - i) * 2; w = (f - h) / s; x = s / 4; y = (d + b) / s; z = (g + c) / s; }
  else if (e > i) { s = sqrt(1 + e - a - i) * 2; w = (g - c) / s; x = (d + b) / s; y = s / 4; z = (h + f) / s; } else { s = sqrt(1 + i - a - e) * 2; w = (b - d) / s; x = (g + c) / s; y = (h + f) / s; z = s / 4; }
  o[k] = x; o[k + 1] = y; o[k + 2] = z; o[k + 3] = w;
}
function qswing(o, k, a, b, c, x, y, z) { // shortest turn from unit (a,b,c) to unit (x,y,z)
  let w = 1 + a * x + b * y + c * z, p, q, r; if (w < 1e-6) { w = 0; if (abs(a) > abs(c)) { p = -b; q = a; r = 0; } else { p = 0; q = -c; r = b; } } else { p = b * z - c * y; q = c * x - a * z; r = a * y - b * x; }
  const n = 1 / sqrt(p * p + q * q + r * r + w * w); o[k] = p * n; o[k + 1] = q * n; o[k + 2] = r * n; o[k + 3] = w * n;
}
function qaxis(o, k, x, y, z, a) { const s = sin(a / 2); o[k] = x * s; o[k + 1] = y * s; o[k + 2] = z * s; o[k + 3] = cos(a / 2); }
function eYXZ(o, x, y, z) { const a = cos(x / 2), b = cos(y / 2), c = cos(z / 2), p = sin(x / 2), q = sin(y / 2), r = sin(z / 2); o[0] = p * b * c + a * q * r; o[1] = a * q * c - p * b * r; o[2] = a * b * r - p * q * c; o[3] = a * b * c + p * q * r; }
function eXZY(o, x, y, z) { const a = cos(x / 2), b = cos(y / 2), c = cos(z / 2), p = sin(x / 2), q = sin(y / 2), r = sin(z / 2); o[0] = p * b * c - a * q * r; o[1] = a * q * c - p * b * r; o[2] = a * b * r + p * q * c; o[3] = a * b * c + p * q * r; }
function eZXY(o, x, y, z) { const a = cos(x / 2), b = cos(y / 2), c = cos(z / 2), p = sin(x / 2), q = sin(y / 2), r = sin(z / 2); o[0] = p * b * c - a * q * r; o[1] = a * q * c + p * b * r; o[2] = a * b * r + p * q * c; o[3] = a * b * c - p * q * r; }
/** exact step of a damped spring a[i] (value) a[i+1] (speed) towards t, right for any dt. w = quickness, z < 1 = overshoot */
function spring(a, i, t, w, z, dt) { if (dt <= 0) return; const x = a[i] - t, v = a[i + 1], e = exp(-z * w * dt), q = w * sqrt(1 - z * z), c = cos(q * dt), s = sin(q * dt), b = (v + z * w * x) / q; a[i] = t + e * (x * c + b * s); a[i + 1] = e * ((b * q - z * w * x) * c - (x * q + z * w * b) * s); }
const EASE = { linear: (k) => k, in: (k) => k * k, out: (k) => 1 - (1 - k) * (1 - k), inOut: (k) => k * k * (3 - 2 * k), over: (k) => 1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2 };

const OWNER = new WeakMap(), FING = ['index', 'mid', 'ring', 'pinky'], SPREAD = [4, 0, -4, -9], NOLOOK = {}, HK = ['L', 'R'], ARM = ['armL', 'armR'], GRIP = { grip: 2, gripL: 0, gripR: 1 };
const THUMB = [[0.3, -0.62, -0.72, 0.62, -0.7, -0.35], [0.12, -0.8, -0.58, 0.55, -0.55, 0.63], [0.06, -0.86, -0.5, 0.25, -0.35, 0.9]]; // open and fist directions of the 3 thumb bones, left hand, palm to +X, fingers -Y

export class Rig {
  constructor(root) {
    const bones = [], par = [], end = [], tops = [], has = (x) => x.isBone || x.children.some(has); (function find(x) { if (x.isBone) tops.push(x); else x.children.forEach(find); })(root);
    if (!tops.length) throw new Error(`Rig: no bones under "${root.name}"`);
    const visit = (x, p) => { const i = bones.push(x) - 1; par.push(p); for (const c of x.children) if (has(c)) visit(c, i); end[i] = bones.length; }; for (const t of tops) visit(t, -1);
    const n = this.n = bones.length, F = (k) => F64(n * k), I = () => { const a = F(4); for (let i = 3; i < n * 4; i += 4) a[i] = 1; return a; };
    this.object = root; this.bones = bones; this.top = tops[0]; this.par = Int16Array.from(par); this.end = Int16Array.from(end); this.names = bones.map((b) => b.name); this.ix = new Map(this.names.map((x, i) => [x, i])); this.i = Object.fromEntries(this.ix);
    this.R = F(3); this.M = F(3); this.P = F(3); this.P0 = F(3); this.LP = F(3); this.Q = I(); this.Q0 = I(); this.QH = I(); this.LQ = I(); this.WQ = I(); this.WP = F(3); this.S = F(3).fill(1); this.LS = F(3).fill(1); this.N = I(); this.NP = I(); this.ok = new Uint8Array(n); this.mark = new Uint32Array(n).fill(1); this.version = 1;
    this.BQ = F64(4); this.BP = F64(3); this.BS = 1; this.be = F64(16).fill(NaN); this.dt = 0; this.done = false; this.ticked = false; this.touched = false; this.clock = 0; this.gaitOn = false; this.face = null;
    this.pairs = new Map(); this.kind = []; this.sx = new Int8Array(n);
    for (let i = 0; i < n; i++) {
      const b = bones[i], m = this.names[i], q = b.quaternion; OWNER.set(b, this); b.matrixAutoUpdate = b.matrixWorldAutoUpdate = false; if (abs(q.w) < 0.99999) console.warn(`Rig: ${m} has a rest rotation, the skeleton must not have any`);
      const k = i * 3, p = par[i] * 3; this.R[k] = b.position.x; this.R[k + 1] = b.position.y; this.R[k + 2] = b.position.z; for (let c = 0; c < 3; c++) this.M[k + c] = this.R[k + c] + (p >= 0 ? this.M[p + c] : 0);
      const e = /^(clav|arm|fore|hand|thigh|shin|foot|toe|eye|thumb|index|mid|ring|pinky)([LR])([123]?)$/.exec(m); this.kind.push(e ? (e[3] ? 'finger' : e[1]) : m === 'jaw' ? 'jaw' : 'trunk'); this.sx[i] = e ? (e[2] === 'L' ? -1 : 1) : 0;
      if (e && e[2] === 'L' && this.names.includes(e[1] + 'R' + e[3])) this.pairs.set(e[1] + e[3], [i, this.names.indexOf(e[1] + 'R' + e[3])]);
    }
    this.P.set(this.R); this.P0.set(this.R); this.LP.fill(NaN); this.size = this.i.hips !== undefined ? this.M[this.i.hips * 3 + 1] / 0.943 : 1; this._anatomy();
    // state of the layers
    this.at = F64(3); this.atOn = false; this.gf = [F64(5), F64(5)]; this.gh = [{ a: null, b: null, wa: 0, wb: 0 }, { a: null, b: null, wa: 0, wb: 0 }]; this.lk = { on: false, k: 0, o: NOLOOK, s: F64(8), e: F64(4), side: 0, gy: 0, gp: 0, tx: 0, ty: 0, tz: 0 }; this.sacc = F64(2); this.ht = F64(14); this.hitOn = false; this.bp = 0; this.breath = 0; this.sp = rnd(0, 99);
    // meshes: a fixed bounding sphere (three.js would skin every vertex once to find it) and a skeleton that uploads only what changed
    this.meshes = []; root.traverse((m) => { if (m.isSkinnedMesh) this.meshes.push(m); }); const seen = new Set();
    for (const m of this.meshes) { m.boundingSphere = new Sphere(new Vector3(0, 0.95 * this.size, 0), 1.35 * this.size); const s = m.skeleton; if (!seen.has(s)) { seen.add(s); this._skeleton(s); } }
    tops.forEach((t, j) => { t.updateMatrixWorld = j ? () => {} : (f) => this._render(f); }); this._base();
  }

  _anatomy() { // the turn that brings every rest bone to "standing straight": pose words are angles from there
    const { M, N, i: x } = this, v = (a, b) => { const r = [0, 1, 2].map((c) => M[x[b] * 3 + c] - M[x[a] * 3 + c]), l = Math.hypot(...r) || 1; return r.map((q) => q / l); }, cr = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
    const len = (a, b) => Math.hypot(...[0, 1, 2].map((c) => M[x[b] * 3 + c] - M[x[a] * 3 + c])), set = (n, h, k) => { if (x[n] === undefined) return; const d = h[0] * k[0] + h[1] * k[1] + h[2] * k[2]; k = k.map((q, c) => q - d * h[c]); const l = Math.hypot(...k); k = k.map((q) => q / l); const a = cr(h, k); qaxes(N, x[n] * 4, a[0], -h[0], -k[0], a[1], -h[1], -k[1], a[2], -h[2], -k[2]); }; // h goes to -Y, k to -Z
    this.tips = [F64(3), F64(3)]; this.thumb = [[], []];
    HK.forEach((s, j) => {
      if (x['hand' + s] !== undefined && x['arm' + s] !== undefined) {
        const u = v('arm' + s, 'fore' + s), f = v('fore' + s, 'hand' + s); let a = cr(u, f), l = Math.hypot(...a); a = l < 0.05 ? [1, 0, 0] : a.map((q) => q / l); set('arm' + s, u, cr(a, u)); set('fore' + s, f, cr(a, f));
        if (x['mid' + s + 1] !== undefined) {
          const h = v('hand' + s, 'mid' + s + 1), k = v('pinky' + s + 1, 'index' + s + 1); set('hand' + s, h, k); for (const g of FING) { const d = v(g + s + 1, g + s + 2), e = v(g + s + 2, g + s + 3); set(g + s + 1, d, k); set(g + s + 2, e, k); set(g + s + 3, e, k); }
          const o = x['hand' + s] * 4, at = (n) => { const i = x[n] * 3, w = x['hand' + s] * 3; qrot(U, 0, N, o, M[i] - M[w], M[i + 1] - M[w + 1], M[i + 2] - M[w + 2]); return [U[0], U[1], U[2]]; }, q = at('index' + s + 1); this.tips[j].set([q[0], q[1] - len('index' + s + 1, 'index' + s + 2) - len('index' + s + 2, 'index' + s + 3) - 0.021 * this.size, q[2]]);
          for (const c of [1, 2, 3]) { N.set(N.subarray(o, o + 4), x['thumb' + s + c] * 4); const d = v('thumb' + s + min(c, 2), 'thumb' + s + (min(c, 2) + 1)); qrot(U, 0, N, o, ...d); this.thumb[j].push([U[0], U[1], U[2]]); }
        } else set('hand' + s, f, cr(a, f));
      }
      if (x['foot' + s] !== undefined) { const g = x['toe' + s] !== undefined ? v('foot' + s, 'toe' + s) : [0, 0, -1]; g[1] = 0; const l = Math.hypot(...g); g[0] /= l; g[2] /= l; set('thigh' + s, v('thigh' + s, 'shin' + s), g); set('shin' + s, v('shin' + s, 'foot' + s), g); set('foot' + s, [0, -1, 0], g); set('toe' + s, [0, -1, 0], g); }
    });
    for (let i = 0; i < this.n; i++) if (this.par[i] >= 0) this.NP.set(N.subarray(this.par[i] * 4, this.par[i] * 4 + 4), i * 4);
    if (x.footL !== undefined) { // foot and leg numbers: ankle height, ankle to toe joint, heel behind the ankle, toe joint height, leg length, hip joint offset
      const f = x.footL * 3, t = (x.toeL ?? x.footL) * 3, h = x.thighL * 3, b = x.hips * 3, bl = Math.hypot(M[t] - M[f], M[t + 2] - M[f + 2]) || 0.14 * this.size, l1 = len('thighL', 'shinL'), l2 = len('shinL', 'footL');
      this.fg = { ha: M[f + 1], bl, hb: 0.6 * bl, ty: x.toeL === undefined ? 0 : M[t + 1], l1, l2, L: l1 + l2, hx: abs(M[h]), hy: M[h + 1] - M[b + 1], stand: M[f + 1] + 0.992 * (l1 + l2) - (M[h + 1] - M[b + 1]) };
    }
  }

  _skeleton(sk) { // like Skeleton.update of three.js, but only for bones that moved
    const map = Int16Array.from(sk.bones, (b) => this.bones.indexOf(b)), n = map.length; let seen = 0;
    sk.update = () => {
      if (seen === this.version) return; const o = sk.boneMatrices;
      for (let j = 0; j < n; j++) {
        const i = map[j]; if (i >= 0 && this.mark[i] <= seen) continue; const a = sk.bones[j].matrixWorld.elements, b = sk.boneInverses[j].elements, k = j * 16;
        for (let c = 0; c < 16; c += 4) { const x = b[c], y = b[c + 1], z = b[c + 2], w = b[c + 3]; o[k + c] = a[0] * x + a[4] * y + a[8] * z + a[12] * w; o[k + c + 1] = a[1] * x + a[5] * y + a[9] * z + a[13] * w; o[k + c + 2] = a[2] * x + a[6] * y + a[10] * z + a[14] * w; o[k + c + 3] = c === 12 ? 1 : 0; }
      }
      seen = this.version; if (sk.boneTexture) sk.boneTexture.needsUpdate = true;
    };
  }

  // ---------------- frame
  /** start of a frame with game time dt (Gait.update calls it). Without it the rig uses the wall clock */
  tick(dt) { this.dt = dt; this.ticked = true; this._begin(); return this; }
  _begin() { if (!this.done) return; this.done = false; if (!this.ticked) { const n = performance.now(); this.dt = clamp((n - this.clock) / 1000, 0, 0.05); this.clock = n; } this.ticked = false; this.Q.set(this.Q0); this.P.set(this.P0); this.S.fill(1); this.ok.fill(0); this.gaitOn = false; this.lk.on = false; this._base(); }
  _base(up = true) { // where the parent of the skeleton is
    const p = this.top.parent; if (up) p.updateWorldMatrix(true, false); const e = p.matrixWorld.elements, b = this.be; let same = true; for (let i = 0; i < 16; i++) if (b[i] !== e[i]) { b[i] = e[i]; same = false; } if (same) return false;
    const s = this.BS = sqrt(e[0] * e[0] + e[1] * e[1] + e[2] * e[2]); qaxes(this.BQ, 0, e[0] / s, e[1] / s, e[2] / s, e[4] / s, e[5] / s, e[6] / s, e[8] / s, e[9] / s, e[10] / s); this.BP[0] = e[12]; this.BP[1] = e[13]; this.BP[2] = e[14]; this.ok.fill(0); this.moved = true; return true;
  }
  _fk(i) { if (this.ok[i]) return; const p = this.par[i], a = i * 4, b = i * 3, W = this.WP, P = this.P, s = this.BS; let q = this.BQ, x = this.BP, j = 0, k = 0; if (p >= 0) { this._fk(p); q = this.WQ; x = W; j = p * 4; k = p * 3; } qrot(W, b, q, j, P[b] * s, P[b + 1] * s, P[b + 2] * s); W[b] += x[k]; W[b + 1] += x[k + 1]; W[b + 2] += x[k + 2]; qmul(this.WQ, a, q, j, this.Q, a); this.ok[i] = 1; }
  _dirty(i) { this.ok.fill(0, i, this.end[i]); }
  _q(i, k = 1) { const Q = this.Q, a = i * 4; if (k >= 1) { Q[a] = E[0]; Q[a + 1] = E[1]; Q[a + 2] = E[2]; Q[a + 3] = E[3]; } else qslerp(Q, a, Q, a, E, 0, k); this.ok.fill(0, i, this.end[i]); } // local rotation from E
  _own(i) { const a = i * 4; for (let c = 0; c < 4; c++) this.Q[a + c] = this.Q0[a + c] = E[c]; this.ok.fill(0, i, this.end[i]); this.touched = true; } // bones that belong to a Chain or Face: they may move while the body is held still
  _w(i, W, k = 1) { const p = this.par[i]; if (p >= 0) { this._fk(p); qmulc(E, 0, this.WQ, p * 4, W, 0); } else qmulc(E, 0, this.BQ, 0, W, 0); this._q(i, k); } // from a world rotation
  _in(i) { qmulc(E, 0, this.NP, i * 4, E, 0); qmul(E, 0, E, 0, this.N, i * 4); } // E: angles from standing straight -> local rotation
  _out(i, o) { const N = this.N, a = i * 4; qmul(o, 0, this.NP, a, this.Q, a); K4[0] = -N[a]; K4[1] = -N[a + 1]; K4[2] = -N[a + 2]; K4[3] = N[a + 3]; qmul(o, 0, o, 0, K4, 0); }
  _add(i, x, y, z) { if (i === undefined) return; const a = i * 4; eYXZ(E, x * D, y * D, z * D); qmul(E, 0, E, 0, this.NP, a); qmulc(E, 0, this.NP, a, E, 0); qmul(E, 0, E, 0, this.Q, a); this._q(i); } // turn on top, body axes, degrees

  /** solve what is left (hits, look going back, feet, hands, limits) and write the matrices */
  commit() { this._begin(); if (this.hitOn) this._hits(); if (!this.lk.on && this.lk.k > 1e-3) this.look(null); if (!this.gaitOn && this.fg) this._feet(); this._hands(); if (!this.face) this._eyes(this.dt); this._limits(); this._base(); this._write(); this.done = true; this.clock = performance.now(); return this; }
  _write() {
    const { n, par, mark, Q, LQ, P, LP, S, LS, WQ, WP, BS, bones } = this, nb = this.moved, v = this.version + 1; let any = false; this.moved = this.touched = false;
    for (let i = 0; i < n; i++) {
      const p = par[i], a = i * 4, b = i * 3;
      if (!(p < 0 ? nb : mark[p] === v) && Q[a] === LQ[a] && Q[a + 1] === LQ[a + 1] && Q[a + 2] === LQ[a + 2] && Q[a + 3] === LQ[a + 3] && P[b] === LP[b] && P[b + 1] === LP[b + 1] && P[b + 2] === LP[b + 2] && S[b] === LS[b] && S[b + 1] === LS[b + 1] && S[b + 2] === LS[b + 2]) continue; // did not move
      this._fk(i); any = true; mark[i] = v; LQ[a] = Q[a]; LQ[a + 1] = Q[a + 1]; LQ[a + 2] = Q[a + 2]; LQ[a + 3] = Q[a + 3]; LP[b] = P[b]; LP[b + 1] = P[b + 1]; LP[b + 2] = P[b + 2]; LS[b] = S[b]; LS[b + 1] = S[b + 1]; LS[b + 2] = S[b + 2];
      const e = bones[i].matrixWorld.elements, x = WQ[a], y = WQ[a + 1], z = WQ[a + 2], w = WQ[a + 3], sx = BS * S[b], sy = BS * S[b + 1], sz = BS * S[b + 2]; e[0] = (1 - 2 * (y * y + z * z)) * sx; e[1] = 2 * (x * y + z * w) * sx; e[2] = 2 * (x * z - y * w) * sx; e[4] = 2 * (x * y - z * w) * sy; e[5] = (1 - 2 * (x * x + z * z)) * sy; e[6] = 2 * (y * z + x * w) * sy; e[8] = 2 * (x * z + y * w) * sz; e[9] = 2 * (y * z - x * w) * sz; e[10] = (1 - 2 * (x * x + y * y)) * sz; e[12] = WP[b]; e[13] = WP[b + 1]; e[14] = WP[b + 2];
    }
    if (any) this.version = v;
  }
  /** world matrix of the body only, in the middle of a pose: must not commit it (that would drop the pose and the look of this frame) */
  settle() { this.busy = true; this.object.updateMatrixWorld(); this.busy = false; }
  _render(force) { if (this.busy) return; // three.js walks the scene: commit if nobody did, then the things that hang on the bones
    if (!this.done) this.commit(); this._base(false); if (this.moved || this.touched) this._write(); const { bones, mark, version } = this;
    for (let i = 0; i < this.n; i++) { const c = bones[i].children; for (let j = 0; j < c.length; j++) if (OWNER.get(c[j]) !== this) c[j].updateMatrixWorld(force || mark[i] === version); }
  }

  // ---------------- poses
  bone(n) { return this.bones[this.i[n]] ?? null; }
  /** bones with this prefix in order: rig.strand('chain') */
  strand(p) { return this.names.filter((n) => n.startsWith(p) && /^\d+$/.test(n.slice(p.length))).sort().map((n) => this.bone(n)); }
  /** pose that reset() returns to (rest pose until it is set; a Gait sets POSES.stand) */
  home(map) { this.reset(true); this.pose(map); this.QH.set(this.Q0); this.homeMap = map; return this; }
  reset(rest = false) { this._begin(); if (rest || !this.homeMap) { for (let i = 0; i < this.n * 4; i++) this.Q[i] = this.Q0[i] = i % 4 === 3 ? 1 : 0; this.P.set(this.R); this.P0.set(this.R); this.at.fill(0); this.atOn = false; for (let j = 0; j < 2; j++) { this.gf[j][4] = 0; this.gh[j].a = this.gh[j].b = null; this.gh[j].wa = this.gh[j].wb = 0; } } else { this.Q.set(this.QH); this.Q0.set(this.QH); this._pose(this.homeMap, 1); } this.ok.fill(0); return this; }
  pose(m, k = 1) { this._begin(); this._pose(typeof m === 'string' ? POSES[m] : m, k); return this; }
  /** k = 0 pose a, 1 pose b. A bone that only one of them names keeps that value */
  blend(a, b, k) { this._begin(); this._pose(typeof a === 'string' ? POSES[a] : a, 1); this._pose(typeof b === 'string' ? POSES[b] : b, k); return this; }
  /** clip = [[time, pose, ease], …] from CLIPS. Returns true at the end */
  play(c, t) { this._begin(); let i = 1; while (i < c.length - 1 && t >= c[i][0]) i++; const a = c[i - 1], b = c[i]; this.blend(a[1], b[1], EASE[b[2] ?? 'inOut'](clamp((t - a[0]) / (b[0] - a[0])))); return t >= c[c.length - 1][0]; }
  _pose(m, k) {
    if (k <= 0) return; const P = this.P0, h = this.i.hips * 3;
    for (const key in m) {
      const v = m[key], i = this.ix.get(key); if (i !== undefined) { this._set(i, v, k); continue; } const p = this.pairs.get(key); if (p !== undefined) { this._set(p[0], v, k); this._set(p[1], v, k); continue; }
      const g = GRIP[key]; if (g !== undefined) { if (g !== 1) this._grip(0, v, k, true); if (g !== 0) this._grip(1, v, k, true); }
      else if (key === 'feet') for (let j = 0; j < 2; j++) { const o = this.gf[j], w = v && v[HK[j]]; if (!w) { o[4] *= 1 - k; continue; } const f = o[4] < 1e-6 ? 1 : k; for (let c = 0; c < 4; c++) o[c] = lerp(o[c], w[c] ?? 0, f); o[4] += (1 - o[4]) * k; }
    }
    if ((m.at || m.seat !== undefined) && this.fg) { const a = this.at, s = this.size, y = m.seat !== undefined ? (m.seat / this.BS + 0.095 * s - this.fg.stand) / s : m.at[1]; a[0] = lerp(a[0], m.at ? m.at[0] : 0, k); a[1] = lerp(a[1], y, k); a[2] = lerp(a[2], m.at ? m.at[2] : 0, k); P[h] = this.R[h] + a[0] * s; P[h + 1] = this.fg.stand - (h ? this.M[this.par[this.i.hips] * 3 + 1] : 0) + a[1] * s; P[h + 2] = this.R[h + 2] + a[2] * s; this.P[h] = P[h]; this.P[h + 1] = P[h + 1]; this.P[h + 2] = P[h + 2]; this._dirty(this.i.hips); }
    for (let j = 0; j < 2; j++) { const o = this.gh[j], g = m.hands && m.hands[HK[j]]; if (g) { if (k >= 1) { o.a = g; o.wa = 1; o.b = null; o.wb = 0; } else if (o.a === g && !o.b) o.wa += (1 - o.wa) * k; else if (o.b === g) o.wb += (1 - o.wb) * k; else { if (o.b) { o.a = o.b; o.wa = o.wb; } o.b = g; o.wb = k; } } else if (m.arm || m[ARM[j]]) { o.wa *= 1 - k; o.wb *= 1 - k; } }
  }
  _set(i, v, k) { this._euler(i, v); this._q(i, k); const Q = this.Q0, a = i * 4; if (k >= 1) { Q[a] = E[0]; Q[a + 1] = E[1]; Q[a + 2] = E[2]; Q[a + 3] = E[3]; } else qslerp(Q, a, Q, a, E, 0, k); }
  _euler(i, v) { if (Array.isArray(v)) eYXZ(E, v[0] * D, v[1] * D, v[2] * D); else { this._words(i, v); this._in(i); } }
  _words(i, v) {
    const s = this.sx[i] * D; switch (this.kind[i]) {
      case 'arm': case 'thigh': eXZY(E, (v.fwd ?? 0) * D, (v.turn ?? 0) * s, (v.out ?? 0) * s); break; case 'fore': eXZY(E, (v.bend ?? 0) * D, (v.turn ?? 0) * s, 0); break; case 'shin': eXZY(E, -(v.bend ?? 0) * D, (v.turn ?? 0) * s, 0); break;
      case 'hand': eZXY(E, (v.side ?? 0) * D, (v.turn ?? 0) * s, -(v.bend ?? 0) * s); break; case 'clav': eYXZ(E, 0, (v.fwd ?? 0) * s, (v.up ?? 0) * s); break; case 'foot': case 'toe': eYXZ(E, (v.up ?? 0) * D, -(v.out ?? 0) * s, (v.roll ?? 0) * D); break;
      case 'jaw': eYXZ(E, -(v.open ?? 0) * D, (v.left ?? 0) * D, 0); break; case 'eye': eYXZ(E, (v.up ?? 0) * D, (v.left ?? 0) * D, 0); break; case 'finger': eZXY(E, (v.spread ?? 0) * D, 0, -(v.curl ?? 0) * s); break; default: eYXZ(E, -(v.fwd ?? 0) * D, (v.turn ?? 0) * D, (v.left ?? 0) * D);
    }
  }
  /** put a pose map on top of what is there (same words, k = strength). Only for this frame */
  add(m, k = 1) { this._begin(); for (const key in m) { const v = m[key], i = this.ix.get(key), p = i === undefined ? this.pairs.get(key) : null; if (i !== undefined) this._plus(i, v, k); else if (p) { this._plus(p[0], v, k); this._plus(p[1], v, k); } } return this; }
  _plus(i, v, k) { const a = i * 4, r = Array.isArray(v); if (r) eYXZ(E, v[0] * D, v[1] * D, v[2] * D); else this._words(i, v); if (k !== 1) qslerp(E, 0, ID, 0, E, 0, k); if (!r) { qmul(E, 0, E, 0, this.NP, a); qmulc(E, 0, this.NP, a, E, 0); } qmul(E, 0, E, 0, this.Q, a); this._q(i); }

  // ---------------- fingers
  /** hand 'L' | 'R', k 0 flat .. .25 relaxed .. 1 fist; spread -1..1; thumb 0 open .. 1 across the fingers */
  grip(hand, k, o) { this._begin(); this._grip(hand.endsWith('L') ? 0 : 1, k, 1, false, o); return this; }
  _grip(j, v, k, base, o) {
    const x = this.i, s = SIDE[j], h = HK[j], F = this.fi ??= [0, 1].map((q) => ['thumb', ...FING].map((f) => [1, 2, 3].map((c) => x[f + HK[q] + c]))), num = typeof v === 'number', all = num ? v : v.all ?? 0.3; if (F[j][0][0] === undefined) return;
    const sp = o?.spread ?? (num ? 0 : v.spread ?? 0), th = clamp(o?.thumb ?? (num ? v * 0.95 : v.thumb ?? all));
    for (let f = 0; f < 4; f++) {
      const c = num ? v : v[FING[f]] ?? all, r = c * (1 - c) * 4 * f * 4, B = F[j][f + 1]; // relaxed fingers curl more towards the little one
      this._fing(B[0], SPREAD[f] * (1 - min(1, c)) * (1 + 2.2 * sp), (76 * c + r) * s, k, base); this._fing(B[1], 0, (100 * c + r) * s, k, base); this._fing(B[2], 0, (62 * c + r * 0.6) * s, k, base);
    }
    let px = 0, py = 0, pz = 0, pw = 1; const t = this.thumb[j], B = F[j][0]; // thumb: swing every bone to a direction between open and fist
    for (let c = 0; c < 3; c++) {
      const q = THUMB[c], X = -s * lerp(q[0], q[3], th), Y = lerp(q[1], q[4], th), Z = lerp(q[2], q[5], th), l = 1 / sqrt(X * X + Y * Y + Z * Z), d = t[c]; qswing(T, 0, d[0], d[1], d[2], X * l, Y * l, Z * l);
      U[0] = px; U[1] = py; U[2] = pz; U[3] = pw; qmulc(E, 0, U, 0, T, 0); px = T[0]; py = T[1]; pz = T[2]; pw = T[3]; this._in(B[c]); this._qb(B[c], k, base);
    }
  }
  _fing(i, a, c, k, base) { eZXY(E, a * D, 0, -c * D); this._in(i); this._qb(i, k, base); }
  _qb(i, k, base) { this._q(i, k); if (base) { const Q = this.Q0, a = i * 4; if (k >= 1) { Q[a] = E[0]; Q[a + 1] = E[1]; Q[a + 2] = E[2]; Q[a + 3] = E[3]; } else qslerp(Q, a, Q, a, E, 0, k); } }
  /** an Object3D in the fist for things that are held: +Y runs out of the thumb side (axe handle), +Z out of the palm */
  palm(side) { const j = side === 'L' ? 0 : 1, b = this.bone('hand' + side), n = 'palm' + side; let o = b.getObjectByName(n); if (!o) { o = new Object3D(); o.name = n; const N = this.N, a = this.i['hand' + side] * 4, z = this.size; K4[0] = -N[a]; K4[1] = -N[a + 1]; K4[2] = -N[a + 2]; K4[3] = N[a + 3]; qrot(U, 0, K4, 0, -SIDE[j] * 0.036 * z, -0.092 * z, -0.004 * z); o.position.set(U[0], U[1], U[2]); qaxes(T, 0, 0, -SIDE[j], 0, 0, 0, -1, -SIDE[j], 0, 0); if (j) qaxes(T, 0, 0, 1, 0, 0, 0, -1, -1, 0, 0); else qaxes(T, 0, 0, -1, 0, 0, 0, -1, 1, 0, 0); qmul(T, 0, K4, 0, T, 0); o.quaternion.set(T[0], T[1], T[2], T[3]); b.add(o); } return o; }

  // ---------------- aim, ik
  /** turn a bone so that it points along a world direction: trunk, head, eyes, feet with their front, arms, legs and fingers with their length */
  aim(name, dir, k = 1) {
    this._begin(); const i = this.i[name]; if (i === undefined) return this; this._fk(i); const l = sqrt(dir.x * dir.x + dir.y * dir.y + dir.z * dir.z); if (l < 1e-9) return this; const t = this.kind[i], f = t === 'trunk' || t === 'eye' || t === 'jaw' || t === 'foot' || t === 'toe', a = i * 4, N = this.N;
    K4[0] = -N[a]; K4[1] = -N[a + 1]; K4[2] = -N[a + 2]; K4[3] = N[a + 3]; qrot(U, 0, K4, 0, 0, f ? 0 : -1, f ? -1 : 0); qrot(U, 0, this.WQ, a, U[0], U[1], U[2]); qswing(T, 0, U[0], U[1], U[2], dir.x / l, dir.y / l, dir.z / l); if (k < 1) qslerp(T, 0, ID, 0, T, 0, k); qmul(T, 0, T, 0, this.WQ, a); this._w(i, T); return this;
  }
  /** two bones a, b bring the joint c to target (world). pole = world point the elbow or knee points to, null = natural. Past the reach the limb straightens softly. Returns the distance that is missing */
  ik(a, b, c, target, pole, k = 1) {
    this._begin(); const A = this.i[a], B = this.i[b], C = this.i[c]; if (A === undefined || C === undefined) return 0; if (this.kind[A] === 'arm') this._shoulder(A, target.x, target.y, target.z, k); this._fk(A); const w = this.WP, i = A * 3;
    if (pole) return this._ik(A, B, C, target.x, target.y, target.z, pole.x, pole.y, pole.z, k, 0.03, 0); this._pole(A, target.x, target.y, target.z); return this._ik(A, B, C, target.x, target.y, target.z, w[i] + U[0], w[i + 1] + U[1], w[i + 2] + U[2], k, 0.03, 0);
  }
  _pole(A, x, y, z) { // natural elbow: down and out, turning outward when the hand is high; natural knee: forward
    const s = this.sx[A], w = this.WP, i = A * 3; if (this.kind[A] === 'thigh') { const h = this.par[A]; this._fk(h); qrot(U, 0, this.WQ, h * 4, s * 0.08, 0, -1); return; }
    const c = this.i.chest ?? this.par[A], d = sqrt((x - w[i]) ** 2 + (y - w[i + 1]) ** 2 + (z - w[i + 2]) ** 2) || 1, up = smooth(-0.1, 0.9, (y - w[i + 1]) / d); this._fk(c); qrot(U, 0, this.WQ, c * 4, s * lerp(0.42, 0.95, up), lerp(-1, -0.45, up), lerp(0.3, -0.1, up));
  }
  _shoulder(A, x, y, z, k) { // the shoulder goes along when the hand reaches far or high
    const p = this.par[A], c = this.i.chest; if (this.kind[p] !== 'clav' || c === undefined) return; this._fk(A); const w = this.WP, i = A * 3, L = this.al ??= (abs(this.R[this.i.foreL * 3]) ? this._len('foreL') + this._len('handL') : 0.5); qrotc(U, 0, this.WQ, c * 4, x - w[i], y - w[i + 1], z - w[i + 2]); const s = this.sx[A], r = 1 / (L * this.BS); const X = U[0] * r * s, Y = U[1] * r, Z = -U[2] * r, far = smooth(0.7, 1.1, sqrt(X * X + Y * Y + Z * Z));
    this._add(p, 0, s * k * (17 * far * clamp(Z) + 12 * clamp(-X)), s * k * 24 * smooth(0.05, 1, Y));
  }
  _len(n) { const i = this.i[n] * 3, R = this.R; return sqrt(R[i] ** 2 + R[i + 1] ** 2 + R[i + 2] ** 2); }
  _ik(a, b, c, tx, ty, tz, px, py, pz, k, soft, stretch) {
    this._fk(c); const W = this.WP, P = this.P, Q = this.WQ, ax = W[a * 3], ay = W[a * 3 + 1], az = W[a * 3 + 2], bi = b * 3, ci = c * 3, s = this.BS; let l1 = sqrt(P[bi] ** 2 + P[bi + 1] ** 2 + P[bi + 2] ** 2) * s, l2 = sqrt(P[ci] ** 2 + P[ci + 1] ** 2 + P[ci + 2] ** 2) * s;
    let nx = tx - ax, ny = ty - ay, nz = tz - az; const d = sqrt(nx * nx + ny * ny + nz * nz); if (d < 1e-7) return 0; nx /= d; ny /= d; nz /= d; const L = l1 + l2; let e = d;
    if (soft > 0) { const z = soft * L, m = L * 0.9995 - z; if (d > m) e = m + z * (1 - exp((m - d) / z)); } else if (d > L * 0.999999) { const f = min(1 + stretch, d / (L * 0.999999)); if (f > 1) { l1 *= f; l2 *= f; for (let q = 0; q < 3; q++) { P[bi + q] *= f; P[ci + q] *= f; } } e = min(d, (l1 + l2) * 0.999999); }
    e = max(e, abs(l1 - l2) * 1.0001 + 1e-6); let mx = px - ax, my = py - ay, mz = pz - az, q = mx * nx + my * ny + mz * nz; mx -= q * nx; my -= q * ny; mz -= q * nz; let l = sqrt(mx * mx + my * my + mz * mz);
    if (l < 1e-5) { mx = W[bi] - ax; my = W[bi + 1] - ay; mz = W[bi + 2] - az; q = mx * nx + my * ny + mz * nz; mx -= q * nx; my -= q * ny; mz -= q * nz; l = sqrt(mx * mx + my * my + mz * mz); if (l < 1e-5) { mx = abs(ny) < 0.9 ? -ny * nx : -nz * nx; my = abs(ny) < 0.9 ? 1 - ny * ny : -nz * ny; mz = abs(ny) < 0.9 ? -ny * nz : 1 - nz * nz; l = sqrt(mx * mx + my * my + mz * mz); } } mx /= l; my /= l; mz /= l;
    const ca = clamp((l1 * l1 + e * e - l2 * l2) / (2 * l1 * e), -1, 1), sa = sqrt(1 - ca * ca), ux = ca * nx + sa * mx, uy = ca * ny + sa * my, uz = ca * nz + sa * mz, fx = (e * nx - l1 * ux) / l2, fy = (e * ny - l1 * uy) / l2, fz = (e * nz - l1 * uz) / l2, t = this.kind[a];
    if (t === 'arm' || t === 'thigh') { // hinge axis = side of the joint, so it can only bend the right way
      const h = t === 'arm' ? 1 : -1, X = h * (my * nz - mz * ny), Y = h * (mz * nx - mx * nz), Z = h * (mx * ny - my * nx); this._out(b, G); const w = sqrt(G[1] * G[1] + G[3] * G[3]) || 1; // keep the twist of the lower bone
      qaxes(W1, 0, X, Y, Z, -ux, -uy, -uz, -(Y * uz - Z * uy), -(Z * ux - X * uz), -(X * uy - Y * ux)); qmul(W1, 0, W1, 0, this.N, a * 4); qaxes(W2, 0, X, Y, Z, -fx, -fy, -fz, -(Y * fz - Z * fy), -(Z * fx - X * fz), -(X * fy - Y * fx)); T[0] = T[2] = 0; T[1] = G[1] / w; T[3] = G[3] / w; qmul(W2, 0, W2, 0, T, 0); qmul(W2, 0, W2, 0, this.N, b * 4);
    } else { // any other chain: shortest turns
      const dx = W[bi] - ax, dy = W[bi + 1] - ay, dz = W[bi + 2] - az, m = 1 / sqrt(dx * dx + dy * dy + dz * dz), ex = W[ci] - W[bi], ey = W[ci + 1] - W[bi + 1], ez = W[ci + 2] - W[bi + 2], o = 1 / sqrt(ex * ex + ey * ey + ez * ez); qswing(T, 0, dx * m, dy * m, dz * m, ux, uy, uz); qmul(W1, 0, T, 0, Q, a * 4); qrot(U, 0, T, 0, ex * o, ey * o, ez * o); qmul(W2, 0, T, 0, Q, b * 4); qswing(T, 0, U[0], U[1], U[2], fx, fy, fz); qmul(W2, 0, T, 0, W2, 0);
    }
    this._w(a, W1, k); qmulc(E, 0, W1, 0, W2, 0); this._q(b, k); return max(0, d - e);
  }
  /** world rotation for a bone. A hand shares the twist with the forearm, like a real wrist */
  orient(name, q, k = 1) { this._begin(); W1[0] = q.x; W1[1] = q.y; W1[2] = q.z; W1[3] = q.w; this._orient(this.i[name], k); return this; }
  _orient(i, k) {
    if (this.kind[i] === 'hand' && this.kind[this.par[i]] === 'fore') {
      const p = this.par[i], a = p * 4, N = this.N; this._fk(p); W2.set(W1); qmulc(E, 0, this.WQ, a, W1, 0); qmul(E, 0, N, a, E, 0); K4[0] = -N[i * 4]; K4[1] = -N[i * 4 + 1]; K4[2] = -N[i * 4 + 2]; K4[3] = N[i * 4 + 3]; qmul(E, 0, E, 0, K4, 0); // hand relative to the forearm, standing straight = 0
      this._out(p, G); const have = wrap(2 * atan2(G[1], G[3])), want = wrap(2 * atan2(E[1], E[3])) * 0.6, t = (clamp(have + want, -1.6, 1.6) - have) * k; qaxis(T, 0, 0, 1, 0, t); qmul(T, 0, T, 0, N, a); K4[0] = -N[a]; K4[1] = -N[a + 1]; K4[2] = -N[a + 2]; K4[3] = N[a + 3]; qmul(T, 0, K4, 0, T, 0); qmul(E, 0, this.Q, a, T, 0); this._q(p); W1.set(W2);
    }
    this._w(i, W1, k);
  }
  /** hand to a world place for this frame: { p: Vector3, f: finger direction, n: palm direction, on: 'palm', pole } */
  hand(side, g, k = 1) { this._begin(); const j = side === 'L' ? 0 : 1; if (g.f) { this._handRot(j, g.f.x, g.f.y, g.f.z, g.n.x, g.n.y, g.n.z); this._wrist(j, g.p.x, g.p.y, g.p.z, g.on); W2.set(W1); } else { FT[0] = g.p.x; FT[1] = g.p.y; FT[2] = g.p.z; } this._arm(j, k, g.pole, !!g.f); return this; }
  _handRot(j, x, y, z, a, b, c) { let l = 1 / sqrt(x * x + y * y + z * z); x *= l; y *= l; z *= l; l = a * x + b * y + c * z; a -= l * x; b -= l * y; c -= l * z; l = -SIDE[j] / sqrt(a * a + b * b + c * c); a *= l; b *= l; c *= l; qaxes(T, 0, a, b, c, -x, -y, -z, -(b * z - c * y), -(c * x - a * z), -(a * y - b * x)); qmul(W1, 0, T, 0, this.N, this.i[j ? 'handR' : 'handL'] * 4); } // T: standing frame of the hand, W1: bone
  _wrist(j, x, y, z, on) { const s = this.size * this.BS; if (on === 'palm') qrot(U, 0, T, 0, -SIDE[j] * 0.022 * s, -0.085 * s, 0); else if (on === 'index') { const t = this.tips[j], q = this.BS; qrot(U, 0, T, 0, t[0] * q, t[1] * q, t[2] * q); } else U[0] = U[1] = U[2] = 0; FT[0] = x - U[0]; FT[1] = y - U[1]; FT[2] = z - U[2]; }
  _arm(j, k, pole, turn) { const A = this.i[ARM[j]], B = this.i[j ? 'foreR' : 'foreL'], C = this.i[j ? 'handR' : 'handL'], x = FT[0], y = FT[1], z = FT[2]; this._shoulder(A, x, y, z, k); this._fk(A); let px, py, pz; if (pole) { px = pole.x; py = pole.y; pz = pole.z; } else { this._pole(A, x, y, z); px = this.WP[A * 3] + U[0]; py = this.WP[A * 3 + 1] + U[1]; pz = this.WP[A * 3 + 2] + U[2]; } FQ.set(W2); this._ik(A, B, C, x, y, z, px, py, pz, k, 0.03, 0); if (turn) { W1.set(FQ); this._orient(C, k); } }
  _hands() { for (let j = 0; j < 2; j++) { const o = this.gh[j], a = o.a && o.wa > 1e-3, b = o.b && o.wb > 1e-3; if (!a && !b) continue; if (this.i[ARM[j]] === undefined) continue; this._goal(j, a ? o.a : o.b); if (a && b) { const x = FT[0], y = FT[1], z = FT[2]; G.set(W2); this._goal(j, o.b); FT[0] = lerp(x, FT[0], o.wb); FT[1] = lerp(y, FT[1], o.wb); FT[2] = lerp(z, FT[2], o.wb); qslerp(W2, 0, G, 0, W2, 0, o.wb); } this._arm(j, a ? o.wa + (1 - o.wa) * (b ? o.wb : 0) : o.wb, null, true); } }
  _goal(j, g) { // hand goal of a pose, given in the frame of a bone (standing straight = body axes)
    const i = this.i[g.ref] ?? 0, a = i * 4, N = this.N, s = this.size * this.BS; this._fk(i); K4[0] = -N[a]; K4[1] = -N[a + 1]; K4[2] = -N[a + 2]; K4[3] = N[a + 3]; qmul(K4, 0, this.WQ, a, K4, 0); qrot(U, 0, K4, 0, g.f[0], g.f[1], g.f[2]); const x = U[0], y = U[1], z = U[2]; qrot(U, 0, K4, 0, g.n[0], g.n[1], g.n[2]); this._handRot(j, x, y, z, U[0], U[1], U[2]); W2.set(W1);
    qrot(U, 0, K4, 0, g.p[0] * s, g.p[1] * s, g.p[2] * s); this._wrist(j, this.WP[i * 3] + U[0], this.WP[i * 3 + 1] + U[1], this.WP[i * 3 + 2] + U[2], g.on);
  }

  // ---------------- legs
  _foot(x, y, z, a, sl, th, pv) { // sole standing at x,y,z with heading a on a slope sl, pitched by th about the toe joint (pv 0) .. heel (pv 1): ankle in FT, rotation in FQ
    const g = this.fg, k = this.BS, p = lerp(g.ty, 0, pv) * k, q = lerp(-g.bl, g.hb, pv) * k, c = cos(th), s = sin(th), r = g.ha * k - p, u = p + r * c + q * s, v = q + r * s - q * c, C = cos(sl), S = sin(sl), w = u * S + v * C; FT[0] = x + w * sin(a); FT[1] = y + u * C - v * S; FT[2] = z + w * cos(a); eYXZ(FQ, sl + th, a, 0);
  }
  _leg(j, kd, k, soft, stretch, toe) { // leg to FT / FQ, knee towards heading kd, toe pitch relative to the foot
    const n = this.lg ??= [0, 1].map((q) => ['thigh', 'shin', 'foot', 'toe'].map((m) => this.i[m + HK[q]])), a = n[j][0], f = n[j][2], t = n[j][3]; this._fk(a); const w = this.WP, i = a * 3, e = this._ik(a, n[j][1], f, FT[0], FT[1], FT[2], w[i] - sin(kd), w[i + 1], w[i + 2] - cos(kd), k, soft, stretch); qmul(W1, 0, FQ, 0, this.N, f * 4); this._w(f, W1, k); if (t !== undefined) { eYXZ(E, toe, 0, 0); this._in(t); this._q(t, k); } return e;
  }
  _feet() { const s = this.size * this.BS, B = this.BQ, h = atan2(2 * (B[0] * B[2] + B[3] * B[1]), 1 - 2 * (B[0] * B[0] + B[1] * B[1])); for (let j = 0; j < 2; j++) { const o = this.gf[j]; if (o[4] < 1e-3) continue; qrot(U, 0, B, 0, o[0] * s, 0, o[1] * s); const out = -SIDE[j] * o[2] * D, th = o[3] * D; this._foot(this.BP[0] + U[0], this.BP[1] + U[1], this.BP[2] + U[2], h + out, 0, th, th > 0 ? 1 : 0); this._leg(j, h + out * 0.8, o[4], 0.015, 0, th < 0 ? -th : 0); } }
  _limits() { // elbows and knees are hinges: never backwards, never sideways
    const L = this.lim ??= ['foreL', 'foreR', 'shinL', 'shinR'].map((n) => this.i[n]).filter((i) => i !== undefined);
    for (let c = 0; c < L.length; c++) {
      const i = L[c], s = this.kind[i] === 'fore' ? 1 : -1; this._out(i, G); qrot(U, 0, G, 0, 0, -1, 0); let b = s * atan2(-U[2], -U[1]) / D, d = asin(clamp(U[0], -1, 1)) / D; if (b >= -1e-4 && b <= 152 && abs(d) <= 4) continue;
      eXZY(T, s * b * D, 0, d * D); qmulc(T, 0, T, 0, G, 0); const t = clamp(wrap(2 * atan2(T[1], T[3])), -1.7, 1.7); b = b < -90 ? 152 : clamp(b, 0, 152); d = clamp(d, -4, 4); eXZY(E, s * b * D, 0, d * D); qaxis(T, 0, 0, 1, 0, t); qmul(E, 0, E, 0, T, 0); this._in(i); this._q(i);
    }
  }
  /** angle of an elbow or knee in degrees, 0 = straight */
  bend(name) { const i = this.i[name]; this._out(i, G); qrot(U, 0, G, 0, 0, -1, 0); return (this.kind[i] === 'shin' ? -1 : 1) * atan2(-U[2], -U[1]) / D; }

  // ---------------- living layers
  /** look at a world point (null = let go). Eyes jump first, then head and neck with a small overshoot, the chest follows late. o = { head, neck, chest, eyes: shares, max: degrees, now: true } */
  look(t, o, k = 1) {
    this._begin(); const l = this.lk, h = this.i.head, dt = this.dt, s = l.s; if (h === undefined) return this; l.on = true; if (o) l.o = o; const q = l.o; this._fk(h); qmulc(T, 0, this.BQ, 0, this.WQ, h * 4); qrot(U, 0, T, 0, 0, 0, -1); const y0 = atan2(-U[0], -U[2]), p0 = asin(clamp(U[1], -1, 1)), el = this.i.eyeL, eyes = el !== undefined && (q.eyes ?? 1) > 0;
    if (t) {
      const w = this.WP, a = (el ?? h) * 3, b = (this.i.eyeR ?? h) * 3; this._fk(a / 3); this._fk(b / 3); l.tx = t.x; l.ty = t.y; l.tz = t.z; qrotc(U, 0, this.BQ, 0, t.x - (w[a] + w[b]) / 2, t.y - (w[a + 1] + w[b + 1]) / 2, t.z - (w[a + 2] + w[b + 2]) / 2); let y = atan2(-U[0], -U[2]), p = atan2(U[1], sqrt(U[0] * U[0] + U[2] * U[2]));
      if (abs(y) > 2.4 && l.side) y = l.side * abs(y); l.side = y < 0 ? -1 : 1; const m = (q.max ?? 75) * D; y = clamp(y, -m, m); p = clamp(p, -0.75, 0.85); const g = eyes ? lerp(0.72, 1, smooth(0.17, 0.8, abs(y))) : 1; l.gy = y * g; l.gp = p * (eyes ? 0.85 : 1);
    }
    if (l.k < 1e-4) { s[0] = s[4] = y0; s[2] = s[6] = p0; s[1] = s[3] = s[5] = s[7] = 0; } if (q.now && t) { l.k = k; s[0] = s[4] = l.gy; s[2] = s[6] = l.gp; } l.k += ((t ? k : 0) - l.k) * (1 - exp(-10 * dt)); spring(s, 0, l.gy, 9.5, 0.72, dt); spring(s, 2, l.gp, 9.5, 0.75, dt); spring(s, 4, l.gy, 5.5, 0.8, dt); spring(s, 6, l.gp, 5.5, 0.85, dt);
    const wc = q.chest ?? 0.18, wn = q.neck ?? 0.3, wh = q.head ?? 0.52, sum = wc + wn + wh; if (sum < 1e-4 || l.k < 1e-4) return this; const K = l.k * min(1, sum), dy = (s[0] - y0) * K, dp = (s[2] - p0) * K, cy = (s[4] - y0) * K * wc / sum, cp = (s[6] - p0) * K * wc / sum * 0.6, r = wn / (wn + wh || 1), y1 = y0 + cy, y2 = y1 + (dy - cy) * r;
    this._turn(this.i.chest, y0, y1, cp); this._turn(this.i.neck, y1, y2, (dp - cp) * r); this._turn(h, y2, y0 + dy, (dp - cp) * (1 - r)); return this;
  }
  _turn(i, a, b, p) { if (i === undefined) return; this._fk(i); eYXZ(T, p, b, 0); qaxis(K4, 0, 0, 1, 0, -a); qmul(T, 0, T, 0, K4, 0); qmul(T, 0, this.BQ, 0, T, 0); K4[0] = -this.BQ[0]; K4[1] = -this.BQ[1]; K4[2] = -this.BQ[2]; K4[3] = this.BQ[3]; qmul(T, 0, T, 0, K4, 0); qmul(W1, 0, T, 0, this.WQ, i * 4); this._w(i, W1); }
  _eyes(dt) {
    const a = this.i.eyeL, h = this.i.head; if (a === undefined) return; const l = this.lk, e = l.e, K = l.k * (l.o.eyes ?? 1), f = 1 - exp(-dt / 0.028); if (K < 1e-3 && !this.face && abs(e[0]) + abs(e[1]) + abs(e[2]) + abs(e[3]) < 1e-5) return;
    for (let j = 0; j < 2; j++) { const i = j ? this.i.eyeR : a; let y = 0, p = 0; if (K > 1e-3) { this._fk(i); const w = i * 3, W = this.WP; qrotc(U, 0, this.WQ, h * 4, l.tx - W[w], l.ty - W[w + 1], l.tz - W[w + 2]); y = clamp(atan2(-U[0], -U[2]), -0.6, 0.6) * K; p = clamp(atan2(U[1], sqrt(U[0] * U[0] + U[2] * U[2])), -0.48, 0.4) * K; } e[j * 2] += (y - e[j * 2]) * f; e[j * 2 + 1] += (p - e[j * 2 + 1]) * f; eYXZ(E, e[j * 2 + 1] + this.sacc[1], e[j * 2] + this.sacc[0], 0); this._own(i); }
  }
  /** breathing: k strength, rate breaths per minute (15 calm, 32 afraid), depth 1 calm, 2.5 out of breath. rig.breath = 0..1 for the sound */
  breathe(k = 1, rate = 15, depth = 1) {
    this._begin(); this.bp = frac(this.bp + this.dt * rate / 60); const p = this.bp, w = p < 0.42 ? smooth(0, 0.42, p) : 1 - smooth(0.42, 0.94, p), q = frac(p + 0.05), v = q < 0.42 ? smooth(0, 0.42, q) : 1 - smooth(0.42, 0.94, q), a = w * depth * k, b = v * depth * k, i = this.i, S = this.S; this.breath = w;
    this._add(i.chest, 1.9 * a, 0, 0); this._add(i.spine2, -0.6 * a, 0, 0); this._add(i.neck, -0.9 * a, 0, 0); this._add(i.head, -0.3 * a, 0, 0); this._add(i.clavL, 0, 0.5 * a, -1.9 * a); this._add(i.clavR, 0, -0.5 * a, 1.9 * a);
    if (i.chest !== undefined) { S[i.chest * 3] += 0.010 * a; S[i.chest * 3 + 2] += 0.020 * a; } if (i.spine2 !== undefined) { S[i.spine2 * 3] += 0.007 * b; S[i.spine2 * 3 + 2] += 0.022 * b; } if (i.spine1 !== undefined) S[i.spine1 * 3 + 2] += 0.02 * b; return this;
  }
  /** slow shift of the weight for a standing pose without a Gait (the pose must have feet) */
  sway(k = 1) { this._begin(); this.sp += this.dt; const t = this.sp, x = (sin(t * 0.53) + 0.6 * sin(t * 0.29 + 1)) * 0.6 * k, z = sin(t * 0.41 + 2) * 0.35 * k, i = this.i, h = i.hips * 3, s = this.size; this.P[h] += x * 0.024 * s; this.P[h + 2] += z * 0.014 * s; this.P[h + 1] -= abs(x) * 0.004 * s; this._add(i.hips, 0, 0, x * 1.6); this._add(i.spine1, z * 0.5, 0, -x * 0.9); this._add(i.chest, 0, x * 0.8, -x * 0.9); this._dirty(i.hips); return this; }
  /** a blow or a push: where 'chest' | 'head' | 'clavL' | 'clavR', dir = world direction of the push, power 1 = hard shove. Springs back by itself */
  hit(where, dir, power = 1) { const h = this.ht, l = sqrt(dir.x ** 2 + dir.y ** 2 + dir.z ** 2) || 1, v = 4.6 * power; qrotc(U, 0, this.BQ, 0, dir.x / l, dir.y / l, dir.z / l); const x = U[2] * v, z = -U[0] * v, s = where.endsWith('L') ? 1 : where.endsWith('R') ? -1 : 0; if (where === 'head') { h[7] += x * 1.7; h[9] += z * 1.7; h[1] += x * 0.35; h[3] += z * 0.35; } else { h[1] += x; h[3] += z; h[5] += s * U[2] * v * 0.9; h[7] -= x * 0.75; h[9] -= z * 0.75; h[11] += x * 1.1; } this.hitOn = true; return this; }
  _hits() {
    const h = this.ht, dt = this.dt, i = this.i, r = 1 / D; spring(h, 0, 0, 10, 0.42, dt); spring(h, 2, 0, 10, 0.42, dt); spring(h, 4, 0, 10, 0.5, dt); spring(h, 6, 0, 13, 0.34, dt); spring(h, 8, 0, 13, 0.34, dt); spring(h, 10, 0, 7, 0.4, dt); let e = 0; for (let c = 0; c < 12; c++) e += abs(h[c]); if (e < 2e-3) { h.fill(0); this.hitOn = false; return; }
    const x = h[0] * r, z = h[2] * r, y = h[4] * r; this._add(i.spine1, x * 0.25, y * 0.2, z * 0.25); this._add(i.spine2, x * 0.3, y * 0.3, z * 0.3); this._add(i.chest, x * 0.45, y * 0.5, z * 0.45); this._add(i.neck, h[6] * r * 0.45, 0, h[8] * r * 0.45); this._add(i.head, h[6] * r * 0.55, 0, h[8] * r * 0.55); const a = h[10] * r; this._add(i.armL, a, 0, -abs(a) * 0.3); this._add(i.armR, a, 0, abs(a) * 0.3); this._add(i.foreL, max(0, a) * 0.6, 0, 0); this._add(i.foreR, max(0, a) * 0.6, 0, 0);
  }

  /** the hips lowered or shifted by a Gait, world metres */
  shift(x, y, z) { const h = this.i.hips * 3, k = 1 / this.BS; this.P[h] += x * k; this.P[h + 1] += y * k; this.P[h + 2] += z * k; this._dirty(this.i.hips); }

  // ---------------- asking
  world(name, out) { const i = this.i[name]; if (i === undefined) return out; this._fk(i); const w = this.WP, k = i * 3; return out.set(w[k], w[k + 1], w[k + 2]); }
  quat(name, out) { const i = this.i[name]; this._fk(i); const w = this.WQ, k = i * 4; return out.set(w[k], w[k + 1], w[k + 2], w[k + 3]); }
  /** world place of a point given in body axes of the rest pose, metres of a 1.74 m man from the joint: rig.point('head', 0, -.05, -.15, v) = lips */
  point(name, x, y, z, out) { const i = this.i[name], s = this.size * this.BS; this._fk(i); qrot(U, 0, this.WQ, i * 4, x * s, y * s, z * s); const w = this.WP, k = i * 3; return out.set(w[k] + U[0], w[k + 1] + U[1], w[k + 2] + U[2]); }
  /** capsule between two joints for Chain shapes */
  capsule(a, b, r) { return { a: this.i[a], b: this.i[b], r }; }
}

// ---------------------------------------------------------------- poses in words (0 = standing straight). Joined with a comma = left, right given alone
const relaxed = { arm: { fwd: 2, out: 9, turn: 4 }, fore: { bend: 14, turn: 10 }, hand: { bend: 6 }, grip: 0.28 };
export const POSES = {
  stand: { hips: { fwd: 0 }, spine1: { fwd: 1 }, spine2: { fwd: 1 }, chest: { fwd: 0 }, neck: { fwd: 6 }, head: { fwd: -5 }, ...relaxed, thigh: { out: 3 }, shin: { bend: 2 }, foot: { up: 0, out: 8 }, at: [0, 0, 0], feet: { L: [-0.10, 0, 8, 0], R: [0.10, 0, 8, 0] } },
  sit: { at: [0, 0, 0], seat: 0.46, hips: { fwd: -6 }, spine1: { fwd: 5 }, spine2: { fwd: 6 }, chest: { fwd: 3 }, neck: { fwd: 8 }, head: { fwd: -6 }, arm: { fwd: 32, out: 8 }, fore: { bend: 52, turn: 55 }, hand: { bend: 4 }, grip: 0.2, thigh: { fwd: 84, out: 6 }, shin: { bend: 84 }, foot: { out: 8 }, feet: { L: [-0.13, -0.44, 8, 0], R: [0.13, -0.42, 8, 0] } },
  // Frame-head. The hook is the right hand. He holds himself like somebody who is being painted
  fhStand: { hips: { fwd: 2, left: -1.5 }, spine1: { fwd: 4 }, spine2: { fwd: 6 }, chest: { fwd: 7, turn: -4 }, neck: { fwd: 12 }, head: { fwd: -16, left: 5 }, armL: { fwd: 6, out: 14, turn: 10 }, foreL: { bend: 32, turn: 30 }, handL: { bend: 18, side: 6 }, gripL: { index: 0.10, mid: 0.22, ring: 0.42, pinky: 0.5, thumb: 0.2 }, armR: { fwd: 4, out: 13 }, foreR: { bend: 14 }, handR: { bend: 0 }, thigh: { out: 4 }, shin: { bend: 3 }, foot: { out: 10 }, at: [0, 0, 0], feet: { L: [-0.11, 0.02, 12, 0], R: [0.11, -0.04, 10, 0] } },
  fhWalk: { hips: { fwd: 5 }, spine1: { fwd: 7 }, spine2: { fwd: 9 }, chest: { fwd: 9 }, neck: { fwd: 14 }, head: { fwd: -30, left: -4 }, armL: { fwd: 14, out: 16, turn: 12 }, foreL: { bend: 38, turn: 40 }, handL: { bend: 24 }, gripL: { index: 0.05, mid: 0.2, ring: 0.35, pinky: 0.45, thumb: 0.15 }, armR: { fwd: -6, out: 18 }, foreR: { bend: 20 }, handR: { bend: 0 } },
  fhHunt: { hips: { fwd: 12 }, spine1: { fwd: 10 }, spine2: { fwd: 12 }, chest: { fwd: 12 }, neck: { fwd: 8 }, head: { fwd: -38 }, armL: { fwd: 58, out: 20, turn: 10 }, foreL: { bend: 40, turn: 60 }, handL: { bend: -22 }, gripL: { index: 0.05, mid: 0.05, ring: 0.1, pinky: 0.15, thumb: 0.0, spread: 1 }, armR: { fwd: -28, out: 34 }, foreR: { bend: 48 }, handR: { bend: 0 } },
  fhRaise: { hips: { fwd: -3, turn: -16 }, spine1: { fwd: -3, turn: -8 }, spine2: { fwd: -4, turn: -10 }, chest: { fwd: -5, turn: -16 }, neck: { fwd: 8, turn: 18 }, head: { fwd: -6, turn: 26 }, armL: { fwd: 62, out: 14 }, foreL: { bend: 30, turn: 50 }, handL: { bend: -30 }, gripL: 0.06, armR: { fwd: 128, out: 48 }, foreR: { bend: 74 }, handR: { bend: 0 } },
  fhStrike: { hips: { fwd: 16, turn: 18 }, spine1: { fwd: 14, turn: 10 }, spine2: { fwd: 12, turn: 10 }, chest: { fwd: 14, turn: 18 }, neck: { fwd: 2, turn: -18 }, head: { fwd: -30, turn: -26 }, armL: { fwd: -24, out: 26 }, foreL: { bend: 40 }, handL: { bend: 0 }, gripL: 0.3, armR: { fwd: 76, out: 2 }, foreR: { bend: 12 }, handR: { bend: 0 } },
  fhWind: { hips: { fwd: -2, turn: -26 }, spine1: { turn: -10 }, spine2: { turn: -12 }, chest: { fwd: -4, turn: -18 }, neck: { turn: 24 }, head: { turn: 34, fwd: -4 }, armL: { fwd: 78, out: 6 }, foreL: { bend: 14, turn: 60 }, handL: { bend: -20 }, gripL: 0.05, armR: { fwd: -52, out: 54 }, foreR: { bend: 58 }, handR: { bend: 0 } },
  fhThrown: { hips: { fwd: 14, turn: 22 }, spine1: { fwd: 8, turn: 10 }, spine2: { fwd: 8, turn: 10 }, chest: { fwd: 8, turn: 20 }, neck: { turn: -22 }, head: { fwd: -20, turn: -32 }, armL: { fwd: -36, out: 34 }, foreL: { bend: 36 }, gripL: 0.3, armR: { fwd: 92, out: 2 }, foreR: { bend: 4 }, handR: { bend: 0 } },
  fhPull: { hips: { fwd: -14, turn: -18 }, spine1: { fwd: -2, turn: -8 }, spine2: { turn: -8 }, chest: { fwd: 8, turn: -12 }, neck: { turn: 14 }, head: { fwd: -6, turn: 20 }, armL: { fwd: 64, out: 4, turn: 24 }, foreL: { bend: 62, turn: 60 }, gripL: 0.95, armR: { fwd: 48, out: 14 }, foreR: { bend: 86 }, handR: { bend: 0 } },
  fhScream: { hips: { fwd: -6 }, spine1: { fwd: -8 }, spine2: { fwd: -10 }, chest: { fwd: -16 }, neck: { fwd: -6 }, head: { fwd: -10 }, armL: { fwd: -8, out: 58 }, foreL: { bend: 32 }, handL: { bend: -34 }, gripL: { index: 0, mid: 0, ring: 0.05, pinky: 0.1, thumb: 0, spread: 1 }, armR: { fwd: -8, out: 58 }, foreR: { bend: 32 }, handR: { bend: 0 } },
  fhStagger: { hips: { fwd: -10, left: 8 }, spine1: { fwd: -4 }, spine2: { fwd: 14, left: -6 }, chest: { fwd: 18, turn: 16 }, neck: { fwd: 22, left: 10 }, head: { fwd: 16, left: 14 }, armL: { fwd: 70, out: 30 }, foreL: { bend: 96, turn: 40 }, handL: { bend: 10 }, gripL: 0.15, armR: { fwd: -10, out: 40 }, foreR: { bend: 60 }, handR: { bend: 0 } },
  fhKneel: { at: [0, -0.46, 0.02], hips: { fwd: 6 }, spine1: { fwd: 12 }, spine2: { fwd: 14 }, chest: { fwd: 14 }, neck: { fwd: 14 }, head: { fwd: 2, left: 7 }, armL: { fwd: 58, out: 10 }, foreL: { bend: 30, turn: 80 }, handL: { bend: -46 }, gripL: { all: 0.08, thumb: 0.1, spread: 1 }, armR: { fwd: 14, out: 26 }, foreR: { bend: 30 }, handR: { bend: 0 }, feet: { L: [-0.13, -0.30, 8, 0], R: [0.12, 0.34, 6, -52] } },
  fhGrab: { hips: { fwd: 20, turn: -14 }, spine1: { fwd: 14 }, spine2: { fwd: 14 }, chest: { fwd: 12, turn: -14 }, neck: { fwd: 4, turn: 12 }, head: { fwd: -34, turn: 14 }, armL: { fwd: 84, out: 0 }, foreL: { bend: 12, turn: 20 }, handL: { bend: -4 }, gripL: { all: 0.55, thumb: 0.5 }, armR: { fwd: -30, out: 34 }, foreR: { bend: 60 }, handR: { bend: 0 } },
  fhPoint: { hips: { fwd: 2 }, spine1: { fwd: 3 }, spine2: { fwd: 4 }, chest: { fwd: 4, turn: 6 }, neck: { fwd: 10 }, head: { fwd: -12 }, armL: { fwd: 74, out: 10, turn: 10 }, foreL: { bend: 104, turn: 20 }, handL: { bend: -10 }, gripL: { index: 0, mid: 0.65, ring: 0.8, pinky: 0.85, thumb: 0.6 }, armR: { fwd: 4, out: 14 }, foreR: { bend: 16 }, handR: { bend: 0 } },
};

// ---------------------------------------------------------------- walking: feet are planted in the world and never slide
const VT = new Vector3();
export class Gait {
  /** floor(x, z, y) -> { y }, onStep(side, place, speed). Gait needs game time: update(dt, pos, yaw) with yaw 0 = north, + = clockwise */
  constructor(rig, { floor = null, onStep = null, width = 0.105, lift = 0.075, pace = 1 } = {}) {
    Object.assign(this, { rig, floor, onStep, width, lift, pace }); this.k = rig.size; this.last = new Vector3(); this.v = new Vector3(); this.speed = 0; this.drop = 0; this.side = 0; this.arms = 1; this.fresh = true;
    this.f = [0, 1].map(() => ({ x: 0, y: 0, z: 0, a: 0, fx: 0, fy: 0, fz: 0, fa: 0, tx: 0, ty: 0, tz: 0, ta: 0, t: 1, T: 0.4, th: 0 }));
  }
  _y(x, z, y) { return this.floor ? this.floor(x, z, y).y : y; }
  place(pos, yaw) { const o = this.rig.object, a = -yaw; o.position.copy(pos); o.rotation.y = a; o.updateMatrixWorld(); this.last.copy(pos); this.v.set(0, 0, 0); this.speed = 0; this.drop = 0; const w = this.width * this.k; for (let j = 0; j < 2; j++) { const f = this.f[j], s = SIDE[j] * w; f.x = pos.x + cos(a) * s; f.z = pos.z - sin(a) * s; f.y = this._y(f.x, f.z, pos.y); f.a = a - SIDE[j] * 0.16; f.t = 1; f.th = 0; } this.fresh = false; return this; }
  update(dt, pos, yaw) {
    if (this.fresh) this.place(pos, yaw); const r = this.rig, o = r.object, a = -yaw, k = this.k, g = r.fg; o.position.copy(pos); o.rotation.y = a; r.settle(); r.tick(dt); r._base(); r.gaitOn = true;
    if (dt > 1e-6) { VT.subVectors(pos, this.last).divideScalar(dt); if (VT.lengthSq() > 144) VT.setLength(12); const e = 1 - exp(-dt * 14); this.v.lerp(VT, e); this.last.copy(pos); } const vx = this.v.x, vz = this.v.z, sp = this.speed = sqrt(vx * vx + vz * vz), run = smooth(2.2 * k, 3.4 * k, sp);
    const T = lerp(0.52, 0.30, smooth(0.2, 3.4 * k, sp)) * sqrt(k) / this.pace, A = this.f, w = this.width * k * (1 - 0.35 * smooth(0.3, 1.5, sp)); let worst = -1, wd = 0;
    for (let j = 0; j < 2; j++) { // where each foot would like to stand
      const f = A[j], s = SIDE[j] * w, lead = f.t < 1 ? (1 - f.t) * f.T + T * 0.52 : T * 0.52, x = pos.x + cos(a) * s + vx * lead, z = pos.z - sin(a) * s + vz * lead; f.wx = x; f.wz = z; f.wa = a - SIDE[j] * 0.16;
      if (f.t >= 1) { const d = sqrt((x - f.x) ** 2 + (z - f.z) ** 2) / (0.09 * k + sp * T * 0.55) + abs(wrap(f.wa - f.a)) / 0.5; if (d > wd) { wd = d; worst = j; } }
    }
    const O = worst >= 0 ? A[1 - worst] : null; if (worst >= 0 && wd > 1 && (O.t >= 1 || (run > 0.5 && O.t > 0.55) || O.t > 0.92)) { const f = A[worst]; f.fx = f.x; f.fy = f.y; f.fz = f.z; f.fa = f.a; f.t = 0; f.T = T; f.sp = sp; }
    let low = 0;
    for (let j = 0; j < 2; j++) {
      const f = A[j];
      if (f.t < 1) {
        if (f.t < 0.75 || f.t === 0) { f.tx = f.wx; f.tz = f.wz; f.ta = f.wa; f.ty = this._y(f.tx, f.tz, pos.y); } f.t = min(1, f.t + dt / f.T); const t = f.t, e = t * t * (3 - 2 * t), h = sin(Math.PI * pow(t, 0.85)) * this.lift * k * (1 + 0.8 * run) + max(0, f.ty - f.fy) * sin(Math.PI * t) * 0.7;
        f.x = lerp(f.fx, f.tx, e); f.z = lerp(f.fz, f.tz, e); f.y = lerp(f.fy, f.ty, smooth(0.1, 0.9, t)) + h; f.a = f.fa + wrap(f.ta - f.fa) * e; const m = min(1, f.sp / 1.2); f.th = t < 0.4 ? -0.62 * m * (1 - smooth(0.1, 0.4, t)) * smooth(-0.05, 0.08, t) : 0.30 * m * smooth(0.45, 0.8, t) * (1 - smooth(0.9, 1, t));
        if (f.t >= 1) { f.y = f.ty; f.th = 0; this.onStep?.(j, f, sp); }
      } else { const back = (f.x - pos.x) * sin(a) + (f.z - pos.z) * cos(a); f.th = -min(0.62, max(0, back - 0.16 * k) * 1.5 / k) * smooth(0.15, 0.6, sp); }
    }
    // hips: as high as the longer leg allows, over the standing foot, leaning into the movement
    const hy = pos.y + g.stand * r.BS + r.at[1] * k * r.BS, L = g.L * r.BS * 0.985; for (let j = 0; j < 2; j++) { const f = A[j], s = SIDE[j] * g.hx * r.BS, dx = f.x - pos.x - cos(a) * s, dz = f.z - pos.z + sin(a) * s, d = min(L * 0.9, sqrt(dx * dx + dz * dz)), lift = f.th < 0 ? -f.th * 0.16 * k : 0, top = f.y + lift + g.ha * r.BS + sqrt(L * L - d * d) - g.hy * r.BS; if (f.t >= 1 || f.t > 0.85) low = min(low, top - hy); else low = min(low, top + 0.05 - hy); }
    this.drop += (max(low, -0.45 * k) - 0.03 * k * run - this.drop) * (1 - exp(-dt * 22)); const st = A[0].t < 1 ? 1 : A[1].t < 1 ? -1 : 0; this.side += (st * 0.022 * k * smooth(0.1, 0.8, sp) - this.side) * (1 - exp(-dt * 9)); r.shift(this.side, min(0, this.drop), 0);
    const fw = -(vx * sin(a) + vz * cos(a)), sd = vx * cos(a) - vz * sin(a), sw = clamp(((-(A[0].x - A[1].x) * sin(a)) - (A[0].z - A[1].z) * cos(a)) / (0.62 * k), -1, 1) * this.arms; this.sw = sw;
    r.add(this._m ??= { spine1: { fwd: 0, left: 0, turn: 0 }, chest: { turn: 0, left: 0 }, hips: { turn: 0, left: 0 }, armL: { fwd: 0 }, armR: { fwd: 0 }, foreL: { bend: 0 }, foreR: { bend: 0 } }); const m = this._m; m.spine1.fwd = clamp(fw * 1.6 / k, -6, 12); m.spine1.left = clamp(-sd * 2, -5, 5); m.hips.turn = -sw * 6; m.chest.turn = sw * 8; m.hips.left = -this.side * 60 / k; m.armL.fwd = -sw * (13 + 18 * run); m.armR.fwd = sw * (13 + 18 * run); m.foreL.bend = max(0, -sw) * 12 + 40 * run; m.foreR.bend = max(0, sw) * 12 + 30 * run;
    for (let j = 0; j < 2; j++) { const f = A[j], th = f.th; r._foot(f.x, f.y, f.z, f.a, 0, th, th > 0 ? 1 : 0); r._leg(j, f.a * 0.75 + a * 0.25, 1, 0.012, 0, th < 0 ? -th : 0); }
    return this;
  }
}

// ---------------------------------------------------------------- a skirt of cloth: seven strips of two bones hang, swing and are pushed by the thighs
export class Skirt {
  constructor(rig, prefix = 'coat', n = 7) { this.rig = rig; this.n = n; this.b = []; for (let i = 0; i < n; i++) { const p = rig.R.subarray(rig.i[`${prefix}${String(i).padStart(2, '0')}`] * 3); this.b.push({ u: rig.i[`${prefix}${String(i).padStart(2, '0')}`], l: rig.i[`${prefix}${String(i + n).padStart(2, '0')}`], a: atan2(p[0], -p[2]), s: F64(8) }); } this.last = new Vector3(); this.fresh = true; }
  /** after the gait, before commit */
  update(dt) {
    const r = this.rig, h = r.i.hips; r._fk(h); const W = r.WP, x = W[h * 3], y = W[h * 3 + 1], z = W[h * 3 + 2]; if (this.fresh) { this.last.set(x, y, z); this.fresh = false; } const id = 1 / max(dt, 1e-3); let vx = clamp((x - this.last.x) * id, -6, 6), vy = clamp((y - this.last.y) * id, -3, 3), vz = clamp((z - this.last.z) * id, -6, 6); this.last.set(x, y, z);
    qrotc(U, 0, r.BQ, 0, vx, vy, vz); vx = U[0]; vz = U[2]; const leg = this.leg ??= [r.i.thighL, r.i.thighR], th = [0, 0, 0, 0]; for (let j = 0; j < 2; j++) { r._fk(leg[j]); const k = r.i[j ? 'shinR' : 'shinL']; r._fk(k); qrotc(U, 0, r.BQ, 0, W[k * 3] - W[leg[j] * 3], W[k * 3 + 1] - W[leg[j] * 3 + 1], W[k * 3 + 2] - W[leg[j] * 3 + 2]); th[j * 2] = atan2(U[0], -U[1]); th[j * 2 + 1] = atan2(-U[2], -U[1]); }
    for (const b of this.b) {
      const cx = sin(b.a), cz = cos(b.a), side = cx < 0 ? 0 : 1, near = clamp(abs(cx) * 1.2 + 0.15), out = -(vx * cx - vz * cz) * 0.11, push = max(0, th[side * 2] * cx * near + th[side * 2 + 1] * cz) * 0.95, oth = max(0, th[(1 - side) * 2 + 1] * cz) * (1 - near) * 0.8; const want = clamp(max(push, oth) + max(-0.05, out), -0.08, 1.2), lift = clamp(-vy * 0.12, -0.05, 0.25); const s = b.s;
      if (s[0] < max(push, oth)) s[0] += (max(push, oth) - s[0]) * (1 - exp(-dt * 30)); spring(s, 0, want + lift, 8.5, 0.42, dt); spring(s, 2, want * 0.35 + lift + s[1] * -0.05, 6.5, 0.32, dt); spring(s, 4, clamp((vx * cz + vz * cx) * -0.05, -0.3, 0.3), 7, 0.4, dt);
      const p = r.i.hips; qrotc(U, 0, r.BQ, 0, 0, 1, 0); this._t(b.u, cx, cz, s[0], s[4], p); this._t(b.l, cx, cz, clamp(s[2] - s[0] * 0.3, -0.7, 0.9), s[4] * 0.8, b.u);
    }
  }
  _t(i, cx, cz, a, c, p) { // swing out by a (away from the body) and sideways by c; upper strips hang from the vertical, not from the turned hips
    const r = this.rig; if (p === r.i.hips) { r._fk(p); eYXZ(T, 0, 0, 0); qaxis(T, 0, -cz, 0, -cx, -a); qaxis(K4, 0, cx, 0, -cz, c); qmul(T, 0, T, 0, K4, 0); qmul(W1, 0, r.BQ, 0, T, 0); r._w(i, W1); } else { qaxis(E, 0, -cz, 0, -cx, -a); qaxis(K4, 0, cx, 0, -cz, c); qmul(E, 0, E, 0, K4, 0); r._q(i); }
  }
}
export { EASE, spring };
