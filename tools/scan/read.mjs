// node tools/scan/read.mjs in.glb OUTDIR [--tris=12000] [--tex=2048] [--err=0.002]
// A real scanned model -> plain arrays for tools/art/scan.py: OUTDIR/m.json, m.bin (P N UV per material, indices) and a_i.png r_i.png n_i.png (r: occlusion, roughness, metal).
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { weld, simplify, flatten, dequantize, joinPrimitives, metalRough, unpartition } from '@gltf-transform/functions';
import { MeshoptSimplifier } from 'meshoptimizer/simplifier';
import { MeshoptDecoder } from 'meshoptimizer/decoder';
import sharp from 'sharp';
import fs from 'node:fs';
const [, , file, out, ...opt] = process.argv, o = (k, d) => +(opt.find((x) => x.startsWith(`--${k}=`)) ?? `--${k}=${d}`).split('=')[1];
const TRIS = o('tris', 12000), TEX = o('tex', 2048), ERR = o('err', 0.002); fs.mkdirSync(out, { recursive: true });
await MeshoptDecoder.ready; await MeshoptSimplifier.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
let raw = fs.readFileSync(file); if (raw.subarray(0, 14).toString() === 'export default') raw = Buffer.from(raw.toString().match(/"([A-Za-z0-9+/=]{100,})"/)[1], 'base64');
const doc = await io.readBinary(new Uint8Array(raw)), root = doc.getRoot(), ext = root.listExtensionsUsed().map((e) => e.extensionName);
if (ext.includes('KHR_materials_pbrSpecularGlossiness')) await doc.transform(metalRough());
await doc.transform(dequantize()); const mats = root.listMaterials(), by = new Map(); let t0 = 0;
// everything in world space, one bundle per material
const scene = root.getDefaultScene() ?? root.listScenes()[0];
scene.traverse((n) => { const me = n.getMesh(); if (!me) return; const M = n.getWorldMatrix();
  for (const p of me.listPrimitives()) { if (p.getMode() !== 4) continue; const P = p.getAttribute('POSITION'), N = p.getAttribute('NORMAL'), U = p.getAttribute('TEXCOORD_0'), I = p.getIndices(), k = P.getCount(), mi = mats.indexOf(p.getMaterial()); const b = by.get(mi) ?? { p: [], n: [], u: [], i: [], c: 0 }; by.set(mi, b);
    const flip = M[0] * (M[5] * M[10] - M[6] * M[9]) - M[4] * (M[1] * M[10] - M[2] * M[9]) + M[8] * (M[1] * M[6] - M[2] * M[5]) < 0; const v = [0, 0, 0], q = [0, 0];
    for (let j = 0; j < k; j++) { P.getElement(j, v); b.p.push(M[0] * v[0] + M[4] * v[1] + M[8] * v[2] + M[12], M[1] * v[0] + M[5] * v[1] + M[9] * v[2] + M[13], M[2] * v[0] + M[6] * v[1] + M[10] * v[2] + M[14]);
      if (N) { N.getElement(j, v); const a = M[0] * v[0] + M[4] * v[1] + M[8] * v[2], c = M[1] * v[0] + M[5] * v[1] + M[9] * v[2], d = M[2] * v[0] + M[6] * v[1] + M[10] * v[2], l = Math.hypot(a, c, d) || 1; b.n.push(a / l, c / l, d / l); } else b.n.push(0, 1, 0);
      if (U) { U.getElement(j, q); b.u.push(q[0], q[1]); } else b.u.push(0, 0); }
    const m = I ? I.getCount() : k; for (let j = 0; j < m; j += 3) { const a = b.c + (I ? I.getScalar(j) : j), c = b.c + (I ? I.getScalar(j + 1) : j + 1), d = b.c + (I ? I.getScalar(j + 2) : j + 2); flip ? b.i.push(a, d, c) : b.i.push(a, c, d); } b.c += k; t0 += m / 3; b.noN ||= !N; } });
