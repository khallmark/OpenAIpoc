// Run against a fresh extraction and a separate pair of baked distributions.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {gunzipSync} from 'node:zlib';

const [viewer, source, full, reduced] = process.argv.slice(2).map(p => resolve(p));
const {prepare} = await import(`${viewer}/ground/model.js`);
const {decode} = await import(`${viewer}/ground/decode.js`);
const packs = `${viewer}/build/ground-explorer`;
const {palette} = JSON.parse(readFileSync(`${packs}/catalog.json`));
const report = JSON.parse(readFileSync(source));

function increment(counts, key) {
    counts[key] = (counts[key] ?? 0) + 1;
}

// Reconstruct shared shaft ownership from the source footprint. The baked
// tube is at the NW corner, which need not contain its donor sprite.
function liftClaims(pack, slots, [w,h]) {
    const overrides=new Map(), tubes=new Map();
    if (pack.tube===undefined) return {overrides,tubes};
    const tag=s=>pack.parts[slots[s]]?.[3];
    const mesh=s=>pack.meshes[pack.parts[slots[s]]?.[1]];
    const field=s=>mesh(s)?.field || /^15F(60|61|62|64)$/.test(tag(s));
    const stride=w*h*4;
    for (let pad=0;pad<slots.length;pad+=4) {
        const landing=mesh(pad);
        if (landing?.onPad!==undefined) {
            if (['06F31','06F32'].includes(tag(pad+3))) {
                if (landing.underColumn!==undefined) overrides.set(pad,landing.underColumn);
            } else if (slots[pad+3]) overrides.set(pad+3,landing.onPad);
            for (const edge of [pad+5,pad+w*4+2]) {
                if (edge===pad+5 && (pad/4+1)%w===0) continue;
                if (edge!==pad+5 && pad%stride>=stride-4*w) continue;
                if (mesh(edge)?.onPad!==undefined) overrides.set(edge,mesh(edge).onPad);
            }
        }
        if (tag(pad)!=='01G131') continue;
        const x=pad/4%w, y=Math.floor(pad/4/w)%h;
        assert(x+1<w && y+1<h,'lift footprint outside map');
        let gap;
        for (let s=pad+stride;s<slots.length && tag(s)!=='01G131';s+=stride) {
            const cells=[s,s+4,s+4*w,s+4*w+4];
            const caps=cells.map(i=>i+3).filter(field);
            const walls=[];
            for (const offset of [0,1]) for (const side of [0,2]) {
                if (x+side<w) walls.push(s+4*(offset*w+side)+1);
                if (y+side<h) walls.push(s+4*(side*w+offset)+2);
            }
            const edges=walls.filter(field);
            if (caps.length<3 && edges.length!==8) {
                if (gap!==undefined || cells.some(i=>slots.subarray(i,i+4).some(Boolean))) break;
                gap=s;
                continue;
            }
            const donors=[...caps,...edges];
            for (const target of gap===undefined ? [s] : [s,gap]) {
                assert(!tubes.has(target),'overlapping lift shafts');
                const donor=donors.shift();
                tubes.set(target,donor);
                overrides.set(donor,pack.tube);
            }
            for (const donor of donors) overrides.set(donor,pack.joined);
            gap=undefined;
        }
    }
    return {overrides,tubes};
}

// Rebuild slots from the checked source records, without calling scene().
function expected(pack, key, parts, counts) {
    const layout = key.startsWith('plan') ? pack.layouts[Number(key.slice(4))] : null;
    const size = layout ? pack.size.map((n,i) => n*pack.chunk[i]) : pack.sectors[key].size;
    const [w,h,d] = size, slots = new Uint16Array(w*h*d*4), occupied = new Uint8Array(w*h*d);
    for (const [sector, dx, dy, dz] of layout ?? [[key,0,0,0]]) {
        const {size:[a,b,c], records} = pack.sectors[sector];
        const [x,y,z] = [dx,dy,dz].map((n,i) => n*pack.chunk[i]);
        assert(x>=0 && y>=0 && z>=0 && x+a<=w && y+b<=h && z+c<=d);
        function place(i) {
            return x+i%a + w*(y+Math.floor(i/a)%b + h*(z+Math.floor(i/(a*b))));
        }
        for (let i=0; i<a*b*c; i++) occupied[place(i)]++;
        for (const r of records) {
            const part = r & 1023, cell = place(r>>>10), slot = cell*4+(part>>8);
            assert(!slots[slot]);
            slots[slot] = part;
            const p = parts[part];
            if (!layout) {
                p.hits++;
                p.first ??= [key,cell%w,Math.floor(cell/w)%h,Math.floor(cell/(w*h))];
            }
        }
    }
    assert(occupied.every(n => n===1), 'gap or overlap');
    // Read the full artwork sequence, not just occupancy. A single CD variant
    // repeats F200 where F204 normally sits. Work bays reuse the same sprites.
    const complete = new Set();
    if (parts[988]?.tag==='25F220') {
        for (let i=3; i<slots.length; i+=4) {
            if (slots[i]!==988 || (i>>2)%w+4>w || Math.floor(i/(4*w))%h+8>h) continue;
            const footprint = Array.from({length:32},(_,j)=>i+4*(j%4+w*Math.floor(j/4)));
            if (footprint.every((s,j)=>slots[s]===988-j || (j===16 && slots[s]===968))) {
                for (const s of footprint) complete.add(s);
            }
        }
    }
    const {overrides,tubes}=liftClaims(pack,slots,size);
    for (let i=0; i<slots.length; i++) if (slots[i]) {
        const part = slots[i];
        const loose=pack.meshes[pack.parts[part][1]].loose;
        if (!complete.has(i) && loose!==undefined) overrides.set(i,loose);
        const shape=overrides.get(i);
        increment(counts,shape===undefined ? parts[part].route :
            shape===loose ? 'loose' : pack.meshes[shape].effect ?? 'context');
    }
    return {slots,size,overrides,tubes};
}

