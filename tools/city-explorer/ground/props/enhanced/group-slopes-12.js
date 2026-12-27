// Carpeted ramps of the shopping mall, from models/source/slopes_12.py. The model climbs
// along x at 0 and along y at 90. Its top is the plane that the maps always had, and each
// half stands alone, so one can break without the other. In their own sprites the ramps
// that climb away from the original camera show a sliver of the brown carpet too.
const ramps=(color,half,tags)=>Object.entries(tags).map(([tag,yaw])=>
    ({model:`mall-ramp-${color}-${half}`,cells:{[tag]:[0,0,0]},yaw,at:[12,12,0]}));

export default {
    runs:{12:'234:12F50-57'},
    kinds:[{name:'Carpeted ramp',placed:240,copies:[
        ...ramps('gold','lower',{'12F50':-90}), ...ramps('gold','upper',{'12F51':-90}),
        ...ramps('brown','lower',{'12F52':180,'12F55':90,'12F57':0}),
        ...ramps('brown','upper',{'12F53':180,'12F54':90,'12F56':0}),
    ]}],
};
