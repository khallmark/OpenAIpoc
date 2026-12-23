// A round tub chair: one padded wall runs from arm to arm round the seat.
import {circle} from './parts.js';

function tub(k) {
    // Each station of the wall: outside and inside, from the right arm round the back.
    const stations=[[6.4,5.4,8.2],[6.5,2.7,8.3]];
    const path=Array.from({length:15},(_,i)=>{
        const t=i/14, a=Math.PI*t;
        return {x:Math.cos(a),y:-Math.sin(a),h:8.4+1.9*Math.sin(a)**1.3};
    });
    const walls=[...stations.map(([r,y,h])=>[r,y,h,1]),...path.map(({x,y,h})=>[x*6.5,y*6.4-.2,h,0]),...stations.slice().reverse().map(([r,y,h])=>[-r,y,h,-1])];
    const thick=2.1, rings=walls.map(([x,y,h],i)=>{
        const s=i<2 ? 1 : i>=walls.length-2 ? -1 : 0, nx=s || x/6.5, ny=s ? 0 : (y+.2)/6.4;
        const at=(d,z)=>[x-nx*d,y-ny*d,z];
        return [at(.5,.8),at(0,1.4),at(0,h-.6),at(.7,h),at(thick-.7,h),at(thick,h-.6),at(thick,.8)];
    });
    k.loft(rings,'cloth',{caps:false,open:true});
    // The arms end in rounded fronts.
    for (const ring of [rings[0],rings.at(-1)]) {
        const nose=ring.map(([x,,z],i)=>{
            const m=(ring[1][0]+ring[5][0])/2;
            return [m+(x-m)*.72,6.4,z-(i>1 && i<6 ? .35 : 0)];
        });
        for (let i=1;i<ring.length;i++) k.face([ring[i-1],ring[i],nose[i],nose[i-1]],[(ring[1][0]+ring[5][0])/2,5,4],'cloth');
        k.face([ring[0],nose[0],nose.at(-1),ring.at(-1)],[ring[3][0],5,6],'cloth');
        k.face(nose,[nose[3][0],5,4],'cloth');
    }
    // Seat pad and the panel under it.
    const front=[[6.1,.9],[6.4,2.8],[6.3,4.2],[5.5,5]];
    for (let i=1;i<front.length;i++) k.face([[-5,...front[i-1]],[5,...front[i-1]],[5,...front[i]],[-5,...front[i]]],[0,0,2],'seat');
    k.face([[-5,5.5,5],[5,5.5,5],...path.map(({x,y})=>[x*5,y*4.8-.2,4.6])],[0,0,0],'seat');
    k.loft([.05,.9].map(z=>circle(14,a=>[5*Math.cos(a),5*Math.sin(a)-.2,z])),'foot');
}
export default {
    name:'Tub armchair',
    placed:101,
    copies:[['15F40',0,[12.5,14]],['15F41',270,[13,13]],['15F42',180,[13.5,16]],['15F43',90,[15,13]]].map(([tag,yaw,at])=>({cells:{[tag]:[0,0,0]},yaw,at})),
    look:{cloth:224,seat:224,foot:242},
    surface:key=>key==='foot' ? 'plastic' : 'fabric',
    build:tub,
};
