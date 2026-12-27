// From models/source/round_tables.py. The sprites fix the color of each top.
const looks={
    'round-table-gray':['01F159','27F101','30F58'],
    'round-table-blue':['02F95','03F202','30F56'],
    'round-table-tan':['10F197','22F25','30F67'],
};
export default {
    name:'Round table',
    models:Object.fromEntries(Object.entries(looks).flatMap(([model,tags])=>tags.map(tag=>[tag,model]))),
};
