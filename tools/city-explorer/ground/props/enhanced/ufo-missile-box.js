// A missile box sunk in a UFO's roof: a hatch of hull hide lifts a rack of
// red-tipped missiles clear of a steel tray. Two by two tiles, opening to +x.
import {tall} from '../../shapes.js';
import {hide, hides, skin} from './ufo-parts.js';

const S=19.5, slope=Math.atan2(10.2*tall,38), [c,s]=[Math.cos(slope),Math.sin(slope)];
// Along the hatch from its hinge, across it, and out from its face.
const tilted=([u,v,w])=>[-19.6+u*c-w*s,v,6.7+(u*s+w*c)/tall];

function box(k) {
    k.box([-S,-S,.1],[S,S,1],'floor');
    for (const m of [-1,1]) {
        k.box([Math.min(m*S,m*18.2),-S,1],[Math.max(m*S,m*18.2),S,6.3],'wall');
        k.box([-18.2,Math.min(m*S,m*18.2),1],[18.2,Math.max(m*S,m*18.2),6.3],'wall');
        k.box([-15,m*8-.5,1],[16,m*8+.5,1.5],'rim');
    }
    k.within(tilted,()=>{
        // The hatch is a piece of the hull, so it bulges a little both ways.
        const rows=[-1,-.67,-.33,0,.33,.67,1], cols=[0,7,14,21,28,35,41.3];
        const top=(u,t)=>[u,t*19.8,1.2+1.5*Math.sin(u/41.3*Math.PI)*(1-.6*t*t)+.5*(1-t*t)];
        skin(k,rows.map(t=>[...cols.map(u=>top(u,t)),[41.3,t*19.8,0],[0,t*19.8,0]]),(band,j)=>j>=0 && j<6 ? hide(j+7,band) : 'edge');
        k.box([12,-13.5,-6.4],[39,13.5,-.05],'rack',.4);
        for (let i=0;i<7;i++) for (let j=0;j<4;j++) {
            const y=(i-3)*3.7, w=-5.5+j*1.5;
            const foot=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([a,b])=>[39,y+a*.75,w+b*.62]);
            foot.forEach((p,n)=>k.face([p,foot[(n+1)%4],[40,y,w]],[38,y,w],'tip'));
        }
    });
    for (const m of [-1,1]) {
        const top=tilted([25,m*15.6,-.2]);
        k.tube([[-3,m*15.6,1],[(top[0]-3)/2,m*15.6,(top[2]+1)/2]],.95,'wall',4);
        k.tube([[(top[0]-3)/2,m*15.6,(top[2]+1)/2],top],.55,'rim',4);
    }
    k.tube([[-19,-19,6.9],[-19,19,6.9]],.75,'rim',4);
}

const tray=(tags,yaw,swaps={})=>({cells:Object.fromEntries(tags.map((tag,i)=>[tag,[i&1,i>>1,0]])),at:[24,24,0],yaw,swaps});

export default {
    name:'Roof missile box',
    placed:100,
    // UFO 7 has its own version of some sprites.
    copies:[
        tray(['53F207','53F205','53F206','53F204'],0,{'57F191':'53F204'}),
        tray(['53F203','53F202','53F221','53F201'],90),
        tray(['53F200','53F198','53F199','53F197'],180,{'57F185':'53F198','57F186':'53F199'}),
        tray(['53F196','53F194','53F195','53F193'],270,{'57F183':'53F196','57F181':'53F194','57F182':'53F195','57F180':'53F193'}),
    ],
    look:{...hides,wall:52,floor:236,rim:234,rack:243,tip:216},
    surface:key=>key in hides ? 'leather' : key==='tip' ? 'plastic' : key==='rack' ? 'paint' : 'steel',
    build:box,
};
