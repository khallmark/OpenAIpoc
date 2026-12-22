import {deskTop, deskLeg, items, edge} from '../tables.js';
import {pull, relief} from './parts.js';
import {all, pick} from './surface.js';

// Paneled drawers and a paneled back.
function drawerEnd(k,item) {
    deskTop(k,1);
    for (const x of [-7.8,5.3]) for (const y of [-7.2,7.2]) deskLeg(k,x,y);
    k.box([-7.4,-7.2,1.5],[4.9,7,11.7],91);
    k.at([-1.25,0],180,()=>relief(k,[-5.6,1.8],[5.6,11.4],[[0,7.1],[0,7.45],[.9,7.45],[1.2,7.25]],90));
    k.at([0,0],90,()=>relief(k,[-6.3,2],[6.3,11.3],[[0,7.3],[0,7.7],[1,7.7],[1.3,7.45]],91));
    for (const [z,h] of [[1.7,4.7],[6.65,2.3],[9.2,2.3]]) {
        relief(k,[-7,z],[4.5,z+h],[[0,6.9],[0,7.5],[.2,7.7],[.75,7.7],[1.05,7.48]],90);
        const y=z+h*.5+(h>3 ? 1 : 0);
        pull(k,-2.8,.3,7.4,y,.85,.27,240);
        for (const x of [-2.8,.3]) k.box([x-.4,7.4,y-.3],[x+.4,7.62,y+.3],240,.1);
    }
    k.tube([[3.4,7.4,10.4],[3.4,7.75,10.4]],.3,240,8);
    for (const y of [-7.2,7.2]) k.box([5.9,y-.35,10.4],[edge,y+.35,11.7],182);
    items[item]?.(k);
}

export default {
    name:'Desk, drawer end',
    surface:pick({240:'chrome',243:'matte',236:'chrome',235:'chrome',113:'plastic',215:'plastic',232:'plastic',
        ...all('17 19 220 230 231','paper'),...all('10 101 105 114 153 155 162 163 164 165 166 217','leather')},'wood'),
    build:drawerEnd,
};
