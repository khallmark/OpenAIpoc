// A long bench of padded ovals in a gold tube frame. The frame bends round each
// end into an open ring for an arm. A large oval sits across every joint, so an
// end tile and a middle tile each hold half of it. The slums and the scrapyard
// have the same bench broken, with its frame bent.
import {bend} from './cantilever-chair.js';
import {each, pipe} from './sofa-parts.js';

// A hair short of the tile's edge, so that rounding in a turned copy cannot cross it.
const J=11.99999;
const rail=[-6,8.2], front=[6,2.75];
const oval=(n,from=-90)=>Array.from({length:n+1},(_,i)=>{
    const t=(from+(i*(from===-90 ? 180 : 360))/n)*Math.PI/180;
    return [Math.cos(t),Math.sin(t)].map(v=>Math.abs(v)<1e-9 ? 0 : Math.sign(v)*Math.abs(v)**.85);
});

// Half an oval from the joint outward, or a whole one, bound with gold. `put` maps
// length, width and height above the pad. The hidden underside of a seat is flat.
function pad(k,put,a,b,{whole,flat}) {
    const edge=whole ? oval(8,0) : oval(a>10 ? 7 : 5), ring=(f,h)=>edge.map(([u,v])=>put(a*f*u,b*f*v,h));
    const rim=ring(1.06,0), middle=put(whole ? 0 : a*.4,0,0);
    for (const side of flat ? [1] : [1,-1]) {
        const inner=ring(.9,.6*side), top=put(0,0,1.3*side);
        for (let j=1;j<edge.length;j++) {
            const inside=put(a*edge[j][0]*.5,b*edge[j][1]*.5,-2*side);
            k.face([rim[j-1],rim[j],inner[j],inner[j-1]],inside,'frame');
            k.face([inner[j-1],inner[j],top],inside,'pad');
        }
    }
    if (flat) k.face(rim,[middle[0],middle[1],middle[2]+2],'pad');
}
const seatPad=(x,s)=>(u,v,n)=>[x+s*u,.7+v,2.95-.012*v+n/1.633];
const backPad=(x,s)=>(u,v,n)=>[x+s*u,-5.2-.25*v+n,5.75+v/1.633];

function middle(k,steps=1) {
    const line=(at,r)=>pipe(k,Array.from({length:steps+1},(_,i)=>[J*(2*i/steps-1),...at]),r,'frame');
    line(rail,.6);
    line(front,.42);
    each(s=>{
        pad(k,seatPad(-J*s,s),6,4.9,{flat:true});
        pad(k,backPad(-J*s,s),6,3.3,{});
    });
    pad(k,seatPad(0,1),4.7,4.7,{flat:true,whole:true});
    pad(k,backPad(0,1),4.4,3.2,{whole:true});
}

function end(k,s,arm=true) {
    const at=([u,...p])=>[s*(u-J),...p];
    pad(k,seatPad(-J*s,s),16,4.9,{flat:true});
    pad(k,backPad(-J*s,s),12.8,3.3,{});
    if (!arm) return;
    pipe(k,[...bend([[0,...rail],[17,...rail,5],[17.2,7,7.8,6.5],[17.2,6.8,3.4]],3),[16.4,3.8,2.2]].map(at),.6,'frame');
    // Both feet are one bent bar that passes under the seat.
    if (arm!=='ring') pipe(k,[[16.3,7.8,.45],[15.8,4.2,2.2],[15.8,-4.2,2.2],[16.3,-7.8,.45]].map(at),.48,'frame');
}

const build=(k,section='middle')=>section==='middle' ? middle(k) : end(k,section==='left' ? -1 : 1);
const facing=(yaw,at,tags)=>['left','middle','right'].map((shape,i)=>({cells:{[tags[i]]:[0,0,0]},shape,yaw,at}));
const surface=key=>key==='pad' ? 'fabric' : 'gold';

