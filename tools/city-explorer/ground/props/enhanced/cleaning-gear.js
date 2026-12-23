// Wet-floor signs, mops with their buckets, a hand dryer and a mirror cabinet.
import {circle} from './parts.js';

const slab=(k,[x,y,z],[X,Y,Z],ink)=>k.loft([z,Z].map(h=>[[x,y,h],[X,y,h],[X,Y,h],[x,Y,h]]),ink);

// A folded triangle of sheet metal leans back over a wire stand. This is the
// most common prop here, so it is kept to a few hundred triangles.
function sign(k) {
    const foot=5.5, head=-.5, H=8.4, W=6.8, tip=.55, thick=.3;
    const at=(t,s,out)=>[s*(W+(tip-W)*t),foot+(head-foot)*t+out,.35+(H-.35)*t];
    k.loft([0,-thick].map(o=>[at(0,-1,o),at(0,1,o),at(1,1,o),at(1,-1,o)]),(b,j)=>j<0 ? 'panel' : 'edge',{caps:false});
    k.face([at(0,-1,0),at(0,1,0),at(1,1,0),at(1,-1,0)],[0,0,0],'panel');
    k.face([at(0,-1,-thick),at(0,1,-thick),at(1,1,-thick),at(1,-1,-thick)],[0,9,8],'edge');
    // Bars of lettering that shorten toward the top.
    for (const t of [.14,.32,.5,.68]) {
        const w=(1-t)*.72;
        k.face([at(t,-w,.05),at(t,w,.05),at(t+.08,w,.05),at(t+.08,-w,.05)].map(([x,y,z],i)=>[Math.sign(x)*(W+(tip-W)*t)*w,y,z]),[0,0,0],'text');
    }
    // The right edge is folded back into a bright flange.
    k.tube([at(0,1,-.1),at(1,1,-.1)],.15,'flange',3);
    k.tube([at(0,-1,-.1),at(1,-1,-.1)],.15,'flange',3);
    // The stand is one loop of wire on the floor.
    const [x,y,z]=[W-.2,-6,.2];
    k.tube([[-x,foot-.1,z],[-x,y+1,z],[1-x,y,z],[x-1,y,z],[x,y+1,z],[x,foot-.1,z]],.15,'wire',5);
    k.tube([[-1.2,y,z],[-.25,head-.2,H-.6]],.14,'wire',4);
    k.tube([[1.2,y,z],[.25,head-.2,H-.6]],.14,'wire',4);
}

function mop(k) {
    // A bucket with a flared wringer collar, hollow to the water.
    k.lathe([[2.85,0],[3.05,.12],[3.25,2.6],[3.4,2.75],[4.35,3.25],[4.6,3.6],[4.5,3.8],[4.2,3.7],[3.2,3],[2.9,2]],b=>b>2 ? 'collar' : 'bucket',{sides:10});
    k.lathe([[2.95,2],[0,2]],'water',{sides:10});
    // The handle rests on the near rim, so it climbs away from the head.
    const head=[-6.4,7.2], end=[6.3,-7.1], line=(t,z)=>[head[0]+(end[0]-head[0])*t,head[1]+(end[1]-head[1])*t,z];
    const z=t=>1.1+9.9*t;
    k.tube([line(.04,z(.04)),line(1,z(1))],.36,'pole',3);
    k.tube([line(0,z(0)),line(.09,z(.09))],.62,'clamp',3);
    // Damp strands fan out over the floor.
    circle(9,(a,i)=>{
        const r=i%2 ? 2.4 : 3, [x,y]=head, c=Math.cos(a), s=Math.sin(a);
        k.tube([[x,y,1.25],[x+c*r*.5,y+s*r*.5,.7],[x+c*r,y+s*r,.2]],[.42,.5,.2],i%3 ? 'strand' : 'damp',3);
    });
}

