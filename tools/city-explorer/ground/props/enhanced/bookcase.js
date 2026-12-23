import {flip, outline, rows, shelves} from '../office.js';
import {relief} from './parts.js';

// Closed ends stand back by `set`, so the plinth and crown can wrap round them.
const wood=116, light=115, gilt=169, inset=118, dark=180, lining=66, lip=.55, side=.8, set=.45, end=set+side;

// A cased bookcase: molded plinth and crown along the fronts, raised panels
// in frame-and-panel ends, nosed shelves and rounded, banded spines. Open
// ends stop flush, so halves and runs still meet in one plane.
function bookcase(k,{kinds,ends='cc',empty=false,mirror=false}) {
    const edges=(kinds ? outline.corner(kinds) : outline.straight(ends)).map(([p,kind],i,all)=>{
        const q=all[(i+1)%all.length][0], length=Math.hypot(q[0]-p[0],q[1]-p[1]);
        return {p,kind,length,t:[(q[0]-p[0])/length,(q[1]-p[1])/length]};
    });
    edges.forEach((e,i)=>{
        e.n=[-e.t[1],e.t[0]];
        e.last=edges.at(i-1);
        e.next=edges[(i+1)%edges.length];
        e.notch=e.last.t[0]*e.t[1]-e.last.t[1]*e.t[0]<0;
    });
    // u runs along an edge, v goes into the case.
    const along=(e,draw)=>k.within(([u,v,z])=>[e.p[0]+u*e.t[0]+v*e.n[0],e.p[1]+u*e.t[1]+v*e.n[1],z],draw);
    const clear=(e,size,notch)=>[e.notch ? notch : size[e.last.kind],e.length-(e.next.notch ? notch : size[e.next.kind])];

    // A slab of the footprint. Edges of the kinds in `wrap` follow a profile of [z, setback].
    function slab(rings,tuck,ink,wrap='f') {
        const at=rings.map(([z,cut])=>edges.map(e=>{
            const a=wrap.includes(e.last.kind) ? cut : tuck[e.last.kind], b=wrap.includes(e.kind) ? cut : tuck[e.kind];
            return [e.p[0]+a*e.last.n[0]+b*e.n[0],e.p[1]+a*e.last.n[1]+b*e.n[1],z];
        }));
        for (let i=1;i<at.length;i++) edges.forEach((e,j)=>{
            const m=(j+1)%edges.length, quad=[at[i-1][j],at[i-1][m],at[i][m],at[i][j]];
            const mid=[0,1,2].map(a=>quad.reduce((s,p)=>s+p[a],0)/4);
            k.face(quad,[mid[0]+e.n[0],mid[1]+e.n[1],mid[2]],ink);
        });
        for (const [ring,z] of [[at[0],1],[at.at(-1),-1]]) {
            const mid=[0,1].map(a=>ring.reduce((s,p)=>s+p[a],0)/ring.length);
            k.face(ring,[...mid,ring[0][2]+z],ink);
        }
    }

    const tuck={b:.5,c:set+.4,o:0};
    // A plinth board with a rounded top edge stands under the bottom shelf.
    slab([[0,.25],[.72,.25],[.8,.3],[.9,.38],[.96,.45]],tuck,wood,'fc');
    // Every shelf has a rounded nosing.
    for (const z of shelves) slab([[z-.75,lip+.08],[z-.68,lip],[z-.1,lip],[z,lip+.1]],tuck,empty ? lining : wood);
    // The crown: frieze, bead, cove, fascia and a rounded top.
    slab([[16.3,.42],[16.45,.42],[16.5,.34],[16.58,.31],[16.66,.36],[16.72,.3],[16.84,.2],[16.96,.1],[17.06,.03],[17.1,0],
        [17.55,0],[17.66,.04],[17.75,.12],[17.8,.25]],{b:0,o:0},light,'fc');

    for (const e of edges) along(e,()=>{
        if (e.kind==='c') {
            // A frame of stiles and rails holds a raised, fielded panel.
            const [a,b]=clear(e,{f:set,b:0},0), w=1.4;
            k.box([a,set,0],[a+w,end,16.3],wood);
            k.box([b-w,set,0],[b,end,16.3],wood);
            for (const [z,Z] of [[0,1.9],[15.1,16.3]]) k.box([a+w,set,z],[b-w,end,Z],wood);
            k.within(([u,v,z])=>[u,-v,z],()=>relief(k,[a+w,1.9],[b-w,15.1],[[0,-set-.45],[0,-set-.32],[.55,-set-.1],[.7,-set-.05]],inset));
            k.box([a+w,set+.45,1.9],[b-w,end-.1,15.1],inset);
        }
        if (e.kind==='b') {
            // Boards line the back, each groove a dark line.
            const [a,b]=clear(e,{c:end,o:0,b:.3,f:lip},-.65);
            k.box([a,.3,0],[b,.65,16.3],lining);
            for (let u=a+2.4;u<b-1;u+=2.4) k.face([[u-.05,.67,1],[u+.05,.67,1],[u+.05,.67,16.2],[u-.05,.67,16.2]],[u,0,8],dark);
            const [c,d]=clear(e,{c:end,o:0,b:0,f:lip},0);
            for (const [z,Z] of [[0,1.9],[15.1,16.3]]) k.box([c,0,z],[d,.3,Z],dark);
            k.box([(c+d)/2-.8,0,1.9],[(c+d)/2+.8,.3,15.1],dark);
        }
    });
    if (empty) return;

    // At an outside corner the first row stops behind the end of the second.
    edges.filter(e=>e.kind==='f').forEach((e,row)=>along(e,()=>{
        const face='ab'[mirror ? 1-row : row];
        const [a,b]=clear(e,{c:end+.05,o:.05,b:.75,f:row ? 1.1 : 8.1},e.last.kind==='f' ? -1.1 : .05);
        k.within(([s,d,z])=>[b-s,d,z],()=>shelves.forEach((z,level)=>shelve(k,rows[level],row*5,b-a,z,`${face}${level}`)));
    }));
}

