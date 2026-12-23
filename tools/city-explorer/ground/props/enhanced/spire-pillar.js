// The rippled pillar of globe-pillar.js, cut short under a tall needle. In the
// church most stand on a globe one floor down, where there is no floor slab, so
// the shaft starts at the bottom of its tile.
import {circle} from './parts.js';
import {pillar, ripples} from './globe-pillar.js';

function spire(k) {
    pillar(k,5.5,[[0,-2],...ripples(2,7.7,.6),[-1.3,9.1],[-3.2,10.1]]);
    k.face(circle(8,a=>[5.9*Math.cos(a+Math.PI/8),5.9*Math.sin(a+Math.PI/8),-2]),[0,0,0],'stone');
    k.lathe([[2.35,10],[1.75,10.9],[1.6,11.9],[1.05,12.4],[.95,13.9],[.5,14.4],[.38,16.4],[0,17.4]],'metal',{sides:8});
}

export default {
    name:'Spire pillar',
    placed:51,
    copies:[{cells:{'01F95':[0,0,0]},at:[12.2,12]}],
    look:{stone:18,metal:246},
    surface:key=>key==='metal' ? 'gold' : 'matte',
    hangs:true,
    soft:true,
    build:spire,
};
