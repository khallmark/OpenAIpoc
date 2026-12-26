// census.mjs PAGE.html: what draws each map part of the five cities: a GLB, the ground GLB, code, or bare voxels.
import {readFileSync,writeFileSync} from 'node:fs';
import {createRequire} from 'node:module';
let html=readFileSync(process.argv[2],'utf8');
const hit=(a,b)=>{if(html.split(a).length!==2)throw Error('patch '+a);html=html.replace(a,()=>b)};
hit(' function quad(a,b,c,d,paint,light=1,receiver=+shadows){',` function quad(a,b,c,d,paint,light=1,receiver=+shadows){
  if(!globalThis.__lay){const who=(Error().stack.split('\\n').slice(2).map(l=>(l.match(/at (?:Object\\.)?([\\w$]+)/)||[])[1]).filter(n=>n&&!['quad','frustum','eval','run'].includes(n))[0])||'top';(globalThis.__code??=new Map()).set(who,(__code.get(who)??0)+1);vertices.code=who}`);
hit('  part.quad(...corners,picture?uv.map(at=>pictures[picture](...at)):ink,light,receiver);','  globalThis.__lay=1;part.quad(...corners,picture?uv.map(at=>pictures[picture](...at)):ink,light,receiver);globalThis.__lay=0;');
const tmp='/tmp/census.html';writeFileSync(tmp,html);
const {loadModel}=await import(process.argv[3]+'/tools/city-explorer/model.mjs');
const load=loadModel(tmp),bare=new Map(),codeCells=new Map();let cells=0,glb=0,gnd=0;
for(let n=1;n<=5;n++){
 const s=await load(n);
 const isGround=t=>t<=12||t>=169&&t<=176||t>=875&&t<=883||t>=941&&t<=946;
 s.layout.forEach((t,p)=>{
  if(!t)return;cells++;
  const m=s.modules.get(p);
  if(m){const w=m.shape.vertices.code;if(w){const k=w+' '+t;codeCells.set(k,(codeCells.get(k)??0)+1)}else glb++;return}
  if(isGround(t)){gnd++;return}
  if(s.replaced.has(p)){const k='replaced '+t;codeCells.set(k,(codeCells.get(k)??0)+1);return}
  const b=bare.get(t)??bare.set(t,[0,0,0,0,0,0,0]).get(t);b[n-1]++;b[5]++;if(s.seen.has(p))b[6]++;
 });
}
console.log({cells,glb,ground:gnd});console.log('coded quads by function',Object.fromEntries(globalThis.__code??[]));
console.log('cells whose shape has coded quads',Object.fromEntries(codeCells));
console.log('voxel parts',bare.size,'cells',[...bare.values()].reduce((a,b)=>a+b[5],0),'visible',[...bare.values()].reduce((a,b)=>a+b[6],0));
for(const [t,b] of [...bare].sort((a,b)=>a[0]-b[0]))console.log(t,b.slice(0,5).join(' '),'all',b[5],'visible',b[6]);
