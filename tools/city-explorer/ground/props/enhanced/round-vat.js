// Broad round vats, five tiles across. Hydro Farm vats hold open water; the
// sewage vats are covered by a grating. No map places the corner tile furthest
// from the camera, so the side facing it is flat instead of round.
import {piece} from './vat-parts.js';

const X=60, SIDES=48, LEVEL={water:15.6,grate:16.4};
const flat=([x,y,z])=>{
    const d=(2*X-x-y)*Math.SQRT1_2-50.6;
    return d>0 ? [x+d*Math.SQRT1_2,y+d*Math.SQRT1_2,z] : [x,y,z];
};
const ring=(r,z)=>Array.from({length:SIDES},(_,i)=>flat([X+r*Math.cos((i+.5)*Math.PI*2/SIDES),X+r*Math.sin((i+.5)*Math.PI*2/SIDES),z]));

function vat(k,style) {
    const wall=[[59.4,2,'body'],[59.4,3,'foot'],[58.6,3.4,'foot'],[55.6,9,'body'],[52.8,15,'body'],[52,16.8,'body'],[51.9,18.1,'rim'],[51,18.7,'rim'],[48.6,18.7,'rim'],[47.8,18.2,'rim'],[47.4,LEVEL[style],'lining']];
    for (let i=1;i<wall.length;i++) {
        const [[r,z],[q,h,ink]]=[wall[i-1],wall[i]], a=ring(r,z), b=ring(q,h);
        const size=Math.hypot(q-r,(h-z)*1.633), out=(h-z)*1.633/size, up=(r-q)/size;
        for (let j=0;j<SIDES;j++) {
            const n=(j+1)%SIDES, quad=[a[j],a[n],b[n],b[j]], mid=[0,1,2].map(m=>quad.reduce((sum,p)=>sum+p[m],0)/4);
            const way=Math.atan2(mid[1]-X,mid[0]-X);
            k.face(quad,[mid[0]-Math.cos(way)*out,mid[1]-Math.sin(way)*out,mid[2]-up],ink);
        }
    }
    k.face(ring(47.6,LEVEL[style]),[X,X,0],'water');
    if (style!=='grate') return;
    // Bars run across the camera's view, corner to corner of the map tiles.
    const w=.42;
    for (const turn of [1,-1]) for (let d=-42;d<=42;d+=6) {
        const reach=Math.sqrt(48.4**2-d*d), top=turn>0 ? 18.3 : 18.2, low=17.6;
        const at=(s,o,z)=>flat([X+(s*turn+o)*Math.SQRT1_2,X+(s-o*turn)*Math.SQRT1_2,z]);
        const near=[at(-reach,d-w,top),at(reach,d-w,top)], far=[at(-reach,d+w,top),at(reach,d+w,top)];
        k.face([near[0],near[1],far[1],far[0]],at(0,d,0),'bar');
        for (const [edge,o] of [[near,d-w],[far,d+w]]) k.face([edge[0],edge[1],[...edge[1].slice(0,2),low],[...edge[0].slice(0,2),low]],at(0,d,low+.3),'bar');
    }
}

// The sprite numbers run down each column from the right, front tile first.
const column=(x,...tags)=>tags.map((tag,i)=>[tag,[x,4-i,0]]).filter(([tag])=>tag);
const water=[[...column(1,'18F186','18F187',null,'18F189','18F190'),...column(2,'18F181',null,null,null,'18F185'),
    ...column(3,'18F176','18F177',null,'18F179','18F180'),...column(4,'18F171','18F172','18F173','18F174','18F175')],
    column(0,'18F191','18F192','18F193','18F194')];
const grate=[[...column(1,'19F129','19F130','19F131','19F132','19F133'),...column(2,'19F124','19F125','19F127','19F126','19F128'),
    ...column(3,'19F119','19F120','19F121','19F122','19F123'),...column(4,null,'19F115','19F116','19F117','19F118')],
    column(0,null,'19F135','19F136','19F137')];
// An object needs a tile at its own corner, so the first column stands apart.
const part=(style,look)=>list=>{
    const from=[0,1].map(i=>Math.min(...list.map(([,at])=>at[i])));
    return {cells:Object.fromEntries(list.map(([tag,[x,y]])=>[tag,[x-from[0],y-from[1],0]])),at:[0,0,0],shape:{style,from,tiles:list.map(([,at])=>at)},look};
};
const wet={body:223,foot:97,rim:98,lining:105,water:101}, dirty={body:31,foot:39,rim:159,lining:41,water:102,bar:78};

export default {
    name:'Round vat',
    placed:108,
    copies:[
        ...water.map(part('water',wet)),
        // The middle of the water repeats one tag, and a wall often covers one corner of the sewage vat.
        part('water',wet)([['18F188',[2,2,0]]]),
        ...grate.map(part('grate',dirty)),
        part('grate',dirty)([['19F134',[0,4,0]]]),
    ],
    surface:key=>({water:'glaze',rim:'paint',body:'steel',foot:'steel',bar:'matte'})[key] ?? 'paint',
    build:(k,{style,from:[X0,Y0],tiles})=>tiles.forEach(tile=>k.within(([x,y,z])=>[x+24*(tile[0]-X0),y+24*(tile[1]-Y0),z],
        ()=>piece(k,`vat ${style}`,q=>vat(q,style),tile))),
};
