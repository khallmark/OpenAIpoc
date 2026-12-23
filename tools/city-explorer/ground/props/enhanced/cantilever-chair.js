// From models/source/lobby_chairs.py. The cushions come in seven colors, one file for each.
const slate=['01F174','01F175','01F176','01F177','02F54','02F55','02F66','02F67','03F127','03F129','06F90'];
const all=(tags,id)=>Object.fromEntries(tags.map(tag=>[tag,`cantilever-chair-${id}`]));

export default {
    name:'Cantilever chair',
    model:'cantilever-chair-black',
    models:{
        ...all(['01F170','01F171','01F172','01F173'],'sand'), ...all(slate,'slate'), ...all(['25F76','25F78'],'umber'),
        ...all(['28F94','28F95','28F96','28F97'],'graphite'), ...all(['30F85'],'coal'),
        ...all(['07F113','07F114','07F115','07F116'],'silver'),
    },
};
