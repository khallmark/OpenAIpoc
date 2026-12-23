// A low green loader driven by a red robot, built into its seat. It stands in four
// facings, and one of them also comes with a mast and a fork. The rear tile is
// shared by both, and one map leaves it standing alone.
export default {
    name:'Robot loader',
    placed:125,
    model:'robot-loader',
    copies:[
        {cells:{'08F43':[0,0,0],'08F42':[0,1,0]}},
        {cells:{'08F39':[0,0,0],'08F38':[0,1,0]},yaw:180},
        {cells:{'08F45':[0,0,0],'08F44':[1,0,0]},yaw:-90},
        {cells:{'08F41':[0,0,0],'05F20':[1,0,0]},yaw:90},
        {cells:{'05F19':[0,0,0],'05F20':[1,0,0]},yaw:90,model:'robot-loader-fork'},
        {cells:{'05F20':[0,0,0]},yaw:90,model:'robot-loader-rear'},
    ],
};
