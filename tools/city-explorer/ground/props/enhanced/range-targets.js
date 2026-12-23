// Pop-up targets from the police shooting range: a painted gunman under an arch,
// and a bullseye board on a pole. Both sprites are taller than a storey, so they
// are drawn at true size and scaled down. The backs are plain board.
import {above, circle, flat, on, over} from '../machines.js';
import {mirror} from './gym-parts.js';

// A flat board cut to a convex outline of (x, height), standing across y.
function board(k,line,y,t,ink) {
    k.prism(line,'y',y-t/2,y+t/2,ink);
}
const base=(k,r)=>k.lathe([[r,0],[r,.6],[r*.9,1.05],[r*.5,1.25],[0,1.25]],'base',{sides:9});

function gunman(k) {
    base(k,6.7);
    const r=5, top=15.3;
    k.tube([[-r,0,.9],...Array.from({length:9},(_,i)=>{
        const a=Math.PI*(1-i/8);
        return [r*Math.cos(a),0,top+r*Math.sin(a)/k.tall*1.35];
    }),[r,0,.9]],.62,'arch',3);
    // Feet apart, one shoulder forward, holding a pistol across the chest.
    board(k,[[-3.3,1.1],[-1.4,1.1],[-.1,8.6],[-3,8.6]],0,.8,'dark');
    board(k,[[1.4,1.1],[3.3,1.1],[2.8,8.6],[-.1,8.6]],0,.8,'dark');
    mirror(s=>board(k,[[s*1.3,1],[s*3.9,1],[s*3.7,1.8],[s*1.5,2]],.1,1.1,'boot'));
    board(k,[[-3,8.4],[2.8,8.4],[3.5,14.2],[2.4,15.2],[-2.6,15.2],[-3.7,14.2]],0,.9,'coat');
    board(k,[[-1.2,15],[1.2,15],[1.6,16.3],[1.5,17.6],[.7,18.4],[-.7,18.4],[-1.5,17.6],[-1.6,16.3]],0,.9,'face');
    board(k,[[-1.7,17.3],[1.7,17.3],[1.4,18.3],[.6,18.9],[-.6,18.9],[-1.4,18.3]],0,1.15,'hat');
    k.tube([[-3.3,.3,14.4],[-4,.8,11.6],[-1,1,11.3]],[.95,.8,.6],'coat',3);
    k.tube([[3.2,.3,14.4],[3.6,.8,12.2],[.6,1,11.6]],[.95,.8,.6],'coat',3);
    k.tube([[-.8,1.1,11.4],[.7,1.1,11.6]],.6,'face',3);
    board(k,[[.3,11.5],[3,12],[3,12.7],[.3,12.6]],1.5,.5,'gun');
    // The aiming mark sits on the head.
    on(k,[0,.46,16.6],over,above,()=>{
        flat(k,circle(1.15,9),'white',.12);
        flat(k,circle(.62,8),'red',.2);
    });
}

function bullseye(k) {
    base(k,5);
    k.lathe([[.75,1],[.75,9.4]],'pole',{sides:3});
    const line=[[-5.4,8.7],[5.4,8.7],[5.4,17],[4.6,18.5],[3,19.4],[-3,19.4],[-4.6,18.5],[-5.4,17]];
    board(k,line,-.1,1.1,'edge');
    k.face(line.map(([x,z])=>[x,.47,z]),[0,0,14],'yellow');
    on(k,[0,.47,13.6],over,above,()=>{
        for (const [r,ink,lift] of [[4.4,'white',.08],[3.1,'red',.16],[1.1,'yellow',.24]]) flat(k,circle(r,14).map(([x,y])=>[x,y*1.35]),ink,lift);
    });
}

const shrink=(k,s,draw)=>k.within(p=>p.map(v=>v*s),()=>draw(k));
const look={base:178,arch:95,coat:199,dark:202,boot:18,face:95,hat:202,gun:241,white:230,red:216,yellow:245,pole:98,edge:102};
const surface=key=>({base:'wood',arch:'wood',gun:'plastic',pole:'chrome'})[key] ?? 'paint';

export const gunmanTarget={
    name:'Gunman target',
    placed:5,
    copies:[{cells:{'02F106':[0,0,0]},at:[15,15.6]},{cells:{'02F107':[0,0,0]},at:[15.6,15],yaw:270}],
    look,surface,
    build:k=>shrink(k,.88,gunman),
};
export const bullseyeTarget={
    name:'Bullseye target',
    placed:3,
    copies:[{cells:{'02F108':[0,0,0]},at:[14.6,16.8]}],
    look,surface,
    build:k=>shrink(k,.92,bullseye),
};
