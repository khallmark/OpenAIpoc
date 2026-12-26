import assert from 'node:assert/strict';
import test from 'node:test';
import {tree, buildScene, lampGrid, mapLamps, createTracer, LAMPS} from './trace.js';

// Boxes of uneven size and spacing, so a wrong split or link shows.
const boxes=Float32Array.from({length:37},(_,i)=>i).reduce((out,i)=>{
    const low=[(i*7)%11,(i*5)%13*2,(i*3)%7*.5];
    out.set([...low,...low.map((v,k)=>v+1+(i+k)%3)],6*i);
    return out;
},new Float32Array(37*6));

test('every box lands in one leaf, inside each node above it', () => {
    const nodes=[], leaves=[], seen=[];
    tree(boxes,nodes,list=>leaves.push([...list])-1,4);
    const count=nodes.length/8;
    assert.equal(nodes[3],count);
    (function walk(node,last,above) {
        while (node<last) {
            const next=nodes[8*node+3], leaf=nodes[8*node+7], around=[...above,node];
            assert.ok(next>node && next<=last,'a link leaves its subtree');
            if (leaf<0) walk(node+1,next,around);
            else {
                assert.equal(next,node+1);
                for (const i of leaves[leaf]) {
                    seen.push(i);
                    for (const n of around) for (let k=0;k<3;k++) {
                        assert.ok(nodes[8*n+k]<=boxes[6*i+k]);
                        assert.ok(nodes[8*n+k+4]>=boxes[6*i+k+3]);
                    }
                }
            }
            node=next;
        }
    })(0,count,[]);
    assert.deepEqual(seen.sort((a,b)=>a-b),Array.from({length:37},(_,i)=>i));
});

test('a scene shares one mesh between its copies and leaves out glass', () => {
    const corner=(x,y,z)=>[x,y,z,0,0,0,0,0];
    const vertices=Float32Array.from([[0,0,0],[24,0,0],[0,24,5], [0,0,0],[1,0,0],[0,1,0]].flatMap(p=>corner(...p)));
    const instances=[1,2,3,0, 4,0,1,0, 0,0,0,0];
    const {nodes,triangles,placed,top,end}=buildScene(vertices,{instances,batches:[
        {start:0,count:3,copies:2,offset:0},{start:3,count:3,copies:1,offset:16,glass:true}]});
    assert.deepEqual(placed.map(p=>p.slot),[0,1]);
    assert.equal(placed[0].root,placed[1].root);
    assert.equal(triangles.length,12);
    // Tiles are 24 by 24 by 20. Both copies fit the top node exactly.
    assert.deepEqual(nodes.slice(8*top,8*top+3),[24,0,20]);
    assert.deepEqual(nodes.slice(8*top+4,8*top+7),[120,72,65]);
    assert.equal(nodes[8*top+3],end);
});

test('each tile lists its strongest lamps and makes up for the rest', () => {
    const lamp=(x,y,intensity)=>({position:[x,y,10],color:[1,.5,0],radius:48,intensity});
    const size=[9,7,2], lamps=[lamp(36,36,.2),lamp(84,36,1),...Array.from({length:LAMPS},()=>lamp(12,156,1))];
    const data=lampGrid(size,lamps), tile=(x,y,z)=>[...data.subarray(12*(x+9*(y+7*z)),12*(x+9*(y+7*z))+12)];
    assert.deepEqual(tile(3,1,0).slice(0,3),[2,1,0]);
    assert.equal(tile(1,1,0)[0],1);
    // Range is one and a half times the radius: three tiles, not five.
    assert.equal(tile(8,1,0)[0],0);
    assert.equal(tile(3,1,0)[8],1);
    const crowd=lampGrid(size,[...lamps,lamp(12,156,1)]), at=12*(9*6);
    assert.ok(Math.abs(crowd[at+8]-(LAMPS+1)/LAMPS)<1e-6);
    // A beam along +X reaches the tiles it faces, and none behind it.
    const aimed=lampGrid(size,[{...lamp(108,84,1),aim:[1,0,0],edge:.7}]), lit=x=>aimed[12*(x+9*3)];
    assert.deepEqual([0,2,4,5,6].map(lit),[0,0,1,1,1]);
});

test('lamps in solid rock take no place, and one upstairs shines down only where the floor is open', () => {
    // A floor slab, and a block whose top covers its tile.
    const top=[[0,0,20],[24,0,20],[0,24,20],[24,0,20],[24,24,20],[0,24,20]];
    const vertices=Float32Array.from(top.flatMap(p=>[...p,0,0,1,0,0])), size=[9,3,2];
    // Rock fills the back row upstairs. The floor upstairs stops at x=6.
    const rock=Array.from({length:9},(_,x)=>[x,0,1,3]), floor=Array.from({length:6},(_,x)=>[x,1,1,0]);
    const map={size,instances:Uint16Array.from([...rock,...floor].flat()),
        batches:[{start:0,count:6,copies:9,offset:0},{start:0,count:6,copies:6,offset:72}]};
    const lamp=(x,y)=>({position:[24*x+12,24*y+12,31],color:[1,1,1],radius:48,intensity:1});
    const data=mapLamps(vertices,map,[...rock.map(([x])=>lamp(x,0)),lamp(5,1),lamp(7,1)]);
    const listed=(x,y,z)=>[...data.subarray(12*(x+9*(y+3*z)),12*(x+9*(y+3*z))+LAMPS)].filter(Boolean);
    // From the lamp over x=7, light passes the floor's level at x=6.45 on its way
    // to tile 5, and meets the floor at x=5.93 on its way to tile 4.
    assert.deepEqual(listed(5,1,0),[2]);
    assert.deepEqual(listed(4,1,0),[]);
    assert.deepEqual(listed(5,1,1),[1,2]);
});

test('a lamp shines through a destroyed floor even after placement upload', () => {
    let bound;
    const tracer=createTracer({
        createTexture:()=>({}), bindTexture:(_,t)=>bound=t, texImage2D:(...args)=>bound.data=args.at(-1),
        activeTexture(){}, getParameter(){}, texParameteri(){}, deleteTexture(){}
    });
    const instances=new Uint16Array([0,0,1,0]), lamps=[{position:[12,12,30],color:[1,1,1],radius:48,intensity:1}];
    const vertices=Float32Array.from([[0,0],[24,0],[0,24]].flatMap(p=>[...p,0,0,0,1,0,0]));
    tracer.load(vertices,{size:[1,1,2],instances,batches:[{start:0,count:3,copies:1,offset:0}]});
    assert.equal(tracer.lamps(lamps).data[0],0);
    tracer.place(instances.with(2,65535));
    assert.equal(tracer.textures[2].data[2],65535);
    assert.equal(tracer.lamps(lamps).data[0],1);
    tracer.place(instances);
    assert.equal(tracer.lamps(lamps).data[0],0);
});
