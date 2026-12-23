// The riveted blocks that the base workshops stack into large engine housings,
// with the pipes and lifting gear on their walls. The maps stack them three and
// four high, so every block is a closed piece with a few hidden faces.
import {circle} from './parts.js';
import {arc,drawn,middle,mirror,rod,slab,upright} from './base-parts.js';

const flat=(k,x,X,z,Z,y,ink,s=1)=>k.face([[x,y,z],[X,y,z],[X,y,Z],[x,y,Z]],[(x+X)/2,y-s,(z+Z)/2],ink);

// A stud with four sides and a flat front, standing on the face at y.
function stud(k,x,z,y,out,r,ink) {
    const ring=(r,v)=>[[x-r,v,z-r/k.tall],[x+r,v,z-r/k.tall],[x+r,v,z+r/k.tall],[x-r,v,z+r/k.tall]];
    const [a,b]=[ring(r,y),ring(r*.55,out)], inside=[x,y-1,z];
    for (let i=0;i<4;i++) k.face([a[i],a[(i+1)%4],b[(i+1)%4],b[i]],inside,ink);
    k.face(b,inside,ink);
}

// The shared body: a dark core with a plate on the front, back and top.
function core(k,[x,X]=[0,24]) {
    slab(k,[x,1,0],[X,23,19.3],'core');
    flat(k,2.6,21.4,1.6,18.2,23.1,'plate');
    flat(k,2.6,21.4,1.6,18.2,.9,'plate',-1);
    k.loft([[1.6,1.8,19.3],[1.6,1.8,19.7],[2.2,2.4,19.95]].map(([x,y,z])=>[[x,y,z],[24-x,y,z],[24-x,24-y,z],[x,24-y,z]]),'plate');
}
const edges=(k,a=1.3,b=22.7)=>{ for (const x of [a,b]) for (let i=0;i<5;i++) stud(k,x,2+i*4,23,23.95,1.25,'bolt'); };

// `shape` is 'panel' or 'louver'. Both have a round hatch on top.
function block(k,shape) {
    core(k);
    edges(k);
    const bar=(z,h,y,ink)=>{
        const ring=x=>[[x,23,z-h],[x,y,z-h*.3],[x,y,z+h*.3],[x,23,z+h]], [a,b]=[ring(2.6),ring(21.4)];
        for (let i=0;i<3;i++) k.face([a[i],b[i],b[i+1],a[i+1]],[12,22,z],ink);
    };
    if (shape==='louver') for (let i=0;i<5;i++) bar(2.6+i*3.75,1.25,23.9,'bar');
    else { bar(1.7,.8,23.9,'bar'); bar(18.2,.8,23.9,'bar'); }
    upright(k,[12,12],[[5.6,19.95],[4.9,19.96],[4.6,19.4]],'core',12);
    k.face(circle(12,a=>[12+5.6*Math.cos(a),12+5.6*Math.sin(a),19.97]),[12,12,18],'core');
    k.face(circle(12,a=>[12+3.9*Math.cos(a),12+3.9*Math.sin(a),19.985]),[12,12,18],'bar');
}

// The X-COM crest on the front, and sockets for a pipe rack on one side.
function crest(k,side) {
    core(k,side==='right' ? [0,22.6] : [1.4,24]);
    edges(k,...side==='right' ? [1.3,21.2] : [2.8,22.7]);
    const star=(grow,y,ink)=>{
        const tips=[[7.2,8],[-7.2,8],[-7.2,-8],[7.2,-8]], waist=[[0,3.2],[-2.7,0],[0,-3.2],[2.7,0]], at=([x,z])=>[12+x*grow,y,9.9+z*grow*.9];
        k.face(waist.map(at),[12,0,10],ink);
        // Each arm is bowed on its long edges and cut square at the tip.
        tips.forEach(([x,z],i)=>{
            const [a,b]=[waist[(i+3)%4],waist[i]], s=Math.sign(x), t=Math.sign(z);
            k.face([a,[x-(i%2 ? s*2.6 : 0),z-(i%2 ? 0 : t*2.6)],[x,z],[x-(i%2 ? 0 : s*2.6),z-(i%2 ? t*2.6 : 0)],b].map(at),[12,0,10],ink);
        });
    };
    star(1,23.3,'crest');
    star(.62,23.4,'plate');
    slab(k,[7,8,19.4],[17,16,19.98],'bar');
    const out=([x,y,z])=>side==='right' ? [y,x,z] : [24-y,x,z];
    k.within(out,()=>{
        flat(k,2,22,.8,18.8,22.7,'plate');
        for (const x of [4,20]) for (let i=0;i<5;i++) stud(k,x,2.2+i*3.8,22.7,24,1.7,'bolt');
    });
}

