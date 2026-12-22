import {crates} from '../decor.js';
import {pick} from './surface.js';

// Iron corners.
function boundCrates(k,boxes) {
    crates(k,boxes);
    const R=9.9, H=9.95, out=.05, arm=2.7;
    for (const [x,y,z,yaw] of boxes) k.at([x,y,z],yaw,()=>{
        for (let side=0;side<4;side++) k.at([0,0],side*90,()=>{
            for (const s of [-1,1]) for (const [low,high] of [[.05,1.9],[H-1.9,H-.05]])
                k.face([[s*R,R+out,low],[s*(R-arm),R+out,low],[s*(R-arm),R+out,high],[s*R,R+out,high]],[0,0,H/2],238);
            k.face([[R,R,H+out],[R-arm,R,H+out],[R-arm,R-1.9,H+out],[R-1.9,R-1.9,H+out],[R-1.9,R-arm,H+out],[R,R-arm,H+out]],[0,0,0],238);
        });
    });
}

export default {
    name:'Wooden crates',
    surface:pick({joint:'matte',238:'steel'},'wood'),
    build:boundCrates,
};
