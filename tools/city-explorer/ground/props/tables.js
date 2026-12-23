// Desks, steel tables, and round tables with their stools.

// A hair under half a cell, so a turned copy never rounds past the edge.
export const edge=11.999;

// ---- Wood desks. Two cells make one desk: they butt at the bare end of the top.

// The outline runs around the desk from the lower front edge. The grain
// follows the length, so the planks match up across the joint.
const planks=[91,90,91,90,89,90,89,90,89,90];
const grain=[10,8.6,7.1,5.9,3.6,1.4,-1.2,-3.9,-6.2,-8.1,-10];

export function deskTop(k, joint) {
    const side=[[10,11.85],[10,12.2],[10,12.42],[10,12.8]];
    const outline=[[9.7,11.6],...side,...grain.map((y,i)=>[i===0 ? 9.7 : i===10 ? -9.7 : y,13]),
        ...side.toReversed().map(([y,z])=>[-y,z]),[-9.7,11.6]];
    const ring=(x,trim)=>outline.map(([y,z])=>[x*joint,
        Math.max(trim-10,Math.min(10-trim,y)),Math.max(11.6+trim*.6,Math.min(13-trim*.6,z))]);
    const ink=(band,j)=>{
        if (j>=5 && j<15) return band===1 && j%4===1 ? 91 : planks[j-5];
        return j===20 ? 167 : [181,182,91,182,90][j<5 ? j : 19-j] ?? 182;
    };
    k.loft([ring(.1-edge,.3),ring(.4-edge,0),ring(-3.5,0),ring(edge,0)],ink);
    // The pale band carries on across the finished end.
    k.box([Math.min(-edge*joint,(.4-edge)*joint),-9.6,12.2],[Math.max(-edge*joint,(.4-edge)*joint),9.6,12.42],91);
}

export const deskLeg=(k,x,y)=>{
    k.box([x-.7,y-.7,.35],[x+.7,y+.7,11.7],90);
    k.box([x-.5,y-.5,0],[x+.5,y+.5,.4],243);
};

export function book(k, at, yaw, [w,d,h], cover) {
    k.at(at,yaw,()=>{
        k.box([-w/2+.1,-d/2+.15,.1],[w/2-.2,d/2-.15,h-.1],231);
        for (const z of [0,h-.12]) k.box([-w/2,-d/2,z],[w/2,d/2,z+.12],cover);
        k.box([-w/2-.12,-d/2,0],[-w/2+.12,d/2,h],cover);
    });
}

const paper=(k,at,yaw,ink=230,h=.1)=>k.at(at,yaw,()=>k.box([-1.9,-2.6,0],[1.9,2.6,h],ink));

function fan(k) {
    const hub=[0,0,15.75], r=3.15;
    const spot=(a,r,y)=>[r*Math.cos(a),y,hub[2]+r*Math.sin(a)/k.tall];
    k.lathe([[0,13],[2.5,13],[2.5,13.2],[2.1,13.4],[.7,13.6],[0,13.6]],231,{at:[0,-.6],sides:12});
    k.tube([[0,-1.2,13.4],[0,-1.7,14.4],[0,-1.6,15.7]],.32,236,5);
    // Motor housing behind the blades.
    const barrel=[[-2.6,.45],[-2.3,.85],[-.9,.95],[-.6,.6]].map(([y,r])=>Array.from({length:8},(_,i)=>spot(i*Math.PI/4,r,y)));
    k.loft(barrel,232);
    for (const y of [.55,-.5]) {
        const rings=Array.from({length:17},(_,i)=>Array.from({length:3},(_,j)=>
            spot(i*Math.PI/8,r+.2*Math.cos(j*Math.PI/1.5),y+.2*Math.sin(j*Math.PI/1.5))));
        k.loft(rings,230,{caps:false});
    }
    for (let i=0;i<8;i++) {
        const a=(i+.5)*Math.PI/4;
        k.tube([spot(a,.5,.95),spot(a,r,.55)],.08,235,3);
        if (i%2) k.tube([spot(a,r,-.5),spot(a,.8,-.9)],.08,235,3);
        else k.tube([spot(a,r,-.5),spot(a,r,.55)],.1,235,3);
    }
    k.loft([[.6,.85],[.6,1],[.4,1.1]].map(([r,y])=>Array.from({length:8},(_,i)=>spot(i*Math.PI/4,r,y))),215);
    k.moving({kind:'spin',pivot:hub,axis:[0,1,0],rate:1.6},()=>{
        for (let i=0;i<4;i++) {
            const a=i*Math.PI/2;
            k.sheet([spot(a-.25,.3,.1),spot(a-.3,1.6,.25),spot(a-.2,2.75,.3),spot(a+.3,2.8,0),spot(a+.65,1.8,-.25),spot(a+.6,.3,-.1)],i%2 ? 113 : 236);
        }
    });
}

