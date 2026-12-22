import {gzipSync} from 'node:zlib';
import {detail} from './scenery.js';

// The v4 release and checked-in reduced packs predate the stair meshes.
// Reuse the baker's geometry without republishing either atlas. Map local
// sprite numbers to stair tags. The new parapets also cover wall tops.
const tags = {
    '01SENATE': {first:252, tops:[261], parts:[100,102,103,105,106,107,108,109,
        110,111,112,113,114,115,116,117,118,119,120,121,122,123,124,125]},
    '15ACPOSH': {first:344, tops:[354,358], parts:[100,102,103,null,105,106,107,108,109,
        210,211,212,213,214,215,216,217,218,219,221,222,223,224,225]},
};

export function repairStairs(raw, {set,views,vertices}) {
    if (!tags[set.id]) return;
    const {first,parts,tops}=tags[set.id];
    const sprite=(view,offset)=>view.instances[offset/2+3]>>3;
    // Fresh bakes have fitted risers instead of five plain boxes.
    if (!views.some(v=>v.batches.some(b=>b.count===180 && sprite(v,b.offset)===first))) return;

    const extra=[], meshes=new Map();
    parts.forEach((part,i)=>{
        if (!part) return;
        const start=extra.length;
        detail(extra,(part<200?'01F':'15F')+part);
        meshes.set(first+i,[(vertices.length+start)/8,(extra.length-start)/8]);
    });
    const end=raw.length-raw.readUInt32LE(12), meta=JSON.parse(raw.subarray(end));
    meta.tops.push(...tops);
    meta.tops.sort((a,b)=>a-b);
    for (const [index,view] of views.entries()) {
        // Some stone borders share a box batch with unrelated walls. Split
        // at mesh changes without moving any damage or Classic draw slots.
        const batches=[];
        for (const [j,{offset,copies}] of view.batches.entries()) {
            const original=meta.views[index].batches[j];
            let run;
            for (let i=0;i<copies;i++) {
                const [s,n]=meshes.get(sprite(view,offset+i*8)) ?? original;
                if (run && run[0]===s && run[1]===n) run[2]++;
                else {
                    run=[s,n,1,...original.slice(3)];
                    batches.push(run);
                }
            }
        }
        meta.views[index].batches=batches;
    }
    const atlas=16+vertices.byteLength;
    if (!views[0].classic) {
        // GND1 omitted unused RGB555 swatches. Restore only the eight
        // missing flat colours for the new stone and carpet surfaces.
        const inks={18:0xf396,19:0xe6f4,21:0xd6b3,89:0xbce4,163:0xcc61,165:0xb063,229:0xa52a,235:0xd294};
        const pixels=new Uint16Array(raw.buffer,raw.byteOffset+atlas,4*1024);
        for (const [ink,color] of Object.entries(inks)) for (let y=0;y<4;y++) {
            const x=y*1024+ink*4;
            pixels.fill(color,x,x+4);
        }
    }
    const json=Buffer.from(JSON.stringify(meta));
    raw.writeUInt32LE(vertices.length+extra.length,4);
    raw.writeUInt32LE(json.length,12);
    return gzipSync(Buffer.concat([raw.subarray(0,atlas),Buffer.from(new Float32Array(extra).buffer),
        raw.subarray(atlas,end),json]));
}
