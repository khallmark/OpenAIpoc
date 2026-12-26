// Notice boards and blackboards on walls. Each entry is a wall sprite, how far along
// the wall the middle of its board sits, its model, and 1 if its frame covers the
// wall's top. The wall stays as painted.
const face=3;
const on=list=>Object.entries(list).map(([tag,[along,model,rises=0]])=>
    ({model,rises,cells:{[tag]:[0,0,0]},...(tag[2]==='L' ? {at:[face,along,0]} : {at:[along,face,0],yaw:90})}));

export default {
    runs:{2:'78:02L4 94:02L22 167:02R24',4:'57:04L8 73:04L26-27 121:04R10 136:04R28-29',23:'35:02L4',27:'49:02L4'},
    kinds:[
        {name:'Notice board',placed:54,wall:true,hangs:true,copies:on({
            '02L22':[11.75,'wall-board-notice-police-shade'],'02R24':[11.75,'wall-board-notice-police'],
            '04L8':[12,'wall-board-notice-school-shade',1],'04R10':[12,'wall-board-notice-school',1]
        })},
        // It hangs on a door. While the door is open or moving, the game draws only the painted leaf.
        {name:'Door notice board',placed:21,wall:true,hangs:true,copies:on({'02L4':[16,'wall-board-door']})},
        // Halves of one board on neighboring tiles, left and right as seen from the room.
        {name:'Blackboard half',placed:22,wall:true,hangs:true,over:1,copies:on({
            '04L26':[12,'wall-board-chalk-left'],'04L27':[12,'wall-board-chalk-right'],
            '04R28':[12,'wall-board-chalk-left'],'04R29':[12,'wall-board-chalk-right']
        })}
    ],
};