export const items={
    fan:k=>k.at([-1,-4.2],-25,()=>fan(k)),
    // Upright binders with an open folder in front.
    folders:k=>{
        [[1.5,4.3,101],[1.1,4.6,231],[1.3,4.4,105],[1.2,4.7,232],[1.4,4.2,220]].reduce((x,[w,h,ink])=>{
            k.box([x+.12,-8.4,13.08],[x+w-.12,-4.5,13+h-.15],230);
            for (const s of [x,x+w-.16]) k.box([s,-8.5,13],[s+.16,-4.3,13+h],ink);
            k.box([x,-4.5,13],[x+w,-4.25,13+h],ink);
            k.box([x+.3,-4.3,13+h*.55],[x+w-.3,-4.18,13+h*.85],17);
            return x+w+.06;
        },-9.3);
        k.at([-4.3,-.4,13],-14,()=>{
            k.box([-3.9,-2.6,0],[3.9,2.6,.12],19);
            k.box([-3.6,-2.3,.1],[-.2,2.3,.4],230);
            k.box([.3,-2.2,.1],[3.5,2.3,.25],231);
        });
        paper(k,[1.3,-3.8,13],24,17);
    },
    papers:k=>{
        k.at([8.4,-6.6,13],8,()=>{
            k.box([-2.3,-2.6,0],[2.3,2.6,.15],153);
            k.box([-2.1,-2.4,.12],[2.2,2.4,.45],230);
            k.box([-2.3,-2.6,.42],[2.3,2.6,.57],153);
        });
        paper(k,[8.2,-.8,13],-24,231,.14);
        paper(k,[7.9,-1,13.12],-8,230);
        book(k,[2.4,-6.6,13],14,[4,5,.9],166);
        book(k,[2.5,-6.5,13.9],-8,[3.6,4.6,.7],114);
        k.at([1.2,-1,13],32,()=>{
            k.box([-2.5,-3,0],[2.5,3,.15],101);
            k.box([-2.2,-2.6,.12],[2.2,2.6,.32],230);
            k.box([-2.5,-3,.3],[2.5,2.7,.45],10);
        });
    },
    books:k=>{
        book(k,[2,-6.4,13],20,[3.6,4.6,1.3],155);
        book(k,[7.6,-4.6,13],-15,[4.2,5.4,.9],164);
        book(k,[7.7,-4.7,13.9],8,[3.8,4.8,.7],90);
        book(k,[5.6,2.6,13],82,[3.6,4.8,1],162);
        book(k,[5.5,2.7,14],70,[3.2,4.4,.6],217);
    },
    stack:k=>{
        book(k,[0,-4,13],5,[4.6,6,1.1],165);
        book(k,[.1,-4,14.1],-6,[4.4,5.8,.9],163);
        book(k,[0,-4.1,15],10,[4.2,5.6,1],217);
    },
};

