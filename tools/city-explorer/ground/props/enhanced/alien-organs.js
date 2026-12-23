// The alien organs built into rooms: the sleeping chamber's heart, the lit
// columns and drums of the maintenance hall, the gate towers with their beams,
// and the machinery set into the control chamber's stone walls.
import {arm} from './alien-growths.js';
import {ball, circle, clamp, corner, finish, growth, hold, inside, limb, mix, panel, piece, random, rib, skin} from './alien-parts.js';

const TAU=2*Math.PI, lamp=(k,draw)=>k.moving({kind:'lamp'},draw);
const mirrored=(k,draw)=>k.within(([x,y,z])=>[y,x,z],draw);
const moved=(k,x,y,z,draw)=>k.within(([a,b,c])=>[a+x,b+y,c+z],draw);

// A smooth pad from one point of the floor plan to another, `r` wide and lying
// at `z`. It widens toward its far end. The rows give how far along and how wide.
const swell=[[0,.05],[.03,.3],[.15,.52],[.35,.82],[.6,1.03],[.8,1],[.91,.78],[.975,.42],[1,.05]];
function pad(k,[x,y],[X,Y],z,r,bend=p=>p,rows=swell) {
    hold(k,bend,k=>limb(k,rows.map(([t,w])=>[mix(x,X,t),mix(y,Y,t),z,r*w]),14,'pad'));
}
// A flesh column on ribs with a swollen crown. Eight pads ring its foot and
// eight jointed arms reach out from its middle. It covers five by five tiles.
function heart(k) {
    const at=[60,60], cell=p=>[clamp(p[0],48.03,71.97),clamp(p[1],48.03,71.97),p[2]];
    hold(k,cell,k=>{
        growth(k,[[4,8],[30,8.4]],16,'dark',{at,ends:[false,false]});
        growth(k,[[1.6,14.4],[2.6,14],[4,12.4],[5.6,10.4],[6.6,8]],28,'flesh',{at,lobes:(a,i)=>1+.05*Math.cos(8*a+i),ends:[false,false]});
        for (let i=0;i<4;i++) {
            const a=i*TAU/4, c=Math.cos(a), s=Math.sin(a), p=(r,z,w)=>[60+r*c,60+r*s,z,w];
            limb(k,[p(9.6,2,4.6),p(9,6,4.4),p(8.4,11,4),p(8,17,3.7),p(7.8,23,3.2),p(7.8,30,2.6)],10,'flesh',{ends:[false,false]});
            limb(k,[p(13.4,2.4,.5),p(13,6,.9),p(12,11,.8),p(11.5,16,.3)],6,'cord');
        }
        for (let i=0;i<4;i++) for (const d of [-.3,0,.3]) {
            const a=(i+.5)*TAU/4+d, p=(r,z,w)=>[60+r*Math.cos(a),60+r*Math.sin(a),z,w];
            limb(k,[p(10.6,3.6,.9),p(9.6,9,1),p(9.2,18,1),p(9.4,31.5,.9)],7,'rib',{ends:[false,false]});
        }
        const wave=(a,i)=>1+.025*Math.sin(5*a+i*1.8)+.018*Math.sin(8*a-i*2.1);
        growth(k,[[28.6,8],[29.4,10],[31.4,11],[35,11.2],[40,10.7],[44,11],[48,11.8],[52,12.2]],28,'flesh',{at,lobes:wave,ends:[true,false]});
        // The crown folds down over a tan lip.
        growth(k,[[49.4,11.4],[50.4,13.4],[51.6,13.9],[52.4,13.2]],28,'lip',{at,lobes:a=>1+.03*Math.cos(9*a),ends:[false,false]});
        const top=[[51.6,13.2],[53.4,13.7],[55.2,12.8],[56.9,10.6],[58.2,7.4],[59,3.8],[59.3,.3]];
        growth(k,top,28,'crown',{at,ends:[false,true]});
        for (let i=0;i<14;i++) {
            const a=i*TAU/14, q=[[53.6,13.6],[55.2,12.8],[56.9,10.6],[58.2,7.4]];
            rib(k,q.map(([z,r])=>[60+Math.min(r,11.5/Math.max(Math.abs(Math.cos(a)),Math.abs(Math.sin(a))))*Math.cos(a),60+Math.min(r,11.5/Math.max(Math.abs(Math.cos(a)),Math.abs(Math.sin(a))))*Math.sin(a),z]),
                [.9,.8,.6,.4].map(o=>[Math.cos(a)*o,Math.sin(a)*o,Math.sqrt(1-o*o)]),[.3,1.1,.9,.1],[.1,.55,.45,.05],'gloss');
        }
    });
    // Pairs of posts lean on the column from each side.
    for (let i=0;i<4;i++) for (const s of [-5.4,5.4]) {
        const a=i*TAU/4, c=Math.cos(a), t=Math.sin(a), p=(o,z,w)=>[60+o*c-s*t,60+o*t+s*c,z,w];
        limb(k,[p(15.2,1.8,1.5),p(14.6,5,1.2),p(13.8,12,1.15),p(12.6,20,1.05),p(9,25,.7)],8,'rib',{ends:[false,true]});
    }
    // The pads stay in the tiles that the maps give them, so the two that pass
    // the corner of an empty tile draw in there.
    const notch=([x,y,z])=>{ const over=Math.max(0,Math.min(x-23.97,y-71.97)); return [x-over,y-over,z]; };
    const stem=(x,y,X,Y,z)=>limb(k,[[x,y,12,1.1],[mix(x,X,.45),mix(y,Y,.45),9.6,1.5],[X,Y,z,2.6]],8,'pad');
    pad(k,[78,60],[117,60],6.6,6.2);
    pad(k,[60,78],[60,117],6.6,6.2);
    stem(71,60,83,60,6.6);
    stem(60,71,60,83,6.6);
    pad(k,[75,75],[92,92],6.6,7.6,([x,y,z])=>[clamp(x,72.03,95.9),clamp(y,72.03,95.9),z]);
    stem(68,68,79,79,6.6);
    pad(k,[48,48],[24.6,24.6],6.6,7.4,([x,y,z])=>[clamp(x,24.03,47.97),clamp(y,24.03,47.97),z],[[0,.05],[.06,.22],[.25,.42],[.5,.75],[.72,1],[.9,.96],[1,.7]]);
    pad(k,[23.8,23.8],[7,7],6.6,7.6,([x,y,z])=>[clamp(x,.1,23.97),clamp(y,.1,23.97),z],[[0,.6],[.1,.85],[.4,1],[.7,.86],[.9,.5],[1,.05]]);
    for (const flip of [false,true]) (flip ? d=>mirrored(k,d) : d=>d())(()=>{
        pad(k,[44,55],[3,55],6.6,5.9);
        // One ring lies exactly on the corner of the empty tile.
        const [x,y,X,Y]=[39,53,4,88], cut=((24-x)*(X-x)+(72-y)*(Y-y))/((X-x)**2+(Y-y)**2), n=swell.findIndex(q=>q[0]>cut), [a,b]=[swell[n-1],swell[n]];
        pad(k,[x,y],[X,Y],5.4,5.8,notch,[...swell.slice(0,n),[cut,mix(a[1],b[1],(cut-a[0])/(b[0]-a[0]))],...swell.slice(n)]);
    });
    for (const [way,x,y] of [['x-',1,2],['y-',2,1],['x+',3,2],['y+',2,3],['x-y-',1,1],['x+y+',3,3],['x+y-',3,1],['x-y+',1,3]]) moved(k,x*24,y*24,20,()=>arm(k,{way}));
}

