// Names the model behind every placement, or the reason it has none.
// Run after ground/assemble.py. It needs no baked packs.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {gunzipSync} from 'node:zlib';

const viewer = resolve(process.argv[2]);
const {prepare,scene} = await import(`${viewer}/ground/model.js`);
const {allModels,inks,objects,piecesOf,propModels,styles} = await import(`${viewer}/ground/props.js`);
const {loadModels} = await import(`${viewer}/ground/library.js`);
await loadModels(allModels(),inks,{pictures:false,
    get:id => new Uint8Array(readFileSync(`${viewer}/models/glb/${id}.glb`)).buffer});
const modeled = new Set(objects.flatMap(o => o.tiles.flatMap(t => t.tags)));
const packs = `${viewer}/build/ground-explorer`;
const {sets,palette} = JSON.parse(readFileSync(`${packs}/catalog.json`));

// props.json sorts the sprites that had no model of their own: props by family,
// and the walls, floors and terrain that are meant to stay that way.
function read({missing,structure}) {
    const reasons = new Map();
    for (const [family,list] of [...Object.entries(missing),['structure',structure]]) {
        for (const [,head,from,to] of list.matchAll(/(\d\d[GLRF])(\d+)(?:-(\d+))?/g)) {
            for (let n=Number(from); n<=Number(to ?? from); n++) {
                assert(!reasons.has(head+n),`${head+n} is listed twice`);
                reasons.set(head+n,family);
            }
        }
    }
    return reasons;
}

const built = new Map();
function modelsOf(tag) {
    // A sprite of a large object can stand for any of the tiles that allow it.
    const parts = () => modeled.has(tag) ? objects.flatMap(o => piecesOf(o).filter((_,i) => o.tiles[i].tags.includes(tag)).flat()) : styles.enhanced(tag);
    if (!built.has(tag)) built.set(tag,parts().map(({data,motion}) => ({data:Float32Array.from(data),motion})));
    return built.get(tag);
}

function same(vertices, {start,count}, data) {
    return count*8===data.length && data.every((v,i) => vertices[start*8+i]===v);
}

// Follow what the renderer draws, not what the tables say it should draw.
function resolveMap(pack, tags, map, drawn, vertices, plain, right) {
    const spare = new Map(Object.values(pack.parts).map(([,index,,tag]) => [tag,pack.meshes[index].underColumn]));
    const found = [], hung = new Set();
    for (const [batch,still] of [...drawn.batches.map(b=>[b,true]),...(drawn.moving ?? []).map(b=>[b,false])]) {
        const mesh = pack.meshes.findIndex(m => m.start===batch.start && m.count===batch.count);
        for (let i=0; i<batch.copies; i++) {
            const [x,y,z,code] = map.instances.subarray(batch.offset/2+4*i,batch.offset/2+4*i+4);
            const at = () => `${pack.set} ${map.key} at ${[x,y,z]}`;
            if (batch.texture) { found.push({route:'vehicle',at}); continue; }
            const tag = tags.get(`${code>>3}/${code&3}`);
            assert(tag,`unknown sprite in ${at()}`);
            if (batch.start>=plain) {
                const key = `${batch.start}/${batch.count}/${tag}`;
                if (!right.has(key)) right.set(key,modelsOf(tag).some(p => !p.motion===still && same(vertices,batch,p.data)));
                assert(right.get(key),`wrong model for ${tag} in ${at()}`);
                // A fixture is drawn on top of its wall, which counts once.
                if (batch.fixture) hung.add(batch.offset/8+i);
                else if (still) found.push({tag,route:'shared',at});
            } else {
                assert(mesh>=0,`no mesh for ${tag} in ${at()}`);
                // Lift fields, see-through panels and spare pads used as flooring
                // can share a collision shape on purpose.
                const own = batch.glass || pack.meshes[spare.get(tag)]?.start===batch.start || batch.effect==='shaft' || batch.effect==='joined';
                found.push({tag,at,slot:batch.offset/8+i,route:own || mesh>=pack.shapes.length ? 'hand' : batch.count ? 'mask' : 'plane'});
            }
        }
    }
    for (const batch of drawn.empty ?? []) for (let i=0; i<batch.copies; i++) {
        const [x,y,z,code] = map.instances.subarray(batch.offset/2+4*i,batch.offset/2+4*i+4), tag = tags.get(`${code>>3}/${code&3}`);
        const at = () => `${pack.set} ${map.key} at ${[x,y,z]}`;
        assert(modelsOf(tag).some(p => !p.motion && !p.data.length),`nothing drawn for ${tag} in ${at()}`);
        found.push({tag,route:'shared',at});
    }
    return found.map(f => hung.has(f.slot) ? {...f,route:'shared'} : f);
}

