// propprobe.mjs REPO PACKDIR PICTURES SET...: pull every placed prop mesh out of the web's own propModels() in Node.
import {createHash} from 'node:crypto';
import {existsSync,readFileSync,readdirSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
const [,,root,packs,pictures,...sets]=process.argv, dir=root+'/tools/city-explorer/';
globalThis.createImageBitmap=async blob=>{
  const data=readFileSync(`${pictures}/${createHash('sha1').update(Buffer.from(await blob.arrayBuffer())).digest('hex')}.rgba`), side=Math.sqrt(data.length/4);
  return {width:side,height:side,data,close(){}};
};
globalThis.OffscreenCanvas=class { constructor(width,height){Object.assign(this,{width,height});}
  getContext(){ let image; return {canvas:this,drawImage:i=>{image=i;},getImageData:()=>({width:image.width,height:image.height,data:new Uint8ClampedArray(image.data)})}; } };
const at=f=>import(pathToFileURL(dir+'ground/'+f));
const props=await at('props.js'), {loadModels,modelOf}=await at('library.js');
const get=async id=>{ const b=readFileSync(`${dir}models/glb/${id}.glb`); return b.buffer.slice(b.byteOffset,b.byteOffset+b.length); };
for (const s of sets) {
  const t0=Date.now(), file=readdirSync(packs).find(f=>f.startsWith(s)&&f.endsWith('.bin')), b=readFileSync(packs+'/'+file);
  const [,floats,width,height,text]=new Uint32Array(b.buffer.slice(b.byteOffset,b.byteOffset+20));
  const id=JSON.parse(b.subarray(b.length-text)).set, vertices=new Float32Array(b.buffer.slice(b.byteOffset+20,b.byteOffset+20+floats*4));
  const wanted=props.modelsOf(id), {failed}=await loadModels(wanted,props.inks,{get});
  const made=props.propModels({set:{id},vertices,atlas:{width,height,pixels:new Uint8Array(0)}},'enhanced');
  const list=props.bindings(id.slice(0,2),'enhanced'), index=new Map(list.map(([i,t])=>[t,i])), tags=new Map(list);
  // One made-up map per object. Each slot is its own batch, so offsets lead back to tiles.
  const pose=(size,cells)=>{ const instances=new Uint16Array(cells.flat()); return {size,instances,batches:cells.map((_,i)=>({offset:8*i,copies:1,start:-1,count:-1}))}; };
  let ok=0,shadowed=0,absent=0,lost=0,levels=0,moving={},still=0,single=0,js=new Set();
  const objTags=new Set(props.objects.flatMap(o=>o.tiles.flatMap(t=>t.tags)));
  for (const o of props.objects) {
    const cells=[], where=[]; let bad=false;
    o.tiles.forEach((t,n)=>{ const tag=t.tags.find(x=>index.has(x)); if (tag===undefined) { if (!t.optional) bad=true; return; } cells.push([...t.origin,index.get(tag)<<3|3]); where.push(n); });
    if (bad||!cells.length) { absent++; continue; }
    const map=pose([o.span[0],o.span[1],o.span[2]],cells), found=props.wholes(map,tags);
    if (where.some((n,i)=>found.get(i)?.object!==o||found.get(i).tile!==n)) { shadowed++; continue; }
    const drawn=made.scene(map);
    if (drawn.batches.length+drawn.empty.length!==cells.length||drawn.batches.some(x=>x.start<0)) { lost++; continue; }
    ok++; for (const x of drawn.batches) { still+=x.count/3; levels+=(x.levels?.length??1)-1; } for (const x of drawn.moving) moving[x.motion?.kind]=(moving[x.motion?.kind]??0)+1;
  }
  for (const [i,t] of list) { if (objTags.has(t)) continue; const d=made.scene(pose([1,1,1],[[0,0,0,i<<3|3]])); if (d.batches[0]?.start>=0) { single++; if (!props.fittedModel(t)) js.add(t); } }
  const extra=made.vertices.length-vertices.length;
  console.log(JSON.stringify({id,models:wanted.length,failed,objects:ok,shadowed,lost,singles:single,ofThoseJavaScript:js.size,simplerLevels:levels,moving,
    meshMB:+((extra*4+extra/8*4)/1e6).toFixed(1),layers:made.coats.layers,picturesMB:+(made.coats.layers*8.39*1.33).toFixed(0),seconds:(Date.now()-t0)/1000,rssMB:process.memoryUsage().rss>>20}));
}
