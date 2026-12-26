// Service robots of the Appliances and Robot Factories, from models/source/service_robots.py.
// Two are robots that other buildings have as well. As in group-robots.js, one that
// faces right in the sprites has a mirrored model, turned to face down the x axis.

const front=(tag,at,model)=>({cells:{[tag]:[0,0,0]},at,model}), side=(...copy)=>({...front(...copy),yaw:-90});

export default {
    breaks:'metal',
    runs:{'21':'146:21F43-50','23':'184:21F43-50'},
    kinds:[{
        name:'Service tank cleaner',
        placed:107,
        copies:[front('21F43',[16.7,11.2],'tank-cleaner-teal'),front('21F46',[15.4,12.9],'tank-cleaner-pink'),
            side('21F47',[12.2,15],'tank-cleaner-pink-mirrored')],
    },{
        name:'Service console android',
        placed:168,
        copies:[front('21F44',[14.5,11.8],'console-android-teal'),side('21F45',[11.05,14.55],'console-android-teal-mirrored'),
            front('21F48',[14.55,12],'console-android-pink'),side('21F49',[11.8,14.5],'console-android-pink-mirrored')],
    },{
        name:'Service helmet cleaner',
        placed:32,
        copies:[front('21F50',[13.2,12.3],'helmet-cleaner')],
    }],
};