function explain(found, reasons) {
    for (const {tag,route,at} of found) if (route==='mask' || route==='plane')
        assert(reasons.has(tag),`${tag} has no model and no reason in ${at()}`);
}

const reasons = read(JSON.parse(readFileSync(new URL('props.json',import.meta.url))));
const report = {}, placed = new Map();
let controls = 0;
for (const set of sets) {
    const pack = JSON.parse(gunzipSync(readFileSync(`${packs}/${set.id}.gz`)));
    pack.set = set.id;
    const {vertices,atlas} = prepare(pack,palette);
    const models = propModels({set,vertices,atlas},'enhanced');
    const tags = new Map(), right = new Map();
    for (const [key,[sprite,,,tag]] of Object.entries(pack.parts)) {
        const slot = `${sprite}/${key>>8}`;
        assert((tags.get(slot) ?? tag)===tag,`${set.id}: ${tag} shares a sprite with ${tags.get(slot)}`);
        tags.set(slot,tag);
    }
    const row = report[set.id] = {shared:0,hand:0,vehicle:0,structure:0,missing:{}};
    const sections = Object.keys(pack.sectors).filter(k => !k.startsWith('cap'));
    for (const key of [...sections,...pack.layouts.map((_,i) => `plan${i}`)]) {
        const map = {...scene(pack,key),key}, drawn = models.scene(map);
        const found = resolveMap(pack,tags,map,drawn,models.vertices,vertices.length/8,right);
        assert.equal(found.length,map.instances.length/4,`${set.id} ${key}: lost a placement`);
        explain(found,reasons);
        // The check must fail when a prop loses its reason or takes a wrong model.
        const gap = found.find(f => f.route==='mask' && reasons.get(f.tag)!=='structure');
        const swaps = drawn.batches.filter(b => b.start>=vertices.length/8);
        const other = swaps.find(b => b.start!==swaps[0].start);
        if (!row.controls && gap && other) {
            const fewer = new Map(reasons);
            fewer.delete(gap.tag);
            assert.throws(() => explain(found,fewer),/no model and no reason/);
            const wrong = {...drawn,batches:drawn.batches.map(b => b===swaps[0] ? {...b,start:other.start,count:other.count} : b)};
            assert.throws(() => resolveMap(pack,tags,map,wrong,models.vertices,vertices.length/8,right),/wrong model/);
            row.controls = true;
            controls++;
        }
        for (const {tag,route} of found) {
            const reason = route==='mask' || route==='plane' ? reasons.get(tag) : undefined;
            // Plans reuse the sections, so they are checked but not counted.
            if (key.startsWith('plan')) continue;
            if (!reason) row[route]++;
            else {
                placed.set(tag,(placed.get(tag) ?? 0)+1);
                if (reason==='structure') row.structure++;
                else row.missing[reason] = (row.missing[reason] ?? 0)+1;
            }
        }
    }
    delete row.controls;
}
assert(controls>0,'no map could test the check itself');
for (const tag of modeled) assert(reasons.has(tag) && reasons.get(tag)!=='structure',`${tag} has a model but no family in props.json`);
const stale = [...reasons.keys()].filter(tag => !placed.has(tag) && !modeled.has(tag));
assert(!stale.length,`no longer fall back, so remove them from props.json: ${stale.join(' ')}`);
const families = {};
for (const [tag,family] of reasons) {
    const f = families[family] ??= {modeled:0,sprites:0,placed:0,rare:0};
    if (!placed.has(tag)) { f.modeled++; continue; }
    f.sprites++;
    f.placed += placed.get(tag);
    if (placed.get(tag)<=5) f.rare++;
}
console.log(JSON.stringify({families,sets:report}));
