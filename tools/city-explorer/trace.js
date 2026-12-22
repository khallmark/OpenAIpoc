// Experiment, loaded only by ?lab. Search trees over the solid triangles of a
// map, for the path tracers. WebGL has no ray tracing hardware interface, so
// the trees live in ordinary textures.
export const WIDTH=2048;
// The viewers and the model library use units 0 to 15. WebGL 2 promises 32 in
// all and 16 per shader, so the tracers borrow the upper half.
export const FIRST=16;

// Nodes are stored in depth-first order with a link past each subtree, so the
// shader needs no stack. Two texels each: (low, next) and (high, leaf or -1).
export function tree(boxes, out, leaf, most) {
    const order=Uint32Array.from({length:boxes.length/6},(_,i)=>i);
    const mid=(i,axis)=>boxes[6*i+axis]+boxes[6*i+axis+3];
    (function split(from,to) {
        const at=out.length/8, low=[Infinity,Infinity,Infinity], high=[-Infinity,-Infinity,-Infinity];
        const near=[Infinity,Infinity,Infinity], far=[-Infinity,-Infinity,-Infinity];
        for (let n=from;n<to;n++) for (let k=0;k<3;k++) {
            const i=order[n];
            low[k]=Math.min(low[k],boxes[6*i+k]);
            high[k]=Math.max(high[k],boxes[6*i+k+3]);
            near[k]=Math.min(near[k],mid(i,k));
            far[k]=Math.max(far[k],mid(i,k));
        }
        out.push(...low,0,...high,-1);
        if (to-from<=most) out[8*at+7]=leaf(order.subarray(from,to));
        else {
            const size=far.map((v,k)=>v-near[k]), axis=size.indexOf(Math.max(...size));
            order.subarray(from,to).sort((a,b)=>mid(a,axis)-mid(b,axis));
            split(from,(from+to)>>1);
            split((from+to)>>1,to);
        }
        out[8*at+3]=out.length/8;
    })(0,order.length);
}

/** Search trees for every solid mesh and for the placements that use them. */
export function buildScene(vertices, {instances, batches}) {
    const nodes=[], triangles=[], meshes=new Map(), placed=[];
    for (const {start,count,copies,offset,glass} of batches) {
        if (glass || !count) continue;
        const key=`${start}:${count}`;
        if (!meshes.has(key)) {
            const boxes=new Float32Array(count*2), root=nodes.length/8;
            for (let i=0;i<count/3;i++) for (let k=0;k<3;k++) {
                const v=[0,8,16].map(n=>vertices[(start+3*i)*8+n+k]);
                boxes[6*i+k]=Math.min(...v);
                boxes[6*i+k+3]=Math.max(...v);
            }
            tree(boxes,nodes,list=>{
                const first=triangles.length/12;
                for (const i of list) for (const n of [0,8,16]) {
                    const v=(start+3*i)*8+n;
                    triangles.push(vertices[v],vertices[v+1],vertices[v+2],start+3*i); // The path tracer looks up paint by vertex.
                }
                return first*8+list.length;
            },4);
            meshes.set(key,{root,end:nodes.length/8});
        }
        for (let n=0;n<copies;n++) placed.push({slot:offset/8+n,...meshes.get(key)});
    }
    const top=nodes.length/8, boxes=new Float32Array(placed.length*6);
    placed.forEach(({slot,root},i)=>{
        for (let k=0;k<3;k++) {
            const from=instances[4*slot+k]*[24,24,20][k];
            boxes[6*i+k]=from+nodes[8*root+k];
            boxes[6*i+k+3]=from+nodes[8*root+k+4];
        }
    });
    if (placed.length) tree(boxes,nodes,([i])=>i,1);
    return {nodes,triangles,placed,top,end:nodes.length/8};
}

