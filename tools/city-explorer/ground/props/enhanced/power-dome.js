// A Power Station reactor: a half dome whose flat side steps inward through
// ribbed arches to a lit core. Sprites show it from the arches or from behind,
// facing either way. Those seen from behind fill one tile of depth instead of two,
// and their arches face the wall, so they repeat the ones that can be seen.
import {piece} from './vat-parts.js';

const X=36, FACE=40, LOW=2, SIDES=16;
const arc=(f,y)=>Array.from({length:SIDES+1},(_,i)=>{
    const a=i/SIDES*Math.PI;
    return [X+35.4*f*Math.cos(a),y,LOW+31.8*f*Math.sin(a)];
});

function dome(k) {
    const lines=[0,.16,.34,.52,.69,.84,.95,1].map(t=>t*Math.PI/2);
    k.loft(lines.map(v=>arc(Math.cos(v)**.8,FACE-36*Math.sin(v))),'shell',{caps:false,open:true});
    const strip=(a,b,inside,ink)=>{ for (let i=0;i<SIDES;i++) k.face([a[i],a[i+1],b[i+1],b[i]],inside(i),ink); };
    let y=FACE;
    for (const [out,lip,inner] of [[1,.92,.8],[.8,.735,.62],[.62,.56,.46],[.46,.405,.31]]) {
        strip(arc(out,y),arc(lip,y),()=>[X,y-5,LOW],'shell');
        // Each wall runs back from its lip and faces the core.
        strip(arc(lip,y),arc(lip,y-3.4),i=>arc(lip*1.3,y-1.7)[i],'recess');
        y-=3.4;
        strip(arc(lip,y),arc(inner,y),()=>[X,y-5,LOW],'recess');
    }
    k.face(arc(.32,y-.01),[X,y-5,LOW],'core');
    for (const z of [3.4,6.6,9.3]) k.face([[X-6,y+.2,z],[X+6,y+.2,z],[X+6,y+.2,z+1.1],[X-6,y+.2,z+1.1]],[X,y-5,z],'light');
}

const poses={
    front:p=>p,
    side:([x,y,z])=>[y,x,z],
    back:([x,y,z])=>[x,1+(FACE-y)*22/36,z],
    away:([x,y,z])=>[1+(FACE-y)*22/36,x,z],
};
// A row of three upper tags over three lower ones, from left to right.
const front=(y,upper,lower)=>Object.fromEntries([upper,lower].flatMap((row,i)=>row.map((n,x)=>[`32F${n}`,[x,y,1-i]])));
const side=(x,upper,lower)=>Object.fromEntries([upper,lower].flatMap((row,i)=>row.map((n,y)=>[`32F${n}`,[x,y,1-i]])));
const row=(...list)=>Object.fromEntries(list.map((n,y)=>[`32F${n}`,[0,y,0]]));
const copy=(pose,cells,size,tile=[0,0,0])=>({cells,at:[0,0,0],shape:{pose,tile,size}});

export default {
    name:'Power dome',
    placed:100,
    copies:[
        copy('front',front(0,[154,152,150],[160,158,156]),[3,1,2],[0,1,0]),
        copy('front',front(0,[155,153,151],[161,159,157]),[3,1,2]),
        copy('side',side(0,[167,166,165],[173,172,171]),[1,3,2]),
        // One map leaves out the top of the arches.
        copy('side',row(170,169,168),[1,3,1],[1,0,0]),
        copy('side',row(164,163,162),[1,3,1],[1,0,1]),
        copy('back',front(0,[179,177,175],[185,183,181]),[3,1,2]),
        copy('away',side(0,[143,142,141],[149,148,147]),[1,3,2]),
    ],
    look:{shell:234,recess:242,core:102,light:230},
    surface:key=>({shell:'paint',core:'glass',light:'plastic'})[key] ?? 'matte',
    build:(k,{pose,tile,size})=>piece(k,`dome ${pose}`,q=>q.within(poses[pose],()=>dome(q)),tile,size),
};
