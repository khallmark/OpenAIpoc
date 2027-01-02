// Puts the model library's GLB files on the maps. The maps cut every object at
// its tile edges and draw all copies of a tile together, so the files are read
// into the props' own vertices here instead of being drawn by models/live.js.
import {gameCode, GAME_CODES} from './casino.js';

const TYPES={5120:Int8Array,5121:Uint8Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array};
const WIDTH={SCALAR:1,VEC2:2,VEC3:3,VEC4:4};

// The library's material slots, as materials and inks of the props. They color
// what has no picture, such as a lamp.
const SURFACES={plate:'steel',trim:'chrome',dark:'plastic',paint:'paint',suit:'fabric',grip:'plastic',visor:'glass',glass:'glass',
    glow:'glaze',skin:'matte',hide:'leather',vein:'leather',gill:'glaze',claw:'plastic'};

// What a glow material draws, by the start of its name, such as `screen-sky`. A
// `haze` is the lit air before a lamp, a beam, which the native battles leave out.
const MOTIONS={screen:'screen',blink:'lamp',haze:'beam'};

const cross=([a,b,c],[d,e,f])=>[b*f-c*e,c*d-a*f,a*e-b*d];
function matrix({matrix:m,rotation:[x,y,z,w]=[0,0,0,1],scale:s=[1,1,1],translation:t=[0,0,0]}) {
    return m ?? [
        (1-2*(y*y+z*z))*s[0],2*(x*y+z*w)*s[0],2*(x*z-y*w)*s[0],0,
        2*(x*y-z*w)*s[1],(1-2*(x*x+z*z))*s[1],2*(y*z+x*w)*s[1],0,
        2*(x*z+y*w)*s[2],2*(y*z-x*w)*s[2],(1-2*(x*x+y*y))*s[2],0,...t,1];
}
const times=(a,b)=>b.map((_,i)=>[0,1,2,3].reduce((n,k)=>n+a[k*4+i%4]*b[(i>>2)*4+k],0));
const move=(m,p,w)=>[0,1,2].map(i=>m[i]*p[0]+m[4+i]*p[1]+m[8+i]*p[2]+m[12+i]*w);

/** Triangles and pictures of a GLB. Each corner has its place, normal and texture
 *  position, turned the way the maps lie: x across, y ahead of the nose, z up.
 *  `levels` are the simpler ones that models/tiers.py put into the file, each with
 *  its error in the model's units and its own faces over the same corners. What a node
 *  called `spin` holds turns about its origin and the way it faces, if the page `spins`. */