export const ringBench={
    name:'Ring bench',
    placed:593,
    copies:[
        ...facing(0,[12,10],['01F74','01F75','01F76']),
        ...facing(180,[12,15.4],['01F79','01F78','01F77']),
        ...facing(270,[15,12],['01F71','01F72','01F73']),
        ...facing(90,[14.8,12],['01F82','01F81','01F80']),
    ],
    look:{pad:200,frame:169},
    soft:true,
    surface,
    build,
};

// The pads that end at a joint are closed here, as nothing carries them on.
function stumps(k,section,s) {
    for (const side of section==='middle' ? [-1,1] : [s]) for (const [put,b] of [[seatPad,4.9],[backPad,3.3]]) {
        const at=put(-J*side,side), low=put===seatPad ? [] : [[-.9,-.6],[0,-1.3],[.9,-.6]], cut=[[1.06,0],[.9,.6],[0,1.3],[-.9,.6],[-1.06,0],...low];
        k.face(cut.map(([v,n])=>at(0,b*v,n)),at(3,0,0),'pad');
    }
}
const inside=x=>Math.max(-J,Math.min(J,x));

// Broken: the seat lies on the ground and the back rail sags or has folded down.
function wreck(k,shape) {
    const [section,how]=shape.split(' '), s=section==='left' ? -1 : 1;
    if (how==='sagging') {
        const low=section==='middle' ? x=>3*Math.exp(-(((x+3)/6)**2)) : x=>2.4*Math.max(0,1-Math.abs(x+J*s)/11);
        return k.within(([x,y,z])=>{
            const h=Math.max(0,z-3)/5.2;
            return [inside(x),y+h*(.8-.3*low(x)),Math.max(.35,z-1.9-h*low(x)-.05*Math.max(0,y))];
        },()=>{
            if (section==='middle') middle(k,8);
            else end(k,s,'ring');
            stumps(k,section,s);
        });
    }
    // The back has folded behind the seat, and the arm ring lies on the ground.
    k.within(([x,y,z])=>{
        const h=Math.max(0,z-3.2);
        return [inside(x),y+1-h*.62,Math.max(.4,(z>3.2 ? 1.6+h*.36 : z-1.6))];
    },()=>{
        if (section==='middle') middle(k);
        else end(k,s,false);
        stumps(k,section,s);
    });
    const at=([u,...p])=>[s*(u-J),...p];
    if (section==='middle') pipe(k,[[2,-6.5,3],[7,-5,2.6],[11.4,-3.2,1.6]],.55,'frame');
    else {
        pipe(k,[[0,-8.1,3.3],[11,-8.1,3.3],[14,-6.6,2.2]].map(at),.6,'frame');
        pipe(k,bend(section==='left' ? [[13.5,-3,1],[18,-5.5,2,3],[22.6,-3.5,.6]] : [[14,-6.6,2.2],[21,-6,1.4,3.5],[22.8,5.4,.6,4],[15,7.6,.6,3],[12.5,4,.9]],3).map(at),.6,'frame');
    }
}
const broken=(tag,shape,yaw,at,look)=>({cells:{[tag]:[0,0,0]},shape,yaw,at,...(look && {look})});
const rust={pad:226,frame:117};
export const brokenRingBench={
    name:'Broken ring bench',
    placed:58,
    copies:[
        broken('28F64','middle sagging',270,[13,12]),
        broken('28F65','right sagging',270,[13,12]),
        broken('28F66','left sagging',270,[13,12]),
        broken('28F67','middle folded',0,[12,13]),
        broken('28F68','left folded',0,[12,13]),
        broken('28F69','right folded',0,[12,13]),
        broken('33F174','middle sagging',270,[13,12],rust),
        broken('33F176','left sagging',270,[13,12],rust),
        broken('33F177','middle folded',0,[12,13],rust),
        broken('33F178','left folded',0,[12,13],rust),
    ],
    look:{pad:102,frame:118},
    soft:true,
    surface:key=>key==='pad' ? 'fabric' : 'matte',
    build:wreck,
};
