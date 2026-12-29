// node tools/pack.mjs raw.glb out.glb  — reorder, quantise, meshopt-compress. Custom vertex light (_VL0/_VL1) and morphs survive.
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions';
import { meshopt, prune, dedup, quantize, reorder, simplify } from '@gltf-transform/functions';
import { MeshoptSimplifier } from 'meshoptimizer/simplifier';
import { MeshoptEncoder } from 'meshoptimizer/encoder';
import { MeshoptDecoder } from 'meshoptimizer/decoder';
import fs from 'node:fs';
import path from 'node:path';
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const [, , a, b, ...opt] = process.argv;
// metadata (lights, colliders, floors, named points) goes to a small json next to the glb
const raw = fs.readFileSync(a); const js = JSON.parse(raw.subarray(20, 20 + raw.readUInt32LE(12)).toString()); fs.writeFileSync(b.replace(/\.glb$/, '.json'), JSON.stringify(js.extras ?? {}));
const warn = console.warn; console.warn = () => {};
const doc = await io.read(a);
const skin = opt.includes('--skin'), less = opt.find((o) => o.startsWith('--less='));
if (less) { await MeshoptSimplifier.ready; await doc.transform(simplify({ simplifier: MeshoptSimplifier, ratio: +less.slice(7), error: +(opt.find((o) => o.startsWith('--err=')) ?? '--err=0.004').slice(6), lockBorder: false })); } // a lighter copy for phones
// every mesh goes into a child, so the named node keeps its pivot (hinge) after quantisation moves the mesh node
if (!skin) for (const n of doc.getRoot().listNodes()) if (n.getMesh()) { const c = doc.createNode(n.getName() + '_m').setMesh(n.getMesh()); n.setMesh(null).addChild(c); }
if (opt.includes('--metres')) { // positions stay in metres (shaders that move vertices need that)
  await doc.transform(prune({ keepAttributes: true, keepLeaves: true, keepExtras: true }), reorder({ encoder: MeshoptEncoder, target: 'size' }), quantize({ pattern: /^(NORMAL|TEXCOORD.*|JOINTS.*|WEIGHTS.*|_.*)$/, quantizeNormal: 10, quantizeTexcoord: 14, quantizeWeight: 8, quantizeGeneric: 12 })); doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
} else await doc.transform(prune({ keepAttributes: true, keepLeaves: true, keepExtras: true }), meshopt({ encoder: MeshoptEncoder, level: 'medium', quantizePosition: 16, quantizeNormal: 10, quantizeTexcoord: skin ? 14 : 16, quantizeWeight: 8, quantizationVolume: skin ? 'scene' : 'mesh' }));
await io.write(b, doc);
let t = 0; for (const m of doc.getRoot().listMeshes()) for (const p of m.listPrimitives()) t += p.getIndices().getCount() / 3;
console.log(b.split('/').pop(), (fs.statSync(a).size / 1e6).toFixed(2), '->', (fs.statSync(b).size / 1e6).toFixed(2), 'MB', t, 'tris');
for (const k of ['lm0', 'lm1']) { const f = a.replace(/\.glb$/, `_${k}.webp`), o = b.replace(/\.glb$/, `_${k}.webp`); if (fs.existsSync(f)) { fs.copyFileSync(f, o); console.log(' ', path.basename(o), (fs.statSync(o).size / 1e6).toFixed(2), 'MB'); } }
