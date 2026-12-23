// Freight crates, and the teal housings listed with them. The models come from
// models/source/freight_crates.py and duct_housings.py.
const one=(tag,model,at)=>({cells:{[tag]:[0,0,0]},model,...at&&{at}});
// Standing on the storey's own zero, so stacks and housings can fill its whole height.
const low=[12,12,0], back=[12,17];

export default {
    runs:{8:'172:08F11-12 269:08F136-137',10:'368:10F191 369:10F193-195',21:'208:21F129',26:'186:26F110-111'},
    kinds:[{
        name:'Port freight crate',
        placed:1394,
        copies:[one('08F136','port-crate-low',low),one('08F137','port-crate-tall',low),
            one('08F11','port-crate-stack-low',low),one('08F12','port-crate-stack-tall',low)],
    },{
        name:'Spaceport supply crate',
        placed:77,
        copies:[one('10F191','spaceport-crate-narrow-low',back),one('10F193','spaceport-crate-narrow-tall',back),
            one('10F194','spaceport-crate-low'),one('10F195','spaceport-crate-tall')],
    },{
        name:'Louvred air unit',
        placed:39,
        copies:[one('26F110','louvred-air-unit',low),one('26F111','blank-air-unit',low)],
    },{
        name:'Packing line machine',
        placed:20,
        copies:[one('21F129','packing-line-machine',low)],
    }],
};
