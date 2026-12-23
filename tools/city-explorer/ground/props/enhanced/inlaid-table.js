// Conference tables of any size, pieced together from edges and corners. The top
// overhangs a boxed base and has a band of dark veneer near its inner side.
import {bar, cap, corner, section, snug, straight, sweep} from './counter-runs.js';

const top=10, under=8.9;

function table(k,shape='run') {
    const stations=shape==='run' ? straight(24) : corner(24,{round:1.5,steps:2});
    bar(k,stations,[[0,under,1],[-.9,under],[-.9,under+.35],[0,under+.45],[0,top-.35],[-.35,top],[0,top,1]],
        j=>j<3 ? 'under' : 'edge','edge');
    // The base is flush with the inner side, as the sprites with a hollow middle show.
    const legs=shape==='run' ? straight(14,10) : corner(14,{gap:10});
    const sides=section(legs,[[0,0],[0,under],[0,under,1],[0,0,1]]), last=sides.length-1;
    sweep(k,sides,'base',{closed:false});
    cap(k,sides[0],[-1,0],'base');
    cap(k,sides[last],shape==='run' ? [1,0] : [0,1],'base');
    // The veneer lies flat in the top. Distances are from the inner side.
    const lay=(points,ink)=>cap(k,points.map(([x,y])=>[x-12,12-y,top+.02]),[0,0,1],ink), e=23.6;
    if (shape==='run') for (const [y,Y,ink] of [[0,2,'top'],[2,12,'inlay'],[12,e,'top']]) lay([[0,y],[24,y],[24,Y],[0,Y]],ink);
    else {
        lay([[0,0],[2,0],[2,2],[0,2]],'top');
        for (const turn of [([x,y])=>[x,y],([x,y])=>[y,x]]) {
            lay([[0,2],[2,2],[12,12],[0,12]].map(turn),'inlay');
            lay([[0,12],[12,12],[23.2,23.2],[22.4,e],[0,e]].map(turn),'top');
        }
    }
}

const pieces=(set,tags)=>tags.map(([n,yaw,shape])=>({cells:{[set+n]:[0,0,0]},yaw,...(shape && {shape})}));
export default {
    name:'Inlaid table',
    placed:132,
    copies:[
        ...pieces('02F',[[41,0],[38,90],[37,180],[42,270],[40,0,'corner'],[36,90,'corner'],[39,180,'corner'],[43,270,'corner']]),
        ...pieces('04F',[[27,0],[24,90],[23,180],[28,270],[26,0,'corner'],[22,90,'corner'],[25,180,'corner'],[29,270,'corner']]),
    ],
    look:{top:115,edge:176,under:66,base:117,inlay:182},
    surface:()=>'wood',
    build:snug(table),
};
