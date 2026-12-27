// Adapted from the city explorer's surface.js. A sector can contain four
// overlapping parts per cell, each with its own 24 x 24 x 20 volume.
import {curvedGround, detail, flyerPart, gateVoid, glazing, grating, isGrating, liftCollar, liftCone, liftField, liftRotor, liftTag, liftTube, membrane, rock, shellTwin, slope, slopeTwin, stairBorders, vertex} from './scenery.js';
import {vehicles} from './vehicles.js';
import {BACK, backPicture, backRow, facing} from './backs.js';

function bytes(encoded) {
    const text = atob(encoded), data = new Uint8Array(text.length);
    for (let i = 0; i < text.length; i++) data[i] = text.charCodeAt(i);
    return data;
}

const dim = [24, 24, 20], stride = [1, 24, 576];
const corners = [0, 1, 2, 2, 1, 3];

// Merge exposed rectangles once per distinct mask, then instance the mesh.
function mesh(bits, vertices) {
    const start = vertices.length / 8;
    const solid = i => (bits[i >> 3] >> (i & 7)) & 1;
    for (let axis = 0; axis < 3; axis++) {
        const u = (axis + 1) % 3, v = (axis + 2) % 3;
        const w = dim[u], h = dim[v], cells = new Uint8Array(w * h);
        // Keep the visible depth along each ray, so a recessed panel doesn't
        // borrow paint from a projecting beam elsewhere in the same tile.
        const fronts = new Uint8Array(w * h);
        for (const sign of [1, -1]) {
            const normal = [0,0,0];
            normal[axis] = sign;
            for (let plane = 0; plane < dim[axis]; plane++) {
                const outer = plane + sign < 0 || plane + sign === dim[axis];
                for (let i = 0; i < cells.length; i++) {
                    const p = plane * stride[axis] + (i % w) * stride[u] + Math.floor(i / w) * stride[v];
                    cells[i] = solid(p) && (outer || !solid(p + sign * stride[axis]));
                    if (sign > 0 && cells[i]) fronts[i] = plane + 1;
                }
                for (let i = 0; i < cells.length; i++) {
                    if (!cells[i]) continue;
                    const x = i % w, y = Math.floor(i / w);
                    let width = 1, height = 1;
                    while (x + width < w && cells[i + width]) width++;
                    rows: while (height + y < h) {
                        for (let j = 0; j < width; j++) if (!cells[i + height*w + j]) break rows;
                        height++;
                    }
                    for (let j = 0; j < height; j++) cells.fill(0, i + j*w, i + j*w + width);
                    const front = fronts[i + (width >> 1) + (height >> 1) * w];
                    const p = [], paint = [];
                    p[axis] = plane + Number(sign > 0);
                    paint[axis] = front;
                    for (const corner of corners) {
                        paint[u] = p[u] = x + (corner & 1) * width;
                        paint[v] = p[v] = y + (corner >> 1) * height;
                        vertex(vertices, p, normal, paint, sign < 0 ? BACK : 0);
                    }
                }
            }
        }
    }
    return {start, count: vertices.length / 8 - start};
}

// Adjacent sprites cover the bright bevels on three quarters of each orange
// pad. Repeat interior paint along those joins, keeping the walkable slab and
// its exposed sides at their original height. G211 has no covered bevel.
function orangePad(vertices, floor, quarter) {
    for (let i=floor.start*8; i<(floor.start+floor.count)*8; i+=8) {
        if (vertices[i+5]!==1) vertices.push(...vertices.slice(i,i+8));
    }
    // The bright bands begin at 18. Leave room for the reduced atlas filter.
    const xs=quarter===209 ? [0,24] : [0,15,24];
    const ys=quarter===210 ? [0,24] : [0,15,24];
    for (let i=0;i<xs.length-1;i++) for (let j=0;j<ys.length-1;j++) {
        for (const corner of corners) {
            const x=xs[i+(corner&1)], y=ys[j+(corner>>1)];
            vertex(vertices,[x,y,2],[0,0,1],[x-14*i,y-14*j,2]);
        }
    }
}

