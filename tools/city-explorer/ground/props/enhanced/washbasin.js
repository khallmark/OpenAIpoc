// From models/source/washbasin_counters.py. Each building has its own tiles and
// counter, and the two full ones hold water.
const looks={
    'washbasin-white':['01F140','01F141','03F97','03F98','06F70','08F25'],
    'washbasin-blue-grout':['02F112','02F113','05F43'],
    'washbasin-blue-top':['10F104','10F105'],
    'washbasin-full':['04F35','04F36','07F77'],
    'washbasin-full-pale':['11F53','11F54'],
};
export default {
    name:'Washbasin',
    models:Object.fromEntries(Object.entries(looks).flatMap(([model,tags])=>tags.map(tag=>[tag,model]))),
};
