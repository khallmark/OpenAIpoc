// Alien plants and organisms, from the alien_*.py scripts in models/source.
// The maps repeat some plants with other neighbors than the art was drawn with,
// so each tile of those is a copy of its own that shows its part of the model.
const one=(tags,model,yaw=0)=>tags.split(' ').map(tag=>({cells:{[tag]:[0,0,0]},model,...(yaw && {yaw})}));
const parts=(model,size,tiles)=>Object.entries(tiles).map(([tag,tile])=>({cells:{[tag]:[0,0,0]},model,tile,size}));
const tower=(model,yaw,tags)=>({cells:{[tags[0]]:[0,0,0],[tags[1]]:[0,0,1]},model,yaw});
const kind=(name,placed,...copies)=>({name,placed,copies:copies.flat()});

// The worm's foot and head, along the way it faces.
const worm=(yaw,foot,head)=>{
    const along=yaw%180 ? [0,1,0] : [1,0,0], ends=[[0,0,0],along];
    if (yaw>=180) ends.reverse();
    return {cells:{[foot]:ends[0],[head]:ends[1]},model:'alien-cord-worm',yaw};
};
// The dome's sprites run along each row toward lower y.
const dome=Object.fromEntries([[158,0,1,3],[155,1,0,5],[150,2,0,5],[145,3,0,5],[140,4,1,3]].flatMap(([first,x,y,n])=>
    Array.from({length:n},(_,i)=>[`44F${first-i}`,[x,y+i,0]])));

