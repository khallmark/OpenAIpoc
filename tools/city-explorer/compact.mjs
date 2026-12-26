// Smaller numbers for the models that the site publishes. The files in models/ keep their
// 32-bit floats, for Blender, the tests and the game; no page can show the difference.
const WIDTH={SCALAR:1,VEC2:2,VEC3:3,VEC4:4},FLOAT=5126,EXTENSION='KHR_mesh_quantization';

// A unit vector fits in signed bytes, to a quarter of a degree.
function normals(from,count){
 const to=new Int8Array(count*4);
 for(let i=0;i<count;i++)for(let k=0;k<3;k++)to[i*4+k]=Math.round(Math.max(-1,Math.min(1,from[i*3+k]))*127);
 return {data:to,componentType:5120,stride:4};
}
// The weights of a corner still add up to exactly one.
function weights(from,count){
 const to=new Uint8Array(count*4);
 for(let i=0;i<count;i++){
  let rest=255,most=0;
  for(let k=0;k<4;k++){
   rest-=to[i*4+k]=Math.round(from[i*4+k]*255);
   if(from[i*4+k]>from[i*4+most])most=k;
  }
  to[i*4+most]+=rest;
 }
 return {data:to,componentType:5121};
}
// To a thirtieth of a pixel of the largest picture. One that repeats keeps its floats.
function places(from){
 if(from.some(v=>!(v>=0&&v<=1)))return null;
 return {data:Uint16Array.from(from,v=>Math.round(v*65535)),componentType:5123};
}
// The fewest digits that still name the same 32-bit float.
function brief(v){
 for(let digits=6;digits<9;digits++){const short=Number(v.toPrecision(digits));if(Math.fround(short)===Math.fround(v))return short}
 return Number(v.toPrecision(9));
}
const PACK={NORMAL:normals,WEIGHTS_0:weights,TEXCOORD_0:places};

/** The same GLB with normals, joint weights and picture places in 8 or 16 bits, and with
 *  16-bit indices where they suffice, and shorter numbers in its text. A file with compressed buffers comes back unchanged. */
export function compact(glb){
 const size=glb.readUInt32LE(12),doc=JSON.parse(glb.toString('utf8',20,20+size)),body=glb.subarray(28+size);
 const views=doc.bufferViews??[],accessors=doc.accessors??[];
 if(doc.buffers?.length!==1||views.some(v=>v.extensions))return glb;
 const uses=views.map(()=>0),roles=accessors.map(()=>new Set());
 for(const a of accessors)if(a.bufferView!==undefined)uses[a.bufferView]++;
 for(const image of doc.images??[])if(image.bufferView!==undefined)uses[image.bufferView]+=2;
 for(const mesh of doc.meshes??[])for(const p of mesh.primitives){
  for(const [name,i] of Object.entries(p.attributes))roles[i].add(name);
  for(const target of p.targets??[])for(const i of Object.values(target))roles[i].add('target');
  if(p.indices!==undefined)roles[p.indices].add('index');
 }
 const packed=new Map();let floats=false;
 accessors.forEach((a,i)=>{
  const view=views[a.bufferView],[role]=roles[i];
  if(!view||roles[i].size!==1||uses[a.bufferView]!==1||a.byteOffset||a.sparse||view.byteStride&&view.byteStride!==4*WIDTH[a.type])return;
  const n=a.count*WIDTH[a.type],bytes=body.subarray(view.byteOffset??0,(view.byteOffset??0)+4*n);
  if(role==='index'){
   if(a.componentType!==5125)return;
   const from=new Uint32Array(Uint8Array.from(bytes).buffer);
   if(from.some(v=>v>65534))return;
   a.componentType=5123;packed.set(a.bufferView,Uint16Array.from(from));
   return;
  }
  const made=a.componentType===FLOAT&&PACK[role]?.(new Float32Array(Uint8Array.from(bytes).buffer),a.count);
  if(!made)return;
  Object.assign(a,{componentType:made.componentType,normalized:true});
  delete a.min;delete a.max;delete view.byteStride;
  if(made.stride)view.byteStride=made.stride;
  packed.set(a.bufferView,made.data);floats=true;
 });
 if(!packed.size)return glb;
 // The bounds of a shape need no more digits than its corners. No viewer reads those of its indices,
 // or the hint at what a view holds.
 accessors.forEach((a,i)=>{
  if(roles[i].has('index')){delete a.min;delete a.max}
  else if(a.componentType===FLOAT)for(const key of ['min','max'])if(a[key])a[key]=a[key].map(brief);
 });
 for(const view of views)delete view.target;
 const parts=[];let at=0;
 views.forEach((view,i)=>{
  const data=packed.get(i),from=view.byteOffset??0;
  const part=data?Buffer.from(data.buffer):body.subarray(from,from+view.byteLength);
  Object.assign(view,{byteOffset:at,byteLength:part.length});
  parts.push(part,Buffer.alloc(-part.length&3));at+=part.length+(-part.length&3);
 });
 doc.buffers[0].byteLength=at;
 if(floats)for(const key of ['extensionsUsed','extensionsRequired'])doc[key]=[...new Set([...doc[key]??[],EXTENSION])];
 let text=Buffer.from(JSON.stringify(doc));text=Buffer.concat([text,Buffer.alloc(-text.length&3,' ')]);
 const head=Buffer.alloc(20),middle=Buffer.alloc(8);
 [0x46546c67,2,28+text.length+at,text.length,0x4e4f534a].forEach((v,i)=>head.writeUInt32LE(v,4*i));
 [at,0x004e4942].forEach((v,i)=>middle.writeUInt32LE(v,4*i));
 return Buffer.concat([head,text,middle,...parts]);
}
