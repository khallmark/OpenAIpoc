// A loveseat with a rolled back and arms on a dark plinth. The Church lines them
// up as pews. The sprite's tapestry is too speckled to read as a pattern, so the
// cloth is plain, with paler rolls and the palest seat.
import {each, leaned, roll, rounded, slab} from './sofa-parts.js';

function loveseat(k) {
    k.prism([[-5.6,0],[5.4,0],[5.4,1.9],[-5.6,1.9]],'x',-10.6,10.6,'plinth');
    slab(k,[[-6,1.8],[6,1.8],[6.2,4.3],[-6,4.3]],[-9.6,9.6],'cloth',{ease:0});
    slab(k,rounded([-4,4.2],[6.5,5.4],.9),[-9.2,9.2],'seat',{ease:.6});
    slab(k,leaned([[-6,1.8],[-3.6,1.8],[-3.6,9.4],[-6,9.4]],-.08,2),[-11,11],'cloth',{ease:0});
    roll(k,[[-10.9,-5.6,9.4],[10.9,-5.6,9.4]],1.35,'light');
    each(s=>{
        k.prism([[-5.6,1.8],[6.1,1.8],[6.1,6.7],[-5.6,6.7]],'x',...[s*9.2,s*11.3].sort((a,b)=>a-b),'cloth');
        roll(k,[[s*10.5,-4.4,6.9],[s*10.5,5.9,6.9]],1.3,'light');
    });
}
const seat=(tag,yaw,at)=>({cells:{[tag]:[0,0,0]},yaw,at});
export default {
    name:'Tapestry loveseat',
    placed:220,
    copies:[seat('06F51',0,[12,7.5]),seat('36F33',0,[12,7.5]),seat('06F52',270,[7.5,12]),seat('06F53',180,[12,16.5]),seat('06F54',90,[16.5,12])],
    look:{cloth:48,light:92,seat:93,plinth:243},
    surface:key=>key==='plinth' ? 'matte' : 'fabric',
    build:loveseat,
};
