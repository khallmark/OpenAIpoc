// rim.mjs HULL SEED LEGS OLD.bin NEW.bin: Control Chamber only. Legs outside the model (rim, limbs) that the new model closes, and by how much.
import {readFileSync} from 'node:fs';import {scene,world} from './decode.mjs';
const r=+process.argv[2],N=+process.argv[4],X=952,Y=1539,Z=16;
const {flightSpace}=Function(readFileSync(new URL('../../physics.js',import.meta.url),'utf8')+'\nreturn {flightSpace}')();
const mk=(f,own)=>{const s=scene(f),c=new Map();for(const i of s.items){const m=s.mesh[i.mesh];let lo=1e9,hi=-1e9;for(let q=2;q<m.length;q+=7){lo=Math.min(lo,m[q]);hi=Math.max(hi,m[q])}i.low=i.z+lo/128;i.high=i.z+hi/128}
 const me=i=>i.x===X&&i.y===Y&&i.z===Z;return flightSpace(s.items.filter(i=>me(i)===own),i=>{if(!c.has(i))c.set(i,world(s,i));return c.get(i)},[],[])};
const O=mk(process.argv[5],true),W=mk(process.argv[6],true),rest=mk(process.argv[5],false);
const s=scene(process.argv[5]),v=world(s,s.items.find(i=>i.x===X&&i.y===Y&&i.z===Z)),T=[];for(let i=0;i<v.length;i+=24)T.push([0,8,16].map(c=>[v[i+c],v[i+c+1],v[i+c+2]]));
const column=p=>{let up=0,down=0;for(const [a,b,c] of T){const det=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]);if(Math.abs(det)<1e-9)continue;const f=((p.x-a[0])*(c[1]-a[1])-(p.y-a[1])*(c[0]-a[0]))/det,g=((b[0]-a[0])*(p.y-a[1])-(b[1]-a[1])*(p.x-a[0]))/det;if(f<0||g<0||f+g>1)continue;a[2]+(b[2]-a[2])*f+(c[2]-a[2])*g>p.z?up++:down++}return [up,down]};
let seed=+process.argv[3];const R=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296},w=(v,a)=>v+(2*R()-1)*a;

// Same question for the reachable outside only: how many legs near the rim and limbs close, and by how much?
const widest=(F,a,b)=>{let lo=0,hi=r+3;for(let i=0;i<14;i++){const m=(lo+hi)/2;F(a,b,m)?lo=m:hi=m}return lo};
const show=(a,b)=>`${[a,b].map(p=>[p.x-X,p.y-Y,p.z].map(v=>v.toFixed(1)).join('/')).join(' > ')} widest hull old ${widest(O,a,b).toFixed(2)} new ${widest(W,a,b).toFixed(2)}`;
let legs=0,open=0,closed=0,opened=0;const list=[];
while(legs<N){const a={x:w(X,115+r),y:w(Y,115+r),z:24+R()*91},b={x:w(a.x,32),y:w(a.y,32),z:Math.max(24,w(a.z,16))},q=Math.hypot(a.x-X,a.y-Y);if(q<75&&a.z>32&&a.z<78)continue;legs++;
 const o=O(a,b,r),n=W(a,b,r);if(o===n){if(o)open++;continue}if(!rest(a,b,r))continue;if(n){opened++;continue}open++;const c=[column(a),column(b)];if(c.some(([u])=>u%2===1)&&c.some(([u,d])=>u%2===1&&d>0))continue;closed++;const lo=widest(O,a,b),ln=widest(W,a,b);list.push([r-ln,show(a,b)+' '+JSON.stringify(c)])}
list.sort((p,q)=>q[0]-p[0]);console.log('hull',r,'legs',legs,'open before',open,'closed outside',closed,'newly pass',opened,'worst shortfall',list[0]?.[0].toFixed(2));for(const l of list.slice(0,14))console.log(l[0].toFixed(2),l[1]);
