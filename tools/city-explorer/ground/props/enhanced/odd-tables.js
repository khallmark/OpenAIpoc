// Tables with nothing in common but the family: a plank coffee table, a red-topped
// tub, a pile of stools, a corner console and the slums' camp bed.
import {block, board, corners, molding, rect} from './table-parts.js';

function plank(k) {
    const n=6, w=21/n;
    for (let i=0;i<n;i++) molding(k,rect([-22.6,-10.5+i*w],[22.6,-10.5+(i+1)*w]),[[0,4.8],[0,5.7],[.16,5.85]],'board',{top:i%2 ? 'board' : 'pale',bottom:'board'});
    corners(20.9,8.9,([x,y])=>block(k,[x-1.1,y-1.1,0],[x+1.1,y+1.1,4.8],'leg'));
    for (const s of [-1,1]) block(k,[-19.5,s*8.9-.5,3.5],[19.5,s*8.9+.5,4.8],'leg');
}

function tub(k) {
    // Four staved sides between a foot rail and a broad rim.
    molding(k,rect([-6.9,-6.9],[6.9,6.9]),[[0,0],[0,.9],[.6,1.2]],'rim');
    const n=5, w=12.6/n;
    for (const yaw of [0,90,180,270]) k.at([0,0],yaw,()=>{
        for (let i=0;i<n;i++) k.prism([[-6.3+i*w,5.7],[-6.3+(i+1)*w,5.7],[-6.3+(i+1)*w-.18,6.3],[-6.3+i*w+.18,6.3]],'z',1,6.4,i%2 ? 'stave' : 'side');
    });
    molding(k,rect([-7.1,-7.1],[7.1,7.1],.3),[[.6,6],[0,6.3],[0,7.2],[.3,7.45],[1.9,7.5],[2.1,6.9]],'rim',{top:'felt'});
}

// Three seats: a padded blue one on splayed legs, a square one and a small round one.
function stools(k) {
    k.lathe([[0,7.6],[8.4,7.6],[9,7.9],[9.1,8.8],[8.6,9.5],[7.4,9.8],[0,9.9]],'pad',{sides:24});
    for (let i=0;i<4;i++) k.at([0,0],i*90,()=>{
        k.tube([[5.4,0,7.7],[10,0,.12]],[.55,.5],'steel',3);
        k.tube([[0,0,2.9],[8.4,0,2.9]],.35,'steel',3);
    });
    corners(5,5,([x,y])=>k.tube([[x,y,9.7],[x*.95,y*.95,12.6]],.4,'steel',3));
    k.lathe([[.9,9.8],[.9,16.4]],'steel',{sides:4});
    molding(k,rect([-7.1,-7.1],[7.1,7.1],.8),[[.8,12.2],[0,12.7],[0,13.6],[.5,14],[2.4,13.7]],'seat',{top:'seat',bottom:'seat'});
    k.lathe([[0,16.2],[5.6,16.2],[6.4,16.5],[6.5,17.1],[6,17.5],[0,17.6]],'disc',{sides:20});
}

// A quarter ring that opens toward the room: marble on a bowed wooden apron.
function consoleTable(k) {
    const arc=(r,n=12)=>Array.from({length:n+1},(_,i)=>{ const a=Math.PI+(i/n)*Math.PI/2; return [9+r*Math.cos(a),9+r*Math.sin(a)]; });
    const strip=(r,R,z,Z,ink,ease=0)=>{
        const a=arc(r), b=arc(R);
        k.loft(a.map(([x,y],i)=>{
            const [u,v]=[(b[i][0]-x)/(R-r)*ease,(b[i][1]-y)/(R-r)*ease];
            return ease ? [[x+u,y+v,z],[x,y,z+.3],[x,y,Z-.3],[x+u,y+v,Z],[b[i][0]-u,b[i][1]-v,Z],[...b[i],Z-.3],[...b[i],z+.3],[b[i][0]-u,b[i][1]-v,z]]
                : [[x,y,z],[x,y,Z],[...b[i],Z],[...b[i],z]];
        }),ink);
    };
    strip(6.6,14.6,7.6,8.9,'marble',.3);
    strip(10.6,13.4,.3,7.6,'panel');
    for (const [x,y] of [arc(8.9)[0],arc(8.9)[12],arc(12.9)[0],arc(12.9)[12]]) k.lathe([[1.1,0],[1.1,.5],[.9,.8],[.9,7],[1.1,7.6],[0,7.6]],'post',{at:[Math.min(x,10.6),Math.min(y,10.6)],sides:4});
}

