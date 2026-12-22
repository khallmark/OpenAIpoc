// Toilets, litter bins, washbasins and payphones.
const turn=2*Math.PI;

// Stand a turned part upright: its axis points along +y from [x,y,z].
const upright=(k,[x,y,z],draw)=>k.within(([u,v,w])=>[x+u,y+w,z+v/k.tall],draw);

function toilet(k) {
    const oval=[1,1.15], bowl={at:[0,2.3],sides:16,squash:oval};
    k.lathe([[3,0],[2.1,1.2],[2.5,2.3],[4,3.5],[4.4,4.5]],'bowl',bowl);
    k.lathe([[3.3,4.7],[2.9,3.7],[2,3]],'bowl',bowl);
    k.lathe([[2.05,3.05],[0,3.05]],'water',bowl);
    k.lathe([[4.3,4.45],[4.8,4.55],[4.9,4.8],[4.6,5.05],[3.5,5.05],[3.2,4.7]],'seat',bowl);
    // The outlet bends down behind the pedestal.
    k.tube([[0,-.6,2],[0,-2.6,2.4],[0,-4.4,1.9],[0,-4.8,0]],[1.2,1.4,1.3,1.3],'bowl',8);

    // The raised lid is a shallow dish leaning back from its hinges.
    const lean=13*Math.PI/180, c=Math.cos(lean), s=Math.sin(lean);
    k.within(([x,y,z])=>[x,-2.7-(y+5)*s+z*c,5+((y+5)*c+z*s)/k.tall],()=>
        k.lathe([[0,-.5],[4.1,-.35],[4.3,.2],[3.9,.4],[3.2,.3],[2.8,0],[0,0]],'seat',{sides:16,squash:oval}));
    k.tube([[-1.9,-2.8,5.1],[1.9,-2.8,5.1]],.4,'metal',6);

    // The cistern hangs on the wall. Its pipe drops behind the lid.
    k.box([-4.3,-7.4,13.2],[4.3,-4.1,17.2],'tank',.45);
    k.box([-4.6,-7.4,17],[4.6,-3.8,17.8],'cap',.35);
    k.tube([[0,-5.8,13.4],[0,-5.8,4.4],[0,-4.8,3.5],[0,-1.9,3.5]],.5,'pipe',6);

    k.tube([[4.1,-5.8,16.2],[7,-5.8,16.2],[7,-5.8,15.7]],.25,'chain',4);
    for (let i=0;i<9;i++) {
        const z=14.75-i, a=i%2 ? .1 : .36, b=i%2 ? .36 : .1;
        k.box([7-a,-5.8-b,z],[7+a,-5.8+b,z+1.05],'chain');
    }
    k.lathe([[0,5.2],[.55,5.4],[.6,5.8],[.25,6.6],[0,6.8]],'handle',{at:[7,-5.8],sides:5});
}

function bin(k) {
    const sides=24;
    k.lathe([[4.1,0],[4.3,.15],[4.3,.6],[3.95,.75]],'collar',{sides});
    k.lathe([[3.95,.7],[4.25,6.1]],'body',{sides});
    k.lathe([[4.2,5.9],[5.3,6.2],[5.85,6.7],[5.85,7.15],[5.4,7.6],[4.9,7.6]],'collar',{sides});

    // The dome leaves a gap in front for a sunken flap.
    const dome=[[5,7.5],[4.75,8.3],[4.1,9.05],[2.5,9.75],[0,10.05]], from=4, to=8;
    const point=([r,z],j,sink=0)=>[(r-sink)*Math.cos(j*turn/sides),(r-sink)*Math.sin(j*turn/sides),z];
    const quad=(a,b,j,ink,sink=0)=>k.face([point(a,j,sink),point(a,j+1,sink),point(b,j+1,sink),point(b,j,sink)],[0,0,5],ink);
    for (let i=1;i<dome.length;i++) for (let j=0;j<sides;j++) {
        const open=i<3 && j>=from && j<to;
        quad(dome[i-1],dome[i],j,open ? 'flap' : 'dome',open ? .55 : 0);
    }
    const [low,mid,high]=dome, rim=[];
    for (let j=from;j<=to;j++) rim.push([low,j]);
    rim.push([mid,to]);
    for (let j=to;j>=from;j--) rim.push([high,j]);
    rim.push([mid,from]);
    rim.forEach(([p,j],i)=>{
        const [q,l]=rim[(i+1)%rim.length], a=point(p,j), b=point(q,l);
        const out=[0,1,2].map(n=>(a[n]+b[n])/2), center=point(mid,(from+to)/2);
        // The reveal faces the middle of the opening.
        k.face([a,b,point(q,l,.6),point(p,j,.6)],out.map((v,n)=>2*v-center[n]),'flap');
    });
    k.tube([...rim,rim[0]].map(([p,j])=>point(p,j)),.18,'collar',3);
}

