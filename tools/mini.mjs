// node tools/mini.mjs IN OUT ERROR [LOCK] — many separate pieces, each with as few triangles as the error (metres) allows. Used by tools/art/mini.py
// IN: u32 number of pieces, then per piece u32 vertices, u32 triangles, f32 own error (0 = ERROR); then per piece f32 xyz…, f32 uv…, u32 indices…  OUT: per piece u32 triangles; then u32 indices…
import fs from 'node:fs';
import { MeshoptSimplifier as M } from 'meshoptimizer/simplifier';
await M.ready;
const [, , a, b, err] = process.argv, raw = fs.readFileSync(a), buf = raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.length), n = new Uint32Array(buf, 0, 1)[0], head = new DataView(buf, 4, n * 12); let o = 4 + n * 12;
const count = new Uint32Array(n), out = [];
for (let i = 0; i < n; i++) {
  const nv = head.getUint32(i * 12, true), nt = head.getUint32(i * 12 + 4, true), e = head.getFloat32(i * 12 + 8, true) || +err;
  const P = new Float32Array(buf, o, nv * 3); o += nv * 12; const U = new Float32Array(buf, o, nv * 2); o += nv * 8; const I = new Uint32Array(buf, o, nt * 3); o += nt * 12;
  const [r] = M.simplifyWithAttributes(I, P, 3, U, 2, [0.02, 0.02], null, 0, e, ['ErrorAbsolute', 'Prune']);
  count[i] = r.length / 3; out.push(Buffer.from(r.buffer, r.byteOffset, r.byteLength));
}
fs.writeFileSync(b, Buffer.concat([Buffer.from(count.buffer), ...out]));
