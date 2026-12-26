// Cap and stem: sprite rows, the game's hit height, and the projected rows of the old and new models.
import {readFileSync} from 'node:fs';import {resolve} from 'node:path';
const [o,n,m]=process.argv.slice(2).map(p=>resolve(p));
const {painter,readMap}=await import(o+'/paint.mjs'),map=readMap(readFileSync(m)),art=painter(map);
const get=async d=>(await import(d+'/models.mjs')).models((await import(d+'/paint.mjs')).painter(map));
const A=await get(o),B=await get(n);
const rows=f=>{const w=[];for(let v=-40;v<60;v++){let a=99,b=-99;for(let u=-10;u<76;u++)if(f(u,v)){a=Math.min(a,u);b=Math.max(b,u)}if(b>=a)w.push([v,a,b])}const wide=w.reduce((p,q)=>q[2]-q[1]>p[2]-p[1]?q:p);return `rows ${w[0][0]}..${w.at(-1)[0]} widest at ${wide.join()}`};
const drawn=(s)=>{const on=new Set(),v=s.vertices;for(let i=0;i<v.length;i+=24){const p=[0,8,16].map(j=>[32+v[i+j]-v[i+j+1],32+(v[i+j]+v[i+j+1])/2-v[i+j+2]]),[a,b,c]=p,D=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]);if(!D)continue;
 for(let y=Math.floor(Math.min(a[1],b[1],c[1]));y<=Math.max(a[1],b[1],c[1]);y++)for(let x=Math.floor(Math.min(a[0],b[0],c[0]));x<=Math.max(a[0],b[0],c[0]);x++){const X=x+.5,Y=y+.5,f=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/D,g=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/D;if(f>=0&&g>=0&&f+g<=1)on.add(x+','+y)}}return (u,v)=>on.has(u+','+v)};
const zs=s=>{let l=9e9,h=-9e9;for(let i=2;i<s.vertices.length;i+=8){l=Math.min(l,s.vertices[i]);h=Math.max(h,s.vertices[i])}return l.toFixed(1)+'..'+h.toFixed(1)};
for(const [id,k] of [[49,'cap'],[48,'stem/48/false'],[47,'stem/47/false']]){const t=map.tops.subarray(id*1024,id*1024+1024);
 console.log(id,'sprite',rows((u,v)=>art.pixel(id,u,v)),'| hit shape top',Math.max(...t),'cells',t.filter(x=>x).length);
 for(const [w,g] of [['old',A],['new',B]])console.log('   ',w,rows(drawn(g(k))),'z',zs(g(k)))}
const L=map.layout;for(let p=0;p<100000;p++)if(L[p]===49)process.stdout.write(`cap level ${p/10000|0}, below ${L[p-10000]} above ${L[p+10000]}; `);
