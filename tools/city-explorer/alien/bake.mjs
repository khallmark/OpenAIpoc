// Offline only, like ../bake.mjs. Only the rebuilt surfaces, the site list and
// the finished sprite picture leave this script.
import {mkdirSync,readFileSync,writeFileSync} from 'node:fs';
import {gzipSync} from 'node:zlib';
import {join} from 'node:path';
import {bakeScene} from '../scene.mjs';
import {painter,readMap,width} from './paint.mjs';
import {models} from './models.mjs';
import {organisms} from './organisms.mjs';
import {cuts,terrain} from './terrain.mjs';
import {lavaFlow} from './flow.mjs';

const sites=JSON.parse(readFileSync(new URL('sites.json',import.meta.url)));

export function alienScene(bytes) {
    const map=readMap(bytes),art=painter(map),piece=models(art);
    const insides=cuts.map(name=>piece(`cut/${name}`)),life=organisms(map,piece),instances=[...terrain(map,piece),...life];
    for (const item of instances) {
        let radius=1;
        const v=item.shape.vertices;
        for (let i=0;i<v.length;i+=8) radius=Math.max(radius,Math.hypot(v[i],v[i+1]));
        item.radius=radius;
    }
    const pixels=art.paint();
    const tall=(shape,z)=>{let h=0;for(let i=2;i<shape.vertices.length;i+=8)h=Math.max(h,shape.vertices[i]);return z+h};
    // Frame each site by its organisms; its lot also holds the entrance and stones.
    const views={},list=sites.map(site=>{
        const pods=life.filter(p=>p.site===site.id);
        const left=Math.min(...pods.map(p=>p.x-p.radius)),right=Math.max(...pods.map(p=>p.x+p.radius));
        const near=Math.min(...pods.map(p=>p.y-p.radius)),far=Math.max(...pods.map(p=>p.y+p.radius)),top=Math.max(...pods.map(p=>tall(p.shape,p.z)));
        const span=right-left+far-near;
        views[`s${site.id}`]=[(left+right)/2,(near+far)/2,16+(top-16)*.42,span*.95,span*.5+top*1.15,45,27];
        return {...site,at:[(left+right)/2,(near+far)/2,top],box:[left,right,near,far].map(Math.round)};
    });
    Object.assign(views,{
        center:[1640,1240,30,1500,900,42,29],flora:[1650,1330,24,760,430,40,30],mushrooms:[1950,860,40,360,240,45,26],
        violet:[1140,390,26,520,320,45,30],teal:[1030,2730,26,640,400,45,30],green:[2720,350,26,520,320,45,30],
        pools:[2976,1264,24,520,330,42,30],lava:[2700,1300,40,700,420,40,30],vents:[2560,1000,30,420,260,40,30],
        pit:[1888,848,16,190,130,45,40],crater:[2690,2700,60,980,600,45,33],ridge:[560,560,70,900,560,40,30],tube:[930,1290,52,330,210,35,24]
    });
    return {map,instances,insides,views,sites:list,mini:overhead(instances,pixels),flow:lavaFlow(packed(instances),swatches(pixels),width),
        paint:()=>pixels,evening:null,atlasWidth:width,outside:new Uint8Array(10000)};
}

/** The shapes rounded as the packed scene holds them, so that its currents fit the lava it draws. */
function packed(instances) {
    const steps=[128,128,128,1024,1,1,1,1],shapes=new Map();
    return instances.map(item=>{
        if (!shapes.has(item.shape)) shapes.set(item.shape,{vertices:item.shape.vertices.map((v,i)=>Math.round(v*steps[i%8])/steps[i%8])});
        return {...item,shape:shapes.get(item.shape)};
    });
}

/** The paint as the packed scene holds it, with the color by day in the upper half. */
const swatches=pixels=>Uint32Array.from({length:pixels.length/4},(_,i)=>[0,1,2].reduce((c,j)=>c*16+Math.round(pixels[4*i+j]/17),0)*4096);

