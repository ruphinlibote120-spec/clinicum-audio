// Contrôle : décode un paquet .c3d comme l'application (meshopt_decoder.cjs) et compare au JSON source.
// Usage : node lire_c3d.cjs PAQUET.c3d [SQ.json]
const fs = require('fs');
const _m = require(process.env.MESHOPT || 'meshoptimizer/meshopt_decoder.cjs'); const MeshoptDecoder = _m.MeshoptDecoder || _m;
(async () => {
  await MeshoptDecoder.ready;
  const b = fs.readFileSync(process.argv[2]); const ab = b.buffer.slice(b.byteOffset, b.byteOffset + b.length);
  const hl = new DataView(ab).getUint32(0, true); const H = JSON.parse(Buffer.from(ab, 4, hl).toString('utf8'));
  const base = 4 + hl; let err = 0, maxd = 0;
  const sq = process.argv[3] ? JSON.parse(fs.readFileSync(process.argv[3], 'utf8')) : null;
  for (const p of H.p) {
    const pos = new Uint16Array(p.vc * 4);
    MeshoptDecoder.decodeVertexBuffer(new Uint8Array(pos.buffer), p.vc, 8, new Uint8Array(ab, base + p.vo, p.vl));
    const ix = p.is === 4 ? new Uint32Array(p.ic) : new Uint16Array(p.ic);
    MeshoptDecoder.decodeIndexBuffer(new Uint8Array(ix.buffer), p.ic, p.is, new Uint8Array(ab, base + p.io, p.il));
    for (const i of ix) if (i >= p.vc) err++;
    if (sq) { // compare la boîte englobante
      const v = sq[p.id].v; for (let a = 0; a < 3; a++) {
        let m1 = 1e9, m2 = 1e9; for (let i = a; i < v.length; i += 3) m1 = Math.min(m1, v[i]);
        for (let i = 0; i < p.vc; i++) m2 = Math.min(m2, pos[i * 4 + a] * H.q.s + H.q.m[a]);
        maxd = Math.max(maxd, Math.abs(m1 - m2)); }
    }
  }
  console.log('pièces', H.p.length, 'indices hors limite', err, 'écart max boîtes (mm)', maxd.toFixed(3));
  process.exit(err ? 1 : 0);
})();