export default {
    breaks:'flesh',
    runs:{
        '39':'94:39F65 127:39F119-134 143:39F139-146 151:39F159 153:39F161-164 193:39F208 194:39F210 '+
            '195:39F212 196:39F214-215',
        '40':'101:40F61-62 133:40F155-157 136:40F159 138:39F161-164 142:40F165-167 157:40F208',
        '41':'97:41F61 98:41F63-69 105:41F72-73 107:41F75 130:41F140 131:41F142-143 133:41F145-146 135:40F159 '+
            '137:39F161-164 141:40F165-167',
        '42':'131:42F61-62 133:42F64-69 139:42F71-75 176:42F119 177:39F120-122 180:42F123 181:39F124 '+
            '182:42F125 183:39F126-129 187:42F130-131 189:39F132-133 191:42F134 192:42F139 193:41F142 '+
            '194:41F145 195:42F147-154 203:40F159 205:39F161-164 209:40F165-167 237:42F217-219 '+
            '240:42F223-230',
        '43':'115:43F61-63 118:43F67 154:40F159 156:39F161-164 160:40F165-167 163:43F180-191 187:43F204-215',
        '44':'125:44F63 126:42F65 127:44F66 128:42F67-68 130:44F69-70 132:44F72-73 134:42F75 170:44F135 '+
            '171:44F137-158 194:39F161-162 196:39F164 197:44F177-179 212:44F204-206',
        '45':'103:45F63-64 105:41F65 106:45F66 107:41F67-69 130:40F159 132:39F161-162 134:45F180-182 '+
            '149:45F208-215',
        '46':'117:46F61-69 159:46F147-158 171:40F159 173:39F161-164 177:40F165-167 185:46F180 186:46F184-187 '+
            '190:46F191',
        '47':'115:47F61 116:41F140 117:47F64-75 133:47F80 161:47F136-137 163:47F139-145 170:47F159-167',
        '48':'60:48F76-78 94:48F135-141 105:48F178-179',
        '51':'213:51F151-154',
        '53':'195:53F145 196:39F120-122 199:53F149 200:39F124 201:42F125 202:39F126-129 206:53F156 207:42F131 '+
            '208:39F132-133 210:53F160',
        '54':'215:53F145 216:39F120-122 219:53F149 220:39F124 221:42F125 222:39F126 223:42F131 224:39F132-133 '+
            '226:54F160',
        '55':'199:39F127-129 202:55F152',
        '56':'173:53F149 174:39F124 175:42F125 176:39F126-129 180:56F152',
        '57':'186:53F145 187:39F120-122 190:53F149 191:39F124 192:42F125 193:39F126-129 197:57F125 198:42F131 '+
            '199:39F132-133 201:57F129',
    },
    kinds:[
        kind('Alien candle stalks',482,
            one('41F63 45F63','alien-candles-few'),one('41F64 42F64 45F64','alien-candles-low'),
            one('41F66 42F66 45F66','alien-candles-tall'),one('41F69 42F69','alien-candles-dense')),
        kind('Alien vines',1165,
            one('41F65 42F65','alien-vines-loose'),one('41F67 42F67','alien-vines-sparse'),one('41F68 42F68','alien-vines-thick'),
            one('39F65 46F65','alien-purple-vines-loose'),one('46F67','alien-purple-vines-sparse'),one('46F68','alien-purple-vines-thick')),
        kind('Alien hanging vines',36,
            one('42F71','alien-tassels-short'),one('41F72 42F72','alien-tassels-crowded'),one('41F73 42F73','alien-tassels-long'),
            one('42F74','alien-tassels-sparse'),one('41F75 42F75','alien-tassels-dense')),
        kind('Alien bead pins',22,one('43F63','alien-bead-pins'),one('43F67','alien-pin-bars')),
        kind('Alien bare shoots',15,one('44F63','alien-shoots-few'),one('44F66','alien-shoots-many')),
        kind('Alien bud stalks',37,
            one('46F63','alien-buds-few'),one('46F64','alien-buds-low'),one('46F66','alien-buds-tall'),one('46F69','alien-buds-dense')),
        kind('Alien glow stalks',13,
            one('47F64','alien-glow-stalks-low'),one('47F66','alien-glow-stalks-tall'),one('47F69','alien-glow-stalks-dense')),
        kind('Alien glow vines',16,
            one('44F69','alien-lamp-vines-thick'),one('44F70','alien-lamp-vines-sparse'),one('47F65','alien-glow-vines-loose'),
            one('47F67','alien-glow-vines-sparse'),one('47F68','alien-glow-vines-thick')),
        kind('Alien rooted vines',6,one('44F72','alien-stump-vines'),one('44F73','alien-bulb-vines')),
        kind('Alien root mound',63,
            one('40F61','alien-amber-mound'),one('41F61 42F61','alien-root-mound'),one('43F61','alien-pink-mound'),one('46F61','alien-pale-mound')),
        kind('Alien rooted trunk',82,
            one('41F140','alien-root-lamp'),one('42F62','alien-bullet-trunk'),one('43F62','alien-pink-bullet-trunk'),
            one('46F62','alien-pale-bullet-trunk'),one('42F139','alien-cut-trunk'),one('47F70','alien-brown-cut-trunk')),
        kind('Alien column',167,
            one('41F142','alien-column'),one('41F143','alien-tube-column'),one('41F145','alien-spiked-column'),one('41F146','alien-hanging-lamp'),
            one('47F74','alien-brown-column'),one('47F72','alien-brown-tube-column'),one('47F75','alien-brown-spiked-column'),
            one('47F71','alien-lantern-pod'),one('47F73','alien-hooded-lantern')),
        kind('Alien stump',12,one('39F212','alien-bark-stump'),one('39F214','alien-bark-column')),
        kind('Alien horn',16,one('39F210','alien-horn'),one('39F215','alien-dim-horn',270)),
        kind('Alien ball heap',77,one('40F62','alien-ball-heap'),one('47F61','alien-glow-heap'),one('47F80','alien-glow-stems')),
        // The leaf slopes down from the stump, up the x axis when it is not turned.
        kind('Alien leaf ramp',318,
            one('39F119','alien-leaf-ramp-pale-top'),one('42F119 53F145','alien-leaf-ramp-top'),
            one('39F120','alien-leaf-ramp-upper'),one('39F121','alien-leaf-ramp-lower'),one('39F122','alien-leaf-ramp-tip'),
            one('39F123','alien-leaf-ramp-pale-top',90),one('42F123 53F149','alien-leaf-ramp-top',90),
            one('39F124','alien-leaf-ramp-upper',90),one('39F125 42F125','alien-leaf-ramp-lower',90),one('39F126','alien-leaf-ramp-tip',90),
            one('39F134','alien-leaf-ramp-pale-top',180),one('42F134 53F160 54F160 57F129','alien-leaf-ramp-top',180),
            one('39F133','alien-leaf-ramp-upper',180),one('39F132','alien-leaf-ramp-lower',180),one('39F131 42F131','alien-leaf-ramp-tip',180),
            one('39F130','alien-leaf-ramp-pale-top',270),one('42F130 51F154 53F156 55F152 56F152 57F125','alien-leaf-ramp-top',270),
            one('39F129 51F153','alien-leaf-ramp-upper',270),one('39F128 51F152','alien-leaf-ramp-lower',270),one('39F127 51F151','alien-leaf-ramp-tip',270)),
        kind('Alien teal bush',174,one('40F167 47F167','alien-teal-bush'),one('39F159 40F159 47F159','alien-crowned-bush')),
        kind('Alien slit sack',8,one('47F160','alien-slit-sack')),
        kind('Alien teal grove',328,
            one('39F164 47F164','alien-teal-tree'),one('39F163 47F163','alien-teal-tree-and-bush'),
            one('40F165 47F165','alien-teal-grove'),one('40F166 47F166','alien-teal-sapling')),
        kind('Alien teal curtain',233,one('39F161 47F161','alien-teal-curtain'),one('39F162 47F162','alien-teal-curtain',270)),
        kind('Alien shelled bulb',111,parts('alien-shelled-bulb',[2,2,2],{
            '39F146':[0,0,0],'39F142':[0,0,1],'39F145':[0,1,0],'39F141':[0,1,1],'39F144':[1,0,0],'39F140':[1,0,1],'39F143':[1,1,0],'39F139':[1,1,1]})),
        kind('Alien egg stand',98,
            parts('alien-low-egg-stand',[2,2,1],{'42F218':[1,0,0],'42F219':[0,1,0],'42F217':[1,1,0]}),
            parts('alien-egg-stand',[2,2,2],{'42F228':[1,0,0],'42F227':[1,1,0]})),
        kind('Alien leg egg',76,parts('alien-egg-stand',[2,2,2],{'42F226':[0,0,1],'42F225':[0,1,1],'42F224':[1,0,1],'42F223':[1,1,1]})),
        kind('Alien wishbone trunk',24,parts('alien-wishbone-trunk',[1,2,1],{'42F230':[0,0,0],'42F229':[0,1,0]})),
        kind('Alien cord worm',26,worm(0,'42F152','42F151'),worm(90,'42F154','42F153'),worm(180,'42F147','42F148'),worm(270,'42F149','42F150')),
        kind('Alien moon goblet',2,tower('alien-moon-goblet',0,['40F156','40F155'])),
        kind('Alien small goblet',2,one('40F157','alien-small-moon-goblet')),
        kind('Alien window pod',8,one('39F208 40F208','alien-window-pod')),
        kind('Alien cupped egg',26,one('44F135','alien-cupped-egg'),one('44F179','alien-large-cupped-egg')),
        kind('Alien barrel egg',15,tower('alien-barrel-egg',0,['44F178','44F177'])),
        kind('Alien bell stump',51,one('44F137','alien-bell-stump')),
        kind('Alien gloss knob',112,one('44F206','alien-gloss-foot'),one('44F204','alien-gloss-knob'),one('44F205','alien-large-gloss-knob')),
        kind('Alien great dome',210,parts('alien-great-dome',[5,5,1],dome)),
        kind('Alien crust',44,one('45F180','alien-crust-stump'),one('45F181','alien-crust-block'),one('45F182','alien-tall-crust-block')),
        kind('Alien tusk',16,
            tower('alien-lumpy-tusk',180,['46F147','46F153']),tower('alien-lumpy-tusk',90,['46F148','46F152']),
            tower('alien-tall-tusk',90,['46F149','46F151']),tower('alien-tall-tusk',180,['46F150','46F154'])),
        kind('Alien stalked eye',32,
            one('46F158','alien-stalked-eye'),one('46F157','alien-stalked-eye',90),one('46F155','alien-stalked-eye',180),one('46F156','alien-stalked-eye',270)),
        kind('Alien jointed arm',68,
            one('45F208','alien-jointed-arm'),one('45F210','alien-jointed-arm',180),one('45F209','alien-jointed-arm-left'),one('45F211','alien-jointed-arm-left',180),
            one('45F212','alien-corner-arm'),one('45F214','alien-corner-arm',90),one('45F213','alien-corner-arm',180),one('45F215','alien-corner-arm',270)),
        {trim:.08,...kind('Alien heart',4,{model:'alien-heart',cells:{
            '43F185':[0,0,0],'43F186':[0,2,0],'43F205':[0,3,0],'43F188':[1,1,0],'43F190':[1,2,0],'43F187':[2,0,0],'43F191':[2,1,0],
            '43F183':[2,2,0],'43F182':[2,3,0],'43F189':[2,4,0],'43F206':[3,0,0],'43F184':[3,2,0],'43F204':[3,3,0],'43F207':[4,2,0],
            '43F212':[1,1,1],'43F208':[1,2,1],'43F215':[1,3,1],'43F209':[2,1,1],'43F181':[2,2,1],'43F211':[2,3,1],'43F214':[3,1,1],
            '43F210':[3,2,1],'43F213':[3,3,1],'43F180':[2,2,2]}})},
        kind('Alien slit column',27,
            one('47F137','alien-slit-column'),one('47F139','alien-slit-column-left'),one('47F136','alien-slit-cap'),one('47F140','alien-slit-cap-left')),
        kind('Alien hive',4,one('47F141','alien-hive')),
        kind('Alien lit drum',104,parts('alien-lit-drum',[2,2,1],{'47F145':[0,0,0],'47F143':[0,1,0],'47F144':[1,0,0],'47F142':[1,1,0]})),
        // The same sprite closes the back of the bulb and of the guns under it.
        kind('Alien gate bulb',180,
            parts('alien-gate-back',[1,1,1],{'48F138':[0,0,0]}),
            parts('alien-gate-bulb',[2,2,1],{'48F140':[1,0,0],'48F141':[0,1,0],'48F139':[1,1,0]})),
        kind('Alien gate guns',108,
            parts('alien-gate-guns',[2,2,1],{'48F136':[1,0,0],'48F137':[0,1,0],'48F135':[1,1,0]}),
            parts('alien-gate-guns-firing',[2,2,1],{'48F78':[1,0,0],'48F77':[0,1,0],'48F76':[1,1,0]})),
        // The beam thins out at its ends, so each one reaches a little into the next tile.
        {...kind('Alien gate beam',644,one('48F178','alien-gate-beam'),one('48F179','alien-gate-beam',90)),scale:1.05,over:1},
        kind('Alien wall organs',4,one('46F184','alien-wall-organs'),one('46F187','alien-wall-organs-left')),
        kind('Alien wall web',4,one('46F185','alien-wall-web'),one('46F186','alien-wall-web-left')),
        kind('Alien wall maw',2,one('46F180','alien-wall-maw'),one('46F191','alien-wall-maw-left')),
    ],
};