// Half-sunk columns with tall lit slits. One stands on another up a wall.
function slits(k,{cap,flip}) {
    // Each layer stands a little proud of the last where the tile ends.
    const draw=()=>{
        const at=[16,8], edge=far=>([x,y,z])=>[Math.min(x,far),Math.max(y,.02),z];
        if (cap) return hold(k,edge(23.4),k=>growth(k,[[0,11.3],[3,11.2],[6,10.3],[8.6,8.6],[10.6,6.3],[11.9,3.6],[12.5,.3]],28,'body',{at,ends:[false,true]}));
        hold(k,edge(23.4),k=>growth(k,[[0,11.3],[10,11.1],[19.99,11.3]],28,(b,j)=>j<0 ? 'cut' : 'body',{at,ends:[false,true]}));
        for (const a of [34,99]) for (const [low,high] of [[1.8,8.2],[11.6,18.2]]) {
            const t=a*Math.PI/180, c=Math.cos(t), s=Math.sin(t), row=(w,o,e)=>[[low-e,w*.5],[low+.8-e,w],[high-.8+e,w],[high+e,w*.5]].map(([z,q])=>[-q,q].map(u=>[at[0]+c*(11.1+o)-s*u,at[1]+s*(11.1+o)+c*u,z]));
            const plate=(k,near,far,ink)=>{
                const outline=g=>[...g.map(r=>r[1]),...[...g].reverse().map(r=>r[0])];
                skin(k,[outline(near),outline(far)],ink,{ends:[false,true]});
            };
            hold(k,edge(23.7),k=>plate(k,row(2.1,-.3,.5),row(1.9,.3,.4),'frame'));
            lamp(k,()=>hold(k,edge(23.95),k=>plate(k,row(1.35,.2,0),row(1.2,.55,0),'lamp')));
        }
    };
    if (flip) mirrored(k,draw); else draw();
}
// A pointed hive with one lit doorway.
function hive(k) {
    const rows=[[1.6,13.6],[3,13.7],[6,13],[9,11.7],[12,9.7],[15,7],[17.4,4.2],[19,1.8],[19.7,.2]];
    hold(k,([x,y,z])=>[clamp(x,.03,23.97),clamp(y,.03,23.97),z],k=>growth(k,rows,32,'body',{lobes:(a,i)=>1+.012*Math.sin(6*a+i*2)}));
    // The arch leans with the wall and faces the open corner.
    const c=Math.SQRT1_2, arch=(w,h,o)=>[[-1,0],[-.92,.35],[-.68,.68],[-.36,.9],[0,1],[.36,.9],[.68,.68],[.92,.35],[1,0]].map(([u,t])=>{
        const r=13.1-t*h*.24+o;
        return [12+c*r-c*u*w,12+c*r+c*u*w,2+t*h];
    });
    const out=arch(4.4,8.6,-.5), lip=arch(4.1,8.2,1), rim=arch(2.9,6.9,.9), back=arch(2.8,6.7,.2);
    for (let i=1;i<out.length;i++) for (const [a,b,ink] of [[out,lip,'body'],[lip,rim,'arch'],[rim,back,'inner']]) panel(k,[a[i],a[i-1],b[i-1],b[i]],ink);
    lamp(k,()=>panel(k,[...back].reverse(),'inner'));
    panel(k,[back[0],rim[0],rim.at(-1),back.at(-1)].map(([x,y])=>[x,y,2.05]),'step');
}
// A drum two tiles wide: a green belly below, and bare posts round a dark core.
function drum(k) {
    const at=[24,24];
    growth(k,[[0,22.6],[2,23.7],[5,23.95],[8,23.6],[10.6,22.4],[12.2,20.4],[12.8,17]],40,'body',{at,ends:[false,false]});
    growth(k,[[12.4,16.6],[19.98,16.6]],24,'dark',{at,ends:[false,false]});
    growth(k,[[18.6,19],[19.1,22.2],[19.98,22.2]],40,(b,j)=>j<0 ? 'cut' : 'post',{at,ends:[false,true]});
    const rnd=random(47);
    for (let i=0;i<26;i++) {
        const a=(i+(rnd()-.5)*.3)*TAU/26, r=mix(19.6,21.2,i%2), w=mix(.8,1.35,rnd()), p=z=>[24+r*Math.cos(a),24+r*Math.sin(a),z,w];
        limb(k,[p(11.6),p(19.2)],7,i%5===2 ? 'steel' : 'post',{ends:[false,false]});
        if (i%4===1) lamp(k,()=>ball(k,[24+18.6*Math.cos(a+.11),24+18.6*Math.sin(a+.11),14.4+(i%3)*1.2],1.05,i%8===1 ? 'gold' : 'red',{sides:8,rows:5}));
    }
}

