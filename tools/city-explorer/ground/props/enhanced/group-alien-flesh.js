// The flesh that the alien rooms are cut from, from models/source/alien_flesh.py. A
// block is drawn from the storey's own zero, so that it stands on the one below. Its
// opposite side is the same block at half a turn. The walls keep their own light.
const blocks=(name,placed,models)=>({
    name, placed, dull:true,
    copies:Object.entries(models).flatMap(([model,tags])=>Object.entries(tags).map(([tag,yaw])=>
        ({model:`alien-${model}`,cells:{[tag]:[0,0,0]},at:[12,12,0],yaw}))),
});

export default {
    runs:{
        43:'74:43F2-3 76:43F5 77:43F8-11 89:43F27 95:43F39 97:43F41-42 101:43F45-47 178:43F195-197',
        44:'108:44F27 117:44F46-47',
        45:'85:45F39 87:45F41 90:45F45 91:44F46',
        46:'99:46F3',
        47:'68:47F2 69:46F3 71:47F5-6 74:47F8-11 98:45F41 99:47F42 102:44F47',
    },
    kinds:[
        blocks('Alien flesh wall',267,{
            'mauve-wall-y':{'43F3':0,'43F2':180},'mauve-wall-x':{'43F5':180},
            'green-wall-y':{'46F3':0,'47F2':180},'green-wall-x':{'47F6':0,'47F5':180}}),
        blocks('Alien flesh nose',280,{
            'mauve-nose-x':{'43F8':0,'43F10':180},'mauve-nose-y':{'43F9':0,'43F11':180},
            'green-nose-x':{'47F8':0,'47F10':180},'green-nose-y':{'47F9':0,'47F11':180}}),
        blocks('Alien flesh corner',51,{
            'mauve-outer-corner':{'43F39':0},'mauve-under-corner':{'43F41':0},'mauve-inner-corner':{'43F27':0},
            'green-outer-corner':{'45F39':0},'green-under-corner':{'45F41':0},'green-inner-corner':{'44F27':0}}),
        blocks('Alien flesh ledge',52,{
            'mauve-ledge-y':{'43F42':0},'mauve-ledge-x':{'43F47':0},'mauve-leg-x':{'43F45':0},'mauve-leg-y':{'43F46':0},
            'green-ledge-y':{'47F42':0},'green-ledge-x':{'44F47':0},'green-leg-x':{'45F45':0},'green-leg-y':{'44F46':0}}),
        blocks('Alien ribbed ramp',32,{
            'rib-ramp':{'43F195':0},'rib-crest':{'43F196':0},'rib-crest-end':{'43F197':0}}),
    ],
};
