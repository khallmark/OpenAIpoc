import {gzipSync} from 'node:zlib';

// Keep the projected pixel grid, including the 2:1 diagonals the upscaler
// follows. Flattening each face into a smaller rectangle loses thin frames.
// Pack only the used regions, still without alpha and with RGB444 per palette.
function materials(scene,materialOf){
 const day=scene.paint(),images=[day,scene.evening?scene.paint(scene.evening):day];
 const size=4096,data=new Uint32Array(size*size),cache=new Map(),rows=new Map();
 // For Enhanced: one entry per texel, holding a material and perhaps new paint.
 const inks=materialOf&&scene.paint(Uint8Array.from({length:768},(_,i)=>i/3)),marks=materialOf&&new Uint8Array(size*size),table=[0];
 let next=0;
 function color(u,v){
  if(u===-1&&v===-1)return 0x454334;
  const p=4*(v*scene.atlasWidth+u);
  let packed=0;
  for(const pixels of images)for(let c=p;c<p+3;c++)packed=packed*16+Math.round(pixels[c]/17);
  if(!Number.isFinite(packed))throw Error(`Invalid swatch sample at ${u},${v}`);
  return packed;
 }
 function mark(source,u,v){
  if(u<0)[source,u,v]=[{picture:'waste'},0,0];
  const ink=inks[4*(v*scene.atlasWidth+u)],{number,even}=materialOf(source,ink);
  const entry=number*2**24+(even?2**31+color(source.plain,scene.atlasHeight-1):0);
  if(!table.includes(entry))table.push(entry);
  if(table.length>256)throw Error('Too many materials');
  return table.indexOf(entry);
 }
 // The sprite grid, the wide roofs under it, loose sheets, and one row of inks.
 function sourceOf(u,v){
  if(v<1920)return {picture:Math.floor(u/80)+32*Math.floor(v/64)};
  if(v<2176)return {picture:'roof'};
  return scene.sheets.find(s=>u>=s.x&&u<s.x+s.w&&v>=s.y&&v<s.y+s.image.length/s.w)??{};
 }
 function swatch(v,start){
  const u=[0,8,16,40].map(j=>v[start+j+4]),t=[0,8,16,40].map(j=>v[start+j+5]);
  const left=Math.floor(Math.min(...u)),top=Math.floor(Math.min(...t));
  const w=Math.max(1,Math.ceil(Math.max(...u))-left),h=Math.max(1,Math.ceil(Math.max(...t))-top);
  const key=[left,top,w,h].join();
  if(cache.has(key))return cache.get(key);
  // Group similar heights so a single tall facade doesn't reserve a whole row.
  const band=2**Math.ceil(Math.log2(h+4));
  let row=rows.get(band);
  if(!row||row.x+w+4>size){
   row={x:0,y:next};rows.set(band,row);next+=band;
   if(next>=size)throw Error('Surface sheet overflow');
  }
  const x=row.x+2,y=row.y+2;row.x+=w+4;
  const source=materialOf&&sourceOf(left,top);
  for(let j=-2;j<h+2;j++)for(let i=-2;i<w+2;i++){
   const p=(y+j)*size+x+i,u=left+Math.min(w-1,Math.max(0,i)),v=top+Math.min(h-1,Math.max(0,j));
   data[p]=color(u,v);if(materialOf)marks[p]=mark(source,u,v);
  }
  const offset=[x-left,y-top];cache.set(key,offset);return offset;
 }
 return {swatch,pixels:()=>data.subarray(0,size*(next+1)),
  // MPM1: entry count, texel count, entries, then an entry number per texel.
  marks:()=>materialOf&&gzipSync(Buffer.concat([new Uint32Array([0x314d504d,table.length,size*(next+1),...table]),marks.subarray(0,size*(next+1))]
   .map(a=>Buffer.from(a.buffer,a.byteOffset,a.byteLength))))};
}

/**
 * Pack placed shapes, their paint and the map's own information into one file.
 * With materialOf, also pack the material of every texel for Enhanced.
 */
export function bakeScene(scene,materialOf){
 const {swatch,pixels,marks}=materials(scene,materialOf),models=new Map(),meshes=[],placements=[];
 for(const {shape,x,y,z,k,radius} of scene.instances){
  if(!models.has(shape)){
   const v=shape.vertices,mesh=[];
   for(let i=0;i<v.length;i+=48){
    const [du,dv]=swatch(v,i);
    for(const j of [0,8,16,40]){
     const p=i+j;
     mesh.push(...v.slice(p,p+3).map(a=>Math.round(a*128)),Math.round(v[p+3]*1024),
               du+Math.round(v[p+4]),dv+Math.round(v[p+5]),v[p+6]|(v[p+7]<<1));
    }
   }
   if(mesh.some(a=>!Number.isInteger(a)||Math.abs(a)>32767))throw Error('Invalid vertex');
   models.set(shape,meshes.length);meshes.push(new Int16Array(mesh));
  }
  placements.push(models.get(shape),x,y,z,k,Math.ceil(radius));
 }
 // Paint that no placed shape wears, after the rest. The game finds each by its corner on the sheet, and its material.
 const cuts=scene.insides?.flatMap(({vertices:v})=>{
  const [du,dv]=swatch(v,0),low=k=>Math.floor(Math.min(...[0,8,16,40].map(j=>v[j+k])));
  return [du+low(4),dv+low(5),v[7]];
 });
 const surface=pixels(),meta=Buffer.from(JSON.stringify({...scene.views,cuts}));
 const header=new Uint32Array([0x3344504d,surface.length,meshes.length,placements.length,meta.length]);
 const lengths=new Uint32Array(meshes.map(m=>m.length));
 const parts=[header,lengths,surface,new Float32Array(placements),...meshes,new Uint8Array(scene.outside),meta];
 return {bytes:gzipSync(Buffer.concat(parts.map(a=>Buffer.from(a.buffer,a.byteOffset,a.byteLength)))),marks:marks()};
}