// The gate tower. A bulb with tubes and bright fangs stands on a ring of guns
// and legs. The back quarter is the same sprite on both floors, so it carries
// the bulb's tubes on each.
const eighth=(k,i,draw)=>{ const c=Math.cos(i*TAU/8), s=Math.sin(i*TAU/8); k.within(([x,y,z])=>[24+c*x-s*y,24+s*x+c*y,z],draw); };
function bulb(k,{closed}) {
    const rows=[[0,18.4],[2,19.6],[6,20.6],[11,20.8],[16,20.2],[19.98,19]];
    growth(k,rows,32,(b,j)=>j<0 ? 'cut' : 'body',{at:[24,24],ends:[true,true]});
    for (let i=0;i<8;i++) {
        eighth(k,i,()=>limb(k,[[19.4,0,1.2,.5],[20.9,0,3,1.3],[21.8,0,8,1.4],[21.8,0,13,1.4],[21,0,17,1.35],[19.8,0,19.98,1.25]],7,'tube',{ends:[true,false]}));
        eighth(k,i+.5,()=>{
            const o=[[4,20.3],[8,20.75],[12,20.75],[16,20.2],[19.9,19.1]], fang=(w,h)=>o.map(([z,r],j)=>[z,r,w*j/4,h]);
            for (const [w,h,ink] of [[4,.45,'fang'],[2.1,.8,'glint']]) {
                const q=fang(w,h);
                for (let j=1;j<5;j++) for (const s of [-1,1]) {
                    const p=(n,u)=>[q[n][1]+(u ? -.25 : h),s*u*q[n][2],q[n][0]], f=j===1 ? [p(0,0),p(1,0),p(1,1)] : [p(j-1,0),p(j,0),p(j,1),p(j-1,1)];
                    panel(k,s>0 ? [...f].reverse() : f,ink);
                }
            }
        });
    }
    // On the lower floor this quarter meets guns that start higher up.
    if (closed) for (const f of [[[24,24,0],[24,5,0],[24,5,19.9],[24,24,19.9]],[[5,24,0],[24,24,0],[24,24,19.9],[5,24,19.9]]]) k.face(f.map(([x,y,z])=>[Math.min(x,23.98),Math.min(y,23.98),z]),[12,12,10],'dark');
}
function guns(k,{fire}) {
    growth(k,[[6,11],[6.8,16],[8.4,18.4],[11,19.2],[16,19.2],[19.98,18.6]],32,(b,j)=>j<0 ? 'cut' : 'body',{at:[24,24],ends:[true,true]});
    for (let i=0;i<8;i++) eighth(k,i,()=>{
        const far=i%2 ? 28.6 : 23.6;
        limb(k,[[12.6,0,9,3.6],[17,0,7.8,3.3],[mix(17,far,.45),0,5.6,2.5],[mix(17,far,.8),0,3.5,1.7],[far-.2,0,2.7,.5]],7,'leg',{ends:[false,true]});
        // Each barrel has two raised rings and a black mouth.
        for (const z of [16.8,11.2]) {
            const ring=(o,r)=>circle(10,a=>[o,r*Math.cos(a),z+r*Math.sin(a)/k.tall]);
            skin(k,[ring(18.4,3.9),ring(20.6,3.9),ring(21,3.2),ring(23,3.4),ring(23,2.1),ring(21.4,2)],b=>b===4 ? 'dark' : b===1 || b===3 ? 'body' : 'ring',{ends:[false,false]});
            panel(k,ring(21.4,2),'dark');
        }
    });
    if (fire===undefined) return;
    // Light spills from the two mouths that fire.
    eighth(k,fire,()=>lamp(k,()=>{
        for (const z of [16.8,11.2]) ball(k,[23,0,z],2.4,'flare',{sides:10,rows:6});
    }));
    lamp(k,()=>rays(k,[24,24,...{1:[48,48],3:[0,48],7:[48,0]}[fire]],.62));
}
// Two straight rays from corner to corner of a tile. They narrow to an edge at
// the corners, where they would otherwise enter the tiles on either side.
function rays(k,[x,y,X,Y],from=0) {
    const long=Math.hypot(X-x,Y-y), u=[(X-x)/long,(Y-y)/long], start=from*long;
    for (const z of [16.8,11.2]) {
        const ring=(t,w)=>[[0,1.05],[1,.42],[1,-.42],[0,-1.05],[-1,-.42],[-1,.42]].map(([s,h])=>[x+u[0]*t-u[1]*s*w,y+u[1]*t+u[0]*s*w,z+h]).reverse();
        const rings=[ring(start,0),ring(start+.8,.75),ring(long-.8,.75),ring(long,0)];
        skin(k,rings,(b,j)=>j===1 || j===4 ? 'ray' : 'halo',{ends:[false,false]});
    }
}

