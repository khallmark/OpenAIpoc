import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import test from 'node:test';

const source=readFileSync(new URL('portals.js',import.meta.url),'utf8');
const {portalFrame,projectPortals}=Function(source+'\nreturn {portalFrame,projectPortals}')();

test('seeking and wrapping preserve the gate and its light',()=>{
 const gates=[[2320,816,136],[2384,752,136]];
 const first=portalFrame(.125,gates,[]);
 portalFrame(7,gates,[{gate:gates[0],age:0,radius:22,direction:1}]);
 assert.deepEqual(portalFrame(120000.125,gates,[]),first);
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

test('projection keeps a partially visible rim and draws the far gate first',()=>{
 const gates=portalFrame(0,[[12,0,0],[-8,110,0],[0,129,0]],[]);
 const projected=projectPortals(gates,[0,0,0],[1,0,.5,Math.SQRT1_2],[.01,.02]);
 assert.deepEqual(projected.map(g=>g.origin),[[-1.1,.08],[0,-.12]]);
 assert.ok(projected[0].depth<projected[1].depth);
});
