// The stepped skin of the Alien Battleship's roof, from models/source/ufo_hull_57.py.
// A block stands on the storey's own zero and fills its tile, so all of them meet.
const heights=[2,4,8,12,14,18];
const blocks=(name,placed,model,first)=>({
    name, placed,
    copies:heights.map(height=>({model:model+height,cells:{[`57F${first-height/2}`]:[0,0,0]},at:[12,12,0]})),
    hangs:true,
});

export default {
    runs:{57:'108:57F2 110:57F4-5 113:57F7 115:57F9-10 118:57F12 120:57F14-15 123:57F17 125:57F19-20'},
    kinds:[
        blocks('Battleship hull',1983,'battleship-hull-',11),
        blocks('Battleship ruddy hull',409,'battleship-hull-ruddy-',21),
    ],
};
