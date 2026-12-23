// A low round stool with a thick pad, a wooden apron and four stout legs.
import {corners, stick} from './chair-parts.js';
import {pick} from './surface.js';

function stool(k) {
    k.lathe([[0,4],[3.55,4],[3.7,4.95]],'wood',{sides:10});
    k.lathe([[3.7,4.95],[4.2,5.1],[4.3,5.55],[4.1,6.1],[3.4,6.42],[0,6.5]],band=>band<2 ? 'rim' : 'pad',{sides:10});
    for (const [x,y] of corners(2.75,2.75)) stick(k,[[x,y,0],[x,y,4.9]],1,1,'wood');
}

export default {
    name:'Low padded stool',
    placed:34,
    copies:[{cells:{'33F208':[0,0,0]},at:[13.5,13.5],yaw:-8}],
    look:{pad:109,rim:219,wood:90},
    surface:pick({pad:'fabric',rim:'fabric'},'wood'),
    soft:true,
    build:stool,
};
