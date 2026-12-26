// Fairground and stage pieces, and the big generator. The shapes are GLBs from models/source/. Each is
// built from its storey's own zero, so every copy names its height.
const middle=[12,12,0];
// The arena's sprites stand about three units behind the middle of their voxel mask. The lamps go half as
// far, or they would enter the walls that share their tile.
const rig=(tags,back)=>Object.entries(tags).map(([tag,yaw])=>({cells:{[tag]:[0,0,0]},yaw,at:yaw%180 ? [12-back,12,0] : [12,12-back,0]}));
const LAMPS=1.5, SPEAKERS=2.8;
const quarters=sides=>Object.entries(sides).flatMap(([side,tags])=>tags.map((tag,i)=>
    ({model:`generator-${side}-${['front','middle','back'][i]}`,cells:{[tag]:[0,0,0]},at:middle})));

export default {
    runs:{1:'163:01F1-12',
        2:'202:01F1-12',
        3:'85:01F1-9 96:01F12',
        4:'158:01F1-9 169:01F12',
        5:'155:01F1-12',
        7:'245:01F1-9 256:01F12',
        8:'228:08F94-100',
        10:'408:10F235-248 217:01F1-12',
        11:'107:01F1-8 115:11F10 116:01F10-12',
        12:'195:01F1-9 206:01F12',
        15:'160:01F1-12',
        18:'102:01F1-12',
        19:'116:01F1-12',
        21:'154:01F1 155:01F4 156:01F7 157:01F10',
        22:'181:01F1-12',
        23:'192:01F1-12',
        25:'105:01F1-12',
        26:'123:01F1-12',
        27:'187:01F1 189:01F4',
        32:'102:01F1-12',
        33:'105:01F1-12'},
    kinds:[{
        name:'Port pylon base',
        placed:53,
        model:'port-pylon-base',
        copies:[{cells:{'08F100':[0,0,0],'08F97':[1,0,0],'08F99':[0,1,0],'08F95':[1,1,0]},at:[24,24,0]}],
    },{
        // The maps leave the shaft's back quarter empty.
        name:'Port pylon shaft',
        placed:109,
        hangs:true,
        model:'port-pylon-shaft',
        copies:[{cells:{'08F98':[0,1,0],'08F96':[1,0,0],'08F94':[1,1,0]},at:[24,24,0]}],
    },{
        // Posts stack from floor to floor, with a lamp bank or a loudspeaker on top.
        name:'Arena twin posts',
        placed:40,
        hangs:true,
        model:'arena-twin-posts',
        copies:[...rig({'10F236':0,'10F245':-90},LAMPS),...rig({'10F238':90,'10F240':180},SPEAKERS)],
    },{
        name:'Arena lamp bank',
        placed:22,
        hangs:true,
        model:'arena-lamp-bank',
        copies:rig({'10F235':0,'10F244':-90},LAMPS),
    },{
        name:'Arena loudspeaker',
        placed:22,
        hangs:true,
        model:'arena-loudspeaker',
        copies:rig({'10F239':0,'10F237':-90},SPEAKERS),
    },{
        // One set of sprites shows the goal's front and the other its back.
        name:'Ring goal',
        placed:21,
        hangs:true,
        soft:true,
        model:'ring-goal',
        copies:[{cells:{'10F242':[0,0,0],'10F241':[0,1,0]},at:[9,27,0]},{cells:{'10F247':[0,0,0],'10F246':[0,1,0]},at:[11,26.2,0],yaw:180}],
    },{
        name:'Ring goal leg',
        placed:15,
        model:'ring-goal-leg',
        copies:[{cells:{'10F243':[0,0,0]},at:[9,3,0]},{cells:{'10F248':[0,0,0]},at:[11,2.2,0]}],
    },{
        // The big generator is four quarters round a shaft, and its middle repeats.
        // The two lower left models also stand in the escalators' group.
        name:'Big generator, upper half',
        placed:2383,
        hangs:true,
        copies:quarters({'upper-right':['01F1','01F2','01F3'],'upper-left':['01F4','01F5','01F6']}),
    },{
        name:'Big generator, lower half',
        placed:1747,
        copies:[...quarters({'lower-right':['01F7','01F8','01F9'],'lower-left':['01F10','01F11','01F12']}),
            {model:'generator-lower-right-back',cells:{'11F10':[0,0,0]},at:middle}],
    }],
};
