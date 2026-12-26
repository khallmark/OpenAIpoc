// From models/source/planters.py: six plants in the boxes of the offices and the warehouse.
const sprites={
    'ficus':'06F176',
    'ficus-fresh':'30F112',
    'leafy':'06F177',
    'leafy-fresh':'30F113',
    'sparse':'06F178',
    'sparse-green':'06F181 30F118',
    'sparse-teal':'30F115',
    'slim':'06F179',
    'slim-olive':'30F116',
    'twigs':'06F180',
    'twigs-fresh':'30F117',
    'flower':'06F182',
    'flower-fresh':'30F119',
};

export default {
    name:'Planters',
    models:Object.fromEntries(Object.entries(sprites).flatMap(([id,tags])=>tags.split(' ').map(tag=>[tag,`planter-${id}`]))),
};
