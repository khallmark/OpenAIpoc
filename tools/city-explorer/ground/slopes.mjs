import {gzipSync} from 'node:zlib';
import {rockRun, stamp} from './model.js';
import {climbsAway, detail, rock, slope, slopeTwin} from './scenery.js';

// The v4 release and checked-in reduced packs predate the smooth hills, ramps
// and rock faces. Reuse the baker's geometry, and build the borrowed paint from
// the sprites already in each atlas. Packs hold no tags, so list them here:
// "sprite:tag+n" covers n more of both.
const parts = {
    '07CORPHQ':'349:07F159+15 365:07F178+7',
    '08PORT':'112:08L45+2 220:08F74 221:08F76+2 224:08F84 225:08F86+2 259:08F125+7',
    '12SHOPS':'234:12F50+7',
    '27CONSTR':'248:27F129+7',
    '35TUBES':'151:35F21+1 154:35F24 155:35F26+2 164:35F41 165:35F44',
    '51UFO1':'29:51G38+2 171:51F94+8 180:51F102 181:51F102 182:51F105+1 184:51F108 189:51F119+23',
    '52UFO2':'25:51G38+2 130:51F94+8 139:51F102 140:51F102 141:51F105+1 143:52F107 144:51F108 150:51F119+23',
    '53UFO3':'22:51G38+2 157:51F94+8 166:51F102 167:51F102 168:51F105+1 170:51F108 171:51F119+23',
    '54UFO4':'32:51G38+2 176:51F94+8 185:51F102 186:51F102 187:51F105+1 189:52F107 190:51F108 191:51F119+23',
    '55UFO5':'16:51G38+2 153:51F94+8 162:51F102 163:51F102 164:51F105+1 166:52F107 167:51F108 175:51F119+23',
    '56UFO6':'16:51G39 147:51F94+8 156:51F102 157:51F102 158:51F105+1 160:51F108 161:51F121+1 163:51F125+1 165:51F129+5 171:51F137+1',
    '57UFO7':'32:51G38+2 150:51F94+8 159:51F102 160:51F102 161:51F105+1 163:51F108 165:51F119+12 178:51F133+7',
    '58UFO8':'36:51G38+2 200:51F94 202:51F96+6 209:51F102 210:51F102 211:51F105+1 213:52F107 217:51F119+23',
};

function tagged(list) {
    const tags=new Map();
    for (const run of list.split(' ')) {
        const [,sprite,set,first,more=0]=run.match(/^(\d+):(\d\d[A-Z])(\d+)(?:\+(\d+))?$/);
        for (let i=0;i<=more;i++) tags.set(Number(sprite)+i,set+(Number(first)+i));
    }
    return tags;
}

