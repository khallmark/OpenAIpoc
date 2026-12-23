// A low stool with a square vinyl pad on four wooden legs.
import {ring} from '../seating.js';
import {corners, stick} from './chair-parts.js';
import {pick} from './surface.js';

function stool(k) {
    const pad=(size,z)=>ring(20,3.75*size,3.75*size,.3).map(([x,y])=>[x,y,z]);
    k.loft([[.9,4.75],[1,4.98],[1,5.6],[.93,5.98],[.6,6.12]].map(p=>pad(...p)),'pad');
    for (const [x,y] of corners(2.3,2.3)) stick(k,[[x,y,0],[x,y,4.8]],1.05,1.05,'leg');
    // Rails tie the legs under the pad.
    for (const s of [-2.3,2.3]) {
        stick(k,[[-2.3,s,4.3],[2.3,s,4.3]],.5,1.1,'leg');
        stick(k,[[s,-2.3,4.3],[s,2.3,4.3]],.5,1.1,'leg');
    }
}

const dull={pad:165,leg:118};
export default {
    name:'Square pad stool',
    placed:93,
    copies:[{cells:{'03F199':[0,0,0]},at:[13,14]},{cells:{'33F202':[0,0,0]},at:[13,14],look:dull}],
    look:{pad:163,leg:116},
    surface:pick({pad:'leather'},'wood'),
    soft:true,
    build:stool,
};
