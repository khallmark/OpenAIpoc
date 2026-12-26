// Gilded sconces on the walls of the smart apartments. The wall stays as painted, with
// the light around the sconce and the rails that run on into the next walls. The staves
// of the lone sconce climb to the right on both walls, so the right wall turns it. The
// hooped one is mirrored there.
const face=3, along=13.2, height=11.8;

export default {
    runs:{15:'61:15L12-13 119:15R12-13'},
    kinds:[
        {name:'Wall sconce',placed:202,wall:true,hangs:true,model:'wall-relief-sconce',copies:[
            {cells:{'15L13':[0,0,0]},at:[face,12.6,9.3]},
            {cells:{'15R13':[0,0,0]},at:[12.6,face,9.3],yaw:90}
        ]},
        {name:'Hooped wall sconce',placed:129,wall:true,hangs:true,model:'wall-relief-hoop',copies:[
            {cells:{'15L12':[0,0,0]},at:[face,along,height]},
            {cells:{'15R12':[0,0,0]},at:[face,along,height],mirrored:true}
        ]}
    ],
};
