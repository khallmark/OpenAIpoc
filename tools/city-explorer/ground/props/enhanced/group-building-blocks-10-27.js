// Building blocks of the Astrodome and the Construction site. The rock's corners come from
// models/source/rock_spire_10.py. A third number of 0 in `at` starts a block at the bottom
// of its storey, so that it closes against the one below.
const middle=[12,12,0];
const turned=(model,tags)=>Object.entries(tags).map(([tag,yaw])=>({model,cells:{[tag]:[0,0,0]},yaw,at:middle}));

export default {
    runs:{10:'265:10F73-82',27:'165:27F30'},
    kinds:[
        {name:'Rock corner',placed:85,hangs:true,copies:[
            ...turned('rock-spire-point',{'10F75':0,'10F78':90,'10F76':180,'10F77':-90}),
            ...turned('rock-spire-notch',{'10F79':0,'10F81':90,'10F82':180,'10F80':-90}),
            ...turned('rock-spire-notch-low',{'10F74':180,'10F73':-90}),
        ]},
        // They stand on the storey below, so nothing is dark at their foot.
        {name:'Aggregate block',placed:80,hangs:true,copies:turned('aggregate-block',{'27F30':0})},
    ],
};
