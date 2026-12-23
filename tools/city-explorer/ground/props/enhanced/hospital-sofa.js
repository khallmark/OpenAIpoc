// The hospital's three-seat sofa. Its two tiles always stand together.
import {each, leaned, rounded, slab, wing} from './sofa-parts.js';

const half=17.5, arm=2.4, inner=half-arm, wide=inner*2/3;
function sofa(k) {
    const top=[[-8,8.4],[-6.6,8.5],[-5,7.9],[1,5.9],[5.6,4.4],[7.3,3.5],[7.9,2.2],[7.2,.9],[6.4,0]];
    each(s=>{
        const x=[s*inner,s*half].sort((a,b)=>a-b);
        wing(k,[[-8.4,8],...top.slice(1,6).map(([y,z])=>[y,z-.3]),[7.6,2.2]],x,'arm');
        k.tube([[-7.6,8],...top.slice(1)].map(([y,z])=>[s*(half-1.25),y-.5,Math.max(.75,z-.15)]),1.25,'edge',4);
    });
    k.prism([[-7,0],[5.6,0],[5.6,2.2],[-7,2.2]],'x',-inner,inner,'dark');
    slab(k,rounded([-7,1.8],[7.2,3.3],.6),[-inner,inner],'frame',{ease:.1});
    slab(k,leaned(rounded([-7,3],[-5,8],.6),-.12,3),[-inner,inner],'frame',{ease:.1});
    k.prism([[-8.2,.6],[-7,.6],[-7.4,7.6],[-8.2,7.3]],'x',-inner,inner,'rear');
    for (let i=0;i<3;i++) {
        const x=-inner+i*wide, ends=[x+.55,x+wide-.55];
        slab(k,rounded([-4.6,3.1],[6.7,4.2],.7),ends,'cloth',{ease:.6});
        slab(k,leaned(rounded([-5.6,5.1],[-3.9,7.7],.8),-.12,3),ends,'cloth',{ease:.6});
        slab(k,leaned(rounded([-5.3,3.9],[-4.4,5],.3),-.12,3),ends,'dark',{ease:.1});
        if (i) slab(k,[[-5.4,3.1],[6.9,3.1],[7.1,3.9],[2,5],[-5.4,6]],[x-.45,x+.45],'frame',{ease:.2});
    }
}
export default {
    name:'Hospital sofa',
    placed:6,
    copies:[
        {cells:{'03F76':[0,0,0],'03F75':[0,1,0]},yaw:270,at:[14.5,24]},
        {cells:{'03F78':[0,0,0],'03F77':[1,0,0]},yaw:0},
        {cells:{'03F80':[0,0,0],'03F79':[0,1,0]},yaw:90,at:[10,22.5]},
    ],
    look:{arm:103,edge:98,frame:103,cloth:193,dark:78,rear:64},
    surface:key=>key==='dark' ? 'matte' : 'fabric',
    build:sofa,
};
