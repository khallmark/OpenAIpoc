// Shutters and blinds on both faces of a wall, from models/source/slatted_walls.py.
// The wall stays as painted behind them. Each entry is a wall sprite, and whether its
// model stands the other way round, which moves a handle or a broad edge to the other end.
const on=list=>Object.entries(list).map(([tag,[model,turned=0]])=>
    ({model,cells:{[tag]:[0,0,0]},...(tag[2]==='L' ? {at:[1.5,12,0],yaw:turned} : {at:[12,1.5,0],yaw:90+turned})}));
// They reach past the back of the wall, into the next tile.
const kind=(name,placed,over,list)=>({name,placed,wall:true,hangs:true,over,copies:on(list)});

export default {
    runs:{12:'170:12R38-39 174:12R42 178:12R46',28:'114:28L23 171:28L98 192:28R18 199:12R38-39',35:'122:35R23',58:'119:58L40 146:58R35'},
    kinds:[
        kind('Roller shutter',448,1.1,{'12R42':['roller-shutter-steel'],'12R46':['roller-shutter-steel'],'35R23':['roller-shutter-tube']}),
        kind('Window shutter',540,1.1,{'28R18':['window-shutter-brown'],'28L23':['window-shutter-brown'],'28L98':['window-shutter-mossy']}),
        kind('Door with a blind',50,3,{'12R39':['shop-door-blind'],'12R38':['shop-door-blind',180]}),
        kind('Broken window shutter',17,1.1,{'58R35':['window-shutter-broken'],'58L40':['window-shutter-broken',180]})
    ],
};
