// A wrecked fridge. In one facing both doors hang ajar and the lower one is
// slashed. In the other only torn halves are left. The back is plain.
import {casing, east, hinged, south} from './cabinet-parts.js';

const W=7.4, D=9.4;

function fridge(k,{torn}) {
    casing(k,[-W,0,.5],[W,D,15.7],'shell','inside',[[-W+.8,11.4,W-.8,15,8],[-W+.8,1.6,W-.8,10.6,8]]);
    k.box([-W,0,15.7],[W,D+.1,16.3],'top',.15);
    k.box([-W+.5,.5,0],[W-.5,D-.6,.5],'dirt');
    for (const z of [4.4,7.4]) k.box([-W+.8,1.5,z],[W-.8,D-.8,z+.25],'rack');
    const leaf=(points,ink='door')=>k.prism(points,'y',-.1,.6,ink);
    const grip=(x,z,Z)=>k.box([x,.6,z],[x+.5,1.2,Z],'grip');
    if (torn) {
        hinged(k,-W+.1,D+.2,86,()=>leaf([[0,11.3],[0,16],[4.6,15.2],[7.4,13.2],[7,9.8],[5.4,10.6]]));
        hinged(k,-W+.1,D+.2,9,()=>{
            leaf([[0,1.6],[0,9.4],[1.4,10.7],[4.8,9.6],[8.6,7.4],[8.6,.6]]);
            grip(1.2,5.4,8.6);
        });
        return;
    }
    hinged(k,-W+.1,D+.2,44,()=>{
        leaf([[0,11.3],[14.2,11.3],[14.2,16],[0,16]]);
        grip(1.6,12.2,15);
        k.box([8.6,.6,13.2],[11.6,.75,13.8],'badge');
        // Slashes split the lower door into strips.
        leaf([[0,8.6],[14.2,8.2],[14.2,10.7],[0,10.7]]);
        leaf([[0,2.6],[2.8,3.4],[3.6,8.7],[0,8.7]]);
        leaf([[5,8.6],[4.8,4.2],[6.2,3.2],[9.2,3.8],[8.8,8.5]]);
        leaf([[10.4,8.5],[11.2,4.4],[14.2,3.6],[14.2,8.4]]);
        grip(1.2,6,9.8);
    });
}

export default {
    name:'Smashed fridge',
    placed:51,
    copies:[
        {cells:{'28F191':[0,0,0]},shape:{torn:false},...east(14.6)},
        {cells:{'28F192':[0,0,0]},shape:{torn:true},...south(13.8)},
    ],
    look:{shell:120,top:171,door:120,inside:77,dirt:119,rack:94,grip:221,badge:162},
    surface:key=>key==='inside' || key==='dirt' ? 'matte' : key==='grip' || key==='rack' ? 'steel' : 'paint',
    build:fridge,
};
