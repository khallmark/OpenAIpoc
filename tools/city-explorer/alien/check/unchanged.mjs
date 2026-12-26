// unchanged.mjs OLD.bin NEW.bin VARIANT_CE MAP.bin GROUP.glb: limits, and that every other model has the same shape and paint.
import {readFileSync,statSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';
import {scene} from './decode.mjs';
const [,,oldBin,newBin,ce,,glb]=process.argv,A=scene(oldBin),B=scene(newBin);
const {parse}=await import(pathToFileURL(ce+'/models/validate.mjs'));
const {json,bin}=parse(readFileSync(glb));
console.log(`rows ${A.rows-1} -> ${B.rows-1} (header ${A.rows} -> ${B.rows}, +${B.rows-A.rows}); bin ${A.bytes} -> ${B.bytes} (+${B.bytes-A.bytes}); glb ${statSync(glb).size}`);
for(const i of json.images??[]){const v=json.bufferViews[i.bufferView],p=bin.subarray(v.byteOffset??0);console.log(`image ${p.readUInt32BE(16)}x${p.readUInt32BE(20)} depth ${p[24]} type ${p[25]} ${i.mimeType}`)}
console.log('materials',json.materials.map(m=>m.name).join(),'| normalTexture',json.materials.some(m=>m.normalTexture));
for(const n of json.nodes){const t=json.meshes[n.mesh].primitives.reduce((s,p)=>s+json.accessors[p.indices].count/3,0);console.log(`  ${n.name}: ${t} tris at ${n.translation??[0,0,0]}${n.rotation||n.scale||n.matrix?' UNAPPLIED TRANSFORM':''}`)}
// Look of a mesh: geometry, material and the texels under each quad.
const look=(s,m)=>{const h=createHash('md5'),v=s.mesh[m];
 for(let q=0;q<v.length;q+=28){const c=[0,1,2,3].map(i=>v.subarray(q+7*i,q+7*i+7));for(const a of c)h.update(Int16Array.of(a[0],a[1],a[2],a[3],a[6]));
  const u=c.map(a=>a[4]),t=c.map(a=>a[5]),l=Math.min(...u),r=Math.max(...u),b=Math.min(...t),e=Math.max(...t);h.update(Int16Array.of(...u.map(x=>x-l),...t.map(x=>x-b)));
  for(let y=b;y<Math.max(e,b+1);y++)h.update(s.paint.subarray(4096*y+l,4096*y+Math.max(r,l+1)))}
 return h.digest('hex')};
const looks=s=>{const c=s.mesh.map((_,i)=>look(s,i));return s.items.map(i=>[i.x,i.y,i.z,i.k,c[i.mesh]].join())};
const a=looks(A),b=looks(B),sa=new Map(),sb=new Map();
for(const x of a)sa.set(x,(sa.get(x)??0)+1);for(const x of b)sb.set(x,(sb.get(x)??0)+1);
const gone=[...sa].filter(([k,n])=>(sb.get(k)??0)<n).map(([k])=>k),came=[...sb].filter(([k,n])=>(sa.get(k)??0)<n).map(([k])=>k);
console.log(`placements ${a.length} -> ${b.length}; changed ${gone.length} -> ${came.length}`);
const spots=l=>new Set(l.map(k=>k.split(',').slice(0,4).join()));const ga=spots(gone),gb=spots(came);
console.log('same spots',ga.size===gb.size&&[...ga].every(k=>gb.has(k)));
// Which model stands at each changed spot, from the baker itself.
const names=new Map();
{const {models}=await import(pathToFileURL(ce+'/alien/models.mjs')),{painter,readMap}=await import(pathToFileURL(ce+'/alien/paint.mjs')),{terrain}=await import(pathToFileURL(ce+'/alien/terrain.mjs')),{organisms}=await import(pathToFileURL(ce+'/alien/organisms.mjs'));
 const map=readMap(readFileSync(process.argv[5])),art=painter(map),piece=models(art),of=new Map(),named=n=>{const s=piece(n);of.set(s,n);return s};
 for(const p of [...terrain(map,art,named),...organisms(map,named)]){const k=[p.x,p.y,p.z,p.k].map(Math.fround).join();names.set(k,[...(names.get(k)??[]),of.get(p.shape)??'ROCK'])}}
const count={};for(const k of gb){const n=(names.get(k)??['?']).join('+');count[n]=(count[n]??0)+1}
console.log('changed placements by model',JSON.stringify(count));
