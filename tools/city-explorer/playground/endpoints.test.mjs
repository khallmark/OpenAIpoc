import test from 'node:test';
import assert from 'node:assert/strict';
import {guidePoints} from './controls.js';
import {mountCity} from './city.js';
import {mountGround} from './ground.js';

// Independent of shot.js. Project as renderer.js and ground/effects.js do,
// then convert clip coordinates through the drawing buffer to CSS pixels.
const cameras = [[45,30,1,1],[113,17,3,2],[225,90,2,.75]];
function errors(adapter, camera, pairs, ground=false, shot, shake=false) {
    return cameras.map(([yaw,pitch,zoom,density])=>{
        const a=yaw*Math.PI/180, b=pitch*Math.PI/180;
        Object.assign(camera,{yaw:a,angle:a,pitch:b,tilt:b,s:zoom,zoom});
        const view=shake ? {...camera,x:camera.x+3,y:camera.y-4} : camera;
        function project([x,y,z]) {
            const unit=ground ? 1.41421356 : 1;
            x=(x-camera.X)*unit;
            y=(y-camera.Y)*unit;
            z=(z-camera.Z)*(ground ? 2.30940108 : Math.sqrt(2/3));
            const depth=x*Math.cos(a)+y*Math.sin(a);
            const u=(x*Math.sin(a)-y*Math.cos(a))*zoom+(ground ? view.x : 0);
            const v=(z*Math.cos(b)-depth*Math.sin(b))*zoom-(ground ? view.y : 0);
            const clip=[2*u/960,2*v/540];
            return [clip[0]*960*density/2/density,-clip[1]*540*density/2/density];
        }
        const rect={left:12,top:67,width:960,height:540};
        const points=shot && guidePoints(adapter,view,shot.from,shot.to,shot,rect);
        return Math.max(...pairs.map(([actual,expected])=>{
            const [x,y]=project(expected);
            if (points) return Math.hypot(points[actual][0]-rect.left-rect.width/2-x,
                points[actual][1]-rect.top-rect.height/2-y);
            const [u,v]=adapter.screen(actual,view);
            return Math.hypot(u-x,v-y);
        }));
    });
}

test('City lock preview, brackets and link share the craft and chosen target',()=>{
    const camera={X:120,Y:80,Z:60,x:0,y:0}, at=[92,65,81], aim=[163,104,38];
    const scene={effects:[]};
    const city=mountCity({instances:[],ruins:()=>null,library:()=>true,lend:()=>({radius:11.2}),
        damageScene:()=>scene,weapon:()=>({}),view:()=>camera}, adapter=>adapter);
    const shot=city.prepare('hawk','Light Weapons Control',at,aim);
    const preview=errors(city,camera,[[3,at],[2,aim]],false,shot);
    assert.ok(preview.every(d=>d<1e-5),'preview px '+preview);
    const lines=[],dots=[];
    scene.draw(2,(_,p)=>dots.push(p),(a,b)=>lines.push([a,b]));
    const [end,start]=lines.pop();
    const center=aim.map((_,i)=>lines.reduce((sum,[p])=>sum+p[i],0)/lines.length);
    for (const [name,pair] of Object.entries({start:[start,at],end:[end,aim],dot:[dots[0],aim],center:[center,aim]})) {
        const delta=errors(city,camera,[pair]);
        assert.ok(delta.every(d=>d<1e-5),name+' px '+delta);
    }
});

test('Battlescape preview follows the posed muzzle and first wall through camera shake',()=>{
    const camera={level:1,X:60,Y:12,Z:10,x:19,y:-22};
    const map={size:[5,1,1],instances:[0,1,2,3,4].flatMap(x=>[x,0,0,0]).concat([2,0,0,1])};
    const muzzle=u=>[16+5*u.ready,12,6+5*u.ready];
    const ground=mountGround({camera,getMap:()=>map,getVertices:()=>null,getUnits:()=>({equip:()=>muzzle}),draw(){}}, adapter=>adapter);
    const shot=ground.prepare('agent','sniper',[12,12,2],[104,12,11]);
    for (const t of [0,.15,.31,0]) {
        shot.render(t);
        const delta=errors(ground,camera,[[3,muzzle(camera.fx.units[0])],[2,[48,12,11]]],true,shot);
        assert.ok(delta.every(d=>d<1e-5),'preview px '+delta);
    }
    assert.deepEqual(shot.from,[21,12,11]);
    shot.render(shot.fire+.01);
    const beam=camera.fx.beams[0];
    const laser=errors(ground,camera,[[beam.from,muzzle(camera.fx.units[0])],[beam.to,[48,12,11]]],true);
    assert.ok(laser.every(d=>d<1e-5),'laser px '+laser);
    shot.render(shot.impact+.045);
    const hit=errors(ground,camera,[[2,[48,12,11]]],true,shot,true);
    assert.ok(hit.every(d=>d<1e-5),'shaken marker px '+hit);
});
