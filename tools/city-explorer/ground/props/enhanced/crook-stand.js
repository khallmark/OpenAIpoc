// A slim stand on four bowed feet, with a wooden grip and a tube that crooks
// over toward +y. The sprites show the hanging end long on one and short on
// the other.
import {circle} from './parts.js';

function stand(k,drop) {
    for (const [c,s] of circle(4,a=>[Math.cos(a+.79),Math.sin(a+.79)]))
        k.tube([[0,1.7],[1.3,1.75],[2.6,1.4],[3.5,.6],[3.8,.25]].map(([r,z])=>[r*c,r*s,z]),[.45,.45,.42,.38,.42],'tube',8);
    k.lathe([[.85,1.2],[.95,1.6],[.95,2.3],[.7,2.7],[.7,17]],'tube',{sides:12});
    k.lathe([[.6,11.3],[1.25,11.5],[1.35,11.8],[1.35,16.1],[1.2,16.4],[.6,16.6]],'grip',{sides:14});
    k.tube([[0,0,16.4],[0,0,17],[0,.7,17.5],[0,2,17.55],[0,5,17.1],[0,5.8,16.7],[0,6.1,16],[0,6.1,16-drop],[0,5.8,15.7-drop],[0,5,15.6-drop],[0,4.6,16-drop]],.38,'tube',8);
}

export default {
    name:'Crook stand',
    placed:4,
    copies:[
        {cells:{'21F205':[0,0,0]},at:[16,14.5],yaw:270,shape:5.4},
        {cells:{'21F206':[0,0,0]},at:[17.5,14.5],yaw:90,shape:1.4},
    ],
    look:{tube:17,grip:114},
    surface:key=>key==='grip' ? 'wood' : 'chrome',
    build:stand,
};
