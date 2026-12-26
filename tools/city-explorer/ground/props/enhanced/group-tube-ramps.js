// Ramps and the sloping roof edge of the People Tubes, from models/source/tube_ramps.py.
// Every half climbs along x at 0 and along y at 90. Its heights count from the storey's
// zero. Each is an object of its own, because the maps also end a run after one half. The
// foot leans a hair out of its tile to cover the edge of the floor, so the kinds have `over`.
const climbs=(model,tags)=>Object.entries(tags).map(([tag,yaw])=>({model,cells:{[tag]:[0,0,0]},yaw,at:[12,12,0]}));

export default {
    runs:{35:'151:35F21-22 154:35F24 155:35F26-27 164:35F41 165:35F44'},
    kinds:[
        {name:'Tube ramp',placed:84,over:1,copies:[
            ...climbs('tube-ramp-lit-lower',{'35F21':-90}),
            ...climbs('tube-ramp-lit-upper',{'35F22':-90}),
            ...climbs('tube-ramp-shaded-lower',{'35F24':180}),
            ...climbs('tube-ramp-shaded-upper',{'35F26':180}),
            ...climbs('tube-ramp-far-upper',{'35F27':90}),
        ]},
        {name:'Tube roof edge',placed:420,over:1,copies:climbs('tube-roof-edge',{'35F41':0,'35F44':180})},
    ],
};