// Pipes in two stacks beside a boxed core, running along the x axis.
function rack(k) {
    slab(k,[0,8,1.4],[24,16,17],'plate');
    slab(k,[0,9.4,17],[24,14.6,19.4],'bar');
    mirror(s=>{
        for (let i=0;i<5;i++) rod(k,[0,12+s*8,2+i*3.9],[24,12+s*8,2+i*3.9],2,i%2 ? 'brass' : 'bar',7);
        slab(k,[10.6,Math.min(12+s*4,12+s*7),1],[13.4,Math.max(12+s*4,12+s*7),18.6],'core');
    });
}

// A quarter of the ribbed drum at each corner of a housing.
function drum(k) {
    const side=[[23.7,0],[23.7,2],[22,2.6]];
    for (let i=0;i<5;i++) side.push([23.6,4.2+i*3.3],[22,5.9+i*3.3]);
    side.push([21.4,19.5],[0,19.5]);
    k.within(([x,y,z])=>[x-12,y-12,z],()=>{
        arc(k,side,[0,Math.PI/2],6,band=>band===side.length-2 ? 'plate' : 'tube');
        for (const turn of [p=>p,([x,y,z])=>[y,x,z]]) k.face([[0,0,0],[23.7,0,0],[23.7,0,19.5],[0,0,19.5]].map(turn),turn([10,1,9]),'core');
        for (let i=0;i<3;i++) {
            const a=(18+27*i)*Math.PI/180, put=([r,h,z])=>[r*Math.cos(a)-h*Math.sin(a),r*Math.sin(a)+h*Math.cos(a),z];
            const path=[[23.9,.4],[23.9,18.2],[21.4,19.92],[9,19.92]];
            for (let j=1;j<path.length;j++) {
                const [[r,z],[R,Z]]=[path[j-1],path[j]], inside=put([(r+R)/2-2,0,(z+Z)/2-1.5]);
                k.face([[r,-.7,z],[r,.7,z],[R,.7,Z],[R,-.7,Z]].map(put),inside,'strap');
                for (const h of [-.7,.7]) k.face([[r,h,z],[R,h,Z],[R-(j<3)*1.6,h,Z-.5],[r-1.6,h,z-(j>2)*.5]].map(put),inside,'strap');
            }
        }
    });
}

