import {readdirSync,readFileSync} from 'node:fs';
const root=process.argv[2]+'/tools/city-explorer/';
const {cityParts}=await import(root+'cityparts.js');
const m=readdirSync(root+'models').filter(n=>/^city-.*\.glb$/.test(n)).sort().map(n=>readFileSync(root+'models/'+n));
const p=cityParts(m);
for(const n of process.argv.slice(3)){const q=p.get(n);const z=q.flatMap(a=>a.corners.map(c=>c[2]));console.log(n,q.length,Math.min(...z),Math.max(...z),JSON.stringify(q.reduce((o,a)=>{const k=a.ink??(a.uv?'uv':'?');o[k]=(o[k]||0)+1;return o},{})),Object.keys(q[0]).join())}
