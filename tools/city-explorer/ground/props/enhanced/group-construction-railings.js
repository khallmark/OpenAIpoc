// Railings of the construction site, from models/source/construction_railings.py. They stand
// and turn like the blue ones in group-railings.js, whose sprites have the same outlines.
const rails=(model,tags)=>Object.entries(tags).map(([tag,yaw])=>
    ({model,cells:{[tag]:[0,0,0]},yaw,at:tag[2]==='L' ? [1,13,0] : [13,1,0]}));

export default {
    runs:{
        27:'72:27L32 76:27L36-38 128:27R33-38',
        30:'46:30R27',
    },
    kinds:[
        {name:'Construction railing',placed:3096,fence:true,over:2,copies:[
            ...rails('construction-railing',{'27L32':90,'27R33':0}),
            ...rails('construction-railing-stairs',{'27L36':-90,'27R36':0,'27R37':180}),
            ...rails('construction-railing-stairs-below',{'27L37':-90,'27R35':0,'27R38':180}),
            ...rails('construction-railing-stairs-above',{'27L38':-90,'27R34':0}),
        ]},
        // The Warehouse has 02R8 once more, drawn four pixels higher. At the height of the
        // others its handrail runs on into the railing beside it.
        {name:'Warehouse stair railing',placed:1,fence:true,over:2,copies:rails('deck-railing-stairs-above',{'30R27':0})},
    ],
};
