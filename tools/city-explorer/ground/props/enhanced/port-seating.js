// The Space Port's seating island: an oval red seat round a narrow double back.
// The two rows are the same shape turned round, so one half with a middle and two
// rounded ends makes them all. Heights and depths come from the cut the sprites
// show; the hull below the rim is mostly hidden.

// Seat and hull, as distance from the middle line and height.
const profile=[[4.2,4.5,'seat'],[13.5,4.25,'seat'],[15.8,3.85,'seat'],[16.6,3.2,'rim'],[16.4,2.6,'hull'],[14.2,1.2,'hull'],[10.6,0]];
const foot=4.2, high=11.4, crown=1.7, base=4.4;

function half(k,section='middle') {
    const s=section==='left' ? -1 : 1, joint=section==='middle' ? 12 : -12*s;
    const y=d=>d-12;
    for (let i=1;i<profile.length;i++) {
        const [d,z,ink]=profile[i-1], [D,Z]=profile[i];
        if (section==='middle') { k.face([[-12,y(d),z],[12,y(d),z],[12,y(D),Z],[-12,y(D),Z]],[0,y((d+D)/2)-(Z-z<-.5 ? 2 : .1),(z+Z)/2-(ink==='hull' ? -1 : 1)],ink); continue; }
        const steps=9, at=(r,h,j)=>{ const t=j/steps*Math.PI/2; return [joint+s*r*Math.sin(t),y(r*Math.cos(t)),h]; };
        const from=i===1 ? 0 : d;
        for (let j=1;j<=steps;j++) {
            const a=at(from,z,j-1), b=at(from,z,j), c=at(D,Z,j), e=at(D,Z,j-1), m=at((d+D)/2-2,(z+Z)/2+(ink==='hull' ? 1 : -2),j-.5);
            k.face(from ? [a,b,c,e] : [a,c,e],m,ink);
        }
    }
    // The back leans in to its crown. Its padded panel is set into a white frame.
    const lean=h=>foot+(crown-foot)*(h-base)/(high-base);
    if (section==='middle') {
        const at=(x,h,out=0)=>[x,y(lean(h)+out),h], ring=(x,z,Z,out)=>[at(-x,z,out),at(x,z,out),at(x,Z,out),at(-x,Z,out)];
        const edge=ring(12,base,high,0), hole=ring(11.6,base+.75,high-.75,0), pad=ring(11.1,base+1,high-1,.55), inside=[0,-14,8];
        for (let i=0;i<4;i++) {
            const n=(i+1)%4;
            k.face([edge[i],edge[n],hole[n],hole[i]],inside,'frame');
            k.face([hole[i],hole[n],pad[n],pad[i]],[0,y(lean(8)),8],'panel');
        }
        k.face(pad,inside,'panel');
        k.face([[-12,-12,high],[12,-12,high],at(12,high),at(-12,high)],[0,-13,0],'frame');
    } else {
        const end=h=>4.4-2.2*(h-base)/(high-base), at=(u,d,h)=>[joint+s*u,y(d),h];
        const inside=at(-1,0,8), c=.7;
        k.face([at(0,lean(base),base),at(end(base)-c,lean(base),base),at(end(high)-c,crown,high),at(0,crown,high)],inside,'frame');
        k.face([at(end(base)-c,lean(base),base),at(end(base),lean(base)-c,base),at(end(high),crown-c,high),at(end(high)-c,crown,high)],inside,'frame');
        k.face([at(end(base),lean(base)-c,base),at(end(base),0,base),at(end(high),0,high),at(end(high),crown-c,high)],inside,'side');
        k.face([at(0,0,high),at(end(high),0,high),at(end(high),crown-c,high),at(end(high)-c,crown,high),at(0,crown,high)],at(0,0,0),'frame');
    }
}

// Each row stands against the line between its tile and the other row's.
const row=(yaw,left,middle,right)=>[['left',left],['middle',middle],['right',right]].map(([shape,tag])=>({cells:{[tag]:[0,0,0]},shape,yaw}));
export default {
    name:'Port seating island',
    placed:1139,
    copies:[...row(0,'08F66','08F64','08F62'),...row(180,'08F63','08F65','08F67'),
        ...row(270,'08F68','08F69','08F70'),...row(90,'08F73','08F72','08F71')],
    look:{seat:163,rim:230,hull:223,frame:230,side:99,panel:98},
    surface:key=>key==='seat' || key==='panel' ? 'leather' : 'plastic',
    build:half,
};
