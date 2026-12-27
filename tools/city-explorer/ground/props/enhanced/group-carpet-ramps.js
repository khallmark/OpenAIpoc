// Carpeted ramps, from models/source/carpet_ramps.py, and the lower half of a ramp of the
// People Tubes, from tube_ramp_lower.py. A model climbs along x and starts at the zero of
// its storey, below the floor slab, like the ramps of the original.
const ramps=(model,tags)=>Object.entries(tags).map(([tag,yaw])=>({model,cells:{[tag]:[0,0,0]},yaw,at:[12,12,0]}));

export default {
    runs:{8:'259:08F125-132',35:'157:35F28'},
    kinds:[
        // They climb along x at 0 and along y at 90, and the other way at half a turn more.
        {name:'Carpet ramp',placed:282,copies:[
            ...ramps('carpet-ramp-lower',{'08F125':180,'08F132':0}),
            ...ramps('carpet-ramp-upper',{'08F126':180,'08F131':0}),
            ...ramps('carpet-ramp-dark-lower',{'08F130':90}),
            ...ramps('carpet-ramp-dark-upper',{'08F129':90}),
            ...ramps('carpet-ramp-gold-lower',{'08F127':-90}),
            ...ramps('carpet-ramp-gold-upper',{'08F128':-90}),
            ...ramps('tube-ramp-far-lower',{'35F28':90}),
        ]},
    ],
};
