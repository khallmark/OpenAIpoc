// reach.mjs OLD.bin NEW.bin X,Y,Z HULL [STEP=8] [LEGS=6000] [SEED=5]: one building. Flood-fill the space a craft can reach from
// outside in the old scene, then count the legs in that space that the new model closes. legs.mjs also counts sealed space.
import {readFileSync} from 'node:fs';import {scene,world} from './decode.mjs';
const [,,oldBin,newBin,spot,hull,step,count,seed0]=process.argv,[X,Y,Z]=spot.split(',').map(Number),r=+hull,S=+(step??8),N=+(count??6000);
const {flightSpace}=Function(readFileSync(new URL('../../physics.js',import.meta.url),'utf8')+'\nreturn {flightSpace}')();
const mk=(f,own)=>{const s=scene(f),c=new Map();for(const i of s.items){const m=s.mesh[i.mesh];let lo=1e9,hi=-1e9;for(let q=2;q<m.length;q+=7){lo=Math.min(lo,m[q]);hi=Math.max(hi,m[q])}i.low=i.z+lo/128;i.high=i.z+hi/128}
 const me=i=>i.x===X&&i.y===Y&&i.z===Z;return flightSpace(s.items.filter(i=>me(i)===own),i=>{if(!c.has(i))c.set(i,world(s,i));return c.get(i)},[],[])};
const O=mk(oldBin,true),W=mk(newBin,true),rest=mk(oldBin,false),old=(a,b,q=r)=>O(a,b,q)&&rest(a,b,r);
const H=Math.ceil(135/S),T=Math.floor(120/S),z0=Math.min(8,r)+1,pt=(i,j,k)=>({x:X+i*S,y:Y+j*S,z:z0+k*S}),id=(i,j,k)=>[i,j,k].join(),seen=new Set(),q=[[H,H,T]];seen.add(id(H,H,T));
for(let n=0;n<q.length;n++){const [i,j,k]=q[n];for(const [a,b,c] of [[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]]){const u=i+a,v=j+b,w=k+c;if(Math.abs(u)>H||Math.abs(v)>H||w<0||w>T||seen.has(id(u,v,w)))continue;if(old(pt(i,j,k),pt(u,v,w))){seen.add(id(u,v,w));q.push([u,v,w])}}}
console.log('hull',r,'reached',seen.size,'of',(2*H+1)**2*(T+1));
const inside=p=>{const i=Math.round((p.x-X)/S),j=Math.round((p.y-Y)/S),k=Math.round((p.z-z0)/S);for(const a of [0,-1,1])for(const b of [0,-1,1])for(const c of [0,-1,1])if(seen.has(id(i+a,j+b,k+c))&&old(p,pt(i+a,j+b,k+c)))return true;return false};
let seed=+(seed0??5);const R=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};
let legs=0,was=0,open=0,closed=0,sealed=0,free=0,grid=0,gridOld=0,gridClosed=0,gridOpen=0;const by={},eg=[];
// how much smaller must the hull be before the new model lets it through
const need=(a,b)=>{for(const d of [.25,.5,1,1.5,2,3,4])if(d<r&&W(a,b,r-d))return d;return 99};
for(;legs<N;legs++){const w=(v,a)=>v+(2*R()-1)*a,a={x:w(X,115+r),y:w(Y,115+r),z:z0+R()*95},b={x:w(a.x,32),y:w(a.y,32),z:Math.max(z0,w(a.z,16))},o=old(a,b),n=W(a,b,r)&&rest(a,b,r);
 if(!o)was++;if(o&&inside(a))free++;if(o===n)continue;if(o){if(!inside(a)){sealed++;continue}closed++;const d=need(a,b);by[d]=(by[d]??0)+1;eg.push([d,...[a,b].flatMap(p=>[p.x-X,p.y-Y,p.z]).map(v=>+v.toFixed(1))])}else if(inside(a)||inside(b))open++;}
console.log({legs,blockedBefore:was,openAndReachableBefore:free,closedReachable:closed,closedSealed:sealed,newlyPassReachable:open,closedByHowMuch:by});
eg.sort((a,b)=>b[0]-a[0]);for(const e of eg.slice(0,14))console.log(e.join(' '));
// connectivity: is any reachable cell lost altogether in the new scene?
const s2=new Set([id(H,H,T)]),q2=[[H,H,T]],nw=(a,b)=>W(a,b,r)&&rest(a,b,r);for(let n=0;n<q2.length;n++){const [i,j,k]=q2[n];for(const [a,b,c] of [[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]]){const u=i+a,v=j+b,w=k+c;if(Math.abs(u)>H||Math.abs(v)>H||w<0||w>T||s2.has(id(u,v,w)))continue;if(nw(pt(i,j,k),pt(u,v,w))){s2.add(id(u,v,w));q2.push([u,v,w])}}}
const lost=[...seen].filter(k=>!s2.has(k)),gain=[...s2].filter(k=>!seen.has(k));console.log('cells lost',lost.length,'gained',gain.length);console.log('lost at',lost.slice(0,40).map(k=>{const p=pt(...k.split(',').map(Number));return [p.x-X,p.y-Y,p.z].join('/')}).join('  '));
