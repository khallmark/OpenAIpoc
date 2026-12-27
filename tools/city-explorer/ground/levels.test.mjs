// node --test ground/levels.test.mjs
// Levels of detail of the library models on the maps, with a level made up here.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import {gunzipSync} from 'node:zlib';
import {decode} from './decode.js';
import {loadModels, modelOf} from './library.js';
import {allModels, bindings, bodyOf, fences, filesOf, inks, modelsOf, objects, piecesOf, propModels, repaints} from './props.js';
import {vehicleMeshes, vehicleTiles} from './props/enhanced/parked-vehicles.js';
import {repairSlopes} from './slopes.mjs';

const id='autotrans-store', object=objects.find(o=>o.model===id), file=readFileSync(new URL(`../models/glb/${id}.glb`,import.meta.url));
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
const plain=name=>new Uint8Array(readFileSync(new URL(`../models/glb/${name}.glb`,import.meta.url))).buffer;
// The bed in the Autotrans is a file of its own, and has no simpler level.
const bed='autotrans-bed';
// Pictures as large as the real ones stand in for them, which a test cannot decode.
async function load() {
    await loadModels(filesOf(object),inks,{get:name=>name===id ? firsts() : plain(name),pictures:false});
    for (const [name,size] of [[id,1024],[bed,512]]) modelOf(name).coat={size,color:new Uint8Array(4*size*size),form:new Uint8Array(4*size*size)};
}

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

// Triangles of a tile's still part whose corners all pass `test`, given a corner's
// place and its two numbers on a picture.
const count=(part,test)=>{
    let n=0;
    for (let f=0;f<part.data.length/24;f++) if ([0,1,2].every(k=>test(part.data.slice(f*24+k*8,f*24+k*8+3),part.coat.slice(f*6+k*2,f*6+k*2+2)))) n++;
    return n;
};
const area=faces=>faces.reduce((sum,{corners:[a,b,c]})=>{
    const [u,v]=[b,c].map(p=>[0,1,2].map(k=>(p.at[k]-a.at[k])*(k===2 ? 1.633 : 1)));
    return sum+Math.hypot(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])/2;
},0);

