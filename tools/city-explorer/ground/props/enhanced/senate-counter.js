// The Senate's reception counter: a wood top on two-tone tiled sides. The sprites
// show the frame inside the open ends, which stands here round a shallow recess.
import {cap, corner, middle, section, snug, straight, sweep, bar} from './counter-runs.js';

const deep=20, base=0, top=9.7;

function end(k,[a,b,c,d],way) {
    // Corners run outer bottom, outer top, inner top, inner bottom.
    const mid=middle([a,b,c,d]), inset=p=>p.map((v,i)=>i===2 ? v+(v<mid[2] ? .8 : -.8) : v+Math.sign(mid[i]-v)*Math.min(1.3,Math.abs(mid[i]-v)));
    const rim=[a,b,c,d], lip=rim.map(inset), back=lip.map(p=>p.map((v,i)=>v-2*(way[i] ?? 0)));
    rim.forEach((p,i)=>{
        const n=(i+1)%4;
        cap(k,[p,rim[n],lip[n],lip[i]],way,'frame');
        const side=[lip[i],lip[n],back[n],back[i]];
        k.face(side,middle(side).map((v,j)=>2*v-mid[j]),'recess');
    });
    cap(k,back,way,'recess');
}

function counter(k,shape='run') {
    const bend=corner(deep);
    // Halves of a tile carry the checked pattern on through every joint.
    const stations=shape==='run' ? straight(deep,0,[-12,0,12]) :
        [bend[0],{p:[0,-12],o:[0,-1],q:[-8,8],i:[-1,1]},bend[1],{p:[12,0],o:[1,0],q:[-8,8],i:[-1,1]},bend[2]];
    const checked=(j,i)=>(i+j)%2 ? 'light' : 'dark', half=(base+top)/2;
    const outside=section(stations,[[-3,base],[-3,half],[-3,top]]), inside=section(stations,[[-1,top,1],[-1,half,1],[-1,base,1]]);
    sweep(k,outside,(j,i)=>checked(j+1,i),{closed:false});
    sweep(k,inside,checked,{closed:false});
    const last=outside.length-1;
    end(k,[outside[0][0],outside[0][2],inside[0][0],inside[0][2]],[-1,0]);
    end(k,[outside[last][0],outside[last][2],inside[last][0],inside[last][2]],shape==='run' ? [1,0] : [0,1]);
    const path=shape==='run' ? straight(deep) : bend;
    bar(k,path,[[-.35,top-.35,1],[-.35,top-.35],[-.35,top],[-.35,top,1]],'trim');
    bar(k,path,[[0,top,1],[0,top],[0,top+.65],[-.3,top+.9],[-.3,top+.9,1],[0,top+.65,1]],j=>j===3 ? 'top' : 'edge','edge');
}

export default {
    name:'Senate counter',
    placed:80,
    copies:[
        {cells:{'01F86':[0,0,0]},yaw:0}, {cells:{'01F88':[0,0,0]},yaw:90},
        {cells:{'01F90':[0,0,0]},yaw:180}, {cells:{'01F84':[0,0,0]},yaw:270},
        ...[['01F89',0],['01F87',90],['01F83',180],['01F85',270]].map(([tag,yaw])=>({cells:{[tag]:[0,0,0]},yaw,shape:'corner'})),
    ],
    look:{top:218,edge:177,trim:169,light:18,dark:22,frame:121,recess:41},
    surface:key=>({top:'wood',edge:'wood',trim:'gold',recess:'matte',frame:'paint'})[key] ?? 'glaze',
    build:snug(counter),
};
