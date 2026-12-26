// The enhanced prop set. It keeps the tags, poses, colors and moving parts of
// the vanilla set, and adds rounded edges, smooth normals, shading in the
// corners and real materials. Each kind has a file in props/enhanced.
import {names} from '../materials/index.js';
import {BACK} from './backs.js';
import {clip, tall} from './shapes.js';
import {kinds} from './props/enhanced/index.js';

// Walls and floors use the same list, see ../materials.
export const materials=names.slice(1,names.indexOf('light'));
const code=Object.fromEntries(materials.map((name,i)=>[name,i]));

// How open each point is: the share of short rays over the surface that clear
// the prop itself and the floor. The prop is a grid of one-unit cells, and
// `span` is its size in map tiles. A prop that `hangs` or goes on through the floor
// has nothing dark under it. One that lies `over` its edge reaches that far past it.
function openness(parts, [w,d,h], {hangs,over=0}) {
    const X=24*w+over, Y=24*d+over, Z=34+20*tall*(h-1), W=X+over+2, D=Y+over+2, H=Math.ceil(Z)+2, most=40*Math.max(w,d,h);
    const full=new Uint8Array(W*D*H), cell=(x,y,z)=>Math.floor(x+over)+1+W*(Math.floor(y+over)+1+D*(Math.floor(z)+1));
    for (const {data} of parts) for (let i=0;i<data.length;i+=24) {
        const [a,b,c]=[0,8,16].map(j=>[data[i+j],data[i+j+1],data[i+j+2]*tall]);
        const size=Math.max(...[[a,b],[b,c],[c,a]].map(([p,q])=>Math.hypot(p[0]-q[0],p[1]-q[1],p[2]-q[2])));
        const n=Math.min(most,Math.ceil(size/.8));
        for (let u=0;u<=n;u++) for (let v=0;v<=n-u;v++) {
            const p=[0,1,2].map(k=>a[k]+(b[k]-a[k])*u/n+(c[k]-a[k])*v/n);
            full[cell(...p)]=1;
        }
    }
    const rays=Array.from({length:20},(_,i)=>{
        const z=1-(2*i+1)/20, r=Math.sqrt(1-z*z), a=i*2.399963;
        return [r*Math.cos(a),r*Math.sin(a),z];
    });
    return (x,y,z,n)=>{
        let open=0, sum=0;
        for (const d of rays) {
            const facing=d[0]*n[0]+d[1]*n[1]+d[2]*n[2];
            if (facing<.15) continue;
            sum+=facing;
            let clear=1;
            for (let t=1.6;t<7;t+=.9) {
                const p=[x+d[0]*t+n[0]*.4,y+d[1]*t+n[1]*.4,z*tall+d[2]*t+n[2]*.4];
                if (!hangs && p[2]<2*tall-.4 && d[2]<0) { clear=t/9; break; }
                if (p[0]<-over || p[0]>=X || p[1]<-over || p[1]>=Y || p[2]>=Z) break;
                if (full[cell(...p)]) { clear=t/9; break; }
            }
            open+=facing*clear;
        }
        return sum ? open/sum : 1;
    };
}

const oct=([x,y,z])=>{
    const n=Math.abs(x)+Math.abs(y)+Math.abs(z);
    let u=x/n, v=y/n;
    if (z<0) [u,v]=[(1-Math.abs(v))*(u<0 ? -1 : 1),(1-Math.abs(u))*(v<0 ? -1 : 1)];
    return [u,v].map(e=>Math.round((e*.5+.5)*510));
};

// Repack finished parts. The two texture numbers of each vertex carry the
// surface instead; the vertex shader in renderer.js takes them apart:
//   first   -(ink + 256*material + 4096*turn + 2^20*upright + 2^21*dull), or +(u + 512*v)
//           in eighths of a texel for leaves cut from the sprite
//   second  128 + normal (9+9 bits) + openness (4 bits)
// Clipping blends numbers, so an object is shaded whole, cut, and packed last.
// `coat` holds each vertex's place on its model's picture, or -1 for none. A part that
// joins several files lists the others in `also`; file n adds 2n to the second number. Parts
// that shine have no picture: theirs is -2 - shine and -1 - roughness. A casino game
// adds 2 + 2*code to the first number, see casino.js.
const pack=parts=>parts.map(({data,motion,model,also,levels})=>{
    const out=[], coat=model && [];
    for (let i=0;i<data.length;i+=14) {
        const [u,v]=oct(data.slice(i+8,i+11)), look=data[i+6];
        out.push(...data.slice(i,i+6),look<0 ? look : Math.round(look*8)+512*Math.round(data[i+7]*8),
            128+u+512*v+2**18*Math.round(data[i+11]));
        coat?.push(data[i+12],data[i+13]);
    }
    return {data:out,motion,model,also,coat,levels:levels?.map(({error,...level})=>({...pack([level])[0],error}))};
});
export const enhance=(parts,copy)=>pack(shade(parts,copy));

