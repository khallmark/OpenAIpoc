// Size of the code-built ground, and which sheet pixels it paints with. Reads only.
import {readFileSync} from 'node:fs';import {gzipSync} from 'node:zlib';
const r=process.argv[2]+'/',{painter,readMap}=await import(r+'paint.mjs'),{models}=await import(r+'models.mjs'),{terrain}=await import(r+'terrain.mjs');
const map=readMap(readFileSync(process.argv[3])),art=painter(map),get=models(art),named=new Set(),piece=n=>{const s=get(n);named.add(s);return s};
const all=terrain(map,art,piece).filter(p=>!named.has(p.shape)),shapes=new Set(all.map(p=>p.shape));
let corners=0,frac=0;const kinds={},verts=new Set(),texels=new Set(),pos=[],uv=[];
for(const s of shapes){const v=s.vertices;for(let i=0;i<v.length;i+=48){
  kinds[v[i+7]]=(kinds[v[i+7]]??0)+1;
  const us=[0,8,16,40].map(j=>v[i+j+4]),ts=[0,8,16,40].map(j=>v[i+j+5]);
  for(let y=Math.floor(Math.min(...ts));y<Math.max(...ts);y++)for(let x=Math.floor(Math.min(...us));x<Math.max(...us);x++)texels.add(y*4096+x);
  for(const j of [0,8,16,40]){corners++;const p=[...v.slice(i+j,i+j+3)],t=[v[i+j+4],v[i+j+5]];if(t.some(a=>a%1))frac++;verts.add([...p,...t,v[i+j+7]].join());pos.push(...p);uv.push(...t)}}}
const raw=Buffer.concat([new Float32Array(pos),new Float32Array(uv)].map(a=>Buffer.from(a.buffer)));
console.log({placements:all.length,shapes:shapes.size,quads:corners/4,quadsByMaterial:kinds,corners,cornersWithFractionalUV:frac,distinctAcrossShapes:verts.size,paintTexels:texels.size,floatMB:raw.length/1e6,gzMB:gzipSync(raw).length/1e6});
