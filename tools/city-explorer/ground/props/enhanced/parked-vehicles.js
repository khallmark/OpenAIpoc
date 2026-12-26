// The plans in vehicles.js are in map order, from tail to nose. The two
// police vehicles and the Phoenix face +x, the factory vehicles face +y.
// The `-parked` models are the City's with an inside: the floor below shows
// the cars without their roofs.
import {grid} from './parts.js';

export const policeHovercar={
    name:'Police Hovercar',model:'police-hovercar-parked',placed:2,scale:10.8,
    copies:[{yaw:-90,cells:grid('02F',`
        175 171 167 163 159 155 151 147 .
        174 170 166 162 158 154 150 146 143
        173 169 165 161 157 153 149 145 142
        172 168 164 160 156 152 148 144 .`,`
        .
        . . . 139 137
        . . . 138 136`)}],
};

export const policeCar={
    name:'Police Car',model:'police-car-parked',placed:7,scale:10.4,
    // The far row has no tile under the tail or the nose, and the roof only
    // has the middle two rows. This is the largest body that both leave
    // whole: 147 units of the sprite's 163, five units toward the near side.
    copies:[{yaw:-90,at:[84,57],cells:grid('02F',`
        .   .   198 194 190 186 .
        204 201 197 193 189 185 182
        203 200 196 192 188 184 181
        202 199 195 191 187 183 180`,`
        .
        . . 179 177
        . . 178 176`)}],
};

export const phoenix={
    name:'Phoenix Hovercar',model:'phoenix-hovercar',placed:3,scale:12,
    // Like the Stormdog, the Phoenix has its origin halfway up the hull. The
    // sprite fills its eight by four tiles, and its roof stands a few units
    // into the storey above, where the map has no tile for it.
    copies:[{yaw:-90,at:[96,48,12.4],rises:1,cells:grid('12F',`
        215 211 207 203 199 195 191 187
        214 210 206 202 198 194 190 186
        213 209 205 201 197 193 189 185
        212 208 204 200 196 192 188 184`)}],
};

// Same hauler and scale as 22ARMS. The longer one repeats a row in the
// middle. Cargo replaces some floor tiles. The one over the service pit has
// no windscreen: the map leaves out its two glass tiles, and
// `autotrans-pit` is the hauler with its cab open and its seats in sight.
const van=(long,glass=true)=>({
    ...(!glass && {model:'autotrans-pit'}),
    cells:grid('23F',`
        43 42 42 41
        40 33 33 39
        38 33 33 37
        ${long?'38 33 33 35\n':''}34 33 33 35
        34 33 33 32
        31 30 29 28
        27 26 25 24
        23 22 21 20`,`
        .
        19 18 17 16
        15 12 12 14
        ${long?'15 12 12 14\n':''}13 12 12 11
        10  9  8  7
         6  5  4  3${glass?'\n.  2  1  .':''}`),
    optional:['23F42','23F33'],
    swaps:{'23F38':'23F40','23F36':'23F34'},
});
export const factoryVan={
    name:'Robot Factory Autotrans',model:'autotrans',placed:9,scale:11.45,
    copies:[van(true),van(false),van(false,false)],
};

// Bays and belts carry the car in pieces, before its canopy and doors are on.
// Each piece keeps its place in the 4 x 8 plan. The models hold the pieces
// with their cut faces closed: `airtaxi-halves` for the two in a bay. On the
// belts `airtaxi-tail-pieces` is the tail split along its length too,
// `airtaxi-front-pieces` the cabin and the nose, and `airtaxi-nose` a nose
// cut a tile further forward. The span of a copy picks its piece out of
// the model.
const rows=['220 219 218 217','216 215 214 213','212 211 210 209','208 207 206 205',
            '204 203 202 201','200 199 198 197','196 195 194 193','192 191 190 189'];
const section=(model,y,end,x=0,width=4)=>({
    model,tile:[x,y,0],size:[4,8,2],
    cells:grid('25F',rows.slice(y,end).map(row=>row.split(' ').slice(x,x+width).join(' ')).join('\n')),
});
export const airtaxi={
    name:'Airtaxi',model:'airtaxi-parked',placed:73,scale:10.9,
    copies:[
        {cells:grid('25F',rows.join('\n'),`
            .
            .
            . 188 187
            . 186 185
            . 184 183`),
         swaps:{'25F200':'25F204'},optional:['25F188','25F187','25F186','25F185','25F184','25F183']},
        section('airtaxi-halves',0,3),section('airtaxi-tail-pieces',0,3,0,2),section('airtaxi-tail-pieces',0,3,2,1),
        section('airtaxi-tail-pieces',0,3,3,1),section('airtaxi-halves',3,8),section('airtaxi-front-pieces',3,5),
        section('airtaxi-front-pieces',5,8),section('airtaxi-nose',6,8),
    ],
};

// vehicles.js gives every tile on one floor the same composite sprite.
// Baked maps still have a distinct mesh per original sprite, in atlas order.
// Composite index -> [first original sprite, number of meshes on that floor].
// A ramp that borrows the paint of its twin gets a number of its own as well, see
// slopeTwin(). In the Shopping Mall these start at 544, or at 512 in the reduced maps.
const layers={
    '02':{448:[336,34],454:[332,4],460:[374,25],465:[370,4]},
    '12':{416:[355,32],...Object.fromEntries([544,512].flatMap(at=>[0,1,2,3].map(i=>[at+i,[238+i,1]])))},
    '23':{352:[137,24],357:[118,19]},
    '25':{288:[214,32],293:[208,6]},
    '32':{288:[170,25],292:[231,25]},
    // Slopes that borrow paint, see slopeTwin in scenery.js, each with a composite of its own.
    '35':{288:[156,1],290:[164,1]},
};

export function vehicleMeshes(set,views) {
    const floors=layers[set];
    if (!floors || !views) return;
    const starts=new Map(Object.keys(floors).map(id=>[Number(id),new Set()]));
    // Maps from before a ramp borrowed its paint still name the original sprite.
    const sprites=new Map(), missing=new Set(Object.values(floors).map(([first])=>first));
    for (const {instances,batches} of views) for (const {offset,start} of batches) {
        const sprite=instances[offset/2+3]>>3;
        starts.get(sprite)?.add(start);
        missing.delete(floors[sprite]?.[0] ?? sprite);
    }
    for (const [id,meshes] of starts) {
        const [first,count]=floors[id];
        if (!meshes.size) continue;
        if (meshes.size!==count) throw Error(`Unexpected vehicle meshes for ${set} sprite ${id}`);
        [...meshes].sort((a,b)=>a-b).forEach((start,i)=>sprites.set(start,first+i));
    }
    if (missing.size) throw Error(`No meshes for ${set} sprites ${[...missing]}`);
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
