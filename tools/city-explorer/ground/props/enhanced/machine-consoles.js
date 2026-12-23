// Consoles and desks that people work at.
import {slope, quad, frame, up} from '../machines.js';
import {clip} from '../../shapes.js';
import {pick} from './surface.js';
import {slab, onFront, onSide, onBack, patch, plate, lights, mirror, FRONT, SIDE} from './machine-parts.js';

// A blue console: a wide hood with a bank of lights over a narrower plinth.
const banks={
    warm:{upper:['ybkrrbyk','bykryrkb','rbkrybky'],lower:'oyboyb'},
    cool:{upper:['cyokycyk','ykocykcy','cokyycko'],lower:'ybcyby'},
};
function hoodConsole(k,{bank}) {
    const {upper,lower}=banks[bank];
    slab(k,[-9.4,-8.4,0],[9.4,8,5.6],'plinth');
    onFront(k,8,()=>mirror(s=>{
        plate(k,[s*5.2-3,1],[s*5.2+3,7.6],.3,'door');
        patch(k,s*5.2-2.2,1.2,s*5.2+2.2,4,'shine',.36);
    }));
    onBack(k,-8.4,()=>plate(k,[-7,1],[7,7.6],.3,'vent'));
    mirror(s=>onSide(k,s,9.4,()=>patch(k,s>0 ? -7 : 1.4,.7,s>0 ? -1.4 : 7,4.6,'door',.1)));
    // The hood is one piece, with a dark line where it meets the plinth.
    k.prism([[-11.8,5.2],[11.2,5.2],[11.4,8],[4.2,11.8],[-5,12.4],[-11.8,8.6]],'x',-11.8,11.8,(band,j)=>j<0 ? 'cheek' : ['under','shell','shell','roof','roof','shell'][j]);
    onFront(k,11.3,()=>{
        [...lower].forEach((c,i)=>plate(k,[-10.4+i*3.55,9.3],[-7.6+i*3.55,12.2],.35,{y:'yellow',o:'orange',b:'blue',c:'pale'}[c]));
    });
    slope(k,[11.4,8],[4.2,11.8],n=>{
        plate(k,[-10.6,-n+.9],[10.6,n-.8],.2,'dark');
        lights(k,[-10,-n+1.3],[10,n-1.2],upper,{y:'yellow',r:'red',b:'blue',c:'pale',o:'orange',k:'panel'},.28,.66);
    });
}

