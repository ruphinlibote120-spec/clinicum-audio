// Simplifie les objets Z-Anatomy retenus et produit SQ.json + NOMS.json pour pack_c3d.mjs
// Usage : node za_simpl.mjs RAW.json NOMS_ZA.json PREFIXE SQ_OUT NOMS_OUT [MAXTRI]
import fs from 'fs'; import { MeshoptSimplifier } from 'meshoptimizer';
const [raw, nomsF, pre, sqOut, nomsOut, maxArg] = process.argv.slice(2);
const MAX = +(maxArg || 6000); const CAPS = JSON.parse(process.env.CAPS_FILE ? fs.readFileSync(process.env.CAPS_FILE) : (process.env.CAPS || '{}'));
await MeshoptSimplifier.ready;
const R = JSON.parse(fs.readFileSync(raw)); const N = JSON.parse(fs.readFileSync(nomsF));
const sq = {}, noms = {}; let t0 = 0, t1 = 0; let i = 0; let nlib = 0;
const manq = Object.keys(N).filter(k => !R[k]); if (manq.length) throw new Error('absent : ' + manq);
for (const k of Object.keys(N)) {
  const o = R[k];
  // souder les sommets de même position (coutures d'export) pour permettre la simplification
  const key = new Map(), remap = [], vw = [];
  for (let j = 0; j < o.v.length / 3; j++) { const kk = o.v[j*3].toFixed(3)+','+o.v[j*3+1].toFixed(3)+','+o.v[j*3+2].toFixed(3);
    let id = key.get(kk); if (id === undefined) { id = vw.length/3; key.set(kk, id); vw.push(o.v[j*3], o.v[j*3+1], o.v[j*3+2]); } remap.push(id); }
  const v = new Float32Array(vw); let f = new Uint32Array(o.f.map(g => remap[g]));
  const tri = f.length / 3; t0 += tri;
  const M = CAPS[k] || MAX;
  if (tri > M) {
    const [r] = MeshoptSimplifier.simplify(f, v, 3, M * 3, 0.02, ['LockBorder']);
    f = r;
    // bords conservés autant que possible (sinon bords en dents de scie sur les muscles plats) : on accepte jusqu'à 3× le plafond
    if (f.length/3 > M*1.5) { const [r1] = MeshoptSimplifier.simplify(new Uint32Array(o.f.map(g => remap[g])), v, 3, M*3, 0.05, ['LockBorder']); f = r1; }
    if (f.length/3 > M*3) { const [r2] = MeshoptSimplifier.simplify(new Uint32Array(o.f.map(g => remap[g])), v, 3, M*3, 0.05, []); f = r2; nlib++; }
  }
  // retirer les sommets inutilisés
  const used = new Int32Array(v.length / 3).fill(-1); const nv = []; const nf = [];
  for (const g of f) { if (used[g] < 0) { used[g] = nv.length / 3; nv.push(v[g*3], v[g*3+1], v[g*3+2]); } nf.push(used[g]); }
  const id = pre + String(++i).padStart(3, '0');
  sq[id] = { r: N[k][1], v: nv, f: nf }; noms[id] = { nom: N[k][0], ancien: '', region: N[k][1], za: k };
  t1 += nf.length / 3;
}
fs.writeFileSync(sqOut, JSON.stringify(sq)); fs.writeFileSync(nomsOut, JSON.stringify(noms, null, 1));
console.log('bords libérés', nlib, 'pièces', Object.keys(sq).length, 'triangles', t0, '→', t1);
