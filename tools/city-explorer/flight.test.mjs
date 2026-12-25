import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import test from 'node:test';
import {gunzipSync} from 'node:zlib';

const source=name=>readFileSync(new URL(name,import.meta.url),'utf8');
const {flightSpace,encounter}=Function(source('physics.js')+'\nreturn {flightSpace,encounter}')();
const point=(x,y,z)=>({x,y,z});

test('Novice: the thin wall at y=1392 stops the pilot even without a roof sample',()=>{
 const data=gunzipSync(readFileSync(new URL('scenes/city-1.bin',import.meta.url)));
 const space=Function('buffer','flightSpace',source('decode.js')+`
  const {instances}=decodeScene(buffer),sharedShapes=true;
  const turnXY=(x,y,k)=>[[x,y],[-y,x],[-x,-y],[y,-x]][k];
  ${source('geometry.js')}
  return flightSpace(instances,worldVertices,[],[]);
 `)(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),flightSpace);
 const sim=encounter(new Uint8Array(3200*3200),[60,57],()=>.5,space),v=sim.bike;
 Object.assign(v,point(1529+1/3,1417,108));
 sim.advance(1,{v,angle:v.angle,forward:1,turn:0,up:0},true);
 assert(v.y>=1397&&v.y<1397.4);
 assert(!space(point(v.x,1417,108),point(v.x,1382,108),5));
 assert(space(v,point(v.x,1417,108),5));
});

test('a rebuilt opening replaces the old voxel face; a remaining corner still clips the hull',()=>{
 const face=[50,55,5,2+8*4,0,24+64*16,1,0];
 const crosses=(faces,x,z)=>flightSpace([],null,faces,[])(point(x,1800,z),point(x,1700,z),5);
 assert(!crosses(face,1616,88));
 assert(!crosses(face,1627,99));
 assert(crosses(face,1628,100));
 face[2]+=16;
 assert(crosses(face,1616,88));
});

test('Toronto: cross the boundary under a raised deck, but not through it or the terrain',()=>{
 const deck={part:'deck',low:[-60,100,40],high:[-20,140,40],origin:[1600,1600,16],scale:.25,
  positions:Int16Array.of(-6640,-6000,96,-6480,-6000,96,-6480,-5840,96,-6640,-5840,96),indices:Uint32Array.of(0,1,2,0,3,2)};
 const space=flightSpace([],null,[],[deck]);
 const across=z=>space(point(50,120,z),point(-100,120,z),5);
 assert(across(32));
 assert(!across(33));
 assert(across(46));
 assert(!across(20));
 assert(space(point(50,120,30),point(50,120,19),5));
 assert(!space(point(50,120,30),point(50,120,18),5));
 assert(!space(point(-40,120,80),point(-40,120,24),5));
 assert(!space(point(-40,120,24),point(-40,120,80),5));
 // A vehicle on the opposite edge one row north used to reserve tile -1.
 function fly(scenery,z){
  const start=Function('scenery','const instances=[],rectangles=[],worldVertices=null;'+source('physics.js')+'\nreturn encounter')(scenery);
  const sim=start(new Uint8Array(3200*3200),[50,50],()=>.5),v=sim.bike;
  Object.assign(sim.valk,point(3180,88,z));
  Object.assign(v,point(10,120,z),{angle:0});
  sim.advance(1,{v,angle:0,forward:1,turn:0,up:0},true);
  return v.x;
 }
 assert(Math.abs(fly({solids:[deck]},32)+46)<1e-7);
 assert(fly({solids:[deck]},40)>=-15);
 assert(fly(null,32)>=5);
});

test('a running flight picks up late ruins and drops them when the map changes',async()=>{
 const viewer=Function(`
  let scenery=null;
  const instances=[],rectangles=[],worldVertices=null;
  ${source('physics.js')}
  return {encounter,load:land=>{scenery=land}};
 `)();
 const sim=viewer.encounter(new Uint8Array(3200*3200),[50,50],()=>.5),v=sim.bike;
 const wall=x=>({solids:[{part:'ruin',low:[x,100,32],high:[x,140,72],origin:[1600,1600,16],scale:.25,
  positions:Int16Array.of(4*x-6400,-6000,64,4*x-6400,-5840,64,4*x-6400,-5920,224),indices:Uint32Array.of(0,1,2)}]});
 Object.assign(v,point(120,120,48),{angle:0});
 const fly=seconds=>sim.advance(seconds,{v,angle:0,forward:1,turn:0,up:0},true);
 fly(.25);
 assert(Math.abs(v.x-106)<1e-7);
 // The Valkyrie planned its leg before the new wall existed.
 Object.assign(sim.valk,point(50,120,48),{goal:point(130,120,48)});
 await Promise.resolve(wall(90)).then(viewer.load);
 fly(1);
 assert.equal(sim.valk.goal,null);
 assert(v.x>=95&&v.x<95.4);
 Object.assign(sim.valk,point(1616,1712,88));
 viewer.load(wall(60));
 fly(1);
 assert(v.x>=65&&v.x<65.4);
 viewer.load(null);
 fly(2);
 assert(v.x>=5&&v.x<5.4);
});

test('a pilot below the land when Toronto arrives can still climb out, but not dive or slide',()=>{
 // Before the ruins load, bare land has no ground and the hull may go down to 0.
 const speck={part:'ruin',low:[-6000,-6000,16],high:[-5990,-5990,20],origin:[1600,1600,16],scale:.25,
  positions:Int16Array.of(-30400,-30400,0,-30360,-30400,0,-30400,-30360,16),indices:Uint32Array.of(0,1,2)};
 const viewer=Function(`
  let scenery=null;
  const instances=[],rectangles=[],worldVertices=null;
  ${source('physics.js')}
  return {encounter,load:land=>{scenery=land}};
 `)();
 const sim=viewer.encounter(new Uint8Array(3200*3200),[50,50],()=>.5),v=sim.bike;
 Object.assign(v,point(976,144,20),{angle:0});
 const fly=(forward,up)=>sim.advance(1,{v,angle:0,forward,turn:0,up},true);
 fly(0,-1);
 assert(v.z>=5&&v.z<5.4);
 viewer.load({solids:[speck]});
 const {x,z}=v;
 fly(0,-1);fly(1,0);
 assert.deepEqual([v.x,v.z],[x,z]);
 fly(0,1);
 assert(v.z>z+50,`stuck at ${v.z}`);
 // Once out, the land holds again: 14 plus the hull.
 for(let i=0;i<3;i++)fly(0,-1);
 assert(v.z>=19&&v.z<19.4);
 // From a legal height, a shallow climb may not cut the higher land outside.
 const space=flightSpace([],null,[],[speck]);
 assert(space(point(8,120,19.5),point(8,120,20),5));
 assert(!space(point(8,120,19.5),point(2,120,20),5));
});
