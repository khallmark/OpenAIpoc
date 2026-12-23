// Small curios from the prop store. The sprites are 10 to 35 pixels wide, so what
// each one stands for is a best reading, and the comment on each says what it is.
import {circle, up} from '../machines.js';
import {limb} from './parts.js';
import {rod, bead} from './film-parts.js';

// `limb` measures heights in true lengths, and everything here is in map units.
const grow=(k,knots,...rest)=>limb(k,knots.map(([x,y,z,r])=>[x,y,z*k.tall,r]),...rest);

const mirror=draw=>[-1,1].forEach(draw);
const ball=(k,at,r,ink,sides=8)=>bead(k,at,[r].flat().length>1 ? r : [r,r,r],ink,sides);
const arm=(k,knots,ink,sides=6)=>rod(k,knots.map(p=>p.slice(0,3)),knots.map(p=>p[3]),ink,sides,true);

const curios={
    // A blue tin soldier in a peaked cap, with a gray belt.
    soldier(k) {
        mirror(s=>{
            k.box([s*1.7-1.3,-1.4,0],[s*1.7+1.3,2.6,1.1],'navy',.3);
            rod(k,[[s*1.6,0,.9],[s*1.4,0,4.6]],[1.35,1.2],'blue',5,true);
            arm(k,[[s*2.7,0,8.8,.95],[s*3.5,.2,7,.85],[s*3.2,1.4,5.2,.8]],'blue');
            ball(k,[s*3.1,1.8,4.8],.8,'gray');
        });
        k.lathe([[0,4.2],[2.5,4.3],[2.6,5.4],[2.2,5.6],[0,5.6]],'gray',{sides:4});
        k.lathe([[2.2,5.6],[2.6,7],[2.9,8.6],[2.2,9.3],[0,9.5]],'blue',{sides:4,squash:[1,.8]});
        k.box([-1.3,1.9,6.6],[1.3,2.5,8.4],'sky',.2);
        ball(k,[0,.1,10.6],1.8,'sky');
        k.lathe([[2.1,11],[2,11.8],[1.5,12.2],[0,12.3]],'blue',{sides:4});
        k.box([-1.5,1.2,10.9],[1.5,3,11.1],'gray');
        rod(k,[[0,0,12.2],[0,0,13]],.25,'gray',3);
    },
    // A model hovercraft: a blue hull on a gray skirt.
    hovercraft(k) {
        const deck=(l,w,z,shift=0)=>circle(1,18).map(([a,b])=>[shift+l*Math.sign(a)*Math.abs(a)**.7,w*Math.sign(b)*Math.abs(b)**.7,z]);
        k.loft([deck(7.4,2.9,0),deck(7.9,3.4,.5),deck(7.8,3.3,1.2),deck(7.2,2.8,1.7)],'gray');
        k.loft([deck(7,2.6,1.7),deck(6.9,2.5,2.2),deck(6.2,2,2.6)],'blue');
        k.loft([deck(4.4,1.9,2.6,-1.2),deck(4,1.7,3.4,-1.3),deck(3.1,1.2,3.9,-1.5)],b=>b ? 'sky' : 'glass');
        k.box([4,-1.7,2.5],[4.5,1.7,4],'gray');
        rod(k,[[4.6,0,3.2],[5,0,3.2]],1.1,'navy',6,true);
    },
    // A model satellite: a body in gold foil between two blue solar panels.
    satellite(k) {
        k.within(([x,y,z])=>[x,y,1.9+z],()=>{
            k.lathe([[0,-1.3],[2.2,-1.3],[2.5,-.9],[2.5,1],[2.2,1.4],[0,1.4]],'gold',{sides:4});
            mirror(s=>{
                rod(k,[[0,s*2,.2],[0,s*4,.2]],.35,'gold',3,true);
                k.box([-4,Math.min(s*4,s*11),0],[4,Math.max(s*4,s*11),.35],'gold');
                for (let i=0;i<2;i++) for (let j=0;j<3;j++) {
                    const a=s*(4.3+j*2.2), b=s*(6.2+j*2.2);
                    k.box([-3.7+i*3.8,Math.min(a,b),.3],[-.1+i*3.8,Math.max(a,b),.5],'cell');
                }
            });
            k.lathe([[.3,1.4],[.3,1.8],[1.1,2],[2,2.7],[1.8,2.75],[0,2.1]],'white',{sides:4});
            rod(k,[[0,0,2.1],[0,0,3.3]],.14,'gray',3);
        });
        for (const x of [-1.6,1.6]) rod(k,[[x,0,0],[x,0,.8]],.35,'gray',3,true);
    },
    // A white airliner on a wooden stand.
    airliner(k) {
        k.box([-1,-2,0],[7,2,.6],'wood',.25);
        rod(k,[[3.4,0,.5],[1,0,3]],[.5,.35],'wood',4,true);
        k.within(([x,y,z])=>[x,y,3.6+z-x*.05],()=>{
            const ring=(x,r,h=0)=>circle(r,10).map(([a,b])=>[x,a,h+up(b)]);
            k.loft([ring(-10.6,.15,-.1),ring(-10,.7),ring(-8.6,1.15),ring(4.5,1.15),ring(8,.7,.25),ring(10,.2,.45)],'white');
            mirror(s=>{
                k.loft([[-3.4,.8,1.6,-.15],[.8,4.5,3.4,.05],[4,5.4,9.6,.35]].slice(0,1).concat([[1.6,3.4,9.8,.4]]).map(([a,b,y,z])=>[[a,s*y,z],[b,s*y,z],[b,s*y,z+.2],[a,s*y,z+.2]]),'white');
                k.loft([[6.8,9.2,.4,.3],[8.8,10,3.8,.5]].map(([a,b,y,z])=>[[a,s*y,z],[b,s*y,z],[b,s*y,z+.16],[a,s*y,z+.16]]),'white');
                rod(k,[[-2.2,s*4,-.35],[.2,s*4,-.35]],.55,'pale',5,true);
            });
            k.loft([[6.4,9.4,.4],[8.9,10.4,3.1]].map(([a,b,z])=>[[a,-.15,z],[b,-.15,z],[b,.15,z],[a,.15,z]]),'white');
            k.box([-9.7,-.6,.28],[-8.9,.6,.52],'glass');
        });
    },
    // A yellow star with a face, on two feet.
    star(k) {
        const outline=Array.from({length:10},(_,i)=>{ const a=Math.PI/2+i*Math.PI/5, r=i%2 ? 1.5 : 3; return [r*Math.cos(a),3.1+up(r*Math.sin(a))]; });
        for (let i=0;i<10;i++) {
            const a=outline[i], b=outline[(i+1)%10];
            for (const s of [-1,1]) k.face([[a[0],0,a[1]],[b[0],0,b[1]],[0,s*1.1,3.1]],[0,0,3.1],'yellow');
        }
        mirror(s=>{
            rod(k,[[s*1.1,0,2],[s*1.2,0,.6]],.45,'yellow',4,true);
            k.box([s*1.2-.6,-.6,0],[s*1.2+.6,1.1,.55],'amber',.15);
            ball(k,[s*.55,.85,3.45],.28,'black',6);
        });
    },
    // A plain brown wooden box with a lid.
    box(k) {
        k.box([-4.8,-4.6,0],[4.8,4.6,6.4],'wood',.3);
        k.box([-5,-4.8,6.4],[5,4.8,7.9],'wood',.4);
        k.box([-.8,4.7,5.6],[.8,5,6.9],'amber');
    },
    // A big blue slipper with a pink pompom and a brown sole.
    slipper(k) {
        const sole=(z,e)=>[[-8,2.2],[-6.6,3.7],[-3,4.4],[1,3.8],[5,3.3],[7.6,2.6],[8.3,0],[7.6,-2.6],[5,-3.3],[1,-3.8],[-3,-4.4],[-6.6,-3.7],[-8,-2.2],[-8.4,0]].map(([x,y])=>[x*(1-e),y*(1-e),z]);
        k.loft([sole(0,.04),sole(.3,0),sole(.9,0),sole(1.1,.04)],'wood');
        const arch=(x,w,h)=>Array.from({length:11},(_,i)=>{ const a=Math.PI*i/10; return [x,w*Math.cos(a),1+h*Math.sin(a)]; });
        k.loft([arch(-8,1.6,.4),arch(-7.3,3,1.5),arch(-5,4.1,2.5),arch(-2,4.3,3.1),arch(.8,3.9,3.4)],'blue');
        rod(k,arch(.8,3.9,3.4),.45,'sky',4,true);
        for (const s of [-1,1]) k.loft([[.6,2.6],[3.5,1.7],[7,1.8]].map(([x,h])=>[[x,s*3.7*(1-x*.02),1],[x,s*3.1*(1-x*.02),1],[x,s*3*(1-x*.02),1+h],[x,s*3.5*(1-x*.02),1+h]]),'navy');
        k.loft([-2.6,0,2.6].map(y=>[[6.6,y,1],[7.7,y,1],[7.5,y,3],[6.8,y,3]]),'navy');
        ball(k,[-1.4,0,5.1],1.7,'pink');
    },
    // A seated blue bear with gray ears, one arm held out.
    bear(k) {
        grow(k,[[0,-.6,1.8,2.8],[0,-.4,4.4,3],[0,0,6.4,2.2]],8,'blue',12);
        ball(k,[0,.6,8.4],[2.8,2.6,2.7],'blue',10);
        ball(k,[0,2.7,7.9],[1.5,1.2,1.1],'sky');
        ball(k,[0,3.8,8.1],.45,'black',6);
        mirror(s=>{
            ball(k,[s*2.5,0,10],[1.4,.8,1.4],'gray');
            ball(k,[s*1.1,2.75,9],.35,'black',6);
            arm(k,[[s*1.8,.6,1.2,1.7],[s*2.6,3.4,.95,1.4],[s*2.9,5.6,1,1.2]],'gray');
            ball(k,[s*2.9,6.2,1.4],[1.3,.8,1.5],'sky');
        });
        arm(k,[[-2.4,.2,5.8,1.2],[-4,2,4.6,1],[-4.4,5,4.4,.9]],'sky');
        ball(k,[-4.4,5.8,4.5],1.2,'sky');
        arm(k,[[2.4,0,5.8,1.2],[3.9,.8,4,1],[3.6,2.6,2.8,.9]],'blue');
    },
    // A sandy wig on a smooth stand.
    wig(k) {
        k.lathe([[0,0],[2.7,0],[2.7,.4],[2.1,.8],[1.9,2.4],[2.1,4],[2.5,5],[2.9,6.2],[2.8,7.6],[1.8,8.9],[0,9.2]],'skin',{sides:4});
        for (let i=0;i<10;i++) {
            const a=i*Math.PI/5+.2, c=Math.cos(a), s=Math.sin(a), long=s>.6 ? 6.9 : 4.4+(i%3)*.5;
            arm(k,[[c*.6,s*.6,9.4,1],[c*2.4,s*2.4,8.5,1.25],[c*3.3,s*3.3,6.9,1],[c*3.4,s*3.4,long,.5]],'hair',5);
        }
        ball(k,[0,0,9.1],[1.7,1.7,1.2],'hair');
    },
    // A model insect: a green body, blue eyes and thin brown legs.
    insect(k) {
        grow(k,[[0,3.2,1.7,.75],[0,1.6,1.8,.95],[0,-.6,1.7,.75],[0,-4.2,1.1,.35]],10,'green',9);
        mirror(s=>{
            ball(k,[s*.55,3.9,2],.45,'sky',6);
            for (const [y,Y] of [[2.4,4.6],[1.2,1],[.2,-3]]) rod(k,[[s*.5,y,1.7],[s*2.4,(y+Y)/2,2.8],[s*4.2,Y,0]],[.16,.14,.1],'bark',3);
            rod(k,[[s*.3,4,2.2],[s*1.2,6,2.9]],.08,'bark',3);
            k.sheet([[s*.2,1.4,2.4],[s*1.8,-1,2.6],[s*1.5,-4.4,2.1],[s*.3,-3.6,2]],'leaf');
        });
    },
    // A jester puppet with a red coat, a yellow face and a stick in one hand.
    puppet(k) {
        k.lathe([[0,1.2],[1.9,1.3],[1.6,2.4],[1.1,3.4],[0,3.6]],'red',{sides:4});
        ball(k,[0,.2,4.2],1.05,'yellow');
        mirror(s=>{
            rod(k,[[s*.7,0,1.4],[s*.9,.4,.2]],.4,'navy',4,true);
            k.box([s*.9-.45,-.2,0],[s*.9+.45,1.5,.45],'navy',.1);
            arm(k,[[s*.3,-.1,4.8,.75],[s*1.3,-.2,5.4,.5],[s*2.2,-.1,5,.25]],'navy',5);
            ball(k,[s*2.3,-.1,4.9],.3,'amber',6);
            ball(k,[s*.38,1.15,4.35],.16,'black',6);
        });
        arm(k,[[1.1,0,3.1,.45],[2.1,.6,2.9,.4],[2.7,1,3.6,.35]],'navy',5);
        arm(k,[[-1.1,0,3.1,.45],[-1.9,.8,2.3,.4],[-1.7,1.6,1.7,.35]],'navy',5);
        rod(k,[[2.6,1,2.6],[2.9,1.1,5.6]],.18,'amber',3);
        ball(k,[2.9,1.1,5.7],.4,'amber',6);
        ball(k,[0,1.4,2.6],.25,'yellow',6);
    },
};

