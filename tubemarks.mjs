// tubemarks.mjs TREE: the light mark of every City part, and of the shapes transit.js joins from them.
import {readdirSync,readFileSync} from 'node:fs';
const root=process.argv[2]+'/tools/city-explorer/',{cityParts}=await import(root+'cityparts.js');
const f=readdirSync(root+'models').filter(n=>/^city-.*\.glb$/.test(n)).sort().map(n=>readFileSync(root+'models/'+n));
const src=readFileSync(root+'renderer.js','utf8').match(/function tubeMaterial\(v\)\{[\s\S]*?\n\}/)[0];
const mark=Function('sites',src+';return tubeMaterial')(null),parts=cityParts(f);
const flat=(...n)=>new Float32Array(n.flatMap(k=>parts.get(k)).flatMap(q=>[0,1,2,0,2,3].flatMap(i=>[...q.corners[i],1,0,0,0,0])));
for(const n of parts.keys()){const m=mark(flat(n));if(m||/^(tube|tower)/.test(n))console.log(n,parts.get(n).length,m)}
for(let ports=0;ports<16;ports++){const n=['tube-junction',...[...'nesw'].map((s,k)=>`tube-${ports&(1<<k)?'arm':'sill'}-${s}`)];console.log('junction',ports,mark(flat(...n)),mark(flat(...n,'tube-cap')))}
