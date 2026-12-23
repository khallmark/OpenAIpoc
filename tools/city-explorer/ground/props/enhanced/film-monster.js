// The Sensodrome's film monsters: a man in a green lizard suit, and a horned
// flying dragon hung over the model city. The sprites hide the lizard's tail
// and both backs.
import {limb} from './parts.js';

const cone=(k,[x,y,z],[X,Y,Z],r,ink,sides=6)=>k.tube([[x,y,z/k.tall],[X,Y,Z/k.tall]],[r,.03],ink,sides);
const orb=(k,[x,y,h],r,ink,sides=8)=>k.loft([-.8,-.35,.1,.5,.85].map(t=>Array.from({length:sides},(_,i)=>{
    const a=i*2*Math.PI/sides, q=r*Math.cos(t*Math.PI/2); return [x+q*Math.cos(a),y+q*Math.sin(a),(h+r*Math.sin(t*Math.PI/2))/k.tall];
})),ink);

function lizard(k) {
    // Paler over the belly. Points 9 to 12 of 14 face forward.
    limb(k,[[0,-.6,5,2.8],[0,-.1,7.8,4],[0,.3,10.8,4.2],[0,.1,14,3.9],[0,-.2,17.4,3.4],[0,-.2,20.4,2.85],[0,0,23.4,2.5]],14,(band,j)=>band>5 && band<16 && j>7 && j<13 ? 'belly' : 'skin',14);
    k.at([0,.1],12,()=>{
        limb(k,[[0,-.7,25,2.4],[0,1,25.9,2.45],[0,2.9,25.4,1.95],[0,4.6,24.8,1.65],[0,5.7,24.4,1.3]],8,'skin',10);
        limb(k,[[0,-.2,22.9,2],[0,2,22,1.6],[0,3.6,21.4,1.25],[0,4.6,21.3,.9]],5,'skin',8);
        k.within(([x,y,z])=>[x*1.25,y,z],()=>limb(k,[[0,.8,23.8,1.35],[0,2.8,22.9,1.15],[0,4.1,22.4,.75]],4,'mouth',6));
        for (const s of [-1,1]) {
            orb(k,[s*1.6,1.8,27.1],.68,'eye',7);
            orb(k,[s*1.8,2.3,27.15],.34,'pupil',6);
            limb(k,[[s*1,2.6,27.6,.35],[s*1.7,1.5,28,.6],[s*2,.1,27.5,.4]],3,'spine',5);
            cone(k,[s*1,5.2,23.8],[s*1.05,5.4,21.6],.4,'tooth',5);
            cone(k,[s*1.4,3.7,24.1],[s*1.45,3.8,22.6],.3,'tooth',5);
            cone(k,[s*.85,4.2,21.9],[s*.9,4.3,23.3],.26,'tooth',5);
        }
    });
    limb(k,[[-2.7,.1,18,1.8],[-4.4,1.3,18,1.5],[-7.2,3.7,18,1.1],[-9.6,5.6,18.1,.85],[-10.9,6.7,17.7,.95]],8,'skin',8);
    limb(k,[[2.7,0,18,1.8],[4.6,.2,17.4,1.5],[7.2,.8,16,1.15],[8.6,2.2,14.8,.85],[9.2,3.4,14,.95]],8,'skin',8);
    for (const [x,y,h,a] of [[-11.3,7,17.5,-1.05],[9.3,3.9,13.8,-.05]]) for (const turn of [-.55,0,.55]) {
        const u=Math.sin(a+turn), v=Math.cos(a+turn);
        cone(k,[x+u*.2,y+v*.2,h],[x+u*1.8,y+v*1.8,h-.8],.34,'tooth',5);
    }
    // Heavy legs, wide apart.
    const foot=(x,y,yaw)=>k.at([x,y],yaw,()=>k.within(([a,b,c])=>[a,b,Math.max(0,c)],()=>{
        limb(k,[[0,-1.6,1.3,1.4],[0,.8,1.1,1.65],[0,3,.8,1.4]],4,'skin',8);
        for (const s of [-1,0,1]) cone(k,[s*.9,3.5,.8],[s*1.3,5.2-Math.abs(s)*.4,.3],.45,'tooth',5);
    }));
    limb(k,[[-2,-.2,9.6,2.8],[-4.3,1,8.2,3],[-5.4,1.7,5.6,2.4],[-5.6,.5,2.8,1.75],[-5.6,.3,1.5,1.5]],8,'skin',10);
    foot(-5.6,.9,-8);
    limb(k,[[2,-.2,9.6,2.8],[4.4,.4,8.3,3],[5.7,.2,5.8,2.4],[6.4,-1.2,2.8,1.75],[6.4,-1.4,1.5,1.5]],8,'skin',10);
    foot(6.4,-.9,6);
    limb(k,[[0,-2,6.8,3],[.2,-4.7,4.4,2.3],[1.4,-7,2.8,1.7],[3.6,-8.4,1.7,1.2],[6.2,-8.4,1.1,.8],[8,-7.2,.7,.35]],10,'skin',8);
    // Plates down the back, the largest between the shoulders.
    for (const [y,h,size,x=0] of [[-2.5,25.3,1.7],[-2.6,23.8,2.2],[-2.9,21,2.8],[-3.4,17.8,3.3],[-3.7,14.4,3.3],[-3.8,10.8,2.7],[-5,7.6,2],[-7.2,5,1.4,1.1]]) {
        const z=v=>v/k.tall, top=[x,y-size*.9,z(Math.min(28.9,h+size*.85))];
        const base=[[x,y+.6,z(Math.min(28.6,h+size*.6))],[x+.65,y+.5,z(h)],[x,y+.4,z(h-size*.7)],[x-.65,y+.5,z(h)]];
        for (let i=0;i<4;i++) k.face([base[i],base[(i+1)%4],top],[x,y+.2,z(h)],'spine');
    }
}

