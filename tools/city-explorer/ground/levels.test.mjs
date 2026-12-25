// node --test ground/levels.test.mjs
// Levels of detail of the library models on the maps, with a level made up here.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import {loadModels, modelOf} from './library.js';
import {bindings, bodyOf, inks, objects, piecesOf, propModels} from './props.js';

const id='autotrans', object=objects.find(o=>o.model===id), file=readFileSync(new URL(`../models/glb/${id}.glb`,import.meta.url));
// The file with one more level, as models/levels.py describes, that keeps only the
// first triangle of each material.
function firsts() {
    const size=file.readUInt32LE(12), doc=JSON.parse(file.subarray(20,20+size)), rest=file.subarray(20+size);
    const own=doc.nodes.length, made=doc.scenes[0].extras.openapoc.levels;
    for (const node of doc.nodes.slice(0,made?.own.nodes ?? own)) if (node.mesh!==undefined) {
        const primitives=doc.meshes[node.mesh].primitives.map(p=>({...p,indices:doc.accessors.push({...doc.accessors[p.indices],count:3})-1}));
        node.extensions={MSFT_lod:{ids:[doc.nodes.push({mesh:doc.meshes.push({primitives})-1})-1]}};
    }
    doc.scenes[0].extras.openapoc.levels={errors:[.1]};
    const text=Buffer.from(JSON.stringify(doc)), padded=Buffer.concat([text,Buffer.alloc(-text.length&3,32)]), head=Buffer.from(file.subarray(0,20));
    head.writeUInt32LE(padded.length,12);
    return new Uint8Array(Buffer.concat([head,padded,rest])).buffer;
}
const load=()=>loadModels([id],inks,{get:firsts,pictures:false});

test('a simpler level leaves the full one alone and fits its tiles', async () => {
    await load();
    const tiles=piecesOf(object), full=tiles.map(parts=>parts.map(({data})=>data));
    assert(full.flat(2).length>1e5);
    for (const [still] of tiles) {
        assert.equal(still.levels?.length ?? 0,still.data.length ? 1 : 0);
        for (const {data,error} of still.levels ?? []) {
            assert.equal(error,.1*object.family.scale,'an enlarged model has larger errors');
            assert(data.length>=24 && data.length<=still.data.length,'an empty tile would get its old sprite back');
        }
    }
});

test('the tiles of an object change level together', () => {
    const atlas={width:1024,pixels:new Uint8Array(1024*1024*4)}, index=new Map(bindings('22','enhanced').map(([i,tag])=>[tag,i]));
    const model=propModels({set:{id:'22'},vertices:new Float32Array(8),atlas},'enhanced');
    const instances=new Uint16Array(object.tiles.flatMap(({tag,origin})=>[...origin,index.get(tag)<<3|3])), size=object.span;
    const batches=object.tiles.map(({origin:[,,z]},i)=>({z,offset:i*8,copies:1,start:0,count:0}));
    const drawn=model.scene({size,instances,batches}).batches.filter(b=>b.held);
    assert(drawn.length>1);
    assert.equal(new Set(drawn.map(b=>b.held)).size,1);
    for (const {start,count,levels} of drawn) assert.deepEqual([levels[0].start,levels[0].count],[start,count]);
});

test('a level keeps the parts that stand outside the tiles', async () => {
    const id='strut-robot', object=objects.find(o=>o.model===id), file=readFileSync(new URL(`../models/glb/${id}.glb`,import.meta.url));
    await loadModels([id],inks,{get:()=>new Uint8Array(file).buffer,pictures:false});
    modelOf(id).levels=[{error:.1,faces:modelOf(id).faces}];
    for (const [{data,levels}] of piecesOf(object)) assert.equal(levels?.[0].data.length ?? 0,data.length);
});

test('the blades of a fan turn about their hub, whichever way it faces', async () => {
    const id='desk-drawer-fan', file=readFileSync(new URL(`../models/glb/${id}.glb`,import.meta.url));
    await loadModels([id],inks,{get:()=>new Uint8Array(file).buffer,pictures:false});
    for (const yaw of [0,90,180,270]) {
        const blades=bodyOf({model:id,family:{},span:[1,1,1],yaw}).faces.filter(f=>f.moves==='spin'), {pivot,axis:[a,b,c]}=blades[0].spin;
        // A quarter turn puts each of the four blades where the next one was. The
        // renderer turns in real space, where a unit of height is 1.633 across.
        const spots=blades.flatMap(f=>f.corners.map(({at})=>at.map((v,k)=>(v-pivot[k])*(k===2 ? 1.633 : 1))));
        for (const [x,y,z] of spots.filter(s=>Math.hypot(...s)>1)) {
            const along=a*x+b*y+c*z, next=[b*z-c*y+a*along,c*x-a*z+b*along,a*y-b*x+c*along];
            assert(spots.some(s=>Math.hypot(...s.map((v,k)=>v-next[k]))<.03),`${yaw}: a blade leaves its cage`);
        }
    }
});
