// Wide trunk pipes, from models/source/trunk_pipes.py. The maps lay them tile by
// tile in any order, so each sprite is a finished piece that meets its neighbors in
// the middle of a tile face.
const each=(model,turns)=>Object.entries(turns).map(([tag,yaw])=>({model:'trunk-pipe-'+model,yaw,cells:{[tag]:[0,0,0]}}));

export default {
    runs:{19:'165:19F87-88 167:19F90-91',20:'122:20F76-77 125:20F79 128:20F82-85',21:'210:21F136',22:'165:22F48 166:21F136 167:22F50-51',23:'270:23F160 271:21F136 272:22F50-51',25:'156:23F160 159:22F51',26:'199:23F160 200:21F136 201:22F50-51',27:'181:21F136 182:22F50 239:23F160 242:22F51',28:'304:28F79 310:28F85'},
    kinds:[
        {name:'Trunk pipe on a post',placed:581,copies:[...each('iron-run',{'19F90':0,'19F91':90}),...each('steel-run',{'21F136':0,'22F50':90})]},
        {name:'Trunk pipe, level turn',placed:304,copies:[...each('teal-turn',{'20F76':0,'20F77':90,'20F79':-90}),...each('steel-turn',{'22F48':-90,'23F160':-90}),...each('iron-turn',{'28F79':-90})]},
        {name:'Trunk pipe, turn to the ceiling',placed:181,copies:[...each('teal-rise',{'20F82':0,'20F85':180}),...each('steel-rise',{'22F51':0}),...each('iron-rise',{'28F85':180})]},
        {name:'Trunk pipe, turn to the floor',placed:97,copies:each('teal-drop',{'20F83':0,'20F84':180})},
        {name:'Trunk pipe, upright',placed:86,copies:[...each('iron-boot',{'19F87':0}),...each('iron-stack',{'19F88':0})]},
    ],
};
