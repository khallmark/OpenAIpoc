// A two-tile control desk: a bed of keys on a deck that sweeps up into a high
// back with a strip of windows. The keys are the photocopier's. The halves are separate pieces, because two
// tilesets pair the same front with a different back. The far end mirrors the
// near one and the rear is plain; the sprites hide both.
import {key} from '../machines.js';
import {pick} from './surface.js';

// [x, z] from the high back down to the front edge.
const deck=[[2.5,15],[2.7,14],[3.5,12.6],[4.8,11.2],[6.4,9.9],[8.4,8.9],[11,8.2],[23.6,7.5]];
const bed=[8.2,21.8], slope=x=>9.25-(x-bed[0])*.0956;

function half(k,part) {
    const front=part==='front', [y,Y]=front ? [0,23.7] : [.3,24];
    const bar=([x,z],[X,Z],from,to,ink)=>k.prism([[x,z],[X,z],[X,Z],[x,Z]],'y',from,to,ink);
    for (let i=1;i<deck.length;i++) {
        const [[x,z],[X,Z]]=[deck[i-1],deck[i]];
        // Split from the center, so the smooth normals agree where the halves meet.
        const strip=[[x,y,z],[X,y,Z],[X,Y,Z],[x,Y,z]], middle=[(x+X)/2,(y+Y)/2,(z+Z)/2];
        strip.forEach((p,n)=>k.face([p,strip[(n+1)%4],middle],[0,12,0],'body'));
        for (const end of [y,Y]) k.face([[x,end,0],[X,end,0],[X,end,Z],[x,end,z]],[x,12,1],'body');
    }
    k.face([[23.6,y,0],[23.6,Y,0],[23.6,Y,7.5],[23.6,y,7.5]],[0,12,0],'body');
    bar([.3,0],[2.5,19.5],y,Y,'body');
    bar([.1,19.5],[.8,19.9],y,Y,'frame');

    // The outer end is edged in light metal, which runs on along the front.
    const [e,E]=front ? [23.7,24] : [0,.3];
    bar([.1,0],[2.5,19.9],e,E,'trim');
    bar([2.5,6.4],[24,7.2],e,E,'trim');
    bar([23.6,6.4],[24,6.9],y,Y,'trim');

    // Windows on both faces of the back, divided by pairs of posts.
    for (const [a,b] of front ? [[0,4.5],[9.5,20.5]] : [[4.5,10.5],[13.5,24]]) for (const [x,inside] of [[2.56,0],[.22,3]])
        k.face([[x,a,17.6],[x,b,17.6],[x,b,19.3],[x,a,19.3]],[inside,12,18],'pane');
    for (const p of front ? [5.4,7.2] : [1,2.8,11,12.8]) bar([2.5,15.5],[2.85,19.4],p,p+.45,'post');
    bar([2.5,17.2],[2.8,17.55],y,Y,'frame');
    bar([2.5,15.4],[2.75,15.7],y,Y,'frame');

    const [from,to]=front ? [0,20.3] : [5.7,24], cols=7, wide=(bed[1]-bed[0])/cols;
    k.prism([[bed[0],7],[bed[1],7],[bed[1],slope(bed[1])],[bed[0],slope(bed[0])]],'y',from,to,'bed');
    for (let j=0;j<(front ? 10 : 9);j++) for (let i=0;i<cols;i++) {
        const u=bed[0]+(i+.5)*wide, v=(front ? 1 : 7)+j*2;
        const ink=['key','key','mid','key','dim','mid','key','dim','mid'][(i*4+j*7)%9];
        k.within(([x,y,z])=>[u+x,v+y,slope(u+x)+z],()=>key(k,0,0,.82,ink,.65));
    }
}

const look=(body,key,mid,dim,pane,trim=230)=>({body,key,mid,dim,pane,trim,frame:41,post:235,bed:41});
const copy=(tag,shape,colors)=>({cells:{[tag]:[0,0,0]},shape,at:[12,12,0],look:colors});
const pair=(front,back,colors)=>[copy(front,'front',colors),copy(back,'back',colors)];
const arms=look(167,234,22,39,17);

export default {
    name:'Keyboard console',
    placed:118,
    copies:[
        ...pair('02F76','02F77',look(68,221,22,39,230)),
        ...pair('04F149','04F150',look(168,234,235,238,223)),
        ...pair('07F127','07F128',look(168,234,221,31,17)),
        ...pair('10F177','10F178',look(67,234,235,238,233)),
        ...pair('15F90','15F91',look(168,234,221,39,223)),
        ...pair('22F112','22F113',arms), copy('26F85','back',arms),
        ...pair('23F125','23F126',look(167,16,221,39,16,16)),
        ...pair('27F85','27F86',look(168,221,24,31,98,17)),
        ...pair('30F214','30F215',look(77,234,22,39,223)),
    ],
    surface:pick({body:'paint',pane:'glass',trim:'steel',post:'steel',frame:'steel',bed:'matte'},'plastic'),
    build:(k,part)=>k.within(([x,y,z])=>[x-12,y-12,z],()=>half(k,part)),
};
