// Teal sheet-metal housings that stand at the ends of the air ducts: a louvred
// air unit, its blank twin, and a packing-line machine with one open side.
import {circle} from './parts.js';

const reach=11.85, corner=.5;

// A box with cut corners. `holes` gives the sides that have an opening, as
// [x, z, X, Z, depth], and draws what sits inside. Side 0 faces +y, side 1 +x.
function housing(k,height,holes) {
    const ring=(i,z)=>{
        const a=reach-corner, b=reach-i;
        return [[-a,-b],[a,-b],[b,-a],[b,a],[a,b],[-a,b],[-b,a],[-b,-a]].map(p=>[...p,z]);
    };
    const foot=ring(0,0), brow=ring(0,height-corner/k.tall), top=ring(corner,height);
    const side=[4,2,0,6];
    foot.forEach((p,j)=>{
        const n=(j+1)%8;
        if (!holes[side.indexOf(j)]) k.face([p,foot[n],brow[n],brow[j]],[0,0,height/2],'side');
        k.face([brow[j],brow[n],top[n],top[j]],[0,0,height/2],'edge');
    });
    k.face(top,[0,0,0],'top');
    holes.forEach((hole,i)=>hole && k.at([0,0],-90*i,()=>{
        const [x,z,X,Z,depth,draw]=hole, w=reach-corner, h=height-corner/k.tall;
        const frame=(x,z,X,Z,y)=>[[x,y,z],[X,y,z],[X,y,Z],[x,y,Z]];
        const rings=[frame(-w,0,w,h,reach),frame(x,z,X,Z,reach),frame(x,z,X,Z,reach-depth)];
        rings[0].forEach((p,j)=>{
            const n=(j+1)%4;
            k.face([p,rings[0][n],rings[1][n],rings[1][j]],[0,0,height/2],'side');
            // The reveal faces the middle of the opening, so its inside is beyond it.
            const a=rings[1][j], b=rings[1][n], mid=[(x+X)/2,reach-depth/2,(z+Z)/2];
            k.face([a,b,rings[2][n],rings[2][j]],[a[0]+b[0]-mid[0],mid[1],a[2]+b[2]-mid[2]],'dark');
        });
        k.face(rings[2],[0,-60,height/2],'dark');
        draw(hole);
    }));
}

// Sloping blades, each with a turned-down front edge.
const louvre=(k,count)=>([x,z,X,Z])=>{
    const step=(Z-z)/count;
    for (let i=0;i<count;i++) {
        const low=z+i*step+.12, lip=low+step*.24, back=low+step*.98;
        k.face([[x,reach-.25,low],[X,reach-.25,low],[X,reach-.25,lip],[x,reach-.25,lip]],[0,0,low],'blade');
        k.face([[x,reach-.25,lip],[X,reach-.25,lip],[X,reach-1.7,back],[x,reach-1.7,back]],[0,0,low-20],'blade');
    }
};

function airUnit(k,{blank}) {
    housing(k,19.5,blank ? [] : [[-9.8,1.5,9.8,13.6,2,louvre(k,8)]]);
}

// The sprite shows a jumble of rusty works on this side. A tank, a boxed drive,
// a motor and a pipe stand at the places of its main patches.
function packer(k) {
    const drum=(axis,at,r,from,to,ink)=>k.loft([[r*.82,from],[r,from+.35],[r,to-.35],[r*.82,to]].map(([s,t])=>circle(10,a=>{
        const u=s*Math.cos(a), v=s*Math.sin(a);
        return axis==='z' ? [at[0]+u,at[1]+v,t] : [t,at[0]+u,at[1]+v/k.tall];
    })),ink);
    const works=()=>{
        drum('z',[-7.4,7.6],3.1,.9,11.2,'tank');
        k.loft([[-7.4,7.6,11],[-7.4,7.6,15]].map(([x,y,z])=>circle(8,a=>[x+1.3*Math.cos(a),y+1.3*Math.sin(a),z])),'steel');
        k.box([-9.8,5.6,14],[-4.6,10.4,16.2],'steel',.3);
        k.box([-2.2,5,9.6],[9.1,10.6,16.2],'rust',.4);
        k.box([1.4,10.5,12],[4.6,10.9,14.2],'steel',.15);
        drum('x',[7.9,6.9],2.9,-1.6,8.4,'motor');
        drum('x',[8.4,2.7],2,-3.4,9.2,'steel');
        k.box([-3.2,5,.5],[9.3,10.4,1.4],'rust',.2);
    };
    housing(k,17.5,[[-10.9,.4,9.5,16.7,7,works],[-10,.6,10,12.2,2,louvre(k,5)]]);
}

export const ductAirUnit={
    name:'Louvred air unit',
    placed:39,
    copies:[{cells:{'26F110':[0,0,0]},at:[12,12,0],shape:{}},{cells:{'26F111':[0,0,0]},at:[12,12,0],shape:{blank:true}}],
    look:{side:225,top:225,edge:224,dark:244,blade:31},
    surface:key=>key==='blade' ? 'steel' : key==='dark' ? 'matte' : 'paint',
    build:airUnit,
};
export const packingMachine={
    name:'Packing line machine',
    placed:20,
    copies:[{cells:{'21F129':[0,0,0]},at:[12,12,0]}],
    look:{side:156,top:225,edge:225,dark:243,blade:239,tank:174,rust:180,motor:84,steel:25},
    surface:key=>['blade','steel'].includes(key) ? 'steel' : key==='dark' ? 'matte' : 'paint',
    build:packer,
};
