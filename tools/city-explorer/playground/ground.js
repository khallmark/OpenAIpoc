import {world,trace,spans,random,impactAt,stageFalls,weapons,suits,sample,RISE} from '../ground/battle.js';
import {mix,projection} from './shot.js';
import {controls} from './controls.js';

const alienArms = ['disruptor','devastator','dimension'];
const clear = (w,x,y,z) => w.alive(x,y,z,0)!==undefined && w.alive(x,y,z,3)===undefined;

export function groundShot(map,vertices,alien,id,at,aim,muzzle) {
    const w=world(map), [x,y,z]=at.map((n,i)=>Math.floor(n/(i===2?20:24)));
    if (!clear(w,x,y,z) || at[2]!==z*20+2) throw Error('Place feet on an open floor tile.');
    if (aim.some((n,i)=>n<0 || n>=map.size[i]*(i===2?20:24))) throw Error('Aim inside the map.');
    const gun=weapons[id], eye=[at[0],at[1],at[2]+9];
    const yaw=Math.atan2(aim[1]-eye[1],aim[0]-eye[0]), c=Math.cos(yaw), s=Math.sin(yaw);
    const [ahead,right,height]=muzzle ?? [9,0,9];
    const from=[at[0]+ahead*c-right*s,at[1]+ahead*s+right*c,at[2]+height];
    if (trace(w,eye,from).part!==null) throw Error('No room for the barrel. Move back from cover.');
    // Extend just past a picked plane: trace detects a wall on a cell transition.
    const hit=trace(w,from,mix(from,aim,1.000001));
    const to=hit.part===null ? aim : hit.point;
    hit.point=to;
    const distance=Math.hypot(from[0]-to[0],from[1]-to[1],(from[2]-to[2])*RISE);
    const fire=.35, impact=fire+(gun.speed ? distance/gun.speed : .02);
    const unit={at:eye,suit:suits[1],weapon:id,aims:[{t:0,until:impact+.3,to:aim,weapon:id}]};
    const tl={units:[unit],shots:[{unit:0,weapon:id,fire,impact,from,to}],blasts:[],debris:[],
        removals:[],particles:[],lights:[],scorch:[],hits:[]};
    impactAt(tl,w,gun,id,impact,hit,random(7),()=>[.5,.48,.44],spans(w),new Set(),{z});
    tl.removals.sort((a,b)=>a.t-b.t);
    tl.particles.sort((a,b)=>a.t-b.t);
    unit.falls=stageFalls(unit,w,map.batches,vertices,new Map(tl.removals.map(r=>[r.part,r.t])));
    return {from,to,fire,impact,color:gun.color,radius:gun.radius??0,duration:impact+5.5,
        hit:hit.part===null?'Point':['Floor','Wall','Wall','Feature'][w.parts[hit.part].kind],
        result:`${tl.removals.length} ${tl.removals.length===1?'part':'parts'} lost`,
        frame(t,cut) {
            const fx=sample(tl,t,cut);
            fx.units[0].alien=alien;
            return fx;
        }};
}

export function mountGround({canvas,camera,getMap,getUnits,getVertices,draw,enter}) {
    const feet=()=>(camera.level-1)*20+2;
    function view() {
        const [w,h,d]=getMap().size;
        return projection([w*12,h*12,d*10],camera.yaw,camera.pitch,camera.zoom*Math.SQRT2,
            Math.sqrt(8/3),camera.x,camera.y);
    }
    return controls({canvas,enter,exit:()=>{camera.fx=null;draw()},
        shooters:{agent:'X-COM agent',alien:'Alien · Anthropod'},
        weapons:kind => (kind==='alien'?alienArms:['plasma','launcher','autocannon','sniper','lawpistol','m4000','toxigun'])
            .map(id=>[id,weapons[id].name]),
        initial() {
            const w=world(getMap()), z=camera.level-1;
            const open=w.parts.filter(p=>p.z===z && !p.kind && clear(w,p.x,p.y,z));
            const score=p=>Math.hypot(p.x-w.W/2,p.y-w.H/2);
            const p=open.sort((a,b)=>score(a)-score(b))[0];
            if (!p) throw Error('No open tiles. Choose another floor.');
            const x=p.x*24+12,y=p.y*24+12;
            const target=w.parts.filter(q=>q.z===z && q.kind && Math.hypot(q.center[0]-x,q.center[1]-y)>60 && Math.hypot(q.center[0]-x,q.center[1]-y)<115)
                .sort((a,b)=>Math.abs(a.center[0]-x+a.center[1]-y)-Math.abs(b.center[0]-x+b.center[1]-y))[0];
            return [[x,y,feet()],target?.center ?? [x+(x>w.W*12?-48:48),y,feet()+8]];
        },
        screen:p=>view().screen(p),
        focus(a,b) {
            const [u0,v0]=view().screen(a), [u1,v1]=view().screen(b);
            const phone=matchMedia('(max-width:680px)').matches;
            camera.zoom=Math.min(6,canvas.clientWidth*.54/(Math.abs(u1-u0)/camera.zoom+30),
                canvas.clientHeight*(phone?.32:.58)/(Math.abs(v1-v0)/camera.zoom+32));
            const [u,v]=view().screen(mix(a,b,.5));
            camera.x+=(phone?0:Math.min(135,canvas.clientWidth*.12))-u;
            camera.y-=(phone?canvas.clientHeight*.17:0)+v;
            draw();
        },
        pick(u,v,place) {
            const {plane}=view();
            if (place) return plane(u,v,feet());
            const hit=trace(world(getMap()),plane(u,v,feet()+17.99),plane(u,v,feet()-2.01));
            return hit.part===null ? plane(u,v,feet()) : hit.point.map(n=>Math.max(0,n));
        },
        prepare(kind,id,at,aim) {
            if (at[2]!==feet()) throw Error(`Floor ${camera.level} has feet at Z ${feet()}.`);
            const units=getUnits();
            if (kind==='alien' && !units) throw Object.assign(Error('The alien model has not loaded yet.'),{waiting:true});
            if (kind==='alien' && !units.on) throw Error('Enable New models to place an alien.');
            const shot=groundShot(getMap(),getVertices(),kind==='alien',id,at,aim,units?.on?units.muzzles[id]:null);
            return {...shot,render(t) {
                camera.fx=shot.frame(t,[camera.solo?feet()-2:-Infinity,feet()+18]);
                draw();
            }};
        }
    });
}