function basin(k,shape) {
    const X=11.7, Y=7.7, H=7.9, rows=3, gap=.22;
    // The core has no top: it would show through the bowl.
    const core=[[-X,-Y],[X,-Y],[X,Y],[-X,Y]];
    k.loft([0,H].map(z=>core.map(([x,y])=>[x,y,z])),'grout',{caps:false});
    // Each wall is laid flat, then folded up around the core.
    const wall=(width,columns,put)=>{
        const w=2*width/columns, h=H/rows;
        for (let i=0;i<columns;i++) for (let j=0;j<rows;j++) {
            const ring=(e,out)=>[[0,0],[1,0],[1,1],[0,1]].map(([a,b])=>
                put(-width+(i+a)*w+(a ? -e : e),(j+b)*h+(b ? -e : e)/k.tall,out));
            const back=ring(gap,0), front=ring(gap+.22,.24), inside=put(-width+(i+.5)*w,(j+.5)*h,-1);
            k.face(front,inside,'tile');
            for (let n=0;n<4;n++) k.face([back[n],back[(n+1)%4],front[(n+1)%4],front[n]],inside,'tile');
        }
    };
    wall(X,3,(u,z,out)=>[u,Y+out,z]);
    wall(X,3,(u,z,out)=>[u,-Y-out,z]);
    wall(Y,2,(u,z,out)=>[X+out,u,z]);
    wall(Y,2,(u,z,out)=>[-X-out,u,z]);

    // Counter and bowl are one skin, so the hole is real.
    const corner=Math.atan2(8,12), angles=[];
    for (const [a,b,n] of [[-corner,corner,4],[corner,Math.PI-corner,6],[Math.PI-corner,Math.PI+corner,4],[Math.PI+corner,turn-corner,6]])
        for (let i=0;i<n;i++) angles.push(a+(b-a)*i/n);
    const slab=(e,z)=>angles.map(a=>{
        const r=1/Math.max(Math.abs(Math.cos(a))/12,Math.abs(Math.sin(a))/8);
        return [r*Math.cos(a)*(12-e)/12,r*Math.sin(a)*(8-e)/8,z];
    });
    const hole=(x,y,z)=>angles.map(a=>[x*Math.cos(a),1.3+y*Math.sin(a),z]);
    const skin=(low,high,ink,inside)=>low.forEach((p,i)=>{
        const j=(i+1)%low.length;
        const q=[p,low[j],high[j],high[i]];
        k.face(q,inside(q),ink);
    });
    const middle=()=>[0,0,4], under=q=>[(q[0][0]+q[2][0])/2,(q[0][1]+q[2][1])/2,0];
    skin(slab(.03,7.8),slab(.03,8.6),'counter',middle);
    skin(slab(.03,8.6),slab(.35,8.85),'counter',middle);
    skin(slab(.35,8.85),hole(8.6,5.3,8.85),'counter',under);
    skin(hole(8.6,5.3,8.85),hole(8.1,4.9,8.55),'basin',under);
    if (shape?.water) {
        skin(hole(8.1,4.9,8.55),hole(7.7,4.6,7.9),'basin',under);
        skin(hole(7.75,4.65,7.95),hole(5.6,3.2,7.95),'shine',under);
        k.face(hole(5.6,3.2,7.95),[0,1.3,0],'water');
    } else {
        skin(hole(8.1,4.9,8.55),hole(6.2,3.6,7),'basin',under);
        skin(hole(6.2,3.6,7),hole(.9,.9,6.5),'basin',under);
        k.lathe([[1.2,6.52],[.8,6.66],[.65,6.56]],'chrome',{at:[0,1.3],sides:8});
        k.lathe([[.7,6.58],[0,6.58]],242,{at:[0,1.3],sides:8});
    }

    // Tap, lever and soap globe stand along the back.
    k.lathe([[1.1,8.85],[1.1,9.05],[.7,9.25],[.65,10.4],[0,10.6]],'chrome',{at:[0,-5.9],sides:8});
    k.tube([[0,-5.9,9.9],[0,-4.4,10.8],[0,-2.9,10.8],[0,-2.2,10.2]],[.5,.5,.45,.45],'chrome',6);
    k.tube([[0,-5.9,10.5],[0,-6.6,11.4]],[.35,.25],'chrome',5);
    k.lathe([[1.2,8.85],[1.1,9.05],[.45,9.2],[.45,10]],'chrome',{at:[-9,-5.4],sides:8});
    k.ball([-9,-5.4,10.8],[1.7,1.7,1.05],'soap',{sides:10,rows:6});
}

