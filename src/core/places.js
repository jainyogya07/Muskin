// Places (baked rooms): loading, live light groups, lamp slots for normal mapping and highlights, reflections, probes for moving things.
// World: colliders, floors, line of sight. All metadata is in house numbers (x east, y north, z up); see space.js.
import * as THREE from 'three';
import { clamp } from './space.js';
import { createFlames } from '../fx/flames.js';
import { createCells } from './cells.js';

const PI = Math.PI, UP = new THREE.Vector3(0, 1, 0), CANDLE = [1, 0.50, 0.19], TUNGSTEN = [1, 0.56, 0.25], MOON = [0.34, 0.50, 0.92], STAIRS = [1, 0.40, 0.17], WARMWIN = [1, 0.60, 0.29], STORM = [0.72, 0.84, 1], CYAN = [0.30, 0.85, 1];
const COLORS = {
  hall: [CANDLE, CANDLE, CANDLE, CANDLE, MOON, STAIRS], bedroom: [TUNGSTEN, MOON, CANDLE, STORM, CANDLE, CANDLE], corridor: [TUNGSTEN, TUNGSTEN, TUNGSTEN, CANDLE, CYAN, MOON],
  out: [TUNGSTEN, WARMWIN, MOON, STORM, TUNGSTEN, TUNGSTEN], other: [TUNGSTEN, MOON, CANDLE, STORM, TUNGSTEN, MOON],
};
const family = (n) => (/^hall/.test(n) ? 'hall' : /^bedroom/.test(n) ? 'bedroom' : /^corridor/.test(n) ? 'corridor' : /^(front|yard|grounds|garden|facade|highway|playground|maidan|khet|lane|maze)/.test(n) ? 'out' : 'other');
/** the wooden lining of the living room door: the wall is thick, the leaves hang at its far side */
function lining(g) {
  if (g.lined) return; g.lined = true; let leaf = null; g.nodes.get('door_lounge_l').traverse((o) => { if (o.isMesh && /oak|wood/.test(o.material.name) && (!leaf || o.geometry.attributes.position.count > leaf.geometry.attributes.position.count)) leaf = o; }); if (!leaf) return;
  const A = leaf.geometry.attributes, keep = ['_vl0', '_vl1'].filter((k) => A[k]), avg = keep.map((k) => { const a = A[k], n = a.itemSize, s = new Array(n).fill(0); let c = 0; for (let i = 0; i < a.count; i++) { if (A.normal.getX(i) > -0.5) continue; c++; for (let j = 0; j < n; j++) s[j] += a.getComponent(i, j); } return s.map((x) => x / Math.max(c, 1)); });
  const pos = [], nor = [], uv = [], L = keep.map(() => []); let dim = 0.8; const quad = (p, n, u, v) => { for (const i of [0, 1, 2, 0, 2, 3]) { pos.push(p[i][0], p[i][2], -p[i][1]); nor.push(n[0], n[2], -n[1]); const d = [p[i][0] - p[0][0], p[i][1] - p[0][1], p[i][2] - p[0][2]]; uv.push(d[u[0]] * u[1] + 0.1, d[v[0]] * v[1]); L.forEach((l, k) => l.push(...avg[k].map((x) => x * dim))); } };
  const a = 1.88, b = 2.215, y0 = 2.292, y1 = 3.708, h = 2.408; quad([[a, y0, 0], [b, y0, 0], [b, y0, h], [a, y0, h]].reverse(), [0, 1, 0], [0, 1], [2, 1]); quad([[a, y1, 0], [b, y1, 0], [b, y1, h], [a, y1, h]], [0, -1, 0], [0, 1], [2, 1]); quad([[a, y0, h], [a, y1, h], [b, y1, h], [b, y0, h]], [0, 0, -1], [0, 1], [1, 1]);
  // behind panelling and casing: no light from the room next door through the joints
  dim = 0.04; const wall = (a0, a1, z0, z1) => quad([[2.02, a1, z0], [2.02, a0, z0], [2.02, a0, z1], [2.02, a1, z1]], [-1, 0, 0], [1, 1], [2, 1]); wall(0.02, y0 + 0.002, 0, 5); wall(y1 - 0.002, 9.4, 0, 5); wall(y0, y1, h - 0.002, 5); wall(11.4, 11.9, 0, 5);
  const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); q.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); q.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); keep.forEach((k, i) => q.setAttribute(k, new THREE.Float32BufferAttribute(L[i], A[k].itemSize)));
  const m = new THREE.Mesh(q, leaf.material.clone()); m.material.name = leaf.material.name; m.material.side = THREE.DoubleSide; m.name = 'lounge_lining'; g.scene.add(m);
  // moulding over the joint of the two leaves, fixed to the left one
  const b2 = new THREE.BoxGeometry(0.008, 2.385, 0.034).toNonIndexed(), n2 = b2.attributes.position.count; keep.forEach((k, i) => b2.setAttribute(k, new THREE.Float32BufferAttribute(Array.from({ length: n2 }, () => avg[i]).flat(), A[k].itemSize))); const bar = new THREE.Mesh(b2, leaf.material); bar.position.set(2.140, 1.2, -3.0); g.scene.add(bar); g.scene.updateMatrixWorld(true); g.nodes.get('door_lounge_l').attach(bar);
}
const lum = (c) => 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];