// Two instrument bays on a cabinet of four drawers. Copies pick what is in each bay.
const bay={
    pads:k=>lights(k,[-4.6,-2.2],[4.4,3.9],['mpmpm','pmpmp','mpmpm','pmpmp'],{m:'pink',p:'violet'},.2,.72),
    meters:k=>{
        lights(k,[-4.7,.2],[4.5,3.9],['yrbry','rybyr'],{y:'yellow',r:'red',b:'blue'},.2,.6);
        quad(k,-4.4,-2.4,4.2,-.4,'pale',.2);
    },
    bars:k=>[['red',2.3],['red',.6],['yellow',-1.1],['blue',-2.8]].forEach(([ink,y])=>quad(k,-4.5,y,4.3,y+1.1,ink,.2)),
    traces:k=>lights(k,[-4.6,-2.6],[4.4,3.9],['bbbb ',' bbbb','yryry','ryryr'],{b:'blue',y:'yellow',r:'red'},.2,.6),
    globe:k=>k.within(([x,y,z])=>[x,y+.3,z],()=>k.lathe([[4,0],[3.9,up(.5)],[3.3,up(1.7)],[1.9,up(2.6)],[0,up(2.9)]],b=>b ? 'glass' : 'rim',{sides:5})),
    oval:k=>k.within(([x,y,z])=>[x,y+.3,z],()=>{
        k.lathe([[4.3,0],[4.1,up(.5)],[3.4,up(.5)],[3.3,up(.2)],[0,up(.2)]],b=>b<3 ? 'rim' : 'glass',{sides:5,squash:[1,.85]});
        for (let i=0;i<6;i++) quad(k,-2.2+i%3*1.7,i<3 ? .4 : -1.6,-1.2+i%3*1.7,i<3 ? 1.4 : -.6,i%2 ? 'yellow' : 'red',.3);
    }),
};
function twinConsole(k,{a,b}) {
    slab(k,[-11,-5.6,0],[11,4,8.6],'body');
    mirror(s=>k.prism([[-5.8,0],[4.6,0],[5.8,1.2],[5.8,8.8],[-5.4,13.4],[-5.8,13.2]],'x',Math.min(s*10.9,s*11.8),Math.max(s*10.9,s*11.8),(band,j)=>j<0 ? 'side' : 'trim'));
    onFront(k,4,()=>mirror(s=>{
        for (const [y,Y] of [[.9,6.4],[7.2,13.4]]) { plate(k,[s*5.5-5,y],[s*5.5+5,Y],1.3,'drawer'); patch(k,s*5.5-3.6,y/k.tall+.7,s*5.5+3.6,Y/k.tall-.7,'inset',1.36); }
    }));
    k.prism([[-5.6,8.4],[5.7,8.4],[5.7,8.9],[-5.4,13.3],[-5.6,13.3]],'x',-10.9,10.9,(band,j)=>j===2 ? 'trim' : 'body');
    slope(k,[5.7,8.9],[-5.4,13.3],n=>[[a,-5.4],[b,5.4]].forEach(([name,x])=>k.within(([u,v,w])=>[u+x,v,w],()=>{
        if (name!=='hatch') {
            quad(k,-4.9,-n+.9,4.9,n-.7,name==='globe' ? 'inset' : 'dark',.12);
            bay[name](k);
            if (name==='pads' || name==='meters') { quad(k,-4.4,-5.4,-.2,-3.2,'red',.2); quad(k,.6,-5.4,4.2,-3.2,'red',.2); }
            return;
        }
        // An open bay: a rust-red well with a dish on its raised lid.
        quad(k,-4.9,-n+.9,4.9,n-.7,'well',.12);
        k.prism([[-1,0],[n-.7,0],[n-.7,up(2.6)],[-1,up(3.2)]],'x',-5,5,'lid');
        k.within(([u,v,w])=>[u,v+n*.38,w+up(3)],()=>k.lathe([[3.6,0],[3.4,up(.5)],[2.6,up(.5)],[0,up(.15)]],b=>b<2 ? 'rim' : 'glass',{sides:5,squash:[1.1,.7]}));
    })));
}

// A wooden stand with a tilted screen and a row of keys.
function kiosk(k) {
    k.prism([[-8.2,0],[8.2,0],[8.2,6.4],[-2.4,12.6],[-3.2,12.9],[-8.2,12.9]],'x',-5.8,5.8,(band,j)=>j===2 ? 'face' : j===3 || j===4 ? 'top' : 'wood');
    slope(k,[8.2,6.4],[-2.4,12.6],n=>{
        frame(k,5.4,n-.3,.4,.8,.5,'top');
        quad(k,-4.4,-n+3.4,4.4,n-1.3,'screen',.16);
        for (const [y,x] of [[3.6,2.6],[1.6,3.4],[-.4,1.8]]) quad(k,-3.4,y,x-1,y+.7,'text',.24);
        lights(k,[-4.4,-n+1.1],[4.4,-n+3],['owoywo'],{o:'orange',w:'white',y:'yellow'},.3,.7);
    });
}

