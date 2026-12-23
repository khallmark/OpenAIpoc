// A copper canister on three thin legs, with blue studs round the drum and a
// domed lid under a turned finial. Three heights share the lid. The legs reach
// down to a belt.
import {circle} from './parts.js';

function canister(k,[drum,spire]) {
    const z=2.2, top=z+drum;
    for (const [x,y] of circle(3,a=>[3.9*Math.cos(a+.79),3.9*Math.sin(a+.79)])) k.tube([[x,y,-2],[x,y,z+.3]],.42,'leg',3);
    k.lathe([[0,z],[4.7,z],[4.7,top-.3],[5.5,top],[5.5,top+.6],[4.6,top+1],[3.2,top+1.5],[1.7,top+1.9],
        [1.4,top+2.1],[1.7,top+2.4],[1,top+2.4+spire*.7],[0,top+2.4+spire]],'copper',{sides:7});
    // Studs on the drum and round the lid.
    const stud=(r,h,a,size)=>k.loft([-.8,0,.8].map(t=>circle(6,u=>{
        const c=size*Math.sqrt(1-t*t);
        return [r*Math.cos(a)+c*Math.cos(u),r*Math.sin(a)+c*Math.sin(u),h+size*t/k.tall];
    })),'stud');
    for (let i=0;i<4;i++) stud(4.6,z+drum*.62,1.75+i*Math.PI/2,.85);
    for (let i=0;i<6;i++) stud(4,top+1.2,i*Math.PI/3,.5);
}

export default {
    name:'Gem canister',
    placed:24,
    copies:[
        {cells:{'21F181':[0,0,0]},at:[12.5,11.5],shape:[8,3.6]},
        {cells:{'21F182':[0,0,0]},at:[12.5,13.5],shape:[4.6,1.6]},
        {cells:{'21F183':[0,0,0]},at:[16.5,15.5],shape:[2.2,.6]},
    ],
    look:{copper:172,leg:173,stud:10},
    surface:key=>({copper:'gold',leg:'wood',stud:'glaze'})[key],
    build:canister,
};