test('a second file stands in the same place as the model of its object', () => {
    assert.deepEqual(filesOf(object),[id,bed]);
    assert(modelsOf('22ARMS').includes(bed) && allModels().includes(bed),'the page and the game would not load the bed');
    assert(!modelsOf('02POLICE').includes(bed));
    const tray=bodyOf({...object,...object.also[0]}), tiles=piecesOf(object);
    // The bed is drawn in map units and the hull in its own, so each keeps its scale.
    const reach=k=>[Math.min,Math.max].map(pick=>pick(...tray.faces.flatMap(f=>f.corners.map(c=>c.at[k]))));
    assert.deepEqual([0,1,2].map(reach).flat().map(v=>Math.round(v*100)/100),[15.35,80.65,28.75,123.45,9,20.9]);
    // The closed hull tapers upward and must hide the whole bed. From a corner that is
    // inside it, a ray to any side or straight up meets a face of the hull.
    const hull=bodyOf(object).faces.map(({corners})=>corners.map(({at})=>at));
    const minus=(p,q)=>p.map((v,k)=>v-q[k]), dot=(p,q)=>p[0]*q[0]+p[1]*q[1]+p[2]*q[2];
    const cross=(p,q)=>[p[1]*q[2]-p[2]*q[1],p[2]*q[0]-p[0]*q[2],p[0]*q[1]-p[1]*q[0]];
    const covered=(from,way)=>hull.some(([p,q,r])=>{
        const one=minus(q,p), two=minus(r,p), side=cross(way,two), size=dot(one,side);
        if (Math.abs(size)<1e-9) return false;
        const start=minus(from,p), u=dot(start,side)/size, turned=cross(start,one), v=dot(way,turned)/size;
        return u>=0 && v>=0 && u+v<=1 && dot(two,turned)/size>1e-6;
    });
    // Off the axes a little, so that no ray runs along the edge between two faces.
    const ways=[[-1,.013,.007],[1,.013,.007],[.011,-1,.007],[.011,1,.007],[.011,.013,1]];
    const corners=new Map(tray.faces.flatMap(f=>f.corners.map(({at})=>[at.map(v=>v.toFixed(3)).join(),[...at]])));
    const outside=[...corners].filter(([,at])=>!ways.every(way=>covered(at,way))).map(([name])=>name);
    assert.deepEqual(outside,[],'the bed sticks out through the closed hull');
    // One still part a tile holds both files, so a tile that breaks takes its piece of
    // each and leaves the other tiles alone. The second file's corners are 2 higher.
    const second=(at,[u,v])=>u>=0 && v>=1.5 && v<=3, first=(at,[u,v])=>u>=0 && v>=-.5 && v<1.5;
    let both=0, bedArea=0;
    for (const [i,[still,...moving]] of tiles.entries()) {
        // The deck lies in rows 1 to 5 of the lower storey. Only the rim reaches the upper one.
        const [x,y,z]=object.tiles[i].origin, inside=y>=1 && y<=5 && (!z || x%3===0 || y%4===1);
        assert.deepEqual([still.model,still.also,moving.length],[id,[bed],0]);
        assert.equal(count(still,second)>0,inside,`tile ${[x,y,z]} ${inside ? 'has lost' : 'has gained'} a piece of the bed`);
        if (count(still,second) && count(still,first)) both++;
        for (let f=0;f<still.data.length/24;f++) if (second(null,still.coat.slice(f*6,f*6+2))) {
            const corners=[0,1,2].map(k=>({at:[...still.data.slice(f*24+k*8,f*24+k*8+3)]}));
            for (const {at} of corners) assert(at[0]>=0 && at[0]<=24 && at[1]>=0 && at[1]<=24 && at[2]>=0 && at[2]<=20,'the bed leaves its tile');
            bedArea+=area([{corners}]);
        }
    }
    assert(both>=20,'the hull and the bed share their tiles');
    assert(Math.abs(bedArea/area(tray.faces)-1)<1e-6,'the tiles hold all of the bed, once');
    // Each file's corners land on its own picture.
    const atlas={width:1024,pixels:new Uint8Array(1024*1024*4)};
    const {coat,coats}=propModels({set:{id:'22ARMS'},vertices:new Float32Array(8),atlas},'enhanced');
    const [a,b]=[id,bed].map(name=>coats.spots.get(name)), seen=new Map([[a,0],[b,0]]);
    // The simpler level is stored too, and holds the whole bed again.
    const stored=tiles.flatMap(([still])=>[still,...still.levels ?? []]);
    assert(a && b && (a.layer!==b.layer || a.x!==b.x || a.y!==b.y));
    for (let i=0;i<coat.length;i+=2) {
        const layer=(coat[i]>>12|coat[i+1]>>12<<4)-1, [u,v]=[coat[i],coat[i+1]].map(n=>(n&4095)/4095*coats.side);
        const spot=[a,b].find(s=>s.layer===layer && u>=s.x-.5 && u<=s.x+s.size+.5 && v>=s.y-.5 && v<=s.y+s.size+.5);
        if (spot) seen.set(spot,seen.get(spot)+1);
    }
    assert.equal(seen.get(a),3*stored.reduce((n,part)=>n+count(part,first),0),'corners of the hull are off its picture');
    assert.equal(seen.get(b),3*stored.reduce((n,part)=>n+count(part,second),0),'corners of the bed are off its picture');
    assert(seen.get(b)>=3*tray.faces.length);
});

test('an object waits unseen until all of its files have loaded', async () => {
    await loadModels([id],inks,{get:plain,pictures:false});
    const atlas={width:1024,pixels:new Uint8Array(1024*1024*4)}, index=new Map(bindings('22','enhanced').map(([i,tag])=>[tag,i]));
    const model=propModels({set:{id:'22'},vertices:new Float32Array(8),atlas},'enhanced');
    const instances=new Uint16Array(object.tiles.flatMap(({tag,origin})=>[...origin,index.get(tag)<<3|3]));
    const batches=object.tiles.map(({origin:[,,z]},i)=>({z,offset:i*8,copies:1,start:7,count:7}));
    const {batches:drawn,empty}=model.scene({size:object.span,instances,batches});
    assert.deepEqual([drawn.length,empty.length],[0,object.tiles.length],'half an Autotrans is drawn, or its old sprites');
});

test('a level keeps the parts that stand outside the tiles', async () => {
    const id='strut-robot', object=objects.find(o=>o.model===id), file=readFileSync(new URL(`../models/glb/${id}.glb`,import.meta.url));
    await loadModels([id],inks,{get:()=>new Uint8Array(file).buffer,pictures:false});
    modelOf(id).levels=[{error:.1,faces:modelOf(id).faces}];
    for (const [{data,levels}] of piecesOf(object)) assert.equal(levels?.[0].data.length ?? 0,data.length);
});

