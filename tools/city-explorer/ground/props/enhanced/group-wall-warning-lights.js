// The banks of red warning lights in the power station. Each entry is a wall sprite.
// The panel covers its whole tile, and the wall stays behind it. The lights sit a
// little off the middle, the same way on both walls, so the right one is mirrored.
const model='wall-warning-light-bank', at=[3,12,0];

export default {
    runs:{32:'60:32L26 91:32R27'},
    kinds:[
        {name:'Warning light bank',placed:355,wall:true,hangs:true,copies:[
            {model,cells:{'32L26':[0,0,0]},at},
            {model,cells:{'32R27':[0,0,0]},at,mirrored:true}
        ]}
    ],
};