// Preserve alpha for classic compositing. Fold the nearest painted region
// into transparent margins so filtering and reverse angles retain detail.
export function stamp(pixels, width, id, image, w, h, color) {
    const nearest = new Int32Array(image.length).fill(-1), queue = new Int32Array(image.length);
    const base = (id % 32) * 64 + ((id >> 5) * 80 + 8) * width;
    let end = 0;
    for (let i = 0; i < image.length; i++) if (image[i]) queue[end++] = nearest[i] = i;
    function spread(i, j) {
        if (nearest[j] !== -1) return;
        nearest[j] = nearest[i];
        queue[end++] = j;
    }
    for (let k = 0; k < end; k++) {
        const i = queue[k];
        if (i % w) spread(i, i-1);
        if (i % w < w-1) spread(i, i+1);
        if (i >= w) spread(i, i-w);
        if (i+w < image.length) spread(i, i+w);
    }
    for (let y = 0; y < h+15; y++) for (let x = 0; x < w+15; x++) {
        const u = Math.max(0, Math.min(w-1, x-8)), v = Math.max(0, Math.min(h-1, y-8));
        const i = u + w*v, j = nearest[i];
        let index = image[i];
        if (!index && j >= 0) {
            const col = j % w, row = Math.floor(j / w);
            // Stop just inside a car's outline. A deep reflection can
            // pull dark windshield pixels onto a bright fender.
            const depth = w===49 ? 1 : Math.min(1,2/Math.hypot(col-u,row-v));
            for (let k = depth; k >= depth*.25 && !index; k *= .5) {
                const a = Math.round(col + (col-u)*k), b = Math.round(row + (row-v)*k);
                if (a >= 0 && a < w && b >= 0 && b < h) index = image[a + w*b];
            }
            index ||= image[j];
        }
        pixels[base + y*width + x] = color(index) | (image[i] ? 0xff000000 : 0);
    }
}

function paint(art, palette, cars, spritePalette=palette, backs=new Map(), borrowed) {
    const n = 49 * 65, width = 32 * 64;
    // Two rows more, so that the reduced atlas keeps the numbers of the backs.
    const height = 10 + 2*Math.ceil(Math.max(Math.ceil(art.length/n/32)*80,...cars.map(c=>(c.sprite>>5)*80+c.height+15))/2);
    const pixels = new Uint32Array(width * height), colors = new Uint32Array(256);
    for (let i = 0; i < 256; i++) {
        colors[i] = palette[3*i] | (palette[3*i+1] << 8) | (palette[3*i+2] << 16);
        // One mip-safe swatch per palette entry above the source artwork.
        for (let p=i*8; p<8*width; p+=width) pixels.fill(colors[i] | 0xff000000,p,p+8);
        colors[i] = spritePalette[3*i] | (spritePalette[3*i+1] << 8) | (spritePalette[3*i+2] << 16);
    }
    for (let id = 0; id < art.length / n; id++) stamp(pixels,width,id,art.subarray(id*n,(id+1)*n),49,65,i=>colors[i]);
    for (const car of cars) stamp(pixels,width,car.sprite,car.image,car.width,car.height,i=>colors[i]);
    const bytes=new Uint8Array(pixels.buffer), row=backRow(backs,borrowed);
    for (const y of [2,1]) bytes.set(row,4*width*(height-y));
    return {pixels: bytes, width, height};
}

// Pictures for the sides that the original never drew, on free cells of the atlas.
function backs(pack, shapes, art, palette, images) {
    const n=49*65, found=new Map(), sides=new Map(), borrowed=new Set();
    // Some pictures fill two rows. Start below all of them.
    let next=32*Math.ceil(Math.max(Math.ceil(art.length/n/32)*80,...images.map(c=>(c.sprite>>5)*80+c.height+15))/80);
    const numbers=new Map(Object.values(pack.parts).map(([sprite,,,tag])=>[tag.slice(2),sprite]));
    // The dome that faces the camera has no side in the dark.
    const domes=new Set(Object.values(pack.parts).map(part=>shellTwin(part[3])).filter(twin=>twin && !/^F3/.test(twin)).map(twin=>numbers.get(twin)));
    for (const [sprite,shape,cutout,tag] of Object.values(pack.parts)) {
        const {count,glass,field}=pack.meshes[shape];
        // Walls find the paint for their far side in rearFinishes(). Glass needs the
        // clear texels of its own picture on both sides.
        if (tag[2]!=='F' || cutout || !count || glass || field || found.has(sprite)) continue;
        // A shell that faces away shows only its lining. Its twin faces the camera.
        const source=numbers.get(shellTwin(tag)) ?? sprite;
        const bits=shapes.get(source);
        if (!sides.has(bits)) sides.set(bits,facing(bits));
        const front=art.subarray(source*n,(source+1)*n), image=domes.has(source) ? null : backPicture(front,sides.get(bits),palette);
        if (!image && source===sprite) continue;
        found.set(sprite,next);
        if (source!==sprite) borrowed.add(sprite);
        images.push({image:image ?? front,sprite:next++,width:49,height:65});
    }
    return [found,borrowed];
}