// A curved booth of orange panels round a blue counter with two domes, and a
// screen that hangs over the back.
function booth(k,{flip}) {
    const m=flip ? -1 : 1, X=(a,b)=>[Math.min(m*a,m*b),Math.max(m*a,m*b)];
    const block=(a,y,z,b,Y,Z,ink)=>{ const [x,x2]=X(a,b); slab(k,[x,y,z],[x2,Y,Z],ink); };
    block(-10.2,-7,0,10.2,6.6,6.4,'blue');
    // One arm steps down to a lamp; the other runs level.
    { const [x,x2]=X(-11.8,-9.4); k.prism([[-7.8,0],[7.8,0],[7.8,6.2],[4.6,8.2],[2,8.2],[2,12.4],[-7.8,12.4]].slice(0,5).concat([[-7.8,8.2]]),'x',x,x2,'orange'); }
    block(-11.8,-7.8,8.2,-3.4,.6,12.4,'orange'); block(-11.2,.6,8.4,-4,1,11.8,'shade');
    { const [x,x2]=X(9.4,11.8); k.prism([[-7.8,0],[7.8,0],[7.8,6.6],[5.2,10],[-7.8,10.4]],'x',x,x2,'orange'); }
    block(-9.4,-7.8,0,9.4,-6.4,10,'orange');
    block(-9.4,-6.4,6.4,9.4,-6,9.6,'blue');
    { const [x,x2]=X(-11.4,-8.2); k.prism([[4,6.4],[7.9,6.4],[7.9,7],[4.6,8.7],[4,8.7]],'x',x,x2,'lamp'); }
    onFront(k,6.6,()=>{
        plate(k,[-9.4,.8],[9.4,9.8],.4,'panel');
        for (let i=0;i<3;i++) { const [x,x2]=X(-8.4+i*2.4,-7+i*2.4); plate(k,[x,1.6],[x2,9],.6,'blue'); }
        const [x,x2]=X(1.2,8.4); plate(k,[x,2.6],[x2,8.2],.7,'orange'); quad(k,x+.6,3.2,x2-.6,7.6,'screen',.8);
    });
    for (const [x,y,r] of [[2.4,-2.6,2.6],[1.6,2.6,1.9]]) k.lathe([[r*1.25,6.4],[r*1.25,6.8],[r,7],[r*.8,8.3],[r*.4,8.9],[0,9]],b=>b<2 ? 'rim' : 'dome',{at:[m*x,y],sides:4});
    // The hanging screen, on a post at the back.
    block(4.8,-7.4,10,6.2,-6.2,13,'shade');
    k.prism([[-7.6,14.4],[-6.8,14.9],[3,12.9],[2.6,12.3],[-6.4,14]],'x',...X(-1.6,9.6),(band,j)=>j===1 ? 'board' : 'shade');
}

// A white bench with an open blue knee space, a keypad and a small monitor.
function labDesk(k) {
    slab(k,[-9.8,-9.6,7.6],[9.8,9.6,8.7],'white');
    slab(k,[-9.8,-9.6,0],[9.8,9.6,.8],'white');
    slab(k,[-9.8,-9.6,.8],[9.8,-8.4,7.6],'white');
    slab(k,[-9.8,-8.4,.8],[-8.6,9.6,7.6],'white');
    slab(k,[8.4,-8.4,.8],[9.8,9.6,7.6],'white');
    onFront(k,-8.4,()=>patch(k,-8.6,.8,8.4,7.6,'blue',.05));
    k.face([[-8.6,-8.4,.86],[8.4,-8.4,.86],[8.4,9.4,.86],[-8.6,9.4,.86]],[0,0,0],'blue');
    onSide(k,1,9.8,()=>{ plate(k,[-8.4,1.8],[8.4,11.8],.25,'dark'); patch(k,-.5,1.1,.5,7.2,'white',.4); });
    k.prism([[2,8.7],[9,8.7],[9,9.1],[2,10.2]],'x',-8,1.6,'white');
    slope(k,[9,9.1],[2,10.2],n=>{ quad(k,-7.4,-n+.7,1,n-.7,'dark',.1); lights(k,[-7.2,-n+.9],[.8,n-.9],['mvmvm','vmvmv','mvmvm'],{m:'pink',v:'violet'},.18,.66); });
    // Monitor on a short stand, tilted back.
    k.box([2.6,-6.4,8.7],[7,-3.4,9.3],'white');
    k.prism([[-6,9.2],[-3.2,9.2],[-4.4,14],[-6.4,14]],'x',-.4,9.2,'white');
    slope(k,[-3.2,9.2],[-4.4,14],n=>{ quad(k,.6,-n+.9,8.1,n-.8,'dark',.1); lights(k,[.8,-n+1.1],[7.9,n-1],['mm v','vmmm','m vm','mmv '],{m:'pink',v:'violet'},.18,.84); });
}

