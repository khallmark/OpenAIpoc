// Railings of the Robot Factory, from models/source/robot_railings.py. They stand like
// those in group-railings.js: a model runs along x on the middle of its tile's edge, 13
// steps along and one step in, so its ends meet the next railing's.
const rails=(model,tags)=>Object.entries(tags).map(([tag,yaw])=>
    ({model,cells:{[tag]:[0,0,0]},yaw,at:tag[2]==='L' ? [1,13,0] : [13,1,0]}));

export default {
    runs:{
        23:'44:23L11-13 48:23L15-17 76:23L57 91:23R12-18',
    },
    kinds:[
        {name:'Striped railing',placed:863,fence:true,over:2,copies:[
            ...rails('robot-railing',{'23L11':90,'23R12':0}),
            // On stairs they climb along x at 0 and along y at 90, and come down at half a turn more.
            ...rails('robot-railing-stairs',{'23L15':90,'23L16':-90,'23R18':0,'23R16':180}),
            ...rails('robot-railing-stairs-below',{'23L17':-90,'23R17':0,'23R15':180}),
            // 23L13 is 23L57 drawn two steps lower. The maps have one, inside a covered pit.
            ...rails('robot-railing-stairs-above',{'23L13':90,'23L57':90,'23L12':-90,'23R13':0,'23R14':180}),
        ]},
    ],
};