test('a part of a larger model may rise over its storey', async () => {
    // A full scale of a UFO's hull has to cover the top of the wall in its own tile.
    const id='ufo-hull-transporter', file=readFileSync(new URL(`../models/glb/${id}.glb`,import.meta.url));
    await loadModels([id],inks,{get:()=>new Uint8Array(file).buffer,pictures:false});
    const [[{data}]]=piecesOf(objects.find(o=>o.tiles[0].tag==='51F1'));
    assert(Math.max(...data.filter((_,i)=>i%8===2))>20);
});

test('walls, fan shafts and ramps are drawn by their models alone in the reduced maps', async () => {
    // For each building: walls replaced by models, tiles of a fan storey, tiles of a lid and halves of a ramp.
    for (const [set,...expected] of [['02',1227,0,0,0],['08',536,0,0,0],['12',0,0,0,240],['32',2076,2199,524,0]]) {
        const read=raw=>decode(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength));
        const raw=gunzipSync(readFileSync(new URL(`../scenes/ground-${set}.bin`,import.meta.url)));
        // The site publishes the maps with their slopes repaired.
        const repaired=repairSlopes(raw,read(raw)), pack=read(repaired ? gunzipSync(repaired) : raw);
        await loadModels(modelsOf(set),inks,{pictures:false,
            get:id=>new Uint8Array(readFileSync(new URL(`../models/glb/${id}.glb`,import.meta.url))).buffer});
        const props=propModels(pack,'enhanced'), tags=new Map(bindings(set,'enhanced')), counts=[0,0,0,0];
        const shafts=vehicleMeshes(set,pack.views), painted=new Map(repaints(set,bindings(set,'enhanced')));
        for (const view of pack.views) {
            const before=view.instances.slice(), shown=props.scene(view), {instances}=vehicleTiles(view,set,shafts);
            // Only a wall whose picture shows its fixture too wears another one.
            for (let i=3;i<before.length;i+=4) if ((before[i]&3)%3 && painted.has(before[i]>>3)) before[i]=painted.get(before[i]>>3)<<3|before[i]&7;
            assert.deepEqual(shown.instances,before,'the maps keep their own tiles');
            const drawn=new Map();
            for (const b of [...shown.batches,...shown.empty]) if (!b.fixture)
                for (let i=0;i<b.copies;i++) drawn.set(b.offset/8+i,[...drawn.get(b.offset/8+i) ?? [],b]);
            for (let i=3;i<instances.length;i+=4) {
                const tag=tags.get(instances[i]>>3), number=+tag?.slice(3), kind=instances[i]&3;
                const which=kind && kind<3 && fences.has(tag) ? 0 : kind===3 && /^12F5[0-7]$/.test(tag) ? 3 : kind<3 || !tag?.startsWith('32F') ? -1
                    : number>=113 && number<=137 ? 1 : number>=186 && number<=210 ? 2 : -1;
                if (which<0) continue;
                const batches=drawn.get(i>>2);
                assert.equal(batches?.length,1,`${set} ${view.key}: ${tag} is drawn ${batches?.length} times`);
                assert(batches[0].start*8>=pack.vertices.length,`${set} ${view.key}: ${tag} keeps its old shape`);
                if (!view.key.startsWith('plan') && !view.key.startsWith('cap')) counts[which]++;
            }
        }
        assert.deepEqual(counts,expected,set);
    }
});

test('the blades of a fan turn about their hub, whichever way it faces', async () => {
    for (const id of ['desk-drawer-fan','pedestal-fan','pedestal-fan-broad']) {
        const file=readFileSync(new URL(`../models/glb/${id}.glb`,import.meta.url));
        await loadModels([id],inks,{get:()=>new Uint8Array(file).buffer,pictures:false});
        for (const yaw of [0,90,180,270]) {
            const blades=bodyOf({model:id,family:{},span:[1,1,1],yaw}).faces.filter(f=>f.moves==='spin'), {pivot,axis:[a,b,c]}=blades[0].spin;
            // A quarter turn puts each of the four blades where the next one was. The
            // renderer turns in real space, where a unit of height is 1.633 across.
            const spots=blades.flatMap(f=>f.corners.map(({at})=>at.map((v,k)=>(v-pivot[k])*(k===2 ? 1.633 : 1))));
            assert(spots.some(s=>Math.hypot(...s)>3),`${id}: no blades`);
            for (const [x,y,z] of spots.filter(s=>Math.hypot(...s)>1)) {
                const along=a*x+b*y+c*z, next=[b*z-c*y+a*along,c*x-a*z+b*along,a*y-b*x+c*along];
                assert(spots.some(s=>Math.hypot(...s.map((v,k)=>v-next[k]))<.03),`${id} at ${yaw}: a blade leaves its cage`);
            }
        }
    }
});

