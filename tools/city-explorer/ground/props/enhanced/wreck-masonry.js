// What is left of brick and concrete buildings, in the Slums and around crashed
// UFOs. The sprites show the camera side; the backs carry on plainly.
import {lump, traced, brick} from './wreck-chunks.js';

// A broken wall along x. `top` lists [x, height] from left to right.
function wall(k,top,[y,Y],ink,edge) {
    for (let i=1;i<top.length;i++) {
        const [[a,h],[b,H]]=[top[i-1],top[i]], mid=[(a+b)/2,(y+Y)/2,0];
        for (const s of [y,Y]) k.face([[a,s,0],[b,s,0],[b,s,H],[a,s,h]],[mid[0],(y+Y)/2,1],ink);
        k.face([[a,y,h],[b,y,H],[b,Y,H],[a,Y,h]],[mid[0],mid[1],-9],edge);
    }
    for (const [[a,h],s] of [[top[0],1],[top.at(-1),-1]]) k.face([[a,y,0],[a,Y,0],[a,Y,h],[a,y,h]],[a+s,(y+Y)/2,h/2],edge);
}
const turned=(k,draw)=>k.within(([x,y,z])=>[y,x,z],draw);
const bricks=(k,list)=>list.forEach(([x,y,w,d,h,yaw,ink,tip])=>brick(k,[x,y],[w,d,h],yaw,ink,tip));
const stones=(k,list,seed)=>list.forEach((box,i)=>traced(k,box,['rubble','wall'],{seed:seed+i,shape:.66,sides:6,loose:3,slabs:2}));
// A slab fallen outward from the middle: its reach, height at the inner end and width.
const fallen=(k,yaw,near,far,h,w,ink)=>k.at([0,0],yaw,()=>{
    const top=[[near,-w*.7,h],[near,w*.7,h*.94],[far,w,1.1],[far*.94,-w,1.3]], low=top.map(([x,y,z])=>[x,y,Math.max(0,z-1.7)]);
    k.loft([low,top],ink,{caps:false});
    k.face(top,[0,0,-9],ink);
    k.face(low,[near,0,h*2],ink);
});

// A plastered slab still standing in its own rubble.
function slab(k) {
    wall(k,[[-11.6,17.4],[-8,17.9],[-5.5,17.2],[-1,17.7],[2,16.9],[4.6,16.4]],[-7.4,-4.6],'plaster','core');
    // One hole knocked in its face.
    k.at([-1.6,-4.55,8.4],0,()=>k.face([[-1.1,0,-.7],[.5,0,-.9],[1.2,0,.2],[.3,0,.9],[-.9,0,.7]],[0,-1,0],'core'));
    stones(k,[[5,37,18,49],[31,37,44,50],[15,42,25,54],[23,44,34,56],[32,45,42,56]],3);
    bricks(k,[[-3.8,3.6,3.4,2.4,4,20,'pale',.07],[2.2,6.6,3,2.2,3,-25,'pale',-.1],[8.6,8,3.6,2.6,2,15,'core',.1]]);
}
// One wall, broken in steps down to the right.
function stump(k) {
    wall(k,[[-11.8,10.4],[-9,10],[-6.5,8.2],[-2,7],[2,5],[6,4.2],[10.5,2]],[-3.4,-.2],'wall','core');
    stones(k,[[9,40,20,53],[33,37,43,51],[17,43,27,55],[24,42,36,55]],11);
    bricks(k,[[-5.6,5.2,2.8,2.2,3.4,15,'pale',.08],[1.8,7,2.8,2.2,2.8,-20,'pale',-.1]]);
}
// Slabs fallen outward around a post that still stands.
function fan(k) {
    k.loft([0,9.4].map(h=>[[-1.6,-1.6],[1.6,-1.6],[1.6,1.6],[-1.6,1.6]].map(([x,y])=>[x,y,h])),'plaster');
    for (const [yaw,far,h,ink] of [[180,11,8.2,'wall'],[225,11.6,8.8,'core'],[270,11,8.2,'wall'],[318,11.4,7.2,'core'],[132,11.4,7.2,'core'],[0,10,5.4,'wall'],[90,10,5.4,'wall']]) fallen(k,yaw,1.5,far,h,3.4,ink);
    stones(k,[[3,39,14,52],[34,37,46,51],[12,45,23,57],[27,46,38,58]],21);
    bricks(k,[[9.4,3,2.8,2.4,2.4,25,'pale',.1],[3.4,9.4,2.8,2.4,2.2,-15,'pale',.1]]);
}
// Two walls meet at the back of the tile, highest where they join.
function corner(k) {
    const top=[[-11.8,10.6],[-9.2,10.2],[-7.5,9.2],[-3.5,7.6],[1,6],[5,4],[11.6,1.4]];
    wall(k,top,[-11.8,-9.2],'wall','core');
    turned(k,()=>wall(k,top.slice(1),[-11.8,-9.2],'wall','core'));
    k.box([-11.6,-11.6,9],[-9.2,-9.2,12.4],'plaster',.01);
    // Rubble spills from the corner to the front.
    lump(k,[-5.6,-5.6],6,6.4,['wall','core'],{seed:31,taper:.5,sides:8});
    lump(k,[.6,.6],5.4,4.4,['rubble','wall'],{seed:32,taper:.6,sides:8});
    stones(k,[[17,44,31,60],[0,41,11,49],[37,41,48,49]],33);
    bricks(k,[[-7.4,8.4,3,2.6,4,10,'pale',.06],[8.4,-6.4,3,2.6,3.8,-10,'pale',-.06],[6.8,1.4,2.8,2.4,3.4,30,'pale',.1]]);
}
// A wall end that rises to the right.
function chunk(k) {
    wall(k,[[-11.8,4.6],[-8.6,6.2],[-5,6.8],[-1.4,9.4],[1.6,9.9],[4.5,8.8],[8.6,8.6]],[-6,-2.2],'wall','core');
    fallen(k,115,1,9.4,6,3.4,'wall');
    stones(k,[[9,37,20,51],[32,38,43,53],[16,42,28,54],[25,43,36,55]],41);
    bricks(k,[[-5.6,6,2.8,2.2,2.6,20,'pale',.1],[3.4,3.6,2.8,2.4,2.6,-25,'pale',.1]]);
}
// A low pile of broken paving.
function pile(k) {
    lump(k,[-2,-1.6],7.6,6.4,['rubble','wall'],{seed:51,taper:.62,sides:9});
    bricks(k,[[-2.6,-2.6,5.6,4.4,7,12,'rubble',.03],[-2.4,-2.8,3.6,3,8.6,-24,'pale',.04],[-4.4,4.4,3.6,2.8,4,32,'pale',.06],[1.4,1.8,3.4,2.6,5,-15,'pale',.05]]);
    stones(k,[[11,40,24,53],[25,42,36,53],[5,43,13,49],[31,38,38,48]],53);
}
// The broad heap that covers most of the ground, with two blunt peaks.
function heap(k) {
    lump(k,[-1.6,-1.6],9.6,6.2,['wall','core'],{seed:61,taper:.74,sides:9});
    lump(k,[-6,-1.8],5.4,9.4,['wall','core'],{seed:68,taper:.62,sides:7});
    lump(k,[-1.8,-6],5.4,9.6,['wall','core'],{seed:66,taper:.62,sides:7});
    fallen(k,100,3,11,4.6,3.2,'wall');
    fallen(k,-8,3,11,4.6,3.2,'core');
    stones(k,[[3,37,15,52],[36,37,48,52],[18,43,31,59]],64);
    bricks(k,[[-6.4,8.8,3.2,2.6,3.8,15,'pale',.07],[8.8,-5.4,3.2,2.6,3.8,-15,'pale',-.07],[2.2,8.6,3,2.4,3.4,30,'pale',.08],[8.4,3.4,3,2.4,3,-30,'pale',.08],[3.4,3,3.2,2.6,4.6,50,'rubble',.06]]);
}
const builds={slab,stump,fan,corner,chunk,pile,heap};

