// Texture files with the same content are kept once: node tools/same.mjs  (run after tools/textures.sh)
// writes src/data/same.json { "carve_oak_n": "carve_gold_n", … } and deletes the copies; assets.tex() looks names up there
import { createHash } from 'node:crypto';
import { readdirSync, readFileSync, writeFileSync, unlinkSync, existsSync, statSync } from 'node:fs';

const DIR = 'public/tex/', OUT = 'src/data/same.json', old = existsSync(OUT) ? JSON.parse(readFileSync(OUT, 'utf8')) : {}, all = readdirSync(DIR).filter((f) => f.endsWith('.ktx2')).map((f) => f.slice(0, -5)), have = new Set(all), by = new Map(), same = {};
// an old, worn sheet has the normal map of the new one
for (const n of all) if (n.endsWith('_old_a')) { const o = n.slice(0, -2) + '_n', b = n.slice(0, -6) + '_n'; if (have.has(b) && /^(s_|smalls)/.test(n)) { if (have.has(o)) { unlinkSync(`${DIR}${o}.ktx2`); have.delete(o); } same[o] = b; } }
for (const [k, v] of Object.entries(old)) if (!have.has(k) && have.has(v) && !same[k]) same[k] = v;
let saved = 0; const rank = (n) => [/_old_/.test(n) ? 1 : 0, n.length, n].join();
for (const n of [...have].sort((a, b) => (rank(a) < rank(b) ? -1 : 1))) {
  const h = createHash('sha1').update(readFileSync(`${DIR}${n}.ktx2`)).digest('hex');
  if (by.has(h)) { same[n] = by.get(h); saved += statSync(`${DIR}${n}.ktx2`).size; unlinkSync(`${DIR}${n}.ktx2`); } else by.set(h, n);
}
for (const k of Object.keys(same)) while (same[same[k]]) same[k] = same[same[k]];
writeFileSync(OUT, `${JSON.stringify(Object.fromEntries(Object.entries(same).sort()), null, 1)}\n`);
const names = [...readdirSync(DIR).filter((f) => f.endsWith('_a.ktx2')).map((f) => f.slice(0, -7)), ...Object.keys(same).filter((k) => k.endsWith('_a')).map((k) => k.slice(0, -2))]; writeFileSync(`${DIR}index.json`, JSON.stringify(names.sort()));
console.log(`${Object.keys(same).length} shared, ${(saved / 1e6).toFixed(1)} MB of copies removed, ${(readdirSync(DIR).reduce((s, f) => s + statSync(DIR + f).size, 0) / 1e6).toFixed(1)} MB left`);
