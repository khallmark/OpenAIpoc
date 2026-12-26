// Offline only. Never copy the private page, sprite atlas, tile IDs, hit
// masks or simulation records into the viewer. Everything emitted is public.
import {mkdirSync,writeFileSync} from 'node:fs';
import {gzipSync} from 'node:zlib';
import {join} from 'node:path';
import {loadModel} from './model.mjs';
import {cityMaterial} from './citysurfaces.mjs';
import {bakeScene} from './scene.mjs';

// Turn exposed voxel patches into the same kind of quads as the buildings.
// Discard the alternate collision hull and bake reflected UVs here, not in the client.
function exteriors({rectangles:r,ground,lay,model,instances,apronPaint}){
 const shapes=new Map();
 for(let i=0;i<r.length;){
  const start=i,x=r[i],y=r[i+1],z=r[i+2]%16;
  const keys=[];
  for(;i<r.length&&r[i]===x&&r[i+1]===y&&r[i+2]%16===z;i+=8){
   if(r[i+2]<16||r[i+2]>=32)keys.push(i);
  }
  if(!keys.length)continue;
  const apron=apronPaint(x+100*y+10000*z);
  const key=(apron?'deck:':'')+r.subarray(start,i).filter((_,j)=>j%8>=3||j%8===2).join();
  if(!shapes.has(key)){
   const shape=model();
   for(const j of keys){
    const d=r[j+3]>>3,dir=r[j+3]&7,u=r[j+4]%32,v=r[j+4]>>5,w=r[j+5]%64,h=r[j+5]>>6;
    const rear=r[j+7],id=rear%1024;
    // Keep the paved lot's shadow receiver offset without exporting tile IDs.
    const paving=dir===4&&id>=941&&id<=946,part=ground(j);
    if(part){
     const plain=()=>[-1,-1],sprite=(a,b)=>[80*(id%32)+8+a,64*(id>>5)+8+b];
     const pictures={tile:apron&&dir===4?(a,b)=>apron(a+1,b+1):sprite,waste:plain,rear:id>=169&&id<=174?plain:sprite};
     lay(shape,`ground-${r[j+6]}`,[part],pictures,paving?2:0);
     continue;
    }
    const at=(a,b)=>dir<2?[d,a,b]:dir<4?[a,d,b]:[a,b,d];
    function paint(a,b,c){
     if(apron&&dir===4)return apron(33+a-b,17+(a+b)/2-c);
     if(id>=169&&id<=174)return [-1,-1];
     if(rear>=32768){a=32-a;b=32-b}
     if(dir===1)a=1+(rear>>10)%32;
     if(dir===3)b=1+(rear>>10)%32;
     return [80*(id%32)+40+a-b,64*(id>>5)+24+(a+b)/2-c];
    }
    shape.quad(at(u,v),at(u+w,v),at(u+w,v+h),at(u,v+h),paint,[.68,.92,.87,.74,1][dir],paving?2:0);
   }
   shapes.set(key,shape);
  }
  instances.push({shape:shapes.get(key),x:x*32,y:y*32,z:z*16,k:0,radius:46});
 }
}

const [, , input,output,...maps]=process.argv;
if(!input||!output)throw Error('Usage: node bake.mjs private/index.html scenes [map ...]');
const load=loadModel(input);
mkdirSync(output,{recursive:true});
for(const number of maps.length?maps.map(Number):[1,2,3,4,5]){
 const scene=await load(number),{bytes,marks}=(exteriors(scene),bakeScene(scene,cityMaterial));
 writeFileSync(join(output,`city-${number}.bin`),bytes);
 writeFileSync(join(output,`materials-${number}.bin`),marks);
 writeFileSync(join(output,`sprites-${number}.bin`),gzipSync(await scene.loadSprites()));
 console.log(`Map ${number}: ${bytes.length} bytes, materials ${marks.length} bytes`);
}
