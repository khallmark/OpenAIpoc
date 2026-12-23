// The enhanced prop set. It keeps the tags, poses, colors and moving parts of
// the vanilla set, and adds rounded edges, smooth normals, shading in the
// corners and real materials. Each kind has a file in props/enhanced.
import {tall} from './shapes.js';
import {kinds} from './props/enhanced/index.js';

// The order is shared with finishes[] in renderer.js. Walls and floors use the
// same list, see surfaces.js.
export const materials=['matte','paint','chrome','steel','wood','fabric','leather','plastic','glaze','glass',
    'stone','paper','gold','leaf','marble','foliage'];
const code=Object.fromEntries(materials.map((name,i)=>[name,i]));

// How open each point is: the share of short rays over the surface that clear
// the prop itself and the floor. The prop is a grid of one-unit cells.
const W=26, H=36;
function openness(parts) {
    const full=new Uint8Array(W*W*H), cell=(x,y,z)=>Math.floor(x)+1+W*(Math.floor(y)+1+W*(Math.floor(z)+1));
    for (const {data} of parts) for (let i=0;i<data.length;i+=24) {
        const [a,b,c]=[0,8,16].map(j=>[data[i+j],data[i+j+1],data[i+j+2]*tall]);
        const size=Math.max(...[[a,b],[b,c],[c,a]].map(([p,q])=>Math.hypot(p[0]-q[0],p[1]-q[1],p[2]-q[2])));
        const n=Math.min(40,Math.ceil(size/.8));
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
                if (p[2]<2*tall-.4 && d[2]<0) { clear=t/9; break; }
                if (p[0]<0 || p[0]>=24 || p[1]<0 || p[1]>=24 || p[2]>=34) break;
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
//   first   -(ink + 256*material + 4096*turn + 2^20*upright), or +(u + 512*v)
//           in eighths of a texel for leaves cut from the sprite
//   second  128 + normal (9+9 bits) + openness (4 bits)
export function enhance(parts, {name,yaw=0}) {
    const {surface,soft}=kinds.get(name), crease=Math.cos((soft ? 85 : 52)*Math.PI/180);
    const open=openness(parts);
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
                const [u,v]=oct(smooth);
                out.push(data[i],data[i+1],data[i+2],...flat,
                    texture ? Math.round(data[i+6]*8)+512*Math.round(data[i+7]*8) : look,
                    128+u+512*v+2**18*light(at[f*3+j],flat,i));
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
