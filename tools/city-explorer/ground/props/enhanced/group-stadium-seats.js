// The Astrodome's stands, from models/source/stadium_seats.py: two chairs on each tile,
// on the floor or on a tier. The chairs of the top tier reach into the storey above,
// where the maps have a sprite for the tips of their backs, or nothing.

const at=[12,12,0];
const row=(model,yaw,tag)=>({model:`stadium-seats-${model}`,cells:{[tag]:[0,0,0]},yaw,at});
const top=(model,yaw,tag,tips)=>[
    {model:`stadium-seats-${model}`,cells:{[tag]:[0,0,0],[tips]:[0,0,1]},yaw,at},
    {...row(model,yaw,tag),rises:1},
];

export default {
    runs:{10:'385:10F212-222 399:10F226'},
    kinds:[
        {name:'Stadium seats',placed:952,copies:[
            row('across-floor',270,'10F212'),row('across-low',270,'10F213'),{...row('across-middle',270,'10F214'),rises:1},
            ...top('across-high',270,'10F215','10F216'),...top('away-high',90,'10F219','10F226'),
            row('down-floor',180,'10F217'),row('down-low',180,'10F218'),{...row('down-middle',180,'10F220'),rises:1},
            ...top('down-high',180,'10F221','10F222'),
        ]},
    ],
};
