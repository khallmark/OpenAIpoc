// strip.mjs NEW.glb MODELS_DIR: drop from every other pack the nodes that NEW.glb also has.
import {readFileSync,writeFileSync,readdirSync,unlinkSync} from 'node:fs';
import {basename,join} from 'node:path';
const [,,fresh,dir]=process.argv;
const open=f=>{const b=readFileSync(f),n=b.readUInt32LE(12);return {json:JSON.parse(b.toString('utf8',20,20+n)),rest:b.subarray(20+n)}};
const names=new Set(open(fresh).json.nodes.map(n=>n.name));
for(const f of readdirSync(dir).filter(f=>f.endsWith('.glb')&&f!==basename(fresh))){
 const {json,rest}=open(join(dir,f)),old=json.nodes.length,map=new Map(),kept=[];
 json.nodes.forEach((n,i)=>{if(!names.has(n.name)){map.set(i,kept.length);kept.push(n)}});
 if(kept.length===old)continue;
 console.log(`${f}: dropped ${old-kept.length} of ${old} nodes`);
 if(!kept.length){unlinkSync(join(dir,f));continue}
 json.nodes=kept;for(const s of json.scenes??[])s.nodes=s.nodes.filter(i=>map.has(i)).map(i=>map.get(i));
 let t=Buffer.from(JSON.stringify(json));t=Buffer.concat([t,Buffer.alloc((4-t.length%4)%4,32)]);
 const h=Buffer.alloc(20);h.write('glTF');h.writeUInt32LE(2,4);h.writeUInt32LE(20+t.length+rest.length,8);h.writeUInt32LE(t.length,12);h.write('JSON',16);
 writeFileSync(join(dir,f),Buffer.concat([h,t,rest]));
}
