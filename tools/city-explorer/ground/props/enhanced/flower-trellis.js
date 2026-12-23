// A wooden trellis fixed outside an upper wall: white panels between posts, with
// flowers under an arched top rail. It stands clear of the wall it hangs on.
import {board} from './cabinet-parts.js';
import {circle} from './parts.js';

const crest=x=>9+2.3*Math.cos(Math.PI*x/21);

function trellis(k) {
    for (const x of [-9.2,-3.1,3.1,9.2]) board(k,[x-.4,.1,0],[x+.4,.9,crest(x)+.3],'post','t');
    for (const x of [-6.15,0,6.15]) board(k,[x-2.6,.2,.5],[x+2.6,.7,5.7],'panel','lr');
    const xs=[-10,-6.5,-2.5,2.5,6.5,10];
    k.loft(xs.map(x=>[[x,0,crest(x)],[x,2,crest(x)],[x,2,crest(x)+1],[x,0,crest(x)+1]]),'rail');
    // Six tufts of leaves and blooms.
    [-8,-5,-1.7,1.6,4.7,7.8].forEach((x,i)=>{
        const z=crest(x)-1.1+i%2*.3, r=1.25;
        k.loft([[.3,-.9],[1,0],[.4,.75]].map(([s,h])=>circle(5,a=>[x+r*s*Math.cos(a+i),1.25+.95*s*Math.sin(a+i),z+h])),['leaf','pink','leaf','cream','leaf','blue'][i]);
    });
}

export default {
    name:'Flower trellis',
    placed:155,
    copies:[
        {cells:{'07F29':[0,0,0]},at:[13.4,3.05,.05],yaw:0},
        {cells:{'07F30':[0,0,0]},at:[3.05,13.4,.05],yaw:-90},
    ],
    look:{post:176,rail:176,panel:230,leaf:127,pink:113,cream:19,blue:104},
    surface:key=>key==='post' || key==='rail' ? 'wood' : key==='panel' ? 'paint' : 'foliage',
    build:trellis,
};
