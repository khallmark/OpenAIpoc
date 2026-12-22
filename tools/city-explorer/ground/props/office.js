// Filing cabinets and bookcases.
const green={paint:103,front:221}, blue={paint:101,front:221};

function cabinet(k) {
    // The dark core shows as a recess between the tiers and as the plinth.
    k.box([-5.9,-5.8,0],[5.9,5.7,17],241);
    for (const z of [.7,6.45,12.2]) {
        k.box([-6.45,-6.25,z],[6.45,6.15,z+4.95],'paint',.35);
        k.box([-6.65,-6.4,z+4.85],[6.65,6.4,z+5.5],'paint',.35);
        k.box([-5.6,6,z+.45],[5.6,6.75,z+4.45],'front',.3);
        // A label holder sits above a bent pull.
        k.box([-1.8,6.7,z+3],[1.8,6.95,z+3.9],41);
        k.box([-1.45,6.9,z+3.15],[1.45,7.02,z+3.75],230);
        k.tube([[-1.9,6.7,z+1.9],[-1.9,7.5,z+1.8],[1.9,7.5,z+1.8],[1.9,6.7,z+1.9]],.3,240,6);
    }
    // One lock secures the whole stack.
    k.tube([[4.4,6.6,15.7],[4.4,7,15.7]],.45,236,8);
}

// Bookcases. A footprint lists its corners with the inside on the left of
// each edge, and says what every edge is: front, back, closed end or open end.
// Double cases are two halves whose open ends meet in the middle.
const half=11.999, deep=10.7, leg=deep-half;
export const outline={
    straight:ends=>[[[-half,-deep/2],'b'],[[half,-deep/2],ends[1]],[[half,deep/2],'f'],[[-half,deep/2],ends[0]]],
    // Corner outlines start at the notch, so a fan of triangles fills them.
    corner:kinds=>[[leg,leg],[leg,half],[-half,half],[-half,-half],[half,-half],[half,leg]].map((p,i)=>[p,kinds[i]]),
};
const wood=116, light=115, board=116, inset=118, dark=180, lining=66;
const lip=.55, side=.8;
export const shelves=[11.9,6.8,1.75];

// Width, height, tone, and degrees of lean to the left. A lone width is a
// gap, and a list of tones is a pile lying flat.
export const rows=[
    [[2.2,3.7,0],[2.2,3.7,0],[1.6,3.2,1],[2.6,4,1],[1.5,3.6,2],[1.5,3.6,2],[1.5,3.3,3,11],[.8],[2.2,3.9,3],[2.2,3.9,3],[1.8,3.4,2]],
    [[1.9,3.9,0],[2.6,3.5,0],[1.8,3.9,1],[1.8,3.9,1],[1.8,3.9,1],[1],[1.5,3.1,2],[2.2,4,2],[1.7,3.6,3],[1.7,3.6,3],[1.7,3.6,3],[1.4,3.2,2,9]],
    [[1.9,3.8,0],[2.7,4,1],[1.5,3.3,0],[2.1,3.7,1],[1.5,3.4,2,12],[2,3.9,2],[2,3.9,2],[.4],[5,[3,4,3]],[1.7,3.8,1]],
];

