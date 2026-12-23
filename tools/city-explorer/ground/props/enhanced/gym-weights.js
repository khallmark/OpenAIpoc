// Barbells, dumbbells and loose plates on the gym floor. Each sprite shows one
// arrangement from one side, so the far faces repeat the near ones.
import {turned} from '../machines.js';
import {mirror, plate} from './gym-parts.js';

const up=(k,r)=>r/k.tall;

// A bar along y with a plate at each end.
function barbell(k,[x,y],length,r,t,ink,bar) {
    const z=up(k,r), h=length/2;
    k.tube([[x,y-h,z],[x,y+h,z]],Math.max(.42,r*.09),bar,3);
    mirror(s=>{
        plate(k,[x,y+s*(h-t/2-.4),z],r,t,ink,bar,s);
        k.tube([[x,y+s*(h-t-1.3),z],[x,y+s*(h-t-.4),z]],r*.22,bar,4);
    });
}

// Two heavy wheels with five openings, on a short thick axle.
function spoked(k) {
    const r=8, z=up(k,r);
    k.tube([[0,-6,z],[0,6,z]],1.5,'axle',5);
    mirror(s=>{
        const y=s*7;
        turned(k,[0,y,z],[[0,-1.7],[2,-1.7],[2,-1.2],[5.9,-1.2],[6.2,-1.7],[7.6,-1.7],[r,-1.3],[r,1.3],[7.6,1.7],[6.2,1.7],[5.9,1.2],[2,1.2],[2,1.7],[0,1.7]],
            b=>b===3 || b===10 ? 'web' : 'iron',8);
        for (let i=0;i<5;i++) mirror(t=>k.within(([u,v,w])=>{
            const a=i*Math.PI*.4+Math.PI/10;
            return [u*Math.cos(a)-v*Math.sin(a),y+t*(1.2+w),z+up(k,u*Math.sin(a)+v*Math.cos(a))];
        },()=>{
            const line=[[-1.35,-.1],[-1.1,.45],[1.1,.45],[1.35,-.1]];
            for (let j=1;j<4;j++) k.face([[1.8,...line[j-1]],[6.1,...line[j-1]],[6.1,...line[j]],[1.8,...line[j]]],[4,0,-1],'iron');
        }));
    });
}

// A plate lying flat, with a shallow dish and a hole.
const flat=(k,[x,y,z],r,t,ink,hub)=>k.lathe([[0,z],[r*.92,z],[r,z+up(k,.35)],[r,z+t-up(k,.35)],[r*.9,z+t],[r*.7,z+t],[r*.62,z+t-up(k,.3)],[r*.26,z+t-up(k,.3)],[r*.2,z+t],[0,z+t]],
    b=>b>7 ? hub : ink,{at:[x,y],sides:7});

const arrangements={
    spoked,
    rack(k) {
        barbell(k,[-3.4,.3],19.2,6.2,2.6,'blue','bar');
        barbell(k,[4.8,1.2],11.4,3.5,2.2,'brown','blue');
        // Only the edge of this plate shows behind the bar.
        plate(k,[-7.9,-2.4,up(k,3.3)],3.3,1.8,'brown','bar');
    },
    stack(k) {
        flat(k,[0,0,0],7,2.3,'blue','bar');
        flat(k,[-.4,-.2,2.3],4.8,1.9,'brown','bar');
    },
    leaning(k) {
        flat(k,[1.6,-3.2,0],5.7,2.4,'blue','hole');
        k.within(([x,y,z])=>{
            // Tip the small plate back against the large one.
            const a=14*Math.PI/180, h=z*k.tall;
            return [x-2,y*Math.cos(a)-h*Math.sin(a)+4.9,(h*Math.cos(a)+y*Math.sin(a))/k.tall+.2];
        },()=>plate(k,[0,0,up(k,4)],4,1.7,'brown','bar'));
    },
    pair(k) {
        const turn=(x,y,a,...bar)=>k.at([x,y],a,()=>barbell(k,[0,0],...bar));
        turn(.4,6.7,-100,18.2,4,1.7,'blue','bar');
        turn(-3.3,-3.2,45,17.6,4,1.7,'blue','bar');
    },
    three(k) {
        const turn=(x,y,a,...bar)=>k.at([x,y],a,()=>barbell(k,[0,0],...bar));
        turn(-.2,-2,-99,20.4,4.1,1.9,'blue','bar');
        turn(-3.2,3.6,38,7.6,3.1,1.5,'blue','bar');
        turn(6,4.8,-105,8.8,3.1,1.5,'blue','bar');
    },
};
const at=(tag,x,y,shape)=>({cells:{[tag]:[0,0,0]},at:[x,y],shape});

export default {
    name:'Gym weights',
    placed:68,
    copies:[at('02F70',8.6,13,'spoked'),at('04F45',10.6,12,'spoked'),at('10F166',8.6,12.5,'spoked'),
        at('03F173',11.6,13.8,'rack'),at('04F42',13.6,12,'rack'),at('05F88',12.4,13.6,'rack'),
        at('03F174',7.4,14.4,'stack'),at('04F43',9.4,13.4,'stack'),at('05F89',9.4,16,'stack'),
        at('03F175',8.6,12.6,'leaning'),at('04F44',10.1,11.2,'leaning'),at('05F90',9.4,14,'leaning'),
        at('15F249',11.9,11.8,'pair'),at('15F247',11.6,14,'three')],
    look:{iron:25,web:240,axle:52,blue:199,brown:116,bar:234,hole:52},
    surface:key=>key==='bar' ? 'chrome' : key==='iron' || key==='web' || key==='axle' ? 'steel' : key==='hole' ? 'matte' : 'paint',
    build:(k,shape='spoked')=>arrangements[shape](k),
};
