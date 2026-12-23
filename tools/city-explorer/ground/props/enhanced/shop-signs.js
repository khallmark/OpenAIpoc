// The four big signs that hang over the shops. Each covers several cells, so
// they are drawn in map units from the corner of the first cell. The backs are
// guesses: plain, with the frame carried round.
import {circle} from './parts.js';
import {blob} from './shop-goods.js';
import {bars, lettering} from './shop-letters.js';

const T=1.633;
// The inner side of a dished rim: rings that face the point `front`.
const dish=(k,rings,front,ink)=>{
    for (let i=1;i<rings.length;i++) rings[i].forEach((p,j)=>{
        const n=(j+1)%rings[i].length, ring=[rings[i-1][j],rings[i-1][n],rings[i][n],p], mid=[0,1,2].map(a=>ring.reduce((t,q)=>t+q[a],0)/4);
        k.face(ring,mid.map((v,a)=>2*v-front[a]),ink(i-1));
    });
};
// The front faces +y, or +x when turned. v is a true length above z=0.
const south=y=>([u,v,d])=>[u,y+d,v/T], east=x=>([u,v,d])=>[x+d,48-u,v/T];

// A neon V behind a name board, with a fountain in it. The board's letters are
// too small to read in the sprite; the first is an F.
function fountainSign(k) {
    k.prism([[9.5,36],[42.5,36],[27,7.5],[25,7.5]],'y',8.6,10.8,'panel');
    const v=[[[9.4,33.6*T],[26,5*T],[42.6,33.6*T]]];
    bars(k,v,{to:south(8.2),t:2.7,depth:4,ink:'neon',side:'brass'});
    bars(k,[[[11.9,35*T],[26,10.6*T],[40.1,35*T]]],{to:south(10.8),t:.8,depth:.7,ink:'blue',side:'blue'});
    for (const [e,z,Z,ink] of [[0,35.4,36.6,'blue'],[1,36.6,38.2,'panel'],[.3,38.2,39.7,'blue']]) k.box([8.6+e,7.6+e,z],[43.4-e,12.6-e,Z],ink,.25);
    // The jet and its falling arcs.
    const face=south(10.8), jet=(path,t)=>bars(k,[path.map(([u,z])=>[u,z*T])],{to:face,t,depth:.8,ink:'jet',side:'drop'});
    jet([[26,22],[26,34]],1.3);
    for (const s of [-1,1]) {
        jet([[26,33.4],[26+s*3.6,33],[26+s*6,30.6],[26+s*6.9,27.2],[26+s*6.2,24.6]],1);
        jet([[26,30.6],[26+s*2.2,30.2],[26+s*3.2,28.2],[26+s*3.4,25.6]],.8);
    }
    // The board, wider at the top.
    const board=[[3,21.5],[47,21.5],[43.6,15.7],[6.4,15.7]];
    k.prism(board,'y',7.4,13,'brass');
    k.prism([[4.6,20.8],[45.4,20.8],[42.8,16.4],[7.2,16.4]],'y',13,13.3,'board');
    bars(k,[[...board,board[0]].map(([u,z])=>[u<25 ? u+.7 : u-.7,(z>18 ? z-.4 : z+.4)*T])],{to:south(13),t:1.3,depth:.9,ink:'neon',side:'brass'});
    lettering(k,'FOUNTAINS',{to:([u,v,d])=>[8.4+u,13.3+d,17+v/T],width:33.2,height:5.6,t:.85,depth:.5,ink:'glow',side:'blue'});
}

// A dished disc behind two lines of steel letters.
function gunSign(k) {
    const at=[24,20.3], turn=(r,x)=>circle(40,a=>[x,at[0]+r*Math.cos(a),at[1]+r*Math.sin(a)/T]);
    k.loft([turn(19.6,6.4),turn(21.6,7),turn(22.2,8.4),turn(21.8,10),turn(20.4,10.8)],'rim',{caps:false});
    dish(k,[turn(20.4,10.8),turn(19.4,10.4),turn(18.4,9.7),turn(17.6,9.5)],[40,...at],band=>band<2 ? 'red' : 'disc');
    k.face(turn(19.6,6.4),[20,...at],'back');
    k.face(turn(17.6,9.5),[0,...at],'disc');
    bars(k,[[[24-15.5,31.4*T],[24-9,33*T],[24,33.6*T],[24+9,33*T],[24+15.5,31.4*T]]],{to:east(9.5),t:1,depth:.8,ink:'blue',side:'blue'});
    for (const [text,z] of [['GUNS GUNS',23.2],['MORE GUNS',10.4]]) {
        // Struts hold each line clear of the disc.
        for (const u of [12,24,36]) k.prism([[9.4,47.4-u],[13,47.4-u],[13,48.6-u],[9.4,48.6-u]],'z',z+1.4,z+3.4,'back');
        lettering(k,text,{to:([u,v,d])=>[12.6+d,47.4-u,z+(v+u*.055)/T],width:46.8,height:10.4,t:1.5,gap:.9,depth:2.2,ink:'steel',side:'bronze'});
    }
}

