// The hedge maze. Every lightning changes it: some hedges go into the ground, others come up. There is always a way out, and for as long as the flash lasts small feet show it.
// Same numbers as tools/art/maze.py: west edge x 22, north edge y -7, 7 x 6 cells of 2.6 m. In: tunnel in the west, row 2. Out: tunnel in the south, column 4.
import * as THREE from 'three';
import { NOISE } from '../actors/walker.js';
import { clamp, rand, v3 } from '../core/space.js';

export const X0 = 22, Y1 = -7, P = 2.6, NX = 7, NY = 6, G = -1.2, IN = [0, 2], OUT = [4, 5], DOWN = 2.75;
export const centre = (c, r) => [X0 + P * (c + 0.5), Y1 - P * (r + 0.5)];
export const cellOf = (x, y) => { const c = Math.floor((x - X0) / P), r = Math.floor((Y1 - y) / P); return c < 0 || r < 0 || c >= NX || r >= NY ? null : [c, r]; };

export async function createMaze(ctx, s, { gap = 0.16, seed = null, far = ctx.q.phone ? 11 : 15 } = {}) {
  const g = await ctx.assets.glb('jhoola'), { mats, scene, world } = ctx, phone = ctx.q.phone, holder = new THREE.Object3D(), group = new THREE.Group(), jobs = [], parts = {}; scene.add(holder, group); const set = mats.lightSet(holder, { h: 1.1, wrap: 0.35 }); let sd = seed ?? 1 + rand() * 1e6; const rnd = () => { sd = (sd * 16807) % 2147483647; return sd / 2147483647; };
  // ---- edges: key 'v c r' = west side of cell c,r; 'h c r' = north side of cell c,r
  const E = new Map(), edge = (k, c, r) => E.get(`${k}${c},${r}`); const add = (k, c, r) => { const v = k === 'v', x = v ? X0 + c * P : X0 + (c + 0.5) * P, y = v ? Y1 - (r + 0.5) * P : Y1 - r * P, rim = v ? c === 0 || c === NX : r === 0 || r === NY, h = 1.12, t = 0.36; E.set(`${k}${c},${r}`, { k: 1, to: 1, v, c, r, x, y, rim, kind: (c * 7 + r * 3 + (v ? 1 : 0)) % 2 ? 'hedge_a' : 'hedge_b', flip: rnd() < 0.5, sp: 1, wob: rnd() * 9, col: world.add({ b: v ? [x - t, y - h, x + t, y + h] : [x - h, y - t, x + h, y + t], z: [-2, 1.2] }) }); };
  for (let c = 0; c <= NX; c++) for (let r = 0; r < NY; r++) add('v', c, r); for (let c = 0; c < NX; c++) for (let r = 0; r <= NY; r++) add('h', c, r);
  const posts = []; for (let c = 0; c <= NX; c++) for (let r = 0; r <= NY; r++) posts.push({ x: X0 + c * P, y: Y1 - r * P, w: rnd() * 6, col: world.add({ c: [X0 + c * P, Y1 - r * P, 0.40], z: [-2, 1.2] }) });
  const set1 = (e, up, now) => { e.to = up ? 1 : 0; if (now) { e.k = e.to; e.col.set({ on: !!up }); } };
  const between = (a, b) => (a[0] !== b[0] ? edge('v', Math.max(a[0], b[0]), a[1]) : edge('h', a[0], Math.max(a[1], b[1])));

  // ---- drawing: one call per kind and material; only what is near
  const vsh = 'attribute vec4 color; varying vec4 vC; varying vec3 vR;', LEAF = { vpars: vsh, vbegin: 'vC = color; vR = position;', fpars: 'varying vec4 vC; varying vec3 vR;' + NOISE, fcolor: '{ float n = fN( vWp * 0.9 ) * 0.6 + fN( vWp * 4.1 ) * 0.4; diffuseColor.rgb *= vC.rgb * vC.rgb * mix( 0.10, 1.0, vC.a ) * ( 0.42 + 0.95 * n ); diffuseColor.rgb = mix( diffuseColor.rgb, diffuseColor.rgb * vec3( 1.35, 0.85, 0.45 ), 0.6 * smoothstep( 0.62, 0.80, fN( vWp * 2.3 + 7.0 ) ) ); }', frough: 'roughnessFactor = 0.36 + 0.40 * fN( vWp * 13.0 );', fout: 'outgoingLight -= reflectedLight.indirectSpecular * 0.7 + reflectedLight.directSpecular * 0.45;' };
  /* the inside of the hedge: leaves in the shade of leaves, they never shine */ const CORE = { ...LEAF, frough: 'roughnessFactor = 0.92;', fout: 'outgoingLight -= reflectedLight.indirectSpecular * 0.9 + reflectedLight.directSpecular * 0.85;' };
  for (const n of ['hedge_a', 'hedge_b', 'hedge_post']) { parts[n] = []; g.nodes.get(n).traverse((o) => { if (!o.isMesh) return; const m = mats.actor(o.material.name, set, { patch: o.material.name === 'hedge' ? CORE : LEAF, key: 'maze_' + o.material.name }); jobs.push(m.userData.ready); const im = new THREE.InstancedMesh(o.geometry, m, n === 'hedge_post' ? posts.length : E.size); im.count = 0; im.frustumCulled = false; im.castShadow = !phone && o.material.name === 'hedge'; im.receiveShadow = true; im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); group.add(im); parts[n].push(im); }); }
  await Promise.all(jobs); const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), S1 = new THREE.Vector3(1, 1, 1), V = new THREE.Vector3(), eu = new THREE.Euler(); const last = new THREE.Vector3(1e9, 0, 0); let busy = true, t = 0;
  function draw() {
    const cnt = { hedge_a: 0, hedge_b: 0, hedge_post: 0 }, px = ctx.camera.position.x, py = -ctx.camera.position.z, put = (n, x, y, z, yaw, tilt) => { eu.set(tilt, yaw, tilt * 0.7); Q.setFromEuler(eu); M4.compose(V.set(x, z, -y), Q, S1); for (const im of parts[n]) im.setMatrixAt(cnt[n], M4); cnt[n]++; };
    for (const e of E.values()) { if (e.k <= 0.01 || Math.hypot(e.x - px, e.y - py) > far) continue; const mv = e.k < 0.99 || Math.abs(e.to - e.k) > 0.01; put(e.kind, e.x, e.y, G - DOWN * (1 - e.k), (e.v ? Math.PI / 2 : 0) + (e.flip ? Math.PI : 0), mv ? 0.05 * Math.sin(t * 38 + e.wob) : 0); }
    for (const p of posts) if (Math.hypot(p.x - px, p.y - py) < far + 1) put('hedge_post', p.x, p.y, G, p.w, 0); for (const n in parts) for (const im of parts[n]) { im.count = cnt[n]; im.instanceMatrix.needsUpdate = true; }
  }
  const near = (e, x, y) => { const h = P / 2, dx = Math.max(Math.abs(x - e.x) - (e.v ? 0.39 : h), 0), dy = Math.max(Math.abs(y - e.y) - (e.v ? h : 0.39), 0); return Math.hypot(dx, dy); };
  /** a new maze: every cell can be reached. Hedges within `keep` metres of the player stay as they are */
  function carve(x, y, keep, gp = gap) {
    const id = Array.from({ length: NX * NY }, (_, i) => i), find = (i) => { while (id[i] !== i) i = id[i] = id[id[i]]; return i; }, cell = (c, r) => r * NX + c, L = [], open = new Set(), me = cellOf(x, y);
    for (const e of E.values()) { if (e.rim) continue; const a = cell(e.c, e.r), b = e.v ? cell(e.c - 1, e.r) : cell(e.c, e.r - 1), mine = me && (a === cell(...me) || b === cell(...me)), fix = keep > 0 && (mine || near(e, x, y) < keep); if (fix) { if (e.to === 0) { open.add(e); id[find(a)] = find(b); } else L.push([e, a, b, 5 + rnd()]); } else L.push([e, a, b, rnd() + (e.v ? 0 : 0.12)]); }
    L.sort((p, q) => p[3] - q[3]); for (const [e, a, b] of L) if (find(a) !== find(b)) { id[find(a)] = find(b); open.add(e); } for (const [e, , , w] of L) if (w < 5 && !open.has(e) && rnd() < gp) open.add(e);
    return open;
  }
  /** number of cells from a cell to the way out, if these edges were open */
  const steps = (from, open) => { const k = (c, r) => r * NX + c, D = new Map([[k(...from), 1]]), q = [from]; while (q.length) { const [c, r] = q.shift(), d = D.get(k(c, r)); if (c === OUT[0] && r === OUT[1]) return d; for (const [dx, dy] of [[1, 0], [0, 1], [-1, 0], [0, -1]]) { const a = c + dx, b = r + dy; if (a < 0 || b < 0 || a >= NX || b >= NY || D.has(k(a, b)) || !open.has(between([c, r], [a, b]))) continue; D.set(k(a, b), d + 1); q.push([a, b]); } } return 99; };
  function route(from, to = OUT) { const k = (c) => c[1] * NX + c[0], prev = new Map([[k(from), null]]), q = [from]; while (q.length) { const c = q.shift(); if (c[0] === to[0] && c[1] === to[1]) { const out = []; for (let p = c; p; p = prev.get(k(p))) out.unshift(p); return out; } for (const [dx, dy] of [[1, 0], [0, 1], [-1, 0], [0, -1]]) { const n = [c[0] + dx, c[1] + dy]; if (n[0] < 0 || n[1] < 0 || n[0] >= NX || n[1] >= NY || prev.has(k(n)) || between(c, n).to > 0) continue; prev.set(k(n), c); q.push(n); } } return null; }
  const M = {
    E, edge, group, set, moved: 0, onMove: null, route, between,
    /** now = without movement. Returns the edges that change */
    change(x, y, { keep = 1.15, now = false, want = 0, tries = 8, gap: gp = gap } = {}) {
      let open = null, best = 1e9; const c0 = cellOf(x, y); for (let i = 0; i < (want && c0 ? tries : 1); i++) { const o = carve(x, y, now ? 0 : keep, gp); if (!want || !c0) { open = o; break; } const l = steps(c0, o), d = Math.abs(l - want); if (d < best) { best = d; open = o; } }
      const ch = []; for (const e of E.values()) { if (e.rim) continue; const up = !open.has(e); if (up !== (e.to > 0)) { ch.push(e); set1(e, up, now); e.sp = 1.5 + rnd() * 1.3; } } busy = true; M.moved++; if (!now && ch.length) { ch.sort((a, b) => near(a, x, y) - near(b, x, y)); M.onMove?.(ch); } return ch; },
    /** way from here to the road as points, or null */
    way(x, y) { const me = cellOf(x, y); if (!me) return null; const w = route(me); return w && [[x, y], ...w.slice(w.length > 1 ? 1 : 0).map((c) => centre(...c)), [centre(...OUT)[0], Y1 - NY * P - 3.4]]; },
    gate(k, up, now) { set1(k === 'in' ? edge('v', 0, IN[1]) : edge('h', OUT[0], NY), up, now); busy = true; }, near,
    show(on) { group.visible = on; set.on = on; busy = on; for (const e of E.values()) e.col.set({ on: on && e.to > 0 }); for (const p of posts) p.col.set({ on }); },
    update(dt) { if (!group.visible) return; t += dt; const c = ctx.camera.position; holder.position.set(Math.max(c.x, X0 - 4), G, Math.min(c.z, 24)); /* the light of the garden, never the warm light of the porch */ let mv = false; for (const e of E.values()) if (e.k !== e.to) { const a = e.k; e.k = e.to > e.k ? Math.min(e.to, e.k + dt * e.sp) : Math.max(e.to, e.k - dt * e.sp); if (a <= 0.35 && e.k > 0.35 && e.to) e.col.set({ on: true }); if (a >= 0.55 && e.k < 0.55 && !e.to) e.col.set({ on: false }); mv = true; } if (mv || busy || last.distanceToSquared(c) > 0.36) { last.copy(c); busy = false; draw(); } },
    dispose() { scene.remove(holder, group); for (const n in parts) for (const im of parts[n]) { im.material.dispose(); im.dispose(); } for (const e of E.values()) e.col.remove(); for (const p of posts) p.col.remove(); set.dispose(); },
  };
  M.gate('in', false, true); M.gate('out', false, true); M.change(0, 0, { now: true }); s.loop((dt) => M.update(dt)); s.keep(M); return M;
}
export const mazeAt = (c, r, z = G) => v3(...centre(c, r), z); void clamp;
