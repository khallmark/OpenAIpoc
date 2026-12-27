import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {gzipSync} from 'node:zlib';
import {compact} from './compact.mjs';
import {unpack} from './characters/unpack.js';
import {readModel} from './ground/library.js';

const open=id=>readFileSync(new URL(`models/glb/${id}.glb`,import.meta.url));
const exact=b=>b.buffer.slice(b.byteOffset,b.byteOffset+b.length);
const parse=glb=>{
 const size=glb.readUInt32LE(12),doc=JSON.parse(glb.toString('utf8',20,20+size)),body=glb.subarray(28+size);
 return {doc,values(i){
  const a=doc.accessors[i],v=doc.bufferViews[a.bufferView],n={SCALAR:1,VEC2:2,VEC3:3,VEC4:4}[a.type];
  const [get,bytes,most]={5120:['readInt8',1,127],5121:['readUInt8',1,255],5123:['readUInt16LE',2,65535],5125:['readUInt32LE',4,1],5126:['readFloatLE',4,1]}[a.componentType];
  const at=(v.byteOffset??0)+(a.byteOffset??0),step=v.byteStride??n*bytes;
  return Array.from({length:a.count*n},(_,k)=>body[get](at+Math.floor(k/n)*step+k%n*bytes)/(a.normalized?most:1));
 }};
};

for(const id of ['anthropod','balloon-armchair','debris'])test(`${id} keeps its shape, light, joints and pictures`,()=>{
 const from=open(id),to=compact(from),a=parse(from),b=parse(to);
 assert.ok(to.length<from.length*.95,`${from.length} to ${to.length}`);
 assert.equal(to.readUInt32LE(8),to.length);
 assert.ok(b.doc.bufferViews.every(v=>v.byteOffset%4===0&&v.byteOffset+v.byteLength<=b.doc.buffers[0].byteLength));
 assert.deepEqual(b.doc.extensionsRequired,['KHR_mesh_quantization']);
 const error={NORMAL:.004,WEIGHTS_0:.008,TEXCOORD_0:8e-6};
 for(const [m,mesh] of a.doc.meshes.entries())for(const [p,part] of mesh.primitives.entries()){
  const now=b.doc.meshes[m].primitives[p];
  assert.deepEqual(now,part);
  for(const [name,i] of [...Object.entries(part.attributes),['indices',part.indices]]){
   const old=a.values(i),fresh=b.values(i);
   assert.equal(fresh.length,old.length);
   assert.ok(old.every((v,k)=>Math.abs(v-fresh[k])<=(error[name]??0)),`${name} of ${mesh.name}`);
   if(name==='WEIGHTS_0')for(let k=0;k<fresh.length;k+=4)assert.ok(Math.abs(fresh[k]+fresh[k+1]+fresh[k+2]+fresh[k+3]-1)<1e-9);
  }
 }
 a.doc.images?.forEach(({bufferView:i},k)=>{
  const cut=(glb,{doc})=>{const v=doc.bufferViews[doc.images[k].bufferView],at=28+glb.readUInt32LE(12)+(v.byteOffset??0);return glb.subarray(at,at+v.byteLength)};
  assert.ok(cut(from,a).equals(cut(to,b)),`picture ${i}`);
 });
 // The bounds are shorter to write, and still the same 32-bit numbers.
 for(const mesh of b.doc.meshes)for(const {attributes:{POSITION:i}} of mesh.primitives)for(const key of ['min','max']){
  const old=a.doc.accessors[i][key],fresh=b.doc.accessors[i][key];
  assert.deepEqual(fresh.map(Math.fround),old.map(Math.fround));
  assert.ok(JSON.stringify(fresh).length<=JSON.stringify(old).length);
 }
 assert.ok(compact(to).equals(to),'a second pass changes nothing');
});

test('the battle maps read a packed prop as they read the original',()=>{
 const from=open('balloon-armchair'),a=readModel(exact(from)),b=readModel(exact(compact(from)));
 assert.equal(b.faces.length,a.faces.length);
 a.faces.forEach((face,i)=>face.corners.forEach((corner,k)=>{
  const now=b.faces[i].corners[k];
  assert.deepEqual([...now.at],[...corner.at]);
  corner.normal.forEach((v,j)=>assert.ok(Math.abs(v-now.normal[j])<.006));
  corner.uv.forEach((v,j)=>assert.ok(Math.abs(v-now.uv[j])<8e-6));
 }));
});

test('the character files read the same packed and as they are',async()=>{
 const data=Buffer.from(Float32Array.from({length:3000},(_,i)=>Math.sin(i)).buffer);
 for(const file of [data,gzipSync(data)])assert.ok(Buffer.from(await unpack(new Response(file))).equals(data));
 assert.equal((await unpack(new Response(new Uint8Array(1)))).byteLength,1);
});