const chunks = [], prims = []; let off = 0; const put = (a) => { const b = Buffer.from(a.buffer, a.byteOffset, a.byteLength); chunks.push(b); const at = off; off += b.length; return at; };
let k = 0, t1 = 0; for (const [mi, b] of by) {
  const P = new Float32Array(b.p), N = new Float32Array(b.n), U = new Float32Array(b.u); let I = new Uint32Array(b.i);
  { // identical corners become one vertex, so that the simplifier can work across them
    const map = new Map(), re = new Uint32Array(b.c); for (let j = 0; j < b.c; j++) { const s = `${Math.round(P[3 * j] * 2e4)},${Math.round(P[3 * j + 1] * 2e4)},${Math.round(P[3 * j + 2] * 2e4)},${Math.round(U[2 * j] * 8192)},${Math.round(U[2 * j + 1] * 8192)},${Math.round(N[3 * j] * 40)},${Math.round(N[3 * j + 1] * 40)},${Math.round(N[3 * j + 2] * 40)}`; const h = map.get(s); if (h === undefined) { map.set(s, j); re[j] = j; } else re[j] = h; } I = I.map((x) => re[x]); }
  const want = Math.floor(I.length / 3 * Math.min(1, TRIS / t0)) * 3; let err = 0;
  if (want < I.length) { const A = new Float32Array(b.c * 5); for (let j = 0; j < b.c; j++) { A.set([N[3 * j], N[3 * j + 1], N[3 * j + 2], U[2 * j], U[2 * j + 1]], j * 5); } [I, err] = MeshoptSimplifier.simplifyWithAttributes(I, P, 3, A, 5, [.5, .5, .5, 1, 1], null, want, ERR, []);
    if (I.length > want * 1.25) { let e2; [I, e2] = MeshoptSimplifier.simplifyWithAttributes(I, P, 3, A, 5, [.2, .2, .2, .3, .3], null, want, ERR * 8, []); err = e2; } }
  const m = mats[mi]; t1 += I.length / 3; const use = new Int32Array(b.c).fill(-1); let c = 0; for (const x of I) if (use[x] < 0) use[x] = c++; const p2 = new Float32Array(c * 3), n2 = new Float32Array(c * 3), u2 = new Float32Array(c * 2); for (let j = 0; j < b.c; j++) { const x = use[j]; if (x < 0) continue; p2.set(P.subarray(3 * j, 3 * j + 3), 3 * x); n2.set(N.subarray(3 * j, 3 * j + 3), 3 * x); u2.set(U.subarray(2 * j, 2 * j + 2), 2 * x); } I = I.map((x) => use[x]);
  let lo = [1e9, 1e9], hi = [-1e9, -1e9]; for (let j = 0; j < c; j++) for (const d of [0, 1]) { lo[d] = Math.min(lo[d], u2[2 * j + d]); hi[d] = Math.max(hi[d], u2[2 * j + d]); }
  const pr = { mat: m?.getName() ?? '', alpha: m?.getAlphaMode() ?? 'OPAQUE', twoSided: !!m?.getDoubleSided(), noN: !!b.noN, uv: [...lo, ...hi], n: c, t: I.length / 3, P: put(p2), N: put(n2), U: put(u2), I: put(new Uint32Array(I)), err, tex: {} };
  const save = async (t, name, f) => { const im = t?.getImage(); if (!im) return; let s = sharp(Buffer.from(im)); const md = await s.metadata(); if (Math.max(md.width, md.height) > TEX) s = s.resize({ width: Math.round(md.width * TEX / Math.max(md.width, md.height)), kernel: 'lanczos3' }); await s.png({ compressionLevel: 3 }).toFile(`${out}/${name}_${k}.png`); pr.tex[name] = [md.width, md.height]; };
  if (m) { pr.color = m.getBaseColorFactor(); pr.rough = m.getRoughnessFactor(); pr.metal = m.getMetallicFactor(); pr.emit = m.getEmissiveFactor(); pr.nk = m.getNormalScale(); await save(m.getBaseColorTexture(), 'a'); await save(m.getMetallicRoughnessTexture(), 'r'); await save(m.getNormalTexture(), 'n'); await save(m.getOcclusionTexture(), 'o'); await save(m.getEmissiveTexture(), 'e');
    pr.sameAO = m.getOcclusionTexture() && m.getOcclusionTexture() === m.getMetallicRoughnessTexture(); }
  prims.push(pr); k++; }
fs.writeFileSync(`${out}/m.bin`, Buffer.concat(chunks)); fs.writeFileSync(`${out}/m.json`, JSON.stringify({ file, prims, tris0: t0, tris: t1, ext }));
console.log(out.split('/').pop(), t0, '->', t1, 'tris', prims.map((p) => `[${p.mat} ${p.alpha} ${Object.keys(p.tex)} ${Object.values(p.tex)[0] ?? ''} uv ${p.uv.map((x) => x.toFixed(2))}]`).join(' '), ext.join(','));
