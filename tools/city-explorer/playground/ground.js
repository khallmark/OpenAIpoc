import {world,trace,collapse,random,impactAt,floorUnder,stageFalls,suits,sample,unitAt,RISE} from '../ground/battle.js';
import {firing,waiting,working} from '../ground/looks.js';
import {arsenal,alienItems} from '../ground/arsenal.js';
import {mix,projection} from './shot.js';
import {controls} from './controls.js';
import {payloads} from './ordnance.js';

const clear = (w,x,y,z) => w.alive(x,y,z,0)!==undefined && w.alive(x,y,z,3)===undefined;

export function groundShot(map,vertices,alien,id,at,aim,muzzle) {
    const w=world(map), [x,y,z]=at.map((n,i)=>Math.floor(n/(i===2?20:24)));
    if (!clear(w,x,y,z) || at[2]!==z*20+2) throw Error('Place feet on an open floor tile.');
    if (aim.some((n,i)=>n<0 || n>=map.size[i]*(i===2?20:24))) throw Error('Aim inside the map.');
    const gun=arsenal[id], eye=[at[0],at[1],at[2]+9], fire=gun.throw?.6:.45;
    const unit={at:eye,alien,suit:suits[1],weapon:id,item:gun,aims:[{t:0,until:Infinity,to:aim,weapon:id}],falls:[]};
    const tl={units:[unit],shots:[],blasts:[],debris:[],removals:[],particles:[],lights:[],scorch:[],hits:[],acts:[]};
    const measure=typeof muzzle==='function' ? muzzle : undefined;
    const frame=(t,cut)=>sample(tl,t,cut,measure);
    if (gun.work) {
        let to=eye;
        if (gun.work==='teleport') {
            const [tx,ty]=aim.map(n=>Math.floor(n/24));
            if (!clear(w,tx,ty,z)) throw Error('Aim at an open floor tile to teleport there.');
            to=[aim[0],aim[1],at[2]];
        }
        working[gun.work]({tl,w:gun,user:eye,feet:at[2],aim,to,alien});
        const end=Math.max(...tl.acts.map(a=>a.t+a.life));
        return {from:eye,to,fire:.5,impact:gun.work==='teleport'?2.25:1.7,rounds:[],color:gun.color,radius:0,duration:end+.4,
            hit:gun.name,result:gun.says,device:true,frame};
    }
    const yaw=Math.atan2(aim[1]-eye[1],aim[0]-eye[0]), c=Math.cos(yaw), s=Math.sin(yaw);
    const [ahead,right,height]=Array.isArray(muzzle) ? muzzle : [9,0,9];
    const metres=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1],(a[2]-b[2])*RISE);
    const rng=random(7), looks=random(11), rounds=[], grey=()=>[.5,.48,.44];
    const falls=collapse(tl,map,w,rng,grey);
    const [speed,delay]=payloads[id] ?? [];
    const gap=delay ? delay/144 : gun.gap;
    let first;
    for (let i=0;i<gun.burst;i++) {
        const shot=fire+i*gap, launch={unit:0,weapon:id,gun,fire:shot};
        falls.until(shot);
        tl.shots.push(launch);
        const from=measure?.(unitAt(tl,0,shot)) ?? [at[0]+ahead*c-right*s,at[1]+ahead*s+right*c,at[2]+height];
        if (trace(w,eye,from).part!==null) throw Error('No room for the barrel. Move back from cover.');
        // The first round goes where the user points. The rest of a burst climbs
        // and wanders a little, the same way every time.
        const far=metres(from,aim), stray=i ? Math.min(5,far*.035) : 0;
        const point=aim.map((n,k)=>n+(looks()-.5)*2*stray*(k===2?.6:1)+(k===2 && i ? stray*.25 : 0));
        // Short weapons stop at the end of their reach.
        const end=mix(from,point,gun.reach ? Math.min(1,gun.reach/far) : 1);
        // Extend just past a picked plane: trace detects a wall on a cell transition.
        const hit=trace(w,from,mix(from,end,1.000001));
        if (hit.part===null) hit.point=end;
        Object.assign(launch,{from,to:hit.point});
        first ??= {hit:hit.part===null ? (gun.reach && gun.reach<far ? 'Out of reach' : 'Point') : ['Floor','Wall','Wall','Feature'][w.parts[hit.part].kind],to:hit.point};
        if (gun.throw) {
            // It falls to the floor in front of whatever stopped it.
            const p=hit.point.map((n,k)=>n+(k<2 ? hit.normal[k]*(hit.part===null ? 0 : 4) : 0));
            const floor=floorUnder(w,p);
            launch.to=[p[0],p[1],floor+1];
            Object.assign(hit,{point:launch.to,normal:[0,0,1],part:w.alive(Math.floor(p[0]/24),Math.floor(p[1]/24),Math.floor(floor/20),0) ?? null});
            first.to=launch.to;
        }
        const distance=metres(from,launch.to);
        // Stay under the ceiling: a floor is only 20 high.
        if (gun.throw || gun.lob) launch.lob=Math.min(gun.lob ?? 7,distance*.12);
        const flight=speed ? Math.hypot(...launch.to.map((v,k)=>v-from[k]))/(speed*16) : distance/gun.speed;
        launch.impact=shot+(gun.throw ? .35+distance/260 : gun.speed ? flight : .02);
        firing(tl,gun,{fire:shot,impact:launch.impact,from,to:launch.to,feet:at[2],rand:looks});
        const impact=launch.impact+(gun.fuse ?? 0);
        if (gun.fuse) waiting(tl,gun,{t:launch.impact,at:launch.to,rand:looks});
        // A blade that reaches nothing leaves no mark.
        if (gun.kind!=='slash' || hit.part!==null) impactAt(tl,w,gun,id,impact,hit,rng,grey,falls);
        // Light from the surface itself would be stopped by it.
        if (gun.kind==='slash' && hit.part===null) continue;
        const hops=gun.hops && Array.from({length:gun.hops},(_,j)=>launch.impact+j*gun.fuse/(1.15*gun.hops));
        rounds.push({fire:shot,impact,from,to:launch.to,hops,glow:launch.to.map((n,k)=>n+hit.normal[k]*5)});
    }
    falls.until(Infinity);
    tl.removals.sort((a,b)=>a.t-b.t);
    tl.particles.sort((a,b)=>a.t-b.t);
    unit.falls=stageFalls(unit,w,map.batches,vertices,new Map(tl.removals.map(r=>[r.part,r.t])));
    const last=tl.shots.at(-1).impact+(gun.fuse ?? 0);
    const end=Math.max(last+(gun.soft || !rounds.length ? 1 : 5.5),...tl.acts.map(a=>a.t+a.life+.2),...tl.removals.map(r=>(r.hit ?? r.t)+2));
    return {from:tl.shots[0].from,to:first.to,glow:rounds[0]?.glow,rounds,quiet:gun.throw,beam:gun.kind==='laser',fire,impact:rounds[0]?.impact ?? last,color:gun.color,
        tracer:gun.tracer,soft:gun.soft,radius:gun.radius ?? 0,duration:end,hit:first.hit,
        result:gun.soft ? '' : `${tl.removals.length} ${tl.removals.length===1?'part':'parts'} lost`,frame};
}

