// Sofas, armchairs and benches, drawn from the seat models in models/source/.
// 08F62 and 08F63 are the right end of the Space Port's seating.

const seat=(model,tag,yaw,at)=>({model,cells:{[tag]:[0,0,0]},yaw,at});
// Two tiles the maps always place together.
const along=(model,tag,next,yaw,at)=>({model,cells:{[tag]:[0,0,0],[next]:[1,0,0]},yaw,at});
const deep=(model,tag,next,yaw,at)=>({model,cells:{[tag]:[0,0,0],[next]:[0,1,0]},yaw,at});
// The maps join these in many lengths, so each tile is a section of its own.
const sections=(model,yaw,at,...tags)=>['left','middle','right'].map((part,i)=>seat(`${model}-${part}`,tags[i],yaw,at));

export default {
    breaks:'drape',
    runs:{
        1:'227:01F71-82',
        3:'99:03F75-80 192:03F207-208',
        5:'258:05F132-133 268:05F142-143',
        6:'259:06F51-54',
        7:'270:07F66-68',
        8:'208:08F62-73',
        10:'235:10F43-50',
        12:'274:12F94-96 298:12F125',
        14:'107:14F38-39 117:14F48-51 141:14F77-78 157:14F95-96 161:14F100-101 171:14F110-111',
        15:'190:15F40-43 248:14F95-96 250:15F102-103 264:15F117-118 292:15F147-148 307:12F125 308:12F94-96 311:01F77-82 321:01F71-76',
        28:'289:28F64-69 386:28F189-190',
        33:'177:33F174 178:33F176-178 181:33F180 183:33F183-185',
        36:'122:36F33 123:06F53',
        50:'246:05F132 247:50F103-105 254:50F113',
    },
    kinds:[
        {name:'Ring bench', placed:593, copies:[
            ...sections('ring-bench',0,[12,10],'01F74','01F75','01F76'),
            ...sections('ring-bench',180,[12,15.4],'01F79','01F78','01F77'),
            ...sections('ring-bench',270,[15,12],'01F71','01F72','01F73'),
            ...sections('ring-bench',90,[14.8,12],'01F82','01F81','01F80'),
        ]},
        {name:'Broken ring bench', placed:58, copies:[
            ...sections('slum-ring-bench-sagging',270,[13,12],'28F66','28F64','28F65'),
            ...sections('slum-ring-bench-folded',0,[12,13],'28F68','28F67','28F69'),
            seat('scrap-ring-bench-sagging-left','33F176',270,[13,12]),
            seat('scrap-ring-bench-sagging-middle','33F174',270,[13,12]),
            seat('scrap-ring-bench-folded-left','33F178',0,[12,13]),
            seat('scrap-ring-bench-folded-middle','33F177',0,[12,13]),
        ]},
        {name:'Port seating island', placed:1139, copies:[
            ...sections('port-seating',0,[12,12],'08F66','08F64','08F62'),
            ...sections('port-seating',180,[12,12],'08F63','08F65','08F67'),
            ...sections('port-seating',270,[12,12],'08F68','08F69','08F70'),
            ...sections('port-seating',90,[12,12],'08F73','08F72','08F71'),
        ]},
        {name:'Shell sofa', placed:52, copies:[
            along('shell-sofa-cream-left','14F48','14F49',0,[24,12.5]),
            deep('shell-sofa-cream-right','14F39','14F38',270,[12,24]),
            along('shell-sofa-grey-left','50F104','50F105',0,[24,12.5]),
            along('shell-sofa-grey-left','05F142','05F143',0,[24,14.5]),
            deep('shell-sofa-grey-right','05F133','05F132',270,[12,24]),
            deep('shell-sofa-grey-right','50F103','05F132',270,[12,24]),
            seat('shell-armchair-cream-left','14F50',0,[13,11.5]),
            seat('shell-armchair-cream-left','15F117',0,[13.5,15]),
            seat('shell-armchair-cream-right','14F51',270,[11,13.5]),
            seat('shell-armchair-cream-right','15F118',270,[14.5,15]),
            seat('shell-armchair-grey-right','50F113',270,[11,13.5]),
        ]},
        {name:'Hospital sofa', placed:6, copies:[
            deep('hospital-sofa','03F76','03F75',270,[14.5,24]),
            along('hospital-sofa','03F78','03F77',0,[24,12]),
            deep('hospital-sofa','03F80','03F79',90,[10,22.5]),
        ]},
        {name:'Plank settle', placed:96, copies:[seat('plank-settle','03F207',0,[12,8.2]),seat('plank-settle','03F208',270,[8.4,12])]},
        {name:'Tapestry loveseat', placed:220, copies:[
            seat('tapestry-loveseat','06F51',0,[12,7.5]),
            seat('tapestry-loveseat','36F33',0,[12,7.5]),
            seat('tapestry-loveseat','06F52',270,[7.5,12]),
            seat('tapestry-loveseat','06F53',180,[12,16.5]),
            seat('tapestry-loveseat','06F54',90,[16.5,12]),
        ]},
        {name:'Gilt settee', placed:62, copies:[
            seat('gilt-settee','07F66',270,[14.5,12]),seat('gilt-settee','07F67',0,[12,15.5]),seat('gilt-settee','07F68',90,[14,12]),
        ]},
        {name:'Spaceport sofa', placed:34, copies:[
            along('spaceport-sofa','10F44','10F43',0,[24,14.5]),
            deep('spaceport-sofa','10F46','10F45',270,[15.5,26]),
            along('spaceport-sofa','10F47','10F48',180,[24,13]),
            deep('spaceport-sofa','10F50','10F49',90,[12,24]),
        ]},
        {name:'Swoop chair', placed:28, copies:[
            seat('swoop-armchair','12F94',270,[14.5,12.5]),
            seat('swoop-armchair','12F125',0,[13.5,15.5]),
            along('swoop-sofa','14F77','14F78',0,[25,17]),
            along('swoop-sofa-checked','15F147','15F148',0,[25,9]),
        ]},
        {name:'Balloon sofa', placed:146, copies:[
            seat('balloon-armchair','12F95',0,[15,15.5]),
            seat('balloon-armchair','12F96',270,[11.5,15]),
            seat('balloon-loveseat','14F95',270,[9.2,12]),
            seat('balloon-loveseat','14F96',0,[12,10.4]),
        ]},
        {name:'Rod lounger', placed:81, copies:[
            seat('rod-lounger','14F100',0,[15.5,15.5]),seat('rod-lounger','14F101',270,[14,15.5]),
            seat('rod-lounger','15F102',0,[13.5,14]),seat('rod-lounger','15F103',270,[13,14.5]),
            along('rod-sofa','14F110','14F111',0,[24.8,15.5]),
            seat('rod-lounger-torn','28F189',0,[15,15.5]),seat('rod-lounger-torn','28F190',270,[12.2,15.5]),
        ]},
        {name:'Tub armchair', placed:101, copies:[
            seat('tub-armchair','15F40',0,[12.5,14]),seat('tub-armchair','15F41',270,[13,13]),
            seat('tub-armchair','15F42',180,[13.5,16]),seat('tub-armchair','15F43',90,[15,13]),
        ]},
        {name:'Scrapped recliner', placed:159, copies:[
            seat('scrap-recliner-upright','33F184',270,[14.5,15.8]),
            seat('scrap-recliner-upright','33F180',0,[15.5,15]),
            seat('scrap-recliner-slumped','33F183',270,[13.5,15]),
            seat('scrap-recliner-fallen','33F185',205,[13,11.6]),
        ]},
    ],
};
