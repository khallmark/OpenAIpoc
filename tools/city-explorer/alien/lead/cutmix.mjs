// cutmix.mjs REPO MAP: organism tiles whose cut paint differs from that of the organism tiles touching them
import {readFileSync} from 'node:fs';
const [repo,map]=process.argv.slice(2);
const {cutOf,partOf}=await import(`${repo}/tools/city-explorer/alien/terrain.mjs`);
const {readMap}=await import(`${repo}/tools/city-explorer/alien/paint.mjs`);
const {layout}=readMap(readFileSync(map)),at=(x,y,z)=>x<0||y<0||z<0||x>99||y>99||z>9?0:layout[z*10000+y*100+x];
const mix=new Map(),kinds=new Map();
for(let z=0;z<10;z++)for(let y=0;y<100;y++)for(let x=0;x<100;x++){
  const id=at(x,y,z);if(partOf(id)!=='organism')continue;
  const c=cutOf(id);(kinds.get(c)??kinds.set(c,new Set()).get(c)).add(id);
  for(const [a,b,d] of [[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]]){
    const o=at(x+a,y+b,z+d);if(partOf(o)!=='organism'||cutOf(o)===c)continue;
    const k=`${id} ${c}`;const e=mix.get(k)??{cells:new Set(),beside:new Set()};e.cells.add([x,y,z].join());e.beside.add(o);mix.set(k,e);
  }}
for(const [k,s] of kinds)console.log(k,[...s].sort((a,b)=>a-b).join(' '));
for(const [k,e] of mix)console.log(k,'| cells',[...e.cells].slice(0,6).join(' ; '),'| beside',[...e.beside].join(' '));