export function mountGround({canvas,camera,getMap,getUnits,getVertices,draw,enter}, panelFactory=controls) {
    const feet=()=>(camera.level-1)*20+2;
    function view({x,y}=camera) {
        const [w,h,d]=getMap().size;
        return projection([w*12,h*12,d*10],camera.yaw,camera.pitch,camera.zoom*Math.SQRT2,
            Math.sqrt(8/3),x,y);
    }
    return panelFactory({canvas,enter,exit:()=>{camera.fx=null;draw()},
        shooters:{agent:'X-COM agent',alien:'Alien · Anthropod'},
        weapons:kind => Object.keys(arsenal).filter(id=>kind!=='alien' || alienItems.includes(id))
            .map(id=>[id,arsenal[id].name,arsenal[id].group ?? 'Weapons']),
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
        screen:(p,frame)=>view(frame).screen(p),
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
            if (!units) throw Object.assign(Error('The models have not loaded yet.'),{waiting:true});
            const muzzle=units.equip(id,arsenal[id],kind==='alien');
            if (!muzzle) throw Object.assign(Error(`${arsenal[id].name} is loading.`),{waiting:true});
            const shot=groundShot(getMap(),getVertices(),kind==='alien',id,at,aim,muzzle);
            return {...shot,render(t) {
                camera.fx=shot.frame(t,[camera.solo?feet()-2:-Infinity,feet()+18]);
                // The soldier raises the gun before release. Keep the trajectory
                // fixed at the firing pose while the guide follows the drawn grip.
                this.previewFrom=t<shot.fire && !shot.device && typeof muzzle==='function'
                    ? muzzle(camera.fx.units[0]) : shot.from;
                draw();
            }};
        }
    });
}
