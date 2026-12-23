// A cane double bed over four cells, with cream bedding. The sprite's black
// outlines and loose green pixels are left off the sheets.
import {bow, bowed, lean, mirror, plank} from './bed-parts.js';
import {pillow} from './four-poster-bed.js';

const W=15.4, L=19;

function end(k,y,low,high,sill) {
    const over=bow(W,low,high);
    mirror(s=>k.box([s*W-.65,y-.65,0],[s*W+.65,y+.65,low+.3],'cane'));
    bowed(k,[W,low,high],y,[1.1,1.1],'rim');
    const n=16;
    for (let i=1;i<n;i++) {
        const x=-W+i*2*W/n;
        plank(k,[x-.55,y-.22,sill],[x+.55,y+.22,over(x)-.2],i%2 ? 'cane' : 'dark');
    }
    // Two woven bands tie the canes together.
    plank(k,[-W+.5,y-.45,sill],[W-.5,y+.45,sill+.7],'rim');
    plank(k,[-W+.5,y-.45,2.6],[W-.5,y+.45,3.5],'rim');
}

function bed(k) {
    end(k,-L,10.2,15.6,5);
    end(k,L,7.6,12,6);
    plank(k,[-W+.6,-L+.4,2.4],[W-.6,L-.4,4.4],'frame');
    k.box([-W+.5,-L+.6,4],[W-.5,L-.6,6.6],'sheet',.7);
    // A loose cover with a rolled edge, short of the pillows.
    k.box([-W+.1,-8.4,4.8],[W-.1,L-1,7.1],'cover',.8);
    k.tube([[-W+.5,-8.5,6.9],[-5,-8.7,7],[4,-8.4,7],[W-.5,-8.6,6.9]],.5,'hem',4);
    mirror(s=>lean(k,[s*7.3,-13.1,8.2],27,()=>pillow(k,[7,4.9,.95],{rows:5,trim:null})));
}

export default {
    name:'Cane bed',
    placed:35,
    copies:[{cells:{'28F171':[0,0,0],'28F174':[1,0,0],'28F172':[0,1,0],'28F173':[1,1,0]},at:[24,25]}],
    look:{cane:181,dark:67,rim:117,frame:77,sheet:20,cover:19,hem:120,pillow:94},
    surface:key=>key==='frame' ? 'matte' : ['cane','dark','rim'].includes(key) ? 'wood' : 'fabric',
    build:bed,
};
