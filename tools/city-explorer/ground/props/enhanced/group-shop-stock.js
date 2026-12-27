// Shop stock, luggage and signs. The models come from models/source/shop_*.py,
// port_luggage.py, dinosaur_mascot.py, rubble_crate.py and tube_fittings.py.
const one=(tag,model,more)=>({cells:{[tag]:[0,0,0]},model,...more});
// Hung things are measured from the storey's zero, not from the top of the floor.
const hung=(name,placed,model,at,cells)=>({name,placed,model,copies:[{at:[...at,0],cells}]});

export default {
    runs:{
        8:'340:08F212-221',
        12:'210:12F26-41 277:12F101-107 287:12F111-118 299:12F126-135 310:12F137-140 319:12F147-154',
        27:'186:27F51',
        28:'356:28F147 357:12F101 360:12F107 361:28F159',
        35:'234:35F138-140 264:35F179-180',
    },
    kinds:[
        {name:'Port luggage',placed:246,copies:[
            one('08F212','tan-suitcase'),one('08F213','tan-luggage-pile'),one('08F214','tan-suitcase-turned'),one('08F215','black-holdall'),
            one('08F216','tweed-luggage-pile'),one('08F217','tweed-suitcase-pair'),one('08F218','tweed-luggage-pile-turned'),
            one('08F219','blue-suitcase-pair'),one('08F220','blue-luggage-pile'),one('08F221','blue-suitcase'),
        ]},
        hung('Fountain mall sign',7,'fountain-mall-sign',[24,12],{'12F28':[0,0,0],'12F29':[1,0,0],'12F27':[0,0,1],'12F26':[1,0,1]}),
        hung('Gun shop sign',5,'gun-shop-sign',[12,24],{'12F33':[0,0,0],'12F32':[0,1,0],'12F31':[0,0,1],'12F30':[0,1,1]}),
        hung('Electrical shop sign',4,'electrical-shop-sign',[24,12],{'12F36':[0,0,0],'12F37':[1,0,0],'12F34':[0,0,1],'12F35':[1,0,1]}),
        hung('Glad Rags sign',9,'glad-rags-sign',[12,48],{'12F41':[0,0,0],'12F40':[0,1,0],'12F39':[0,2,0],'12F38':[0,3,0]}),
        {name:'Shop television',placed:12,model:'shop-television',copies:[one('12F103'),one('28F159'),one('12F104','shop-television-louvred')]},
        // The second sprite of each of these three stands a little further along.
        {name:'Shop record player',placed:6,model:'shop-record-player',copies:[one('12F102'),one('12F105',undefined,{at:[13.8,11.6]})]},
        {name:'Sloped shop griddle',placed:15,model:'sloped-shop-griddle',copies:[one('12F101'),one('12F106',undefined,{yaw:-90,at:[11,17]})]},
        {name:'Slanted shop heater',placed:6,model:'slanted-shop-heater',copies:[one('12F107'),one('28F147',undefined,{at:[9.7,10.1]})]},
        {name:'Shop display table',placed:255,copies:[
            one('12F111','shop-table-homeware'),one('12F112','shop-table-figurines'),one('12F113','shop-table-record-player'),one('12F114','shop-table-perfume'),
            one('12F115','shop-table-curios'),one('12F116','shop-table-gift-boxes'),one('12F117','shop-table-menagerie'),one('12F118','shop-table-candles'),
            one('12F147','shop-table-caskets'),one('12F148','shop-table-bust'),one('12F149','shop-table-china'),one('12F150','shop-table-treasure-chest'),
            one('12F151','shop-table-antiques'),one('12F152','shop-table-urns'),one('12F153','shop-table-silver-skull'),one('12F154','shop-table-conifers'),
        ]},
        {name:'Clothes carousel',placed:48,copies:[
            one('12F126','clothes-carousel-navy'),one('12F127','clothes-carousel-black'),one('12F128','clothes-carousel-green'),
            one('12F129','clothes-carousel-coats'),one('12F130','clothes-carousel-gowns'),
        ]},
        {name:'Arched shop shelves',placed:43,copies:[
            one('12F132','sports-shelves-blue'),one('12F131','sports-shelves-blue',{yaw:-90}),
            one('12F133','sports-shelves-teal'),one('12F134','sports-shelves-teal',{yaw:-90}),
        ]},
        {name:'Curved shop desk',placed:3,model:'curved-shop-desk',copies:[one('12F135')]},
        {name:'Dinosaur mascot',placed:12,copies:[
            {cells:{'12F138':[0,0,0],'12F137':[0,1,0]},model:'dinosaur-mascot'},
            {cells:{'12F140':[0,0,0],'12F139':[1,0,0]},model:'dinosaur-mascot-turned'},
        ]},
        {name:'Crate on rubble',placed:22,model:'rubble-crate',copies:[one('27F51')]},
        {name:'Wall security camera',placed:9,model:'wall-security-camera',copies:[
            one('35F138','wall-security-camera-mirrored'),one('35F139',undefined,{yaw:80,at:[12.4,11.83,0]}),one('35F140','wall-security-camera-short',{at:[12,12,0]}),
        ]},
        {name:'Pool cue rack',placed:12,model:'pool-cue-rack',copies:[one('35F179'),one('35F180',undefined,{yaw:-90,at:[12,11.4]})]},
    ],
};
