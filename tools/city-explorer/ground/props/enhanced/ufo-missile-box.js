// A missile box sunk in a UFO's roof: a hatch of hull hide lifts a rack of
// red-tipped missiles clear of a steel tray. Two by two tiles, opening to +x.
import {tall} from '../../shapes.js';
import {hide, hides, skin, slice} from './ufo-parts.js';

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

const yaws={open0:0,open90:90,open180:180,open270:270};
const whole=name=>k=>k.at([24,24,0],yaws[name],()=>box(k));
const draw=(k,{of,cell})=>cell ? slice(k,'missile box '+of,whole(of),cell) : box(k);
const tiles=tags=>Object.fromEntries(tags.map((tag,i)=>[tag,[i&1,i>>1,0]]));
const full=(tags,yaw)=>({cells:tiles(tags),at:[24,24,0],yaw,shape:{of:'whole'}});
const parts=(of,list)=>list.map(([tag,x,y])=>({cells:{[tag]:[0,0,0]},at:[0,0,0],shape:{of,cell:[x,y,0]}}));

export default {
    name:'Roof missile box',
    placed:250,
    // UFO 3 and UFO 7 share some sprites of the boxes that open to +x and -x.
    copies:[full(['53F203','53F202','53F221','53F201'],90),full(['53F196','53F194','53F195','53F193'],270),full(['57F183','57F181','57F182','57F180'],270),
        ...parts('open0',[['53F207',0,0],['53F205',1,0],['53F206',0,1],['53F204',1,1],['57F191',1,1]]),
        ...parts('open180',[['53F200',0,0],['53F198',1,0],['53F199',0,1],['53F197',1,1],['57F185',1,0],['57F186',0,1]])],
    look:{...hides,wall:52,floor:236,rim:234,rack:243,tip:216},
    surface:key=>key in hides ? 'leather' : key==='tip' ? 'plastic' : key==='rack' ? 'paint' : 'steel',
    build:draw,
};
