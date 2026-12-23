// The office photocopier, straight from the assembly line. Its legs reach down
// to a belt.
import photocopier, {sizedCopier} from './photocopier.js';

// Drawn at the size of the copier that stands beside it, 06F7 to 06F10.
const size=.87;

function factoryCopier(k) {
    k.within(p=>p.map(v=>v*size),()=>{
        sizedCopier(k);
        for (const x of [-7.4,7.4]) for (const y of [-6.8,6.8]) k.lathe([[.9,-2.29],[.9,.1]],52,{at:[x,y],sides:4,phase:.5});
    });
}

export default {
    name:'Factory copier',
    placed:18,
    copies:[{cells:{'21F164':[0,0,0]},at:[11.4,11.4],yaw:315}],
    surface:photocopier.surface,
    build:factoryCopier,
};
