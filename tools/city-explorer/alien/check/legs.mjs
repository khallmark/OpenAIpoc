// [REACH=units round the origin, TALL=height above it, for buildings] [RANDOM=1 to skip the grid] [LEGS=random legs per hull] [SEED=n] legs.mjs OLD.bin NEW.bin VARIANT_CE MAP.bin PREFIX: fly every short leg near a group's models, in both directions,
// against the old and the new scene, with the viewer's own flightSpace().
import {readFileSync} from 'node:fs';import {pathToFileURL} from 'node:url';
import {scene,world} from './decode.mjs';
const [,,oldBin,newBin,ce,mapFile,prefix]=process.argv,at=f=>import(pathToFileURL(`${ce}/alien/${f}.mjs`));
const [{models},{painter,readMap},{terrain},{organisms}]=await Promise.all(['models','paint','terrain','organisms'].map(at));
const map=readMap(readFileSync(mapFile)),art=painter(map),piece=models(art),of=new Map(),named=n=>{const s=piece(n);of.set(s,n);return s};
const {flightSpace}=Function(readFileSync(new URL('../../physics.js',import.meta.url),'utf8')+'\nreturn {flightSpace}')();
const placed=[...terrain(map,art,named),...organisms(map,named)].filter(p=>of.get(p.shape)?.startsWith(prefix));
// The surroundings are the same in both scenes (unchanged.mjs proves it), so test them only where the group's own answer matters.
const spots=new Set(placed.map(p=>[p.x,p.y,p.z,p.k].map(Math.fround).join())),mine=i=>spots.has([i.x,i.y,i.z,i.k].join());
const space=(file,want)=>{const s=scene(file),cache=new Map();
 for(const i of s.items){const m=s.mesh[i.mesh];let lo=1e9,hi=-1e9;for(let q=2;q<m.length;q+=7){lo=Math.min(lo,m[q]);hi=Math.max(hi,m[q])}i.low=i.z+lo/128;i.high=i.z+hi/128}
 return flightSpace(s.items.filter(want),i=>{if(!cache.has(i))cache.set(i,world(s,i));return cache.get(i)},[],[])};
const oldOnes=space(oldBin,mine),newOnes=space(newBin,mine),rest=space(newBin,i=>!mine(i)),hull={bike:5,valk:17,scout:21};
// Legs between tile centers, as the viewer's pilots fly them, and half-tile legs, as a person steers.
const reach=+(process.env.REACH??40),tall=+(process.env.TALL??0),R=Math.ceil(reach/32),K=Math.max(2,Math.ceil(tall/16)+1);
const cells=new Set();for(const p of placed)for(let k=-2;k<=K;k++)for(let j=-R;j<=R;j++)for(let i=-R;i<=R;i++)cells.add([Math.floor(p.x/32)+i,Math.floor(p.y/32)+j,Math.floor(p.z/16)+1+k].join());
const total={};const samples={blocked:[],opened:[]};
for(const [name,r] of Object.entries(hull)){
 const t=total[name]={legs:0,blockedBefore:0,differ:0,newlyBlocked:0,newlyPass:0,oneWayOld:0,oneWayNew:0};
 if(!process.env.RANDOM)for(const c of cells){const [x,y,l]=c.split(',').map(Number);if(l<1)continue;
  for(const half of [0,1]){const from={x:32*x+16+16*half,y:32*y+16+16*half,z:16*l-8};
   for(let k=-1;k<=1;k++)for(let j=-1;j<=1;j++)for(let i=-1;i<=1;i++){
    if([i,j,k].find(v=>v)!==1)continue; // each pair once; both directions below
    const to={x:from.x+32*i,y:from.y+32*j,z:from.z+16*k};
    const a=[oldOnes(from,to,r),oldOnes(to,from,r)],b=[newOnes(from,to,r),newOnes(to,from,r)];
    if(a[0]!==a[1])t.oneWayOld++;if(b[0]!==b[1])t.oneWayNew++;
    for(const d of [0,1]){t.legs++;if(!a[d])t.blockedBefore++;if(a[d]===b[d])continue;t.differ++;if(!(d?rest(to,from,r):rest(from,to,r)))continue;
     if(a[d]&&!b[d]){t.newlyBlocked++;if(samples.blocked.length<12)samples.blocked.push([name,from,to,d])}
     if(!a[d]&&b[d]){t.newlyPass++;if(samples.opened.length<12)samples.opened.push([name,from,to,d])}}}}}}
// Then random legs anywhere round the models, because a person does not steer along a grid.
let seed=+(process.env.SEED??1);const random=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};
for(const [name,r] of Object.entries(hull)){
 const t=total[name+' random']={legs:0,blockedBefore:0,differ:0,newlyBlocked:0,newlyPass:0,oneWayOld:0,oneWayNew:0};
 for(let n=0;n<+(process.env.LEGS??150000);n++){const p=placed[Math.floor(random()*placed.length)],w=(v,a)=>v+(2*random()-1)*a;
  const from={x:w(p.x,reach+r),y:w(p.y,reach+r),z:tall?24+random()*(p.z+tall):Math.max(24,w(p.z+11,34))},to={x:w(from.x,32),y:w(from.y,32),z:Math.max(24,w(from.z,16))};
  const a=[oldOnes(from,to,r),oldOnes(to,from,r)],b=[newOnes(from,to,r),newOnes(to,from,r)];
  if(a[0]!==a[1])t.oneWayOld++;if(b[0]!==b[1])t.oneWayNew++;
  for(const d of [0,1]){t.legs++;if(!a[d])t.blockedBefore++;if(a[d]===b[d])continue;t.differ++;if(!(d?rest(to,from,r):rest(from,to,r)))continue;
   if(a[d]){t.newlyBlocked++;if(samples.blocked.length<12)samples.blocked.push([name,from,to,d])}else{t.newlyPass++;if(samples.opened.length<12)samples.opened.push([name,from,to,d])}}}}
for(const [k,t] of Object.entries(total))console.log(k,JSON.stringify(t));console.log(JSON.stringify(samples));