function shelve(k,row,skip,room,z,name) {
    let s=0;
    const list=[...row.slice(skip),...row.slice(0,skip)];
    list.forEach(([w,h,tone,lean],i)=>{
        if (Array.isArray(h)) {
            if (s+w>room) return;
            h.forEach((t,j)=>k.box([s+.1+j%2*.3,1.2+j%3*.3,z+j*.72],[s+w-.15-j%3*.35,7.6,z+j*.72+.7],name+t));
            s+=w;
            return;
        }
        // Upright books settle a little out of true.
        lean??=i*5%7*.4;
        const a=lean*Math.PI/180, tip=(h ?? 0)*k.tall*Math.sin(a), wide=w*Math.cos(a)+tip;
        if (s+wide>room) return;
        if (h) k.within(([x,y,v])=>[s+tip+x*Math.cos(a)-v*k.tall*Math.sin(a),y,z+(x*Math.sin(a)+v*k.tall*Math.cos(a))/k.tall],
            ()=>book(k,w-.05,h,1.05+(i*7%5)*.14,name+tone,name[0]+'label',i%3!==1));
        s+=wide+.01;
    });
    if (room-s>.6) k.within(([x,y,v])=>[room-x,y,z+v],()=>book(k,Math.min(room-s,1.5)-.05,3.5,1.2,name+3,name[0]+'label',false));
}

// A rounded spine between two covers that stand a hair proud of the pages.
// Titled books get a label and two raised, gilt bands.
export function book(k,w,h,d,ink,label,titled) {
    const arc=[[0,d+.28],[w*.15,d+.06],[w*.5,d],[w*.85,d+.06],[w,d+.28]], plan=[[0,7.7],...arc,[w,7.7]];
    k.loft([0,h].map(z=>plan.map(p=>[...p,z])),ink,{caps:false,open:true});
    k.face(plan.map(p=>[...p,h-.05]),[w/2,4,0],ink[0]+'page');
    if (!titled) return;
    k.face([[w*.28,h*.6],[w*.72,h*.6],[w*.72,h*.8],[w*.28,h*.8]].map(([x,z])=>[x,d-.03,z]),[w/2,4,h*.7],label);
    for (const b of [h*.1,h*.86]) k.loft([[b,0],[b+.07,.1],[b+.14,0]].map(([z,out])=>arc.slice(1,4).map(([x,y])=>[x,y-out,z])),gilt,{caps:false,open:true});
}

export default {
    name:'Bookcase',
    surface:key=>typeof key!=='string' ? (key===66 ? 'matte' : key===gilt ? 'gold' : 'wood') : /label|page/.test(key) ? 'paper' : 'leather',
    build:flip(bookcase),
};