// Rounded stones set close together on a square wall. `put` places each one.
function stones(k,put,seed,skip=()=>false,ink='stone') {
    const rnd=random(seed);
    for (let i=0;i<5;i++) for (let j=0;j<5;j++) {
        const a=2.4+4.8*i+(rnd()-.5)*1.2, b=2.4+4.8*j+(i%2 ? 1 : -1)*.9+(rnd()-.5)*.8, w=mix(2.2,2.9,rnd()), h=mix(2.4,3,rnd()), lean=(rnd()-.5)*.9;
        if (skip(a,b)) continue;
        skin(k,[[-.2,1],[.9,.62]].map(([o,q])=>circle(7,t=>{
            const u=w*q*Math.cos(t), v=h*q*Math.sin(t);
            return put(clamp(a+u+v*lean*.5,.1,23.9),clamp(b+v,.1,23.9),o);
        })),ink,{ends:[false,true]});
    }
}
const block=(k,[x,y,z],[X,Y,Z],ink)=>skin(k,[z,Z].map(h=>[[x,y,h],[X,y,h],[X,Y,h],[x,Y,h]]),ink);
const high=b=>2+b*.72;
// A stone block with organs in the side that faces up the y axis.
function gut(k,{flip}) {
    const draw=()=>{
        block(k,[1.2,1.2,1.6],[22.7,20.5,19],'dark');
        stones(k,(a,b,o)=>[a,b,18.9+o*.7],5,undefined,'cobble');
        stones(k,(a,b,o)=>[22.6+o,a,high(b)],6,(a,b)=>a>16 && b<17);
        stones(k,(a,b,o)=>[1.3-o,24-a,high(b)],7);
        stones(k,(a,b,o)=>[a,1.3-o,high(b)],8);
        // A blue sac in a pale lid.
        const oval=(w,h,y,x=14.6)=>circle(20,a=>[x-w*Math.cos(a),y,13+h*Math.sin(a)-.12*w*Math.cos(a)]);
        skin(k,[oval(9.4,4.9,20.4),oval(9.7,5,21.4),oval(8.6,4.3,22)],'lid',{ends:[false,false]});
        skin(k,[oval(8.8,4.4,21.6),oval(7.6,3.7,22.8),oval(5,2.4,23.5),oval(1.4,.7,23.8)],'sac');
        for (const [x,y,z,r,ink] of [[4,21.4,18,2.4,'node'],[8.6,21.6,18.7,2.2,'node'],[17,21.5,18.8,2.3,'node'],[21.4,21.4,17.6,2.3,'node'],[3.2,22,16,1.9,'node'],[21.8,22,8.6,1.9,'node'],
            [6,21,6.6,2.9,'gland'],[20.4,20.6,5.2,3.3,'gland'],[13.4,20.8,6,3,'gland'],[10.4,21.4,3.4,1.9,'node'],[16.6,21.6,3.2,1.9,'node'],[2.4,21.6,10.4,1.4,'pip'],[7,23.1,7.1,.85,'pip'],
            [21.6,18.4,3.6,2.1,'node'],[21.5,16.6,8.4,2.2,'node'],[21.7,19.4,12.6,1.9,'node']]) ball(k,[Math.min(x,23.9-r),Math.min(y,23.9-r),Math.max(z,2+r/k.tall)],r,ink,{sides:r>2.5 ? 11 : 8,rows:r>2.5 ? 6 : 5});
        for (const path of [[[22.2,19.8,17,1],[22.7,18,12,1.1],[22.5,18.8,7,1.1],[22,18.2,2.4,1.2]],[[23,20.8,15.4,.8],[22.8,21.6,9.6,1],[22.4,21,2.6,1]]]) limb(k,path,8,'tissue');
    };
    if (flip) mirrored(k,draw); else draw();
}
// The pale web that spreads over the top of that block, with a ribbed hood.
function web(k,{flip}) {
    const draw=()=>{
        const A=[1,23,.5], B=[23,23,.5], C=[23,1,5], N=[11.6,17.6,4.2], M=[20.4,9.4,2.6], L=[6.4,9.4,7.6];
        for (const [p,q,r] of [[A,B,N],[N,B,M],[B,C,M],[A,N,L]]) panel(k,[p,q,r],'web',true);
        for (const line of [[A,N],[N,B],[N,M,C],[B,M],[B,C],[A,L],[L,N]]) limb(k,line.map((p,i)=>[...p,i && line.length<3 ? .6 : .85]),7,'rib');
        // The hood, with bent ribs over its dark side.
        const at=[14.6,8.2], hood=(a,t)=>[at[0]+9*Math.cos(t)*Math.cos(a),at[1]+7.9*Math.cos(t)*Math.sin(a),.4+10*Math.sin(t)];
        skin(k,[0,.3,.6,.9,1.2,1.5].map(t=>circle(20,a=>hood(a,t))),'dark',{ends:[false,true]});
        for (let i=0;i<10;i++) {
            const a=i*TAU/10, q=[.05,.35,.7,1.05,1.4].map(t=>hood(a,t));
            rib(k,q,[.05,.35,.7,1.05,1.4].map(t=>[Math.cos(t)*Math.cos(a),Math.cos(t)*Math.sin(a),Math.sin(t)]),[.75,.7,.6,.5,.3],[.5,.5,.45,.4,.3],'tissue');
        }
        ball(k,[14.6,8.2,10.4],1.2,'tissue',{sides:8,rows:5});
        for (const [x,y,z,c,s] of [[6.6,18.6,4,.6,-.8],[21.4,15.6,2.8,0,1]]) k.within(([a,b,h])=>[x+c*a-s*b,y+s*a+c*b,z+h],()=>ball(k,[0,0,0],1.6,'lens',{sides:12,rows:7,h:1.6}));
    };
    if (flip) mirrored(k,draw); else draw();
}
// A block whose front corner is eaten away. Ribs fan out over the hollow from
// one side, and a double lip curls round its foot.
function maw(k,{flip}) {
    const draw=()=>{
        const plan=[[1.3,1.3],[21.6,1.3],[21.6,8],[8,21.6],[1.3,21.6]], ring=z=>plan.map(([x,y])=>[x,y,z]);
        skin(k,[ring(1.6),ring(17.2)],'dark');
        block(k,[.7,.7,16.8],[22.6,22.6,18.9],'dark');
        stones(k,(a,b,o)=>[a,b,18.8+o*.7],15,undefined,'cobble');
        stones(k,(a,b,o)=>[1.4-o,24-a,high(b)],17);
        stones(k,(a,b,o)=>[a,1.4-o,high(b)],18);
        const hub=[22.4,7,6.4], tops=[[22.6,1.4,16.8],[22.9,7,17],[22.9,13,17],[22.6,18.6,17],[20.6,22.4,17],[14,22.8,17]];
        for (let i=1;i<tops.length;i++) panel(k,[hub,tops[i-1],tops[i]],'web',true);
        for (const [i,p] of tops.entries()) limb(k,[[...hub,.8],[mix(hub[0],p[0],.5)+(i>3 ? .3 : .4),mix(hub[1],p[1],.5),mix(hub[2],p[2],.5),.65],[...p,.8]],7,i===4 || i===2 ? 'red' : 'rib');
        const lip=[[22.6,1.6,16],[22.7,2.2,11],[22.6,4,6.8],[22,8,3.8],[20.6,13.4,2.9],[17.6,18,2.8],[13,21,2.8],[8,22.2,2.8],[3,22.6,2.7]];
        limb(k,lip.map((p,i)=>[...p,[.8,1,1.2,1.3,1.3,1.25,1.1,.8,.3][i]]),9,'rib');
        limb(k,lip.slice(2).map(([x,y,z],i)=>[x-1.7,y-1.7,z+1,[.6,1.1,1.2,1.1,.9,.6,.2][i]]),8,'gold');
        for (const s of [1.4,3]) limb(k,[[13.6-s,18.6-s*.4,3,.5],[8,19.8-s*.8,3.4,.45],[2,21.6-s*.4,2.6,.2]],6,'gold');
        // Green tissue and organs in the hollow.
        limb(k,[[2.4,22.4,16.4,1.3],[6.4,22.2,14.8,1.5],[10,21,12.6,1.5],[12.6,18.6,10.4,1.2],[13.6,17,8.6,.4]],9,'node');
        for (const [x,y,z,r,ink] of [[2.6,21.4,13,2.4,'gland'],[2.8,22.9,13.4,.9,'pip'],[4.4,21.4,7.4,1.6,'gland'],[13.4,17.6,7.4,2.5,'node'],[8,21,16,1.7,'node']]) ball(k,[x,Math.min(y,23.9-r),z],r,ink,{sides:9,rows:6});
        limb(k,[[10.8,18.8,5,1],[14,17.6,5.4,1.2],[17.6,14.6,5.8,.8]],8,'tissue');
        limb(k,[[18.4,14,6.4,1],[18.6,14.6,4.4,.7],[17.8,15.4,2.9,.1]],7,'lens');
    };
    if (flip) mirrored(k,draw); else draw();
}