const poses={
    '50F239':['soldier',-45,[19.2,19.2]], '50F240':['hovercraft',10,[12,16.6]], '50F241':['satellite',0,[12,12]], '50F242':['airliner',8,[12,12.4]],
    '50F243':['star',-45,[12,12]], '50F244':['box',-23,[17,17]], '50F245':['slipper',12,[13.5,12]], '50F246':['bear',-10,[12,11]],
    '50F247':['wig',-45,[12,12]], '50F248':['insect',20,[12,12]], '50F249':['puppet',-20,[12,12]],
};

export default {
    name:'Film curio',
    placed:56,
    copies:Object.entries(poses).map(([tag,[shape,yaw,at]])=>({cells:{[tag]:[0,0,0]},shape,yaw,at})),
    look:{blue:199,navy:106,sky:100,gray:240,gold:159,cell:99,white:230,pale:222,glass:205,wood:174,yellow:158,amber:249,black:244,
        pink:187,skin:169,hair:170,green:155,leaf:154,bark:168,red:216},
    surface:key=>({gold:'gold',cell:'glass',glass:'glass',wood:'wood',pink:'fabric',hair:'fabric',skin:'plastic',leaf:'plastic'})[key] ?? 'paint',
    build:(k,shape)=>curios[shape](k),
};