// A side cabinet with a flask on it, and a keypad on a shelf that sticks out.
function flaskDesk(k) {
    slab(k,[-1,-7.6,0],[11.6,7.6,7.6],'white');
    k.box([-1.2,-7.8,7.6],[11.8,7.8,8.6],'white',.2);
    k.face([[-.4,-7,8.64],[11,-7,8.64],[11,7,8.64],[-.4,7,8.64]],[5,0,0],'top');
    slab(k,[-11.6,-7.8,0],[-1,7.4,.7],'white'); slab(k,[-11.6,-7.8,.7],[-1,-6.6,7.6],'white');
    k.face([[-11,-6.6,.76],[-1,-6.6,.76],[-1,6.8,.76],[-11,6.8,.76]],[-6,0,0],'blue');
    onFront(k,-6.6,()=>patch(k,-11,.7,-1,7.6,'blue',.05));
    onFront(k,7.6,()=>plate(k,[.4,1.2],[10.4,11.4],.3,'white'));
    onSide(k,1,11.6,()=>patch(k,-6.6,.8,6.6,7,'dark',.08));
    k.prism([[-7.8,7.6],[7.8,7.6],[7.8,8.2],[-4,10],[-7.8,10]],'x',-11.8,-1.4,'white');
    slope(k,[7.8,8.2],[-4,10],n=>{ quad(k,-11,-n+1.2,-2.2,n-4,'dark',.1); lights(k,[-10.7,-n+1.5],[-2.5,n-4.3],['mvmvm','vmvmv','mvmvm','vmvmv'],{m:'pink',v:'violet'},.18,.66); quad(k,-10.4,n-3,-2.8,n-1,'rust',.12); });
    k.lathe([[3.4,8.6],[3.5,9],[2.8,10.4],[1.3,12.6],[1.1,14.4],[1.4,14.7],[0,14.7]],'flask',{at:[4,-.6],sides:6});
}

