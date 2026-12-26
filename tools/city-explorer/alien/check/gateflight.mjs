// gateflight.mjs HULL STEP Z0SHIFT: flood-fill round the three gates in the shipped and the new scene, including every placed model. Reports
// places a craft can still occupy but no longer reach, and the middles of the three dimension portals.
import {readFileSync} from 'node:fs';import {scene,world} from './decode.mjs';
const r=+process.argv[2],S=+process.argv[3]||8,B=[2240,2528,672,960,192];
const {flightSpace}=Function(readFileSync(new URL('../../physics.js',import.meta.url),'utf8')+'\nreturn {flightSpace}')();
const mk=f=>{const s=scene(f),c=new Map(),items=s.items.filter(i=>i.x+i.radius>B[0]-60&&i.x-i.radius<B[1]+60&&i.y+i.radius>B[2]-60&&i.y-i.radius<B[3]+60);for(const i of items){const m=s.mesh[i.mesh];let lo=1e9,hi=-1e9;for(let q=2;q<m.length;q+=7){lo=Math.min(lo,m[q]);hi=Math.max(hi,m[q])}i.low=i.z+lo/128;i.high=i.z+hi/128}
 if(!items.length||items.some(i=>!(i.radius>0)))throw Error('no radius');return [items.length,flightSpace(items,i=>{if(!c.has(i))c.set(i,world(s,i));return c.get(i)},[],[])]};
const P=[[2320,816],[2384,752],[2416,848],[2416,832]],z0=8;
const res=['/tmp/gbase','/tmp/v/gate-new'].map(d=>{const [n,F]=mk(d+'/city-alien.bin'),I=(B[1]-B[0])/S,J=(B[3]-B[2])/S,K=Math.floor((B[4]-16)/S),pt=(i,j,k)=>({x:B[0]+i*S,y:B[2]+j*S,z:z0+k*S}),id=(i,j,k)=>(k*1000+j)*1000+i,seen=new Set(),fit=new Set(),q=[[0,0,K]];seen.add(id(0,0,K));if(!F(pt(0,0,K),pt(0,0,K),r))throw Error('start blocked');
 for(let k=0;k<=K;k++)for(let j=0;j<=J;j++)for(let i=0;i<=I;i++)if(F(pt(i,j,k),pt(i,j,k),r))fit.add(id(i,j,k));
 for(let m=0;m<q.length;m++){const [i,j,k]=q[m];for(const [a,b,c] of [[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]]){const u=i+a,v=j+b,w=k+c;if(u<0||v<0||w<0||u>I||v>J||w>K||seen.has(id(u,v,w)))continue;if(F(pt(i,j,k),pt(u,v,w),r)&&F(pt(u,v,w),pt(i,j,k),r)){seen.add(id(u,v,w));q.push([u,v,w])}}}
 const portals=P.map(([x,y])=>[128,136,144].map(z=>{const p={x,y,z},ok=F(p,p,r);let near=false;for(let k=0;k<=K&&!near;k++)for(let j=0;j<=J&&!near;j++)for(let i=0;i<=I&&!near;i++){const t=pt(i,j,k);if(Math.hypot(t.x-x,t.y-y,t.z-z)>20||!seen.has(id(i,j,k)))continue;if(F(t,p,r)&&F(p,t,r))near=true}
  let wide=0;for(let h=1;h<=60;h+=.5)if(F(p,p,h))wide=h;else break;return `z${z} ${ok?'fits':'BLOCKED'} ${near?'reached':'NOT REACHED'} widest ${wide}`}).join(', '));return {n,seen,fit,portals,pt}});
const [o,n]=res;const cut=[...n.fit].filter(k=>o.seen.has(k)&&!n.seen.has(k)),sealedOld=[...o.fit].filter(k=>!o.seen.has(k)),sealedNew=[...n.fit].filter(k=>!n.seen.has(k));
console.log('hull',r,'step',S,'models',o.n,n.n,'| reached old',o.seen.size,'new',n.seen.size,'| filled',[...o.seen].filter(k=>!n.fit.has(k)).length,'| still fits but CUT OFF',cut.length,'| unreached though it fits: old',sealedOld.length,'new',sealedNew.length);
for(const k of cut.slice(0,10)){const p=n.pt(k%1000,Math.floor(k/1000)%1000,Math.floor(k/1e6));console.log('  cut',p.x,p.y,p.z)}
o.portals.forEach((t,i)=>console.log(' portal',P[i].join(),'old:',t,'\n                 new:',n.portals[i]));
