// Upright lamp panels on walls, laid out like group-wall-lamps.js. All six sprites
// paint the panel in the middle of the same strip of wall.
const face=3, along=12.9, height=14.7;
const on=list=>Object.entries(list).map(([tag,model])=>
    ({model,cells:{[tag]:[0,0,0]},...(tag[2]==='L' ? {at:[face,along,height]} : {at:[along,face,height],yaw:90})}));

export default {
    runs:{1:'83:01L17 136:01R17',6:'87:06L39 91:01L17 93:06L47 174:06R41 178:01R17 180:06R49',7:'85:06L39 89:01L17 93:06L47 166:06R41 170:01R17 174:06R49',15:'68:06L39 129:06R41',50:'74:01L17 78:06L47 134:01R17 138:06R49'},
    kinds:[
        {name:'Panel wall lamp',placed:974,wall:true,hangs:true,copies:on({
            '01L17':'wall-panel-pink','01R17':'wall-panel-pink',
            '06L47':'wall-panel-yellow','06R49':'wall-panel-yellow',
            '06L39':'wall-panel-blue','06R41':'wall-panel-blue'
        })}
    ],
};
