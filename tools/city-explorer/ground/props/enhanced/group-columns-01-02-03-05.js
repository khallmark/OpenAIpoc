// Columns, piers, poles and posts, from models/source/columns_01_02_03_05.py. The maps
// stack them storey on storey, so a shaft fills its tile from edge to edge and has
// nothing dark under it. The timber posts stand off the middle, at the near left side.
const each=(models,at=[12,12,0])=>Object.entries(models).flatMap(([model,tags])=>
    tags.split(' ').map(tag=>({model,cells:{[tag]:[0,0,0]},at})));
const POST=[10.2,18.2,0];

export default {
    runs:{
        1:'220:01F61-63 248:01F93 292:01F142-143 337:01F193 338:01F193',
        2:'245:02F44-45 284:02F86-87',
        3:'98:03F34',
        5:'150:03F34 231:05F105-106',
        6:'247:03F34',
        10:'234:03F34',
        11:'122:03F34',
        15:'157:15F1 221:15F72-73',
        21:'188:21F109-110',
        22:'137:02F86-87 196:03F34',
        23:'207:03F34 224:23F109-110 246:02F86-87 334:23F225-226',
        25:'120:05F105-106',
        26:'137:03F34 138:02F86-87',
        27:'215:02F86-87',
        30:'62:03F34 132:02F86-87',
        32:'119:03F34',
        33:'132:02F86-87',
    },
    kinds:[
        {name:'Column shaft',placed:2461,hangs:true,copies:[
            ...each({
                'steel-pillar':'02F86 05F105','green-steel-pillar':'21F109','bronze-column':'01F62',
                'chrome-pole':'01F63 15F1','yellow-pole':'23F225','brown-pole':'23F226','box-mast':'03F34',
                'blue-stone-pillar':'01F93','sandstone-pier':'01F143 15F73','tiled-pier':'01F193',
            }),
            ...each({'timber-post':'02F45 23F110'},POST),
        ]},
        {name:'Column foot',placed:755,copies:[
            ...each({
                'steel-pillar-foot':'02F87 05F106','green-steel-pillar-foot':'21F110','bronze-column-foot':'01F61',
                'sandstone-pier-arched':'01F142 15F72',
            }),
            ...each({'timber-post-foot':'02F44 23F109'},POST),
        ]},
    ],
};