function drawerEnd(k, item) {
    deskTop(k,1);
    for (const x of [-7.8,5.3]) for (const y of [-7.2,7.2]) deskLeg(k,x,y);
    k.box([-7.4,-7.2,1.5],[4.9,7,11.7],91);
    k.box([-7.2,-7.5,1.4],[4.7,-7.1,11.7],90);
    for (const [z,h] of [[1.8,4.7],[6.8,2.2],[9.3,2]]) {
        k.box([-6.95,6.9,z],[4.45,7.7,z+h],90,.18);
        const y=z+h-1;
        k.tube([[-3.1,7.6,y],[-3.1,8.35,y],[.6,8.35,y],[.6,7.6,y]],.24,240,5);
    }
    for (const y of [-7.2,7.2]) k.box([5.9,y-.35,10.4],[edge,y+.35,11.7],182);
    items[item]?.(k);
}

function legEnd(k, item) {
    deskTop(k,-1);
    for (const y of [-7.2,7.2]) {
        deskLeg(k,7.8,y);
        k.box([-edge,y-.35,10.4],[7.2,y+.35,11.7],182);
    }
    k.box([7.45,-6.6,2.6],[8.15,6.6,3.4],90);
    k.box([7.45,-6.6,10.4],[8.15,6.6,11.7],182);
    items[item]?.(k);
}

// ---- Steel tables. Each top fills its cell, so rows of them read as one counter.
// Yaw follows the grain of the art.

// Brushed streaks wander along the grain, but meet at the cell edges.
const brushed=[236,25,220,236,28,25,236,235,220,25,236,28,220,236,25,220];
const widths=[0,1.7,2.6,4.4,5.5,7.3,8.1,10.2,10.9,12.8,14.5,15.4,17.6,18.9,20.4,22.7,24];

export function steelTop(k, z, e) {
    const c=.06, xs=[c-e,-e*.55,-e*.1,e*.45,e-c];
    const y=(i,j)=>Math.max(c-e,Math.min(e-c,widths[j]*e/12-e+(i%4 && j%16 ? .4*Math.sin(i*2.1+j*1.7) : 0)));
    for (let i=0;i<4;i++) for (let j=0;j<16;j++)
        k.face([[xs[i],y(i,j),z],[xs[i+1],y(i+1,j),z],[xs[i+1],y(i+1,j+1),z],[xs[i],y(i,j+1),z]],[0,0,z-1],brushed[j]);
    // The sheet folds down into a rim and back under itself.
    const ring=(r,h)=>[[-r,-r,h],[r,-r,h],[r,r,h],[-r,r,h]];
    k.loft([ring(e-c,z),ring(e,z-c),ring(e,z-1.3)],25,{caps:false});
    for (const s of [-1,1]) {
        k.face([[-e,s*e,z-1.3],[e,s*e,z-1.3],[e-.7,s*(e-.7),z-1.3],[.7-e,s*(e-.7),z-1.3]],[0,0,z],239);
        k.face([[s*e,-e,z-1.3],[s*e,e,z-1.3],[s*(e-.7),e-.7,z-1.3],[s*(e-.7),.7-e,z-1.3]],[0,0,z],239);
        k.face([[.7-e,s*(e-.7),z-1.3],[e-.7,s*(e-.7),z-1.3],[e-.7,s*(e-.7),z-.4],[.7-e,s*(e-.7),z-.4]],[0,s*e,z-.8],239);
        k.face([[s*(e-.7),.7-e,z-1.3],[s*(e-.7),e-.7,z-1.3],[s*(e-.7),e-.7,z-.4],[s*(e-.7),.7-e,z-.4]],[s*e,0,z-.8],239);
    }
    k.face(ring(e-.7,z-.4),[0,0,z],239);
}

function steelFrame(k, z) {
    for (const x of [-10,10]) for (const y of [-10,10]) {
        k.box([x-.95,y-.95,.5],[x+.95,y+.95,z-.3],238,.2);
        k.lathe([[0,0],[1.15,0],[1.15,.25],[.6,.55]],242,{at:[x,y],sides:8});
    }
    for (const s of [-10,10]) {
        k.box([-9.1,s-.4,z-2.2],[9.1,s+.4,z-.35],239);
        k.box([s-.4,-9.1,z-2.2],[s+.4,9.1,z-.35],239);
    }
}