const builds={heart,slits,hive,drum,bulb,guns,rays:(k,{path})=>lamp(k,()=>rays(k,path)),gut,web,maw};
const surface=finish({pad:'plastic',flesh:'plastic',crown:'glaze',gloss:'glaze',lip:'plastic',rib:'plastic',dark:'matte',lamp:'glaze',inner:'matte',step:'plastic',body:'leather',tube:'glaze',fang:'glaze',glint:'glaze',leg:'plastic',ring:'plastic',
    ray:'glaze',halo:'glaze',flare:'glaze',stone:'stone',cobble:'stone',sac:'glaze',lid:'plastic',node:'glaze',gland:'glaze',pip:'glaze',tissue:'glaze',lens:'glaze',web:'leather',gold:'glaze',red:'plastic',post:'plastic',steel:'plastic',arm:'glaze',pale:'glaze',claw:'plastic',point:'plastic',hook:'plastic'});
const kind=(name,placed,build,look,copies,size)=>({name,placed,look,surface,soft:true,copies,build:(k,shape)=>shape?.piece ? piece(k,shape.piece,part=>builds[build](part,shape)) : inside(k,k=>builds[build](k,shape ?? {}),size)});
const one=(tag,shape)=>({cells:{[tag]:corner},at:corner,shape});
const rock={dark:78,stone:124,cobble:142,node:152,gland:180,pip:213,tissue:51,lens:225,rib:120,web:238,sac:200,lid:123,gold:249,red:163};

