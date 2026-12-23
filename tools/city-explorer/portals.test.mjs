import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import test from 'node:test';

const source=readFileSync(new URL('portals.js',import.meta.url),'utf8');
const {portalFrame,portalShip,projectPortals}=Function(source+'\nreturn {portalFrame,portalShip,projectPortals}')();

test('seeking and wrapping preserve the gate and its light',()=>{
 const gates=[[2320,816,136],[2384,752,136]];
 const first=portalFrame(.125,gates,[]);
 portalFrame(7,gates,[{gate:gates[0],age:0,radius:22,direction:1}]);
 assert.deepEqual(portalFrame(128000.125,gates,[]),first);
 assert.deepEqual(portalFrame(.125,[],[]),[]);
});

test('simultaneous crossings follow position, direction and age',()=>{
 const gate=[20,10,5],other=[20,10,6];
 const out={gate:[...gate],age:.125,radius:6,direction:1};
 const [a,b]=portalFrame(0,[other,gate],[out,{...out,direction:-1,radius:18},
  {...out,age:-.01},{...out,age:.5}]);
 assert.deepEqual(a.waves,[]);
 assert.deepEqual(b.waves,[[.25,.375],[.75,.75]]);
 assert.ok(b.light.intensity>a.light.intensity);
});

test('a crossing flashes at once, holds its bubble and leaves the gate bare',()=>{
 const gate=[20,10,5],at=(age,direction=1)=>portalFrame(3,[gate],[{gate,age,direction,radius:18}])[0];
 const bare=portalFrame(3,[gate],[])[0];
 assert.deepEqual([bare.flash,bare.open],[0,0]);
 for(const direction of [1,-1]){
  assert.equal(at(0,direction).flash,1);
  assert.deepEqual([at(1.9,direction).flash,at(1.9,direction).open],[0,1]);
 }
 assert.ok(at(2.7).open>0&&at(2.7).open<.1);
 for(const age of [-.01,2.8])assert.deepEqual(at(age),bare);
});

test('a ship is small at the gate, only grows and never backs up',()=>{
 let last=portalShip(0);
 assert.ok(last.size>0&&last.size<.2);
 for(let away=.1;away<4;away+=.1){
  const next=portalShip(away);
  assert.ok(next.size>=last.size&&next.size<=1&&next.flown>last.flown);
  last=next;
 }
 assert.equal(last.size,1);
});

test('projection keeps a partially visible rim and draws the far gate first',()=>{
 const gates=portalFrame(0,[[12,0,0],[-8,110,0],[0,129,0]],[]);
 const projected=projectPortals(gates,[0,0,0],[1,0,.5,Math.SQRT1_2],[.01,.02]);
 assert.deepEqual(projected.map(g=>g.origin),[[-1.1,.08],[0,-.12]]);
 assert.ok(projected[0].depth<projected[1].depth);
});
