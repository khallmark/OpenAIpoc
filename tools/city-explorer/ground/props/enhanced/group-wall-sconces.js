// Sconces on walls, from models/source/wall_sconces.py. Each entry is a wall sprite, how
// far along the wall its mount sits and how high. A right wall mirrors the left one.
const face=3;
const on=list=>Object.entries(list).map(([tag,[along,height,model]])=>
    ({model,cells:{[tag]:[0,0,0]},at:[face,along,height],...(tag[2]==='R' && {mirrored:true})}));
const cone='wall-cone-lamp', blue='wall-uplighter-blue', white='wall-uplighter-white', brass='wall-scroll-lamp-brass', silver='wall-scroll-lamp-silver';

export default {
    runs:{8:'102:08L20 147:08R20',10:'120:10L47-48 192:10R46-47',12:'86:12L25 94:10L47 112:12L53 158:12R23 164:10R46 181:12R49',
        15:'81:12L25 146:12R23',28:'113:28L22 191:28R17',35:'124:35R25'},
    kinds:[
        {name:'Cone wall lamp',placed:192,wall:true,hangs:true,copies:on({'28L22':[14.2,8.9,cone],'28R17':[14,8.9,cone]})},
        {name:'Wall uplighter',placed:243,wall:true,hangs:true,copies:on({
            '10L47':[12.5,9.25,blue],'10R46':[13.5,9.25,blue],'10L48':[12.5,6.8,blue],'10R47':[13.5,6.8,blue],
            '08L20':[13.5,9.4,blue],'08R20':[13.5,8.9,blue],'35R25':[14.9,8.9,white]
        })},
        {name:'Scroll wall lamp',placed:67,wall:true,hangs:true,copies:on({
            '12L25':[14.8,17.6,brass],'12R23':[14.5,17.75,brass],'12R49':[12.3,16.2,brass],'12L53':[14.8,17.1,silver]
        })}
    ],
};
