import {deskTop, deskLeg, items, edge} from '../tables.js';
import {all, pick} from './surface.js';

// The same top, legs and rails as the drawer end, joined by a bowed,
// chamfered stretcher whose tenons go through the legs.
function legEnd(k,item) {
    deskTop(k,-1);
    for (const y of [-7.2,7.2]) {
        deskLeg(k,7.8,y);
        k.box([-edge,y-.35,10.4],[7.2,y+.35,11.7],182);
        // The tenon shows through the leg, pinned by a dowel.
        const s=Math.sign(y);
        k.box([7.55,y+s*.6,2.68],[8.05,y+s*.78,3.32],182);
        k.tube([[8.4,y,3],[8.56,y,3]],.14,182,6);
    }
    // The chamfered stretcher bows up between the legs.
    const ys=[-6.6,-5.4,-4,-2,0,2,4,5.4,6.6], bow=y=>Math.cos(y/6.6*Math.PI/2)**.7;
    const c=.14, rim=[[-.35,-.4+c],[-.35+c,-.4],[.35-c,-.4],[.35,-.4+c],[.35,.4-c],[.35-c,.4],[-.35+c,.4],[-.35,.4-c]];
    k.loft(ys.map(y=>rim.map(([x,z])=>[7.8+x,y,3+.5*bow(y)+z])),90);
    k.box([7.45,-6.6,10.4],[8.15,6.6,11.7],182);
    items[item]?.(k);
}

export default {
    name:'Desk, leg end',
    surface:pick({240:'chrome',243:'matte',236:'chrome',235:'chrome',113:'plastic',215:'plastic',232:'plastic',
        ...all('17 19 220 230 231','paper'),...all('10 101 105 114 153 155 162 163 164 165 166 217','leather')},'wood'),
    build:legEnd,
};