// Points on the sides that a slab, a wall and a block show to the original view.
const wall=[];
for (let i=1;i<24;i++) for (let z=1;z<20;z++) wall.push([i,z]);
const cube=wall.flatMap(([i,z])=>[[24,i,z],[i,24,z],[i,z*1.2,20]]);
const sides={G:wall.map(([x,z])=>[x,z*1.2,2]), L:wall.map(([y,z])=>[0,y,z]), R:wall.map(([x,z])=>[x,0,z]), F:cube};
const filled=(art,sprite,points)=>points.filter(([x,y,z])=>
    art[sprite*3185+Math.floor(40+(x+y)/2-2*z)*49+Math.floor(24+x-y)]).length>=.97*points.length;

// The height of the plain slab whose outline fits a sprite best. Raised pads show
// tall sides, which would land on the top of a lower slab.
function slabHeight(art, sprite) {
    let best=0, height;
    for (let z=2;z<=20;z++) {
        let both=0, either=0;
        for (let row=0;row<65;row++) for (let col=0;col<49;col++) {
            const off=Math.abs(col+.5-24)/2, y=row+.5;
            const inside=y>40+off-2*z && y<64-off, painted=art[sprite*3185+row*49+col]>0;
            both+=inside && painted;
            either+=inside || painted;
        }
        if (both>best*either) [best,height]=[both/either,z];
    }
    return height;
}

// Some sets give a part neither a collision nor a visibility shape. For the
// picture only, it takes the one it has in another set, which assemble.py puts
// sixth. A sprite that fills the outline of a plain slab, wall or block is that
// block. The rest, such as glows and thin scraps, stay cards.
function lend(pack, art, vertices) {
    const lent=new Map(), plain={L:[3,24,20],R:[24,3,20],F:[24,24,20]};
    for (const part of Object.values(pack.parts)) {
        if (pack.meshes[part[1]].count) continue;
        // A floor takes its slab even if it could borrow one, whose height may be wrong.
        const side=part[3][2], full=filled(art,part[0],sides[side]);
        const own=full && (part[5]===undefined || side==='G');
        if (!own && part[5]===undefined) continue;
        const size=own && (plain[side] ?? [24,24,slabHeight(art,part[0])]);
        const key=own ? size.join() : part[5];
        if (!lent.has(key)) {
            let shape=pack.meshes[key];
            if (own) {
                const bits=new Uint8Array(1440), [w,h,d]=size;
                for (let z=0;z<d;z++) for (let y=0;y<h;y++) for (let x=0;x<w;x++) {
                    const i=x+24*y+576*z;
                    bits[i>>3] |= 1<<(i&7);
                }
                shape=mesh(bits,vertices);
            }
            // Nothing stands on it: see featureTop() in battle.js.
            lent.set(key,pack.meshes.push({...shape,effect:'picture'})-1);
        }
        part[1]=lent.get(key);
    }
}

