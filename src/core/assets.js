// Loading and caching: GLB (meshopt), KTX2 textures, WebP light maps, JSON. Counts bytes for the loading line.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import SAME from '../data/same.json';

export const BASE = import.meta.env?.BASE_URL ?? './';
const url = (p) => new URL(BASE + p, document.baseURI).href;

export function createAssets(renderer, q) {
  const ktx = new KTX2Loader().setTranscoderPath(url('basis/')).detectSupport(renderer); ktx.setWorkerLimit(q.phone ? 2 : 4);
  const gltf = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const cache = new Map(); const aniso = Math.min(q.phone ? 4 : 8, renderer.capabilities.getMaxAnisotropy());
  const progress = { done: 0, total: 0, on: null };
  const once = (key, make) => { if (!cache.has(key)) { progress.total++; const p = make(); cache.set(key, p); const f = () => { progress.done++; progress.on?.(progress.done / progress.total); }; p.then(f, f); } return cache.get(key); };
  const json = (p) => once('j:' + p, async () => { const r = await fetch(url(p)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); });
  const bin = (p) => once('b:' + p, async () => { const r = await fetch(url(p)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.arrayBuffer(); });
  const index = json('tex/index.json').then((l) => new Set(l), () => new Set());

  async function tex(want, { srgb = want.endsWith('_a'), repeat = true } = {}) {
    const name = SAME[want] ?? want;                 // files with the same content exist only once (tools/same.mjs)
    return once(`t:${name}`, async () => {
      const t = await ktx.loadAsync(url(`tex/${name}.ktx2`)); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
      t.wrapS = t.wrapT = repeat ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping; t.anisotropy = aniso; t.name = name; t.needsUpdate = true; return t;
    });
  }
  // light maps: 8 bit cube root, three independent light groups per file; smaller on a phone
  const light = (name) => once('l:' + name, async () => {
    const r = await fetch(url(`m/${name}.webp`)); if (!r.ok) throw new Error(name + ' ' + r.status); const blob = await r.blob();
    let bmp = await createImageBitmap(blob, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' });
    if (q.phone && bmp.width > 1024) { const b2 = await createImageBitmap(bmp, { resizeWidth: 1024, resizeHeight: 1024, resizeQuality: 'high' }); bmp.close(); bmp = b2; }
    const t = new THREE.Texture(bmp); t.colorSpace = THREE.NoColorSpace; t.flipY = false; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 2; t.name = name; t.needsUpdate = true; return t;
  });
  const glb = (name) => once('g:' + name, async () => {
    const [g, meta] = await Promise.all([gltf.loadAsync(url(`m/${name}.glb`)), json(`m/${name}.json`).catch(() => ({}))]);
    const nodes = new Map(); g.scene.traverse((o) => { if (o.name && !nodes.has(o.name)) nodes.set(o.name, o); });
    return { scene: g.scene, animations: g.animations, meta, nodes, node: (n) => nodes.get(n) };
  });
  function drop(key) { const p = cache.get(key); cache.delete(key); p?.then((v) => v?.dispose?.(), () => {}); }
  return { glb, tex, light, json, bin, index, progress, url, drop, has: async (n) => (await index).has(n), cache };
}
