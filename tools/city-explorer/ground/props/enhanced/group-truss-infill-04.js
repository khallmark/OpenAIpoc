// The steel truss that fills the space under floors, from models/source/foundation_truss.py.
// Several sprites of one tileset hold the same picture. A last number of 0 in `at` starts
// the model at the bottom of its storey, so that a stack has no gaps between floors.
const same=(...sprites)=>sprites.map(sprite=>`${sprite}:04F184`).join(' ');

export default {
    runs:{
        4:same(301,302,303,304),
        12:same(392),
        20:same(202,203),
        23:same(328,329,330,331,332,333),
        26:same(312),
        30:same(162),
        33:same(205),
        36:same(153),
        50:same(269,270,271),
    },
    kinds:[
        {name:'Foundation truss',placed:53447,hangs:true,copies:[{model:'foundation-truss',at:[12,12,0],cells:{'04F184':[0,0,0]}}]},
    ],
};
