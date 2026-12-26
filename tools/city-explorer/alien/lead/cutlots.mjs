// cutlots.mjs REPO MAP: which cut paint the organism tiles of each building's lot get
import {readFileSync} from 'node:fs';
const [repo,map]=process.argv.slice(2);
const {cutOf,partOf}=await import(`${repo}/tools/city-explorer/alien/terrain.mjs`);
const {readMap}=await import(`${repo}/tools/city-explorer/alien/paint.mjs`);
const {layout}=readMap(readFileSync(map)),lots=JSON.parse(readFileSync(`${repo}/tools/city-explorer/alien/sites.json`));
const seen=new Map();
for(const {name,lot:[x0,x1,y0,y1]} of lots){
  const n={};
  for(let z=0;z<10;z++)for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){const id=layout[z*10000+y*100+x];if(partOf(id)!=='organism')continue;
    (n[cutOf(id)]??=new Set()).add(id);seen.set(id,(seen.get(id)??new Set()).add(name))}
  console.log(name,Object.entries(n).map(([k,s])=>`${k}: ${s.size} tiles (${Math.min(...s)}-${Math.max(...s)})${s.size<4?' '+[...s]:''}`).join(', '));
}
let out=0;for(let p=0;p<100000;p++)if(partOf(layout[p])==='organism'&&!seen.has(layout[p]))out++;console.log('cells of tiles in no lot',out,'| 107 in',[...seen.get(107)]);