// Brown brick in the Slums. The crash sites paint the same pieces grayer.
const slums={plaster:120,core:118,wall:48,rubble:36,pale:26}, crash={plaster:18,core:117,wall:48,rubble:37,pale:236};
const copy=(tag,shape,look)=>({cells:{[tag]:[0,0,0]},shape,look});

export const masonry={
    name:'Ruined masonry',
    placed:423,
    copies:[
        copy('28F7','slab',slums),copy('28F8','stump',slums),copy('28F9','fan',slums),copy('28F10','corner',slums),
        copy('28F11','chunk',slums),copy('28F12','pile',slums),copy('28F14','heap',slums),
        copy('51F115','fan',crash),copy('51F116','corner',crash),copy('51F118','pile',crash),copy('52F116','corner',crash),
        copy('52F117','chunk',crash),copy('55F113','slab',crash),copy('55F116','pile',crash),
    ],
    surface:()=>'stone',
    build:(k,shape)=>builds[shape](k),
};

// Four square shafts in a cluster, ringed all the way up. The top of the two
// highest pieces spreads into brackets that carry the ceiling.
function pier(k,shape) {
    k.loft([0,19.99].map(z=>[[-2.8,-2.8],[2.8,-2.8],[2.8,2.8],[-2.8,2.8]].map(([x,y])=>[x,y,z])),'core');
    const levels=[[1.3,0]];
    for (let z=0;z<20;z+=4) levels.push([1.3,z+1],[1.6,z+1.5],[1.6,z+2.6],[1.3,z+3.1]);
    levels.push([1.3,19.99]);
    for (const x of [-1,1]) for (const y of [-1,1])
        k.loft(levels.map(([r,z])=>[[-r,-r],[r,-r],[r,r],[-r,r]].map(([a,b])=>[2.5*x+a,2.5*y+b,z])),band=>band%4===2 ? 'ring' : 'shaft');
    if (shape!=='bracket') return;
    const bracket=()=>k.prism([[-2.8,14.2],[-2.8,19.99],[-19.6,19.99],[-19.6,18.4],[-11,17]],'y',-1.8,1.8,'core');
    bracket();
    turned(k,bracket);
}
const pillar=(tag,shape,at,yaw)=>({cells:{[tag]:[0,0,0]},shape,at:[at,at,0],yaw});

export const ruinedPier={
    name:'Ruined pier',
    placed:22,
    copies:[pillar('28F15','shaft',19.7,0),pillar('28F16','shaft',4.3,180),pillar('28F17','bracket',19.7,0),pillar('28F18','bracket',4.3,180)],
    look:{core:45,shaft:239,ring:238},
    surface:()=>'stone',
    hangs:true,
    build:pier,
};
