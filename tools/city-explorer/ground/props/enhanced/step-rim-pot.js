// A tall pot whose upper half steps out into a wide hollow bowl. Three sizes,
// in black and white. The foot reaches below the floor line, so it also rests
// on a belt.
const pot=(k,size)=>k.lathe([[7.4,-2/size],[7.5,7.6],[8.2,8.3],[10,9],[10.45,9.6],[10.45,14.6],[10.1,15.1],
    [9.2,14.9],[8.9,10.4],[6.4,8.4],[5.9,4],[0,3.6]].map(([r,z])=>[r*size,z*size]),band=>band<6 ? 'body' : 'inside',{sides:size>.9 ? 30 : size>.6 ? 24 : 7});

const black={body:241,inside:243}, white={body:230,inside:222};

export default {
    name:'Step-rim pot',
    placed:111,
    copies:[
        {cells:{'21F171':[0,0,0]},at:[12.5,11.5],shape:1,look:black},
        {cells:{'21F172':[0,0,0]},at:[11,11],shape:.69,look:white},
        {cells:{'21F173':[0,0,0]},at:[17,17],shape:.48,look:white},
        {cells:{'21F174':[0,0,0]},at:[18,18],shape:.48,look:black},
    ],
    surface:key=>key==='inside' ? 'matte' : 'plastic',
    build:pot,
};