export function readModel(buffer, spins=true) {
    const head=new DataView(buffer), size=head.getUint32(12,true), start=28+size;
    const doc=JSON.parse(new TextDecoder().decode(new Uint8Array(buffer,20,size)));
    function read(index) {
        const {bufferView,byteOffset=0,componentType,normalized,type,count}=doc.accessors[index], view=doc.bufferViews[bufferView];
        const Type=TYPES[componentType], n=WIDTH[type], step=view.byteStride ?? n*Type.BYTES_PER_ELEMENT;
        const at=start+(view.byteOffset ?? 0)+byteOffset;
        // The site packs normals and picture places into 8 and 16 bits: see compact.mjs.
        if (normalized) {
            const most=2**(8*Type.BYTES_PER_ELEMENT-(Type===Int8Array))-1;
            return i=>Array.from(new Type(buffer.slice(at+i*step,at+i*step+n*Type.BYTES_PER_ELEMENT)),v=>v/most);
        }
        const bytes=Type.BYTES_PER_ELEMENT;
        if (at%bytes===0 && step%bytes===0) {
            const values=new Type(buffer,at,count ? (count-1)*step/bytes+n : 0), stride=step/bytes;
            return n===1 ? i=>values[i*stride] : i=>values.subarray(i*stride,i*stride+n);
        }
        // Unaligned components cannot be addressed by a typed array.
        const get=head['get'+Type.name.slice(0,-5)].bind(head);
        return n===1 ? i=>get(at+i*step,true) : i=>Array.from({length:n},(_,k)=>get(at+i*step+k*bytes,true));
    }
    const faces=[], levels=(doc.scenes[doc.scene ?? 0].extras?.openapoc?.levels?.errors ?? []).map(error=>({error,faces:[]}));
    const materials=doc.materials.map(({name,emissiveFactor=[0,0,0],extensions,pbrMetallicRoughness:p={}})=>{
        const color=(p.baseColorFactor ?? [1,1,1]).slice(0,3), light=Math.max(...emissiveFactor)*(extensions?.KHR_materials_emissive_strength?.emissiveStrength ?? 1);
        // `shine` is how much light it gives off, in shares of its own color.
        const [part,slot]=name.split('.').slice(-2), alpha=p.baseColorFactor?.[3] ?? 1;
        return {name:name.slice(name.indexOf('.')+1),slot,...(slot==='glow' && {moves:MOTIONS[part.split('-')[0]],game:gameCode(part)}),...(slot==='glass' && alpha<.5 && {moves:'clear',alpha}),color,textured:p.baseColorTexture!==undefined,rough:p.roughnessFactor ?? 1,shine:light/Math.max(.001,...color)};
    });
    // The library has y up and z ahead of the nose. Maps are mirrored.
    const turn=([x,y,z])=>[x,z,y];
    const walk=(index,parent)=>{
        const node=doc.nodes[index], m=times(parent,matrix(node));
        if (node.skin!==undefined) throw Error('Props are drawn without a skeleton');
        const spin=spins && node.name==='spin' ? {spin:{pivot:turn(move(m,[0,0,0],1)),axis:turn(move(m,[0,0,1],0))}} : {};
        for (const {attributes:a,indices,material} of node.mesh===undefined ? [] : doc.meshes[node.mesh].primitives) {
            const [at,normal,uv]=[a.POSITION,a.NORMAL,a.TEXCOORD_0].map(i=>i===undefined ? null : read(i));
            const corners=Array.from({length:doc.accessors[a.POSITION].count},(_,i)=>({
                at:turn(move(m,at(i),1)),normal:turn(move(m,normal(i),0)),uv:uv ? [...uv(i)] : [0,0]}));
            const add=(to,index)=>{
                const spot=read(index);
                for (let i=0;i<doc.accessors[index].count;i+=3) to.push({material,...spin,corners:[0,1,2].map(k=>corners[spot(i+k)])});
            };
            add(faces,indices);
            const steps=node.extensions?.MSFT_lod?.ids;
            levels.forEach((level,k)=>{
                // A node without levels never changes. A level may not need a material at all.
                const less=steps ? doc.meshes[doc.nodes[steps[k]].mesh].primitives.find(p=>p.attributes.POSITION===a.POSITION)?.indices : indices;
                if (less!==undefined) add(level.faces,less);
            });
        }
        node.children?.forEach(child=>walk(child,m));
    };
    doc.scenes[doc.scene ?? 0].nodes.forEach(n=>walk(n,[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]));
    const picture=texture=>{
        if (!texture) return null;
        const {bufferView,mimeType}=doc.images[doc.textures[texture.index].source], view=doc.bufferViews[bufferView];
        return new Blob([new Uint8Array(buffer,start+(view.byteOffset ?? 0),view.byteLength)],{type:mimeType});
    };
    const own=doc.materials.find(m=>m.pbrMetallicRoughness?.baseColorTexture);
    return {faces,levels,materials,pictures:own ? [own.pbrMetallicRoughness.baseColorTexture,own.pbrMetallicRoughness.metallicRoughnessTexture,own.normalTexture].map(picture) : null};
}

const lab=(r,g,b)=>{
    const [x,y,z]=[r,g,b].map(v=>v<=10.3 ? v/3294.6 : ((v/255+.055)/1.055)**2.4);
    const [l,m,s]=[.4122*x+.5363*y+.0515*z,.2119*x+.6807*y+.1074*z,.0883*x+.2817*y+.63*z].map(Math.cbrt);
    return [.2105*l+.7936*m-.0041*s,1.978*l-2.4286*m+.4506*s,.026*l+.7828*m-.8087*s];
};

// The nearest palette color of every face, for those without a picture.
function inkFaces({faces,materials,coat},inks) {
    const table=Object.entries(inks).map(([i,rgb])=>[Number(i),lab(rgb>>16,rgb>>8&255,rgb&255)]), seen=new Map();
    const byte=v=>255*(v<=.0031308 ? v*12.92 : 1.055*v**(1/2.4)-.055);
    for (const face of faces) {
        const {color,textured}=materials[face.material];
        let rgb=color.map(byte);
        if (textured && coat) {
            const [u,v]=[0,1].map(k=>Math.min(coat.size-1,Math.floor(face.corners.reduce((n,c)=>n+c.uv[k],0)/3*coat.size)));
            rgb=[0,1,2].map(k=>coat.color[4*(v*coat.size+u)+k]);
        }
        const key=rgb.map(v=>v>>3).join();
        if (!seen.has(key)) {
            const want=lab(...rgb);
            let best=Infinity;
            for (const [ink,have] of table) {
                const far=have.reduce((n,v,k)=>n+(v-want[k])**2,0);
                if (far<best) { best=far; seen.set(key,ink); }
            }
        }
        face.ink=seen.get(key);
    }
}