/** The map from straight above, as 200 by 200 RGB digits. */
function overhead(instances,pixels) {
    const n=400,depth=new Float32Array(n*n).fill(-1),color=new Uint8Array(n*n*3);
    for (const {shape:{vertices:v},x,y,z,k} of instances) for (let i=0;i<v.length;i+=24) {
        const p=[0,8,16].map(j=>{const [a,b]=[[v[i+j],v[i+j+1]],[-v[i+j+1],v[i+j]]][k];return [(x+a)/8,(y+b)/8,z+v[i+j+2],v[i+j+4],v[i+j+5]]});
        const [a,b,c]=p,det=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]);
        if (Math.abs(det)<1e-6) continue;
        for (let q=Math.max(0,Math.ceil(Math.min(a[1],b[1],c[1])-.5));q+.5<=Math.max(a[1],b[1],c[1])&&q<n;q++) for (let r=Math.max(0,Math.ceil(Math.min(a[0],b[0],c[0])-.5));r+.5<=Math.max(a[0],b[0],c[0])&&r<n;r++) {
            const f=((r+.5-a[0])*(c[1]-a[1])-(q+.5-a[1])*(c[0]-a[0]))/det,g=((b[0]-a[0])*(q+.5-a[1])-(b[1]-a[1])*(r+.5-a[0]))/det;
            if (f<0||g<0||f+g>1) continue;
            const at=q*n+r,mixed=j=>a[j]+(b[j]-a[j])*f+(c[j]-a[j])*g;
            if (mixed(2)<=depth[at]) continue;
            depth[at]=mixed(2);
            const source=(Math.floor(mixed(4))*width+Math.floor(mixed(3)))*4;
            for (let j=0;j<3;j++) color[at*3+j]=pixels[source+j];
        }
    }
    let text='';
    for (let q=0;q<n;q+=2) for (let r=0;r<n;r+=2) for (let j=0;j<3;j++) {
        const at=q*n+r,sum=[at,at+1,at+n,at+n+1].reduce((a,p)=>a+color[p*3+j],0);
        text+=Math.min(15,Math.round(sum/4/17)).toString(16);
    }
    return text;
}

/** The original picture, flattened as private.js does for the city. */
function sprites({layout,art,colors}) {
    const image=new Uint8Array(2048+6400*3360);
    for (let p=0;p<layout.length;p++) {
        if (!layout[p]) continue;
        const x=p%100,y=Math.floor(p/100)%100,z=Math.floor(p/10000),start=2048+32*(99+x-y)+6400*16*(9+x+y-z);
        for (let i=0;i<3185;i++) {const c=art[layout[p]*3185+i];if (c) image[start+6400*Math.floor(i/65)+i%65]=c}
    }
    const remap=new Uint8Array(256);
    let next=1;
    for (let p=2048;p<image.length;p++) {
        const c=image[p];
        if (!c) continue;
        if (!remap[c]) {
            remap[c]=next++;
            for (const offset of [0,1024]) image.set([...colors.subarray(3*c,3*c+3),255],offset+4*remap[c]);
        }
        image[p]=remap[c];
    }
    return image;
}

if (process.argv[1]===new URL(import.meta.url).pathname) {
    const [, , input,output]=process.argv;
    if (!input||!output) throw Error('Usage: node alien/bake.mjs build/alien/map.bin scenes');
    const scene=alienScene(readFileSync(input));
    const {bytes}=bakeScene({...scene,views:{views:scene.views,sites:scene.sites,mini:scene.mini,flow:scene.flow}});
    mkdirSync(output,{recursive:true});
    writeFileSync(join(output,'city-alien.bin'),bytes);
    writeFileSync(join(output,'sprites-alien.bin'),gzipSync(sprites(scene.map)));
    console.log(`Alien Dimension: ${scene.instances.length} placements, ${bytes.length} bytes`);
}
