// A burnt-out cooker with four hotplates. In one facing the oven door hangs
// open, and in the other a corner of it is torn off. The back is plain.
import {casing, east, knob, south} from './cabinet-parts.js';
import {circle} from './parts.js';

const W=7.2, D=13.8;

function cooker(k,{ajar}) {
    casing(k,[-W,0,.5],[W,D,8.2],'shell','inside',[[-W+1,1.3,W-1,6,11]]);
    k.box([-W+.5,.5,0],[W-.5,D-.6,.5],'dirt');
    // A raised rim holds the hob.
    k.box([-W-.2,0,8.2],[W+.2,D+.4,8.6],'rim');
    for (const [a,b,c,d] of [[-W-.2,0,W+.2,1],[-W-.2,D-.6,W+.2,D+.4],[-W-.2,1,-W+.8,D-.6],[W-.8,1,W+.2,D-.6]]) k.box([a,b,8.6],[c,d,9],'rim');
    k.face([[-W+.8,1,8.64],[W-.8,1,8.64],[W-.8,D-.6,8.64],[-W+.8,D-.6,8.64]],[0,5,0],'hob');
    for (const x of [-3.1,3.1]) for (const y of [4,10]) k.loft([[2.3,8.64],[2.1,8.95]].map(([r,z])=>circle(12,a=>[x+r*Math.cos(a),y+r*Math.sin(a),z])),'plate');
    k.box([-W+.3,D-.1,6.5],[W-.3,D+.25,7.9],'strip');
    for (const x of ajar ? [-4.8,-1.6,4.8] : [-4.8,-1.6,1.6]) knob(k,x,D+.25,7.2,.65,'knob');
    const door=()=>{
        k.prism(ajar ? [[-W+.4,0],[W-.4,0],[W-.4,5.1],[-W+.4,5.1]] : [[-W+.4,0],[2.2,0],[3.6,1.8],[3,2.6],[W-.4,4],[W-.4,5.1],[-W+.4,5.1]],'y',0,.6,'shell');
        k.box([-3.6,.6,4.1],[3.6,1.2,4.5],'knob');
    };
    // The open door drops forward about its lower edge.
    const a=(ajar ? 38 : 0)*Math.PI/180;
    k.within(([x,y,z])=>[x,D+.05+y*Math.cos(a)+z*k.tall*Math.sin(a),1.2+(z*k.tall*Math.cos(a)-y*Math.sin(a))/k.tall],door);
}

export default {
    name:'Smashed cooker',
    placed:34,
    copies:[
        {cells:{'28F193':[0,0,0]},shape:{ajar:true},...east(11.8,1.0+2.1)},
        {cells:{'28F194':[0,0,0]},shape:{ajar:false},...south(12.2)},
    ],
    look:{shell:120,inside:243,dirt:119,rim:118,hob:113,plate:181,strip:221,knob:132},
    surface:key=>key==='inside' || key==='dirt' || key==='plate' ? 'matte' : key==='strip' ? 'steel' : 'paint',
    build:cooker,
};
