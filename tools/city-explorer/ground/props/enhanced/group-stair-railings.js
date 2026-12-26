// More railings, placed like those in group-railings.js: along x on the middle of the
// tile's edge, 13 steps along and one step in. On stairs they climb along x at 0 and
// along y at 90, and come down at half a turn more.
const rails=(model,tags)=>Object.entries(tags).map(([tag,yaw])=>
    ({model,cells:{[tag]:[0,0,0]},yaw,at:tag[2]==='L' ? [1,13,0] : [13,1,0]}));

export default {
    runs:{
        5:'75:05L34 77:05L36 79:05L38 133:05R39-40',
        8:'157:05R39-40',
        10:'177:05R39-40',
        18:'80:05L34 82:05L36 84:05L38',
        21:'47:05L36 49:05L38 93:05R39-40',
        25:'57:25L33-39 87:25R33',
        26:'90:05R39-40',
        32:'94:05R39-40',
        33:'61:05R39-40',
        50:'111:05L36 113:05L38 169:05R39-40',
    },
    kinds:[
        // The sprites of 02L10, 02L12, 02L14, 02R10 and 02R11 again, but for a few pixels.
        {name:'Stair railing',placed:437,fence:true,over:2,copies:[
            ...rails('deck-railing-stairs',{'05L36':90,'05R40':180}),
            ...rails('deck-railing-stairs-below',{'05L38':-90,'05R39':180}),
            ...rails('deck-railing-stairs-above',{'05L34':90}),
        ]},
        {name:'Flyer Factory railing',placed:270,fence:true,over:2,copies:[
            ...rails('flyer-railing',{'25L33':90,'25R33':0}),
            ...rails('flyer-railing-stairs',{'25L37':90,'25L38':-90}),
            ...rails('flyer-railing-stairs-below',{'25L36':90,'25L39':-90}),
            ...rails('flyer-railing-stairs-above',{'25L35':90,'25L34':-90}),
        ]},
    ],
};
