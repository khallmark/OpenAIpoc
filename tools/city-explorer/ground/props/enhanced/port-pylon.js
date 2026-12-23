// The Port's roof pylon: an eight-sided white tent of a foot, and above it a
// banded shaft that repeats on every floor. The maps leave the shaft's back
// quarter empty, a corner the original camera never sees. What closes it here
// is a guess: a shallow service channel with a pipe down each face.
import {circle} from './parts.js';

const R=9.8, dip=1.2;

// Turn a [radius, height] profile through part of a circle.
function sweep(k,profile,from,to,steps,pick) {
    const point=(r,z,i)=>{ const a=from+(to-from)*i/steps; return [r*Math.cos(a),r*Math.sin(a),z]; };
    for (let j=1;j<profile.length;j++) {
        const [r,z]=profile[j-1], [S,Z]=profile[j];
        for (let i=0;i<steps;i++) k.face([point(r,z,i),point(r,z,i+1),point(S,Z,i+1),point(S,Z,i)],
            point((r+S)/2*.99-(Z-z)*.1,(z+Z)/2+(S-r)*.1,i+.5),pick(j-1));
    }
}

// One quarter of the shaft, round the corner where its four tiles meet. `open`
// names the side that borders the empty quarter.
function shaft(k,open) {
    const profile=[[R,0]];
    for (let z=.6;z<20;z+=5) profile.push([R,z],[R-.4,z+.15],[R-.4,z+1.05],[R,z+1.2]);
    profile.push([R,19.99]);
    sweep(k,profile,0,Math.PI/2,6,j=>j%4===2 ? 'band' : 'shell');
    k.face([[0,0,19.99],...circle(24,a=>[R*Math.cos(a),R*Math.sin(a),19.99]).slice(0,7)],[1,1,0],'shell');
    const wall=(a,b,inside,ink='channel')=>k.face([[...a,0],[...b,0],[...b,19.99],[...a,19.99]],[...inside,10],ink);
    if (open==='corner') {
        wall([dip,0],[dip,dip],[5,.6]);
        wall([0,dip],[dip,dip],[.6,5]);
        return;
    }
    k.within(([u,v,z])=>open==='x' ? [v,u,z] : [u,v,z],()=>{
        wall([0,dip],[8,dip],[4,5]);
        wall([8,dip],[8,0],[9,.6]);
        wall([8,0],[R,0],[9,5],'shell');
        k.tube([[4.6,.62,0],[4.6,.62,19.99]],.5,'pipe',4);
        for (const z of [5,15]) k.box([3.7,.05,z],[5.5,dip,z+.3],'channel');
    });
}

// [height, distance to a corner]
const tent=[[1,24.4],[4.6,24.4],[7,23.8],[8.7,22.5],[10.1,20.2],[11.7,16.4],[12.9,8]];

function base(k) {
    const corner=(i,[z,r])=>{ const a=(i+.5)*Math.PI/4; return [r*Math.cos(a),r*Math.sin(a),z]; };
    const between=(p,q,t)=>p.map((v,n)=>v+(q[n]-v)*t), core=[0,0,4];
    for (let i=0;i<8;i++) {
        const [a,b]=[i,i+1].map(n=>tent.map(level=>corner(n,level)));
        for (let j=1;j<tent.length;j++) {
            const quad=[a[j-1],b[j-1],b[j],a[j]];
            if (j!==5) { k.face(quad,core,j<5 ? 'cloth' : 'crown'); continue; }
            // The white of each side ends in a point.
            const peak=between(a[j],b[j],.5);
            k.face([a[j-1],b[j-1],peak],core,'cloth');
            k.face([a[j-1],peak,a[j]],core,'crown');
            k.face([b[j-1],b[j],peak],core,'crown');
        }
        // A raised cord along each corner.
        const near=corner(i-1,[0,1]), far=corner(i+1,[0,1]), own=corner(i,[0,1]);
        const cord=tent.map(level=>{
            const p=corner(i,level), w=Math.min(.55,level[1]*.05);
            const step=q=>{ const d=[q[0]-own[0],q[1]-own[1]], n=Math.hypot(...d); return [p[0]+d[0]/n*w,p[1]+d[1]/n*w,p[2]+.03]; };
            return [step(near),corner(i,[level[0]+.2,level[1]+.35]),step(far)];
        });
        for (let j=1;j<cord.length;j++) for (const s of [0,1]) k.face([cord[j-1][s],cord[j-1][s+1],cord[j][s+1],cord[j][s]],core,'cord');
    }
    k.lathe([[8.5,12.6],[8.5,16.1],[R,16.15],[R,19.99],[0,19.99]],j=>j ? 'shell' : 'band',{sides:24});
}

const look={shell:234,band:175,channel:236,pipe:239,cloth:1,crown:137,cord:202};
export const pylonShaft={
    name:'Port pylon shaft',
    placed:327,
    hangs:true,
    copies:[{cells:{'08F94':[0,0,0]},at:[0,0,0],shape:'corner'},{cells:{'08F96':[0,0,0]},at:[0,24,0],yaw:-90,shape:'y'},
        {cells:{'08F98':[0,0,0]},at:[24,0,0],yaw:90,shape:'x'}],
    look,
    surface:key=>key==='shell' || key==='band' ? 'paint' : 'steel',
    build:shaft,
};
export const pylonBase={
    name:'Port pylon base',
    placed:53,
    copies:[{cells:{'08F100':[0,0,0],'08F97':[1,0,0],'08F99':[0,1,0],'08F95':[1,1,0]},at:[24,24,0]}],
    look,
    surface:key=>key==='shell' || key==='band' ? 'paint' : 'plastic',
    build:base,
};
