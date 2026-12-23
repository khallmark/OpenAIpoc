// Hinged room screens. Two designs, one with two broad leaves and one with
// three narrow ones, stand at several angles. The sprites show one side of each,
// so the back repeats the front. They run from the floor to the storey above,
// because some are stacked.
import {rim} from '../machines.js';

const H=19.98;
const shapes={
    // Fold points, then where the panel starts and ends as a share of the leaf.
    two:{path:[[-10.86,2.9],[0,-2.9],[10.86,2.9]],panel:[.31,.75]},
    three:{path:[[-11.49,1.95],[-3.83,-1.95],[3.83,1.95],[11.49,-1.95]],panel:[.32,.68]},
};

function leaf(k,[x,y],[X,Y],[from,to],ink) {
    const length=Math.hypot(X-x,Y-y), c=(X-x)/length, s=(Y-y)/length, a=.42, b=length-a;
    const rect=(u,U,z,Z,v)=>[[u,v,z],[U,v,z],[U,v,Z],[u,v,Z]];
    const hole=(inset,v)=>rect(from*length+inset,to*length-inset,4.4+inset*.6,17.6-inset*.6,v);
    k.within(([u,v,z])=>[x+c*u-s*v,y+s*u+c*v,z],()=>{
        rim(k,[hole(.3,-.12),hole(0,-.42),rect(a,b,0,H,-.42),rect(a,b,0,H,.42),hole(0,.42),hole(.3,.12)],band=>band<3 ? 'frame' : 'front');
        k.face(hole(.3,-.12),[length/2,0,10],ink);
        k.face(hole(.3,.12),[length/2,0,10],ink==='panel' ? 'shown' : ink);
    });
}

function screen(k,shape) {
    const {path,panel}=shapes[shape];
    for (let i=1;i<path.length;i++) leaf(k,path[i-1],path[i],panel,path.length===4 && i===2 ? 'middle' : 'panel');
    // A round hinge post fills each fold.
    for (const [x,y] of path.slice(1,-1)) {
        const ring=z=>Array.from({length:6},(_,i)=>[x+.5*Math.cos(i*Math.PI/3),y+.5*Math.sin(i*Math.PI/3),z]);
        k.loft([ring(0),ring(H)],'hinge');
    }
}

const look=(frame,panel,hinge=frame,middle=panel,front=frame,shown=panel)=>({frame,panel,hinge,middle,front,shown});
const black=look(208,48,133), ebony=look(208,50,70), oak=look(119,37,56), walnut=look(58,43,56);
// Two stand edge-on and show a black side, with the wood left on the other.
const turned=(look,panel)=>({...look,front:243,hinge:243,middle:panel,shown:panel});
const copy=(tag,shape,x,y,yaw,look)=>({cells:{[tag]:[0,0,0]},shape,at:[x,y,0],yaw,look});

export default {
    name:'Folding screen',
    placed:370,
    copies:[
        copy('03F238','three',11.8,10.75,0,look(30,171,24)),
        copy('15F241','three',11.8,10.75,0,look(29,170,24)),
        copy('15F242','three',11,13,-49,look(24,103,31,100)),
        copy('06F153','three',10.3,11.7,-28,oak),
        copy('15F243','three',12.2,9.8,-28,walnut),
        copy('06F154','three',3.95,12.05,-97,turned(oak,80)),
        copy('15F244','three',6.8,12.05,-97,turned(walnut,14)),
        copy('15F240','two',12.6,7.2,-28,look(29,106,37)),
        copy('06F148','two',5.3,11.5,-50,look(208,131,133)),
        copy('06F155','two',11.6,8.6,0,black),
        copy('06F147','two',11.6,6.9,0,black),
        copy('15F245','two',12.7,6.7,0,ebony),
        copy('15F237','two',12.7,4.7,0,ebony),
    ],
    surface:(key,ink)=>['panel','middle','shown'].includes(key) ? 'paper' : [119,58,56].includes(ink) ? 'wood' : 'paint',
    build:screen,
};
