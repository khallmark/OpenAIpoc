// Living wall edges from models/source/alien_growths.py. The web and the
// ribbed sacs cross storey boundaries, so the models start at storey zero.
const kind=(name,placed,family,...groups)=>({
    name,placed,fence:true,hangs:true,dull:true,
    copies:groups.flatMap(([tone,set,forms])=>forms.split(' ').map(form=>({
        model:family==='snail' ? `alien-snail-${tone}` : `alien-${family}-${tone}-${form.toLowerCase()}`,
        mirrored:form==='R19',at:[12,12,0],cells:{[set+form]:[0,0,0]},
    }))),
});
const row='L9 L10 L11 L12 R9 R10 R11 R12';

export default {
    runs:{
        39:'56:39L10-12 60:39L19 65:39R19',
        40:'62:40L9-12 70:40L19 72:40R9-12 81:40R19',
        41:'77:41L19 80:41R19 81:41R28-29',
        42:'86:42L9-11 90:41L19 93:42L23-25 96:42L28 99:42R9 100:42R11-12 103:41R19 104:42R23-25 107:41R29',
        43:'47:43L9-12 53:43L19 59:43R9-12 68:43R19',
        44:'76:44L7 77:44L9-11 82:44L19 87:44R9-12 95:44R19',
        45:'53:45L9-12 60:45L19 62:45R9-12 69:45R19',
        46:'73:46L7 74:45L9-12 81:45L19 86:46R8 87:45R9-12 95:45R19',
        47:'46:45L9-12 54:47L19 57:45R9-12 65:45R19',
    },
    kinds:[
        kind('Alien wall thorns',817,'thorns',
            ['olive',45,row],['pink',43,row],['gold',40,row],
            ['lime',44,'L9 L10 L11 R9 R10 R11 R12'],['wine',42,'L9 L10 L11 R9 R11 R12'],['red',39,'L10 L11 L12']),
        kind('Alien snail growth',167,'snail',
            ['olive',45,'L19 R19'],['olive',47,'L19'],['brown',41,'L19 R19'],['lime',44,'L19 R19'],
            ['pink',43,'L19 R19'],['gold',40,'L19 R19'],['red',39,'L19 R19']),
        kind('Alien open web',32,'lattice',['brown',41,'R29 R28'],['wine',42,'L28']),
        kind('Alien wall end',29,'fringe',['olive',46,'L7 R8'],['lime',44,'L7']),
        kind('Alien ribbed sac',4,'sac',['wine',42,'L24 L25 R24 R25']),
        kind('Alien wall buds',2,'bud',['wine',42,'L23 R23']),
    ],
};