// The part of a shaded object inside one map tile, or up to `over` units past its
// sides, and in the storeys it `rises` over. A turning part stays whole on the tile
// that holds its pivot, so its blades never tear along tile edges.
function cut(parts, origin, over=0, rises=0) {
    return parts.map(({data,motion,model,also,levels,error})=>{
        if (motion?.kind==='spin') {
            const step=[24,24,20], shift=origin.map((v,k)=>v*step[k]);
            if (!motion.pivot.every((v,k)=>v>=shift[k] && v<shift[k]+step[k]*(k===2 ? 1+rises : 1)))
                return {data:[],motion,model,also};
            const moved=data.slice();
            for (let i=0;i<moved.length;i+=14) for (let k=0;k<3;k++) moved[i+k]-=shift[k];
            return {data:moved,motion:{...motion,pivot:motion.pivot.map((v,k)=>v-shift[k])},model,also};
        }
        const out=[];
        for (let i=0;i<data.length;i+=42) {
            let poly=[0,14,28].map(j=>data.slice(i+j,i+j+14));
            for (let axis=0;axis<3 && poly.length;axis++) {
                const low=origin[axis]*(axis===2 ? 20 : 24), past=axis===2 ? 0 : over;
                poly=clip(poly,axis,low-past,1);
                if (poly.length) poly=clip(poly,axis,low+past+(axis===2 ? 20*(1+rises) : 24),-1);
                poly=poly.map(p=>p.map((v,k)=>k===axis ? v-low : v));
            }
            for (let j=2;j<poly.length;j++) out.push(...poly[0],...poly[j-1],...poly[j]);
        }
        // A level that has nothing left in this tile gets a point. Without corners the
        // old sprite would be drawn.
        if (!out.length && error) for (let i=0;i<3;i++) out.push(0,0,0,...data.slice(3,14));
        return {data:out,motion,model,also,error,levels:out.length && levels ? cut(levels,origin,over,rises) : undefined};
    });
}

// One set of parts for each tile of an object that spans several. `bodies` is a
// model from the library, already in place, at each level of detail. `rises` counts
// the storeys the object stands into above its own tiles. Its top tile draws that part.
export function enhanceWhole(parts, {name,yaw,span:[w,d,h],rises=0}, origins, bodies) {
    const span=[w,d,h+rises];
    const whole=parts ? shade(parts,{name,yaw,span}) : [];
    if (bodies) {
        // What stands still joins the first part. Its blades, screens, lamps, beams and
        // clear panes follow, and have no simpler levels.
        const [still={data:[],motion:null}]=whole, [{model,also}]=bodies, shaded=shadeModel(bodies,{name,yaw,span});
        const [full,...levels]=shaded.map((moves,i)=>({...still,data:still.data.concat(moves.get(null) ?? []),model,also,error:bodies[i].error}));
        whole[0]={...full,levels};
        for (const kind of ['spin','screen','lamp','beam','clear']) if (shaded[0].has(kind)) {
            const {alpha,spin}=bodies[0].faces.find(f=>f.moves===kind);
            whole.push({data:shaded[0].get(kind),motion:{kind,...(kind==='clear' && {alpha}),...spin},model,also});
        }
    }
    // Not every tile holds some of each moving part.
    return origins.map(origin=>pack(cut(whole,origin,kinds.get(name)?.over,origin[2]===h-1 ? rises : 0).filter(({data},i)=>!i || data.length)));
}

// A library model brings its own normals and pictures. Its vertices come sorted by
// how they move, with null for those that stand still. Every level is as open to
// the light as the full model, so a change of level does not change the shade.
function shadeModel(bodies, {name,yaw=0,span}) {
    // Light reaches what stands behind a clear pane or a turning blade.
    const solid=bodies[0].faces.filter(f=>f.moves!=='clear' && f.moves!=='spin').flatMap(({corners})=>corners.flatMap(c=>[...c.at,0,0,0,0,0]));
    // A rubble pile belongs to no kind.
    const kind=kinds.get(name) ?? {}, open=openness([{data:solid}],span,kind), seen=new Map();
    return bodies.map(({faces})=>shadeFaces(faces,yaw,open,seen,kind.dull));
}
function shadeFaces(faces, yaw, open, seen, dull) {
    const parts=new Map(), flats=faces.map(({corners:[a,b,c]})=>{
        const [u,v]=[b,c].map(p=>[0,1,2].map(k=>(p.at[k]-a.at[k])*(k===2 ? tall : 1)));
        const n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]], size=Math.hypot(...n);
        // The maps are mirrored, which turns the order of the corners round.
        return size>1e-9 ? n.map(e=>-e/size) : null;
    });
    faces.forEach(({corners,ink,surface,coated,shine,rough,game,picture=0,moves=null},f)=>{
        const flat=flats[f];
        if (!flat) return;
        if (!parts.has(moves)) parts.set(moves,[]);
        const data=parts.get(moves);
        const look=-(ink+256*code[surface]+4096*(Math.round(((yaw%360+360)%360)*256/360)%256)+(dull ? 2**21 : 0));
        for (const {at,normal,uv} of corners) {
            const key=[...at,...normal].map(v=>Math.round(v*200)).join();
            if (moves!=='spin' && !seen.has(key)) seen.set(key,Math.round(15*open(...at,normal)));
            data.push(...at,...flat,look,0,...normal,moves==='spin' ? 15 : seen.get(key),...(coated ? [uv[0],uv[1]+2*picture] : game!==undefined ? [uv[0]+2*game+2,uv[1]] : shine ? [-2-shine,-1-rough] : [-1,-1]));
        }
    });
    return parts;
}

