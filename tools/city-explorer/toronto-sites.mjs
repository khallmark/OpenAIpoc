// Cut the same sites from the native scene and the web worker's cells. Keep the base survey
// intact: new surveys (including the train shed) must not need another landmark export.
import {readFileSync,writeFileSync} from 'node:fs';
import {inflateSync,deflateSync} from 'node:zlib';
import {pathToFileURL} from 'node:url';
import {Ruins} from './ruins.js';
import {sites,landmark,replacedRail} from './toronto-models.js';

const read=file=>readFileSync(new URL(file,import.meta.url));
const bytes=array=>Buffer.from(array.buffer,array.byteOffset,array.byteLength);
const ints=(...values)=>bytes(new Uint32Array(values));
const pack=chunks=>deflateSync(Buffer.concat(chunks),{level:3});

const cuts=[
 [1430,3215,1820,3335],
 [1370,3320,1430,3325],[1370,3325,1470,3330],[1325,3330,1890,3350],
 [1325,3350,1895,3355],[1325,3355,1905,3360],[1325,3360,1925,3470],
 [1325,3470,1730,3485],[1735,3470,1925,3475],[1875,3475,1905,3480],[1495,3485,1730,3490],
 [-1035,2485,-990,2490],[-1035,2490,-965,2535],[-1035,2535,-970,2545],
 [-1025,2545,-970,2550],[-1020,2550,-970,2600],[-1020,2600,-975,2610],
 [-345,2485,-245,2535],[-350,2495,-345,2535],
 [-350,3060,-260,3165],[-325,3040,-260,3060],[-350,3165,-290,3170],
 [-490,2795,-445,2885],[-495,2780,-470,2795],[-455,2885,-445,2890]
];

export function survey(){
 const data=inflateSync(read('scenes/toronto.bin')),ruins=new Ruins(data);
 for(const chunk of ruins.levels[0].chunks){
  if(!chunk)continue;
  for(let i=0;i<1024;i++){
   const u=chunk.x*32+(i&31),v=chunk.y*32+(i>>5),x=(u+.5)*5,y=(v+.5)*5;
   if(!cuts.some(([l,t,r,b])=>x>=l&&x<r&&y>=t&&y<b)&&Math.hypot(x-647,y-3485)>62&&Math.hypot(x-290,y-3595)>236)continue;
   for(let j=i;j<chunk.state.length;j+=1024)chunk.state[j]=0;
   chunk.rubble[i]=0;
   ruins.touch(0,u,v);
  }
 }
 const at=ruins.linesOffset,count=data.readUInt32LE(at);
 let end=at+4;
 for(let i=at+4;i<data.length;i+=42){
  const centre=k=>1600+[0,6,12,18].reduce((sum,d)=>sum+data.readInt16LE(i+k+d),0)/16;
  if(replacedRail(data[i],data.readInt16LE(i+26),centre(2),centre(4)))continue;
  if(end!==i)data.copy(data,end,i,i+42);
  end+=42;
 }
 if(at+4+42*count!==data.length)throw Error('Unexpected Toronto transport table');
 data.writeUInt32LE((end-at-4)/42,at);
 return {data:data.subarray(0,end),blocks:[...ruins.dirty.values()]};
}

// Only the blocks that cross a site need new surfaces. Use the worker's own mesh, so a
// later hit in the same block cannot bring back the old walls or change the neighbours.
export function surroundings({data,blocks},open){
 const ruins=new Ruins(new Uint8Array(data),open),out=[];
 for(const block of blocks){
  const {corners,chunks}=ruins.build(ruins.gather(...block));
  out.push(ints(...block,...chunks),bytes(corners));
 }
 return pack(out);
}

export function models(){
 return Object.keys(sites).map(name=>{
  const path=`models/toronto/${name}.glb`,file=read(path);
  return {path,file,...landmark(file.buffer.slice(file.byteOffset,file.byteOffset+file.length),name)};
 });
}

// The native module travels with one toronto.bin. Append the indexed buffers and unmodified
// PNGs after TOR2's transport quads. A plain TOR2 remains readable without the extension.
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
 const out=[survey().data];
 for(const {vertices,indices,sections,png} of models()){
  out.push(ints(vertices.length/6,indices.length,sections.length,png.length),bytes(vertices),bytes(indices),png);
  for(const {n,strength,supports} of sections)out.push(ints(n,strength,supports.length,...supports));
 }
 writeFileSync(process.argv[2],pack(out));
}