function payphone(k) {
    // A rounded-top slab: blue shell with a gray face.
    const outline=(w,foot,y)=>{
        const ring=[[w,y,foot]];
        for (let i=0;i<=10;i++) ring.push([w*Math.cos(i*Math.PI/10),y,14.9+w*Math.sin(i*Math.PI/10)/k.tall]);
        return [...ring,[-w,y,foot]];
    };
    k.loft([outline(4.4,0,-7.2),outline(4.8,0,-6.8),outline(4.8,0,-3.9),outline(4.4,0,-3.5)],'shell');
    k.loft([outline(4,.9,-3.6),outline(3.85,1,-3.3)],'face');
    k.box([-3,-7.35,2],[3,-7.1,12],'panel');
    // Dark slots are flat, just clear of the panel behind them.
    const slot=(x,X,y,z,Z)=>k.face([[x,y,z],[X,y,z],[X,y,Z],[x,y,Z]],[(x+X)/2,-5,z],242);
    for (const z of [3,4,5]) slot(-2,2,-7.42,z,z+.4);

    // Chrome ring around a dished, dark recess.
    upright(k,[0,-3.3,13.4],()=>{
        const o={sides:16,squash:[1,1.35]};
        k.lathe([[3.8,0],[3.6,.75],[2.9,.8]],'chrome',o);
        k.lathe([[2.9,.8],[2.5,.12],[0,.06]],'recess',o);
    });
    // The handset hangs in it, earpiece up.
    for (const z of [12.1,14.7]) {
        k.box([-.45,-3.3,z-.2],[.45,-2.4,z+.2],'chrome');
        upright(k,[0,-2.7,z],()=>k.lathe([[0,0],[1.15,.2],[.9,.95],[0,1.1]],'handset',{sides:8}));
    }
    k.tube([[0,-2,11.9],[0,-1.5,12.7],[0,-1.5,14.1],[0,-2,14.9]],[.6,.55,.55,.6],'handset',6);
    // The cord coils down to the right of the keypad.
    const cord=[[0,-2.2,11.8],[.9,-1.9,10.6]];
    for (let i=0;i<=25;i++) {
        const t=i/25, a=i*turn/5;
        cord.push([1.5+1.1*t+.36*Math.cos(a),-2.3-.4*t+.36*Math.sin(a),10.1-3.2*t]);
    }
    k.tube([...cord,[2.6,-3.3,6.5]],.15,'cord',3);

    // Display, keypad and coin gear.
    k.box([-3.4,-3.4,8.2],[.6,-3,9.8],'chrome');
    k.moving({kind:'screen'},()=>k.face([[-3.1,-2.9,8.4],[.3,-2.9,8.4],[.3,-2.9,9.6],[-3.1,-2.9,9.6]],[-1.4,-4,9],'screen'));
    k.box([-3.4,-3.4,3.9],[1.5,-3.05,7.8],'panel');
    for (let i=0;i<3;i++) for (let j=0;j<4;j++) {
        const x=-3+i*1.45, z=4.2+j*.87;
        const base=[[x,-3.06,z],[x+1.15,-3.06,z],[x+1.15,-3.06,z+.65],[x,-3.06,z+.65]];
        const top=base.map(([u,,w],n)=>[u+(n%3 ? -.12 : .12),-2.78,w+(n>1 ? -.08 : .08)]), inside=[x+.57,-4,z+.32];
        k.face(top,inside,'key');
        for (let n=0;n<4;n++) k.face([base[n],base[(n+1)%4],top[(n+1)%4],top[n]],inside,'key');
    }
    k.box([1.9,-3.4,4.2],[3.4,-3.05,5.8],'chrome');
    slot(2.5,2.8,-2.97,4.5,5.5);
    k.box([-3.4,-3.4,1.6],[3.4,-3.1,3.3],'chrome');
    slot(.2,2.9,-3.02,1.9,3);

    // Checkered foot plate.
    k.box([-4.8,-3.7,0],[4.8,7.3,.75],'trim',.3);
    for (let i=0;i<4;i++) for (let j=0;j<5;j++) {
        const x=-4.4+i*2.2, y=-3.4+j*2.06;
        k.face([[x,y,.8],[x+2.2,y,.8],[x+2.2,y+2.06,.8],[x,y+2.06,.8]],[x,y,0],(i+j)%2 ? 'light' : 'dark');
    }
}

