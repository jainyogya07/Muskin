// node tools/inv.mjs : every model file with triangles, meshes, nodes, materials
import { readFileSync, readdirSync, statSync } from 'node:fs';
for (const f of readdirSync('public/m').filter((f) => f.endsWith('.glb')).sort()) {
  const b = readFileSync('public/m/' + f), n = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + n)); let t = 0; const mats = new Set();
  const use = {}; (j.nodes ?? []).forEach((q) => { if (q.mesh !== undefined) use[q.mesh] = (use[q.mesh] ?? 0) + 1; }); (j.meshes ?? []).forEach((m, i) => m.primitives.forEach((p) => { t += (j.accessors[p.indices]?.count ?? 0) / 3 * (use[i] ?? 0); if (p.material !== undefined) mats.add(j.materials[p.material]?.name); }));
  console.log(f.padEnd(24), String(Math.round(t)).padStart(8), 'tris', String((statSync('public/m/' + f).size / 1e6).toFixed(2)).padStart(6), 'MB', String((j.meshes ?? []).length).padStart(4), 'meshes', String((j.nodes ?? []).length).padStart(4), 'nodes', (j.skins ? 'skin ' + j.skins[0].joints.length : ''), [...mats].join(' ').slice(0, 150));
}
