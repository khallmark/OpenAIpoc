// Apple counterpart of assemble.py and bake_battle3d.py. The order is significant:
// all used parts on all maps come before spare and destroyed parts.
const layers = [['GROUN','GROUND'], ['LEFT','LEFT'], ['RIGHT','RIGHT'], ['FEAT','FEATURE']];
const area = 49 * 65;
const word = (a, offset) => new DataView(a.buffer, a.byteOffset, a.byteLength).getUint32(offset, true);
const half = (a, offset) => new DataView(a.buffer, a.byteOffset, a.byteLength).getUint16(offset, true);
const binary = a => String.fromCharCode(...a);

function masks(read) {
    const data = read('TACDATA/LOFTEMPS.DAT'), tab = read('TACDATA/LOFTEMPS.TAB');
    const result = [];
    for (let i = 0; i < tab.length; i += 4) {
        const at = word(tab, i) * 4, slice = new Uint8Array(72);
        if (word(data, at) !== 24 || word(data, at+4) !== 24) throw Error('Bad tactical mask');
        for (let y = 0; y < 24 && i; y++) {
            const row = word(data, at + 8 + y * 4);
            for (let x = 0; x < 24; x++) slice[y*3 + (x>>3)] |= ((row >>> (31-x)) & 1) << (x&7);
        }
        result.push(binary(slice));
    }
    return result;
}

function sheet(read, path) {
    const data = read(path+'.PCK'), tab = read(path+'.TAB');
    const unit = tab.length && word(tab, tab.length-4)*4 < data.length ? 4 : 1;
    return {count: tab.length/4, image(index) {
        let at = word(tab, index*4)*unit;
        const w = half(data, at+6), h = half(data, at+10), pixels = new Uint8Array(area);
        if (half(data, at) !== 1 || w > 49 || h > 65) throw Error('Bad sprite '+path+':'+index);
        at += 12;
        while (word(data, at) !== 0xffffffff) {
            const skip = word(data, at), x = skip%640, y = Math.floor(skip/640), n = half(data, at+5);
            if (data[at+4] !== x || x+n > 640 || at+8+n > data.length) throw Error('Bad run in '+path);
            at += 8;
            if (y<h && x<w) pixels.set(data.subarray(at, at+Math.min(n,w-x)), y*49+x);
            at += n;
        }
        return binary(pixels);
    }};
}

function usedParts(read, path, files, patches) {
    const used = layers.map(() => new Set()), chunk = read(path+'BUILDING.DAT');
    for (const file of files.filter(f => f.endsWith('.SDT')).sort()) {
        const cells = read(path+file.slice(0,-4)+'.SMP');
        const patch = patches[path.split('/')[1].toLowerCase()+'_'+file.slice(-6,-4)];
        if (patch) {
            const sizes = read(path+file), w = word(chunk,0)*word(sizes,0), h = word(chunk,4)*word(sizes,4);
            for (const [x,y,z,id] of patch) cells[4*((z*h+y)*w+x)] = id;
        }
        for (let i=0; i<cells.length; i++) if (cells[i]) used[i%4].add(cells[i]);
    }
    return used;
}

const solid = shape => /[^\0]/.test(shape);
function append(pack, read, slices, originals, spare) {
    const prefix = 'MAPS/'+pack.id+'/MAPUNITS/', anim = sheet(read,prefix+'ANIMATE');
    for (const [layer,[table,name]] of layers.entries()) {
        const records = read(prefix+table+'MAP.DAT'), sprites = sheet(read,prefix+name);
        const end = Math.min(256, records.length/86, sprites.count);
        for (let i=1; i<end; i++) {
            if (pack.used[layer].has(i) === spare) continue;
            const row = records.subarray(i*86,i*86+86), first = half(row,62), count = row[64];
            const image = !(row[68] && row[69]) && count>1 && first+count<=anim.count ?
                anim.image(first) : sprites.image(i);
            const mask = start => Array.from(row.subarray(start,start+20), k => slices[k]).join('');
            let shape = mask(15);
            if (!solid(shape)) shape = mask(35);
            if (shape.length !== 1440) throw Error('Missing mask for '+pack.id);
            const known = originals[layer];
            if (!known.has(image)) known.set(image,pack.id.slice(0,2)+name[0]+i);
            if (!pack.shapes.has(shape)) pack.shapes.set(shape,pack.shapes.size);
            pack.parts[layer*256+i] = [pack.images.length, pack.shapes.get(shape), row[66]===1, known.get(image), row[68]===1];
            pack.images.push(image);
        }
    }
}

