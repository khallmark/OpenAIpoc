import {pick} from './surface.js';

// Stand a turned part upright: its axis points along +y from [x,y,z].
const upright=(k,[x,y,z],draw)=>k.within(([u,v,w])=>[x+u,y+w,z+v/k.tall],draw);

// A hooded payphone: rounded shell, beaded hood edge, cradled handset on an armored cord.
function payphone(k) {
    // A rounded-top outline in the x-z plane at depth y.
    const outline=(w,foot,y,n=16)=>[[w,y,foot],...Array.from({length:n+1},(_,i)=>i*Math.PI/n).map(a=>[w*Math.cos(a),y,14.9+w*Math.sin(a)/k.tall]),[-w,y,foot]];
    k.loft([[4.4,-7.2],[4.68,-7.08],[4.8,-6.8],[4.8,-3.95],[4.68,-3.7],[4.42,-3.55]].map(([w,y])=>outline(w,0,y)),'shell');
    // A steel bead runs round the front edge of the hood.
    k.tube(outline(4.55,.05,-3.55),.2,'trim',4);
    k.loft([outline(4.05,.9,-3.6),outline(3.95,.95,-3.4),outline(3.8,1.05,-3.3)],'face');
    for (const [x,z] of [[-3.2,1.6],[3.2,1.6],[-2.6,16.6],[2.6,16.6]]) upright(k,[x,-3.32,z],()=>k.lathe([[.22,0],[.18,.07],[0,.1]],'chrome',{sides:6}));
    k.box([-3,-7.35,2],[3,-7.1,12],'panel');
    // Dark slots are flat, just clear of the panel behind them.
    const slot=(x,X,y,z,Z)=>k.face([[x,y,z],[X,y,z],[X,y,Z],[x,y,Z]],[(x+X)/2,-5,z],242);
    for (const z of [3,4,5]) slot(-2,2,-7.42,z,z+.4);

    // Chrome ring with a rolled lip around a dished, dark recess.
    upright(k,[0,-3.3,13.4],()=>{
        const o={sides:16,squash:[1,1.35]};
        k.lathe([[3.8,0],[3.85,.35],[3.7,.7],[3.4,.82],[3,.78],[2.85,.62]],'chrome',o);
        k.lathe([[2.85,.62],[2.5,.12],[0,.06]],'recess',o);
    });
    // Two curved clips hold the handset, earpiece up.
    for (const z of [12.1,14.7]) k.tube([[-.75,-3.25,z-.12],[-.75,-2.2,z-.05],[-.35,-1.95,z],[.35,-1.95,z],[.75,-2.2,z-.05],[.75,-3.25,z-.12]],.15,'chrome',5);
    // The handset: belled cups joined by a curved grip.
    for (const z of [12.1,14.7]) upright(k,[0,-2.85,z],()=>k.lathe([[0,0],[.75,.04],[1.1,.18],[1.2,.4],[1.05,.8],[.75,1.05],[0,1.15]],'handset',{sides:6}));
    k.tube([[0,-2,11.7],[0,-1.6,12.3],[0,-1.4,13],[0,-1.4,13.8],[0,-1.6,14.5],[0,-2,15.1]],[.62,.56,.5,.5,.56,.62],'handset',8);

    // The armored cord hangs in a stiff loop from the mouthpiece to a ferrule by the keypad.
    const cord=Array.from({length:29},(_,i)=>{
        const t=i/28, x=2.7*t, y=-2.15-1.05*t+.9*Math.sin(t*Math.PI), z=11.5-5*t-1.6*Math.sin(t*Math.PI);
        return [x+.6*Math.sin(t*Math.PI),y,z];
    });
    k.tube(cord,cord.map((_,i)=>i%2 ? .27 : .34),'cord',3);
    upright(k,[2.7,-3.4,6.5],()=>k.lathe([[.4,0],[.4,.35],[.28,.5]],'chrome',{sides:6}));

    // Display in a chamfered chrome bezel; the lit screen still flickers.
    k.box([-3.4,-3.4,8.2],[.6,-3,9.8],'chrome',.18);
    k.moving({kind:'screen'},()=>k.face([[-3.1,-2.9,8.4],[.3,-2.9,8.4],[.3,-2.9,9.6],[-3.1,-2.9,9.6]],[-1.4,-4,9],'screen'));
    // Raised buttons with rounded shoulders.
    k.box([-3.4,-3.4,3.9],[1.5,-3.05,7.8],'panel',.15);
    for (let i=0;i<3;i++) for (let j=0;j<4;j++) {
        const x=-3+i*1.45, z=4.2+j*.87, inside=[x+.57,-4,z+.32];
        const ring=(e,y)=>[[x+e,y,z+e/k.tall],[x+1.15-e,y,z+e/k.tall],[x+1.15-e,y,z+.65-e/k.tall],[x+e,y,z+.65-e/k.tall]];
        const steps=[ring(0,-3.06),ring(.02,-2.86),ring(.12,-2.76),ring(.24,-2.73)];
        for (let s=1;s<steps.length;s++) for (let n=0;n<4;n++) k.face([steps[s-1][n],steps[s-1][(n+1)%4],steps[s][(n+1)%4],steps[s][n]],inside,'key');
        k.face(steps.at(-1),inside,'key');
    }
    // A coin slot in a raised bezel, and a coin return with a flap.
    k.box([1.9,-3.4,4.2],[3.4,-3.05,5.8],'chrome',.15);
    k.box([2.3,-3.1,4.35],[3,-2.9,5.65],'chrome',.08);
    slot(2.5,2.8,-2.87,4.5,5.5);
    k.box([-3.4,-3.4,1.6],[3.4,-3.1,3.3],'chrome',.18);
    k.box([0,-3.15,1.8],[3.1,-2.95,3.1],'chrome',.08);
    slot(.2,2.9,-2.93,1.95,3);
    k.box([.25,-2.95,2.75],[2.85,-2.7,2.95],'chrome',.06);

    // Checkered foot plate with a raised rim.
    k.box([-4.8,-3.7,0],[4.8,7.3,.75],'trim',.3);
    for (let i=0;i<4;i++) for (let j=0;j<5;j++) {
        const x=-4.4+i*2.2, y=-3.4+j*2.06, e=.06;
        k.face([[x+e,y+e,.8],[x+2.2-e,y+e,.8],[x+2.2-e,y+2.06-e,.8],[x+e,y+2.06-e,.8]],[x+1,y+1,0],(i+j)%2 ? 'light' : 'dark');
    }
}

export default {
    name:'Payphone',
    surface:pick({shell:'paint',panel:'paint',face:'steel',chrome:'chrome',trim:'steel',screen:'glass',light:'glaze',dark:'glaze',
        recess:'matte',cord:'chrome',242:'matte'},'plastic'),
    build:payphone,
};
