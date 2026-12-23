// A crystal ball in a cup of carved red wood, on a stack of turned rings.
import {circle} from './parts.js';

const outline=[[4.4,0],[5.7,.4],[6.2,1.4],[5.9,2.3],[5.2,2.7],[5.8,3.2],[6.25,4.2],[5.95,5.2],[5.25,5.6],[6,6.1],[6.55,7.2],[6.5,8.2],[6.1,8.8],[5.5,9]];

function stand(k) {
    k.loft(outline.map(([r,z])=>circle(16,a=>[r*Math.cos(a),r*Math.sin(a),z])),(band,side)=>side<0 ? 'groove' : [3,4,7,8].includes(band) ? 'groove' : 'wood');
    const r=5.4, rows=8;
    k.loft(Array.from({length:rows},(_,i)=>{
        const t=(-.05+i/(rows-1)*.53)*Math.PI;
        return circle(18,a=>[r*Math.cos(t)*Math.cos(a),r*Math.cos(t)*Math.sin(a),8.6+r*Math.sin(t)/k.tall]);
    }),'ball');
}

export default {
    name:'Amber stand',
    placed:37,
    copies:[{cells:{'06F41':[0,0,0]},at:[12,12]}],
    look:{wood:89,groove:167,ball:212},
    surface:key=>key==='ball' ? 'glaze' : 'wood',
    soft:true,
    build:stand,
};