// A slab with a drum through it. Glass on the drum's face covers radio valves
// over a red glow.
function electricalSign(k) {
    k.box([7,7.6,1.4],[42,13.4,36.6],'edge');
    k.face([[7.6,13.45,1.9],[41.6,13.45,1.9],[41.6,13.45,36.3],[7.6,13.45,36.3]],[24,0,20],'pink');
    k.face([[7.6,7.55,1.9],[41.6,7.55,1.9],[41.6,7.55,36.3],[7.6,7.55,36.3]],[24,20,20],'pink');
    // A rounded pillar on one side and a sloping hood along the top.
    k.prism([[1,8],[1,12],[2.4,14],[6,14.4],[8,13.6],[8,7.4],[3,7]],'z',1.2,37,'steel');
    k.loft([[0,0],[-.7,.7],[-.7,1.5],[2,2.7]].map(([e,z])=>[[1+e,7+e],[42.6-e,7+e],[42.6-e,14.2-e],[1+e,14.2-e]].map(([x,y])=>[x,y,36.9+z])),'steel');
    const at=[31,25.6], turn=(r,y)=>circle(40,a=>[at[0]+r*Math.cos(a),y,at[1]+r*Math.sin(a)/T]);
    k.loft([turn(13.6,4.4),turn(14.6,5.4),turn(14.6,16.4),turn(15.4,16.8),turn(15.4,18.2),turn(14.2,18.6)],band=>band===0 ? 'red' : band<2 ? 'bronze' : 'blue',{caps:false});
    dish(k,[turn(14.2,18.6),turn(13.6,17.6),turn(13.6,16.6)],[at[0],40,at[1]],()=>'blue');
    k.face(turn(13.6,4.4),[at[0],20,at[1]],'dark');
    k.face(turn(13.6,16.6),[at[0],0,at[1]],'dark');
    // The glow is a low segment of the dial.
    const low=Array.from({length:13},(_,i)=>{ const a=(207+i*10.5)*Math.PI/180; return [at[0]+13.5*Math.cos(a),16.8,at[1]+13.5*Math.sin(a)/T]; });
    k.face(low,[at[0],0,at[1]],'red');
    for (const [x,z,Z,r] of [[-10.6,-3.4,2.4,1.2],[-7.2,-4.6,5.4,1.5],[-3.4,-5.4,3,1.3],[0,-5.6,6.6,1.5],[3.6,-5.4,2.6,1.2]])
        k.lathe([[r,at[1]+z],[r,at[1]+Z-.7],[r*.6,at[1]+Z],[0,at[1]+Z+.2]],'valve',{at:[at[0]+x,16.9],sides:4});
    k.lathe([[1,at[1]-4.8],[1,at[1]-.6],[1.5,at[1]+.4],[3,at[1]+2.4],[3.2,at[1]+3.8],[2.3,at[1]+5.4],[0,at[1]+6.1]],band=>band<2 ? 'valve' : 'glow',{at:[at[0]+7.2,16.4],sides:6,squash:[1,.6]});
    // The name climbs across the foot of the panel.
    lettering(k,'Electrical',{to:([u,v,d])=>[8.8+u,13.5+d,3.4+(v+u*.24)/T],width:32.4,height:12.4,t:1.25,gap:1.2,depth:1.6,ink:'neon',side:'olive'});
}

