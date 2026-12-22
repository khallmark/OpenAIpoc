// A classical head on draped shoulders, carved as one smooth skin.
// Heights are true lengths above the socle; each row is [height, half
// width, front, back].
const body=[
    [0,4.6,3.6,3.3],[1,6.4,4.3,3.8],[2.4,7.7,4.7,4.1],[3.6,8.1,4.6,4.2],[4.6,7.6,4.2,4.2],[5.6,5.6,3.6,4],
    [6.4,3.9,3,3.7],[7.2,3.2,2.7,3.5],[8.2,3.1,2.7,3.6],[9,3.4,3.5,3.9],[9.8,3.8,4.3,4.3],[10.8,4.1,4.6,4.7],
    [12,4.4,4.7,5.1],[13,4.7,4.8,5.6],[14.3,4.9,4.8,5.9],[15.5,5,4.8,6.1],[16.5,5.1,4.9,6.2],[17.9,5.1,4.9,6.3],
    [19,5.3,4.9,6.5],[20.3,5.1,4.6,6.2],[21.2,4.6,4.2,5.6],[21.9,3.8,3.4,4.6],[22.4,2.6,2.4,3.2],[22.7,1.3,1.2,1.6],[22.8,.2,.2,.2]];
// Rings crowd together at the face.
const rows=[0,.9,1.8,2.7,3.6,4.5,5.3,6,6.6,7.3,8,8.6,9.1,9.5,9.9,10.3,10.7,11.05,11.35,11.65,11.95,12.25,12.55,12.85,
    13.15,13.45,13.8,14.15,14.5,14.9,15.3,15.7,16.1,16.5,16.9,17.4,17.9,18.5,19.1,19.7,20.3,20.9,21.5,22,22.4,22.8];
// Forms of the face pushed forward: [across, height, spread across, spread
// up, depth]. Paired forms mirror.
const face=[
    [0,16.4,2.6,.5,.5],[1.7,15.45,.85,.55,-.5],[1.7,15.35,.5,.3,.3],[2.7,14.3,1,.8,.3],[1.5,12.6,.8,.9,-.2],
    [0,12.25,.85,.3,.42],[0,11.85,1.1,.15,-.1],[0,11.5,.75,.28,.36],[0,11,.8,.3,-.2],[0,10.15,1.15,.6,.55]];
// The nose: its rise from the face and its width, from below the tip to the root.
const nose=[[12.3,0,.8],[12.65,.7,.85],[13.05,1.75,.8],[13.6,1.7,.65],[14.6,1.1,.5],[15.6,.5,.45],[16.4,0,.45]];
// The hairline: where curls start at each angle from the front, in degrees.
const hairline=[[0,18.3],[30,18.1],[55,17],[75,16.2],[95,15.8],[120,13],[150,11],[180,10.4]];

const mix=(a,b,t)=>a+(b-a)*t, ramp=(a,b,v)=>Math.max(0,Math.min(1,(v-a)/(b-a)));
const after=(table,v)=>{ const i=table.findIndex(r=>r[0]>v); return i<0 ? table.length-1 : Math.max(1,i); };
const along=(table,v)=>{
    const i=after(table,v), a=table[i-1], b=table[i], t=ramp(a[0],b[0],v);
    return a.map((x,k)=>mix(x,b[k],t*t*(3-2*t)));
};
// A smooth curve through the body's rows.
const smooth=v=>{
    const i=after(body,v), [a,b,c,d]=[i-2,i-1,i,i+1].map(j=>body[Math.max(0,Math.min(body.length-1,j))]), t=ramp(b[0],c[0],v);
    return b.map((x,k)=>x+t/2*(c[k]-a[k]+t*(2*a[k]-5*x+4*c[k]-d[k]+t*(3*x-a[k]-3*c[k]+d[k]))));
};
const bump=(x,h,[x0,h0,sx,sh,depth])=>depth*Math.exp(-(((Math.abs(x)-x0)/sx)**2)-((h-h0)/sh)**2);

function bust(k) {
    const T=k.tall, z=h=>2.5+h/T, sides=40;
    // A turned socle: a plinth, a torus, a cavetto and a small cap.
    k.lathe([[0,0],[9.4,0],[9.5,.3],[9.25,.55],[8.75,.68],[8.55,.95],[7.6,1.25],[6.5,1.7],[5.7,2],[5.8,2.2],[6.15,2.32],[6.05,2.5],[0,2.5]],
        band=>[174,174,176,174,174,173,173,174,176,176,174,174][band],{sides:28});
    const rings=rows.map(h=>{
        const [,w,front,back]=smooth(h), shape=mix(1,.82,ramp(7,9,h));
        return Array.from({length:sides},(_,j)=>{
            const u=j/sides*2*Math.PI, a=u-.45*Math.sin(u), c=Math.cos(a), s=Math.sin(a), deg=Math.abs(a>Math.PI ? a-2*Math.PI : a)*180/Math.PI;
            const x=w*Math.sign(s)*Math.abs(s)**shape, y=(c>0 ? front : back)*Math.sign(c)*Math.abs(c)**shape;
            const ahead=Math.max(0,c)**2, [,rise,width]=along(nose,h);
            let push=ahead*(face.reduce((n,f)=>n+bump(x,h,f),0)+rise*Math.exp(-((x/width)**2)));
            // Thick hair in curly locks, down to a wavy hairline.
            const start=along(hairline,deg)[1]+.35*Math.sin(a*9), hair=ramp(start-.3,start+.3,h);
            push+=hair*(.3+.3*Math.sin(a*8+h*1.3)*Math.sin(h*2-a*3.5));
            // Folds of a cloak run across the chest and over the shoulders,
            // ending in a rolled edge round the neck.
            const slant=x*.75-(h-3)*.9, cloth=(1-ramp(5.4,6.4,h))*mix(.5,1,ramp(-.3,.3,c));
            push+=cloth*(.18*Math.sin(2.3*slant)+.4*Math.exp(-(((slant+1.6)/.5)**2)))+.3*Math.exp(-(((h-6.1)/.35)**2));
            const r=Math.hypot(x,y)||1;
            return [x*(1+push/r),y*(1+push/r),z(h)];
        });
    });
    k.loft(rings,230);
    // Ears, half hidden by the hair.
    for (const side of [-1,1]) k.lathe([[0,z(13.2)],[.55,z(13.45)],[.8,z(14.2)],[.72,z(15)],[.4,z(15.6)],[0,z(15.8)]],230,
        {at:[side*4.95,-.5],squash:[.42,1],sides:21});
}

export default {
    name:'Marble bust',
    surface:key=>key<200 ? 'wood' : ['marble',230],
    soft:true,
    build:bust,
};