export function createPlaces(ctx) {
  const { scene, mats, assets, renderer, q } = ctx, all = new Map(), loading = new Map();
  const NF = mats.NF, cells = createCells(ctx), size = new THREE.Vector3();

  function make(name, g) {
    const meta = g.meta ?? {}, fam = family(name), group = new THREE.Group(); group.name = name; group.visible = false; group.add(g.scene); if (g.nodes?.has?.('door_lounge_l')) lining(g);
    const P = { reach2: fam === 'out' ? 30 : 9, name, meta, group, root: g.scene, part: false, fam, nodes: g.nodes, mats: new Map(), env: null, box: null, peel: { value: meta.peel ?? 0 }, wet: { value: 1 }, rain: { value: 1 }, roll: { value: 0 }, fig: { value: 0 }, small: { value: 1 }, glows: [], tweens: [],
      level: new Float32Array(6), flick: new Float32Array(6).fill(1), color: COLORS[fam].map((c) => [...c]), energy: new Float32Array(6).fill(1), cap: [1, 1, 1], envK: new THREE.Vector3(1, 1, 1) };
    if (name === 'carin') P.pane = { uPo: { value: new THREE.Vector3() }, uPu: { value: new THREE.Vector3(1, 0, 0) }, uPv: { value: new THREE.Vector3(0, 1, 0) }, uPl: { value: new THREE.Vector3(0, 1, 0) }, uPk: { value: new THREE.Vector4() } }; // the light in the car comes through a wet windscreen
    P.node = (n) => g.nodes.get(n) ?? null;
    P.u = { uLp: { value: arr4(NF) }, uLd: { value: arr4(NF) }, uLg: { value: arr4(NF) }, uLh: { value: arr4(NF) }, uLc: { value: arr3(NF) }, uGc: { value: arr3(6) }, tLm0: { value: mats.black }, tLm1: { value: mats.black },
      uBoxMin: { value: new THREE.Vector3() }, uBoxMax: { value: new THREE.Vector3() }, uBoxPos: { value: new THREE.Vector3() }, uEnvK: { value: P.envK } };
    // reflection box: metadata [x0,y0,z0,x1,y1,z1] in house numbers, or nothing (outdoors: distant reflection)
    const b = meta.box ?? (fam === 'hall' ? [-1.9, 0, 0, 1.9, meta.L ?? 14.4, 5.2] : null);
    if (b) { P.box = b; P.u.uBoxMin.value.set(b[0], b[2], -b[4]); P.u.uBoxMax.value.set(b[3], b[5], -b[1]); }
    const e = meta.eye ?? (b ? [(b[0] + b[3]) / 2, (b[1] + b[4]) / 2, 1.5] : null); if (e) P.u.uBoxPos.value.set(e[0], e[2], -e[1]);
    // lamps
    const L = meta.lights ?? []; P.lights = []; P.used = new Uint8Array(6);
    for (const l of L) {
      P.used[l.group] = 1; if (l.kind === 'world') continue;
      let k = l.power / (4 * PI * PI), pos = new THREE.Vector3(l.pos[0], l.pos[2], -l.pos[1]), dir = l.dir ? new THREE.Vector3(l.dir[0], l.dir[2], -l.dir[1]).normalize() : new THREE.Vector3(0, -1, 0), point = 1, size = l.r ?? 0.02;
      if (l.kind === 'area') { k = l.power / (PI * PI); point = 0; size = 0.35 * Math.sqrt((l.size?.[0] ?? 0.5) * (l.size?.[1] ?? 0.5)); if (!l.dir) point = 1; }
      if (l.kind === 'sun') { const d = 300; pos = new THREE.Vector3().copy(P.u.uBoxPos.value).addScaledVector(dir, -d); k = l.power / PI * d * d; size = 6; }
      P.lights.push({ pos, dir, k, point, size, g: l.group, sc: 0 });
    }
    for (let i = 0; i < 6; i++) P.level[i] = meta.levels?.[i] ?? (P.used[i] ? 1 : 0); if (meta.colors) meta.colors.forEach((c, i) => { if (c) P.color[i] = [...c]; });
    P.slot = new Int16Array(NF).fill(-1); P.slotW = new Float32Array(NF); P.fresh = true;
    P.flames = (meta.flames ?? []).map((f) => ({ pos: new THREE.Vector3(f[0], f[2], -f[1]), group: f[3] ?? 0 }));
    // probes: 8 bit cube root -> linear; axis order for us is three's +x -x +y -y +z -z
    if (meta.probes?.p?.length) {
      const n = meta.probes.p.length, src = meta.probes.v, V = new Float32Array(n * 36), pp = new Float32Array(n * 3), map = [0, 1, 4, 5, 3, 2];
      for (let i = 0; i < n; i++) { const p = meta.probes.p[i]; pp[i * 3] = p[0]; pp[i * 3 + 1] = p[2]; pp[i * 3 + 2] = -p[1]; for (let a = 0; a < 6; a++) for (let c = 0; c < 6; c++) { const v = src[i * 36 + map[a] * 6 + c] / 255; V[i * 36 + a * 6 + c] = v * v * v * 6; } }
      P.probeP = pp; P.probeV = V; P.probeN = n; if (fam === 'out') { const O = (P.probeOpen = new Float32Array(36)); for (let k = 0; k < 36; k++) { if (k % 6 !== 2 && k % 6 !== 3) continue; let a = 0; for (let i = 0; i < n; i++) a += V[i * 36 + k]; O[k] = a / n; } } /* far from every lamp only moon and lightning are left */ for (let c = 0; c < 6; c++) { let s = 0; for (let i = c; i < V.length; i += 6) s += V[i]; P.energy[c] = Math.max(s / (n * 6), 1e-4); } delete meta.probes;
    }
    P.glowFor = (n, d) => { const u = { value: new THREE.Vector3() }; P.glows.push({ u, d, g: d.group ?? 0 }); return u; };
    P.setLight = (i, level, rgb) => { P.level[i] = level; if (rgb) { P.color[i][0] = rgb[0]; P.color[i][1] = rgb[1]; P.color[i][2] = rgb[2]; } for (let j = P.tweens.length - 1; j >= 0; j--) if (P.tweens[j].i === i) P.tweens.splice(j, 1); };
    P.lightTo = (i, level, sec) => { for (let j = P.tweens.length - 1; j >= 0; j--) if (P.tweens[j].i === i) P.tweens.splice(j, 1); if (sec > 0) P.tweens.push({ i, a: P.level[i], b: level, t: 0, sec }); else P.level[i] = level; };
    P.at = (n) => meta.pt?.[n] ?? null;
    /** put the whole place somewhere else: x, y, z in house numbers, turn in quarter turns to the left (seen from above), scale (a room as a toy). Everything the place knows about itself moves along: lamps, reflections, probes, floors, colliders, points. host = the place it stands in (its reflections) */
    P.move = ({ x = 0, y = 0, z = 0, turn = 0, scale = 1, host = null } = {}) => {
      const k = ((turn % 4) + 4) % 4, c = [1, 0, -1, 0][k], n = [0, 1, 0, -1][k], S = scale, m2 = (q) => [(q[0] * c - q[1] * n) * S + x, (q[0] * n + q[1] * c) * S + y], m3 = (q) => [...m2(q), q[2] * S + z], b2 = (b) => { const p = m2([b[0], b[1]]), q = m2([b[2], b[3]]); return [Math.min(p[0], q[0]), Math.min(p[1], q[1]), Math.max(p[0], q[0]), Math.max(p[1], q[1])]; };
      const O = (P.home ??= { lights: P.lights.map((l) => ({ p: [l.pos.x, -l.pos.z, l.pos.y], d: l.dir.clone(), k: l.k, size: l.size })), flames: P.flames.map((f) => f.pos.clone()), pp: P.probeP?.slice(), pv: P.probeV?.slice(), po: P.probeOpen?.slice(), box: P.box, eye: [P.u.uBoxPos.value.x, -P.u.uBoxPos.value.z, P.u.uBoxPos.value.y], col: P.solids, floor: P.floors, pt: meta.pt });
      const v3 = (o, q) => o.set(q[0], q[2], -q[1]), box = (b) => { const q = b2([b[0], b[1], b[3], b[4]]); return [q[0], q[1], b[2] * S + z, q[2], q[3], b[5] * S + z]; };
      P.group.position.set(x, z, -y); P.group.rotation.set(0, k * PI / 2, 0); P.group.scale.setScalar(S); P.group.updateMatrixWorld(true); P.small.value = 1 / S;
      P.lights.forEach((l, i) => { const o = O.lights[i]; v3(l.pos, m3(o.p)); l.dir.copy(o.d).applyAxisAngle(UP, k * PI / 2); l.k = o.k * (o.size > 5 ? 1 : S * S); l.size = o.size > 5 ? o.size : o.size * S; }); P.flames.forEach((f, i) => { const o = O.flames[i]; v3(f.pos, m3([o.x, -o.z, o.y])); });
      if (O.box) { P.box = box(O.box); v3(P.u.uBoxMin.value, [P.box[0], P.box[4], P.box[2]]); v3(P.u.uBoxMax.value, [P.box[3], P.box[1], P.box[5]]); } v3(P.u.uBoxPos.value, m3(O.eye));
      if (O.pp) { const ax = [[0, 1, 2, 3, 4, 5], [4, 5, 2, 3, 1, 0], [1, 0, 2, 3, 5, 4], [5, 4, 2, 3, 0, 1]][k], put = (src, out) => { for (let i = 0; i < src.length; i += 36) for (let a = 0; a < 6; a++) for (let g = 0; g < 6; g++) out[i + a * 6 + g] = src[i + ax[a] * 6 + g]; }; for (let i = 0; i < P.probeN; i++) { const q = m3([O.pp[i * 3], -O.pp[i * 3 + 2], O.pp[i * 3 + 1]]); P.probeP[i * 3] = q[0]; P.probeP[i * 3 + 1] = q[2]; P.probeP[i * 3 + 2] = -q[1]; } put(O.pv, P.probeV); if (O.po) put(O.po, P.probeOpen); }
      const zz = (q) => q && [q[0] * S + z, q[1] * S + z], hor = (a) => (k % 2 ? (a === 'x' ? 'y' : 'x') : a);
      P.solids = O.col.map((o, i) => { const q = { ...o, on: P.solids[i]?.on ?? o.on, z: zz(o.z ?? [-1, 4]) }; if (o.b) q.b = b2(o.b); if (o.c) q.c = [...m2(o.c), o.c[2] * S]; if (o.s) { q.s = [...m2([o.s[0], o.s[1]]), ...m2([o.s[2], o.s[3]])]; q.t = (o.t ?? 0.1) * S; } return q; });
      P.floors = O.floor.map((o) => { const q = { ...o }; if (o.b) q.b = b2(o.b); if (o.z0 == null) q.z = (o.z ?? 0) * S + z; else { q.z0 = o.z0 * S + z; q.z1 = o.z1 * S + z; if (!o.bowl) { const ax = o.ax ?? 'y', back = ax === 'x' ? c < 0 || n < 0 : c < 0 || n > 0; q.ax = hor(ax); if (back) [q.z0, q.z1] = [q.z1, q.z0]; } } if (o.hole) q.hole = [...m2(o.hole), o.hole[2] * S]; if (o.bowl) q.bowl = [...m2(o.bowl), o.bowl[2] * S, o.bowl[3] * S]; return q; });
      if (O.pt) meta.pt = Object.fromEntries(Object.entries(O.pt).map(([a, q]) => [a, Array.isArray(q) && q.length >= 2 && q.every((w) => typeof w === 'number') ? [...m2(q), ...(q.length > 2 ? [q[2] * S + z] : []), ...q.slice(3)] : q]));
      for (const m of P.meshes ?? []) { const C = m.userData.cells; if (!C) continue; const B = (C.home ??= C.box.slice()); for (let i = 0; i < C.n * 6; i += 6) { const q = b2([B[i], -B[i + 5], B[i + 3], -B[i + 2]]); C.box[i] = q[0] - x; C.box[i + 1] = B[i + 1] * S; C.box[i + 2] = -(q[3] - y); C.box[i + 3] = q[2] - x; C.box[i + 4] = B[i + 4] * S; C.box[i + 5] = -(q[1] - y); } }
      if (host) { const H = all.get(host); if (H?.box) { P.box = H.box; for (const u of ['uBoxMin', 'uBoxMax', 'uBoxPos']) P.u[u].value.copy(H.u[u].value); } if (H?.env) { P.env = H.env; for (const m of P.mats.values()) if (m.isMeshStandardMaterial) m.envMap = H.env; P.host = H; } } else P.host = null;
      const old = P.at0?.turn ?? 0; P.at0 = { x, y, z, turn: k, scale: S }; P.fresh = true; rebuild(); if (k !== old && !P.host) capture(P); return P;
    };
    return P;
  }
  const arr4 = (n) => Array.from({ length: n }, () => new THREE.Vector4()), arr3 = (n) => Array.from({ length: n }, () => new THREE.Vector3());

  function load(name) {
    if (loading.has(name)) return loading.get(name);
    const job = (async () => {
      const g = await assets.glb(name), P = make(name, g), meshes = []; g.scene.traverse((o) => { if (o.isMesh) meshes.push(o); });
      const wantLm = meshes.some((m) => m.material.name.endsWith('@lm'));
      if (wantLm) { const [a, b] = await Promise.all([assets.light(name + '_lm0').catch(() => null), assets.light(name + '_lm1').catch(() => null)]); if (a) P.u.tLm0.value = a; if (b) P.u.tLm1.value = b; }
      await Promise.all(meshes.map(async (m) => { const n = m.material.name; m.material = await mats.env(P, n); const see = m.material.transparent || /^(glow|shaft|glass|bulb)/.test(n); m.receiveShadow = !see; m.castShadow = !see && !/^(ceiling|sky)/.test(m.name); m.frustumCulled = true; if (see) m.renderOrder = /^shaft/.test(n) ? 3 : 2; }));
      P.meshes = meshes; if (P.flames.length) P.group.add(createFlames(P, mats.G.uTime)); g.scene.updateMatrixWorld(true); all.set(name, P); scene.add(P.group);
      P.solids = (P.meta.col ?? []).map((c) => ({ ...c, on: c.on !== false, place: P })); P.floors = P.meta.floor ?? [];
      const tx = new Set([P.u.tLm0.value, P.u.tLm1.value]); for (const m of P.mats.values()) for (const t of [m.map, m.normalMap, m.roughnessMap, ...Object.values(m.userData.u ?? {}).map((u) => u.value)]) if (t?.isTexture) tx.add(t);
      // in the background, while the player walks: a few textures per picture, shaders compiled by the driver on the side. So nothing jerks
      const calm = !!ctx.script?.began, breath = () => new Promise((ok) => { const k = setTimeout(ok, 60); requestAnimationFrame(() => { clearTimeout(k); ok(); }); }); P.group.visible = false; let n = 0;
      for (const m of meshes) { if (m.material.transparent) continue; cells.split(m, P.group); if (new THREE.Box3().setFromObject(m).getSize(size).y < 0.03) m.castShadow = false; if (calm && m.userData.cells) await breath(); } // flat inlays of the floor throw no shadow
      for (const t of tx) { if (!t.isRenderTargetTexture && t !== mats.blackEnv.texture) { renderer.initTexture(t); if (calm && ++n % 3 === 0) await breath(); } }
      if (renderer.compileAsync) { const rt = renderer.getRenderTarget(); renderer.setRenderTarget(ctx.post?.target ?? null); const ready = renderer.compileAsync(P.group, ctx.camera, scene); renderer.setRenderTarget(rt); await ready.catch(() => {}); if (calm) await breath(); }
      capture(P); return P;
    })();
    loading.set(name, job); job.catch(() => loading.delete(name)); return job;
  }

  /** reflections: draw the place once into a small cube from its middle; also compiles every shader and uploads the meshes */
  function capture(P) {
    const vis = []; for (const o of scene.children) { vis.push(o.visible); if (!o.isLight && o !== ctx.camera) o.visible = o === P.group; }
    const old = P.level.slice(); if (P.meta.cap) P.meta.cap.forEach((v, i) => { P.level[i] = v; }); P.fresh = true; push(P, 1, P.u.uBoxPos.value, true); const fog = scene.fog?.density; if (scene.fog) scene.fog.density = 0; const bg = scene.background; scene.background = null; P.envK.setScalar(0);
    const p = P.u.uBoxPos.value.clone(); if (!P.box && !P.meta.eye) p.set(ctx.camera.position.x, 1.6, ctx.camera.position.z);
    const rt = mats.pmrem.fromScene(scene, 0, 0.12, 80, { size: mats.ENVSIZE, position: p }); P.envRT?.dispose(); P.envRT = rt; P.env = rt.texture; for (const m of P.mats.values()) if (m.isMeshStandardMaterial) m.envMap = P.env;
    P.cap = total(P, [0, 0, 0]); P.level.set(old); P.fresh = true; if (scene.fog) scene.fog.density = fog; scene.background = bg; scene.children.forEach((o, i) => { o.visible = vis[i]; });
  }
  const tot = [0, 0, 0];
  function total(P, out) { out[0] = out[1] = out[2] = 1e-5; for (let i = 0; i < 6; i++) { const k = P.level[i] * P.flick[i] * P.energy[i] * P.used[i], c = P.color[i]; out[0] += c[0] * k; out[1] += c[1] * k; out[2] += c[2] * k; } return out; }

  /** uniforms of one place: group colours, lamp slots (nearest and brightest lamps, faded in and out), reflection strength */
  function push(P, dt, at, now) {
    const { uGc, uLp, uLd, uLg, uLh, uLc } = P.u; for (let i = 0; i < 6; i++) { const k = P.level[i] * P.flick[i], c = P.color[i]; uGc.value[i].set(c[0] * k, c[1] * k, c[2] * k); }
    P.flameSet?.(P.level, P.flick); if (P.host) P.envK.copy(P.host.envK); else { total(P, tot); P.envK.set(Math.min(tot[0] / P.cap[0], 4), Math.min(tot[1] / P.cap[1], 4), Math.min(tot[2] / P.cap[2], 4)); } for (const g of P.glows) { const k = (g.d.glowK ?? 1) * P.level[g.g] * P.flick[g.g]; g.u.value.set(g.d.glow[0] * k, g.d.glow[1] * k, g.d.glow[2] * k); }
    const L = P.lights, n = L.length; if (!n) return;
    for (let i = 0; i < n; i++) { const l = L[i], d2 = l.pos.distanceToSquared(at); l.sc = l.size > 5 ? 1e3 * P.level[l.g] : (P.level[l.g] * Math.min(l.k, 2)) / (d2 + 2); l.in = -1; }
    for (let s = 0; s < NF; s++) if (P.slot[s] >= 0) { L[P.slot[s]].in = s; L[P.slot[s]].sc *= 1.3; }
    for (let s = 0; s < NF; s++) { // a lamp keeps its slot while it is among the NF best
      const i = P.slot[s]; let want = false; if (i >= 0 && L[i].sc > 0) { let r = 0; for (let j = 0; j < n; j++) if (L[j].sc > L[i].sc) r++; want = r < NF; }
      if (now || P.fresh) { if (!want && i >= 0) { L[i].in = -1; P.slot[s] = -1; } P.slotW[s] = want ? 1 : 0; } else P.slotW[s] = clamp(P.slotW[s] + (want ? dt : -dt) * 4);
      if (P.slot[s] >= 0 && !want && P.slotW[s] <= 0) { L[P.slot[s]].in = -1; P.slot[s] = -1; }
      if (P.slot[s] < 0) { let b = -1; for (let j = 0; j < n; j++) if (L[j].in < 0 && L[j].sc > 0 && (b < 0 || L[j].sc > L[b].sc)) b = j; if (b >= 0) { P.slot[s] = b; L[b].in = s; P.slotW[s] = now || P.fresh ? 1 : 0; const l = L[b]; uLp.value[s].set(l.pos.x, l.pos.y, l.pos.z, l.size); uLd.value[s].set(l.dir.x, l.dir.y, l.dir.z, l.point); uLg.value[s].set(+(l.g === 0), +(l.g === 1), +(l.g === 2), +(l.g === 3)); uLh.value[s].set(+(l.g === 4), +(l.g === 5), l.k, 0); } }
      const j = P.slot[s]; if (j >= 0) { uLh.value[s].w = P.slotW[s]; const g = uGc.value[L[j].g]; uLc.value[s].set(g.x, g.y, g.z); } else { uLh.value[s].set(0, 0, 0, 0); uLg.value[s].set(0, 0, 0, 0); uLc.value[s].set(0, 0, 0); }
    }
    P.fresh = false;
  }

  // ---- moving things ------------------------------------------------------------------------------------------------------------
  const B = new Float32Array(36), S = new Float32Array(36), vg = new Float32Array(6), AX = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], dir = new THREE.Vector3();
  function lightSet(s, dt) {
    if (s.fix) { s.fix(s.u, dt); return; } s.object.getWorldPosition(s.p); s.p.y += s.h; const P = placeAt(s.p) ?? s.place; if (!P) return; if (P !== s.place) { s.place = P; s.slot = new Int16Array(3).fill(-1); s.w = new Float32Array(3); s.fresh = true; if (P.env) for (const m of s.mats) m.envMap = P.env; }
    s.u.uEnvK.value.copy(P.envK); B.fill(0);
    if (P.probeN) { let W = 0; for (let i = 0; i < P.probeN; i++) { const x = P.probeP[i * 3] - s.p.x, y = P.probeP[i * 3 + 1] - s.p.y, z = P.probeP[i * 3 + 2] - s.p.z, d2 = x * x + y * y + z * z; if (d2 > P.reach2) continue; const w = 1 / ((d2 + 0.08) * (d2 + 0.08)); W += w; for (let k = 0, o = i * 36; k < 36; k++) B[k] += w * P.probeV[o + k]; } if (W > 0) for (let k = 0; k < 36; k++) B[k] /= W; else if (P.probeOpen) B.set(P.probeOpen); else B.fill(0.004); }
    else for (let k = 0; k < 36; k++) B[k] = P.used[k % 6] ? 0.012 : 0;
    const L = P.lights, n = L.length; let a = -1, b = -1, c = -1; // three strongest lamps here
    for (let i = 0; i < n; i++) { const l = L[i]; dir.subVectors(l.pos, s.p); const d2 = Math.max(dir.lengthSq(), 0.09); dir.multiplyScalar(1 / Math.sqrt(d2)); l.e = l.k / d2 * Math.max(l.point, -dir.dot(l.dir)) * P.level[l.g] * P.flick[l.g]; l.s3 = l.e * (s.slot[0] === i || s.slot[1] === i || s.slot[2] === i ? 1.35 : 1); if (l.s3 <= 0) continue; if (a < 0 || l.s3 > L[a].s3) { c = b; b = a; a = i; } else if (b < 0 || l.s3 > L[b].s3) { c = b; b = i; } else if (c < 0 || l.s3 > L[c].s3) c = i; }
    S.fill(0);
    for (let j = 0; j < 3; j++) {
      let i = s.slot[j]; const want = i >= 0 && (i === a || i === b || i === c); if (s.fresh) { i = s.slot[j] = [a, b, c][j]; s.w[j] = 1; } else { s.w[j] = clamp(s.w[j] + (want ? dt : -dt) * 5); if (!want && s.w[j] <= 0) { i = -1; for (const t of [a, b, c]) if (t >= 0 && s.slot[0] !== t && s.slot[1] !== t && s.slot[2] !== t) { i = t; break; } s.slot[j] = i; } }
      if (i < 0) continue; const l = L[i]; dir.subVectors(l.pos, s.p); const d2 = Math.max(dir.lengthSq(), 0.09); dir.multiplyScalar(1 / Math.sqrt(d2)); const e = l.k / d2 * Math.max(l.point, -dir.dot(l.dir)) * s.w[j];
      for (let x = 0; x < 6; x++) S[x * 6 + l.g] += e * Math.max(AX[x][0] * dir.x + AX[x][1] * dir.y + AX[x][2] * dir.z, 0);
    }
    for (let g = 0; g < 6; g++) { let v = 1, m = 0; for (let x = 0; x < 6; x++) m = Math.max(m, S[x * 6 + g]); if (P.probeN && m > 0) for (let x = 0; x < 6; x++) { const e = S[x * 6 + g]; if (e > m * 0.35) { const t = clamp((B[x * 6 + g] / e - 0.15) / 0.6); v = Math.min(v, t * t * (3 - 2 * t)); } } s.vg ??= new Float32Array(6).fill(1); s.vg[g] = s.fresh ? v : s.vg[g] + (v - s.vg[g]) * Math.min(1, dt * 8); vg[g] = s.vg[g]; }
    const G = P.u.uGc.value; for (let x = 0; x < 6; x++) { const o = s.u.uCube.value[x]; o.set(0, 0, 0); for (let g = 0; g < 6; g++) { const bk = B[x * 6 + g]; if (bk > 0) { const k = Math.max(bk - vg[g] * S[x * 6 + g], bk * 0.1); o.x += G[g].x * k; o.y += G[g].y * k; o.z += G[g].z * k; } } }
    for (let j = 0; j < 3; j++) { const i = s.slot[j], kc = s.u.uKc.value[j]; if (i < 0) { kc.set(0, 0, 0); continue; } const l = L[i]; dir.subVectors(s.p, l.pos).normalize(); const k = l.k * Math.max(l.point, dir.dot(l.dir)) * s.w[j] * vg[l.g]; kc.copy(G[l.g]).multiplyScalar(k); s.u.uKp.value[j].set(l.pos.x, l.pos.y, l.pos.z, Math.max(l.size, 0.03)); }
    s.fresh = false; s.after?.(s.u, dt);
  }

  // ---- world --------------------------------------------------------------------------------------------------------------------
  let cols = [], floors = []; const extra = [];
  function rebuild() { cols = [...extra]; floors = []; for (const P of all.values()) if (P.group.visible || P.solidAlways) { cols.push(...P.solids); for (const f of P.floors) floors.push(f); } }
  function placeAt(p) { const x = p.x, y = -p.z; let best = null, bz = -1e9; for (const P of all.values()) { if (!P.group.visible) continue; for (const f of P.floors) { if (!on(f, x, y)) continue; const z = fz(f, x, y); if (z <= p.y + 0.6 && z > bz + (P.fam === 'out' ? 0.05 : -0.01)) { bz = z; best = P; } } } if (!best) for (const P of all.values()) if (P.group.visible) return P; return best; }
  // floor patches: level (z) · slope (z0, z1 along ax) · bowl [x, y, r0, r1] (z0 inside r0, z1 at the rim); hole [x, y, r] cuts a round opening for a bowl
  const on = (f, x, y) => f.b && x >= f.b[0] && x <= f.b[2] && y >= f.b[1] && y <= f.b[3] && !(f.hole && Math.hypot(x - f.hole[0], y - f.hole[1]) < f.hole[2]) && !(f.bowl && Math.hypot(x - f.bowl[0], y - f.bowl[1]) > f.bowl[3]);
  const fz = (f, x, y) => { if (f.z0 == null) return f.z ?? 0; if (f.bowl) { const t = clamp((Math.hypot(x - f.bowl[0], y - f.bowl[1]) - f.bowl[2]) / (f.bowl[3] - f.bowl[2])); return f.z0 + (f.z1 - f.z0) * t * t * (3 - 2 * t); } const [a, b, v] = f.ax === 'x' ? [f.b[0], f.b[2], x] : [f.b[1], f.b[3], y]; return f.z0 + (f.z1 - f.z0) * clamp((v - a) / (b - a)); };
  const hitF = { y: 0, m: 'marble', ok: false };
  const world = {
    /** slide a standing circle; pos is a Vector3 (feet) and is changed */
    move(pos, dx, dz, r = 0.3, h = 1.7) {
      const steps = Math.max(1, Math.ceil(Math.hypot(dx, dz) / (r * 0.5))); let hit = false;
      for (let k = 0; k < steps; k++) {
        pos.x += dx / steps; pos.z += dz / steps;
        for (let it = 0; it < 4; it++) {
          let moved = false; const x = pos.x, y = -pos.z; let ox = 0, oy = 0, deep = 1e-5;
          for (let i = 0; i < cols.length; i++) {
            const c = cols[i]; if (!c.on) continue; if (c.z && (c.z[1] <= pos.y + 0.28 || c.z[0] >= pos.y + h)) continue; let nx, ny, d;
            if (c.b) { const b = c.b; if (x < b[0] - r || x > b[2] + r || y < b[1] - r || y > b[3] + r) continue; const qx = x < b[0] ? b[0] : x > b[2] ? b[2] : x, qy = y < b[1] ? b[1] : y > b[3] ? b[3] : y; nx = x - qx; ny = y - qy; d = Math.hypot(nx, ny); if (d > 1e-6) { nx /= d; ny /= d; d = r - d; } else { const l = x - b[0], R = b[2] - x, dn = y - b[1], u = b[3] - y, m = Math.min(l, R, dn, u); nx = m === l ? -1 : m === R ? 1 : 0; ny = nx ? 0 : m === dn ? -1 : 1; d = r + m; } }
            else if (c.c) { nx = x - c.c[0]; ny = y - c.c[1]; d = Math.hypot(nx, ny); const t = r + c.c[2] - d; if (t <= 0) continue; if (d < 1e-6) { nx = 1; ny = 0; } else { nx /= d; ny /= d; } d = t; }
            else if (c.s) { const s = c.s, ux = s[2] - s[0], uy = s[3] - s[1], t = clamp(((x - s[0]) * ux + (y - s[1]) * uy) / (ux * ux + uy * uy + 1e-9)); nx = x - s[0] - ux * t; ny = y - s[1] - uy * t; d = Math.hypot(nx, ny); const o = r + (c.t ?? 0.1) / 2 - d; if (o <= 0) continue; if (d < 1e-6) { nx = -uy; ny = ux; d = Math.hypot(nx, ny) || 1; } nx /= d; ny /= d; d = o; }
            else continue;
            if (d > deep) { deep = d; ox = nx * d; oy = ny * d; moved = true; }
          }
          if (!moved) break; pos.x += ox; pos.z -= oy; hit = true;
        }
      }
      return hit;
    },
    /** highest floor at or below y + 0.5 (y is a height in metres; leave it out for the lowest storey) */
    floor(x, z, y = 0) { const hy = -z; hitF.ok = false; let b = -1e9; for (let i = 0; i < floors.length; i++) { const f = floors[i]; if (!on(f, x, hy)) continue; const v = fz(f, x, hy); if (v <= y + 0.5 && v >= b) { b = v; hitF.y = v; hitF.m = f.m ?? 'marble'; hitF.ok = true; } } if (!hitF.ok) { hitF.y = y; hitF.m = 'marble'; } return hitF; },
    /** does anything solid stand between two points? */
    blocked(a, b) {
      const ax = a.x, ay = -a.z, az = a.y, dx = b.x - a.x, dy = -(b.z - a.z), dz = b.y - a.y;
      for (let i = 0; i < cols.length; i++) {
        const c = cols[i]; if (!c.on || c.see) continue; let t0 = 0, t1 = 1; const z0 = c.z?.[0] ?? -1, z1 = c.z?.[1] ?? 4;
        if (c.b) { if (slab(ax, dx, c.b[0], c.b[2]) && slab(ay, dy, c.b[1], c.b[3]) && slab(az, dz, z0, z1)) return true; }
        else if (c.s || c.c) { const r = c.c ? c.c[2] : (c.t ?? 0.1) / 2, sx = c.c ? c.c[0] : c.s[0], sy = c.c ? c.c[1] : c.s[1], ex = c.c ? sx : c.s[2], ey = c.c ? sy : c.s[3]; for (let k = 1; k < 16; k++) { const t = k / 16, x = ax + dx * t, y = ay + dy * t, z = az + dz * t; if (z < z0 || z > z1) continue; const ux = ex - sx, uy = ey - sy, w = clamp(((x - sx) * ux + (y - sy) * uy) / (ux * ux + uy * uy + 1e-9)); if (Math.hypot(x - sx - ux * w, y - sy - uy * w) < r + 0.02) return true; } }
        function slab(o, d, lo, hi) { if (Math.abs(d) < 1e-6) return o >= lo && o <= hi; let u = (lo - o) / d, v = (hi - o) / d; if (u > v) { const w = u; u = v; v = w; } if (u > t0) t0 = u; if (v < t1) t1 = v; return t0 <= t1; }
      }
      return false;
    },
    solid(id, on) { let n = 0; for (const P of all.values()) for (const c of P.solids) if (c.id === id) { c.on = on; n++; } for (const c of extra) if (c.id === id) { c.on = on; n++; } return n; },
    add(c) { const e = { on: true, ...c }; extra.push(e); rebuild(); return { set: (v) => { Object.assign(e, v); }, remove() { const i = extra.indexOf(e); if (i >= 0) extra.splice(i, 1); rebuild(); } }; },
    get colliders() { return cols; }, get floors() { return floors; }, rebuild,
  };

  const places = {
    all, load, capture, placeAt, /** see cells.js */ cells, gate: cells.gate, cull: cells.cull, uncull: cells.uncull, get: (n) => all.get(n) ?? null,
    /** on = true, false, or a list of nodes: only these parts of it */
    show(name, on = true) { const P = all.get(name); if (!P) return null; const L = Array.isArray(on) ? on : null; for (const c of P.root.children) if (L || P.part) { if (c.userData.was == null) c.userData.was = c.visible; c.visible = L ? L.includes(c.name.replace(/_m$/, '')) : c.userData.was; if (!L) c.userData.was = null; } for (const c of P.group.children) if (c !== P.root) c.visible = !L; P.part = !!L; P.group.visible = !!on; P.fresh = true; rebuild(); return P; },
    /** take a part out of a place: cut(name, test, key)(false) hides every triangle for which test(x, y, z) in house numbers is true (two rooms that share the same space, the leaf of a painted door). One cut per key, any number of keys */
    cut(name, test, key = '') {
      const P = all.get(name); if (!P) return () => {}; P.cuts ??= new Map(); P.tags ??= []; if (P.cuts.has(key)) return P.cuts.get(key).fn;
      const bit = 1 << P.cuts.size, m = new THREE.Vector3(); P.group.updateMatrixWorld(true); // every mesh keeps its whole index, and for every triangle the cuts it belongs to
      P.root.traverse((o) => { const ix = o.geometry?.index; if (!o.isMesh || !ix) return; let T = P.tags.find((t) => t.o === o), hit = T?.tag ?? null; const src = T?.idx ?? ix.array, p = o.geometry.attributes.position; for (let i = 0; i < src.length; i += 3) { let x = 0, y = 0, z = 0; for (let k = 0; k < 3; k++) { m.fromBufferAttribute(p, src[i + k]).applyMatrix4(o.matrixWorld); x += m.x / 3; y -= m.z / 3; z += m.y / 3; } if (test(x, y, z)) (hit ??= new Uint8Array(src.length / 3))[i / 3] |= bit; } if (hit && !T) P.tags.push({ o, idx: src.slice(), tag: hit, off: 0 }); });
      const C = { on: true, fn(on) { if (C.on === !!on) return; C.on = !!on; let off = 0, b = 1; for (const c of P.cuts.values()) { if (!c.on) off |= b; b <<= 1; } for (const T of P.tags) { if (T.off === off) continue; T.off = off; const ix = T.o.geometry.index, a = ix.array; let n = 0; for (let i = 0; i < T.tag.length; i++) if (!(T.tag[i] & off)) { a[n++] = T.idx[i * 3]; a[n++] = T.idx[i * 3 + 1]; a[n++] = T.idx[i * 3 + 2]; } ix.needsUpdate = true; T.o.geometry.setDrawRange(0, n); cells.refit(T.o, (t) => !(T.tag[t] & off)); } P.fresh = true; } };
      P.cuts.set(key, C); return C.fn;
    },
    only(...names) { for (const P of all.values()) if (P.cuts) for (const c of P.cuts.values()) c.fn(true); for (const P of all.values()) { if (P.part) places.show(P.name, true); P.group.visible = names.includes(P.name); P.fresh = true; } rebuild(); },
    point(n) { for (const P of all.values()) if (P.group.visible && P.meta.pt?.[n]) return P.meta.pt[n]; for (const P of all.values()) if (P.meta.pt?.[n]) return P.meta.pt[n]; return null; },
    node(n) { for (const P of all.values()) if (P.group.visible && P.nodes.has(n)) return P.nodes.get(n); for (const P of all.values()) if (P.nodes.has(n)) return P.nodes.get(n); return null; },
    drop(name) { const P = all.get(name); if (!P) return; P.pics?.dispose?.(); P.pics = null; scene.remove(P.group); all.delete(name); loading.delete(name); for (const m of P.meshes) m.geometry.dispose(); for (const m of P.mats.values()) m.dispose(); P.envRT?.dispose(); for (const k of ['tLm0', 'tLm1']) if (P.u[k].value !== mats.black) P.u[k].value.dispose(); for (const k of ['g:' + name, `l:${name}_lm0`, `l:${name}_lm1`]) assets.cache.delete(k); rebuild(); },
    update(dt, t) {
      for (const P of all.values()) { for (let j = P.tweens.length - 1; j >= 0; j--) { const w = P.tweens[j]; w.t += dt; const k = clamp(w.t / w.sec); P.level[w.i] = w.a + (w.b - w.a) * k * k * (3 - 2 * k); if (k >= 1) P.tweens.splice(j, 1); } if (P.group.visible) push(P, dt, ctx.camera.position, false); }
      for (const s of mats.sets) if (s.on && s.object.visible !== false) lightSet(s, dt);
    },
  };
  return { places, world };
}
