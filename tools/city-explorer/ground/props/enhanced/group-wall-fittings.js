// Alarms and light tubes on walls, and the shell of the park's low parapet. Like the
// lamps in group-wall-lamps.js they share the slot of a wall, which stays as painted.
// `at` is for a left wall: out from it, along it and up. Right walls show the mirror
// image. The numbers after a model move one sprite along and up.
const on=(at,sprites)=>Object.entries(sprites).map(([tag,[model,along=0,rise=0]])=>
    ({model,cells:{[tag]:[0,0,0]},at:[at[0],at[1]+along,at[2]+rise],...(tag[2]==='R' && {mirrored:true})}));
const face=3, copper='wall-alarm-copper', maroon='wall-alarm-maroon', bow='wall-bow-lamp', peach='wall-bow-lamp-peach', parapet='park-parapet';

export default {
    runs:{2:'99:02L27 165:02R22',4:'55:04L6 118:04R7',8:'91:08L8 137:08R8',11:'66:11L50 93:11R28',12:'76:12L11 147:12R10',35:'67:35L3 105:35R3'},
    kinds:[
        {name:'Wall alarm',placed:505,wall:true,hangs:true,copies:on([face,11.5,10.2],
            {'02L27':[copper,-1],'02R22':[copper,1],'04L6':[maroon,-1],'04R7':[maroon,1,1.25]})},
        {name:'Bow wall lamp',placed:179,wall:true,hangs:true,copies:on([face,11.5,10.2],
            {'12L11':[bow],'12R10':[bow],'08L8':[bow],'08R8':[bow,.5,.3],'35L3':[peach],'35R3':[peach,.5,.3]})},
        // Two sides meet in a corner tile, so one coping lies a hair above the other.
        {name:'Park parapet',placed:120,wall:true,hangs:true,over:1,copies:on([0,12,0],{'11L50':[parapet],'11R28':[parapet,0,.05]})}
    ],
};