// Two pictures hold what three did: color with roughness, and the bumps with
// metal and the shade of the corners.
async function decode(pictures) {
    const [color,surface,bumps]=await Promise.all(pictures.map(async picture=>{
        const image=await createImageBitmap(picture,{colorSpaceConversion:'none',premultiplyAlpha:'none'});
        const pen=new OffscreenCanvas(image.width,image.height).getContext('2d',{willReadFrequently:true});
        pen.drawImage(image,0,0);
        image.close();
        return pen.getImageData(0,0,pen.canvas.width,pen.canvas.height);
    }));
    const form=new Uint8Array(bumps.data.length);
    for (let i=0;i<form.length;i+=4) {
        color.data[i+3]=surface.data[i+1];
        form.set([bumps.data[i],bumps.data[i+1],surface.data[i+2],surface.data[i]],i);
    }
    return {size:color.width,color:new Uint8Array(color.data.buffer),form};
}

const models=new Map();
let blankCoat;
export const modelOf=id=>models.get(id);

/** Fetch the models a tileset needs, and forget the others. Tells whether one was
 *  new, and which could not be loaded. The next call tries those again. */
export async function loadModels(ids, inks, {get, pictures=true, spins=true, measureOnly=false}={}) {
    get??=async id=>{
        const response=await fetch(new URL(`../models/glb/${id}.glb`,import.meta.url));
        if (!response.ok) throw Error(`${id}: ${response.status}`);
        return response.arrayBuffer();
    };
    const missing=ids.filter(id=>!models.has(id)), failed=[];
    const found=await Promise.all(missing.map(async id=>{
        try {
            const model=readModel(await get(id),spins);
            if (measureOnly && model.pictures) {
                // The native renderer supplies actual texture planes. Only their size matters here.
                const image=await createImageBitmap(model.pictures[0]);
                blankCoat ??= new Uint8Array(4*1024*1024);
                model.coat={size:image.width, color:blankCoat};
                model.pictures=null;
                image.close();
            } else model.coat=pictures && model.pictures ? await decode(model.pictures) : null;
            for (const {faces} of [model,...model.levels]) inkFaces({...model,faces},inks);
            return [id,model];
        } catch (error) {
            if (!pictures) throw error;
            console.warn(`Prop model ${id} is unavailable.`,error);
            failed.push(id);
        }
    }));
    for (const id of models.keys()) if (!ids.includes(id)) models.delete(id);
    for (const entry of found) if (entry) models.set(...entry);
    return {added:found.some(Boolean),failed};
}

/** Room for the pictures of these models in square layers, the largest first. */
export function arrange(ids) {
    const spots=new Map(), side=1024;
    let layers=0, free=[];
    for (const id of [...ids].sort((a,b)=>modelOf(b).coat.size-modelOf(a).coat.size)) {
        const {coat}=modelOf(id), size=coat.size;
        let at=free.findIndex(s=>s.size>=size);
        if (at<0) { free.push({layer:layers++,x:0,y:0,size:side}); at=free.length-1; }
        let [spot]=free.splice(at,1);
        while (spot.size>size) {
            const half=spot.size/2;
            free.unshift(...[[half,0],[0,half],[half,half]].map(([x,y])=>({...spot,x:spot.x+x,y:spot.y+y,size:half})));
            spot={...spot,size:half};
        }
        spots.set(id,{...spot,coat});
    }
    if (layers>255-GAME_CODES) throw Error('Too many prop pictures');
    return {side,layers,spots};
}

/** A model as a triangle list for enhanced.js, in its own units with z up, at a
 *  level of detail from 0, the full one. The two materials named in `exchange`
 *  trade places on the front half. */
export function modelFaces(id, exchange=[], level=0) {
    const model=modelOf(id), {materials,coat}=model, {faces}=level ? model.levels[level-1] : model;
    const pair=exchange.map(name=>model.faces.find(f=>materials[f.material].name===name));
    return faces.map(face=>{
        const {corners}=face, ahead=corners.every(({at})=>at[1]>0), k=ahead ? pair.findIndex(f=>f?.material===face.material) : -1;
        const {material,ink}=k<0 ? face : pair[1-k];
        const {slot,moves,game,alpha,textured,rough,shine}=materials[material];
        return {corners,ink,rough,shine,moves:face.spin ? 'spin' : moves,spin:face.spin,game,alpha,coated:Boolean(coat && textured),surface:SURFACES[slot] ?? 'matte'};
    });
}