// The dryer hangs on the wall behind it, at the back of the tile.
function dryer(k) {
    const ring=(w,d,z,e=1)=>[[-w,0],[w,0],[w,d-e],[w-e,d],[e-w,d],[-w,d-e]].map(([x,y])=>[x,y,z]);
    k.loft([ring(3.4,5.2,.3),ring(3.8,5.8,.8),ring(4,6,3.6)],'body');
    k.loft([ring(4,6,3.6),ring(4.7,7.2,4.2,1.3),ring(4.8,7.4,5.4,1.4),ring(4.2,6.6,6.4,1.6),ring(2.6,4.4,6.9,1.4)],'hood');
    k.box([-3.5,5.9,3.45],[3.5,6.7,3.75],'gap');
    // The nozzle turns down at the front, beside a blue push button.
    k.tube([[-1.7,5.4,2.4],[-1.7,7,2.3],[-1.7,7.5,1.5]],[1.1,1.1,1.25],'nozzle',5);
    k.lathe([[.9,1.45],[0,1.5]],'gap',{at:[-1.7,7.4],sides:4});
    k.within(([a,b,c])=>[1.6+a,5.85+c*k.tall,2.3+b/k.tall],()=>{
        k.lathe([[1.15,0],[1.1,.2],[.8,.3]],'nozzle',{sides:5});
        k.lathe([[.8,.22],[.7,.42],[0,.48]],'button',{sides:5});
    });
}

// A mirror between two blue caps, with a shelf of bottles along the bottom.
function cabinet(k) {
    const W=3.6, D=2.5, H=10;
    slab(k,[-W+.2,0,.8],[W-.2,D-.5,H-.8],'case');
    for (const s of [-1,1]) slab(k,[Math.min(s*W,s*(W-.7)),0,.8],[Math.max(s*W,s*(W-.7)),D,H-.8],'case');
    for (const [z,Z] of [[0,1],[H-1,H]]) k.box([-W-.35,0,z],[W+.35,D+.5,Z],'cap',.35);
    k.face([[-W+.7,D-.4,2.9],[W-.7,D-.4,2.9],[W-.7,D-.4,H-1.1],[-W+.7,D-.4,H-1.1]],[0,0,5],'mirror');
    k.box([-W+.6,D-.9,2.5],[W-.6,D,2.85],'trim',.08);
    for (const [x,r,h,ink] of [[-1.9,.5,1.1,'cap'],[-.5,.6,.8,'soap'],[1.2,.45,1.3,'trim']])
        k.lathe([[r,1],[r,1+h*.8],[r*.45,1+h],[0,1+h]],ink,{at:[x,D-.1],sides:4});
}

const one=(tag,pose)=>({cells:{[tag]:[0,0,0]},...pose});
const yellow={panel:245,text:176,edge:249,flange:233,wire:106}, amber={...yellow,panel:212,text:91,wire:105};
const steel={bucket:234,collar:233,water:238,pole:170,clamp:18,strand:120,damp:95};
const paintwork=key=>({flange:'steel',wire:'steel',edge:'paint',bucket:'steel',collar:'steel',water:'glass',pole:'wood',clamp:'plastic',strand:'fabric',damp:'fabric',
    gap:'matte',nozzle:'chrome',button:'plastic',mirror:'glass',trim:'chrome',soap:'plastic'})[key] ?? 'paint';

export const floorSign={name:'Wet floor sign',placed:129,surface:paintwork,build:sign,
    copies:[one('02F115',{at:[13,15],look:yellow}),one('10F109',{at:[9,11],look:yellow}),one('35F16',{at:[13.5,15.5],look:amber})]};
export const mopBucket={name:'Mop and bucket',placed:43,surface:paintwork,build:mop,look:steel,copies:[
    one('04F39',{at:[16,13.5],look:{...steel,bucket:95,collar:163,water:168,pole:137,strand:230}}),
    one('11F57',{at:[17.3,11.5]}),one('19F49',{at:[10,12]}),one('28F89',{at:[17.3,11.5]}),one('33F107',{at:[16,13.6]})]};
export const handDryer={name:'Hand dryer',placed:4,surface:paintwork,build:dryer,look:{body:230,hood:230,gap:229,nozzle:234,button:10},
    copies:[one('11F58',{at:[12,.1,8.6]})]};
export const mirrorCabinet={name:'Mirror cabinet',placed:9,surface:paintwork,build:cabinet,copies:[
    one('07F81',{at:[.1,12,7.5],yaw:270,look:{case:230,cap:199,mirror:102,trim:234,soap:159}}),
    one('25F28',{at:[.1,12,7.5],yaw:270,look:{case:230,cap:99,mirror:24,trim:234,soap:162}})]};
