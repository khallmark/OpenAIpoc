// vehicles.js gives every tile on one floor the same composite sprite.
// Baked maps still have a distinct mesh per original sprite, in atlas order.
// Composite index -> [first original sprite, number of meshes on that floor].
const layers={
    '32':{288:[170,25],292:[231,25]},
};

export function vehicleMeshes(set,views) {
    const floors=layers[set];
    if (!floors || !views) return;
    const starts=new Map(Object.keys(floors).map(id=>[Number(id),new Set()]));
    for (const {instances,batches} of views) for (const {offset,start} of batches)
        starts.get(instances[offset/2+3]>>3)?.add(start);
    const sprites=new Map();
    for (const [id,meshes] of starts) {
        const [first,count]=floors[id];
        if (meshes.size!==count) throw Error(`Unexpected vehicle meshes for ${set} sprite ${id}`);
        [...meshes].sort((a,b)=>a-b).forEach((start,i)=>sprites.set(start,first+i));
    }
    return sprites;
}

// Only the neighbor check needs the original codes. Keep the draw list,
// its order and the composite sprites used by damage and replay intact.
export function vehicleTiles(map,set,meshes) {
    const floors=layers[set];
    if (!floors) return map;
    const {size:[w,h],batches,classic}=map;
    const cell=(list,i)=>(list[i+2]*h+list[i+1])*w+list[i];
    let instances,original;
    for (const {start,offset,copies} of batches) {
        if (!floors[map.instances[offset/2+3]>>3]) continue;
        instances ??= map.instances.slice();
        // Unbaked layouts come one at a time with the source sprites in painter order.
        if (!meshes && !original) {
            original=new Map();
            for (let i=0;i<classic.length;i+=4) if ((classic[i+3]&3)===3) original.set(cell(classic,i),classic[i+3]>>3);
        }
        for (let i=offset/2;i<offset/2+4*copies;i+=4)
            instances[i+3]=((meshes?.get(start) ?? original.get(cell(instances,i)))<<3)|3;
    }
    return instances ? {...map,instances} : map;
}
