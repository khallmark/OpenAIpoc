// cracks.mjs CITY.bin X,Y,Z: are the open edges of one model covered by another face (hidden or butted), or real cracks?
import {scene,world} from './decode.mjs';
const [,,bin,spot]=process.argv,[X,Y,Z]=spot.split(',').map(Number),s=scene(bin),v=world(s,s.items.find(i=>i.x===X&&i.y===Y&&i.z===Z)),T=[];
for(let i=0;i<v.length;i+=24){const t=[0,8,16].map(c=>[v[i+c]-X,v[i+c+1]-Y,v[i+c+2]-Z]);if(new Set(t.map(String)).size===3)T.push(t)}
const sub=(a,b)=>a.map((q,i)=>q-b[i]),dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],add=(a,b,t)=>a.map((q,i)=>q+t*b[i]),key=p=>p.map(q=>Math.round(q*128)).join();
function near(p,[a,b,c]){const ab=sub(b,a),ac=sub(c,a),ap=sub(p,a),d1=dot(ab,ap),d2=dot(ac,ap);if(d1<=0&&d2<=0)return a;const bp=sub(p,b),d3=dot(ab,bp),d4=dot(ac,bp);if(d3>=0&&d4<=d3)return b;const vc=d1*d4-d3*d2;if(vc<=0&&d1>=0&&d3<=0)return add(a,ab,d1/(d1-d3));
 const cp=sub(p,c),d5=dot(ab,cp),d6=dot(ac,cp);if(d6>=0&&d5<=d6)return c;const vb=d5*d2-d1*d6;if(vb<=0&&d2>=0&&d6<=0)return add(a,ac,d2/(d2-d6));const va=d3*d6-d5*d4;if(va<=0&&d4-d3>=0&&d5-d6>=0)return add(b,sub(c,b),(d4-d3)/(d4-d3+d5-d6));const n=1/(va+vb+vc);return add(add(a,ab,vb*n),ac,vc*n)}
const E=new Map();T.forEach((t,i)=>{for(const [a,b] of [[0,1],[1,2],[2,0]]){const k=[key(t[a]),key(t[b])].sort().join('|');(E.get(k)??E.set(k,[]).get(k)).push([i,t[a],t[b]])}});
const open=[...E.values()].filter(l=>l.length===1).map(l=>l[0]),bands=[.02,.05,.15,.5,1.5,1e9],count=bands.map(()=>0),where=bands.map(()=>[]);
for(const [i,a,b] of open){let worst=0;for(const f of [.25,.5,.75]){const p=add(a,sub(b,a),f);let d=1e9;T.forEach((t,j)=>{if(j===i)return;for(let k=0;k<3;k++)if(Math.min(t[0][k],t[1][k],t[2][k])-d>p[k]||Math.max(t[0][k],t[1][k],t[2][k])+d<p[k])return;d=Math.min(d,Math.hypot(...sub(p,near(p,t))))});worst=Math.max(worst,d)}
 const k=bands.findIndex(x=>worst<=x);count[k]++;where[k].push(add(a,sub(b,a),.5))}
console.log(`open edges ${open.length}; distance to the nearest other face:`);bands.forEach((x,k)=>{if(!count[k])return;const r=where[k].map(p=>Math.hypot(p[0],p[1])),z=where[k].map(p=>p[2]);console.log(`  up to ${x===1e9?'any':x}: ${count[k]}, radius ${Math.min(...r).toFixed(0)}-${Math.max(...r).toFixed(0)}, height ${Math.min(...z).toFixed(0)}-${Math.max(...z).toFixed(0)}, e.g. ${where[k].slice(0,3).map(p=>p.map(q=>q.toFixed(1)).join('/')).join('  ')}`)});
