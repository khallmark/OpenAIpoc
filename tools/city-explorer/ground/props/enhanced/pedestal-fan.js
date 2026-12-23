import {turned, tip, rim, circle, up} from '../machines.js';

// The motor, guard and blades about the hub, blowing toward +y.
// A smaller fan can do with fewer wires in its guard.
export function fanHead(k,{ribs=16,struts=12,arc=16}={}) {
    // A rounded motor can with a vent rib round its middle.
    turned(k,[0,0,0],[[0,-2.75],[.65,-2.7],[1,-2.5],[1.1,-2.1],[1.1,-1.55],[1.5,-1.45],[1.6,-1.1],[1.68,-.9],[1.6,-.7],[1.6,1],[1.4,1.35],[1.1,1.5]],b=>b<4 ? 'metal' : 134,4);
    // The hoop of the guard, rolled at the front.
    const hoop=[[5.65,1.7],[5.75,2.6],[5.7,3.2],[5.4,3.45],[5.1,3.3],[5.1,1.7],[5.65,1.7]];
    rim(k,hoop.map(([r,y])=>circle(r,20).map(([a,b])=>[a,y,up(b)])),'metal');
    // Fine domed ribs at the front, flatter ones behind.
    const wire=(a,...path)=>k.tube(path.map(([r,y])=>[r*Math.cos(a),y,up(r*Math.sin(a))]),.07,'metal',3);
    const front=r=>3.35+1.25*Math.sqrt(Math.max(0,1-(r/5.4)**2));
    for (let i=0;i<ribs;i++) wire((i+.5)*2*Math.PI/ribs,...[5.2,4,2.5,1.1].map(r=>[r,front(r)]));
    for (let i=0;i<struts;i++) wire(i*2*Math.PI/struts,[5.3,1.7],[3.6,1.1],[1.4,.9]);
    // Rings tie the ribs together.
    for (const [r,y] of [[4.3,front(4.3)],[2.7,front(2.7)],[3.4,1.08]])
        k.tube(Array.from({length:arc+1},(_,i)=>{ const a=i*2*Math.PI/arc; return [r*Math.cos(a),y,up(r*Math.sin(a))]; }),.07,'metal',3);
    turned(k,[0,0,0],[[1.2,4.5],[1.15,4.75],[.8,4.95],[0,5]],'badge',4);
    turned(k,[0,0,0],[[0,4.4],[1.2,4.5]],'metal',4);
    k.moving({kind:'spin',pivot:[0,2.6,0],axis:[0,1,0],rate:1.6},()=>{
        turned(k,[0,0,0],[[0,1.7],[.95,1.7],[.95,2.9],[.75,3.4],[.4,3.7],[0,3.78]],41,4);
        // Each blade bows forward along its middle.
        for (let i=0;i<5;i++) {
            const row=s=>[[.8,.32,.45],[1.9,.48,.62],[3,.52,.64],[4,.44,.52],[4.75,.22,.26]].map(([r,w,p])=>{
                const a=i*Math.PI*.4+s*w+r*.06;
                return [r*Math.cos(a),2.55+s*p+(1-s*s)*.18,up(r*Math.sin(a))];
            });
            const [a,b,c]=[row(-1),row(0),row(1)];
            for (let j=1;j<5;j++) { k.sheet([a[j-1],b[j-1],b[j],a[j]],'blade'); k.sheet([b[j-1],c[j-1],c[j],b[j]],'blade'); }
        }
    });
}

// A fan with castors, a tilt knob, a vented motor, a domed cage of fine
// wire and cambered blades.
function fan(k) {
    for (let i=0;i<5;i++) k.at([0,0],i*72+18,()=>{
        k.tube([[.4,0,1.7],[3.2,0,1.6],[5.2,0,1.15],[5.9,0,.75]],[.55,.47,.4,.36],'metal',4);
        // A castor: a fork round a small wheel.
        k.box([5.5,-.35,.5],[6.2,.35,.8],134);
        k.tube([[5.85,-.28,.28],[5.85,.28,.28]],.45,134,4);
    });
    k.lathe([[1.1,1.1],[1.1,1.9],[.6,2.3],[.48,2.5],[.48,7.2],[.75,7.3],[.75,8],[.33,8.1],[.33,12.5]],b=>b===5 || b===4 ? 41 : 'metal',{sides:4,phase:.5});
    // The height lock on the collar.
    k.tube([[.7,0,7.65],[1.3,0,7.65]],[.15,.3],134,6);
    // The pole ends in a clamp behind the guard, tightened by a tilt knob.
    k.box([-.6,-.8,12],[.6,.6,13.3],134);
    k.tube([[.6,-.1,12.9],[1.05,-.1,12.9],[1.1,-.1,12.9],[1.4,-.1,12.9]],[.15,.15,.42,.42],134,8);
    tip(k,[0,14],9,()=>fanHead(k));
}

export default {
    name:'Pedestal fan',
    surface:(key,ink)=>key==='metal' ? (ink===232 ? 'chrome' : 'paint') : key==='blade' ? 'plastic' : key==='badge' ? 'glaze' : 'matte',
    // The gray model has a broader head and base on the same pole.
    build:(k,shape)=>shape==='broad' ? k.within(([x,y,z])=>[x*1.3,y*1.3,z>9.5 ? 13.2+(z-14)*1.27 : z*.79],()=>fan(k)) : fan(k),
};
