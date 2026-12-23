// Fairground and stage pieces. The shapes are GLBs from models/source/. Each is
// built from its storey's own zero, so every copy names its height.
const turned=(tags,at)=>Object.entries(tags).map(([tag,yaw])=>({cells:{[tag]:[0,0,0]},yaw,at}));
const middle=[12,12,0];

export default {
    runs:{8:'228:08F94-100',10:'408:10F235-248',11:'115:11F10'},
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
        copies:turned({'10F236':0,'10F238':90,'10F240':180,'10F245':-90},middle),
    },{
        name:'Arena lamp bank',
        placed:22,
        hangs:true,
        model:'arena-lamp-bank',
        copies:turned({'10F235':0,'10F244':-90},middle),
    },{
        name:'Arena loudspeaker',
        placed:22,
        hangs:true,
        model:'arena-loudspeaker',
        copies:turned({'10F239':0,'10F237':-90},middle),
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
        name:'Park generator end',
        placed:9,
        model:'park-generator-end',
        copies:[{cells:{'11F10':[0,0,0]},at:middle}],
    }],
};