const blue={bowl:230,water:223,seat:98,tank:99,cap:98,pipe:235,metal:235,chain:100,handle:100};
const ivory={bowl:230,water:223,seat:222,tank:21,cap:222,pipe:235,metal:235,chain:235,handle:222};
const wood={bowl:230,water:223,seat:173,tank:17,cap:181,pipe:25,metal:235,chain:235,handle:173};
const silver={body:231,collar:17,dome:234,flap:242}, gold={body:159,collar:159,dome:169,flap:65};
const azure={body:10,collar:9,dome:10,flap:206};
const white={tile:230,grout:236,counter:17,basin:231,chrome:234,soap:246}, bluegrout={...white,tile:231,grout:98};
const navy={...white,tile:233,grout:238,counter:100,soap:171}, full={...white,water:100,shine:99}, pale={...white,water:110,shine:223};
const phone={shell:199,face:31,panel:102,chrome:231,recess:238,handset:242,cord:240,screen:225,key:99,trim:235,light:100,dark:200};

// Copies stand at one spot per facing: the wall behind them is at x or y 0.
const each=(look,tags,extra)=>Object.fromEntries(tags.split(' ').map(t=>[t,{...extra,look}]));
// The first list faces +y, the second +x.
const both=(ahead,side)=>(look,front,right,extra)=>({
    ...each(look,front,{at:ahead,yaw:0,...extra}),...each(look,right,{at:side,yaw:270,...extra}),
});
const stall=both([10,7.45],[7.45,14.5]), counter=both([12,8],[8,12]);
const spot={at:[11.5,12.5],yaw:270}, wall={at:[11.5,7.5],yaw:0}, filled={shape:{water:true}};

export default [
    {name:'Toilet',build:toilet,tags:{
        ...stall(blue,'01F136 02F110 10F102 11F51 14F58 15F125','01F137 05F41 07F75 08F24 10F103 12F59'),
        ...stall(ivory,'04F33 06F68 15F70 23F44','04F34'),
        // These sprites stand elsewhere in their tiles.
        ...each(blue,'02F111',{at:[7.5,16.4],yaw:270}), ...each(blue,'03F96',{at:[8.5,13.5],yaw:270}),
        ...each(ivory,'06F69 15F71',{at:[9.5,12.5],yaw:270}), ...each(ivory,'21F20',{at:[10,12],yaw:270}),
        ...stall(wood,'19F60 30F196','19F61 30F197'),
    }},
    {name:'Litter bin',build:bin,tags:{
        ...each(silver,'01F138 02F114 03F99 04F37 06F72 25F27',spot),
        ...each(gold,'03F104 08F22',spot), ...each(gold,'05F39',{...spot,at:[12.5,11.5]}),
        ...each({...azure,dome:235},'07F80',spot),
        ...each(azure,'10F106',spot), ...each(azure,'15F59',{...spot,at:[8,16]}),
    }},
    {name:'Washbasin',build:basin,tags:{
        ...counter(white,'01F140 03F97 06F70 08F25','01F141 03F98'),
        ...counter(bluegrout,'02F112','02F113'), ...each(bluegrout,'05F43',{at:[11,12],yaw:270}),
        ...counter(navy,'10F104','10F105'),
        ...counter(full,'04F35','04F36 07F77',filled),
        ...counter(pale,'11F53','11F54',filled),
    }},
    {name:'Payphone',build:payphone,tags:{
        ...each(phone,'01F139 03F100 04F38 06F73 50F27',wall),
        ...each({...phone,shell:101,light:97,dark:99},'07F79',wall),
    }},
];
