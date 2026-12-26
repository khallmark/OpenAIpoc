// same.mjs A B : every model of alien folder B draws exactly as in A (paint compared through its own sheet).
import {pathToFileURL} from 'node:url';import {readdirSync,readFileSync} from 'node:fs';import {resolve} from 'node:path';import {createHash} from 'node:crypto';
const sha=b=>createHash('sha1').update(b).digest('hex'),memo=f=>{const m={};return i=>m[i]??=f(i)};
const load=dir=>{const m={};for(const f of readdirSync(dir+'/models').filter(f=>f.endsWith('.glb'))){const b=readFileSync(`${dir}/models/${f}`),n=b.readUInt32LE(12),j=JSON.parse(b.subarray(20,20+n)),d=b.subarray(28+n);
 const raw=memo(i=>{const a=j.accessors[i],v=j.bufferViews[a.bufferView];return sha(d.subarray(v.byteOffset??0,(v.byteOffset??0)+v.byteLength))+JSON.stringify([a.byteOffset??0,a.count,a.type,a.componentType])});
 const pic=memo(i=>{if(!j.materials[i]?.pbrMetallicRoughness?.baseColorTexture)return "none";const v=j.bufferViews[j.images[j.textures[j.materials[i].pbrMetallicRoughness.baseColorTexture.index].source].bufferView];return sha(d.subarray(v.byteOffset??0,(v.byteOffset??0)+v.byteLength))});
 for(const x of j.nodes)m[x.name]=j.meshes[x.mesh].primitives.map(p=>[raw(p.indices),...Object.keys(p.attributes).sort().map(k=>raw(p.attributes[k])),j.materials[p.material].name,pic(p.material)].join()).join()}return m};
const [a,b]=process.argv.slice(2).map(d=>load(resolve(d)));
const gone=Object.keys(a).filter(k=>!(k in b)),changed=Object.keys(b).filter(k=>k in a&&a[k]!==b[k]);
console.log({kept:Object.keys(b).length,gone,changed});
