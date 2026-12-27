// The gold ring round the atrium of the People Tubes, from models/source/tube_panels.py.
// Each file is one tile of the north-east quarter. The far end of a quarter is its near end
// in a mirror, and the south-east quarter is the north-east one after a quarter turn. Ends
// are cut toward the middle of the ring, so a panel reaches up to two steps past its tile.
// It stands on another panel or over a gap, so `hangs` keeps its foot as light as its top.
const panel=(model,tags)=>Object.entries(tags).map(([tag,pose])=>({model:`tube-panel-${model}`,cells:{[tag]:[0,0,0]},at:[12,12,0],...pose}));
const north={yaw:0}, east={yaw:180,mirrored:true}, south={yaw:90}, west={yaw:90,mirrored:true};

export default {
    runs:{35:'180:35F66-79'},
    kinds:[{name:'Tube panel',placed:116,over:2,hangs:true,copies:[
        ...panel('side',{'35F66':north,'35F72':east,'35F73':south,'35F79':west}),
        ...panel('near',{'35F67':north,'35F71':east,'35F74':south,'35F78':west}),
        ...panel('bend',{'35F68':north,'35F70':east,'35F75':south,'35F77':west}),
        ...panel('corner',{'35F69':north,'35F76':south}),
    ]}],
};
