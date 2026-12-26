// For the Lighting button. Search trees over the solid triangles of a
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

/** Which fixed lamps light each tile. Three texels a tile: the eight strongest
 *  lamps there, counted from 1, and what to scale them by to stand in for the
 *  rest. Then three a lamp: place and size, color and range, and the way its beam
 *  points with the cosine at the edge, or -2 for a lamp that shines all around.
 *  `reaches` says whether a lamp can light a tile at all. */
export const LAMPS=8;
// Whether a beam passes a tile by. Every corner is within 24 units of the middle.
function misses(from,aim,edge,middle) {
    const way=middle.map((v,k)=>(v-from[k])*(k===2 ? 1.633 : 1)), far=Math.hypot(...way);
    const off=Math.acos(Math.max(-1,Math.min(1,way.reduce((sum,v,k)=>sum+v*aim[k],0)/(far || 1))));
    return far>24 && off-Math.asin(24/far)>Math.acos(edge);
}
export function lampGrid([w,h,d], lamps, reaches=()=>true) {
    const tiles=w*h*d, found=new Map(), data=new Float32Array(3*(tiles+lamps.length)*4);
    lamps.forEach(({position,color,radius,intensity,aim,edge},n)=>{
        // Every lamp shines from the middle of its tile. A wall lamp's own casing
        // surrounds it, and half a tile around the light casts no shadow. A beam
        // starts at its own small lens.
        const [px,py]=aim ? position : position.map(v=>(Math.floor(v/24)+.5)*24), pz=position[2];
        const size=aim ? 2.5 : Math.min(7,1.5+radius*.035), range=1.5*radius, power=color.map(c=>c*c*intensity*radius*7);
        data.set([px,py,pz,size,...power,range,...(aim ?? [0,0,0]),edge ?? -2],12*(tiles+n));
        const span=(v,unit,far,last)=>[Math.max(0,Math.floor((v-far)/unit)),Math.min(last-1,Math.floor((v+far)/unit))];
        const [x0,x1]=span(px,24,range,w), [y0,y1]=span(py,24,range,h), [z0,z1]=span(pz,20,range/1.633,d);
        for (let z=z0;z<=z1;z++) for (let y=y0;y<=y1;y++) for (let x=x0;x<=x1;x++) {
            // From the nearest point of the tile, so no lamp starts at an edge.
            const away=[[px,x*24,24,1],[py,y*24,24,1],[pz,z*20,20,1.633]].map(([v,low,size,k])=>Math.max(low-v,0,v-low-size)*k);
            const far=Math.hypot(...away);
            if (far>=range || (aim && misses([px,py,pz],aim,edge,[24*x+12,24*y+12,20*z+10]))) continue;
            if (!reaches(x,y,z,position)) continue;
            const i=x+w*(y+h*z), share=Math.max(...power)*(1-(far/range)**2)**2/(far*far+144);
            if (!found.has(i)) found.set(i,[]);
            found.get(i).push([share,n+1]);
        }
    });
    for (const [i,list] of found) {
        const sum=rows=>rows.reduce((s,[share])=>s+share,0), best=list.sort((a,b)=>b[0]-a[0]).slice(0,LAMPS);
        best.forEach(([,n],k)=>{ data[12*i+k]=n; });
        data[12*i+8]=sum(list)/sum(best);
    }
    return data;
}

/** The same for a whole map, without the lamps that cannot shine. The original
 *  buries many in solid rock, and those must not take a tile's few places. */
export function mapLamps(vertices, {size,instances,batches}, lamps) {
    const [w,h,d]=size, rock=new Uint8Array(w*h*d), slabs=new Uint8Array(w*h*d), at=(x,y,z)=>Math.floor(x)+w*(Math.floor(y)+h*Math.floor(z));
    for (const {start,count,copies,offset,glass} of batches) {
        const kind=instances[offset/2+3]&3;
        if (glass || kind===1 || kind===2) continue;
        // A block is solid by the viewer's rule in fillsTile(): its top covers the tile.
        let top=0;
        if (kind) for (let i=start;i<start+count;i+=3) {
            const [a,b,c]=[0,1,2].map(n=>vertices.subarray(8*(i+n),8*(i+n)+6));
            if (Math.min(a[2],b[2],c[2])>18 && a[5]>.9) top+=Math.abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))/2;
        }
        if (!kind || top>500) for (let i=offset/2;i<offset/2+4*copies;i+=4) (kind ? rock : slabs)[at(instances[i],instances[i+1],instances[i+2])]=1;
    }
    return lampGrid(size,lamps.filter(({position:[x,y,z]})=>!rock[at(x/24,y/24,z/20)]),(x,y,z,[px,py,pz])=>{
        // The camera may have cut away what stands between them, so no ray would
        // meet it. Look for a floor at each storey it crosses, then for rock.
        const dx=px/24-x-.5, dy=py/24-y-.5, dz=pz/20-z-.5, blocked=(from,k,storey)=>from[at(x+.5+dx*k,y+.5+dy*k,storey)];
        const storey=Math.floor(pz/20), steps=Math.max(1,Math.ceil(2*Math.hypot(dx,dy,dz)));
        for (let s=Math.min(z,storey)+1;s<=Math.max(z,storey);s++) if (blocked(slabs,(s-z-.5)/dz,s)) return false;
        for (let n=0;n<=steps;n++) if (blocked(rock,n/steps,z+.5+dz*n/steps)) return false;
        return true;
    });
}

/** The Ground map as textures. */
export function createTracer(gl) {
    const textures=[0,1,2].map(()=>gl.createTexture());
    let scene, map, placement, cellsNow, lit, lampMap, corners, paint, coat, coats, version=0;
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
        /** Every vertex as uploaded, eight floats each, once something asks. */
        vertices:()=>paint??=upload(gl.createTexture(),corners),
        /** Each vertex's place on its model's picture, as the renderer packs it. */
        coats() {
            if (coats) return coats;
            const data=coat ?? new Uint16Array(2), height=Math.ceil(data.length/2/WIDTH), padded=new Uint16Array(WIDTH*height*2);
            padded.set(data);
            const unit=gl.getParameter(gl.ACTIVE_TEXTURE);
            gl.activeTexture(gl.TEXTURE0+FIRST);
            gl.bindTexture(gl.TEXTURE_2D,coats=gl.createTexture());
            gl.texImage2D(gl.TEXTURE_2D,0,gl.RG16UI,WIDTH,height,0,gl.RG_INTEGER,gl.UNSIGNED_SHORT,padded);
            for (const side of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D,side,gl.NEAREST);
            gl.bindTexture(gl.TEXTURE_2D,null);
            gl.activeTexture(unit);
            return coats;
        },
        /** The lamps of this map, again after damage changes the list. */
        lamps(lamps) {
            lampMap??=gl.createTexture();
            if (lit!==lamps) { lit=lamps; upload(lampMap,mapLamps(corners,{...map,instances:cellsNow},lamps)); }
            return lampMap;
        },
        load(vertices,next,pictures) {
            if (coat!==pictures) { coat=pictures; gl.deleteTexture(coats ?? null); coats=null; }
            if (corners!==vertices) { corners=vertices; gl.deleteTexture(paint ?? null); paint=null; }
            map=next;
            cellsNow=map.instances;
            scene=placement=lit=null;
        },
        // Only the placements change when a shot destroys a wall.
        place(cells, behind) {
            version++;
            cellsNow=cells;
            lit=null;
            placement={cells,behind};
        }
    };
}