test('parked City vehicles keep their damage slots in the reduced maps', async () => {
    // The reduced packs have no original sprite list. Count each floor's
    // composite, plus the loose panels with their own sprites in the factory.
    for (const [set,models,sprites,total] of [
        ['02',['police-hovercar-parked','police-car-parked'],[448,454,460,465],76+203],
        ['12',['phoenix-hovercar'],[416],96],
        ['23',['autotrans','autotrans-pit'],[352,357],483+1], // one alternate panel, 23F36
        ['25',['airtaxi-parked','airtaxi-halves','airtaxi-tail-pieces','airtaxi-front-pieces','airtaxi-nose'],[288,293,...Array.from({length:24},(_,i)=>222+i)],2458],
    ]) {
        const raw=gunzipSync(readFileSync(new URL(`../scenes/ground-${set}.bin`,import.meta.url)));
        const pack=decode(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength));
        await loadModels(models,inks,{pictures:false,
            get:id=>new Uint8Array(readFileSync(new URL(`../models/glb/${id}.glb`,import.meta.url))).buffer});
        const props=propModels(pack,'enhanced');
        let tiles=0;
        for (const view of pack.views) {
            const before=view.instances.slice(), shown=props.scene(view);
            assert.deepEqual(shown.instances,before);
            const slots=new Map();
            for (const b of [...shown.batches,...shown.empty]) if (!b.fixture)
                for (let i=0;i<b.copies;i++) slots.set(b.offset/8+i,b);
            for (let i=3;i<before.length;i+=4) if ((before[i]&3)===3 && sprites.includes(before[i]>>3)) {
                const batch=slots.get(i>>2);
                assert(batch.start*8>=pack.vertices.length,`${set} ${view.key}: original mesh left on vehicle`);
                if (batch.count) assert(batch.held,`${set} ${view.key}: missing vehicle levels`);
                if (!view.key.startsWith('plan')) tiles++;
            }
        }
        assert.equal(tiles,total,set);
    }
});

// A slot is just as full with the wrong piece in it, or with the car the wrong way round.
test('each parked vehicle has its own model and points the way of its sprite', async () => {
    const expected={
        // Name: for each copy the model, the tile of the model it starts at, how many
        // tiles it covers and, for whole vehicles, a sprite at its nose and at its tail.
        'Police Hovercar':[['police-hovercar-parked','0,0',38,'02F142','02F175']],
        'Police Car':[['police-car-parked','0,0',29,'02F181','02F204']],
        'Phoenix Hovercar':[['phoenix-hovercar','0,0',32,'12F186','12F214']],
        'Robot Factory Autotrans':[['autotrans','0,0',62,'23F22','23F42'],['autotrans','0,0',54,'23F22','23F42'],['autotrans-pit','0,0',52,'23F22','23F42']],
        Airtaxi:[['airtaxi-parked','0,0',38,'25F191','25F219'],
            ['airtaxi-halves','0,0',12],['airtaxi-tail-pieces','0,0',6],['airtaxi-tail-pieces','2,0',3],['airtaxi-tail-pieces','3,0',3],
            ['airtaxi-halves','0,3',20],['airtaxi-front-pieces','0,3',8],['airtaxi-front-pieces','0,5',12],['airtaxi-nose','0,6',8]],
    };
    const parked=objects.filter(o=>expected[o.family.name]);
    await loadModels([...new Set(parked.map(o=>o.model))],inks,{pictures:false,
        get:id=>new Uint8Array(readFileSync(new URL(`../models/glb/${id}.glb`,import.meta.url))).buffer});
    for (const [name,rows] of Object.entries(expected)) {
        const copies=parked.filter(o=>o.family.name===name);
        assert.deepEqual(copies.map(o=>[o.model,(o.tile ?? [0,0]).slice(0,2).join(),o.tiles.length]),rows.map(r=>r.slice(0,3)),name);
        copies.forEach((copy,n)=>{
            // The nose is the end of the file with the highest y, wherever a copy turns it.
            const own=modelOf(copy.model).faces.flatMap(f=>f.corners.map(c=>c.at[1]));
            const placed=bodyOf({...copy,tile:undefined}).faces.flatMap(f=>f.corners.map(c=>c.at));
            const middle=end=>{
                const near=placed.filter((_,i)=>Math.abs(own[i]-end)<1);
                return [0,1].map(k=>near.reduce((sum,p)=>sum+p[k],0)/near.length);
            };
            const nose=middle(Math.max(...own)), tail=middle(Math.min(...own));
            const [,,,front,back]=rows[n];
            if (!front) { assert(nose[1]>tail[1],`${name} ${n}: turned`); return; }
            const spot=tag=>copy.tiles.find(t=>t.tags.includes(tag)).origin.map(v=>24*v+12);
            const [a,b]=[spot(front),spot(back)], along=[0,1].map(k=>a[k]-b[k]);
            assert(along[0]*(nose[0]-tail[0])+along[1]*(nose[1]-tail[1])>0,`${name}: the nose points at the tail of the sprite`);
        });
        // Every tile of a piece draws some of it.
        if (name==='Airtaxi') for (const copy of copies.slice(1)) for (const [i,piece] of piecesOf(copy).entries())
            assert(piece[0]?.data.length,`${copy.model}: tile ${i} is empty`);
    }
});

