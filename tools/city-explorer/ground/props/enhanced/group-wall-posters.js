// Posters on walls. A model is two tiles wide, and each wall sprite shows its own half.
// The painted wall stays behind it.
const face=3;
const half=(tag,model,right)=>({model,cells:{[tag]:[0,0,0]},tile:[0,0,0],
    ...(tag[2]==='L' ? {at:[face,right ? 24 : 0,0]} : {at:[right ? 0 : 24,face,0],yaw:90})});
const pair=(model,...pairs)=>pairs.flatMap(([left,right])=>[half(left,model,false),half(right,model,true)]);

export default {
    runs:{12:'90:12L29-30 183:12R52-53',28:'93:28L1-4 175:28R1-4'},
    kinds:[
        {name:'Film poster',placed:116,wall:true,hangs:true,copies:[
            ...pair('wall-poster-film-shaded',['12L29','12L30']),...pair('wall-poster-film',['12R53','12R52']),
            ...pair('wall-poster-film-faded',['28R4','28R3']),
            ...pair('wall-poster-film-greyed',['28L2','28L4'])
        ]},
        // The left walls show the same paper in shade.
        {name:'Torn paper wall',placed:30,wall:true,hangs:true,copies:[
            ...pair('wall-poster-bills',['28R1','28R2']),...pair('wall-poster-bills-shaded',['28L3','28L1'])
        ]}
    ],
};
