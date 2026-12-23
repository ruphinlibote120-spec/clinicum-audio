// Usage : node pack_c3d.mjs SQ.json NOMS.json SORTIE.c3d
// Paquet Clinicum 3D : u32 longueur de l'en-tête JSON, en-tête (UTF-8, complété à 4 octets), puis données meshopt.
import fs from 'fs';
import { MeshoptEncoder } from 'meshoptimizer';
const [,, SQ, NOMS, OUT] = process.argv;
await MeshoptEncoder.ready;
const sq = JSON.parse(fs.readFileSync(SQ, 'utf8'));
const noms = JSON.parse(fs.readFileSync(NOMS, 'utf8'));
const ids = Object.keys(sq).filter(k => noms[k]);
if (ids.length !== Object.keys(sq).length) throw new Error('pièce sans nom');
let mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9];
for (const k of ids) { const v = sq[k].v; for (let i = 0; i < v.length; i++) { const a = i % 3; if (v[i] < mn[a]) mn[a] = v[i]; if (v[i] > mx[a]) mx[a] = v[i]; } }
const s = Math.max(mx[0] - mn[0], mx[1] - mn[1], mx[2] - mn[2]) / 65535;
const ordre = (process.env.ORDRE || 'Tête,Colonne vertébrale,Thorax,Membre supérieur,Main,Membre inférieur,Pied').split(',');
if (ids.some(k => ordre.indexOf(noms[k].region) < 0)) throw new Error('région inconnue');
ids.sort((a, b) => ordre.indexOf(noms[a].region) - ordre.indexOf(noms[b].region) || noms[a].nom.localeCompare(noms[b].nom, 'fr'));
const bufs = []; let off = 0; const P = [];
// couleur par pièce (facultatif) : COLS = fichier JSON id -> [r,g,b] (0–1), écrite en hexadécimal dans l'en-tête (champ c)
const COLS = process.env.COLS ? JSON.parse(fs.readFileSync(process.env.COLS, 'utf8')) : null;
const hex = c => c.map(x => Math.max(0, Math.min(255, Math.round(x * 255))).toString(16).padStart(2, '0')).join('');
for (const k of ids) {
  const v = sq[k].v, f = sq[k].f, vc = v.length / 3, tc = f.length;
  let idx = new Uint32Array(f);
  const [remap, uniq] = MeshoptEncoder.reorderMesh(idx, true, true);
  const nv = new Uint16Array(uniq * 4);
  for (let i = 0; i < vc; i++) { const r = remap[i]; if (r === 0xffffffff) continue; for (let a = 0; a < 3; a++) nv[r * 4 + a] = Math.round((v[i * 3 + a] - mn[a]) / s); }
  const isz = uniq > 65535 ? 4 : 2;
  const ib = isz === 4 ? new Uint32Array(idx) : new Uint16Array(idx);
  const ev = MeshoptEncoder.encodeVertexBuffer(new Uint8Array(nv.buffer), uniq, 8);
  const ei = MeshoptEncoder.encodeIndexBuffer(new Uint8Array(ib.buffer), tc, isz);
  const pad = b => { const r = (4 - b.length % 4) % 4; return r ? Buffer.concat([Buffer.from(b), Buffer.alloc(r)]) : Buffer.from(b); };
  const bv = pad(ev), bi = pad(ei);
  P.push({ id: k, n: noms[k].nom, a: noms[k].ancien || '', r: noms[k].region, vc: uniq, ic: tc, is: isz, vo: off, vl: ev.length, io: off + bv.length, il: ei.length });
  if (COLS) { if (!COLS[k]) throw new Error('couleur absente : ' + k); P[P.length - 1].c = hex(COLS[k]); }
  bufs.push(bv, bi); off += bv.length + bi.length;
}
const head = { v: 1, t: process.env.TITRE || 'Squelette humain', q: { m: mn, s }, src: process.env.SRC || 'BodyParts3D, DBCLS (Japon), CC BY 4.0', p: P };
let hj = Buffer.from(JSON.stringify(head), 'utf8'); const r = (4 - hj.length % 4) % 4; if (r) hj = Buffer.concat([hj, Buffer.from(' '.repeat(r))]);
const len = Buffer.alloc(4); len.writeUInt32LE(hj.length);
const out = Buffer.concat([len, hj, ...bufs]);
fs.writeFileSync(OUT, out);
console.log('pièces', P.length, 'octets', out.length, 'en-tête', hj.length, 'triangles', P.reduce((a, p) => a + p.ic / 3, 0));
