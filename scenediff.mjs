// scenediff.mjs OLD NEW: compare two baked city scenes face by face in world space.
import {readFileSync} from 'node:fs';import {gunzipSync} from 'node:zlib';
function mats(f){const b=gunzipSync(readFileSync(f)),n=b.readUInt32LE(4),t=[];for(let i=0;i<n;i++)t.push(b.readUInt32LE(12+4*i));const d=b.subarray(12+4*n);return i=>t[d[i]]}
function load(f){
 const b=gunzipSync(readFileSync(f)),u=(o)=>b.readUInt32LE(o);
 const n=u(4),nm=u(8),np=u(12);let o=20;const lens=[];for(let i=0;i<nm;i++,o+=4)lens.push(u(o));
 const s=new Uint32Array(b.buffer.slice(b.byteOffset+o,b.byteOffset+o+4*n));o+=4*n;
 const pl=new Float32Array(b.buffer.slice(b.byteOffset+o,b.byteOffset+o+4*np));o+=4*np;
 const ms=lens.map(l=>{const m=new Int16Array(b.buffer.slice(b.byteOffset+o,b.byteOffset+o+2*l));o+=2*l;return m});
 const mt=mats(f.replace('city-','materials-'));
 return {mt,s,pl,ms,rest:b.subarray(o)};
}
const W=(x,y,k)=>k===1?[-y,x]:k===2?[-x,-y]:k===3?[y,-x]:[x,y];
function faces(c){ // key -> count and paint per face
 const out=new Map();
 for(let i=0;i<c.pl.length;i+=6){const [mi,x,y,z,k]=c.pl.subarray(i,i+5),m=c.ms[mi];
  for(let j=0;j<m.length;j+=28){const vs=[];
   for(let q=0;q<4;q++){const a=m.subarray(j+7*q,j+7*q+7),[X,Y]=W(a[0],a[1],k%4);
    vs.push([x*128+X,y*128+Y,z*128+a[2],a[3],a[6],a[4],a[5]]);}
   // Colours at the corners, and across the face.
   const cs=[];for(const [f,g] of [[0,0],[.5,.5],[.25,.5],[.5,.25],[.8,.6],[.1,.9]]){
    const w=[(1-f)*(1-g),f*(1-g),f*g,(1-f)*g];const u=vs.reduce((t,v,q)=>t+w[q]*v[5],0),t=vs.reduce((t,v,q)=>t+w[q]*v[6],0);
    {const i=4096*Math.floor(t+.01)+Math.floor(u+.01);cs.push(c.s[i]+':'+c.mt(i));}}
   const key=vs.map(v=>v.slice(0,5).join()).join('|'),e=out.get(key)??[];e.push(cs.join());out.set(key,e);}
 }return out;}
for(const n of (process.argv[4]??'1,2,3,4,5').split(',')){const A=load(`${process.argv[2]}/city-${n}.bin`),B=load(`${process.argv[3]}/city-${n}.bin`);
 const a=faces(A),b=faces(B);let only=0,extra=0,paint=0,tot=0,ex=[];
 for(const [k,v] of a){tot+=v.length;const w=b.get(k);if(!w||w.length!==v.length){only++;if(ex.length<3)ex.push('old '+k);continue}
  if(v.sort().join(';')!==w.sort().join(';')){paint++;if(ex.length<6)ex.push('paint '+k+' '+v+' // '+w)}}
 for(const [k,v] of b)if(!a.has(k)){extra++;if(ex.length<9)ex.push('new '+k)}
 console.log(n,{faces:tot,placements:[A.pl.length/6,B.pl.length/6],shapes:[A.ms.length,B.ms.length],only,extra,paint,rest:A.rest.equals(B.rest)});ex.forEach(e=>console.log('  ',e));}
