// OBJ BodyParts3D (liste noms_fr.json) -> GLB simplifié + compressé meshopt
// Usage : node build_bp3d.mjs DOSSIER_OBJ NOMS.json SORTIE.glb RATIO
import fs from 'fs';
import { Document, NodeIO } from '@gltf-transform/core';
import { EXTMeshoptCompression, KHRMeshQuantization } from '@gltf-transform/extensions';
import { weld, simplify, quantize, meshopt, dedup, prune } from '@gltf-transform/functions';
import { MeshoptSimplifier, MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';
const [src, nomsF, out, ratioArg] = process.argv.slice(2);
const ratio = parseFloat(ratioArg || '1');
const NOMS = JSON.parse(fs.readFileSync(nomsF, 'utf8'));
function readOBJ(t){ const v=[], idx=[];
  for(const l of t.split('\n')){ if(l.startsWith('v ')){const p=l.split(/\s+/); v.push(+p[1],+p[2],+p[3]);}
    else if(l.startsWith('f ')){const p=l.trim().split(/\s+/).slice(1).map(s=>parseInt(s)-1); for(let i=1;i+1<p.length;i++) idx.push(p[0],p[i],p[i+1]);}}
  return {pos:new Float32Array(v), idx:new Uint32Array(idx)}; }
await MeshoptSimplifier.ready; await MeshoptEncoder.ready;
const doc=new Document(); const buffer=doc.createBuffer(); const scene=doc.createScene('squelette');
let tri0=0;
for(const id of Object.keys(NOMS).sort()){
  const {pos,idx}=readOBJ(fs.readFileSync(`${src}/${id}.obj`,'utf8')); tri0+=idx.length/3;
  const prim=doc.createPrimitive().setAttribute('POSITION',doc.createAccessor().setType('VEC3').setArray(pos).setBuffer(buffer))
    .setIndices(doc.createAccessor().setType('SCALAR').setArray(idx).setBuffer(buffer));
  scene.addChild(doc.createNode(id).setMesh(doc.createMesh(id).addPrimitive(prim)).setExtras({region:NOMS[id].region}));
}
const steps=[weld({tolerance:0.0001})];
if(ratio<1) steps.push(simplify({simplifier:MeshoptSimplifier, ratio, error:0.002}));
steps.push(dedup(), prune(), quantize({quantizePosition:14}), meshopt({encoder:MeshoptEncoder, level:'high'}));
await doc.transform(...steps);
let tri1=0; for(const m of doc.getRoot().listMeshes()) for(const p of m.listPrimitives()) tri1+=p.getIndices().getCount()/3;
const io=new NodeIO().registerExtensions([EXTMeshoptCompression,KHRMeshQuantization]).registerDependencies({'meshopt.decoder':MeshoptDecoder,'meshopt.encoder':MeshoptEncoder});
await io.write(out, doc);
console.log(JSON.stringify({os:Object.keys(NOMS).length, triangles_avant:tri0, triangles_apres:tri1, ko:Math.round(fs.statSync(out).size/1024)}));
