// joins.mjs CITY.bin VARIANT_CE MAP.bin tube/: do neighbouring tubes share the corners of their open ends? Also folded or empty faces.
import {readFileSync} from 'node:fs';import {pathToFileURL} from 'node:url';import {scene,world} from './decode.mjs';
const [,,bin,ce,mapFile,prefix]=process.argv,at=f=>import(pathToFileURL(`${ce}/alien/${f}.mjs`));
const [{models},{painter,readMap},{terrain},{organisms}]=await Promise.all(['models','paint','terrain','organisms'].map(at));
const map=readMap(readFileSync(mapFile)),art=painter(map),piece=models(art),of=new Map(),named=n=>{const s=piece(n);of.set(s,n);return s};
const key=p=>[p.x,p.y,p.z,p.k].map(Math.fround).join(),name=new Map();
for(const p of [...terrain(map,art,named),...organisms(map,named)]){const n=of.get(p.shape);if(n?.startsWith(prefix))name.set(key(p),n)}
const s=scene(bin),items=s.items.filter(i=>name.has(key(i))),open=new Map();let empty=0,twin=0,inner=0;const perModel={};
for(const i of items){const v=world(s,i),n=name.get(key(i)),edges=new Map(),faces=new Set(),P=o=>[v[o],v[o+1],v[o+2]].map(a=>Math.round(a*128)).join();
 for(let t=0;t<v.length;t+=24){const c=[P(t),P(t+8),P(t+16)];if(new Set(c).size<3){empty++;continue}
  const f=[...c].sort().join('|');if(faces.has(f))twin++;faces.add(f);
  for(const [a,b] of [[0,1],[1,2],[2,0]]){const e=[c[a],c[b]].sort().join('|');edges.set(e,(edges.get(e)??0)+1)}}
 const rim=[...edges].filter(([,k])=>k===1).map(([e])=>e),more=[...edges].filter(([,k])=>k>2).length;
 perModel[n]=`${rim.length} rim edges, ${more} shared by 3+`;for(const e of rim){if(!open.has(e))open.set(e,[]);open.get(e).push([n,i.x,i.y])}}
const lone=[...open].filter(([,l])=>l.length===1);
console.log(perModel,{emptyTriangles:empty,doubledTriangles:twin});
console.log(`open rim edges ${open.size}, met by a neighbour ${open.size-lone.length}, unmet ${lone.length}`);
const where={};for(const [,[[n,x,y]]] of lone)where[`${n}@${x},${y}`]=(where[`${n}@${x},${y}`]??0)+1;console.log(where);
