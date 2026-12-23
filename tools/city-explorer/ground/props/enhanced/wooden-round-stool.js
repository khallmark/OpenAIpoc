// A round painted seat on four thin wooden legs. Recycling plants hold two
// toppled ones; the larger is drawn twice the size with shorter legs.
import {sized} from './chair-parts.js';
import {circle} from './parts.js';
import {pick} from './surface.js';

function stool(k,z) {
    k.lathe([[0,z-.1],[3.95,z-.1],[4.25,z+.2],[4.25,z+.65],[3.9,z+.95],[0,z+1.05]],'seat',{sides:10});
    for (const [x,y] of circle(4,a=>[2.35*Math.cos(a),2.35*Math.sin(a)])) k.tube([[x,y,0],[x,y,z]],.42,'leg',3);
}

export default {
    name:'Wooden round stool',
    placed:172,
    copies:[
        {cells:{'04F56':[0,0,0]},at:[14.5,15.5],yaw:27},
        {cells:{'21F144':[0,0,0]},at:[10.5,11.5],yaw:27},
        {cells:{'33F194':[0,0,0]},at:[16.75,11.25,3.92],lean:[0,84],yaw:115},
        {cells:{'33F195':[0,0,0]},at:[7.75,17.25,4.98],lean:[0,74],yaw:-26,shape:'large'},
    ],
    look:{seat:102,leg:117},
    surface:pick({seat:'paint'},'wood'),
    soft:true,
    build:(k,shape)=>shape==='large' ? sized(k,1.85,()=>stool(k,3.8)) : stool(k,6.4),
};