test('prepared pieces survive layouts but leave with the tileset', async () => {
    await load();
    const prepare=id=>propModels({set:{id},vertices:new Float32Array(8),atlas:{width:0}},'enhanced');
    prepare('22');
    const first=piecesOf(object);
    prepare('22');
    assert.equal(piecesOf(object)===first,true);
    prepare('02');
    assert.equal(piecesOf(object)===first,false);
});

test('power fan storeys keep uncut blades and hub on the center tile in Enhanced only', async () => {
    const raw=gunzipSync(readFileSync(new URL('../scenes/ground-32.bin',import.meta.url)));
    const pack=decode(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength));
    const read=id=>new Uint8Array(readFileSync(new URL(`../models/glb/${id}.glb`,import.meta.url))).buffer;
    await loadModels(modelsOf('32'),inks,{pictures:false,get:read});
    const tiles=objects.filter(o=>o.model==='power-fan-storey');
    assert.equal(tiles.length,25);
    const spinning=tiles.filter(o=>piecesOf(o)[0].some(p=>p.motion?.kind==='spin'));
    assert.deepEqual(spinning.map(o=>o.tiles[0].tag),['32F125']);
    const rotor=piecesOf(spinning[0])[0].find(p=>p.motion?.kind==='spin');
    const {pivot,axis,rate}=rotor.motion;
    assert(Math.hypot(pivot[0]-12,pivot[1]-12)<1e-4 && Math.hypot(axis[0],axis[1],axis[2]-1)<1e-4);
    assert(rate>0 && rate<.3,`expected slow power fan rate, got ${rate}`);
    // Both the hub dome and the outer blade tips turn, with quarter-turn symmetry.
    const points=[];
    for (let i=0;i<rotor.data.length;i+=8)
        points.push([rotor.data[i]-pivot[0],rotor.data[i+1]-pivot[1],(rotor.data[i+2]-pivot[2])*1.633]);
    assert(points.some(([x,y,z])=>Math.hypot(x,y)<9 && z>2),'hub is missing from spin');
    assert(points.some(([x,y])=>Math.hypot(x,y)>45),'blade tips were clipped at tile edges');
    assert(points.every(([x,y])=>Math.hypot(x,y)<51.5),'blade reaches into the shaft wall');
    for (const [x,y,z] of points.filter(([x,y])=>Math.hypot(x,y)>1))
        assert(points.some(([u,v,w])=>Math.hypot(u+y,v-x,w-z)<.05),'rotor lacks quarter-turn symmetry');
    const vanilla=propModels(pack,'vanilla'), enhanced=propModels(pack,'enhanced');
    const tags=new Map(bindings('32','enhanced')), shafts=vehicleMeshes('32',pack.views);
    for (const view of pack.views) {
        assert.equal((vanilla.scene(view).moving ?? []).filter(b=>b.motion.kind==='spin').length,0);
        const shown=enhanced.scene(view), {instances}=vehicleTiles(view,'32',shafts);
        const hubs=[];
        for (let i=3;i<instances.length;i+=4)
            if ((instances[i]&3)===3 && tags.get(instances[i]>>3)==='32F125') hubs.push(i>>2);
        const spins=shown.moving.filter(b=>b.motion.kind==='spin')
            .flatMap(b=>Array.from({length:b.copies},(_,k)=>b.offset/8+k));
        assert.deepEqual(spins,hubs,view.key);
    }
});