// A control desk in three facets that wraps round its operator. The shape is a
// row of upright slices carried along the desk's back edge and joined up. One
// map repeats the middle tile, so `part` draws a single tile of the desk, cut
// where its neighbors take over.
const middle=points=>[0,1,2].map(i=>points.reduce((n,p)=>n+p[i],0)/points.length);
function wrapConsole(k,{part}) {
    const put=(points,inside,ink)=>{
        if (part===undefined) return k.face(points,inside,ink);
        const from=24*part-12, shift=([x,y,z])=>[x-24*part,y,z];
        const poly=clip(points,0,from,1);
        const kept=poly.length ? clip(poly,0,from+24,-1) : poly;
        if (kept.length>2) k.face(kept.map(shift),shift(inside),ink);
    };
    const path=[[[-23.6,11.4],[.707,.707]],[[-12.2,.6],[.414,1]],[[12.2,.6],[-.414,1]],[[23.6,11.4],[-.707,.707]]];
    const sweep=(line,ink)=>{
        const rings=path.map(([[x,y],[a,b]])=>line.map(([d,z])=>[x+a*d,y+b*d,z])), pick=typeof ink==='function' ? ink : ()=>ink;
        for (let i=1;i<rings.length;i++) line.forEach((_,j)=>{
            const n=(j+1)%line.length;
            put([rings[i-1][j],rings[i-1][n],rings[i][n],rings[i][j]],middle([...rings[i-1],...rings[i]]),pick(i-1,j));
        });
        put(rings[0],middle(rings[1]),pick(0,-1));
        put(rings.at(-1),middle(rings.at(-2)),pick(0,-1));
    };
    sweep([[0,0],[2.4,0],[2.4,8],[0,8]],'case');
    sweep([[0,8],[6.4,8],[6.4,10.8],[4.4,15],[3,16.4],[0,16.4]],(band,j)=>j===2 ? 'face' : j===3 || j===4 ? 'roof' : 'case');
    sweep([[2,6.2],[11.4,6.6],[11.8,7.4],[11.4,8.2],[6,9.4],[2,9.4]],(band,j)=>j===3 ? 'dark' : j===1 || j===2 ? 'rust' : 'case');
    sweep([[2,0],[9.6,0],[9.6,1],[5,2.2],[2,5]],'plate');
    // Lights lie on each facet: u runs along it, t up the slope from d,z to D,Z.
    const facet=(i,[d,z],[D,Z],draw)=>{
        const [[p,a],[q,b]]=[path[i],path[i+1]], mix=(s,t)=>(1-s)*t[0]+s*t[1];
        const n=Math.hypot(D-d,(Z-z)*k.tall);
        draw((u,t,U,T,ink,h=.12)=>{
            const point=([u,t,h])=>{
                const e=d+(D-d)*t+h*(Z-z)*k.tall/n;
                return [mix(u,[p[0]+a[0]*e,q[0]+b[0]*e]),mix(u,[p[1]+a[1]*e,q[1]+b[1]*e]),z+(Z-z)*t+h*(d-D)/n/k.tall];
            };
            put([[u,t,h],[U,t,h],[U,T,h],[u,T,h]].map(point),point([(u+U)/2,(t+T)/2,-3]),ink);
        });
    };
    for (let i=0;i<3;i++) {
        const n=[6,11,6][i];
        facet(i,[11.4,8.2],[6,9.4],cell=>{ for (let j=0;j<n;j++) { cell((j+.2)/n,.12,(j+.8)/n,.46,['blue','yellow'][(i+j)%2]); cell((j+.2)/n,.56,(j+.8)/n,.9,['red','white','yellow'][(i+j)%3]); } });
        facet(i,[6.4,10.8],[4.4,15],cell=>[[.08,.46],[.54,.92]].forEach(([u,U],m)=>{
            cell(u,.14,U,.86,'dark');
            const kind=(i+m)%3, c=kind ? 5 : 4;
            for (let j=0;j<c;j++) { const w=(U-u)/c; if (kind===1) cell(u+w*(j+.25),.24,u+w*(j+.75),.76,'blue',.2); else [.24,.56].forEach(t=>cell(u+w*(j+.2),t,u+w*(j+.8),t+.2,kind ? 'yellow' : 'red',.2)); }
        }));
    }
}

const hood={plinth:105,door:100,shine:110,vent:70,cheek:100,shell:100,under:14,roof:39,dark:208,panel:14,yellow:158,red:217,blue:7,pale:110,orange:213};
const twin={body:233,trim:232,side:138,drawer:233,inset:123,dark:208,pink:190,violet:106,red:216,yellow:158,blue:9,pale:98,rim:97,glass:17,well:165,lid:123};
const wood={wood:173,top:172,face:180,screen:227,text:24,orange:214,white:230,yellow:158};
const desks={white:233,dark:135,blue:101,pink:191,violet:106,rust:89,top:78,flask:17};
const wrap={case:235,face:24,roof:238,rust:162,dark:208,plate:24,red:216,yellow:158,blue:9,white:230};
const glassy=Object.fromEntries('yellow red blue pale orange pink violet white screen shine'.split(' ').map(n=>[n,'glass']));