// Parts whose solid paint fills their whole outline: plain walls, whose art
// can finish the side of another wall, and masonry blocks. Crates and frames
// leave gaps, and doors belong to just one wall. Stairs and other parts that
// paint over the wall's top edge are listed as tops.
function finishes(pack, art, vertices) {
    const plain=new Set(), tops=new Set();
    // The parts of an object's top that touch the walls of the same tile.
    const rim=model=>{
        const {start,count}=pack.meshes[model], points=[];
        for (let i=start*8;i<(start+count)*8;i+=24) {
            const [a,b,c]=[0,8,16].map(n=>vertices.slice(i+n,i+n+3));
            if (vertices[i+5]<.5 || [a,b,c].some(p=>p[2]<19.99)) continue;
            for (let u=.5;u<12;u++) for (let v=.5;u+v<12;v++) {
                const [x,y]=[0,1].map(n=>a[n]+(b[n]-a[n])*u/12+(c[n]-a[n])*v/12);
                if (x<2 || y<2) points.push([x,y,20]);
            }
        }
        return points;
    };
    for (const [sprite,model,,tag,door] of Object.values(pack.parts)) {
        const points=sides[tag[2]];
        if (door || tag[2]==='G') continue;
        if (filled(art,sprite,points)) plain.add(sprite);
        else if (tag[2]==='F') {
            const edge=rim(model);
            if (edge.length && filled(art,sprite,edge)) tops.add(sprite);
        }
    }
    return {finishes:[...plain], tops:[...tops]};
}

