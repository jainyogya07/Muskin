// node pose.mjs in.json out.json : the poses of the game for the cloth of the models. in = [{ glb, scale, frames:[{ pose: name|obj, add:{}, look:[x,y,z], leaf:[l,r] }] }] -> skin matrices (row major 3x4, three.js axes) per frame, order of joints of the glb skin
import fs from 'node:fs'; import { pathToFileURL } from 'node:url';
const R = new URL('../../', import.meta.url).pathname; const THREE = await import(pathToFileURL(R + 'node_modules/three/build/three.module.js').href);
const { Rig, POSES } = await import(pathToFileURL(R + 'src/core/rig.js').href);
for (const f of ['owner', 'framehead', 'furnace', 'guest', 'carousel']) { try { await import(pathToFileURL(R + `src/actors/${f}.js`).href); } catch (e) { console.error('no import', f, e.message.slice(0, 120)); } }
const glb = (p) => { const b = fs.readFileSync(p), n = b.readUInt32LE(12); return JSON.parse(b.subarray(20, 20 + n).toString()); };
/** { names, parents, local } of human.skeleton() instead of a file */
const fromSkel = (k) => ({ skins: [{ joints: k.names.map((_, i) => i) }], nodes: k.names.map((name, i) => ({ name, translation: k.local[i], children: k.parents.flatMap((p, c) => (p === i ? [c] : [])) })) });
const jobs = JSON.parse(fs.readFileSync(process.argv[2])), out = [];
for (const j of jobs) {
  const J = j.skel ? fromSkel(j.skel) : glb(j.glb), sk = J.skins[0], bones = J.nodes.map((n, i) => { const o = sk.joints.includes(i) ? new THREE.Bone() : new THREE.Object3D(); o.name = n.name || 'n' + i; if (n.translation) o.position.fromArray(n.translation); if (n.rotation) o.quaternion.fromArray(n.rotation); return o; });
  const root = new THREE.Group(); J.nodes.forEach((n, i) => (n.children || []).forEach((c) => bones[i].add(bones[c]))); bones.forEach((b) => { if (!b.parent) root.add(b); }); root.updateMatrixWorld(true);
  const js = sk.joints.map((i) => bones[i]), rest = js.map((b) => b.matrixWorld.clone().invert()); const top = js.find((b) => !b.parent.isBone);
  const rig = new Rig(root); const fr = [];
  for (const f of j.frames) {
    rig.tick(1 / 24); rig.reset?.(typeof f.pose === 'string' ? POSES[f.pose] : f.pose); rig.pose(typeof f.pose === 'string' ? POSES[f.pose] : f.pose);
    if (f.to) rig.blend?.(typeof f.pose === 'string' ? POSES[f.pose] : f.pose, typeof f.to === 'string' ? POSES[f.to] : f.to, f.k);
    if (f.leaf) rig.add({ faceL: { turn: 112 * f.leaf[0] }, faceR: { turn: -112 * f.leaf[1] } }, 1);
    if (f.add) rig.add(f.add, 1);
    if (f.look) rig.look(new THREE.Vector3(...f.look), { now: true, ...(f.lookOpt || {}) });
    rig.commit(); const m = new THREE.Matrix4();
    fr.push(js.map((b, i) => { m.multiplyMatrices(b.matrixWorld, rest[i]); const e = m.elements; return [e[0], e[4], e[8], e[12], e[1], e[5], e[9], e[13], e[2], e[6], e[10], e[14]].map((x) => +x.toFixed(6)); }));
  }
  out.push({ names: js.map((b) => b.name), frames: fr });
}
fs.writeFileSync(process.argv[3], JSON.stringify(out)); console.log('ok', out.length, Object.keys(POSES).join(' '));
