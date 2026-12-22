import {edge, steelTop} from '../tables.js';
import {frame} from './steel-table.js';
import {pick} from './surface.js';

// The steel table's frame with an undershelf that has a raised lip and clamps to the legs.
function shelfTable(k) {
    steelTop(k,16,edge);
    frame(k,16);
    steelTop(k,7.4,10.4);
    // The lip keeps things from rolling off the shelf.
    for (const [yaw,r] of [[0,10.4],[90,10.1],[180,10.4],[270,10.1]])
        k.at([0,0],yaw,()=>k.box([-r,10.1,7.3],[r,10.4,7.95],25));
    for (const x of [-10,10]) for (const y of [-10,10])
        k.lathe([[.9,5.6],[1.08,5.65],[1.08,6.05],[.9,6.1]],239,{at:[x,y],sides:10});
}

export default {
    name:'Steel shelf table',
    surface:pick({242:'matte'},'steel'),
    build:shelfTable,
};