export function prepare(pack, palette) {
    const vertices = [];
    const solids = pack.shapes.map(bytes);
    pack.meshes = solids.map(shape => mesh(shape, vertices));
    const shapes = new Map(Object.values(pack.parts).map(([sprite,shape]) => [sprite,solids[shape]]));
    const art=bytes(pack.art), cars=vehicles(pack.parts,art);
    const models = new Map(), n=49*65;
    const sprites=new Map(Object.values(pack.parts).map(part=>[part[3],part[0]]));
    // Extra images start on a free row, below the cars.
    let extra=32*(Math.ceil(art.length/n/32)+Math.ceil(Math.max(0,...cars.images.map(c=>c.height+15))/80));
    // The rim of a lift is solid, and the light in it is drawn with the glass, so
    // it is a mesh of its own. scene() draws both in the same place.
    const collar=(tag,landing)=>{
        const start=vertices.length/8;
        liftCollar(vertices,tag,landing);
        return pack.meshes.push({start,count:vertices.length/8-start,effect:'rim'})-1;
    };
    for (const part of Object.values(pack.parts)) {
        const tag = part[3];
        if (!models.has(tag)) {
            const start = vertices.length / 8;
            const car=cars.models.get(tag), twin=slopeTwin(tag,[...sprites.keys()]);
            const lift=liftTag(tag), field=liftField(vertices,tag);
            const glass=field || glazing(vertices,tag);
            const pad=/^4[34]G(208|209|210)$/.test(tag), cut=isGrating(tag);
            if (pad) orangePad(vertices,pack.meshes[part[1]],Number(tag.slice(3)));
            else if (cut) grating(vertices);
            else if (car) vertices.push(...car.vertices);
            else if (!glass && !slope(vertices,tag,twin) &&
                     !rock(vertices,tag,art.subarray(part[0]*n,(part[0]+1)*n)) &&
                     !curvedGround(vertices,tag,art.subarray(part[0]*n,(part[0]+1)*n)) &&
                     !gateVoid(vertices,tag,Object.values(pack.parts))) detail(vertices, tag);
            // A pane shows the same paint on both sides.
            if (glass) for (let i=start*8+6;i<vertices.length;i+=8) if (vertices[i]>=BACK) vertices[i]-=BACK;
            const count = vertices.length / 8 - start;
            const mesh={start,count,glass,field};
            if (pad || cut || stairBorders.has(tag)) mesh.group=part[1];
            if (cut) mesh.cut=true;
            // Only the north-west quarter emits a field for the whole pad.
            // The cap artwork also appears by itself on open shaft floors.
            if (lift==='01G131') mesh.effect='lift';
            if (tag==='06F31' || tag==='06F32') mesh.effect='bronze';
            if (tag==='06F39' || tag==='06F40') mesh.effect='gilt';
            // The Office also uses this sprite as a flat column footing.
            if (tag==='01G128') mesh.underColumn=part[1];
            if (['01F127','01F128','01F129','01F130'].includes(lift)) {
                mesh.collar=collar(tag);
                mesh.rim=lift!=='01F130';
            }
            // Nothing stands on light: see featureTop() in battle.js.
            if (field) mesh.effect='field';
            const first=vertices.length/8;
            if (tag[2]==='G' && liftCone(vertices,tag)) {
                mesh.onPad=pack.meshes.push({start:first,count:vertices.length/8-first,glass:true,field:true,effect:'field'})-1;
            }
            if (car) mesh.texture={sprite:car.sprite,width:car.width,height:car.height};
            if (twin) {
                const image=new Uint8Array(2*n);
                [tag,twin.tag].forEach((t,i)=>image.set(art.subarray(sprites.get(t)*n,(sprites.get(t)+1)*n),i*n));
                mesh.texture={sprite:extra++,width:49,height:130};
                cars.images.push({image,...mesh.texture});
            }
            if (car && tag.startsWith('25F') && Number(tag.slice(3))>=197) {
                const start=vertices.length/8;
                flyerPart(vertices,Number(tag.slice(3)));
                mesh.loose=pack.meshes.push({start,count:vertices.length/8-start})-1;
            }
            if (membrane(tag)) models.set(tag, pack.meshes.push({...pack.meshes[part[1]],glass:true,effect:'membrane'}) - 1);
            else if (count) models.set(tag, pack.meshes.push(mesh) - 1);
            // Under a step in the roof a full hull block keeps its collision shape.
            if (/^5[1-8]F(1|11)$/.test(tag) && count)
                mesh.square=pack.meshes.push({...pack.meshes[part[1]],group:models.get(tag)})-1;
        }
        part[1] = models.get(tag) ?? part[1];
    }
    lend(pack,art,vertices);
    // The maps line up the corner rock faces along edges the original never
    // showed. There they need a straight face, painted from the straight tile.
    if (models.has('51F105') && (models.has('51F106') || models.has('51F108'))) {
        pack.faces={};
        for (const way of ['x+','y+','y-']) {
            const start=vertices.length/8;
            slope(vertices,'51F105',null,`2${way}`);
            pack.faces[way]=pack.meshes.push({start,count:vertices.length/8-start,texture:{sprite:sprites.get('51F105'),width:49,height:65}})-1;
        }
    }
    let rotor;
    if ([...models.keys()].some(tag=>liftTag(tag)==='01G131')) {
        rotor=liftRotor(vertices);
        const start=vertices.length/8;
        liftTube(vertices);
        pack.tube=pack.meshes.push({start,count:vertices.length/8-start,glass:true,field:true,effect:'shaft'})-1;
        // The same beam where a storey has a rim round it.
        const rim=Object.values(pack.parts).find(part=>pack.meshes[part[1]].rim);
        pack.mouth=rim ? pack.meshes.push({...pack.meshes[pack.tube],collar:collar(rim[3],true)})-1 : pack.tube;
        // GND keeps one instance per classic sprite, even when several
        // field tiles share the same 3D surface.
        pack.joined=pack.meshes.push({start,count:0,glass:true,effect:'joined'})-1;
    }
    for (const sector of Object.values(pack.sectors)) {
        sector.records = new Uint32Array(bytes(sector.records).buffer);
    }
    const behind=backs(pack,shapes,art,pack.palette ?? palette,cars.images);
    const borrowed=Object.values(pack.parts).flatMap(([sprite,model])=>pack.meshes[model].texture?.height===130 ? [[pack.meshes[model].texture.sprite,sprite]] : []);
    return {set: pack.set, borrowed, ...finishes(pack,art,vertices), vertices: new Float32Array(vertices), atlas: paint(art, palette, cars.images, pack.palette, ...behind), rotor};
}

export function choices(pack) {
    const views=pack.layouts.map((plan,i)=>({
        key:`plan${i}`,
        title:pack.facilities ? `Base plan ${i+1}` : plan.length===1 ? 'Full map' : 'Assembled map',
        label:pack.facilities ? 'Starting base' : plan.length===1 ? 'Full map · 1 sector' : `Assembled map · ${plan.length} sectors`,
        floor:pack.facilities ? 4 : null
    }));
    const keys=Object.keys(pack.sectors).filter(k=>!k.startsWith('cap')).sort();
    if (keys.length>1) for (const key of keys) {
        const room=pack.facilities && (Number(key)<16 ? (key==='00' ? 'Earth' : 'Corridor') : pack.facilities[key-14]);
        views.push({key,title:`Sector ${key}${room ? ' · '+room : ''}`,label:'Sector preview'});
    }
    return views;
}

