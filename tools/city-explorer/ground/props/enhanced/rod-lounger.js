// A lounge chair and a three-seat sofa with thin black rods for arms and legs. In
// the slums the chair's cushions have slipped, and a slit in the back lets out a
// spring.
import {each, leaned, pipe, slab} from './sofa-parts.js';

const lean=-.2, from=4, back=[[-6.3,3.6],[-5.1,3.6],[-5.1,11.4],[-6.3,11.4]];
function lounger(k,shape='chair') {
    const half=shape==='sofa' ? 22.6 : 7.8, torn=shape==='torn', inner=half-.7, n=shape==='sofa' ? 3 : 1, wide=2*inner/n;
    const rod=path=>pipe(k,path,.45,'rod',4);
    each(s=>{
        rod([[s*half,7.8,0],[s*half,7.8,6.9],[s*half,-7.4,6.9]]);
        rod([[s*half,-7.4,0],[s*half,-7.4,10.6]]);
        rod([[s*half,7.8,2.4],[s*half,-7.4,2.4]]);
    });
    for (const [y,z] of [[7.3,2.4],[-6.6,2.4]]) rod([[-half,y,z],[half,y,z]]);
    rod([[-half,-7.4,10.3],[half,-7.4,10.3]]);
    const seat=([x,y,z])=>torn ? [x+.4,y-.3-.1*x,z-.12*(y+6)-.02*x] : [x,y,z];
    k.within(seat,()=>{
        for (let i=0;i<n;i++) slab(k,[[-6,2.7],[6.8,2.7],[7.4,3.2],[7.4,4.3],[6.6,4.9],[-6,4.9]],[i*wide-inner+.05,(i+1)*wide-inner-.05],'seat',{ease:.6});
    });
    k.within(([x,y,z])=>torn ? [x+.09*(z-4),y+.05*(z-4),z-.045*x] : [x,y,z],()=>{
        slab(k,leaned(back,lean,from),[-inner,inner],'back',{ease:.35});
        slab(k,leaned([[-6.4,11.3],[-5,11.3],[-5.2,11.8],[-6.2,11.8]],lean,from),[-inner,inner],'edge',{ease:0});
        if (!torn) return;
        const face=(x,z,out=.07)=>[x,-5.1+(z-from)*lean+out,z];
        k.face([[.2,9.6],[.9,8],[.7,6.4],[-.4,5.2],[-.7,6.9],[-.3,8.6]].map(([x,z])=>face(x,z)),[0,-9,7],'slit');
        k.tube(Array.from({length:11},(_,i)=>{
            const a=i*Math.PI/2;
            return face(.2+.55*Math.cos(a),6.8+.5*Math.sin(a)/1.6,.1+i*.13);
        }),.13,'spring',3);
    });
}
const seat=(tag,yaw,shape='chair',at=[12,12])=>({cells:{[tag]:[0,0,0]},yaw,shape,at});
const worn={rod:134,seat:94,back:165,edge:89,slit:244,spring:230};
export default {
    name:'Rod lounger',
    placed:81,
    copies:[seat('14F100',0,'chair',[15.5,15.5]),seat('14F101',270,'chair',[14,15.5]),seat('15F102',0,'chair',[13.5,14]),seat('15F103',270,'chair',[13,14.5]),
        {cells:{'14F110':[0,0,0],'14F111':[1,0,0]},yaw:0,shape:'sofa',at:[24.8,15.5]},
        {...seat('28F189',0,'torn',[15,15.5]),look:worn},{...seat('28F190',270,'torn',[12.2,15.5]),look:worn}],
    look:{rod:134,seat:95,back:90,edge:162},
    surface:key=>key==='rod' || key==='spring' ? 'steel' : key==='slit' ? 'matte' : 'fabric',
    build:lounger,
};
