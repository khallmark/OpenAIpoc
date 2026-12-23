// Tables. Every shape is a file in models/glb, made by models/source/table_runs.py
// and small_tables.py.

// Copies of one model: 'tag tag' or 'tag@yaw', all in the same spot of their tile.
const each=(model,tags,at)=>tags.split(' ').map(entry=>{
    const [tag,yaw]=entry.split('@');
    return {model,cells:{[tag]:[0,0,0]},...(yaw && {yaw:Number(yaw)}),...(at && {at})};
});

export default {
    runs:{
        1:'223:01F67-70 308:01F162-169',
        2:'329:02F133 410:02F216-217',
        3:'121:03F115 122:03F117-122 146:02F133 188:03F200',
        4:'213:04F57 305:04F188-190 313:04F197-198',
        5:'151:05F15 191:05F60-63 264:05F138-141 282:05F158-159 295:05F173',
        6:'212:06F2 263:06F55-62 282:06F74 308:05F62-63 310:03F115 311:03F117-119 314:06F111 315:03F121-122 317:06F114 318:05F63 319:06F116-121 326:06F128-131',
        7:'231:06F2 298:05F60-63 302:03F115 303:07F106 304:03F117 305:03F119 306:06F111 307:03F121-122',
        8:'175:06F74 271:05F60-63 275:03F115 276:07F106 277:03F117-119 280:06F111 281:03F121-122 319:08F188-189 353:08F225 355:03F200',
        10:'310:03F115 311:07F106 312:03F117 313:03F119-122 374:10F198-199 383:10F209',
        11:'154:05F60-63 158:03F115 159:07F106 160:03F117-119 163:06F111 273:03F121-122',
        12:'256:05F60-63 260:03F115 261:03F117-119 264:06F111 265:03F121-122 295:12F119 316:12F144',
        14:'113:14F44 114:01F70 115:14F46 116:05F141 127:14F59 170:14F109 185:14F124-125',
        15:'203:15F54-56 218:06F74 244:15F96-99 259:14F109 273:15F126 317:15F173 318:01F68 319:15F175-176 331:15F187 340:15F196-199',
        21:'216:04F57',
        23:'280:04F57',
        26:'120:26F36 193:04F57',
        28:'265:28F26-29 376:28F179-182 394:28F197-198',
        30:'64:03F200 71:04F57 77:10F199 147:05F158 148:30F187',
        32:'129:03F115 130:03F117 131:03F119-122',
        33:'197:33F203 203:33F209',
        36:'100:06F2 124:36F37 125:36F39-40 142:05F60-61 144:03F115 145:07F106 146:03F119 147:03F122 148:36F75 149:06F117 150:36F77-79 155:06F128 156:36F87 157:06F131',
        37:'329:05F60-63',
        50:'202:03F115 203:03F117 204:03F119-120 209:03F121-122 259:50F118 264:50F126 333:03F200 335:04F57 354:50F237',
    },
    kinds:[
        {name:'Glass coffee table',placed:179,copies:[
            ...each('glass-coffee-table-half','01F69 14F44 01F70@180 01F67@90 15F173@90 14F46@90 01F68@-90'),
            ...each('glass-coffee-table-half','15F175 15F176@180',[12,12,4]),
            ...each('glass-coffee-table-half','05F138 05F139@180 05F140@90 05F141@-90',[12,12,0]),
            {model:'glass-coffee-table-slumped',cells:{'28F26':[0,0,0],'28F27':[1,0,0]}},
            {model:'glass-coffee-table-tipped',cells:{'28F29':[0,0,0],'28F28':[0,1,0]}}]},
        {name:'Meeting table',placed:330,copies:[
            ...each('meeting-table-post','03F115 03F117'), ...each('meeting-table-middle','03F118 07F106'),
            ...each('meeting-table-end','03F121 03F122@-90 03F120@180 06F111@180 03F119@90'),
            ...each('meeting-table-report','06F128'), ...each('meeting-table-tray','06F129'),
            ...each('meeting-table-coffee','06F130 36F87'), ...each('meeting-table-folder','06F131')]},
        {name:'Council table',placed:181,copies:[
            ...each('council-table-end','01F164 01F163@-90 01F162@180 01F165@90'),
            ...each('council-table-middle','01F166 01F169'), ...each('council-table-post','01F167 01F168')]},
        {name:'Office counter',placed:239,copies:[
            ...each('leather-counter-straight','06F55 36F37 06F58@90 06F57@180 06F56@270'),
            ...each('leather-counter-corner','06F61 36F39 06F62@90 36F40@90 06F59@180 06F60@270'),
            ...each('leather-counter-fan','06F116 36F75'), ...each('leather-counter-fan-side','06F118'),
            ...each('leather-counter-phone','06F117'), ...each('leather-counter-printer','06F119'),
            ...each('leather-counter-printer-east','36F77'), ...each('leather-counter-corner-phone','06F120 36F78'),
            ...each('leather-counter-corner-letters','06F121 36F79')]},
        {name:'Folding table',placed:359,copies:[
            ...each('folding-table-half','05F62 05F60@-90 05F63@180 05F61@90'), ...each('folding-table-books','06F114')]},
        {name:'Display case',placed:92,copies:[
            ...each('display-case-table','05F158@90',[12,12.5,1]), ...each('display-case-table','08F188@90',[11,13.5,1]),
            ...each('display-case-table','05F159 30F187',[12.5,12,1]), ...each('display-case-table','08F189',[13.5,11,1]),
            ...each('display-case-table','10F209',[10.3,9.8]), ...each('display-case-table','12F144',[11.5,13,1])]},
        {name:'Kitchen worktable',placed:33,copies:[
            ...each('kitchen-worktable-coffee','04F188',[12,12,0]), ...each('kitchen-worktable-kettle','04F189',[12,12,0]),
            ...each('kitchen-worktable-pots','04F190',[12,12,0])]},
        {name:'Turned wood table',placed:24,copies:[
            ...each('turned-wood-table','05F15'), ...each('turned-wood-table-dark','26F36'),
            ...each('turned-wood-table-phone','04F197',[12,12,0]), ...each('turned-wood-table-picture','04F198',[12,12,0])]},
        {name:'Scroll-legged table',placed:50,copies:[
            ...each('scroll-leg-side-table','06F2'), ...each('scroll-leg-table','05F173'), ...each('scroll-leg-table-broken','33F209')]},
        {name:'Painted side table',placed:30,copies:[
            ...each('painted-side-table','14F59',[14,14]), ...each('painted-side-table','15F97',[13.5,14.5]),
            ...each('painted-side-table','15F126',[15.3,12.7]), ...each('cream-side-table','50F118',[14,14.6])]},
        {name:'Plank-topped table',placed:8,copies:[
            ...each('plank-topped-table','14F109',[14.5,14.5]), ...each('plank-topped-table-orange','15F96',[14,15])]},
        {name:'Worn square table',placed:26,copies:[
            ...each('worn-square-table','28F197',[14.5,14.5]), ...each('worn-square-table','28F198',[14,14])]},
        {name:'Dark side table',placed:4,copies:each('dark-side-table','50F237',[12.2,14.2])},
        {name:'Glass-topped card table',placed:115,copies:[
            ...each('glass-card-table','03F200'), ...each('glass-card-table-cracked','33F203',[12.6,11.6,0])]},
        {name:'Blue round table',placed:69,copies:each('blue-round-table','04F57',[13.9,13.5])},
        {name:'Shelf table',placed:6,model:'shelf-table',copies:[{cells:{'02F217':[0,0,0],'02F216':[0,1,0]},at:[11.5,22.2]}]},
        {name:'Cafe table',placed:62,copies:[
            ...each('cafe-table-teal','08F225'), ...each('cafe-table-grey','10F199'), ...each('cafe-stand','10F198',[11,13])]},
        {name:'Inlaid drum table',placed:26,copies:[
            ...each('inlaid-drum-table','12F119'), ...each('inlaid-drum-table','15F98',[12,12,0])]},
        {name:'Lounge table',placed:28,copies:[
            ...each('lounge-table-sculpture','15F54'), ...each('lounge-table-bottle','15F55'), ...each('lounge-table-glasses','15F56')]},
        {name:'Banquet table',placed:70,copies:[
            ...each('dinner-table-round','15F187'), ...each('dinner-table-round-dark','50F126'),
            {model:'dinner-table-square',cells:{'15F199':[0,0,0],'15F197':[1,0,0],'15F198':[0,1,0],'15F196':[1,1,0]}}]},
        {name:'Plank coffee table',placed:4,model:'plank-coffee-table',copies:[{cells:{'14F124':[0,0,0],'14F125':[1,0,0]}}]},
        {name:'Red-topped tub',placed:37,copies:each('red-topped-tub','06F74',[13.5,13.5])},
        {name:'Stacked stools',placed:22,copies:each('stacked-stools','02F133')},
        {name:'Corner console',placed:1,copies:each('corner-console-table','15F99')},
        {name:'Camp bed',placed:42,model:'camp-bed-blanket',copies:[
            {cells:{'28F179':[0,0,0],'28F180':[0,1,0]},at:[11.5,23.2]},
            {cells:{'28F181':[0,0,0],'28F182':[1,0,0]},yaw:-90,at:[24.5,12.3,1]}]},
    ],
};
