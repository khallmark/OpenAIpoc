import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {mkdtempSync,readdirSync,readFileSync,rmSync,writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import test from 'node:test';
import {cityParts} from './cityparts.js';

const read=name=>readFileSync(new URL(name,import.meta.url),'utf8');
const files=readdirSync(new URL('models/',import.meta.url)).filter(name=>/^city-.*\.glb$/.test(name)).sort();
const models=files.map(name=>readFileSync(new URL('models/'+name,import.meta.url)));
const parts=cityParts(models);
const fortress=new Map([[197,[25,24]],[198,[25,24]],[199,[25,24]],[200,[25,24]],
 [203,[45,36]],[204,[191,8]],[208,[33,20]]]);

// Exercise the assembled matching passes with an empty atlas and no game files.
function assemble(tiles,files=models){
 const layout=new Uint16Array(100000);
 layout.set(tiles,10101);
 const source=read('modules.js').replace(/\/\*(slums|offices|citylandmarks|buildings|districts)\*\//g,
  (_,name)=>read(name+'.js'));
 return Function('layout','CITY_MODELS','cityParts',`
  const art=new Uint8Array(960*3185),atlasWidth=4096,atlasHeight=4096,ids=new Set(),
   replaced=new Set(),clamp=(x,a,b)=>Math.min(b,Math.max(a,x)),isPart=p=>layout[p]>133,occupied=()=>true;
  ${source}
  return {instances,modules,ids,architecture,authored};`)(layout,files.map(m=>m.toString('base64')),cityParts);
}

test('round towers keep their trim without changing the perimeter or emitting a curtain',()=>{
 const tiles=new Uint16Array(10102);
 for(const z of [0,10000]){
  tiles.set([114,115,0,114],z);
  tiles.set([116,117],z+100);
 }
 const {modules}=assemble(tiles);
 for(const [p,level] of [[10101,'lower'],[20101,'top']]){
  const corner=modules.get(p+3).shape;
  assert.equal(corner.vertices.length,48*parts.get(`wall-bent-outer-${level}`).length);
  assert.equal(Boolean(corner.wall),level==='top');
  for(const offset of [0,1,100,101]){
   const tower=modules.get(p+offset).shape;
   assert.equal(tower.vertices.length,48*parts.get(`round-tower-${level}`).length);
   assert.equal(tower.wall,undefined);
  }
 }
});

test('the City files hold no pictures',()=>{
 assert.ok(files.includes('city-slums.glb'));
 for(const file of models){
  const json=JSON.parse(file.subarray(20,20+file.readUInt32LE(12)));
  assert.equal(json.images,undefined);
  assert.equal(json.textures,undefined);
  assert.equal(json.buffers.length,1);
  assert.equal(json.buffers[0].uri,undefined);
 }
});

// Only change the JSON chunk. The BIN chunk holds no imagery.
function variant(edit){
 const data=models[files.indexOf('city-slums.glb')],end=20+data.readUInt32LE(12);
 const json=JSON.parse(data.subarray(20,end));
 edit(json);
 const text=JSON.stringify(json),header=Buffer.from(data.subarray(0,20));
 const body=Buffer.from(text.padEnd(4*Math.ceil(text.length/4)));
 header.writeUInt32LE(20+body.length+data.length-end,8);
 header.writeUInt32LE(body.length,12);
 return Buffer.concat([header,body,data.subarray(end)]);
}

test('a missing paint, missing UVs or embedded art is an error',()=>{
 assert.throws(()=>cityParts([variant(j=>delete j.materials[0].name)]),TypeError);
 for(const paint of ['tile-197','Tile','ink-256'])
  assert.throws(()=>cityParts([variant(j=>j.materials[0].name=paint)]),/has the material/);
 assert.throws(()=>cityParts([variant(j=>delete j.meshes[0].primitives[0].attributes.TEXCOORD_0)]),/TEXCOORD_0/);
 assert.throws(()=>cityParts([variant(j=>{
  const {TEXCOORD_0}=j.meshes[0].primitives[0].attributes;
  j.accessors[TEXCOORD_0].count--;
 })]),/one UV per vertex/);
 for(const key of ['images','textures'])
  assert.throws(()=>cityParts([variant(j=>j[key]=[])]),/images or textures/);
});

test('face light uses the first corner’s grey divided by alpha',()=>{
 const data=variant(()=>{});
 const size=data.readUInt32LE(12),j=JSON.parse(data.subarray(20,20+size));
 const color=j.accessors[j.meshes[0].primitives[0].attributes.COLOR_0];
 const start=28+size+j.bufferViews[color.bufferView].byteOffset+(color.byteOffset??0);
 for(let i=0;i<3;i++)data.writeUInt16LE(60000,start+i*2);
 data.writeUInt16LE(40000,start+6);
 assert.equal(cityParts([data]).get('fortress-197')[0].light,1.5);
});

test('named pictures resolve at placement, with no fallback to an ink',()=>{
 const data=variant(j=>j.materials.find(m=>m.name==='tile').name='front');
 const {authored}=assemble([],models.map((m,i)=>files[i]==='city-slums.glb'?data:m));
 assert.throws(()=>authored('fortress-197'),/needs the picture front/);
 const v=authored('fortress-197',{front:(u,w)=>[100+u,200+w]}).vertices;
 assert.deepEqual(v.slice(4,8),[131.5,246.75,0,0]);
});

test('fortresses retain their cell, bounds, projected sprite and cladding',()=>{
 const scene=assemble([...fortress.keys()]);
 assert.equal(scene.instances.length,fortress.size);
 let p=10101;
 for(const [t,[count,painted]] of fortress){
  const name='fortress-'+t,quads=parts.get(name);
  assert.equal(quads?.length,count,name);
  assert.equal(quads.filter(q=>q.uv).length,painted,name);
  const item=scene.modules.get(p);
  assert.ok(scene.architecture.has(p));
  assert.deepEqual([item.x,item.y,item.z,item.k],[32*(p%100)+16,48,16,0]);
  const v=item.shape.vertices;
  assert.equal(v.length,count*48);
  assert.ok(scene.ids.has(t));
  for(let axis=0;axis<3;axis++){
   const values=v.filter((_,i)=>i%8===axis);
   assert.equal(Math.min(...values),axis===2?0:-16,name);
   assert.equal(Math.max(...values),16,name);
  }
  for(const [i,q] of quads.entries()){
   for(const [j,offset] of [0,8,16,40].entries()){
    const at=48*i+offset;
    assert.deepEqual(v.slice(at,at+3),q.corners[j]);
    if(!q.uv)continue;
    assert.equal(q.picture,'tile');
    const [u,w]=q.uv[j];
    assert.ok(u>=0&&u<=64&&w>=0&&w<=48);
    assert.deepEqual(v.slice(at+4,at+8),[8+80*(t%32)+u,8+64*(t>>5)+w,0,0]);
   }
  }
  p++;
 }
 assert.throws(()=>scene.authored('missing-part'),/missing-part/);
});

test('a node named after a part stands in its place, without a list',()=>{
 const data=variant(j=>j.nodes.find(n=>n.name==='fortress-197').name='tile-600');
 const {modules,authored}=assemble([600,601],models.map((m,i)=>files[i]==='city-slums.glb'?data:m));
 assert.equal(modules.get(10101).shape.vertices.length,parts.get('fortress-197').length*48);
 assert.ok(!modules.has(10102));
 assert.throws(()=>authored('tile-600'),/needs the picture tile/);
});

test('gallery strips still reach the dusk pane marker in profile order',()=>{
 const source=read('renderer.js').match(/function galleryWindows\(v\)\{[\s\S]*?\n\}/)[0];
 const mark=Function('sites',source+';return galleryWindows')(null);
 // Middle and plinth, curved and straight. Roof caps have no panes.
 const {instances}=assemble([916,917,921,922,911]);
 assert.equal(instances.length,5);
 const marked=instances.map(({shape})=>{
  const vertices=new Float32Array(shape.vertices);
  mark(vertices);
  return vertices.filter((n,i)=>i%8===6&&n<0).length;
 });
 assert.deepEqual(marked,[22*12,12,22*6,6,0]);
});

test('the evening light still finds the tubes, their junctions and the transfer towers',()=>{
 const source=read('renderer.js').match(/function tubeMaterial\(v\)\{[\s\S]*?\n\}/)[0];
 const mark=Function('sites',source+';return tubeMaterial')(null);
 const shape=(...names)=>new Float32Array(names.flatMap(name=>parts.get(name))
  .flatMap(({corners})=>[0,1,2,0,2,3].flatMap(i=>[...corners[i],1,0,0,0,0])));
 for(const name of ['tube-ns','tube-ew'])assert.equal(mark(shape(name)),-1,name);
 for(const end of ['arm','sill'])assert.equal(mark(shape('tube-junction',`tube-${end}-n`,'tube-cap')),-2,end);
 assert.equal(mark(shape('tower','tower-dock-e')),-3);
 for(const name of parts.keys())if(!/^(tube|tower)/.test(name))assert.equal(mark(shape(name)),0,name);
});

test('every tile finds its parts, and each storey has a body',()=>{
 // One of each tile, too far apart to join. A missing node throws.
 const tiles=Array(9000).fill(0);
 for(let t=1;t<960;t++)tiles[300*Math.floor(t/32)+3*(t%32)]=t;
 const scene=assemble(tiles);
 for(const [name,quads] of parts){
  const t=+name.match(/^(?:office|fortress|slum|tile)-(\d+)$/)?.[1];
  if(!t)continue;
  assert.ok(scene.modules.has(10101+300*Math.floor(t/32)+3*(t%32)),name+' is not placed');
  const [x,y,z]=[0,1,2].map(axis=>{
   const at=quads.flatMap(q=>q.corners.map(c=>c[axis]));
   return [Math.min(...at),Math.max(...at)];
  });
  for(const [low,high] of [x,y])assert.ok(low>=-24&&high<=24&&high-low>=12,`${name} is ${low} to ${high} wide`);
  assert.ok(z[0]>=0&&z[1]<=32&&z[1]-z[0]>=4,`${name} is ${z} high`);
 }
});

test('native and web agree on every face of every part',{skip:!process.env.CITY_PARTS_TEST},()=>{
 const input=[];
 for(const [name,quads] of parts){
  input.push(name,quads.length);
  for(const q of quads){
   input.push(q.ink??-1,q.picture??'-',q.light);
   for(let i=0;i<4;i++)input.push(...q.corners[i],...q.uv?.[i]??[0,0]);
  }
 }
 const result=spawnSync(process.env.CITY_PARTS_TEST,['--compare-parts'],{input:input.join(' '),encoding:'utf8'});
 if(result.error)throw result.error;
 assert.equal(result.status,0,result.stderr);
});

const cmake=!spawnSync('cmake',['--version']).error;
test('extra data in a City model does not move what the game reads',{skip:!cmake},()=>{
 const folder=mkdtempSync(join(tmpdir(),'city-models-'));
 // A few faces are enough, and keep CMake quick.
 const few=j=>j.nodes.length=2;
 const header=(name,edit)=>{
  writeFileSync(join(folder,name+'.glb'),variant(edit));
  const out=join(folder,name+'.h');
  const run=spawnSync('cmake',['-DOUTPUT='+out,'-DMODELS='+join(folder,name+'.glb'),'-P',
   new URL('../../cmake/CityModels.cmake',import.meta.url).pathname],{encoding:'utf8'});
  assert.equal(run.status,0,run.stderr);
  return readFileSync(out,'utf8');
 };
 try{
  const plain=header('plain',few);
  for(const key of ['bufferViews','accessors'])
   assert.ok(header(key,j=>{few(j);for(const o of j[key])o.extras={note:'x'}})===plain,key);
  assert.ok(header('primitives',j=>{few(j);for(const m of j.meshes)for(const p of m.primitives)p.extras={}})===plain,'primitives');
 }finally{rmSync(folder,{recursive:true})}
});

test('the flutes of both lift shafts keep their width all round',()=>{
 // The lining goes from z 15 down to 0. Its paint once stretched to a blur on the sides.
 // Only the wall itself, not the lip: its texels are clear between these two rows.
 for(const [name,top,bottom] of [['shaft-13',9,21],['shaft-177',11,21]]){
  const lining=parts.get(name).filter(q=>q.picture==='tile'&&q.corners[0][2]===15);
  assert.equal(lining.length,32,name);
  for(const {uv} of lining){
   assert.ok(Math.abs(Math.abs(uv[1][0]-uv[0][0])-19.4/8)<.001,name);
   assert.ok(uv.every(([u,v])=>u>12&&u<52&&v>top&&v<bottom),name);
  }
 }
});

test('the posts of a scaffold meet those of the storeys above and below',()=>{
 const all=parts.get('scaffold-211').flatMap(q=>q.corners),at=z=>new Set(all.filter(p=>p[2]===z&&
  Math.abs(Math.abs(p[0])-11)<.8&&Math.abs(Math.abs(p[1])-11)<.8).map(p=>`${p[0]} ${p[1]}`));
 const post=[-11.78,-10.22,10.22,11.78],near=(a,b)=>Math.abs(a-b)<.001;
 for(const z of [0,16])for(const x of post)for(const y of post)
  assert.ok([...at(z)].some(p=>{const [a,b]=p.split(' ');return near(+a,x)&&near(+b,y)}),`no post at ${x}, ${y}, ${z}`);
 assert.ok(all.every(p=>p[2]>=0));
});

test('the catwalks take their paint from inside their sprites',()=>{
 // Across the slant of the walk: the floor, then the parapet in front of it. Past the outline
 // the picture is empty, and part 210 once had black corners from there.
 for(const [name,side] of [['catwalk-209',-1],['catwalk-210',1]]){
  const painted=parts.get(name).filter(q=>q.uv);
  assert.equal(painted.length,6,name);
  for(const {uv,corners} of painted){
   const floor=corners.every(p=>Math.abs(p[2]-1.5)<.001);
   const [low,high]=side<0?floor?[7.3,13.8]:[16.4,19.5]:floor?[38.4,45.2]:[46.5,49.8];
   for(const [u,v] of uv){
    assert.ok(u>=8&&u<=55&&v>=14&&v<=41,`${name} ${u} ${v}`);
    const across=v+side*u/2;
    assert.ok(across>=low&&across<=high,`${name} ${across}`);
   }
  }
 }
});

test('a catwalk goes on in the next tile and keeps the width of its floor',()=>{
 for(const [name,run,middle] of [['catwalk-209',0,-2],['catwalk-210',1,-2.5]]){
  const width=5.45,quads=parts.get(name).map(q=>({...q,corners:q.corners.map(p=>p.map((c,i)=>i===1-run?c-middle:c))})),all=quads.flatMap(q=>q.corners);
  const ends=[-16,16].map(u=>[...new Set(all.filter(p=>p[run]===u).map(p=>`${Math.abs(p[1-run])} ${p[2]}`))].sort());
  assert.ok(ends[0].length>=5,name);
  assert.deepEqual(ends[0],ends[1]);
  // The posts stand half outside, as thick as before.
  for(const p of all)assert.ok(Math.abs(p[1-run])<=width+.421&&Math.abs(p[run])<=16.021&&p[2]>=.799&&p[2]<=9.001,`${name} ${p}`);
  // Solid from the bottom to the rail on both sides.
  for(const v of [-width,width])
   assert.ok(quads.some(q=>q.uv&&q.corners.every(p=>Math.abs(p[1-run]-v)<.001)&&q.corners.some(p=>p[2]<.801)),`${name} is open at ${v}`);
  // Only the floor, the posts and the underside may cover the middle of a unit: that is where the
  // height map and the light grid sample the shape.
  for(const {corners} of quads){
   if(Math.max(...corners.map(p=>p[2]))-Math.min(...corners.map(p=>p[2]))>.01||[.8,1.5,9].includes(Math.round(corners[0][2]*1000)/1000))continue;
   const spans=[0,1].map(k=>corners.map(p=>p[k]+(k===1-run?middle:0))).map(v=>Math.floor(Math.max(...v)+.5)-Math.floor(Math.min(...v)+.5));
   assert.ok(spans.includes(0),`${name} has a wide top at ${corners[0]}`);
  }
 }
});