function bookcase(k,{kinds,ends='cc',empty=false,mirror=false}) {
    const edges=(kinds ? outline.corner(kinds) : outline.straight(ends)).map(([p,kind],i,all)=>{
        const q=all[(i+1)%all.length][0], length=Math.hypot(q[0]-p[0],q[1]-p[1]);
        return {p,kind,length,t:[(q[0]-p[0])/length,(q[1]-p[1])/length]};
    });
    edges.forEach((e,i)=>{
        e.n=[-e.t[1],e.t[0]];
        e.last=edges.at(i-1);
        e.next=edges[(i+1)%edges.length];
        // A notch is where the outline turns right.
        e.notch=e.last.t[0]*e.t[1]-e.last.t[1]*e.t[0]<0;
    });
    // Draw against one edge: u runs along it, v goes into the case.
    const along=(e,draw)=>k.within(([u,v,z])=>[e.p[0]+u*e.t[0]+v*e.n[0],e.p[1]+u*e.t[1]+v*e.n[1],z],draw);
    // How far to stay clear of each end of an edge.
    const clear=(e,size,notch)=>[
        e.notch ? notch : size[e.last.kind],
        e.length-(e.next.notch ? notch : size[e.next.kind]),
    ];

    // A slab of the whole footprint. Only the given insets move its edges.
    function slab(rings,inset,ink) {
        const at=rings.map(([z,cut])=>edges.map(e=>{
            const a=e.last.kind==='f' ? cut : inset[e.last.kind], b=e.kind==='f' ? cut : inset[e.kind];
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

    const tuck={b:.5,c:.4,o:0};
    slab([[0,1.3],[1.1,1.3]],tuck,dark);
    for (const z of shelves) slab([[z-.75,lip],[z-.13,lip],[z,lip+.1]],tuck,empty ? lining : board);
    slab([[16.3,.5],[16.65,.45],[16.95,.05],[17.5,0],[17.8,.3]],{b:0,c:0,o:0},light);

    for (const e of edges) along(e,()=>{
        if (e.kind==='c') {
            const [a,b]=clear(e,{f:lip-.1,b:0},0), w=1.4;
            k.box([a,0,0],[a+w,side,16.3],wood);
            k.box([b-w,0,0],[b,side,16.3],wood);
            for (const [z,Z] of [[0,1.9],[15.1,16.3]]) k.box([a+w,0,z],[b-w,side,Z],wood);
            k.box([a+w,.25,1.9],[b-w,side-.1,15.1],inset);
        }
        if (e.kind==='b') {
            const [a,b]=clear(e,{c:side,o:0,b:.3,f:lip},-.65);
            k.box([a,.3,0],[b,.65,16.3],lining);
            const [c,d]=clear(e,{c:side,o:0,b:0,f:lip},0);
            for (const [z,Z] of [[0,1.9],[15.1,16.3]]) k.box([c,0,z],[d,.3,Z],dark);
            k.box([(c+d)/2-.8,0,1.9],[(c+d)/2+.8,.3,15.1],dark);
        }
    });
    if (empty) return;

    // At an outside corner the first row stops behind the end of the second.
    edges.filter(e=>e.kind==='f').forEach((e,row)=>along(e,()=>{
        const face='ab'[mirror ? 1-row : row];
        const [a,b]=clear(e,{c:side+.05,o:.05,b:.75,f:row ? 1.1 : 8.1},e.last.kind==='f' ? -1.1 : .05);
        // The list reads from the viewer's left, which is the far end.
        k.within(([s,d,z])=>[b-s,d,z],()=>shelves.forEach((z,level)=>shelve(k,rows[level],row*5,b-a,z,`${face}${level}`)));
    }));
}

function shelve(k,row,skip,room,z,name) {
    let s=0;
    const list=[...row.slice(skip),...row.slice(0,skip)];
    list.forEach(([w,h,tone,lean=0],i)=>{
        if (Array.isArray(h)) {
            if (s+w>room) return;
            h.forEach((t,j)=>k.box([s+.1+j%2*.3,1.2+j%3*.3,z+j*.72],[s+w-.15-j%3*.35,7.6,z+j*.72+.7],name+t));
            s+=w;
            return;
        }
        const a=lean*Math.PI/180, tip=(h ?? 0)*k.tall*Math.sin(a), wide=w*Math.cos(a)+tip;
        if (s+wide>room) return;
        if (h) k.within(([x,y,v])=>[s+tip+x*Math.cos(a)-v*k.tall*Math.sin(a),y,z+(x*Math.sin(a)+v*k.tall*Math.cos(a))/k.tall],
            ()=>book(k,w-.05,h,1.05+(i*7%5)*.14,name+tone,name[0]+'label',i%3!==1));
        s+=wide+.01;
    });
    // A slim volume closes what is left.
    if (room-s>.6) k.within(([x,y,v])=>[room-x,y,z+v],()=>book(k,Math.min(room-s,1.5)-.05,3.5,1.2,name+3,name[0]+'label',false));
}

// A rounded spine, two covers and the page edges on top. The back stands
// against the lining.
function book(k,w,h,d,ink,label,titled) {
    const plan=[[0,7.7],[0,d+.3],[w*.22,d],[w*.78,d],[w,d+.3],[w,7.7]];
    k.loft([0,h].map(z=>plan.map(p=>[...p,z])),ink,{caps:false,open:true});
    k.face(plan.map(p=>[...p,h]),[w/2,4,0],ink[0]+'page');
    if (titled) k.face([[w*.22,h*.62],[w*.78,h*.62],[w*.78,h*.82],[w*.22,h*.82]].map(([x,z])=>[x,d-.04,z]),[w/2,4,h*.7],label);
}

// Four tones for each shelf, top to bottom.
const books=(face,label,page,...tones)=>Object.assign({[face+'label']:label,[face+'page']:page},...tones.map((row,i)=>
    Object.fromEntries(row.map((ink,j)=>[`${face}${i}${j}`,ink]))));
const bright=(face='a')=>books(face,233,19,[200,105,216,163],[105,20,51,222],[105,163,216,230,224]);
const swapped=(face='a')=>books(face,233,19,[163,216,105,200],[92,222,58,20],[230,216,163,105,224]);
const navy=books('a',233,19,[199,106,201,218],[106,94,60,219],[106,204,218,230,224]);
const burgundy=(face='a')=>books(face,115,92,[78,165,128,64],[229,183,165,128],[244,88,229,183,78]);
const inky=books('a',115,92,[205,244,204,64],[128,244,206,59],[165,78,59,45,165]);
const forest=books('a',115,92,[205,88,64,106],[64,84,165,128],[63,88,14,106,88]);

const inner={kinds:'fcbbcf'}, outer={kinds:'bcffcb'}, turned={kinds:'bcfbcf'}, mirrored={...turned,mirror:true};
export const flip=make=>(k,shape)=>shape.mirror ? k.within(([x,y,z])=>[y,x,z],()=>make(k,shape)) : make(k,shape);
// Fronts face +y against the y=0 wall, or +x against the x=0 wall.
const south={at:[12,5.36],yaw:0}, east={at:[5.36,12],yaw:270};
const first={ends:'co'}, second={ends:'oc'}, single={ends:'cc'};

export default [{name:'Filing cabinet',build:cabinet,tags:{
    '01F146':{at:[9.5,12.5],yaw:255,look:green},'01F147':{at:[10,12],yaw:15,look:green},'01F148':{at:[10,12],yaw:285,look:green},'01F149':{at:[10,12],yaw:345,look:green},
    '02F51':{at:[10,12],yaw:15,look:green},'02F52':{at:[10,12],yaw:285,look:green},'02F53':{at:[10,12],yaw:345,look:green},'06F80':{at:[10,12],yaw:285,look:green},'06F81':{at:[10,12],yaw:345,look:green},
    '07F100':{at:[10,12],yaw:345,look:green},'10F120':{at:[9.5,12.5],yaw:255,look:green},
    '08F158':{at:[9.5,12.5],yaw:255,look:blue},'08F159':{at:[10,12],yaw:15,look:blue},'08F160':{at:[10,12],yaw:285,look:blue},'08F161':{at:[10,12],yaw:345,look:blue},
    '06F172':{at:[6.8,17.4,3.22],yaw:345,lean:[7.9,13.9],scale:0.9,look:green},
    '06F173':{at:[12.96,15.96,2.89],yaw:315,lean:[16,0],scale:0.9,look:green},
    '06F174':{at:[13.7,10.2,3.23],yaw:255,lean:[13.8,-8.2],scale:0.9,look:green},
    '06F175':{at:[13.6,10.1,3.22],yaw:285,lean:[7.9,-13.9],scale:0.9,look:green},
}},{name:'Bookcase',build:flip(bookcase),tags:{
    '01F195':{at:[12,12],yaw:0,shape:inner,look:{...burgundy('a'),...bright('b')}},
    '01F197':{at:[12,12],yaw:180,shape:outer,look:{...burgundy('a'),...bright('b')}},
    '01F198':{at:[12,12],yaw:90,shape:mirrored,look:{...bright('a'),...burgundy('b')}},
    '01F199':{at:[12,12],yaw:270,shape:turned,look:{...bright('a'),...burgundy('b')}},
    '01F196':{...south,shape:single,look:swapped()},'07F145':{...south,shape:single,look:swapped()},
    '01F204':{...south,shape:first,look:bright()},'01F210':{...south,shape:first,look:bright()},
    '01F203':{...south,shape:second,look:bright()},'01F209':{...south,shape:second,look:bright()},
    '07F147':{...south,shape:second,look:navy},
    '01F201':{...east,shape:single,look:inky},'07F144':{...east,shape:single,look:inky},
    '07F143':{...east,shape:single,look:burgundy()},
    '01F205':{...east,shape:first,look:forest},'07F149':{...east,shape:first,look:forest},
    '01F206':{...east,shape:second,look:burgundy()},'07F150':{...east,shape:second,look:burgundy()},
    '07F151':{...east,shape:{...first,empty:true}},'07F152':{...east,shape:{...second,empty:true}},
}}];
