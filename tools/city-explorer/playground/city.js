import {mix, projection} from './shot.js';
import {controls} from './controls.js';

// Intersect the actual triangles, not the skyline height field. A shot can
// pass under a bridge or through the open space between two supports.
export function firstSurface(instances, worldVertices, from, to) {
    const d = to.map((x,i) => x-from[i]);
    let best = 1, id = -1;
    instances.forEach((item,index) => {
        const {x,y,radius:r,low,high} = item;
        let near = 0, far = best;
        for (const [i,min,max] of [[0,x-r,x+r],[1,y-r,y+r],[2,low,high]]) {
            if (!d[i]) {
                if (from[i]<min || from[i]>max) return;
            } else {
                const a = (min-from[i])/d[i], b = (max-from[i])/d[i];
                near = Math.max(near,Math.min(a,b));
                far = Math.min(far,Math.max(a,b));
                if (near > far+1e-7) return;
            }
        }
        const v = worldVertices(item);
        for (let i=0; i<v.length; i+=24) {
            const ax=v[i+8]-v[i], ay=v[i+9]-v[i+1], az=v[i+10]-v[i+2];
            const bx=v[i+16]-v[i], by=v[i+17]-v[i+1], bz=v[i+18]-v[i+2];
            const px=d[1]*bz-d[2]*by, py=d[2]*bx-d[0]*bz, pz=d[0]*by-d[1]*bx;
            const det=ax*px+ay*py+az*pz;
            if (Math.abs(det)<1e-8) continue;
            const dx=from[0]-v[i], dy=from[1]-v[i+1], dz=from[2]-v[i+2];
            const u=(dx*px+dy*py+dz*pz)/det;
            if (u<0 || u>1) continue;
            const qx=dy*az-dz*ay, qy=dz*ax-dx*az, qz=dx*ay-dy*ax;
            const w=(d[0]*qx+d[1]*qy+d[2]*qz)/det;
            if (w<0 || u+w>1) continue;
            const t=(bx*qx+by*qy+bz*qz)/det;
            if (t>0 && t<=best+1e-7) { best=Math.min(best,t); id=index; }
        }
    });
    return {point:mix(from,to,best), id};
}

export function mountCity(host) {
    const {canvas, instances, worldVertices, fittings, view, show} = host;
    const surface = (a,b) => firstSurface(instances,worldVertices,a,b);
    const roof = (x,y) => surface([x,y,512],[x,y,0]).point[2];
    return controls({canvas, enter:host.enter, exit:()=>show(null,0),
        shooters:{hawk:'Hawk Air Warrior',valk:'Valkyrie Interceptor',scout:'Alien Scout',bike:'Hoverbike'},
        weapons:model => fittings(model).map(({weapon},i) => [i,weapon.id.replace('VEQUIPMENTTYPE_','').replaceAll('_',' ')]),
        initial() {
            const {X,Y} = view();
            const tower = instances.filter(it => it.high-it.low>28 && it.radius>12)
                .sort((a,b) => Math.hypot(a.x-X,a.y-Y)-Math.hypot(b.x-X,b.y-Y))[0];
            const x=tower.x+(tower.x>3000?-100:100), y=tower.y+(tower.y>3000?-32:32);
            return [[x,y,Math.max(roof(x,y)+35,tower.high+18)],[tower.x,tower.y,tower.high-8]];
        },
        screen(p) {
            const {X,Y,Z,angle,tilt,s} = view();
            return projection([X,Y,Z],angle,tilt,s,Math.sqrt(2/3)).screen(p);
        },
        focus(a,b) { host.focus(...mix(a,b,.5),Math.min(7,canvas.clientWidth/(2*Math.hypot(...a.map((x,i)=>x-b[i]))+40))); },
        pick(u,v,place) {
            const [x,y,z] = host.pick(u,v);
            return [x,y,place ? roof(x,y)+40 : z];
        },
        prepare(model,slot,at,aim) {
            for (const [x,y,z] of [at,aim]) if (x<0 || y<0 || x>=3200 || y>=3200 || z<0 || z>512) throw Error('Choose a point inside the city.');
            if (at[2]<=roof(...at)) throw Error('Raise the ship above the roof.');
            const craft = {model,from:0,to:Infinity,track:[...at,...at],facing:Math.atan2(at[1]-aim[1],at[0]-aim[0])};
            const {weapon:w,muzzles} = fittings(model)[slot];
            const from = host.mount(host.pose(craft,0),muzzles[0]);
            if (surface(at,from).id>=0) throw Error('The muzzle is obstructed. Move the ship.');
            const {point:to,id} = surface(from,aim);
            const path = host.trace([...from,...to]), end = path.length;
            if (end>w.range) throw Error(`Out of range · ${w.range} units maximum`);
            const fire=.35, impact=fire+end/w.speed;
            const scene = host.damageScene(seeded());
            Object.assign(scene,{crafts:[craft],doom:Infinity,crash:Infinity});
            scene.shots.push({w,t0:fire,path,end,t1:impact,muzzle:from,source:craft});
            const building = id>=0 && instances[id].high-instances[id].low>=6;
            scene.impact(impact,to,w,{id:building?id:-1});
            const blast = scene.effects[0].blast;
            return {from,to,fire,impact,color:blast.light,radius:blast.r*3,duration:impact+7,
                hit:building?'Building':id>=0?'Terrain':'Point',
                result:scene.falls.length?'Collapse':building?`${w.damage} damage`:'',
                render:t=>show(scene,t)};
        }
    });
}

function seeded() {
    let state=7;
    return () => (state=(Math.imul(state,1664525)+1013904223)>>>0)/4294967296;
}