function dragon(k) {
    // Hung facing down into the hall, so it starts well above the floor.
    limb(k,[[.6,-2.4,24.6,2.2],[.8,-2.8,20,3.3],[.9,-3,14.6,3.5],[.9,-3.1,10.4,2.3],[.9,-3.1,7.6,1]],14,'skin',12);
    limb(k,[[.6,-1.8,25.2,1.9],[.8,.2,25.3,2.8],[1.2,2.4,22.6,3.1],[1.9,4.2,19.2,2.8],[2.5,5.4,16.8,2.1]],13,'skin',14);
    limb(k,[[1.3,-.2,18.4,2.2],[2,2.6,15.6,2],[2.6,4.6,13.6,1.4]],7,'skin',10);
    limb(k,[[1.7,1.6,18.4,1.9],[2.3,3.9,15.9,1.9],[2.7,5.4,14.6,1.1]],6,'mouth',10);
    cone(k,[.5,2.4,24.9],[.1,3.2,32],1.6,'tooth',9);
    cone(k,[1.6,5,21.4],[1.6,6.4,24],.75,'tooth',6);
    for (const [x,y,h] of [[-1.9,1.9,24.6],[3.3,1.6,24.8]]) {
        orb(k,[x,y,h],1,'eye');
        orb(k,[x*1.05-.1,y+.75,h],.45,'pupil',6);
    }
    for (const [x,h] of [[2.6,27],[-.9,26.6]]) cone(k,[x,-.4,h-2],[x*1.3,-2.2,h+1.6],.7,'spine',5);
    // Wings: arm bones, then skin stretched back to the body.
    const p=(x,h,y=-2)=>[x,y,h/k.tall];
    limb(k,[[-1.2,-2,17.6,1.8],[-4.2,-1.7,13.4,1.3],[-8.6,-1.3,9.2,.9],[-14.2,-.6,5,.25]],10,'skin',8);
    limb(k,[[2.8,-2,18.4,1.8],[8,-1.8,16.4,1.3],[14.2,-1,13,1.05]],8,'skin',8);
    limb(k,[[14.2,-1,13,1.1],[13.2,-1.4,8.8,.8],[15.4,-.6,2.4,.25]],7,'skin',8);
    limb(k,[[8.6,-1.5,16.2,.6],[8.6,-1.5,10,.45],[8.6,-1.7,5,.25]],5,'bone',6);
    for (const f of [[p(-1,17.4),p(-4.2,13.2,-1.7),p(-.9,6)],[p(-4.2,13.2,-1.7),p(-8.6,9,-1.3),p(-3.6,6.6)],[p(-4.2,13.2,-1.7),p(-3.6,6.6),p(-.9,6)],[p(-8.6,9,-1.3),p(-14,4.9,-.6),p(-3.6,6.6)],
        [p(2.6,18.2),p(8.6,16,-1.5),p(2.6,7)],[p(8.6,16,-1.5),p(8.6,5,-1.7),p(2.6,7)],[p(8.6,16,-1.5),p(14,12.8,-1),p(13.2,8.8,-1.4)],[p(8.6,16,-1.5),p(13.2,8.8,-1.4),p(8.6,5,-1.7)],[p(8.6,5,-1.7),p(13.2,8.8,-1.4),p(15.2,2.6,-.6)]]) k.sheet(f,'web');
}

const surface=key=>key==='tooth' || key==='bone' ? 'plastic' : ['eye','pupil','mouth'].includes(key) ? 'glaze' : 'leather';
const look={skin:152,belly:152,spine:14,tooth:223,eye:213,pupil:208,mouth:190,web:154,bone:121};
export const filmLizard={
    name:'Film lizard',
    placed:9,
    copies:[{cells:{'50F194':[0,0,0]},yaw:-20,at:[11.9,11.6]}],
    look:{...look,skin:13},
    surface,
    soft:true,
    build:lizard,
};
export const filmDragon={
    name:'Film dragon',
    placed:3,
    copies:[{cells:{'50F208':[0,0,0]},yaw:-45,at:[12,12,0]}],
    look,
    surface,
    hangs:true,
    soft:true,
    build:dragon,
};
