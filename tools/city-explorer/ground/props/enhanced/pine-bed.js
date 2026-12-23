// A pine double bed with bowed, slatted ends and a blue blanket, over four cells.
// The far side mirrors the one the sprite shows.
import {bar, bow, bowed, cover, dome, lean, mirror, plank} from './bed-parts.js';
import {pillow} from './four-poster-bed.js';

const W=13.6, L=18;

function end(k,y,low,high) {
    const over=bow(W,low,high);
    mirror(s=>plank(k,[s*W-.75,y-.75,0],[s*W+.75,y+.75,low+.35],'wood'));
    bowed(k,[W,low,high],y,[1.3,1.25],'wood');
    for (let i=1;i<8;i++) {
        const x=-W+i*2*W/8;
        bar(k,[x,y,5.6],over(x)-.2,.6,'slat',4);
    }
    plank(k,[-W+.6,y-.4,5.2],[W-.6,y+.4,6.1],'wood');
    plank(k,[-W+.6,y-.4,2.2],[W-.6,y+.4,3.1],'wood');
    plank(k,[-W+.6,y-.2,3.1],[W-.6,y+.2,5.2],'panel');
}

function bed(k) {
    end(k,-L,11.4,15.8);
    end(k,L,8.6,12.6);
    mirror(s=>plank(k,[s*(W-1.1)-.3,-L+.7,2.2],[s*(W-1.1)+.3,L-.7,4.2],'wood'));
    plank(k,[-W+1.5,-L+.8,2.4],[W-1.5,L-.8,6.6],'sheet');
    // The blanket hangs nearly to the floor and domes over the middle.
    const line=grow=>dome(W+grow-.1,1.6,10+grow,13,[.42,.8]);
    cover(k,[[-5,line(0)],[15.4,line(0)],[16.6,line(-.6)]],'blanket','blanket');
    // It is turned down to show a lighter lining.
    cover(k,[[-9.3,line(-.2)],[-8.7,line(.35)],[-6.8,line(.6)],[-4.8,line(.35)],[-4.3,line(-.1)]],
        (band)=>band===1 || band===2 ? 'light' : 'lining','lining');
    mirror(s=>lean(k,[s*6.3,-13.2,9.2],30,()=>pillow(k,[6.2,3.9,1.35],{rows:4,trim:null})));
}

export default {
    name:'Pine bed',
    placed:9,
    copies:[
        {cells:{'05F145':[0,0,0],'05F147':[1,0,0],'05F144':[0,1,0],'05F146':[1,1,0]},at:[24.5,25]},
        {cells:{'14F113':[0,0,0],'14F115':[1,0,0],'14F112':[0,1,0],'14F114':[1,1,0]},at:[24.5,25]},
    ],
    look:{wood:169,slat:114,panel:147,sheet:202,blanket:201,light:8,lining:10,pillow:231},
    surface:key=>key==='wood' || key==='slat' ? 'wood' : key==='panel' ? 'paint' : 'fabric',
    build:bed,
};