// A rumpled blanket over a wire frame, with a bump for the pillow at the far end.
function campBed(k) {
    const W=10.2, L=22.6, nx=10, ny=18, bump=(x,y)=>{
        const head=Math.exp(-(((y+16.5)/5)**2)), side=1-(x/W)**6;
        return 6.3+1.5*head*side+.42*side*Math.sin(x*.75+y*.38)*Math.cos(y*.27-x*.2);
    };
    const at=(i,j)=>{ const x=-W+2*W*i/nx, y=-L+2*L*j/ny; return [x,y,bump(x,y)]; };
    for (let i=0;i<nx;i++) for (let j=0;j<ny;j++) for (const t of [[at(i,j),at(i+1,j),at(i+1,j+1)],[at(i,j),at(i+1,j+1),at(i,j+1)]])
        k.face(t,[t[0][0],t[0][1],0],'cloth');
    const edge=[...Array.from({length:nx},(_,i)=>[at(i,0),0,-1]),...Array.from({length:ny},(_,j)=>[at(nx,j),1,0]),
        ...Array.from({length:nx},(_,i)=>[at(nx-i,ny),0,1]),...Array.from({length:ny},(_,j)=>[at(0,ny-j),-1,0])];
    const hem=edge.map(([[x,y],u,v],i)=>[x+u*.45,y+v*.45,4.7+.12*Math.sin(i*1.7)+.12*Math.sin(i*.61)]);
    edge.forEach(([p],i)=>{ const j=(i+1)%edge.length; k.sheet([p,edge[j][0],hem[j],hem[i]],'cloth'); });
    block(k,[-9.6,-22,4.9],[9.6,22,5.7],'under');
    for (const s of [-1,1]) {
        k.tube([[s*9.6,-22,4.3],[s*9.6,22,4.3]],.35,'wire',3);
        k.tube([[-9.6,s*22,4.3],[9.6,s*22,4.3]],.35,'wire',3);
        k.tube([[s*9.6,-22,2],[s*9.6,22,2]],.25,'wire',3);
    }
    corners(9.6,22,([x,y])=>k.tube([[x,y,5],[x,y,.02]],.45,'wire',3));
}

export default [
    {name:'Plank coffee table',placed:4,surface:()=>'wood',build:plank,copies:[
        {cells:{'14F124':[0,0,0],'14F125':[1,0,0]},at:[24,12,0],look:{pale:169,board:95,leg:174}}]},
    {name:'Red-topped tub',placed:37,surface:key=>key==='felt' ? 'fabric' : 'wood',build:tub,copies:[
        {cells:{'06F74':[0,0,0]},at:[13.5,13.5],look:{rim:172,side:173,stave:116,felt:163}}]},
    {name:'Stacked stools',placed:22,surface:key=>({steel:'steel',pad:'leather'})[key] ?? 'wood',build:stools,copies:[
        {cells:{'02F133':[0,0,0]},look:{pad:101,steel:239,seat:172,disc:175}}]},
    {name:'Corner console',placed:1,surface:key=>key==='marble' ? 'marble' : 'wood',build:consoleTable,copies:[
        {cells:{'15F99':[0,0,0]},look:{marble:222,panel:66,post:118}}]},
    {name:'Camp bed',placed:42,surface:key=>({cloth:'fabric',under:'matte'})[key] ?? 'steel',build:campBed,copies:[
        {cells:{'28F179':[0,0,0],'28F180':[0,1,0]},at:[11.5,23.2]},{cells:{'28F181':[0,0,0],'28F182':[1,0,0]},yaw:-90,at:[24.5,12.3,1]}],
        look:{cloth:161,under:77,wire:243}},
];
