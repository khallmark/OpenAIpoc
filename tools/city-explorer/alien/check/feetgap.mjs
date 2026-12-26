// feetgap.mjs CITY.bin: how far the open feet of the first gate's fingers and roots stick out of the closed head.
import {scene,world} from './decode.mjs';
const s=scene(process.argv[2]);for(const [X,Y] of [[2402,766]]){const v=world(s,s.items.find(i=>i.x===X&&i.y===Y&&i.z===16)),T=[];
for(let i=0;i<v.length;i+=24){const t=[0,8,16].map(c=>[v[i+c]-X,v[i+c+1]-Y,v[i+c+2]]);if(new Set(t.map(String)).size===3)T.push(t)}
const K=q=>q.map(z=>Math.round(z*128)).join(),p=new Map(),find=k=>{while(p.get(k)!==k)k=p.get(k);return k};for(const t of T){const k=t.map(K);k.forEach(x=>p.has(x)||p.set(x,x));p.set(find(k[0]),find(k[1]));p.set(find(k[1]),find(k[2]))}
const g=new Map();for(const t of T){const k=find(K(t[0]));(g.get(k)??g.set(k,[]).get(k)).push(t)}
const parts=[...g.values()].sort((a,b)=>b.length-a.length),head=parts[0];
const hit=(o,d)=>{let n=0;for(const [a,b,c] of head){const e=b.map((q,i)=>q-a[i]),f=c.map((q,i)=>q-a[i]),x=(u,w)=>[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]],dt=(u,w)=>u[0]*w[0]+u[1]*w[1]+u[2]*w[2];const h=x(d,f),A=dt(e,h);if(Math.abs(A)<1e-12)continue;const S=o.map((q,i)=>q-a[i]),u=dt(S,h)/A;if(u<0||u>1)continue;const q=x(S,e),w=dt(d,q)/A;if(w<0||u+w>1)continue;if(dt(f,q)/A>1e-6)n++}return n%2===1};
const D=[[.31,.95,.11],[-.77,.21,.6],[.4,-.6,.69]];

const sub=(a,b)=>a.map((q,i)=>q-b[i]),dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const dist=p=>{let m=1e9;for(const t of head){for(let i=0;i<=12;i++)for(let j=0;j<=12-i;j++){const a=i/12,b=j/12,q=[0,1,2].map(k=>t[0][k]*(1-a-b)+t[1][k]*a+t[2][k]*b);const d=Math.hypot(...sub(p,q));if(d<m)m=d}}return m};
for(const part of parts.slice(1)){const E=new Map();for(const t of part)for(const [a,b] of [[0,1],[1,2],[2,0]]){const k=[K(t[a]),K(t[b])].sort().join('|');(E.get(k)??E.set(k,[]).get(k)).push([t[a],t[b]])}
 const open=[...E.values()].filter(l=>l.length===1).map(l=>l[0]),pts=open.flatMap(([a,b])=>[a,b.map((q,i)=>(q+a[i])/2)]).filter(q=>q[2]>20),out=pts.filter(o=>D.filter(d=>hit(o,d)).length<2);
 if(out.length)console.log('part',part.length,'top',Math.max(...part.flat().map(q=>q[2])).toFixed(1),'foot points outside',out.map(q=>q.map(z=>z.toFixed(2)).join('/')+' by '+dist(q).toFixed(2)).join('  '))}}
