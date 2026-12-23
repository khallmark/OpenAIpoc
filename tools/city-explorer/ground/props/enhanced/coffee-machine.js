// A floor-standing drip machine: a tall column carries a brewing head over a
// round jug, on a rubber base with a steel rail. The sprites are mirror images.
import {soft} from '../machines.js';

function machine(k) {
    k.box([-11.6,-7.6,0],[11.6,7.6,.55],'rail',.2);
    k.box([-10.9,-6.9,.4],[10.9,6.9,.85],'rubber',.15);
    // The column stands at one end.
    k.box([1.8,-4.6,.8],[10,4.6,13],'column',.5);
    // The head hangs clear of the base, with a dark window on both sides.
    soft(k,[-10,-4.6,6.6],[-2.2,4.6,13],.8,'head',{e:.4,n:1});
    for (const s of [-1,1]) {
        k.box([-9.3,Math.min(s*4.4,s*4.85),7.1],[-3.3,Math.max(s*4.4,s*4.85),12.6],'glass',.1);
        k.box([-10,Math.min(s*4.4,s*5.1),6.5],[-3,Math.max(s*4.4,s*5.1),7],'groove',.08);
    }
    // The filter drum fills the corner between head and column.
    k.lathe([[4,5.6],[4.5,6],[4.5,13]],'drum',{at:[-.6,0],sides:9});
    k.lathe([[3.3,5.6],[1,5.2],[.7,4.7],[0,4.7]],'groove',{at:[-3.2,0],sides:6});
    // A ribbed rubber dome closes the top.
    const dome=[[13,0],[13.45,.02],[14.1,.12],[14.9,.35],[15.4,.62],[15.55,1]].map(([z,t])=>{
        const w=10.4*(1-t*.9), d=5.4*(1-t*.8);
        return Array.from({length:20},(_,i)=>{
            const a=i*Math.PI/10, c=Math.cos(a), s=Math.sin(a), r=1/(Math.abs(c)**4+Math.abs(s)**4)**.25;
            return [w*r*c,d*r*s,z];
        });
    });
    k.loft(dome,'rubber');
    // The jug: a white globe with a collar, a lid and a handle.
    k.lathe([[1.6,.85],[2.6,1.3],[3.1,2.3],[2.9,3.3],[2.1,3.95],[1.9,4.3],[2.1,4.4],[0,4.5]],b=>b>4 ? 'groove' : 'jug',{at:[-4.4,0],sides:8});
    k.tube([[-7,0,3.2],[-8.4,0,3.3],[-8.6,0,2.4],[-7.4,0,1.7]],.35,'groove',4);
}

export default {
    name:'Coffee machine',
    placed:28,
    look:{rail:235,rubber:70,column:233,groove:28,head:232,drum:17,glass:135,jug:230},
    copies:[
        {cells:{'01F150':[0,0,0]},at:[12,14]},
        {cells:{'08F166':[0,0,0]},at:[14,12],yaw:270,shape:{mirrored:true}},
    ],
    surface:key=>({rail:'steel',rubber:'plastic',groove:'steel',head:'steel',drum:'chrome',glass:'glass',jug:'glaze'})[key] ?? 'paint',
    build:(k,shape)=>k.within(([x,y,z])=>[shape?.mirrored ? -x : x,y,z],()=>machine(k)),
};
