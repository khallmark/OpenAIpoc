// Benches of public halls, from models/source/public_benches.py. A pew of the People
// Tubes fills its tile along the row. An iron bench takes two tiles.
const pew=(tag,yaw,at)=>({model:'tube-pew',cells:{[tag]:[0,0,0]},yaw,at});
const iron=(paint,tag,next,step,yaw,at)=>({model:`iron-bench-${paint}`,cells:{[tag]:[0,0,0],[next]:step},yaw,at});

export default {
    runs:{6:'221:06F11-16',35:'237:35F142-145',36:'103:06F11-16'},
    kinds:[
        {name:'Tube pew', placed:116, copies:[
            pew('35F142',0,[12,17.4]),pew('35F143',180,[12,17.4]),pew('35F144',90,[17.4,12]),pew('35F145',270,[17.4,12]),
        ]},
        {name:'Iron bench', placed:75, copies:[
            iron('burgundy','06F11','06F12',[0,1,0],90,[9.7,23.01]),
            iron('burgundy','06F13','06F14',[0,1,0],270,[14.5,24.99]),
            iron('tan','06F15','06F16',[1,0,0],0,[24.99,14.4]),
        ]},
    ],
};