const left={at:[12,12],yaw:SIDE}, front={at:[12,12],yaw:FRONT}, half={at:[5.9,12],yaw:SIDE}, near={at:[12,5.9],yaw:FRONT};
const one=(tag,pose,rest)=>({cells:{[tag]:[0,0,0]},...pose,...rest});
export default [
    {
        name:'Hooded console',placed:204,
        copies:[
            ...['03F164','05F78'].map(t=>one(t,left,{shape:{bank:'warm'}})), one('33F5',{...left,at:[12,12,4]},{shape:{bank:'warm'}}),
            one('03F165',front,{shape:{bank:'warm'}}), one('33F6',{...front,at:[12,12,4]},{shape:{bank:'warm'}}),
            one('11F198',left,{shape:{bank:'cool'}}), one('11F199',front,{shape:{bank:'cool'}}),
        ],
        look:hood,surface:pick({...glassy,dark:'matte',panel:'matte',under:'matte',vent:'matte'},'paint'),build:hoodConsole,
    },
    {
        name:'Twin bay console',placed:98,
        copies:[
            one('11F202',half,{shape:{a:'pads',b:'hatch'}}), one('11F203',near,{shape:{a:'pads',b:'hatch'}}),
            one('11F204',near,{shape:{a:'pads',b:'globe'}}), one('11F205',half,{shape:{a:'pads',b:'globe'}}),
            ...['11F213','33F7'].map(t=>one(t,half,{shape:{a:'meters',b:'hatch'}})), ...['11F214','33F8'].map(t=>one(t,near,{shape:{a:'meters',b:'hatch'}})),
            ...['11F215','33F9'].map(t=>one(t,near,{shape:{a:'traces',b:'oval'}})), ...['11F216','33F10'].map(t=>one(t,half,{shape:{a:'bars',b:'globe'}})),
        ],
        look:twin,surface:pick({pink:'glass',violet:'glass',red:'glass',yellow:'glass',blue:'glass',pale:'glass',glass:'glaze',rim:'steel',dark:'matte',well:'matte'},'paint'),build:twinConsole,
    },
    {
        name:'Wooden kiosk',placed:67,
        copies:[one('02F134',{at:[8.4,12],yaw:SIDE}),one('02F135',{at:[12,8.4],yaw:FRONT}),one('03F148',{at:[11,9.4],yaw:FRONT})],
        look:wood,surface:pick({...glassy,wood:'wood',top:'wood',face:'wood'},'wood'),build:kiosk,
    },
    {
        name:'Orange control booth',placed:97,
        copies:[
            one('02F205',{at:[12,8],yaw:FRONT},{shape:{}}), one('05F68',{at:[12,8],yaw:FRONT},{shape:{}}),
            one('02F206',{at:[8,12],yaw:SIDE},{shape:{flip:true}}), one('03F136',{at:[8,12],yaw:SIDE},{shape:{flip:true}}),
        ],
        look:{orange:162,blue:102,panel:98,shade:205,board:123,lamp:230,screen:164,rim:221,dome:24},
        surface:pick({screen:'glass',lamp:'glass',dome:'chrome',rim:'steel',board:'steel'},'paint'),build:booth,
    },
    {
        name:'Lab monitor desk',placed:53,
        copies:[one('03F166',{at:[10,10],yaw:FRONT})],
        look:desks,surface:pick({pink:'glass',violet:'glass',dark:'matte'},'paint'),build:labDesk,
    },
    {
        name:'Lab flask desk',placed:76,
        copies:['03F167','04F206','05F65'].map(t=>one(t,{at:[12,8],yaw:FRONT})),
        look:desks,surface:pick({pink:'glass',violet:'glass',dark:'matte',flask:'glaze',top:'plastic'},'paint'),build:flaskDesk,
    },
    {
        name:'Wraparound control desk',placed:21,
        copies:[
            {cells:{'19F11':[0,0,0],'19F9':[1,0,0],'19F10':[2,0,0]},at:[36,.4],yaw:FRONT,shape:{}},
            ...['20F11','20F9','20F10'].map((t,i)=>one(t,{at:[12,.4],yaw:FRONT},{shape:{part:i-1},look:{...wrap,case:234,face:123,roof:25,plate:97}})),
        ],
        look:wrap,surface:pick({red:'glass',yellow:'glass',blue:'glass',white:'glass',dark:'matte',plate:'steel'},'paint'),build:wrapConsole,
    },
];
