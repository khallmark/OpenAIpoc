// Side walls of the Base's stairs and the glazed door of the Construction Yard, from
// models/source/base_stair_walls.py and construction_door.py. Each replaces a whole wall
// part. The models run along x on the middle of the wall, which is 3 steps thick.
const walls=(model,tags)=>Object.entries(tags).map(([tag,yaw])=>
    ({model,cells:{[tag]:[0,0,0]},yaw,at:tag[2]==='L' ? [1.5,12,0] : [12,1.5,0]}));

export default {
    runs:{27:'44:27L3',37:'121:37L17 123:37L19 128:37L26-27 133:37L32-33 215:37R17 222:37R26 224:37R28-29'},
    kinds:[
        // They climb along x at 0 and along y at 90, and come down at half a turn more.
        {name:'Base stair wall',placed:70,fence:true,copies:[
            ...walls('base-stair-wall-upper-shade',{'37L17':90,'37L32':90,'37L19':-90,'37L33':-90}),
            ...walls('base-stair-wall-lower-shade',{'37L26':90,'37L27':-90}),
            ...walls('base-stair-wall-upper-light',{'37R28':0,'37R29':180}),
            ...walls('base-stair-wall-lower-light',{'37R17':0,'37R26':180}),
        ]},
        {name:'Construction door',placed:24,fence:true,copies:walls('construction-door',{'27L3':90})},
    ],
};
