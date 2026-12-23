// A filter coffee maker, seen from the side as a C: a rear tower, a cap and a
// filter housing hanging over the jug. One version stands straight, the other
// leans back. The jug side is +y. Feet reach below the floor line for belts.
import {oblong, soft} from '../machines.js';

const W=4.5;
// Small and hidden parts go without the beveled edges of k.box.
const block=(k,[x,y,z],[X,Y,Z],ink)=>k.prism([[x,y],[X,y],[X,Y],[x,Y]],'z',z,Z,ink);

function maker(k,style) {
    const slanted=style==='slanted', H=slanted ? 12.6 : 9.9, lean=slanted ? .5 : 0;
    block(k,[-5.2,-7.8,-2],[5.2,7.8,.1],'dark');
    k.box([-5.4,-8.1,0],[5.4,8.1,.8],'trim',.25);
    block(k,[-4.9,-7.6,.7],[4.9,7.6,1.05],'dark');
    k.within(([x,y,z])=>[x,y-lean*(z-1)+(slanted ? 2.6 : 0),z],()=>{
        const low=4.4, top=H-.9;
        // The tower, then the housing with a dark sight glass in each side.
        soft(k,[-W+.7,-6.8,1],[W-.7,-.6,top],.7,'shell',{n:1});
        soft(k,[-W,-.9,low],[W,5.8,top],1,'shell',{n:1});
        for (const s of [-1,1]) {
            const plate=(y,z,Y,Z,x,ink)=>block(k,[s>0 ? W-.2 : -W-x,y,z],[s>0 ? W+x : -W+.2,Y,Z],ink);
            plate(.1,low+.5,4.8,top-.4,.14,'trim');
            plate(.7,low+1.1,4.2,top-1,.22,'glass');
        }
        // A plain front panel between two bright edges, and the spout.
        block(k,[-W+1.3,5.6,low+.6],[W-1.3,6.05,top-.4],'front');
        k.lathe([[0,low-.6],[.7,low-.6],[1.5,low+.1]],'dark',{at:[0,3.2],sides:4});
        // The cap: a dark lid, lower at the rims.
        const ring=(i,z)=>oblong(W+.15-i,6.5-i,1.1,1).map(([a,b])=>[a,b-.5,z]);
        k.loft([ring(0,top),ring(0,top+.35),ring(.7,top+.8),ring(2.2,H)],'dark');
    });
    // The jug on its hot plate, with a pilot light beside it.
    const y=slanted ? 5 : 3.6;
    k.lathe([[2.3,1.05],[2.3,1.25],[0,1.25]],'trim',{at:[0,y],sides:5});
    k.lathe([[1.5,1.25],[2.4,2],[2.4,2.8],[1.35,3.9],[1.5,4.2],[1.1,4.1],[0,3.7]],'jug',{at:[0,y],sides:5});
    k.tube([[1.5,y+.8,3.8],[2.5,y+1.6,3.6],[2.7,y+1.7,2.6],[2,y+1.2,1.9]],.24,'dark',3);
    block(k,[3.5,6.4,1.05],[4.3,7,1.35],'lamp');
}

const straight={shape:'straight'}, slanted={shape:'slanted'};

export default {
    name:'Coffee maker',
    placed:161,
    copies:[
        {cells:{'21F191':[0,0,0]},at:[13,13],yaw:55,...straight},
        {cells:{'21F192':[0,0,0]},at:[13,13],yaw:145,...straight},
        {cells:{'21F193':[0,0,0]},at:[14.5,13.5],yaw:270,...straight},
        {cells:{'21F194':[0,0,0]},at:[14.5,11.5],yaw:165,...straight},
        {cells:{'21F195':[0,0,0]},at:[15.7,12],yaw:270,...slanted},
        {cells:{'21F196':[0,0,0]},at:[13,13],yaw:0,...slanted},
        {cells:{'21F197':[0,0,0]},at:[14.7,14.2],yaw:322,...slanted},
        {cells:{'21F198':[0,0,0]},at:[12.5,13.5],yaw:250,...slanted},
        {cells:{'30F158':[0,0,0]},at:[14.7,14.2],yaw:322,...slanted},
        {cells:{'30F159':[0,0,0]},at:[12.5,13.5],yaw:250,...slanted},
        {cells:{'30F160':[0,0,0]},at:[13,13],yaw:55,...straight},
    ],
    look:{shell:230,front:232,trim:233,dark:242,glass:135,jug:230,lamp:150},
    surface:key=>({shell:'plastic',front:'plastic',trim:'steel',dark:'plastic',glass:'glass',jug:'glaze',lamp:'glass'})[key],
    build:maker,
};