// Match the desktop baker's projected silhouette score for missing masks.
function fit(shape, art) {
    const outline = new Uint8Array(area);
    for (let i=0; i<1440*8; i++) {
        if (!(shape.charCodeAt(i>>3) & (1<<(i&7)))) continue;
        for (let corner=0; corner<8; corner++) {
            const a=i%24+.99*(corner&1), b=Math.floor(i/24)%24+.99*((corner>>1)&1), c=Math.floor(i/576)+.99*(corner>>2);
            const y=Math.min(64,Math.max(0,Math.floor(40+(a+b)/2-2*c)));
            const x=Math.min(48,Math.max(0,Math.floor(24+a-b)));
            outline[y*49+x]=1;
        }
    }
    let both=0, either=0;
    for (let i=0; i<area; i++) {
        const paint=art.charCodeAt(i)>0;
        both+=outline[i] & paint;
        either+=outline[i] | paint;
    }
    return both/either;
}

export function collect(read, list, patches) {
    const slices=masks(read), palette=Array.from(read('TACDATA/TACTICAL.PAL'), v => (v<<2)|(v>>4));
    palette.splice(251*3,15,0,175,143,175,175,0,175,0,0,175,0,175,0,175,175);
    const packs=[], originals=layers.map(()=>new Map());
    for (const id of list('MAPS').sort()) {
        if (!/^\d\d[A-Z0-9_]*$/.test(id)) continue;
        const path='MAPS/'+id+'/', files=list(path.slice(0,-1));
        if (!files.includes('MAPUNITS') || !files.includes('BUILDING.DAT')) continue;
        const pack={id, colors:palette, used:usedParts(read,path,files,patches), images:[], shapes:new Map(), parts:{}};
        if (id==='35TUBES') pack.palette=Array.from(read(path+'MAPUNITS/PALETTE.PAL'));
        append(pack,read,slices,originals,false);
        packs.push(pack);
    }
    if (!packs.length) throw Error('No tactical maps found');
    const found=new Map();
    for (const pack of packs) {
        append(pack,read,slices,originals,true);
        const shapes=[...pack.shapes.keys()];
        for (const [,n,,tag] of Object.values(pack.parts)) if (solid(shapes[n])) {
            if (!found.has(tag)) found.set(tag,new Set());
            found.get(tag).add(shapes[n]);
        }
    }
    return packs.map(({id,colors,palette,images,shapes,parts})=>{
        const keys=[...shapes.keys()];
        for (const part of Object.values(parts).sort((a,b)=>a[0]-b[0])) {
            const [sprite,n,,tag]=part;
            if (solid(keys[n]) || !found.has(tag)) continue;
            let best=.55, winner;
            for (const shape of found.get(tag)) {
                const score=fit(shape,images[sprite]);
                if (score>best || (score===best && winner && btoa(shape)>btoa(winner))) {
                    best=score;
                    winner=shape;
                }
            }
            if (winner) {
                if (!shapes.has(winner)) shapes.set(winner,shapes.size);
                part.push(shapes.get(winner));
            }
        }
        return {id,colors,palette,parts,art:btoa(images.join('')),shapes:[...shapes.keys()].map(s=>btoa(s))};
    });
}
