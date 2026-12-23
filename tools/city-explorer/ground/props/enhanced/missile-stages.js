// Stages of the arms factory's tall missiles. The maps stack them in several
// orders, so each is one tile tall and meets the next at the same radius.
// A booster's lowest two units sink into the floor slab, or meet the hull it stands on.
// One section holds over 200 of these, so faces that only point down are left out.
import {circle} from './parts.js';

const wide=4.65, slim=3.2, round={sides:9};   // The enhanced look doubles this to 18.

const surface=key=>({body:'steel',band:'steel',foot:'steel',pipe:'steel',nose:'paint',fin:'paint',core:'matte',
    copper:'plastic',red:'plastic',blue:'plastic',amber:'plastic'})[key];
const look={body:240,band:122,foot:123,pipe:239,core:208,nose:161,fin:85,copper:89,red:163,blue:105,amber:249};
const around=(k,n,phase,draw)=>{ for (let i=0;i<n;i++) k.at([0,0],phase+i*360/n,()=>draw(i)); };

// An upright post on any outline, without a bottom.
function post(k,outline,z,Z,ink) {
    const top=outline.map(p=>[...p,Z]), [x,y]=[0,1].map(i=>outline.reduce((sum,p)=>sum+p[i],0)/outline.length);
    k.loft([outline.map(p=>[...p,z]),top],ink,{caps:false});
    k.face(top,[x,y,z],ink);
}
const slab=(x,X,w)=>[[x,-w],[X,-w],[X,w],[x,w]];

// An open end with its wiring showing. The next stage covers it.
function open(k,r) {
    k.lathe([[r,19.95],[r-.55,19.95],[0,18.9]],band=>band ? 'core' : 'band',round);
    for (const [i,ink] of ['copper','amber','blue','red','copper','amber'].entries()) {
        const a=i*2.4, d=(r-1.2)*Math.sqrt((i+.4)/6);
        post(k,circle(3,u=>[d*Math.cos(a)+.42*Math.cos(u),d*Math.sin(a)+.42*Math.sin(u)]),18.9,19.85,ink);
    }
}

function heavyBooster(k) {
    k.lathe([[4.9,0],[4.9,4.2]],'core',round);
    k.lathe([[6,4.2],[6,15.2]],'body',round);
    k.lathe([[6.25,15.1],[6.25,16.7],[wide,18],[wide,19.95]],band=>band ? 'body' : 'band',round);
    // Splayed feet, the nearest a little to one side as in the sprite.
    around(k,8,35,()=>{
        const [top,knee,toe,heel]=[[5.5,5.9],[7.9,2.4],[8.1,0],[4.7,0]].map(([x,z])=>[-1,1].map(s=>[x,s*(z>5 ? .75 : 1),z]));
        k.face([top[0],knee[0],knee[1],top[1]],[5,0,1],'foot');
        k.face([knee[0],toe[0],toe[1],knee[1]],[5,0,1],'foot');
        for (const s of [0,1]) k.face([top[s],knee[s],toe[s],heel[s]],[6.5,0,1],'foot');
    });
    open(k,wide);
}

function slimBooster(k) {
    k.lathe([[3.9,0],[3.9,7.2],[2.6,8.5],[2.6,11.6]],band=>band<2 ? 'body' : 'fin',round);
    k.lathe([[slim,11.5],[slim,19.95]],'body',round);
    // Struts bridge the narrow waist, and every other one carries a tab.
    around(k,8,0,i=>{
        post(k,slab(2.5,3.45,.4),7.6,11.7,'foot');
        if (i%2===0) k.prism([[3.3,8.9],[4.9,9.1],[4.9,10.4],[3.3,11.6]],'y',-.3,.3,'pipe');
    });
    open(k,slim);
}

const barrel=k=>k.lathe([[wide,0],[wide,19.95]],'body',round);

function plainStage(k) {
    barrel(k);
    // One service pipe and its cable, on the side the sprite shows.
    k.at([0,0],-40,()=>{
        k.tube([[4.4,0,6.3],[7.2,0,6.3]],.55,'pipe',3);
        k.tube([[7.1,0,6.3],[8,0,6.3]],.9,'pipe',3);
        k.tube([[6.2,0,6],[4.6,.2,3.4]],.3,'copper',3);
    });
    open(k,wide);
}

