import {readdirSync,readFileSync} from 'node:fs';
import {inflateSync} from 'node:zlib';
import {parse,read} from '../models/validate.mjs';
import {Picture} from './paint.mjs';
import {material} from './shapes.mjs';

const folder=new URL('models/',import.meta.url);
// The models have equal axes, like the city craft. A map level is 16 high.
const rise=Math.sqrt(3/2);

/** Every named model of models/*.glb, as shapes in the vertex layout of the city. */
export function models(art) {
    const found=new Map();
    for (const file of readdirSync(folder).filter(f=>f.endsWith('.glb')).sort()) {
        const glb=parse(readFileSync(new URL(file,folder))),{json}=glb,tables=[];
        const sheets=(json.images ?? []).map(({bufferView})=>{
            const {byteOffset=0,byteLength}=json.bufferViews[bufferView],picture=png(glb.bin.subarray(byteOffset,byteOffset+byteLength));
            return {...picture,at:art.sheet(picture)};
        });
        const shapes=[],shape=i=>shapes[i]??={vertices:json.meshes[i].primitives.flatMap(part=>faces(glb,tables,part,sheets,art,`${file}: ${json.meshes[i].name}`))};
        // The ground waits for its first use. Its sprites then lie on the sheet in the order of the map.
        if (sheets.length) json.meshes.forEach((_,i)=>shape(i));
        for (const node of json.nodes) {
            // Models stand apart in the file only so that Blender shows each of them.
            if (node.rotation||node.scale||node.matrix||node.mesh==null) throw Error(`${file}: apply the transform of ${node.name}`);
            if (found.has(node.name)) throw Error(`${file}: ${node.name} exists twice`);
            found.set(node.name,()=>shape(node.mesh));
        }
    }
    return name=>{
        if (!found.has(name)) throw Error(`No model ${name}`);
        return found.get(name)();
    };
}

// The ground's corners lie on the edges of six stone columns a tile. A GLB rounds these thirds to 32 bits,
// and the last column ends just short of 16. The minimap shows the difference.
const column=32/6,edge=a=>a===16?a:(Math.round((a+16)/column)-1)*column+column-16;

function faces(glb,tables,{attributes,indices,material:slot},sheets,art,name) {
    const {json}=glb,{name:kind,pbrMetallicRoughness:look}=json.materials[slot];
    if (!(kind in material)) throw Error(`${name} has the unknown material ${kind}`);
    // Without a picture, the paint comes from the original sprites.
    const own=look?.baseColorTexture,{w,h,at}=own?sheets[json.textures[own.index].source]:{w:1,h:1,at:art.ground},place=own?a=>a:edge;
    const [points,uvs]=[attributes.POSITION,attributes.TEXCOORD_0].map(i=>tables[i]??=read(glb,i).data),index=read(glb,indices).data;
    const corner=i=>[place(points[3*i]),place(points[3*i+2]),points[3*i+1]*rise,1,...at(uvs[2*i]*w,uvs[2*i+1]*h),0,material[kind]];
    const vertices=[];
    for (let i=0;i<index.length;i+=3) {
        const [a,b,c]=index.subarray(i,i+3);
        // The scene stores quads. A triangle without a partner repeats its last corner.
        const pair=index[i+3]===a&&index[i+4]===c,d=pair?index[i+5]:c;
        if (pair) i+=3;
        for (const j of [a,b,c,a,c,d]) vertices.push(...corner(j));
    }
    return vertices;
}

/** Read an 8-bit RGB or RGBA picture, as written by Blender. */
function png(bytes) {
    const parts=[];
    let w=0,h=0,n=0;
    for (let at=8;at<bytes.length;) {
        const size=bytes.readUInt32BE(at),type=bytes.toString('latin1',at+4,at+8),data=bytes.subarray(at+8,at+8+size);
        if (type==='IHDR') {
            [w,h]=[data.readUInt32BE(0),data.readUInt32BE(4)];n={2:3,6:4}[data[9]];
            if (data[8]!==8||!n||data[12]) throw Error('Models need 8-bit RGB pictures');
        }
        if (type==='IDAT') parts.push(data);
        at+=12+size;
    }
    const rows=inflateSync(Buffer.concat(parts)),line=w*n,out=new Uint8Array(line*h),picture=new Picture(w,h);
    for (let y=0;y<h;y++) for (let x=0;x<line;x++) {
        const p=y*line+x,left=x<n?0:out[p-n],up=y?out[p-line]:0,corner=x<n||!y?0:out[p-line-n],guess=left+up-corner;
        const [a,b,c]=[left,up,corner].map(v=>Math.abs(guess-v));
        out[p]=rows[y*(line+1)+x+1]+[0,left,up,(left+up)>>1,a<=b&&a<=c?left:b<=c?up:corner][rows[y*(line+1)]];
    }
    for (let p=0;p<w*h;p++) picture.set(p%w,Math.floor(p/w),out.subarray(n*p,n*p+3));
    return picture;
}
