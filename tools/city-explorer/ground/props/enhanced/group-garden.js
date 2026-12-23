// Shrubs and garden pieces, from the scripts garden_*.py, picnic_table.py and
// bare_saplings.py in models/source/.

// Four sprites over 2 by 2 tiles, in the order of their numbers.
const plot=(prefix,first,order,more)=>({cells:Object.fromEntries(order.map((o,i)=>[`${prefix}F${first+i}`,[...o,0]])),...more});
const one=(tag,model,at)=>({cells:{[tag]:[0,0,0]},model,...(at && {at})});

const posts=[[0,1],[1,1],[1,0],[0,0]], tiles=[[1,1],[1,0],[0,1],[0,0]], table=[[0,1],[1,1],[0,0],[1,0]];
// The roof and the tall bushes run from storey to storey, so stacks leave no gap.
const roof=[24,24,0], tall=[12,12,0];
const infested=(set,first,kind)=>[
    ['crown',tall],['spire',tall],['hedge',tall],['dark-hedge',tall],['mound'],['small'],
].map(([form,at],i)=>one(`${set}F${first+i}`,`${kind}-bush-${form}`,at));

export default {
    runs:{
        '4':'250:04F97-104',
        '11':'197:11F150-157 214:11F167-175',
        '28':'345:28F135-142',
        '50':'238:50F89-90',
        '51':'153:51F70 154:51F74-79',
        '52':'113:51F70 114:52F71 115:51F74-79',
        '53':'139:51F70 140:52F71 141:53F75 142:51F74-79',
        '54':'159:53F75 160:51F74-79',
        '55':'135:51F74-79',
        '56':'131:51F70 132:52F71 133:53F75 134:51F74-79',
        '57':'139:57F57-62',
        '58':'184:51F70 185:52F71 186:53F75 187:51F74-77 191:57F61-62',
    },
    kinds:[
        // The storeys are separate, because one school map sets the roof on the ground.
        {name:'Pavilion columns',placed:7,model:'garden-pavilion-columns',copies:[plot('04',101,posts),plot('11',154,posts)]},
        {name:'Pavilion roof',placed:8,hangs:true,copies:[
            plot('04',97,tiles,{at:roof,model:'garden-pavilion-roof-red'}),
            plot('11',150,tiles,{at:roof,model:'garden-pavilion-roof-brown'})]},
        {name:'Picnic table with parasol',placed:43,model:'picnic-table-parasol',copies:[plot('11',168,table)]},
        {name:'Picnic table with furled parasol',placed:20,model:'picnic-table-furled',copies:[plot('11',172,table)]},
        {name:'Clipped hedge',placed:80,copies:[one('11F167','clipped-hedge')]},
        {name:'Bare saplings',placed:211,copies:[
            ...['forked','rambling','stump','crooked','slender','twin','brushy','wishbone'].map((form,i)=>one(`28F${135+i}`,`bare-sapling-${form}`)),
            one('51F70','infested-sapling-forked'),one('52F71','infested-sapling-crooked'),one('53F75','infested-sapling-brushy')]},
        {name:'Wild growth',placed:1384,copies:[
            one('50F89','senso-bush-mound'),one('50F90','senso-bush-small'),
            ...infested('51',74,'infested'),...infested('57',57,'blighted')]},
    ],
};
