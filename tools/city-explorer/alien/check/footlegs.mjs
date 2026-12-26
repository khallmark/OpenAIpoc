// footlegs.mjs OLD.bin NEW.bin [HULL=5] [STEP=2]: the legs near the gates' rear tubes that NEW closes. Is either end in air that a craft can reach
// from outside in OLD? Two tests: rays upward against the closed head alone (odd = inside), and a flood outward from each end past the gate only.
import {readFileSync} from 'node:fs';import {scene,world} from './decode.mjs';
const [,,oldBin,newBin,hull,step]=process.argv,r=+(hull??5),S=+(step??2),G=[[2402,766],[2338,830],[2434,862]];
const {flightSpace}=Function(readFileSync(new URL('../../physics.js',import.meta.url),'utf8')+'\nreturn {flightSpace}')();
const heads=[];const mk=(f,keep)=>{const s=scene(f),c=new Map(),it=G.map(([x,y])=>s.items.find(i=>i.x===x&&i.y===y&&i.z===16));
 for(const i of it){const m=s.mesh[i.mesh];let lo=1e9,hi=-1e9;for(let q=2;q<m.length;q+=7){lo=Math.min(lo,m[q]);hi=Math.max(hi,m[q])}i.low=i.z+lo/128;i.high=i.z+hi/128;const v=world(s,i);c.set(i,v);if(!keep)continue;
  const T=[];for(let k=0;k<v.length;k+=24){const t=[0,8,16].map(q=>[v[k+q],v[k+q+1],v[k+q+2]]);if(new Set(t.map(String)).size===3)T.push(t)}
  const K=q=>q.map(z=>Math.round(z*128)).join(),p=new Map(),find=k=>{while(p.get(k)!==k)k=p.get(k);return k};for(const t of T){const k=t.map(K);k.forEach(x=>p.has(x)||p.set(x,x));p.set(find(k[0]),find(k[1]));p.set(find(k[1]),find(k[2]))}
  const g=new Map();for(const t of T){const k=find(K(t[0]));(g.get(k)??g.set(k,[]).get(k)).push(t)}heads.push([...g.values()].sort((a,b)=>b.length-a.length)[0])}
 return flightSpace(it,i=>c.get(i),[],[])};
const A=mk(oldBin,true),N=mk(newBin,false);
const inside=(p,g)=>{let n=0;for(const [a,b,c] of heads[g]){const x=p.x+1.3e-4,y=p.y+2.1e-4,D=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]);if(Math.abs(D)<1e-9)continue;const f=((x-a[0])*(c[1]-a[1])-(y-a[1])*(c[0]-a[0]))/D,h=((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]))/D;if(f>=0&&h>=0&&f+h<=1&&a[2]+(b[2]-a[2])*f+(c[2]-a[2])*h>p.z)n++}return n%2===1};
const flood=(p,g)=>{const seen=new Set(['0,0,0']),q=[[0,0,0]],at=([i,j,k])=>({x:p.x+i*S,y:p.y+j*S,z:p.z+k*S});for(let n=0;n<q.length;n++){const a=at(q[n]);if(Math.hypot(a.x-G[g][0],a.y-G[g][1])>45||a.z>175)return `ESCAPES after ${seen.size}`;if(seen.size>200000)return 'UNSETTLED';
 for(let i=-1;i<2;i++)for(let j=-1;j<2;j++)for(let k=-1;k<2;k++){const u=[q[n][0]+i,q[n][1]+j,q[n][2]+k],b=at(u);if(b.z<21||seen.has(u.join()))continue;if(A(a,b,r)){seen.add(u.join());q.push(u)}}}return `sealed (${seen.size} places)`};
if(S)console.log('control: open air beside the first gate',inside({x:2402,y:711,z:110},0),flood({x:2402,y:726,z:120},0));
let seed=77+r;const R=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296},w=(v,a)=>v+(2*R()-1)*a;let count=0,outside=0;
for(let n=0;n<40000;n++){const g=n%3,[gx,gy]=G[g],a={x:w(gx-3.5,30+r),y:w(gy-11.5,30+r),z:w(108,30)},b={x:w(a.x,32),y:w(a.y,32),z:w(a.z,16)};
 // Only the tube's lowest ring moved, so a changed answer needs a leg that passes near one of the three.
 if(!G.some(([x,y])=>[[a.x,b.x,x-8,x+1],[a.y,b.y,y-16,y-7],[a.z,b.z,104,116]].every(([p,q,l,h])=>Math.max(p,q)>l-r-1&&Math.min(p,q)<h+r+1)))continue;
 for(const [p,q,d] of [[a,b,'there'],[b,a,'back']]){if(!A(p,q,r)||N(p,q,r))continue;count++;const which=G.map((_,i)=>i).sort((i,j)=>Math.hypot(p.x-G[i][0],p.y-G[i][1])-Math.hypot(p.x-G[j][0],p.y-G[j][1]))[0],e=[p,q].map(v=>inside(v,which));if(e.includes(false))outside++;
  console.log(count,d,'gate',which,[p,q].map(v=>[v.x,v.y,v.z].map(z=>z.toFixed(1)).join('/')).join(' > '),'inside head',e.join(),d==='there'&&S?'| '+flood(p,which)+' | '+flood(q,which):'')}}
console.log('newly blocked',count,'with an end outside the head',outside);
