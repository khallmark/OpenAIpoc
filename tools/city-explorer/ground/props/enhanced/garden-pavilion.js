// A stone pavilion over 2 by 2 tiles. Its storeys are separate objects, because
// one school map sets the roof straight on the ground. The sprites show the two
// near sides, and the far two are taken to match.
import {pick} from './surface.js';

const corners=[[-1,-1],[1,-1],[1,1],[-1,1]];
// A square ring with cut corners, half width r.
const square=(x,y,r,z,c=r*.2)=>corners.flatMap(([u,v])=>
    (u*v>0 ? [[r,r-c],[r-c,r]] : [[r-c,r],[r,r-c]]).map(([a,b])=>[x+u*a,y+v*b,z]));

function columns(k) {
    for (const [u,v] of corners) {
        const x=u*20, y=v*20;
        k.ball([x,y,1.75],[2.9,2.9,1.75],'ball',{sides:14,rows:8});
        k.lathe([[2,3],[2.1,3.35],[1.75,3.7],[1.6,4.2],[1.5,14.2],[1.9,14.4],[1.9,14.7],[1.6,14.9]],'stone',{at:[x,y],sides:10});
        k.loft([[1.5,14.8],[2,15.5],[2.9,16.3],[3.2,16.7]].map(([r,z])=>square(x,y,r,z,r*.45)),'stone');
        k.loft([[3.5,16.7],[3.7,16.85],[3.7,17.5],[3.4,17.7],[2.8,17.99]].map(([r,z])=>square(x,y,r,z)),'edge');
    }
}

// A side seen from the front as [x, underside, top]: an arch each side of the
// keystone, under a gable.
const wall=[[17.2,1.5,8],[16.2,4.6,8.5],[14,6.8,9.6],[11,8.1,11.1],[7,8.7,12.4],[2.4,8.7,14.4]];

function gable(k) {
    const stations=[...wall.map(([x,a,b])=>[-x,a,b]),...wall.slice().reverse()];
    k.loft(stations.map(([x,a,b])=>[[x,18.8,a],[x,21.8,a],[x,21.8,b],[x,18.8,b]]),'stone');
    // Two courses of molding climb to the keystone.
    for (const m of [-1,1]) for (const [y,Y,a,b,ink] of [[18.4,22.5,-.35,.35,'stone'],[18,23.1,.35,1,'edge']])
        k.loft([[22.6,6.1],[2.2,14.6]].map(([x,z])=>[[m*x,y,z+a],[m*x,Y,z+a],[m*x,Y,z+b],[m*x,y,z+b]]),ink);
    k.loft([[1.7,6.2],[2.4,6.8],[2.4,12.4]].map(([r,z])=>square(0,20.6,r,z)),'stone');
    k.loft([[2.6,12.4],[3.1,12.7],[3.1,13.3],[2.4,13.6]].map(([r,z])=>square(0,20.6,r,z)),'edge');
    k.loft([[2.3,13.6],[2.3,15.9]].map(([r,z])=>square(0,20.6,r,z)),'stone');
    k.loft([[2.7,15.9],[3.1,16.2],[3.1,17],[2.3,17.5]].map(([r,z])=>square(0,20.6,r,z)),'edge');
}

// The ridges and valleys of the roof as [distance from the middle, height].
const ridge=[[19,13.4],[16,14.7],[13,16],[10,17.2],[7,18.2],[3.6,19.1],[0,19.6]];
const valley=[[19,6.6],[16.6,8.9],[14,11.4],[11,14],[7.6,16.6],[4,18.6],[0,19.6]];

function roof(k) {
    for (const [u,v] of corners) {
        k.box([u*20-2.9,v*20-2.9,0],[u*20+2.9,v*20+2.9,6.6],'stone',.3);
        // A pale gutter stone runs up from each corner.
        const s=Math.SQRT1_2, at=(d,w,z)=>[u*(d-w*s),v*(d+w*s),z];
        k.loft([[21.6,1.6,6.3,7.7],[18,1.5,7,9.3],[13.6,.3,11,12.9]].map(([d,w,a,b])=>[at(d,-w,a),at(d,w,a),at(d,w*.5,b),at(d,-w*.5,b)]),'gutter');
    }
    for (const yaw of [0,90,180,270]) k.at([0,0],yaw,()=>{
        gable(k);
        for (const m of [-1,1]) for (let i=1;i<ridge.length;i++) {
            // Each course of tiles laps over the one below it.
            const lap=i>1 ? .22 : 0;
            const low=[[0,ridge[i-1][0],ridge[i-1][1]+lap],[m*valley[i-1][0],valley[i-1][0],valley[i-1][1]+lap]];
            const high=[[m*valley[i][0],valley[i][0],valley[i][1]],[0,ridge[i][0],ridge[i][1]]];
            k.face([...low,...high],[0,0,-30],'tile');
            if (lap) k.face([low[0],low[1],[low[1][0],low[1][1],low[1][2]-lap],[0,low[0][1],low[0][2]-lap]],[0,0,low[0][2]],'tile');
        }
    });
    k.face([[-18.9,-18.9,8.6],[18.9,-18.9,8.6],[18.9,18.9,8.6],[-18.9,18.9,8.6]],[0,0,30],'shade');
}

const stone={stone:26,edge:171,ball:93,gutter:20,shade:132};
const surface=pick({ball:'marble',tile:'matte',shade:'matte'},'stone');
const plot=(prefix,first,order)=>({cells:Object.fromEntries(order.map((o,i)=>[`${prefix}F${first+i}`,o]))});

export const pavilionColumns={
    name:'Pavilion columns',
    placed:7,
    copies:[plot('04',101,[[0,1,0],[1,1,0],[1,0,0],[0,0,0]]),plot('11',154,[[0,1,0],[1,1,0],[1,0,0],[0,0,0]])],
    look:stone, surface,
    build:columns,
};
export const pavilionRoof={
    name:'Pavilion roof',
    placed:8,
    copies:[[plot('04',97,[[1,1,0],[1,0,0],[0,1,0],[0,0,0]]),90],[plot('11',150,[[1,1,0],[1,0,0],[0,1,0],[0,0,0]]),89]]
        .map(([copy,tile])=>({...copy,at:[24,24,0],look:{...stone,tile}})),
    surface,
    hangs:true,
    build:roof,
};
