// A two-tile hospital bed, from models/source/exam_furniture.py. The maps also
// have its mirror image, which is a file of its own.
export default {
    name:'Treatment bed',
    placed:95,
    model:'treatment-bed',
    copies:[
        {cells:{'03F250':[0,0,0],'03F249':[0,1,0]}},
        {cells:{'03F251':[0,0,0],'03F252':[1,0,0]},yaw:270,model:'treatment-bed-mirrored'},
    ],
};
