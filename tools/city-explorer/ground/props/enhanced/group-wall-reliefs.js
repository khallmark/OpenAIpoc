// Gilded sconces on the walls of the smart apartments. Each entry is a wall sprite,
// how far along the wall its model sits and how high. The wall stays as painted, with
// the light around the sconce and the rails that run on into the next walls.
const face=3;
const on=list=>Object.entries(list).map(([tag,[along,height]])=>
    ({cells:{[tag]:[0,0,0]},at:[face,along,height],mirrored:tag[2]==='R'}));

export default {
    runs:{15:'61:15L12-13 119:15R12-13'},
    kinds:[
        {name:'Wall sconce',placed:202,wall:true,hangs:true,model:'wall-relief-sconce',copies:on({'15L13':[12.6,9.3],'15R13':[12.6,9.3]})},
        {name:'Hooped wall sconce',placed:129,wall:true,hangs:true,model:'wall-relief-hoop',copies:on({'15L12':[13.2,11.8],'15R12':[13.2,11.8]})}
    ],
};