// The factory lays out the same parts both as finished flyers and in
// separate work bays. Check occupancy, not exact numbering: one complete
// flyer repeats F200 in the slot normally occupied by F204.
function looseParts(records,width,height) {
    const parts=new Set(), tails=[];
    for (const record of records) {
        const n=(record&1023)-768;
        if (n>=189 && n<=220) parts.add(record>>>10);
        if (n===220) tails.push(record>>>10);
    }
    const offsets=Array.from({length:32},(_,i)=>i%4+Math.floor(i/4)*width);
    for (const i of tails) {
        if (i%width+4>width || Math.floor(i/width)%height+8>height) continue;
        if (offsets.every(d=>parts.has(i+d))) for (const d of offsets) parts.delete(i+d);
    }
    return parts;
}

// Some shaft levels have a missing cap quarter, or just eight dotted
// perimeter walls. A gap is safe to bridge only if the shaft is empty
// and the field resumes directly above it (Water Purifier 08).
function liftSections(fields, fans, occupied, width, height) {
    const sections=new Map();
    const stride=width*height;
    for (const fan of fans) {
        let gap=false;
        for (let i=fan;i<occupied.length;i+=stride) {
            if (i!==fan && fans.has(i)) break;
            const cells=[i,i+1,i+width,i+width+1];
            const walls=[];
            for (const n of [0,1]) for (const side of [0,2]) {
                if (i%width+side<width) walls.push(4*(i+n*width+side)+1);
                if (Math.floor(i/width)%height+side<height) walls.push(4*(i+side*width+n)+2);
            }
            const slots=walls.filter(k=>fields.has(k));
            // The pad already supplies the cone. Above it, use one field
            // placement for the cylinder and a spare for any bridged gap.
            if (i!==fan) {
                const caps=cells.map(n=>4*n+3).filter(k=>fields.has(k));
                if (caps.length<3 && slots.length!==8) {
                    if (gap || cells.some(n=>occupied[n])) break;
                    gap=true;
                    continue;
                }
                slots.unshift(...caps);
                sections.set(slots.shift(),i);
                if (gap) sections.set(slots.shift(),i-stride);
            }
            for (const k of slots) sections.set(k,-1);
            // Some maps put dotted walls between the four cells too.
            // They belong to the same field, not partitions in the tube.
            const seams=[4*cells[1]+1,4*cells[3]+1,4*cells[2]+2,4*cells[3]+2];
            for (const k of seams) if (fields.has(k)) sections.set(k,-1);
            gap=false;
        }
    }
    return sections;
}

// Which way a corner rock face climbs when it stands in a straight run.
// Tile 102 is solid earth. 105 and 107 are the straight faces.
export function rockRun(rocks, index, width, height) {
    const x=index%width, y=Math.floor(index/width)%height;
    const west=x>0 && rocks.get(index-1), east=x<width-1 && rocks.get(index+1);
    const north=y>0 && rocks.get(index-width), south=y<height-1 && rocks.get(index+width);
    if (rocks.get(index)===108) return south!==107 && (south===102 || west===108 || east===108) && 'y+';
    if (east===105) return north===102 && 'y-';
    return (east===102 || north===106 || south===106) && 'x+';
}

// Whether a roof one storey up starts beside this full hull block, over a part that
// is not hull. The rounded lip of the block would leave a slit under that roof.
export function underStep(hulls, index, width, height) {
    const x=index%width, y=Math.floor(index/width)%height, up=width*height;
    return [[-1,x>0],[1,x<width-1],[-width,y>0],[width,y<height-1]]
        .some(([side,inside])=>inside && !hulls.has(index+side) && hulls.has(index+side+up));
}

