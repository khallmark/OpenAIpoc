// Bake the ruins of old Toronto into models/toronto/shared.glb, which every city map draws, and
// models/toronto/map-1.glb to map-5.glb, which hold what stands near that map's own walls.
//
//   npm install --no-save meshoptimizer@1.3.0 sharp
//   node toronto-bake.mjs BLOCKS TORONTO_BIN
//
// BLOCKS holds blocks-1.bin to blocks-5.bin: the exact quads that the game's Live3D view draws
// around each map, one group after another (see Toronto::Block), each with its level, left and top at
// the end. They become `block` in the extras of its mesh, beside `area`. TORONTO_BIN is the scene file
// that the game reads. Neither is in this repository until the game's own scenery is.
// Corners shared by two groups never move, so the groups still meet.
import {mkdirSync,readFileSync,writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {join} from 'node:path';
import {inflateSync} from 'node:zlib';
import {MeshoptEncoder,MeshoptSimplifier} from 'meshoptimizer';
import sharp from 'sharp';

const [,,blocks,scene]=process.argv;
if(!blocks||!scene)throw Error('Usage: node toronto-bake.mjs BLOCKS TORONTO_BIN');
await MeshoptSimplifier.ready;await MeshoptEncoder.ready;
// How far a surface may move, in map units. A floor is 5 units high. The game's own cells are 5
// units wide up to 3072 units from the middle and 10 beyond.
const NEAR=3,FAR=8,RUBBLE=3;
const CREDIT='Buildings, streets and trees: City of Toronto 3D Massing, Toronto Centreline and Physical Location of Trees, contains information licensed under the Open Government Licence - Toronto. Tracks and highways: (c) OpenStreetMap contributors, ODbL.';
const KINDS=[['outer wall',.42,.38,.34],['torn floors',.24,.22,.2],['broken top',.3,.27,.23],['roof',.3,.28,.25],['rubble',.3,.26,.22],,
 ['road',.23,.23,.23],['concrete',.39,.37,.34],['rail bed',.22,.18,.15],['train',.26,.24,.18],['streetcar track',.2,.19,.18],['tree',.2,.17,.14]];

function load(file){
 const b=readFileSync(file),out=[];let at=4;
 for(let i=0;i<b.readUInt32LE(0);i++){
  const walls=[0,1,2,3,4].map(k=>b.readInt32LE(at+32+4*k)),n=b.readUInt32LE(at+52),data=b.subarray(at+56,at+56+12*n);
  const block=[0,4,8].map(k=>b.readInt32LE(at+56+12*n+k));
  at+=68+12*n;out.push({walls,quads:n/4,data,block});
 }
 return out;
}
const maps=[1,2,3,4,5].map(i=>load(join(blocks,`blocks-${i}.bin`)));
// A place as one number. Corners lie within 8192 units of the middle, in quarter units.
const place=(d,o)=>((d.readInt16LE(o)+32768)*65536+d.readInt16LE(o+2)+32768)*4096+(d.readInt16LE(o+4)&4095);

// Each group once, with the maps that draw it, and its tracks and roads apart from its ruins.
const groups=new Map(),lines=new Map(),locked=new Set();
maps.forEach((list,m)=>{
 const owner=new Map();
 list.forEach((block,i)=>{
  const ruins=[];
  for(let q=0;q<block.quads;q++){
   const quad=block.data.subarray(q*48,q*48+48);
   if(quad[7]>4){
    const key=quad.toString('latin1');
    (lines.get(key)??lines.set(key,{quad,maps:new Set()}).get(key)).maps.add(m);
    continue;
   }
   const v=4*q,w=block.walls;
   // The game draws both sides. Turn every face outward, or the simplifier sees open edges.
   ruins.push([quad,v>=w[1]&&v<w[2]||v>=w[3]&&v<w[4]]);
   for(let k=0;k<4;k++){const p=place(quad,12*k),was=owner.get(p);if(was===undefined)owner.set(p,i);else if(was!==i)locked.add(p)}
  }
  if(!ruins.length)return;
  const hash=createHash('md5');for(const [quad] of ruins)hash.update(quad);
  const key=hash.digest('hex');
  (groups.get(key)??groups.set(key,{ruins,maps:new Set(),block:block.block}).get(key)).maps.add(m);
 });
});

function simplify({ruins}){
 const pos=[],sum=[],count=[],kind=[],lock=[],faces={ruin:[],rubble:[]},seen=new Map();
 let far=0;
 for(const [quad,turned] of ruins){
  const k=quad[7],c=[0,12,24,36].map(o=>{
   const p=place(quad,o),key=p+k*2**44;let id=seen.get(key);
   if(id===undefined){
    id=count.length;seen.set(key,id);sum.push(0);count.push(0);kind.push(k);lock.push(+locked.has(p));
    const at=[0,2,4].map(j=>quad.readInt16LE(o+j)/4);pos.push(...at);far=Math.max(far,Math.abs(at[0]),Math.abs(at[1]));
   }
   sum[id]+=quad[o+6];count[id]++;return id;
  });
  for(const [a,b,d] of turned?[[0,2,1],[0,3,2]]:[[0,1,2],[0,2,3]])
   if(c[a]!==c[b]&&c[b]!==c[d]&&c[a]!==c[d])faces[k===4?'rubble':'ruin'].push(c[a],c[b],c[d]);
 }
 const xyz=new Float32Array(pos),light=Float32Array.from(sum,(s,i)=>s/count[i]/255),stay=Uint8Array.from(lock);
 const out={};
 for(const [part,index] of Object.entries(faces)){
  const error=part==='rubble'?RUBBLE:far>3100?FAR:NEAR;
  out[part]=index.length?MeshoptSimplifier.simplifyWithAttributes(new Uint32Array(index),xyz,3,light,1,[.3],stay,0,error,['ErrorAbsolute'])[0]:new Uint32Array();
 }
 // Keep the corners still in use, in the order they are drawn.
 const all=new Uint32Array(out.ruin.length+out.rubble.length);all.set(out.ruin);all.set(out.rubble,out.ruin.length);
 const fresh=new Map(),used=[];
 const index=all.map(v=>{let id=fresh.get(v);if(id===undefined){id=used.length;fresh.set(v,id);used.push(v)}return id});
 const data=Buffer.alloc(8*used.length),low=[1e9,1e9],high=[-1e9,-1e9,0];
 used.forEach((v,i)=>{
  for(let j=0;j<3;j++){data.writeInt16LE(Math.round(pos[3*v+j]*4),8*i+2*j);high[j]=Math.max(high[j],pos[3*v+j]);if(j<2)low[j]=Math.min(low[j],pos[3*v+j])}
  data[8*i+6]=Math.round(light[v]*255);data[8*i+7]=kind[v];
 });
 return {data,index,split:out.ruin.length,before:faces.ruin.length+faces.rubble.length,
  area:[(low[0]+high[0])/2,(low[1]+high[1])/2,Math.hypot(high[0]-low[0],high[1]-low[1])/2,high[2]].map(Math.round)};
}

// The shore, streets and foundations that the ground is painted from: three bytes a texel.
async function picture(){
 const raw=inflateSync(readFileSync(scene)),side=raw.readInt32LE(4);let at=12;
 if(raw.toString('latin1',0,4)!=='TOR2')throw Error('Not a Toronto scene');
 for(let i=0;i<2;i++)at+=8+6*raw.readInt32LE(at+4);
 const rgb=Buffer.alloc(3*side*side);
 for(let k=0;k<3;k++)for(let i=0;i<side*side;i++)rgb[3*i+k]=raw[at+k*side*side+i];
 return sharp(rgb,{raw:{width:side,height:side,channels:3}}).webp({lossless:true,effort:6}).toBuffer();
}

async function save(name,list,quads,image){
 const views=[],chunks=[],accessors=[],meshes=[],nodes=[];let size=0,unpacked=0;
 function add(bytes,more={}){
  views.push({buffer:0,byteOffset:size,byteLength:bytes.length,...more});
  const pad=-bytes.length&3;chunks.push(bytes,Buffer.alloc(pad));size+=bytes.length+pad;return views.length-1;
 }
 function packed(data,stride,count,mode){
  const bytes=mode==='ATTRIBUTES'?MeshoptEncoder.encodeVertexBuffer(data,count,stride):MeshoptEncoder.encodeIndexBuffer(data,count,stride);
  const full=count*stride,at=unpacked;unpacked+=full+(-full&3);
  views.push({buffer:1,byteOffset:at,byteLength:full,...(mode==='ATTRIBUTES'?{byteStride:stride}:{}),target:mode==='ATTRIBUTES'?34962:34963,
   extensions:{EXT_meshopt_compression:{buffer:0,byteOffset:size,byteLength:bytes.length,byteStride:stride,count,mode}}});
  const pad=-bytes.length&3;chunks.push(Buffer.from(bytes),Buffer.alloc(pad));size+=bytes.length+pad;return views.length-1;
 }
 function range(data,stride,count){
  const min=[1e9,1e9,1e9],max=[-1e9,-1e9,-1e9];
  for(let i=0;i<count;i++)for(let j=0;j<3;j++){const v=data.readInt16LE(i*stride+2*j);min[j]=Math.min(min[j],v);max[j]=Math.max(max[j],v)}
  return {min,max};
 }
 // One buffer of corners and one of triangles for all ruins, so that they need a single setup.
 let first=0;const corners=[],triangles=[],parts=[];
 for(const g of list){
  parts.push([g,triangles.reduce((n,t)=>n+t.length,0)]);
  corners.push(g.data);triangles.push(g.index.map(v=>v+first));first+=g.data.length/8;
 }
 if(list.length){
  const data=Buffer.concat(corners),index=new Uint32Array(triangles.reduce((n,t)=>n+t.length,0));let at=0;
  for(const t of triangles){index.set(t,at);at+=t.length}
  const v=packed(data,8,first,'ATTRIBUTES'),t=packed(new Uint8Array(index.buffer),4,index.length,'TRIANGLES');
  accessors.push({bufferView:v,componentType:5122,count:first,type:'VEC3',...range(data,8,first)},{bufferView:v,byteOffset:6,componentType:5121,count:first,type:'VEC2'});
  for(const [g,start] of parts){
   const primitives=[];
   for(const [part,from,to,material] of [['ruin',0,g.split,0],['rubble',g.split,g.index.length,4]])if(to>from){
    accessors.push({bufferView:t,byteOffset:4*(start+from),componentType:5125,count:to-from,type:'SCALAR'});
    primitives.push({attributes:{POSITION:0,_LAND:1},indices:accessors.length-1,material,extras:{part}});
   }
   meshes.push({primitives,extras:{area:g.area,block:g.block}});
  }
 }
 // Roads and tracks carry the distance across and along them, and trains their paint.
 const kinds=[...new Set(quads.map(q=>q[7]))].sort((a,b)=>a-b);
 if(kinds.length){
  const sorted=[...quads].sort((a,b)=>a[7]-b[7]),data=Buffer.concat(sorted),count=data.length/12,index=new Uint32Array(sorted.length*6);
  sorted.forEach((_,i)=>index.set([0,1,2,0,2,3].map(k=>4*i+k),6*i));
  const v=packed(data,12,count,'ATTRIBUTES'),t=packed(new Uint8Array(index.buffer),4,index.length,'TRIANGLES'),a=accessors.length;
  accessors.push({bufferView:v,componentType:5122,count,type:'VEC3',...range(data,12,count)},{bufferView:v,byteOffset:6,componentType:5121,count,type:'VEC2'},{bufferView:v,byteOffset:8,componentType:5122,count,type:'VEC2'});
  const primitives=[];let at=0;
  for(const k of kinds){
   const n=6*sorted.filter(q=>q[7]===k).length;
   accessors.push({bufferView:t,byteOffset:4*at,componentType:5125,count:n,type:'SCALAR'});at+=n;
   primitives.push({attributes:{POSITION:a,_LAND:a+1,_TRACK:a+2},indices:accessors.length-1,material:k,extras:{part:KINDS[k][0]}});
  }
  meshes.push({name:'lines',primitives});
 }
 meshes.forEach((_,i)=>nodes.push({mesh:i}));
 // Corners are in quarter units from the middle of the city, with Z up and heights drawn at .8165.
 nodes.push({name:'toronto',children:meshes.map((_,i)=>i),matrix:[.25,0,0,0, 0,0,.25,0, 0,.2041241,0,0, 0,0,0,1]});
 const materials=Array.from(KINDS,(k,i)=>k?{name:k[0],doubleSided:true,pbrMetallicRoughness:{baseColorFactor:[...k.slice(1),1],metallicFactor:0,roughnessFactor:1}}:{name:`unused ${i}`});
 const file={asset:{version:'2.0',generator:'tools/city-explorer/toronto-bake.mjs',copyright:CREDIT},
  extensionsUsed:['EXT_meshopt_compression','KHR_mesh_quantization'],extensionsRequired:['EXT_meshopt_compression','KHR_mesh_quantization'],
  scene:0,scenes:[{nodes:[nodes.length-1]}],nodes,meshes,materials,accessors,bufferViews:views};
 if(image){
  file.images=[{name:'shore, streets and foundations',bufferView:add(image),mimeType:'image/webp'}];
  file.extensionsUsed.push('EXT_texture_webp');file.textures=[{extensions:{EXT_texture_webp:{source:0}}}];
  materials.push({name:'ground map',pbrMetallicRoughness:{baseColorTexture:{index:0}}});
 }
 file.buffers=[{byteLength:size},{byteLength:unpacked,extensions:{EXT_meshopt_compression:{fallback:true}}}];
 let json=Buffer.from(JSON.stringify(file));json=Buffer.concat([json,Buffer.alloc(-json.length&3,32)]);
 const head=Buffer.alloc(20),mid=Buffer.alloc(8);
 head.write('glTF');head.writeUInt32LE(2,4);head.writeUInt32LE(28+json.length+size,8);head.writeUInt32LE(json.length,12);head.write('JSON',16);
 mid.writeUInt32LE(size,0);mid.write('BIN\0',4);
 const glb=Buffer.concat([head,json,mid,...chunks]);
 writeFileSync(new URL(`models/toronto/${name}.glb`,import.meta.url),glb);
 const n=list.reduce((s,g)=>s+g.index.length/3,0),was=list.reduce((s,g)=>s+g.before/3,0);
 console.log(`${name}: ${list.length} groups, ${was} to ${n} triangles, ${quads.length} road and track quads, JSON ${(json.length/1024).toFixed(0)} KB, ${(glb.length/1048576).toFixed(2)} MB`);
}

mkdirSync(new URL('models/toronto/',import.meta.url),{recursive:true});
const meshes=[...groups.values()].map(g=>({maps:g.maps,block:g.block,...simplify(g)})).filter(g=>g.index.length);
const everywhere=g=>g.maps.size===5;
await save('shared',meshes.filter(everywhere),[...lines.values()].filter(everywhere).map(l=>l.quad),await picture());
for(let m=0;m<5;m++){
 const own=g=>g.maps.has(m)&&!everywhere(g);
 await save(`map-${m+1}`,meshes.filter(own),[...lines.values()].filter(own).map(l=>l.quad));
}
