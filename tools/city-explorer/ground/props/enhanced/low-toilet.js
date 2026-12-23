// A toilet with its cistern on the back of the pan. The pan, seat and lid are
// the finished toilet's; the tank and its lever are new.
import finished, {pan} from './toilet.js';
import {lean, plan, rod, slab} from './bath-kit.js';

function lowToilet(k) {
    pan(lean(k,{round:10,bar:3,slack:.3}));
    // A neck joins the pan to the tank.
    slab(k,[-1.9,-7.2,2.6],[1.9,-3.4,5.6],'bowl');
    const at=(w,d,z)=>plan(w,d,[[.9,1]],[0,-6.6]).map(p=>[...p,z]);
    k.loft([at(4.1,1.75,5.2),at(4.7,2.1,10.5)],'tank');
    k.loft([at(5.05,2.4,10.5),at(5.05,2.4,11),at(4.5,1.9,11.42)],'cap');
    // The lever turns on a boss at the front of the tank.
    rod(k,[[3.4,-4.7,9.7],[3.2,-4,9.65],[1.5,-3.95,9.35]],[.42,.36,.26],'metal');
}

const copy=(tag,at,look)=>({cells:{[tag]:[0,0,0]},at,look});
const wood={bowl:230,water:223,seat:169,tank:169,cap:95,metal:235}, drab={bowl:120,water:242,seat:19,tank:19,cap:120,metal:238};

export default {
    name:'Low toilet',
    placed:19,
    copies:[copy('14F108',[15.8,14.8],wood),copy('15F111',[14,13],wood),copy('28F195',[12.5,12.5],drab)],
    surface:(key,ink)=>key==='tank' || key==='cap' ? 'plastic' : finished.surface(key,ink),
    build:k=>k.within(([x,y,z])=>[x*1.15,y*1.15,z],()=>lowToilet(k)),
};
