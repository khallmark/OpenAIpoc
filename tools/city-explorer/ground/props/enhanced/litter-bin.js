// From models/source/litter_bins.py.
const looks={
    'litter-bin-brass':['03F104','05F39','08F22'],
    'litter-bin-blue':['10F106','15F59'],
    'litter-bin-blue-steel':['07F80'],
};
export default {
    name:'Litter bin',
    model:'litter-bin',
    models:Object.fromEntries(Object.entries(looks).flatMap(([model,tags])=>tags.map(tag=>[tag,model]))),
};
