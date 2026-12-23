// Lamps on walls. Each entry is a wall sprite, how far along the wall its lamp sits
// and how high. The wall stays as painted, with the pool of light behind the lamp.
const face=3;
const on=list=>Object.entries(list).map(([tag,[along,height,model]])=>
    ({model,cells:{[tag]:[0,0,0]},...(tag[2]==='L' ? {at:[face,along,height]} : {at:[along,face,height],yaw:90})}));
const warm='wall-globe-warm', white='wall-globe-white', cupWarm='wall-cup-lamp-warm', cupWhite='wall-cup-lamp-white';

export default {
    runs:{1:'90:01L24 94:01L28 144:01R25 148:01R29',2:'101:02L29 173:02R30',4:'70:04L23 134:04R25',5:'56:05L12 110:05R12',6:'83:06L30 111:06L75 170:06R32 182:06R32 189:06R69',7:'99:07L31 102:01L28 105:07L37 182:07R32 185:01R29 188:06R69',8:'99:08L16 145:08R16',10:'90:07L31 94:01L28 98:10L22 163:07R32 167:01R29 171:10R22',11:'48:11L22 88:11R19',12:'107:12L48 176:12R44',15:'75:01L24 135:01R25',19:'53:19L14 86:19R14',21:'51:10L22 98:10R22',22:'55:10L22 103:22R19',25:'47:01L24 77:01R25',26:'32:01L24 71:01R25',27:'57:01L24 114:01R25',28:'109:01L24 187:01R25',32:'52:07L31 86:07R32',33:'31:01L24 58:01R25',50:'86:07L37 148:06R69'},
    kinds:[
        {name:'Globe wall lamp',placed:3051,wall:true,hangs:true,copies:on({
            '01L28':[11,14.6,warm],'01R29':[12,15.15,warm],'01L24':[11,14.65,warm],'01R25':[11.5,15.05,warm],
            '02L29':[11,13.85,warm],'02R30':[11,14.15,warm],'04L23':[11,13.85,warm],'04R25':[11,13.85,warm],
            '05L12':[11,14.35,white],'05R12':[11,14.35,white],'08L16':[11,14.85,warm],'08R16':[12,15.15,warm],
            '11L22':[11,14.6,warm],'11R19':[12,15.15,warm],'06L30':[11,14.35,warm],'06R32':[11,15.15,warm],
            '07L31':[10.5,14.45,warm],'07R32':[11,14.35,warm],'06L75':[11,13.85,warm],'06R69':[11,13.85,warm],'07L37':[11,13.85,warm]
        })},
        {name:'Cup wall lamp',placed:265,wall:true,hangs:true,copies:on({
            '10L22':[12,14.7,cupWarm],'10R22':[12,14.7,cupWarm],'22R19':[12,14.7,cupWarm],
            '19L14':[12.5,14.4,cupWhite],'19R14':[12,13.7,cupWhite],'12L48':[14.5,10.4,cupWhite],'12R44':[14.5,10.4,cupWhite]
        })}
    ],
};
