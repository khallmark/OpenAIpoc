// tagcheck.mjs REPO PACKDIR: do native part tags cover the web's prop tags, tileset by tileset?
import {readFileSync,readdirSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
const [,,root,dir]=process.argv;
const {bindings,objects,fittedModel}=await import(pathToFileURL(root+'/tools/city-explorer/ground/props.js'));
const whole=new Set(objects.flatMap(o=>o.tiles.flatMap(t=>t.tags)));
let bound=0,missing=0,dup=0,extra=0; const gone=[],dups=[],extras=[];
for (const f of readdirSync(dir).filter(f=>/^\d\d.*\.bin$/.test(f)).sort()) {
  const b=readFileSync(dir+'/'+f), h=new Uint32Array(b.buffer.slice(b.byteOffset,b.byteOffset+20));
  const m=JSON.parse(b.subarray(b.length-h[4]).toString()), set=m.set.slice(0,2);
  const by=new Map(); for (const p of m.parts) { if (p[0]>>8!==3) continue; if (!by.has(p[5])) by.set(p[5],[]); by.get(p[5]).push(p); }
  const want=new Set(bindings(set,'enhanced').map(([,t])=>t));
  for (const t of want) { bound++; const p=by.get(t); if (!p) { missing++; gone.push(m.set+':'+t); } else if (p.length>1) { dup++; dups.push(m.set+':'+t+'x'+p.length); } }
  for (const [t] of by) if (!want.has(t) && (whole.has(t)||fittedModel(t))) { extra++; extras.push(m.set+':'+t); }
}
console.log({bound,missing,gone:gone.slice(0,12),dup,dups:dups.slice(0,12),extraKnownTags:extra,extras:extras.slice(0,12)});
