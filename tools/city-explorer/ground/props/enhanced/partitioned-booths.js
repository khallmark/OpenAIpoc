// Two writing booths against a wall: tall screens over a shared shelf, joined by
// a header board. The screens narrow below the shelf.
import {east, south} from './cabinet-parts.js';

function booths(k,{mirror}) {
    k.within(([x,y,z])=>[mirror ? -x : x,y,z],()=>{
        for (const x of [-11.9,-.4]) {
            k.box([x,0,9],[x+.8,10.4,17.9],'screen');
            k.box([x,10.4,9],[x+.8,10.8,17.9],'edge');
            k.box([x,0,0],[x+.8,6.2,9],'screen');
            k.box([x,6.2,0],[x+.8,6.6,9],'rim');
        }
        for (const [x,X] of [[-11.1,-.4],[.4,11.9]]) {
            k.box([x,0,7.4],[X,6.4,8.1],'shelf',.1);
            k.box([x,0,0],[X,.5,7.4],'panel');
            k.box([x,0,14.9],[X,.6,17.9],'panel');
        }
    });
}

export default {
    name:'Partitioned booths',
    placed:6,
    copies:[
        {cells:{'02F96':[0,0,0]},shape:{mirror:false},...south(12)},
        {cells:{'02F97':[0,0,0]},shape:{mirror:true},...east(12)},
    ],
    look:{screen:170,edge:102,rim:101,shelf:94,panel:169},
    surface:key=>key==='shelf' || key==='panel' ? 'wood' : 'paint',
    build:booths,
};
