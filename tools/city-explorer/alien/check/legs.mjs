// legs.mjs OLD.bin NEW.bin VARIANT_CE MAP.bin PREFIX: fly every short leg near a group's models, in both directions,
// against the old and the new scene, with the viewer's own flightSpace().
import {readFileSync} from 'node:fs';import {pathToFileURL} from 'node:url';
import {scene,world} from './decode.mjs';
const [,,oldBin,newBin,ce,mapFile,prefix]=process.argv,at=f=>import(pathToFileURL(`${ce}/alien/${f}.mjs`));
const [{models},{painter,readMap},{terrain},{organisms}]=await Promise.all(['models','paint','terrain','organisms'].map(at));
const map=readMap(readFileSync(mapFile)),art=painter(map),piece=models(art),of=new Map(),named=n=>{const s=piece(n);of.set(s,n);return s};
const {flightSpace}=Function(readFileSync(new URL('../../physics.js',import.meta.url),'utf8')+'\nreturn {flightSpace}')();
const placed=[...terrain(map,art,named),...organisms(map,named)].filter(p=>of.get(p.shape)?.startsWith(prefix));
const space=file=>{const s=scene(file),cache=new Map();
 for(const i of s.items){const m=s.mesh[i.mesh];let lo=1e9,hi=-1e9;for(let q=2;q<m.length;q+=7){lo=Math.min(lo,m[q]);hi=Math.max(hi,m[q])}i.low=i.z+lo/128;i.high=i.z+hi/128}
 return flightSpace(s.items,i=>{if(!cache.has(i))cache.set(i,world(s,i));return cache.get(i)},[],[])};
const A=space(oldBin),B=space(newBin),hull={bike:5,valk:17,scout:21};
// Legs between tile centers, as the viewer's pilots fly them, and half-tile legs, as a person steers.
const cells=new Set();for(const p of placed)for(let k=-2;k<=2;k++)for(let j=-2;j<=2;j++)for(let i=-2;i<=2;i++)cells.add([Math.floor(p.x/32)+i,Math.floor(p.y/32)+j,Math.floor(p.z/16)+1+k].join());
const total={};const samples={blocked:[],opened:[]};
for(const [name,r] of Object.entries(hull)){
 const t=total[name]={legs:0,blockedBefore:0,newlyBlocked:0,newlyPass:0,oneWayOld:0,oneWayNew:0};
 for(const c of cells){const [x,y,l]=c.split(',').map(Number);if(l<1)continue;
  for(const half of [0,1]){const from={x:32*x+16+16*half,y:32*y+16+16*half,z:16*l-8};
   for(let k=-1;k<=1;k++)for(let j=-1;j<=1;j++)for(let i=-1;i<=1;i++){
    if([i,j,k].find(v=>v)!==1)continue; // each pair once; both directions below
    const to={x:from.x+32*i,y:from.y+32*j,z:from.z+16*k};
    const a=[A(from,to,r),A(to,from,r)],b=[B(from,to,r),B(to,from,r)];
    if(a[0]!==a[1])t.oneWayOld++;if(b[0]!==b[1])t.oneWayNew++;
    for(const d of [0,1]){t.legs++;if(!a[d])t.blockedBefore++;
     if(a[d]&&!b[d]){t.newlyBlocked++;if(samples.blocked.length<12)samples.blocked.push([name,from,to,d])}
     if(!a[d]&&b[d]){t.newlyPass++;if(samples.opened.length<12)samples.opened.push([name,from,to,d])}}}}}}
console.log(JSON.stringify(total,null,1));console.log(JSON.stringify(samples));