export function scene(pack, choice) {
    const layout = choice.startsWith('plan') ? pack.layouts[Number(choice.slice(4))] : null;
    const size = layout ? pack.chunk.map((n, i) => n * pack.size[i]) : pack.sectors[choice].size;
    const [width, height, levels] = size;
    const records = [];
    const columns = new Set(), rocks = new Map();
    const pads = new Map(), hulls = new Set();
    const fans = new Set(), fields = new Set(), rims = new Set();
    const occupied = new Uint8Array(width*height*levels);
    for (const [key, dx, dy, dz] of layout || [[choice, 0, 0, 0]]) {
        const {records: cells, size: [w, h]} = pack.sectors[key];
        for (const cell of cells) {
            const i = cell >>> 10;
            const x = i % w + dx * pack.chunk[0];
            const y = Math.floor(i / w) % h + dy * pack.chunk[1];
            const z = Math.floor(i / (w*h)) + dz * pack.chunk[2];
            const index=(z * height + y) * width + x;
            const [,model,,tag]=pack.parts[cell & 1023];
            occupied[index]=1;
            if (tag==='06F31' || tag==='06F32') columns.add(index);
            if (tag[2]==='G' && pack.meshes[model].onPad!=null) pads.set(index,pack.meshes[model].onPad);
            if (pack.meshes[model].effect==='lift') fans.add(index);
            if (/^5[1-8]F([1-9]|1\d|20)$/.test(tag)) hulls.add(index);
            if (pack.faces && /^(51F10[2568]|52F107)$/.test(tag)) rocks.set(index,Number(tag.slice(3)));
            if (pack.meshes[model].rim) rims.add(index);
            if (pack.meshes[model].field) fields.add(index*4+((cell>>8)&3));
            records.push(index * 1024 + (cell & 1023));
        }
    }
    // Match BattleTileView's z, y, x painter order even across sector seams.
    const classic = [], instances = [], batches = [];
    const floors = Array.from({length: levels}, () => new Map());
    const loose=pack.parts[768+220]?.[3]==='25F220' && looseParts(records,width,height);
    const sections=liftSections(fields,fans,occupied,width,height);
    for (const record of Uint32Array.from(records).sort()) {
        const i = record >>> 10, kind = (record >> 8) & 3;
        const [sprite, model, transparent, tag] = pack.parts[record & 1023];
        const z = Math.floor(i / (width*height));
        const cell = [i % width, Math.floor(i / width) % height, z, sprite * 8 + transparent * 4 + kind];
        classic.push(...cell);
        let shape=loose && loose.has(i) ? pack.meshes[model].loose ?? model : model;
        if (tag==='01G128' && columns.has(i)) shape=pack.meshes[model].underColumn;
        if (kind===3 && pads.has(i) && !columns.has(i)) shape=pads.get(i);
        if (kind===3 && (rocks.get(i)===106 || rocks.get(i)===108)) shape=pack.faces[rockRun(rocks,i,width,height)] ?? shape;
        if (kind===3 && pack.meshes[model].square && underStep(hulls,i,width,height)) shape=pack.meshes[model].square;
        const section=sections.get(i*4+kind);
        if (section===-1) shape=pack.joined;
        else if (section!==undefined) {
            shape=[0,1,width].some(n=>rims.has(section+n)) ? pack.mouth : pack.tube;
            cell[0]=section%width;
            cell[1]=Math.floor(section/width)%height;
            cell[2]=Math.floor(section/(width*height));
        }
        const {texture,field,cut,group=shape}=pack.meshes[shape];
        if (field || cut) cell[3] |= 4;
        if (texture) cell[3]=texture.sprite*8+kind;
        const floor = floors[cell[2]];
        // Split texture variants in place. Regrouping them by mesh would
        // renumber the floor cells used by damage and replay.
        if (!floor.has(group)) floor.set(group, []);
        const runs=floor.get(group);
        if (runs.at(-1)?.shape!==shape) runs.push({shape,cells:[]});
        runs.at(-1).cells.push(...cell);
    }
    floors.forEach((floor, z) => {
        for (const runs of floor.values()) for (const {shape,cells} of runs) {
            const {collar}=pack.meshes[shape], place={offset: instances.length * 2, copies: cells.length / 4};
            batches.push({z, ...pack.meshes[shape], ...place});
            // A rim shares the slots of its light, so both go when the part does.
            if (collar!==undefined) batches.push({z, ...pack.meshes[collar], ...place});
            for (const value of cells) instances.push(value);
        }
    });
    return {size, batches, classic: new Uint16Array(classic), instances: new Uint16Array(instances)};
}