function steelTable(k) {
    steelTop(k,10.8,edge);
    steelFrame(k,10.8);
}

function shelfTable(k) {
    steelTop(k,16,edge);
    steelFrame(k,16);
    steelTop(k,7.4,10.4);
}

// ---- Round tables and stools, turned from one design at two sizes.

const chrome=[234,236,238,236,234,231];

function pedestal(k, r, h, neck) {
    k.lathe([[0,0],[r,0],[r,.3],[r*.9,.6],[r*.45,.95],[neck+.3,1.5]],band=>[242,239,24,31,24][band],{sides:24});
    k.lathe([[neck+.3,1.5],[neck,1.9],[neck,h-.8],[neck*2,h]],(band,j)=>chrome[j%6],{sides:12});
}

function roundTable(k) {
    pedestal(k,5.3,8.5,.95);
    k.lathe([[0,8.45],[7.9,8.45],[8.7,8.7],[8.8,8.95],[8.7,9.25],[8.3,9.4],[0,9.4]],
        band=>band<1 ? 238 : band<5 ? 'rim' : 'top',{sides:32});
}

function stool(k) {
    pedestal(k,3.3,4.3,.75);
    k.lathe([[0,4.25],[4.5,4.25],[4.8,4.4],[4.8,4.6]],237,{sides:24});
    k.lathe([[4.7,4.6],[5.2,4.8],[5.3,5.15],[5.05,5.5],[4.3,5.75],[0,5.9]],band=>band<2 ? 'rim' : 'top',{sides:24});
}

const same=(tags,pose)=>Object.fromEntries(tags.split(' ').map(tag=>[tag,pose]));
const at=[12,12], aside=[11,13];
const gray={top:237,rim:24}, blue={top:200,rim:100}, tan={top:170,rim:172};

export default [
    {name:'Desk, drawer end',build:drawerEnd,tags:{
        ...same('01F235 01F236',{at,yaw:0}),
        ...same('02F59 02F60 19F74',{at,yaw:270}),
        ...same('02F63',{at,yaw:90}),
        ...same('02F65',{at,yaw:180}),
        ...same('04F193 04F199',{at,yaw:0,shape:'fan'}),
        '04F194':{at,yaw:270,shape:'papers'},
        '04F195':{at,yaw:270,shape:'books'},
    }},
    {name:'Desk, leg end',build:legEnd,tags:{
        '01F234':{at,yaw:0},
        ...same('02F61 19F75',{at,yaw:270}),
        '02F62':{at,yaw:90},
        '02F64':{at,yaw:180},
        '04F192':{at,yaw:0,shape:'folders'},
        '04F196':{at,yaw:270,shape:'stack'},
    }},
    {name:'Steel table',build:steelTable,tags:{
        ...same('01F191 01F192 02F81 04F160 04F161 05F96 05F97 26F93 26F94',{at,yaw:0}),
        ...same('01F187 01F188',{at,yaw:90}),
    }},
    {name:'Steel shelf table',build:shelfTable,tags:{
        ...same('01F189 01F190 04F158 04F159 06F139 06F140 10F186 10F187 11F114 50F64 50F70',{at,yaw:90}),
    }},
    {name:'Round table',build:roundTable,tags:{
        ...same('01F159 27F101 30F58',{at,yaw:0,look:gray}),
        ...same('02F95 03F202',{at,yaw:0,look:blue}), ...same('30F56',{at:aside,yaw:0,look:blue}),
        ...same('10F197',{at,yaw:0,look:tan}), ...same('22F25 30F67',{at:aside,yaw:0,look:tan}),
    }},
    {name:'Round stool',build:stool,tags:{
        ...same('01F158 03F203 30F64',{at,yaw:0,look:gray}), ...same('20F65',{at:aside,yaw:0,look:gray}),
        ...same('02F94 03F201 06F98',{at,yaw:0,look:blue}),
        '10F196':{at,yaw:0,look:tan},
    }},
];