// Each vertex keeps its position, flat normal, texture pair, smooth normal,
// openness and place on a picture, which only library models have.
function shade(parts, {name,yaw=0,span=[1,1,1]}) {
    const {surface,soft,...reach}=kinds.get(name), crease=Math.cos((soft ? 85 : 52)*Math.PI/180);
    const open=openness(parts,span,reach);
    const a=yaw*Math.PI/180, c=Math.cos(a), s=Math.sin(a);
    return parts.map(({data,keys,motion})=>{
        const count=data.length/24, corners=new Map(), area=new Float64Array(count), at=[];
        for (let f=0;f<count;f++) {
            const p=[0,8,16].map(j=>[data[f*24+j],data[f*24+j+1],data[f*24+j+2]*tall]);
            const u=p[1].map((v,k)=>v-p[0][k]), v=p[2].map((v,k)=>v-p[0][k]);
            area[f]=Math.hypot(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]);
            p.forEach((q,j)=>{
                const key=q.map(v=>Math.round(v*200)).join();
                at.push(key);
                if (!corners.has(key)) corners.set(key,[]);
                corners.get(key).push(f);
            });
        }
        const out=[], seen=new Map();
        // A turning blade cannot keep the shade of one position.
        const light=(key,flat,i)=>{
            if (motion) return 15;
            key+=oct(flat);
            if (!seen.has(key)) seen.set(key,Math.round(15*open(data[i],data[i+1],data[i+2],flat)));
            return seen.get(key);
        };
        for (let f=0;f<count;f++) {
            const flat=[data[f*24+3],data[f*24+4],data[f*24+5]];
            const texture=data[f*24+6]>=0, key=keys?.[f] ?? -data[f*24+6];
            let ink=-data[f*24+6], material=texture ? 'foliage' : surface(key,ink);
            if (Array.isArray(material)) [material,ink]=material;
            // Grain follows the longest side of a face.
            const span=[0,1,2].map(k=>{
                const v=[0,8,16].map(j=>{
                    const [x,y,z]=[data[f*24+j],data[f*24+j+1],data[f*24+j+2]*tall];
                    return [c*x+s*y,c*y-s*x,z][k];
                });
                return Math.max(...v)-Math.min(...v);
            });
            const way=span.indexOf(Math.max(...span));
            const turn=Math.round((((yaw+(way===1 ? 90 : 0))%360+360)%360)*256/360)%256;
            const look=-(ink+256*code[material]+4096*turn+(way===2 ? 2**20 : 0));
            for (let j=0;j<3;j++) {
                const i=f*24+j*8, n=[0,0,0];
                for (const g of corners.get(at[f*3+j])) {
                    const m=[data[g*24+3],data[g*24+4],data[g*24+5]];
                    if (m[0]*flat[0]+m[1]*flat[1]+m[2]*flat[2]<crease) continue;
                    for (let k=0;k<3;k++) n[k]+=m[k]*area[g];
                }
                const size=Math.hypot(...n), smooth=size>1e-9 ? n.map(v=>v/size) : flat;
                out.push(data[i],data[i+1],data[i+2],...flat,
                    ...(texture ? [data[i+6]%BACK,data[i+7]] : [look,0]),...smooth,light(at[f*3+j],flat,i),-1,-1);
            }
        }
        return {data:out,motion};
    });
}

// The light a lit prop throws on its surroundings: the average color, place and
// direction of its screens and lamps, or its beam when it has one.
export function glowOf(parts, inks) {
    const beam=parts.filter(p=>p.motion?.kind==='beam');
    const lit=beam.length ? beam : parts.filter(p=>['lamp','screen'].includes(p.motion?.kind));
    if (!lit.length) return null;
    const at=[0,0,0], way=[0,0,0], color=[0,0,0];
    let n=0, area=0;
    for (const {data} of lit) for (let i=0;i<data.length;i+=8) {
        if (i%24===0) {
            const [u,v]=[8,16].map(j=>[0,1,2].map(k=>(data[i+j+k]-data[i+k])*(k===2 ? tall : 1)));
            area+=Math.hypot(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])/2;
        }
        const rgb=inks[Math.abs(data[i+6])&255] ?? 0;
        for (let k=0;k<3;k++) {
            at[k]+=data[i+k];
            way[k]+=data[i+3+k];
            color[k]+=(rgb>>(16-8*k)&255)/255;
        }
        n++;
    }
    const top=Math.max(...color), long=Math.hypot(...way) || 1;
    // A copier's small panel throws far less light than an arcade screen.
    const bright=Math.sqrt(Math.min(1,area/60));
    return {at:at.map((v,k)=>v/n+(beam.length ? 0 : way[k]/long*4)),color:color.map(v=>v/top),
        power:beam.length ? .8 : .7*bright,radius:beam.length ? 70 : 24+28*bright};
}