export function repairSlopes(raw, {set,views,vertices,atlas}) {
    if (!parts[set.id]) return;
    const tags=tagged(parts[set.id]), sprites=new Map([...tags].map(([sprite,tag])=>[tag,sprite]));
    const twins=new Map();
    for (const [sprite,tag] of tags) {
        const twin=slopeTwin(tag,[...sprites.keys()]);
        if (twin) twins.set(sprite,twin);
        else if (climbsAway(tag)) throw Error(`${set.id}: no slope in the table can lend paint to ${tag}`);
    }
    // One atlas row holds the borrowed sprites.
    if (twins.size>32) throw Error(`${set.id}: ${twins.size} slopes borrow paint, but only 32 fit`);
    const drawn=new Set();
    for (const {instances} of views) for (let i=3;i<instances.length;i+=4) drawn.add(instances[i]&~4);
    const check=(sprite,tag)=>{
        if (!drawn.has(sprite*8+'GLRF'.indexOf(tag[2]))) throw Error(`${set.id}: sprite ${sprite} is not drawn as ${tag}`);
    };
    for (const {tag} of twins.values()) check(sprites.get(tag),tag);
    // Fresh bakes draw these tiles with a borrowed sprite instead of their own.
    if (!views.some(v=>v.instances.some((cell,i)=>i%4===3 && twins.has(cell>>3)))) return;
    for (const [sprite,tag] of tags) check(sprite,tag);

    const full=!!views[0].classic, scale=full ? 1 : 2, width=atlas.width, texel=full ? 4 : 2;
    const pixels=16+vertices.byteLength, draws=pixels+width*atlas.height*texel;
    const row=Math.ceil((atlas.height*scale-8)/80), height=Math.floor((8+row*80+145)/scale);
    const colors=full ? new Uint32Array(width*height) : new Uint16Array(width*height);
    Buffer.from(colors.buffer).set(raw.subarray(pixels,draws));
    const corner=sprite=>((sprite>>5)*80+8)/scale*width+sprite%32*64/scale;

    // Give each borrower one sprite with its own art above its twin's.
    const extra=[], meshes=new Map(), borrowed=new Map();
    const add=draw=>{
        const start=extra.length;
        draw(extra);
        return extra.length>start && [(vertices.length+start)/8,(extra.length-start)/8];
    };
    for (const [sprite,tag] of tags) {
        const twin=twins.get(sprite);
        let image;
        if (full) {
            image=new Uint32Array(49*65);
            for (let v=0;v<65;v++) for (let u=0;u<49;u++) {
                const color=colors[corner(sprite)+(v+8)*width+u+8];
                if (color>>>24) image[v*49+u]=color;
            }
        }
        // The reduced atlas has no outline to give loose rocks a shape.
        const mesh=add(out=>slope(out,tag,twin) || (full && rock(out,tag,image)) || detail(out,tag));
        if (mesh) meshes.set(sprite,mesh);
        // Solid earth, 51F102, is listed only because rock faces look for it.
        else if (tag!=='51F102' && (full || !/^51F(9[4-9]|10[01])$/.test(tag))) throw Error(`${set.id}: no shape for ${tag}`);
        if (!twin) continue;
        const id=32*row+borrowed.size, from=sprites.get(twin.tag);
        borrowed.set(sprite,id);
        if (full) {
            const both=new Uint32Array(2*49*65);
            both.set(image);
            for (let v=0;v<65;v++) for (let u=0;u<49;u++) {
                const color=colors[corner(from)+(v+8)*width+u+8];
                if (color>>>24) both[(65+v)*49+u]=color;
            }
            stamp(colors,width,id,both,49,130,c=>c&0xffffff);
        } else {
            // Sprites are 65 pixels tall, which falls between two reduced
            // rows. Start the twin's art one pixel higher and shift its paint.
            // That replaces the last row, v=64, of the tile's own art. Only
            // the tip of a slope reaches it. Keep both halves a pixel from the
            // seam, so filtering does not mix them.
            for (let y=0;y<72;y++) for (let x=0;x<32;x++) {
                const at=y<36 ? corner(sprite)+y*width : corner(from)+(y-32)*width;
                colors[corner(id)+y*width+x]=colors[at+x] | 0x8000;
            }
            const start=8*mesh[0]-vertices.length;
            for (let i=start+7;i<extra.length;i+=8) extra[i]=extra[i]<65 ? Math.min(63,extra[i]) : Math.max(65,extra[i]-1);
        }
    }
    // The straight faces that corner rocks need where they stand in a row.
    const face=sprites.get('51F105'), faces={};
    if (face!==undefined) for (const way of ['x+','y+','y-']) faces[way]=add(out=>slope(out,'51F105',null,`2${way}`));

    const meta=JSON.parse(raw.subarray(raw.length-raw.readUInt32LE(12)));
    meta.borrowed=[...borrowed].map(([sprite,id])=>[id,sprite]);
    // Slopes no longer reach the top of the walls beside them.
    meta.tops=meta.tops.filter(sprite=>!/F/.test(tags.get(sprite) ?? ''));
    for (const [index,view] of views.entries()) {
        const {instances}=view, [w,h]=view.size, rocks=new Map();
        const cell=i=>(instances[i+2]*h+instances[i+1])*w+instances[i];
        for (let i=0;i<instances.length;i+=4) {
            const tag=tags.get(instances[i+3]>>3);
            if (/^(51F10[2568]|52F107)$/.test(tag)) rocks.set(cell(i),Number(tag.slice(3)));
        }
        // Split batches at mesh changes without moving any damage slots.
        const batches=[];
        for (const [j,{offset,copies}] of view.batches.entries()) {
            const original=meta.views[index].batches[j];
            let run;
            for (let i=offset/2;i<offset/2+4*copies;i+=4) {
                const sprite=instances[i+3]>>3, kind=instances[i+3]&3, angled=/^51F10[68]$/.test(tags.get(sprite));
                const straight=angled && faces[rockRun(rocks,cell(i),w,h)];
                const [start,count]=straight || meshes.get(sprite) || original;
                if (straight) instances[i+3]=face*8+kind;
                else if (borrowed.has(sprite)) instances[i+3]=borrowed.get(sprite)*8+kind;
                if (run && run[0]===start && run[1]===count) run[2]++;
                else batches.push(run=[start,count,1,...original.slice(3)]);
            }
        }
        meta.views[index].batches=batches;
    }
    const json=Buffer.from(JSON.stringify(meta)), header=Buffer.from(raw.subarray(0,16));
    header.writeUInt32LE(vertices.length+extra.length,4);
    header.writeUInt32LE(colors.length,8);
    header.writeUInt32LE(json.length,12);
    const cells=views.flatMap(v=>full ? [v.instances,v.classic] : [v.instances]);
    return gzipSync(Buffer.concat([header,raw.subarray(16,pixels),...[new Float32Array(extra),colors,...cells]
        .map(a=>Buffer.from(a.buffer,a.byteOffset,a.byteLength)),json]));
}
