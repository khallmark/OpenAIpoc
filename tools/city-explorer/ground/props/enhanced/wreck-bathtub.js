// An old bathtub on four feet, two tiles long and heaped with gray bedding or
// rubble, and the low brown mound that lies on the same streets. The sprite does
// not say what the mound is, so it is only a stepped cone with a round top.
import {circle} from './parts.js';

// Lengths run along x from the middle of the tub.
const oval=(f,h,rise=0)=>circle(28,a=>{
    const c=Math.cos(a), s=Math.sin(a), e=2/2.7;
    return [20*f*Math.sign(c)*Math.abs(c)**e,8.6*(f>.9 ? f : f*.98)*Math.sign(s)*Math.abs(s)**e,h+rise*Math.max(0,-c)**2];
});

function tub(k) {
    k.at([-3.4,.4],0,()=>{
        k.loft([oval(.66,1.7),oval(.8,2.5),oval(.9,4),oval(.95,6,.8),oval(.97,6.9,1.3)],'enamel',{caps:false});
        k.face(oval(.66,1.7),[0,0,9],'enamel');
        k.loft([oval(.97,6.9,1.3),oval(1.02,7.1,1.3),oval(1.02,7.5,1.3),oval(.98,7.7,1.3)],'rim',{caps:false});
        // The rolled edge turns in, then the inside drops away.
        const inner=[oval(.98,7.7,1.3),oval(.92,7.6,1.3),oval(.88,6.6,1.1),oval(.82,4.6,.4)];
        for (let i=1;i<inner.length;i++) inner[i].forEach((p,j)=>{
            const n=(j+1)%28;
            k.face([inner[i-1][j],inner[i-1][n],inner[i][n],p],i===1 ? [0,0,-20] : [p[0]*2,p[1]*2,p[2]-3],i===1 ? 'rim' : 'enamel');
        });
        k.face(inner.at(-1),[0,0,0],'cloth');
        for (const x of [-12.5,12.5]) for (const y of [-1,1])
            k.tube([[x,y*4.4,2.6],[x*1.08,y*6,1.9],[x*1.14,y*6.8,.8],[x*1.2,y*7.4,.35]],[1.2,1.1,.85,1],'foot',5);
    });
    // What fills it slopes down to the right.
    k.within(([x,y,z])=>[x,y,z+3.6],()=>{
        const pile=(x,y,r,h,ink,seed,squash=.8,yaw=0)=>k.loft([[1,0],[.92,.5],[.66,.85],[.3,1]].map(([f,up])=>circle(9,(t,i)=>{
            const w=r*f*(.9+.1*Math.sin(seed*5+i*2.4)), a=yaw*Math.PI/180, u=w*Math.cos(t), v=w*squash*Math.sin(t);
            return [x+u*Math.cos(a)-v*Math.sin(a),y+u*Math.sin(a)+v*Math.cos(a),h*up];
        })),ink);
        pile(-11,.2,6.6,5.6,'cloth',1);
        pile(-3.6,1.2,6.2,4.6,'fold',2,.85,30);
        pile(3,-.2,6,3.6,'cloth',3,.85);
        pile(8.4,.6,4.2,2.7,'scrap',4,.9);
    });
}

export const bathtub={
    name:'Ruined bathtub',
    placed:21,
    copies:[{cells:{'28F169':[0,0,0],'28F170':[1,0,0]}}],
    look:{enamel:120,rim:95,foot:172,cloth:45,fold:36,scrap:122},
    surface:key=>({enamel:'glaze',rim:'glaze',foot:'paint'})[key] ?? 'fabric',
    soft:true,
    build:tub,
};

export const mound={
    name:'Brown mound',
    placed:6,
    copies:[{cells:{'28F5':[0,0,0]}}],
    look:{rim:181,body:117,top:173},
    surface:()=>'matte',
    build:k=>k.lathe([[11.6,0],[11.4,.3],[10.2,.6],[6.4,1.25],[5.6,1.2],[5.2,1.9],[4.2,2.6],[2.4,3.1],[0,3.25]],band=>band<2 ? 'rim' : band>4 ? 'top' : 'body',{sides:12}),
};
