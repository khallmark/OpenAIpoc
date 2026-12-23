// A film camera with a red lens hood on a tripod, and the bare tripod. The camera
// points along +y. Its sprites disagree about the arm on top: two carry it forward
// over the lens and one lets it stand at the back.
import {rim, turned, up} from '../machines.js';
import {rod, plain} from './film-parts.js';

function tripod(k,top,reach) {
    for (let i=0;i<3;i++) k.at([0,0],i*120+30,()=>{
        rod(k,[[.7,0,top-.4],[reach*.55,0,top*.48]],[.5,.42],'metal');
        rod(k,[[reach*.5,0,top*.53],[reach,0,0]],[.3,.3],'metal');
        rod(k,[[reach*.53,0,top*.5],[reach*.59,0,top*.44]],.62,'dark',4,true);
        rod(k,[[0,0,top*.45],[reach*.55,0,top*.48]],.2,'metal',3);
    });
    rod(k,[[0,0,top*.36],[0,0,top-.7],[0,0,top-.4],[0,0,top]],[.5,.5,1.6,1.6],'metal',6,true);
}

function camera(k,arm) {
    tripod(k,8.6,7.6);
    plain(k,[-1.4,-1.6,8.6],[1.4,1.6,9.6],'metal');
    // The pan handle reaches back past the operator's eyepiece.
    rod(k,[[1,-1,9.1],[1.6,-6,8.7],[1.8,-9.2,8.3]],.3,'dark');
    rod(k,[[1.8,-9,8.32],[1.9,-10.8,8.1]],.45,'metal',4,true);
    k.box([-1.9,-5.2,9.6],[1.9,3.6,14],'body',.35);
    plain(k,[-2.3,-3.8,10.4],[-1.8,2,13.2],'dark');
    plain(k,[1.8,-4.4,10.2],[2.35,-.4,13.4],'dark');
    k.within(([x,y,z])=>[2.35+z*k.tall,-2.4+x,11.8+up(y)],()=>k.lathe([[1.3,0],[1.2,.2],[0,.3]],'metal',{sides:3}));
    // The film magazine: two reels in one flat case.
    for (const [y,r] of [[-3.1,2.7],[1,2.4]]) k.within(([x,b,z])=>[z*k.tall,y+x,14.3+up(b)],()=>{
        k.loft([-.8,.8].map(z=>Array.from({length:12},(_,i)=>[r*Math.cos(i*Math.PI/6),r*Math.sin(i*Math.PI/6),z])),'body');
        for (const s of [-1,1]) k.face(Array.from({length:6},(_,i)=>[.8*Math.cos(i*Math.PI/3),.8*Math.sin(i*Math.PI/3),s*.88]),[0,0,0],'metal');
    });
    rod(k,[[-1.2,-5,12.6],[-1.6,-6.6,12.9],[-1.6,-7.6,12.9]],[.5,.5,.8],'dark',4,true);
    // The lens and its square hood.
    turned(k,[0,0,11.8],[[1.5,3.4],[1.25,4.5],[1.5,6.4],[1,6]],'dark',3);
    turned(k,[0,0,11.8],[[1,6.35],[0,6.7]],'glass',3);
    const ring=([y,w,h])=>[[-w,-h],[w,-h],[w,h],[-w,h]].map(([a,b])=>[a,y,11.8+up(b)]);
    rim(k,[[5.4,2,2],[9.4,3.1,2.9],[9.4,2.7,2.5],[6.3,1.8,1.7]].map(ring),b=>b<2 ? 'hood' : 'inside');
    k.face(ring([5.4,2,2]),[0,6,11.8],'hood');
    k.face(ring([6.3,1.8,1.7]),[0,5,11.8],'inside');
    plain(k,[-1.6,-1.2,14.9],[1.6,-.4,16],'dark');
    rod(k,arm==='back' ? [[0,-.8,16],[0,-3.4,16.4],[.4,-5.4,17.2],[.6,-7,17.6]] : [[0,-.8,16],[0,1.6,17],[0,5,17.5],[0,9.2,17.5]],[.55,.5,.45,.55],'dark',4,true);
}

export default {
    name:'Film camera',
    placed:64,
    copies:[
        {cells:{'50F226':[0,0,0]},shape:'back'},
        {cells:{'50F227':[0,0,0]},shape:'front',yaw:90},
        {cells:{'50F228':[0,0,0]},shape:'front',yaw:-135},
        {cells:{'50F233':[0,0,0]},shape:'tripod'},
    ],
    look:{metal:233,dark:134,body:135,hood:216,inside:164,glass:204},
    surface:key=>({metal:'chrome',dark:'plastic',body:'leather',glass:'glass'})[key] ?? 'paint',
    build:(k,shape)=>{
        if (shape!=='tripod') return camera(k,shape);
        tripod(k,8.6,8.4);
        k.box([-1.3,-1.3,8.6],[1.3,1.3,10.6],'metal',.25);
        k.box([-1.5,-1.5,10.6],[1.5,1.5,11.3],'dark',.2);
    },
};
