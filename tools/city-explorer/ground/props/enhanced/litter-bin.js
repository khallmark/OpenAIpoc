// A drum bin with rolled hoops, a spun dome and a hinged push flap in a frame.
const turn=2*Math.PI, sides=36, from=6, to=12, mouth=4;

function bin(k) {
    // A rolled foot ring and a rolled lip clamp the drum.
    k.lathe([[4.05,0],[4.32,.06],[4.45,.3],[4.38,.56],[4.15,.72],[3.95,.75]],'collar',{sides:24});
    const drum=z=>3.95+.3*(z-.7)/5.4;
    const hoop=z=>[[drum(z-.2),z-.2],[drum(z)+.13,z-.12],[drum(z)+.17,z],[drum(z)+.13,z+.12],[drum(z+.2),z+.2]];
    k.lathe([[3.95,.7],...hoop(2.3),...hoop(4.4),[4.25,6.1]],'body',{sides:24});
    k.lathe([[4.2,5.9],[4.75,5.98],[5.45,6.28],[5.82,6.62],[5.9,6.95],[5.75,7.36],[5.4,7.6],[4.9,7.6]],'collar',{sides:24});

    // The dome is spun as one curve; u runs from its foot (0) to the crown (8).
    const curve=u=>[5*Math.cos(u*Math.PI/16),7.5+2.4*Math.sin(u*Math.PI/16)];
    const point=(u,j,sink=0)=>{
        const [r,z]=curve(u), a=j*turn/sides;
        return [(r-sink)*Math.cos(a),(r-sink)*Math.sin(a),z];
    };
    const patch=(u,U,j,J,ink,sink=()=>0)=>k.face([point(u,j,sink(u)),point(u,J,sink(u)),point(U,J,sink(U)),point(U,j,sink(U))],[0,0,5],ink);
    for (let i=0;i<8;i++) for (let j=0;j<sides;j++) if (i>=mouth || j<from || j>=to) patch(i,i+1,j,j+1,'dome');
    k.lathe([[.62,9.86],[.6,9.96],[.38,10.05],[0,10.05]],'collar',{sides:12});

    // The opening: a dark reveal and back in the flap's color, framed by a rolled edge.
    const rim=[];
    for (let j=from;j<=to;j++) rim.push([0,j]);
    for (let u=1;u<=mouth;u++) rim.push([u,to]);
    for (let j=to-1;j>=from;j--) rim.push([mouth,j]);
    for (let u=mouth-1;u>0;u--) rim.push([u,from]);
    const center=point(mouth/2,(from+to)/2);
    rim.forEach(([u,j],i)=>{
        const [U,J]=rim[(i+1)%rim.length], a=point(u,j), b=point(U,J);
        // The reveal faces the middle of the opening.
        k.face([a,b,point(U,J,.9),point(u,j,.9)],[0,1,2].map(n=>a[n]+b[n]-center[n]),'flap');
    });
    for (let u=0;u<mouth;u++) for (let j=from;j<to;j++) patch(u,u+1,j,j+1,'flap',()=>.9);
    k.tube([...rim,rim[0]].map(([u,j])=>point(u,j,-.04)),.2,'collar',4);

    // The flap hangs from a pin under the top of the frame and swings in at the foot.
    const lean=u=>.3+.45*(3.7-u)/3.4, us=[.3,1.3,2.3,3.7], js=[0,1,2,3,4,5].map(n=>from+.35+n*(to-from-.7)/5);
    for (let n=1;n<us.length;n++) for (let m=1;m<js.length;m++) patch(us[n-1],us[n],js[m-1],js[m],'flap',lean);
    // Its edges run back to the dark.
    const edge=(u,U,j,J)=>k.face([point(u,j,lean(u)),point(U,J,lean(U)),point(U,J,.9),point(u,j,.9)],center,'flap');
    for (let m=1;m<js.length;m++) for (const u of [us[0],us.at(-1)]) edge(u,u,js[m-1],js[m]);
    for (let n=1;n<us.length;n++) for (const j of [js[0],js.at(-1)]) edge(us[n-1],us[n],j,j);
    const [j0,j1]=[js[0],js.at(-1)];
    k.tube([point(3.8,j0-.1,.28),point(3.8,(j0+j1)/2,.28),point(3.8,j1+.1,.28)],.13,'collar',6);
    // A rolled lip to push it with.
    k.tube([point(.45,j0+.6,.62),point(.45,(j0+j1)/2,.62),point(.45,j1-.6,.62)],.11,'collar',4);
}

export default {
    name:'Litter bin',
    surface:(key,ink)=>key==='flap' ? 'matte' : [159,169].includes(ink) ? 'gold' : [9,10].includes(ink) ? 'paint' : 'steel',
    build:bin,
};