// Clapboard at the back edge of a tile, with whatever hangs on it. All of these
// face up the y axis.
function siding(k) {
    slab(k,[0,0,0],[24,.9,19.95],'siding');
    for (let i=0;i<4;i++) {
        const z=i*4.9, Z=z+4.6;
        k.face([[0,1.9,z],[24,1.9,z],[24,1,Z],[0,1,Z]],[12,0,z+2],'siding');
        k.face([[0,1.9,z],[24,1.9,z],[24,.9,z],[0,.9,z]],[12,1.2,z+3],'siding');
        for (const x of [0,24]) k.face([[x,.9,z],[x,1.9,z],[x,1,Z],[x,.9,Z]],[12,1.2,z+1],'siding');
    }
}
const rail=[12,15.3];
const gear={
    // A tripod that holds one end of the lifting rail. `s` is the side it stands on.
    tripod(k,s) {
        const [y,z]=rail, x=12-s*8, end=12+s*12;
        rod(k,[x,y,z],[end,y,z],1,'brass',7);
        upright(k,[x,y],[[0,z-1.3],[1.7,z-.7],[1.7,z+.7],[0,z+1.3]],'brass',9);
        for (const [X,Y] of [[x-s*3,21.5],[x+s*13,21.5],[x-s*3,4],[x+s*13,4]]) rod(k,[x,y,z-.6],[X,Y,.5],.75,'brass',5);
    },
    // Hooks on the rail carry a striped bumper on chains.
    hoist(k) {
        const [y,z]=rail;
        rod(k,[0,y,z],[24,y,z],.8,'chain',6);
        for (const x of [4,12,20]) {
            rod(k,[x,y,z],[x,1.6,z+2.6],.75,'brass',5);
            slab(k,[x-1.1,y-1.3,z-1],[x+1.1,y+1.3,z+.9],'chain');
            for (const u of [-1.1,1.1]) rod(k,[x+u,y,z-1],[x+u,y,7],.3,'chain',3);
        }
        slab(k,[0,y-.8,3.4],[24,y+.8,8],'chain');
        for (let i=0;i<4;i++) {
            const x=.4+i*6;
            k.face([[x,y+.86,3.6],[x+3,y+.86,3.6],[x+5.4,y+.86,7.8],[x+2.4,y+.86,7.8]],[x,0,5],'hazard');
            k.face([[x,y-.86,3.6],[x+3,y-.86,3.6],[x+5.4,y-.86,7.8],[x+2.4,y-.86,7.8]],[x,24,5],'hazard');
        }
    },
    // Two arched covers from the wall to the floor, with a bright tread on each.
    arches(k) {
        const steps=6, at=(r,a,x)=>[x,1.4+r*Math.cos(a),r*.66*Math.sin(a)];
        for (const [x,X] of [[2.6,10.4],[13.6,21.4]]) {
            for (let i=0;i<steps;i++) {
                const a=i*Math.PI/2/steps, b=(i+1)*Math.PI/2/steps;
                for (const [l,r,ink] of [[x,x+1.8,'core'],[x+1.8,X-1.8,'chrome'],[X-1.8,X,'core']])
                    k.face([at(18.8,a,l),at(18.8,a,r),at(18.8,b,r),at(18.8,b,l)],[(l+r)/2,1.4,0],ink);
                for (const [u,s] of [[x,1],[X,-1]]) k.face([at(0,0,u),at(18.8,a,u),at(18.8,b,u)],[u+s,4,2],'core');
            }
        }
    },
    // A chrome elbow from a flange on the floor to one on the wall.
    elbow(k) {
        upright(k,[12,12.6],[[6.4,0],[6.4,.9],[4.6,1.4],[4.6,2.2],[0,2.2]],'core',12);
        k.within(([x,y,z])=>[x,1.6+z*k.tall,8.6+(y-12)/k.tall],()=>upright(k,[12,12],[[5.6,0],[5.6,.7],[4.4,1],[0,1]],'core',12));
        const path=[[12.6,1.8]];
        for (let i=0;i<=5;i++) { const a=i*Math.PI/10; path.push([6.6+6*Math.cos(a),4.9+6*Math.sin(a)/k.tall]); }
        path.push([2.6,8.6]);
        k.tube(path.map(([y,z])=>[12,y,z]),3.3,'chrome',5);
    },
};
const mounted=(k,shape)=>{
    siding(k);
    if (shape==='left' || shape==='right') gear.tripod(k,shape==='left' ? 1 : -1);
    else gear[shape](k);
};

const inks={core:206,plate:240,bolt:234,bar:236,crest:163,brass:171,tube:231,strap:167,siding:236,chain:229,hazard:158,chrome:231};
const surface=key=>({core:'paint',plate:'paint',crest:'paint',strap:'paint',siding:'paint',hazard:'paint',brass:'paint',chrome:'chrome',tube:'chrome'})[key] ?? 'steel';
const two=(a,b,shape)=>[{cells:{['37F'+a]:[0,0,0]},at:middle,shape},...(b ? [{cells:{['37F'+b]:[0,0,0]},at:middle,yaw:-90,shape}] : [])];
export default [
    {name:'Base hull block',placed:146,copies:[...two(102,115,'panel'),...two(103,0,'louver')],look:inks,surface,build:drawn(block)},
    {name:'Base crest block',placed:24,copies:[...two(110,111,'right'),...two(101,113,'left')],look:{...inks,brass:19},surface,build:drawn(crest)},
    {name:'Base pipe rack',placed:27,copies:two(100,112),look:{...inks,brass:19},surface,build:drawn(rack)},
    {name:'Base drum quarter',placed:256,soft:true,copies:[[104,0],[123,90],[116,-90],[122,180]].map(([n,yaw])=>({cells:{['37F'+n]:[0,0,0]},at:middle,yaw})),look:inks,surface,build:drum},
    {name:'Base lifting tripod',placed:6,copies:[...two(105,0,'left'),...two(107,0,'right')],look:{...inks,brass:169},surface,build:drawn(mounted)},
    {name:'Base lifting rail',placed:28,copies:two(106,118,'hoist'),look:{...inks,brass:169},surface,build:drawn(mounted)},
    {name:'Base arched cover',placed:22,copies:two(108,120,'arches'),look:inks,surface,build:drawn(mounted)},
    {name:'Base wall elbow',placed:20,copies:two(109,121,'elbow'),look:inks,surface,build:drawn(mounted)},
];
