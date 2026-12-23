// A folding table in two halves: a glass top in a gray tube frame over crossed,
// bowed chrome legs and one stretcher that runs on into the other half.
import {molding} from './table-parts.js';
import {book} from './table-wares.js';

const E=11.999, W=11, T=11.4;
function half(k, item) {
    const poly=[[-W,-E],[W,-E],[W,10.6],[-W,10.6]], joints=[0];
    molding(k,poly,[[.9,T-1],[0,T-.8],[0,T-.25],[.25,T],[1.5,T]],'frame',{joints,top:'glass'});
    k.face([[-W+.9,-E,T-1],[W-.9,-E,T-1],[W-.9,9.7,T-1],[-W+.9,9.7,T-1]],[0,0,T],'under');
    for (const s of [-1,1]) k.tube([[-6,T-1],[-5.2,8],[-2.6,6],[1.4,4.7],[5.4,3],[7.8,.1]].map(([x,z])=>[.8+x*s,7+s*.45,z]),.5,'chrome',3);
    k.tube([[.8,7,5.2],[.8,-E,5.2]],.45,'chrome',3);
    if (item) {
        book(k,[-1,.3,T],-20,[4.6,5.4,.6],'blue');
        book(k,[1,-8.6,T],24,[4.6,4.4,.6],'red');
    }
}

const copy=(tag,yaw,shape)=>({cells:{[tag]:[0,0,0]},yaw,shape});
export default {
    name:'Folding table',
    placed:359,
    copies:[copy('05F62',0),copy('05F60',-90),copy('05F63',180),copy('05F61',90),copy('06F114',0,'books')],
    look:{frame:237,glass:233,under:235,chrome:234,blue:105,red:90},
    surface:key=>({frame:'steel',glass:'glass',under:'matte',chrome:'chrome',231:'paper'})[key] ?? 'leather',
    build:half,
};