function check(view, {slots,size,overrides,tubes}, pack, classic) {
    assert.deepEqual(view.size,size);
    const [w,h,d] = size;
    if (classic) {
        let j=0;
        for (let i=0; i<slots.length; i++) if (slots[i]) {
            const [sprite,,alpha] = pack.parts[slots[i]], cell = i>>2;
            assert(view.classic[j++]===cell%w && view.classic[j++]===Math.floor(cell/w)%h &&
                view.classic[j++]===Math.floor(cell/(w*h)) && view.classic[j++]===sprite*8+alpha*4+(i&3),
                `sprite mismatch ${view.key} slot ${i}`);
        }
        assert.equal(j,view.classic.length);
    }
    const left = slots.slice(), data = view.instances;
    for (const batch of view.batches) {
        let j = batch.offset/2;
        for (let i=0; i<batch.copies; i++) {
            const x=data[j++], y=data[j++], z=data[j++], code=data[j++];
            const base = ((z*h+y)*w+x)*4;
            const slot = batch.effect==='shaft' ? tubes.get(base) : base+(code&3);
            assert(x<w && y<h && z<d && z===batch.z && left[slot],
                `unexpected or duplicate ${batch.effect ?? 'draw'} in ${view.key} at ${x},${y},${z}`);
            assert.equal(slot&3,code&3);
            const [sprite,index,alpha] = pack.parts[left[slot]];
            const mesh = pack.meshes[overrides.get(slot) ?? index];
            assert.equal(batch.effect,mesh.effect);
            assert(mesh.start===batch.start && mesh.count===batch.count, `wrong mesh ${view.key} ${slot}`);
            assert.equal(Boolean(batch.glass),Boolean(mesh.glass));
            const cutout = alpha || mesh.field === true;
            assert.equal(code>>2,mesh.texture ? mesh.texture.sprite*2 : sprite*2+Number(cutout));
            left[slot]=0;
        }
    }
    assert(!left.some(Boolean), `missing geometry claim ${view.key}`);
}

for (const [id,row] of Object.entries(report)) {
    const pack = JSON.parse(gunzipSync(readFileSync(`${packs}/${id}.gz`)));
    const {vertices,atlas,rotor} = prepare(pack,palette);
    const parts = row.parts = {};
    for (const [key,[sprite,index,alpha,tag]] of Object.entries(pack.parts)) {
        const mesh = pack.meshes[index];
        const route = mesh.texture ? 'vehicle' : index>=pack.shapes.length ? 'detail' : row.routes[key];
        assert.equal(!mesh.count,route==='plane',`${id} ${tag}`);
        parts[key] = {tag,sprite,alpha,route,triangles:mesh.count/3,hits:0};
    }
    delete row.routes;
    row.source = {};
    row.assembled = {};
    const keys = Object.keys(pack.sectors).filter(k=>!k.startsWith('cap'));
    const plans = pack.layouts.map((_,i)=>`plan${i}`);
    row.layouts = plans.length;
    const bins = [full,reduced].map((dir,i)=>{
        const bytes = gunzipSync(readFileSync(`${dir}/ground-${id.slice(0,2)}.bin`));
        const bin = decode(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.length));
        assert.equal(bin.set.id,id);
        assert.deepEqual(bin.rotor,rotor);
        assert.deepEqual(bin.vertices,vertices);
        if (!i) assert.deepEqual(bin.atlas,atlas);
        assert.deepEqual(bin.views.map(v=>v.key).sort(),[...plans,...(keys.length>1 ? keys : [])].sort());
        return new Map(bin.views.map(v=>[v.key,v]));
    });
    for (const key of [...keys,...plans]) {
        const ref = expected(pack,key,parts,key.startsWith('plan') ? row.assembled : row.source);
        bins.forEach((views,i)=>check(views.get(key) ?? views.get('plan0'),ref,pack,!i));
    }
}
console.log(JSON.stringify(report));
