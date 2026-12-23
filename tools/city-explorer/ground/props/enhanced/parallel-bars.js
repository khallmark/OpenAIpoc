// Two wooden rails on chrome posts, standing on a blue mat.
import {mirror} from './gym-parts.js';

function bars(k) {
    k.box([-5.7,-11.7,0],[5.7,11.7,1.1],'mat',.45);
    mirror(s=>{
        const x=s*3.8;
        mirror(t=>{
            k.lathe([[.95,1.05],[.95,1.3],[.52,1.5],[.52,11.3]],'post',{at:[x,t*9.2],sides:3});
            k.box([x-.7,t*9.2-.9,10.9],[x+.7,t*9.2+.9,11.45],'post',.15);
        });
        k.tube([[x,-11.6,11.9],[x,11.6,11.9]],.85,'rail',5);
    });
}

export default {
    name:'Parallel bars',
    placed:34,
    copies:[{cells:{'03F180':[0,0,0]},at:[8,12]},{cells:{'05F91':[0,0,0]},at:[9.9,12]},{cells:{'04F51':[0,0,0]},at:[12,11.5],yaw:90}],
    look:{mat:10,post:221,rail:115},
    surface:key=>({mat:'leather',post:'chrome',rail:'wood'})[key],
    build:bars,
};
