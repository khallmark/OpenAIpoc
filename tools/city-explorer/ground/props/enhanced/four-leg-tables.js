// Small tables on four legs. They share one frame and differ in top and trim.
import {block, board, corners, molding, rect} from './table-parts.js';

function legs(k, w, d, z, [thick,foot], ink) {
    corners(w,d,([x,y])=>{
        const at=(r,h)=>rect([x-r,y-r],[x+r,y+r]).map(p=>[...p,h]);
        k.loft([at(foot,0),at(thick,z)],ink);
    });
}
const rails=(k,w,d,[z,Z],t,ink)=>{
    for (const s of [-1,1]) {
        block(k,[-w,s*d-t,z],[w,s*d+t,Z],ink);
        block(k,[s*w-t,-d,z],[s*w+t,d,Z],ink);
    }
};

function sideTable(k) {
    board(k,[-7.8,-7.8],[7.8,7.8],[7.4,8.6],'top',{corner:.6,ease:.35,edge:'edge'});
    legs(k,6,6,7.4,[1.05,.85],'frame');
    rails(k,6,6,[6.2,7.4],.5,'frame');
    rails(k,6,6,[3,3.9],.45,'frame');
}

function plankTable(k) {
    // Five boards with a groove between them.
    const n=5, w=16.6/n;
    for (let i=0;i<n;i++) molding(k,rect([-8.3,-8.3+i*w],[8.3,-8.3+(i+1)*w]),[[0,8],[0,8.95],[.18,9.1]],'board',{top:i%2 ? 'board' : 'pale',bottom:'board'});
    legs(k,6.9,6.9,8,[1.1,1],'frame');
    rails(k,6.9,6.9,[7,8],.5,'rail');
}

function wornTable(k) {
    board(k,[-7.8,-7.8],[7.8,7.8],[8,9],'edge',{corner:.9,ease:.4});
    molding(k,rect([-6.6,-6.6],[6.6,6.6],1.4),[[0,9],[.25,9.06]],'top',{top:'top'});
    legs(k,6.4,6.4,8,[1.05,.9],'frame');
    rails(k,6.4,6.4,[7,8],.4,'frame');
}

function darkTable(k) {
    board(k,[-8.4,-5.6],[8.4,5.6],[7.5,8.5],'top',{corner:.4,ease:.3});
    legs(k,6.8,4.1,7.5,[1.3,1.2],'frame');
}

function glassTable(k) {
    molding(k,rect([-8.5,-8.5],[8.5,8.5],.5),[[.4,5.6],[0,5.9],[0,6.5],[.3,6.75],[2.3,6.8],[2.6,6.55]],'top',{top:'glass',bottom:'top'});
    legs(k,6.6,6.6,5.7,[1,.85],'frame');
}

function roundTable(k) {
    k.lathe([[0,7.7],[7.8,7.7],[8.3,7.9],[8.4,8.5],[8.1,8.8],[7.6,8.9],[0,8.9]],'top',{sides:24});
    for (let i=0;i<4;i++) k.at([0,0],i*90+20,()=>k.tube([[5.4,0,7.8],[6.8,0,.12]],[.85,.7],'frame',4));
}

// The two-tile table has a shelf under its top.
function shelfTable(k) {
    board(k,[-8.5,-15],[8.5,15],[7.3,8.5],'top',{corner:.4,ease:.3,edge:'edge'});
    board(k,[-6.8,-13.2],[6.8,13.2],[3.2,3.8],'shelf',{edge:'edge'});
    legs(k,7.5,14,7.4,[1,1],'frame');
}

const one=(tag,at,look,yaw=0)=>({cells:{[tag]:[0,0,0]},at,look,yaw});
const wood=key=>key==='top' ? 'paint' : 'wood', painted=()=>'paint';
const white={top:232,edge:234,frame:233}, plain={pale:169,board:114,rail:31,frame:233}, cream={top:120,edge:94,frame:118};
export default [
    {name:'Painted side table',placed:30,surface:painted,build:sideTable,copies:[
        one('14F59',[14,14],white), one('15F97',[13.5,14.5],white), one('15F126',[15.3,12.7],{...white,top:230}),
        one('50F118',[14,14.6],{top:20,edge:172,frame:233})]},
    {name:'Plank-topped table',placed:8,surface:key=>key==='frame' || key==='rail' ? 'paint' : 'wood',build:plankTable,copies:[
        one('14F109',[14.5,14.5],plain), one('15F96',[14,15],{...plain,board:161})]},
    {name:'Worn square table',placed:26,surface:wood,build:wornTable,copies:[one('28F197',[14.5,14.5],cream), one('28F198',[14,14],cream)]},
    {name:'Dark side table',placed:4,surface:key=>key==='top' ? 'wood' : 'paint',build:darkTable,copies:[one('50F237',[12.2,14.2],{top:135,frame:121})]},
    {name:'Glass-topped card table',placed:115,surface:key=>({top:'paint',glass:'glass'})[key] ?? 'wood',build:glassTable,copies:[
        one('03F200',[12,12],{top:163,glass:9,frame:117}), one('33F203',[12.6,11.6,0],{top:163,glass:100,frame:119})]},
    {name:'Blue round table',placed:69,surface:key=>key==='top' ? 'plastic' : 'wood',build:roundTable,copies:[one('04F57',[13.9,13.5],{top:102,frame:117})]},
    {name:'Shelf table',placed:6,surface:key=>key==='frame' ? 'wood' : 'paint',build:shelfTable,copies:[
        {cells:{'02F217':[0,0,0],'02F216':[0,1,0]},at:[11.5,22.2],look:{top:221,edge:24,shelf:227,frame:181}}]},
];