export default [
    kind('Alien heart',4,'heart',{pad:172,flesh:190,crown:191,gloss:187,lip:182,rib:20,dark:244,cord:173,arm:219,pale:187,claw:19,point:230,hook:41},[{at:corner,shape:{},cells:{
        '43F185':[0,0,0],'43F186':[0,2,0],'43F205':[0,3,0],'43F188':[1,1,0],'43F190':[1,2,0],'43F187':[2,0,0],'43F191':[2,1,0],'43F183':[2,2,0],'43F182':[2,3,0],'43F189':[2,4,0],'43F206':[3,0,0],'43F184':[3,2,0],'43F204':[3,3,0],'43F207':[4,2,0],
        '43F212':[1,1,1],'43F208':[1,2,1],'43F215':[1,3,1],'43F209':[2,1,1],'43F181':[2,2,1],'43F211':[2,3,1],'43F214':[3,1,1],'43F210':[3,2,1],'43F213':[3,3,1],'43F180':[2,2,2]}}],[5,5,3]),
    kind('Alien slit column',27,'slits',{body:145,frame:141,lamp:19,cut:183},[one('47F137',{}),one('47F139',{flip:true}),one('47F136',{cap:true}),one('47F140',{cap:true,flip:true})]),
    kind('Alien hive',4,'hive',{body:145,arch:246,inner:180,step:170},[one('47F141')]),
    kind('Alien lit drum',104,'drum',{body:145,dark:244,post:179,steel:52,cut:187,gold:158,red:215},Object.entries({'47F145':[0,0,0],'47F143':[0,1,0],'47F144':[1,0,0],'47F142':[1,1,0]}).map(([tag,at])=>one(tag,{piece:at}))),
    kind('Alien gate bulb',180,'bulb',{body:145,tube:225,fang:151,glint:158,cut:187,dark:63},[one('48F138',{piece:[0,0,0],closed:true}),...Object.entries({'48F140':[1,0,0],'48F141':[0,1,0],'48F139':[1,1,0]}).map(([tag,at])=>one(tag,{piece:at}))]),
    kind('Alien gate guns',108,'guns',{body:145,ring:115,dark:244,leg:174,cut:187,flare:222,ray:230,halo:225},[
        ...Object.entries({'48F136':[1,0,0],'48F137':[0,1,0],'48F135':[1,1,0]}).map(([tag,at])=>one(tag,{piece:at})),
        one('48F78',{piece:[1,0,0],fire:7}),one('48F77',{piece:[0,1,0],fire:3}),one('48F76',{piece:[1,1,0],fire:1})]),
    kind('Alien gate beam',644,'rays',{ray:230,halo:225},[one('48F178',{path:[0,24,24,0]}),one('48F179',{path:[0,0,24,24]})]),
    kind('Alien wall organs',4,'gut',rock,[one('46F184',{}),one('46F187',{flip:true})]),
    kind('Alien wall web',4,'web',rock,[one('46F185',{}),one('46F186',{flip:true})]),
    kind('Alien wall maw',2,'maw',rock,[one('46F180',{}),one('46F191',{flip:true})]),
];