// Letters that grow along the edge of a curved shelf, and a dummy's head in a
// tilted hat.
const bow=y=>{ const t=(y-1)/73; return 3+17.5*Math.sin(Math.PI*Math.min(1,Math.max(0,t)))**.8; };
function gladRagsSign(k) {
    const rim=[...Array.from({length:19},(_,i)=>{ const y=1+i*73/18; return [bow(y),y]; }),[.6,74],[.6,1]];
    const ring=(e,z)=>rim.map(([x,y],i)=>[Math.max(.4,i<19 ? x-e : x),37.5+(y-37.5)*(1-e/37),z]);
    k.loft([ring(1.4,.3),ring(0,.9),ring(0,2.7),ring(.7,3.2)],'blue',{caps:false});
    const crown=ring(.7,3.2), base=ring(1.4,.3);
    for (let i=1;i<19;i++) for (const [r,ink,inside] of [[crown,'pink',0],[base,'blue',9]]) {
        const back=p=>[.4,p[1],p[2]];
        k.face([r[i-1],r[i],back(r[i]),back(r[i-1])],[5,r[i][1],inside],ink);
    }
    const spot=y=>{
        const a=Math.atan2(bow(y+1)-bow(y-1),2), c=Math.cos(a), s=Math.sin(a), x=bow(y)-3.4;
        // Across runs toward y=0, out follows the edge.
        return ([u,v,d])=>[x-s*u+c*d,y-c*u-s*d,3.2+v/T];
    };
    // Letters sit at even steps along the curve, not along y.
    const path=[69.5]; for (let y=69.5;y>3;y-=.25) path.push(path.at(-1)-.25);
    const run=[0]; for (let i=1;i<path.length;i++) run.push(run[i-1]+Math.hypot(.25,bow(path[i])-bow(path[i-1])));
    const y=u=>path[Math.max(0,run.findIndex(r=>r>=u))];
    lettering(k,'GLAD RAGS',{width:run.at(-1),height:14,gap:1.3,t:1.5,depth:1.7,ink:'neon',side:'bronze',each:u=>({to:spot(y(u)),tall:1+.42*u/run.at(-1)})});

    k.lathe([[2.6,3],[2.3,4],[1.8,5.4],[1.7,10.6]],'blue',{at:[7.2,38],sides:6});
    k.within(([u,v,w])=>[7.7+u,38+v,13.5+w],()=>{
        // Faces the street, chin down, with goggles and a red cheek at the back.
        blob(k,[0,0,0],[5.2,5.8,3.9],'head',18,10);
        blob(k,[3.7,-.1,-.9],[2,.8,.8],'head',8,5);
        blob(k,[1.6,0,-2.4],[3.1,3.2,1.7],'head',12,6);
        for (const s of [-1,1]) k.within(([a,b,c])=>[4.1+a,s*2.4+b,.7+c],()=>k.lathe([[2,-.2],[2.1,.1],[1.5,.3],[0,.4]].map(([r,h])=>[r,h]),'lens',{sides:5,squash:[.5,.9]}));
        for (const s of [-1,1]) blob(k,[-.4,s*5.3,-.8],[1.7,.9,1.5],'hair',8,5);
        blob(k,[-2.6,0,-1.2],[3.4,4.7,2.7],'hair',12,6);
        k.within(([a,b,c])=>[a,b,c+2.3+.06*a-.12*b],()=>
            k.lathe([[0,.2],[7,0],[8.6,.1],[8.7,.4],[7,.65],[5,1],[4.6,2],[4,3],[2.6,3.6],[0,3.7]],band=>band===4 ? 'band' : 'hat',{sides:12,squash:[.86,1]}));
    });
}

const sign={neon:96,brass:117,blue:199,panel:98,board:105,glow:110,jet:117,drop:216,rim:173,red:216,disc:207,back:66,steel:102,bronze:117,
    edge:199,pink:186,dark:66,valve:171,olive:140,head:103,hair:88,hat:98,band:102,lens:207};
const surface=key=>({neon:'glaze',glow:'glaze',brass:'gold',steel:'steel',rim:'wood',bronze:'wood',valve:'steel',lens:'glass',hair:'matte',back:'matte',dark:'matte'})[key] ?? 'paint';
const hung=(name,placed,cells,build,look={})=>({name,placed,copies:[{cells,at:[0,0,0]}],look:{...sign,...look},surface,build});

export default [
    hung('Fountain mall sign',7,{'12F28':[0,0,0],'12F29':[1,0,0],'12F27':[0,0,1],'12F26':[1,0,1]},fountainSign),
    hung('Gun shop sign',5,{'12F33':[0,0,0],'12F32':[0,1,0],'12F31':[0,0,1],'12F30':[0,1,1]},gunSign),
    hung('Electrical shop sign',4,{'12F36':[0,0,0],'12F37':[1,0,0],'12F34':[0,0,1],'12F35':[1,0,1]},electricalSign),
    hung('Glad Rags sign',9,{'12F41':[0,0,0],'12F40':[0,1,0],'12F39':[0,2,0],'12F38':[0,3,0]},gladRagsSign),
];