// The game stops a shot at its collision voxels. The wall drawn there can be a
// few units nearer, which would bury the light. Return where the last stretch
// of the shot first meets a drawn wall, from 0 at the muzzle to 1 at `to`.
function surfaceBefore({nodes,triangles,placed,top,end}, cells, from, to, stretch=12) {
    const ray=to.map((v,k)=>v-from[k]), start=Math.max(0,1-stretch/Math.max(.001,Math.hypot(...ray)));
    let best=1;
    function walk(node,last,at,leaf) {
        while (node<last) {
            let near=start, far=best;
            for (let k=0;k<3;k++) {
                const a=(nodes[8*node+k]-at[k])/(ray[k]||1e-5), b=(nodes[8*node+k+4]-at[k])/(ray[k]||1e-5);
                near=Math.max(near,Math.min(a,b));
                far=Math.min(far,Math.max(a,b));
            }
            if (near>far) { node=nodes[8*node+3]; continue; }
            if (nodes[8*node+7]>=0) leaf(nodes[8*node+7],at);
            node++;
        }
    }
    walk(top,end,from,part=>{
        const {slot,root,end:last}=placed[part];
        walk(root,last,from.map((v,k)=>v-cells[4*slot+k]*[24,24,20][k]),(value,at)=>{
            const first=value>>3;
            for (let i=first;i<first+value%8;i++) {
                const v=n=>triangles.slice(12*i+4*n,12*i+4*n+3), a=v(0), u=v(1).map((x,k)=>x-a[k]), w=v(2).map((x,k)=>x-a[k]);
                const p=cross(ray,w), det=dot(u,p);
                if (Math.abs(det)<1e-7) continue;
                const s=at.map((x,k)=>(x-a[k])/det), q=cross(s,u), x=dot(s,p), y=dot(ray,q), t=dot(w,q);
                if (x>=0 && y>=0 && x+y<=1 && t>start && t<best) best=t;
            }
        });
    });
    return best;
}
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];

/** The Ground map as textures, and where its lights shine from. */
export function createTracer(gl) {
    const textures=[0,1,2].map(()=>gl.createTexture()), seen=new Float32Array(24);
    let scene, map, placement, intact, corners, paint, version=0;
    function upload(texture,data) {
        const height=Math.max(1,Math.ceil(data.length/4/WIDTH)), padded=new Float32Array(WIDTH*height*4);
        padded.set(data);
        const unit=gl.getParameter(gl.ACTIVE_TEXTURE);
        gl.activeTexture(gl.TEXTURE0+FIRST);
        gl.bindTexture(gl.TEXTURE_2D,texture);
        gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA32F,WIDTH,height,0,gl.RGBA,gl.FLOAT,padded);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
        gl.bindTexture(gl.TEXTURE_2D,null);
        gl.activeTexture(unit);
        return texture;
    }
    // Trees and placements wait until something is traced.
    function ready() {
        if (!scene) {
            scene=buildScene(corners,map);
            upload(textures[0],scene.nodes);
            upload(textures[1],scene.triangles);
        }
        if (placement) {
            const {cells,behind}=placement, data=new Float32Array(scene.placed.length*8);
            scene.placed.forEach(({slot,root,end},i)=>data.set([...cells.subarray(4*slot,4*slot+4),root,end,behind?.[slot] ?? 65535],8*i));
            upload(textures[2],data);
            placement=null;
        }
    }
    return {
        get textures() { ready(); return textures; },
        get scene() { ready(); return scene; },
        get version() { return version; },
        seen(lights) {
            // An impact glows on the surface it struck. Aim just in front of it.
            lights.slice(0,8).forEach(({position,from},i)=>{
                const length=from ? Math.hypot(...from.map((v,k)=>v-position[k])) : 0;
                const at=length>.001 ? Math.max(0,surfaceBefore(this.scene,intact,from,position)-3/length) : 1;
                seen.set(position.map((v,k)=>from ? from[k]+(v-from[k])*at : v),3*i);
            });
            return seen;
        },
        /** Every vertex as uploaded, eight floats each, once something asks. */
        vertices:()=>paint??=upload(gl.createTexture(),corners),
        load(vertices,next) {
            if (corners!==vertices) { corners=vertices; gl.deleteTexture(paint ?? null); paint=null; }
            map=next;
            scene=placement=intact=null;
        },
        // Only the placements change when a shot destroys a wall.
        place(cells, behind) {
            version++;
            // The first placement is the undamaged map, which stops every shot.
            intact??=Float32Array.from(cells);
            placement={cells,behind};
        }
    };
}
