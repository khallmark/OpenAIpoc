// From models/source/high_toilets.py.
const looks={
    'blue-high-toilet':['01F136','01F137','02F110','02F111','03F96','05F41','07F75','08F24','10F102','10F103','11F51','12F59','14F58','15F125'],
    'ivory-high-toilet':['04F33','04F34','06F68','06F69','15F70','15F71','21F20','23F44'],
    'wooden-high-toilet':['19F60','19F61','30F196','30F197'],
};
export default {
    name:'Toilet',
    models:Object.fromEntries(Object.entries(looks).flatMap(([model,tags])=>tags.map(tag=>[tag,model]))),
};
