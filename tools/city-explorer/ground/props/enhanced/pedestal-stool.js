// A square-topped stool on a steel post with four splayed feet.
import {ring} from '../seating.js';
import {circle} from './parts.js';
import {pick} from './surface.js';

function stool(k) {
    const top=(size,z)=>ring(16,3.6*size,3.6*size,.2).map(([x,y])=>[x,y,z]);
    k.loft([[.92,8.1],[1,8.25],[1,8.6],[.94,8.75]].map(p=>top(...p)),'seat');
    k.lathe([[0,.8],[1,.95],[1,1.6],[.5,1.9],[.55,7.6],[1.9,8.1]],'steel',{sides:4});
    for (const [c,s] of circle(4,a=>[Math.cos(a),Math.sin(a)]))
        k.tube([[.5,1.5],[2.4,1.15],[4.3,.35]].map(([r,z])=>[r*c,r*s,z]),[.7,.62,.5],'steel',3);
}

export default {
    name:'Pedestal stool',
    placed:108,
    copies:[{cells:{'04F58':[0,0,0]},at:[12,15]},{cells:{'08F224':[0,0,0]},at:[12.25,14.75],look:{seat:225,steel:234}}],
    look:{seat:102,steel:234},
    surface:pick({seat:'plastic'},'chrome'),
    soft:true,
    build:stool,
};
