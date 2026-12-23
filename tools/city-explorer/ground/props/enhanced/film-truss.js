// One tile of a lighting truss with a green spotlight on a bent bracket. Tiles join
// end to end, and one room holds 80 of them, so each part has few sides.
import {circle} from '../machines.js';
import {rod} from './film-parts.js';

function truss(k) {
    for (const z of [9.6,3.8]) rod(k,[[1.2,0,z],[1.2,24,z]],.65,'steel',4,true);
    for (const y of [9,21]) rod(k,[[1.2,y,3.8],[1.2,y,9.6]],.45,'dark',3);
    rod(k,[[1.2,7,9.6],[1.8,6.6,5.2],[3.6,5,4.6]],.35,'steel',3);
    // The can: a pale back, a green barrel and a lit gel, tipped outward.
    k.loft([[3.2,2],[7,1.8],[8,.9]].map(([z,r])=>circle(r,6).map(([a,b])=>[4.5+a+(6-z)*.35,4.2+b,z])),
        (band,side)=>side<0 ? (band ? 'cap' : 'gel') : band ? 'cap' : 'body');
}

export default {
    name:'Film lighting truss',
    placed:144,
    copies:[{cells:{'50F200':[0,0,0]},at:[0,0,0]}],
    look:{steel:233,dark:52,body:152,gel:224,cap:234},
    surface:key=>({steel:'steel',gel:'glaze'})[key] ?? 'paint',
    build:truss,
};
