// Where the organisms stand. models/organisms.glb holds their shapes.
const ground = 16;
export const isPod = id => id>=64 && id<=494;

// One organism of each kind stands clear of its neighbours. `region` is where
// (tiles) and `center` where it meets the ground, from the region's corner.
const kinds = {
    incubator:{site:0,count:3,region:[46,48,56,58],center:[36,44]},
    spawning:{site:1,count:4,region:[25,26,31,34],center:[32,80]},
    food:{site:2,count:5,region:[72,73,60,61],center:[24,40]},
    megapod:{site:3,count:1,region:[57,60,22,25],center:[46,54]},
    organic:{site:5,count:1,region:[43,46,23,26],center:[64,64]},
    farm:{site:6,count:4,region:[50,51,74,76],center:[32,48]},
    control:{site:7,count:1,region:[25,33,45,51],center:[152,99]},
    maintenance:{site:8,count:2,region:[35,37,65,68],center:[50,60]},
    gate:{site:9,count:3,region:[75,76,26,28],center:[34,30]}
};

export function organisms({layout},shape) {
    const placements=[];
    for (const [name,{site,count,region,center}] of Object.entries(kinds)) {
        // The other pods of the site repeat the same tiles.
        const [x0,x1,y0,y1]=region,inside=[];
        for (let z=1;z<10;z++) for (let y=y0;y<=y1;y++) for (let x=x0;x<=x1;x++) {const id=layout[z*10000+100*y+x];if (isPod(id)) inside.push([id,x,y,z])}
        let found=[];
        for (const [id,x,y,z] of inside) {
            if (inside.filter(t=>t[0]===id).length>1) continue;
            const all=[];
            for (let p=10000*z;p<10000*z+10000;p++) if (layout[p]===id) all.push([p%100-x,Math.floor(p/100)%100-y]);
            if (all.length===count) {found=all;break}
        }
        if (found.length!==count) throw Error(`Expected ${count} of ${name}, found ${found.length}`);
        for (const [dx,dy] of found) placements.push({shape:shape(name),x:32*(x0+dx)+center[0],y:32*(y0+dy)+center[1],z:ground,k:0,site});
    }
    // Sleeping pods share a cap. They hang at several heights, some on stilts.
    const cap=layout[7*10000+4900+82];
    let sleepers=0;
    for (let p=10000;p<100000;p++) if (layout[p]===cap) {
        placements.push({shape:shape(`sleeping/${Math.floor(p/10000)}`),x:32*(p%100),y:32*(Math.floor(p/100)%100)+16,z:ground,k:0,site:4});
        sleepers++;
    }
    if (sleepers<10) throw Error(`Only ${sleepers} sleeping pods`);
    return placements;
}
