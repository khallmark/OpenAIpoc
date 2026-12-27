// Steel bracing, from models/source/wall_braces.py. On a panel the tubes hang on the
// wall, which stays as painted. A braced frame is all there is of its wall, so with
// `replaces` it takes the wall's place. Models are drawn for left walls and `mirrored` for
// right ones. The third number of `at` starts them at the bottom of the storey, so that
// tubes and posts run on from floor to floor.
const on=models=>Object.entries(models).flatMap(([model,tags])=>tags.split(' ').map(tag=>
    ({model,cells:{[tag]:[0,0,0]},at:[12,12,0],mirrored:tag[2]==='R'})));

export default {
    runs:{2:'113:02L41-43 184:02R41-43',5:'66:05L25-27 124:05R29-30',18:'76:18L17 77:18L17 96:18R17-18',19:'72:19L50-51 99:19R37 100:18R17',21:'55:21L25-27 102:21R25-27',22:'61:22L27-28 84:22L27-28 86:22L27-28',23:'56:23L25-27 102:23R25-26',26:'39:26L25-27 78:26R27-29',27:'66:27L26-28 122:27R27-29',30:'34:22L27 35:22L27-28 37:22L28 51:30R42 52:30R44 53:30R48 54:30R48'},
    kinds:[
        {name:'Wall brace',placed:9667,wall:true,hangs:true,copies:on({
            'wall-brace-left-rising':'02L41 02L43 22L27 26L25 26L27 27L26 27L28',
            'wall-brace-left-falling':'02L42 22L28 26L26 27L27',
            'wall-brace-right-rising':'02R42 05R30 26R27 27R28 30R42 30R44',
            'wall-brace-right-falling':'02R41 02R43 05R29 26R28 26R29 27R27 27R29 30R48',
            'wall-brace-left-rising-cool':'05L25 05L27 21L25 21L27 23L25 23L27',
            'wall-brace-left-falling-cool':'05L26 21L26 23L26',
            'wall-brace-right-rising-cool':'21R26 23R26',
            'wall-brace-right-falling-cool':'21R25 21R27 23R25',
        })},
        {name:'Braced wall frame',placed:4021,wall:true,replaces:true,hangs:true,copies:on({'braced-wall-frame':'18L17 18R17 18R18 19L50 19L51 19R37'})},
    ],
};
