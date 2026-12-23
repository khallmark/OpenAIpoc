// What a destroyed prop leaves behind. The original swaps the feature for the
// damaged one that its record names: a u16 at byte 60 of each 86-byte row in
// XCOM3/MAPS/<set>/MAPUNITS/FEATMAP.DAT. A feature that names none just vanishes.

// The library model of each damaged feature, and the atlas numbers of the
// features on the maps that become it.
const remains={
    '03':{
        // 03F5 to 03F9
        'hospital-rubble-slabs':'89-90 95-96 102-103 105-106 111 116 120-121 131-132 137-138 145 150-151 160-161 166-167 183 186 194 205 212-214',
        'hospital-rubble-spike':'85 91 97 104 107 117 133 139 142 146 152 156 162 168 174 177 184 188 195 215',
        'hospital-rubble-mound':'86 92 99 122 128 134 147 153 157 163 169 178 192 210 216',
        'hospital-rubble-pillar':'87 93 98 100 109 114 118 123 129 135 140 143 148 154 158 164 170 179 181 190 193 204 211',
        'hospital-rubble-scatter':'88 94 101 110 115 119 130 136 141 144 149 155 159 165 171 175 180 182 185'
    }
};

/** Each model a tileset's props can turn into, with the atlas numbers of those props. */
export const remainsOf=set=>Object.entries(remains[set] ?? {}).map(([model,runs])=>[model,runs.split(' ').flatMap(run=>{
    const [from,to=from]=run.split('-').map(Number);
    return Array.from({length:to-from+1},(_,i)=>from+i);
})]);

/** The piles to draw once these parts are gone. `wrecked` holds those that were shot
 *  or blown up. A pile needs the floor it lies on, so it goes when that does. */
export function piles({size:[w,h],instances,remains:meshes}, removed, wrecked) {
    if (!meshes?.size || !wrecked?.size) return [];
    const key=s=>(instances[4*s+2]*h+instances[4*s+1])*w+instances[4*s], floors=new Set(), found=[];
    for (let s=0;s<instances.length/4;s++) if (!(instances[4*s+3]&3) && !removed.has(s)) floors.add(key(s));
    for (const s of wrecked) {
        const code=instances[4*s+3], mesh=(code&3)===3 && meshes.get(code>>3);
        if (mesh && floors.has(key(s))) found.push({...mesh,cell:[...instances.subarray(4*s,4*s+3)]});
    }
    return found;
}

/** The ids, as in world(), of the props that turned into a pile. `removed` lists the
 *  parts in the order they went. A prop whose floor went first never left a pile. */
export function piled({size:[w,h],instances,remains:meshes}, removed, wrecked) {
    const ids=new Set();
    if (!meshes?.size || !wrecked?.size) return ids;
    const key=s=>(instances[4*s+2]*h+instances[4*s+1])*w+instances[4*s], floors=new Set();
    for (let s=0;s<instances.length/4;s++) if (!(instances[4*s+3]&3)) floors.add(key(s));
    for (const s of removed) {
        const code=instances[4*s+3], kind=code&3;
        if (!kind) floors.delete(key(s));
        else if (kind===3 && wrecked.has(s) && meshes.has(code>>3) && floors.has(key(s))) ids.add(4*key(s)+3);
    }
    return ids;
}
