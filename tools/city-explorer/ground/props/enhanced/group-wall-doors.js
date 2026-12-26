// The Temple of Sirius' double doors. The wall keeps its red paint, and each of the four
// sprites of a door has its own part of the ring, the seam and the jambs.
const face=3, parts=['near-lower','far-lower','near-upper','far-upper'];
// A piece is as wide as its tile. On a right wall it is turned, and starts at the far side.
// The lower ones go on in the storey above.
const door=(side,sheet,first,pose)=>parts.map((part,n)=>
    ({model:`wall-door-${side}-${part}`,cells:{[sheet+(first+n)]:[0,0,0]},...(n<2 && {tile:[0,0,0],size:[1,1,2]}),...pose}));

export default {
    runs:{36:'35:36L56-59 77:36R55-58'},
    kinds:[
        {name:'Temple double door',placed:224,wall:true,hangs:true,copies:[
            ...door('left','36L',56,{at:[face,0,0]}),
            ...door('right','36R',55,{at:[24,face,0],yaw:90})
        ]}
    ],
};
