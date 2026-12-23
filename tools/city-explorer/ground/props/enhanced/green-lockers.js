// A pair of steel lockers: three small doors beside one tall door with a sunk
// panel. Some stand open, and the ones in the slums and the recycling plant are
// smashed. The card holders follow the filing cabinet.
import {casing, cover, east, hinged, paneled, slab, south} from './cabinet-parts.js';
import {relief} from './parts.js';

const D=9.4, H=17.4, left=[-11.2,-.15], right=[.15,11.2], tiers=[[12.8,17],[8.5,12.6],[4.2,8.3]];

// What sits on a door's face, seen from its hinge at x=0.
function fittings(k,w,z,Z,y,window) {
    k.box([1.6,y,Z-2.6],[5.4,y+.2,Z-1],'card');
    k.box([w-1.5,y,window ? 9 : z+1],[w-.8,y+.4,window ? 11.4 : z+2.8],'handle');
}
// An open door needs both faces.
function leaf(k,w,z,Z,window) {
    k.box([0,-.4,z],[w,0,Z],'door');
    if (window) k.box([1.4,-.02,6.4],[w-2.2,.08,12.6],'sunk');
    fittings(k,w,z,Z,0,window);
}
function shut(k,x,w,z,Z,window) {
    slab(k,[x,z],[x+w,Z],D,'door',.4);
    k.at([x,0],0,()=>{
        if (window) k.box([1.4,D+.38,6.4],[w-2.2,D+.46,12.6],'sunk');
        fittings(k,w,z,Z,D+.4,window);
    });
}

function lockers(k,{state}) {
    const a=left[0]+.4, b=right[0]+.4, w=10.25;
    const holes=state==='open' ? [[a,12.8,a+w,17],[b,4.2,b+w,17]] : state==='smashed' ? [[a,12.8,a+w,17],[a,4.2,a+w,8.3],[b,4.2,b+w,17]] : [];
    for (const [x,X] of [left,right]) {
        casing(k,[x,0,0],[X,D,H],'body','inside',holes.filter(h=>h[0]>x && h[2]<X).map(h=>[...h,7]));
        cover(k,[x+.9,.8,H],[X-.9,D-.8,H+.45],'pad',.45);
        slab(k,[x+.4,.5],[X-.4,3.8],D,'kick',.35);
    }
    // Pressed panels on the two ends.
    for (const [yaw,ink] of [[90,'end'],[-90,'far']]) k.at([0,D/2],yaw,()=>
        relief(k,[-3.9,1.2],[3.9,16.4],[[0,11.15],[0,11.35],[.3,11.4]],ink));
    if (state==='closed') tiers.forEach(([z,Z])=>shut(k,a,w,z,Z));
    else if (state==='open') tiers.slice(1).forEach(([z,Z])=>shut(k,a,w,z,Z));
    else shut(k,a,w,...tiers[1]);
    if (state==='closed') shut(k,b,w,4.2,17,true);
    if (state==='open') {
        hinged(k,a,D+.3,45,()=>leaf(k,w,...tiers[0]));
        hinged(k,b,D+.3,45,()=>leaf(k,w,4.2,17,true));
    }
    if (state==='smashed') {
        // Torn doors leave ragged openings.
        const torn=(points,y=D)=>k.prism(points,'y',y,y+.4,'door');
        torn([[a,17],[a+w,17],[a+w,15.9],[a+4.8,14.9],[a,16]]);
        torn([[a+w,15.9],[a+w,12.8],[a+6.8,12.8],[a+5.6,14]]);
        torn([[a,8.3],[a+4.6,8.3],[a+3.2,4.2],[a,4.2]]);
        torn([[b,17],[b+w,17],[b+w,8.6],[b+4.6,6.4],[b,7.4]]);
        hinged(k,b+4.6,D+.2,28,()=>k.prism([[0,6.4],[4.2,8],[3.6,4.2],[1.6,3.4]],'y',0,.35,'door'));
    }
}

const closed={state:'closed'}, open={state:'open'};
export default {
    name:'Green lockers',
    placed:119,
    copies:[
        {cells:{'02F98':[0,0,0]},shape:closed,...east(12.6)},{cells:{'28F70':[0,0,0]},shape:closed,...east(12.6)},
        {cells:{'02F99':[0,0,0]},shape:closed,...south(12.6)},{cells:{'28F71':[0,0,0]},shape:closed,...south(12.6)},
        {cells:{'02F101':[0,0,0]},shape:open,...east(12.6)},{cells:{'28F73':[0,0,0]},shape:open,...east(12.6)},
        {cells:{'28F72':[0,0,0]},shape:{state:'smashed'},...south(12.6)},
        {cells:{'33F182':[0,0,0]},shape:{state:'smashed'},...south(12.6),
            look:{body:123,door:22,pad:234,kick:22,end:36,far:36,inside:53,card:19,handle:43}},
    ],
    look:{body:123,door:97,pad:97,kick:122,sunk:125,end:232,far:125,inside:70,card:120,handle:129},
    surface:key=>key==='card' ? 'paper' : key==='handle' ? 'steel' : key==='inside' ? 'matte' : 'paint',
    build:lockers,
};
