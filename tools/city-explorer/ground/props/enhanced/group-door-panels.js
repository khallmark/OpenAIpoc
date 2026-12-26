// What doors carry, by models/source/door_panels.py: the sign and push plate of cubicles
// and houses, the box with three lamps on concrete doors, and the warning strips of the
// blue hatch. Each entry is a wall sprite, how far along the wall the middle of its model
// sits and how high. The door stays as painted.
const face=3;
const on=list=>Object.entries(list).map(([tag,[along,height,model]])=>
    ({model,cells:{[tag]:[0,0,0]},...(tag[2]==='L' ? {at:[face,along,height]} : {at:[along,face,height],yaw:90})}));

export default {
    runs:{19:'51:19L12',21:'54:21L24 101:21R24',22:'63:22L30 110:22R30',26:'38:26L24 66:26R4 77:26R26',28:'103:28L11',30:'26:21L24 47:21R24',33:'29:33L15',35:'127:35R28'},
    kinds:[
        {name:'Door sign and push plate',placed:36,wall:true,hangs:true,copies:on({
            '28L11':[16.75,15.4,'door-fittings-olive'],'19L12':[16.75,15.4,'door-fittings-blank'],
            '33L15':[16.75,15.4,'door-fittings-red'],'35R28':[14.5,15.4,'door-fittings-scarlet']
        })},
        {name:'Lamp box on a door',placed:29,wall:true,hangs:true,copies:on({
            '21L24':[6.8,12.15,'lamp-box-left'],'26L24':[6.8,12.15,'lamp-box-left'],'22L30':[6.8,12.15,'lamp-box-green-left'],
            '21R24':[20.7,12.15,'lamp-box-right'],'26R26':[20.7,12.15,'lamp-box-right'],'22R30':[20.7,12.15,'lamp-box-green-right']
        })},
        {name:'Hatch warning strips',placed:17,wall:true,hangs:true,copies:on({'26R4':[13.7,12.7,'hatch-warning-strips']})}
    ],
};