function plumbedStage(k) {
    barrel(k);
    k.at([0,0],-20,()=>{
        k.tube([[4.5,0,18.6],[5.4,0,18.4],[5.4,0,8.6],[4.5,0,7.8]],.5,'pipe',4);
        for (const z of [10.4,13.2]) k.box([4.4,-.95,z],[6.1,.95,z+.7],'band');
        k.box([4.3,-1,17.6],[6.4,1,19],'foot');
    });
    k.at([0,0],-42,()=>{
        k.tube([[4.4,0,5.6],[7.2,0,5.2]],.6,'foot',4);
        k.tube([[7.1,0,5.2],[8,0,5]],.9,'blue',4);
        k.tube([[4.9,0,3.8],[4.9,0,1.4]],.35,'copper',3);
    });
    // A bright elbow round the front.
    k.tube([-2,14,30,46].map(a=>[5*Math.cos(a*Math.PI/180),5*Math.sin(a*Math.PI/180),4.6]),.6,'band',4);
    open(k,wide);
}

// Eight rods round a dark core hold a rounded nose.
function rodWarhead(k) {
    k.lathe([[wide,0],[wide,3.4],[3.6,3.8]],'body',round);
    k.lathe([[3.6,3.8],[3.6,11.4]],'core',round);
    around(k,8,0,()=>{
        const rings=[[.8,3.2],[.85,11.4],[.45,12.1]].map(([r,z])=>circle(5,a=>[4.35+r*Math.cos(a),r*Math.sin(a),z]));
        k.loft(rings,band=>band ? 'band' : 'body',{caps:false});
        k.face(rings[2],[4.35,0,3],'band');
    });
    k.lathe([[3.6,11.3],[4.1,12.6],[3.75,15.2],[2.7,17.5],[1.2,19.2],[0,19.6]],'nose',round);
}

function finnedWarhead(k) {
    k.lathe([[slim,0],[slim,.7],[2.4,1.3],[2.4,5.9]],band=>band<2 ? 'fin' : 'body',{sides:21});
    around(k,4,0,()=>k.prism([[2.2,.6],[6.6,0],[7,.2],[7,3.4],[6.2,4.1],[2.2,5.6]],'y',-.3,.3,'fin'));
    k.lathe([[2.4,5.9],[2.55,6.7],[2.4,7.8],[1.85,9.1],[.9,10.4],[0,11.4]],'nose',{sides:21});
}

// The electronics that a nose cone would cover, with a probe on top.
function guidanceCore(k,wired=true) {
    k.lathe([[wide-.15,0],[wide-.15,1.7],[3.6,3.5],[0,3.6]],'body',round);
    around(k,4,0,()=>post(k,slab(2.9,4,.7),2.8,5,'foot'));
    k.lathe([[2.1,3.5],[2.1,8.9],[0,9.4]],'core',{sides:7});
    around(k,4,45,()=>post(k,slab(1.8,2.5,.45),3.4,8.6,'pipe'));
    if (wired) for (const [a,ink] of [[-45,'copper'],[-20,'copper'],[150,'blue']])
        k.at([0,0],a,()=>k.tube([[2.6,0,3.5],[2.6,0,9]],.28,ink,3));
    k.tube([[0,0,9.2],[0,0,13.4]],.62,'foot',3);
    k.tube([[0,0,13.2],[0,0,17.6]],.42,'pipe',3);
}

const kind=(name,placed,build,copies,hangs)=>({name,placed,build,look,surface,hangs,
    copies:Object.entries(copies).map(([tag,copy])=>({cells:{[tag]:[0,0,0]},at:[12,12,0],...copy}))});

// The upper stages go on through the floor, so no dark ring marks a join.
export default [
    kind('Heavy missile booster',89,heavyBooster,{'22F124':{}}),
    kind('Slim missile booster',37,slimBooster,{'22F122':{}}),
    kind('Missile stage',59,plainStage,{'22F126':{}},true),
    kind('Plumbed missile stage',3,plumbedStage,{'22F128':{}},true),
    kind('Rod-cage warhead',53,rodWarhead,{'22F125':{}},true),
    kind('Finned warhead',31,finnedWarhead,{'22F123':{look:{...look,nose:216}}},true),
    kind('Missile guidance core',59,guidanceCore,{'22F127':{shape:false},'22F129':{shape:true}},true),
];
