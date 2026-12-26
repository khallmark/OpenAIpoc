// From models/source/park_shrubs.py: 17 shapes in five leaf colors, one file for each pair.
const sprites={
    'teal-vase':'01F211',
    'teal-cone':'01F212',
    'teal-column':'01F213',
    'teal-sprig':'01F214',
    'teal-ball':'01F215 01F217',
    'teal-bush':'01F216',
    'teal-mound':'01F218',
    'rust-ball':'01F219',
    'rust-mound':'01F220',
    'rust-small':'01F221',
    'rust-bush':'01F222',
    'green-crown':'04F105 04F113 07F194 11F125 12F245 28F118',
    'green-spire':'04F106 04F114 28F119',
    'green-cone':'04F116',
    'green-ball':'04F119 07F200 07F208 11F131 11F139 12F243 28F132',
    'green-column':'07F190 07F198 11F129',
    'green-sprig':'07F191 07F199',
    'green-hedge-1':'04F122 07F203 11F134 18F214',
    'green-hedge-2':'07F202 11F133',
    'green-hedge-3':'07F204 11F135 28F128',
    'green-hedge-4':'07F205 11F136 18F216 28F129',
    'deep-vase':'04F107 04F115 12F241',
    'deep-cone':'04F108 12F242',
    'deep-bush':'07F193 07F201 11F124 11F132 28F125',
    'deep-mound':'07F209 11F140 18F220 28F133',
    'deep-small':'07F210 11F141 12F244 28F134',
    'olive-ball':'11F166',
    'olive-column':'07F206 07F207 11F137 11F138',
};

// Tips that the maps stack on a taller plant rest on it at the storey's zero, two steps
// lower than on a floor. 01F214 also moves over its column, and column 11F138 under 07F199.
// 12F242 goes one step, because the Hydro-Farm plants it in deep beds as well.
const places={
    '01F212':[10.5,13.5,0],
    '01F214':[9,11,0],
    '04F108':[10.5,13.5,0],
    '04F116':[11.5,13.5,0],
    '07F191':[11,11,0],
    '07F199':[10,12,0],
    '11F138':[12,13,0],
    '11F140':[11,13,0],
    '12F242':[10.5,13.5,1],
};

export default {
    name:'Shrubs',
    places,
    models:Object.fromEntries(Object.entries(sprites).flatMap(([id,tags])=>tags.split(' ').map(tag=>[tag,`shrub-${id}`]))),
};
