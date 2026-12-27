// Four turns of a pillar, and the matching corners and straight runs under
// a floor. See models/source/flesh_rounds.py. All heights start at storey zero.
// A half turn keeps the dark cut on x and the violet one on y.
const pieces=(tint,set,...numbers)=>numbers.map(n=>{
    const opposite={16:14,53:49,...(tint==='mauve' && {55:52,56:50})}[n];
    return {cells:{[`${set}F${n}`]:[0,0,0]},model:`alien-round-${tint}-${opposite ?? n}`,
        at:[12,12,0],yaw:opposite ? 180 : 0};
});
const kind=(name,placed,...copies)=>({name,placed,hangs:true,dull:true,copies:copies.flat()});

export default {
    runs:{
        39:'68:39F14-16 75:39F21 84:39F49-56',
        40:'83:40F14-16 90:39F21',
        41:'88:39F21',
        42:'109:42F14-15 115:39F21 123:42F49-53 128:39F54-56',
        43:'81:43F14-16 88:43F21 104:43F49-56',
        44:'97:44F14-16 104:39F21 120:44F49 121:39F54-55',
        45:'71:44F14-16 78:39F21 92:44F49 93:45F50-53 97:39F54-56',
        46:'100:44F15-16 106:39F21',
        47:'80:44F14 82:44F16 87:39F21 104:44F49 105:45F50-53 109:39F54-56',
    },
    kinds:[
        kind('Alien flesh pillar',1668,
            pieces('red',39,14,15,16),pieces('gold',40,14,15,16),pieces('dark',42,14,15),
            pieces('mauve',43,14,15,16,21),pieces('green',44,14,15,16),pieces('plum',39,21)),
        kind('Alien flesh hanging corner',188,
            pieces('red',39,49,51,53),pieces('dark',42,49,51,53),pieces('mauve',43,49,51,53,54),
            pieces('green',44,49),pieces('green',45,51,53),pieces('plum',39,54)),
        kind('Alien flesh rolled edge',811,
            pieces('red',39,50,52),pieces('dark',42,50,52),pieces('mauve',43,50,52,55,56),
            pieces('green',45,50,52),pieces('plum',39,55,56)),
    ],
};
