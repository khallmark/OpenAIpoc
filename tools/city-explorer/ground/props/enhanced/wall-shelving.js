// A tall wall unit on short legs, with open shelves wrapping round both ends.
// One facing shows blue books, the other plum drawers, so each keeps its own
// contents. The books come from the bookcase.
import {book} from './bookcase.js';
import {board, cover, east, halved, south, stud} from './cabinet-parts.js';
import {circle} from './parts.js';

const L=18, tip=21.2, D=9.3, levels=[1.4,6.5,10.5,13.2,15.2], top=17.2, posts=[-L,-6,6,L];

// Books stand in a row from x, each [width, height, color].
function stand(k,x,level,list) {
    list.forEach(([w,h,ink],i)=>{
        const from=x;
        x+=w+.03;
        k.within(([u,v,z])=>[from+u,D-v,levels[level]+.45+z],()=>book(k,w,h,1+(i*7%5)*.12,ink,'blabel',false));
    });
}
function vase(k,x,level,r,h,ink) {
    const z=levels[level]+.45;
    k.loft([[.6,0],[1,.45],[.4,1]].map(([s,t])=>circle(5,a=>[x+r*s*Math.cos(a),D-3.5+r*s*Math.sin(a),z+h*t])),ink);
}
function drawer(k,x,X,level) {
    const z=levels[level]+.5, Z=levels[level+1]-.05;
    board(k,[x,D-.8,z],[X,D-.2,Z],'bdrawer','kb');
    stud(k,(x+X)/2,D-.25,(z+Z)/2,.6,'knob');
}

const contents={
    blue(k,on) {
        on(-L,-6,()=>stand(k,-16.6,1,[[2.4,3.3,'bteal'],[1.1,3.2,'bnavy'],[1.1,3.2,'bsteel'],[1.1,3.2,'bnavy'],[1.2,3.2,'bsteel'],[1.2,3.1,'bnavy'],[1.3,3.2,'bblue']]));
        on(6,L,()=>{
            stand(k,8.4,2,[[1,2,'bnavy'],[1.2,2,'bsteel'],[1,2.1,'bblue'],[1.2,1.9,'bteal'],[1.2,2,'bblue'],[1.2,2,'bsteel']]);
            stand(k,12,0,[[1.4,3.8,'bteal'],[1.1,3.6,'bsteel'],[1.3,3.8,'bteal'],[1,3.7,'bsteel']]);
            vase(k,9,1,1.7,2.7,'stone');
            vase(k,14.2,1,1.4,3.1,'stone');
        });
    },
    plum(k,on) {
        on(-L,-6,()=>{
            drawer(k,-17.5,-12.1,0);
            drawer(k,-11.9,-6.5,0);
            stand(k,-17.3,1,[[1.4,3.3,'bteal'],[1.3,3.2,'bmoss'],[1.1,3.3,'bred'],[1.4,3,'bplum'],[1.3,3.2,'bteal'],[1.2,3.1,'bmoss'],[1.5,3.2,'bpink']]);
        });
        on(6,L,()=>{
            drawer(k,6.5,11.9,1);
            drawer(k,12.1,17.5,1);
            drawer(k,12.1,17.5,0);
            vase(k,8.2,2,.9,2.1,'bgold');
            stand(k,9.8,2,[[1,2,'bpink'],[1,1.9,'bred'],[1.2,2,'bteal']]);
            vase(k,15,2,1.2,1.9,'stone');
        });
    },
};

function unit(k,shape) {
    halved(k,shape,on=>{
        cover(k,[-tip,0,top],[tip,D+.4,17.9],'top',.15);
        board(k,[-L,.1,levels[0]],[L,.5,top],'back','lrbt');
        for (const x of posts) on(x-.35,x+.35,()=>board(k,[x-.35,.5,levels[0]],[x+.35,D-.2,top],'wood','kbt'));
        for (const s of [-1,1]) for (const y of [1,D-1]) on(s*L-.5,s*L+.5,()=>board(k,[s*L-.5,y-.5,0],[s*L+.5,y+.5,levels[0]],'wood','bt'));
        for (const z of levels) {
            board(k,[-L,.5,z],[L,D,z+.45],'shelf','lrk');
            // Rounded shelves carry on past the ends.
            for (const s of [-1,1]) on(Math.min(s*L,s*tip),Math.max(s*L,s*tip),()=>
                k.loft([z,z+.45].map(h=>[[L,.2],[tip,.2],[tip,D-2.2],[tip-1.8,D-.2],[L,D-.2]].map(([x,y])=>[s*x,y,h])),'shelf',{open:true}));
        }
        // Pigeonholes divide the upper shelves.
        for (const [x,i] of [[-12,3],[0,3],[12,3],[-12,4],[2,4]]) on(x-.2,x+.2,()=>board(k,[x-.2,.5,levels[i]+.45],[x+.2,D-.5,levels[i+1] ?? top],'wood','kbt'));
        contents[shape.fill](k,on);
    });
}

// The unit's middle stands off the seam between its two tiles.
const c=26.5, blue=(part)=>({fill:'blue',part,cut:c-24}), plum=(part)=>({fill:'plum',part,cut:24-c});
export default {
    name:'Wall shelving',
    placed:116,
    copies:[
        ...['05F125','14F31','15F184'].map(tag=>({cells:{[tag]:[0,0,0]},shape:blue('l'),...east(c-24)})),
        ...['05F124','14F30'].map(tag=>({cells:{[tag]:[0,0,0]},shape:blue('r'),...east(c)})),
        ...['05F126','14F32'].map(tag=>({cells:{[tag]:[0,0,0]},shape:plum('l'),...south(c)})),
        ...['05F127','14F33'].map(tag=>({cells:{[tag]:[0,0,0]},shape:plum('r'),...south(c-24)})),
    ],
    look:{top:172,wood:173,shelf:173,back:178,knob:172,stone:221,bdrawer:197,blabel:19,bpage:92,
        bteal:104,bnavy:204,bsteel:227,bblue:106,bmoss:59,bred:163,bplum:60,bpink:190,bgold:169},
    surface:key=>typeof key!=='string' || key==='bgold' ? 'gold' : key==='stone' ? 'glaze' : /label|page/.test(key) ? 'paper' :
        key==='bdrawer' ? 'paint' : key[0]==='b' && key!=='back' ? 'leather' : 'wood',
    build:unit,
};
