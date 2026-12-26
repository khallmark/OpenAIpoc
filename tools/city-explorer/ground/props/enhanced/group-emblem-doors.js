// Double doors with an emblem, from models/source/emblem_doors.py. Each entry is a wall
// sprite and the leaf that stands around it. The painted wall stays inside the leaf.
// Both faces of a leaf are alike, so a turn takes it from a left wall to a right one.
const on=list=>Object.entries(list).map(([tag,model])=>
    ({model,cells:{[tag]:[0,0,0]},...(tag[2]==='L' ? {at:[0,12,0]} : {at:[12,3,0],yaw:270})}));

export default {
    runs:{4:'104:04L59-60 150:04R43-44',7:'145:07L91 146:07L93 147:07L95 148:07L97 200:07R64 201:07R66 202:07R68 203:07R70',8:'92:08L9-10 94:07L91 95:07L95 96:07L93 97:07L97 138:08R9',12:'78:08L9-10 80:07L91 81:07L97 82:07L93 83:07L95 151:07R64 152:07R70'},
    kinds:[
        // The ring stands past the wall on the far side too.
        {name:'Wave double door',placed:178,wall:true,hangs:true,over:1.95,copies:on({
            '07L91':'wave-door-wide-low','07L93':'wave-door-wide-high','07L95':'wave-door-slim-low','07L97':'wave-door-slim-high',
            '07R68':'wave-door-wide-low','07R70':'wave-door-wide-high','07R64':'wave-door-slim-low','07R66':'wave-door-slim-high'
        })},
        {name:'Burst double door',placed:97,wall:true,hangs:true,over:1.95,copies:on({
            '08L9':'burst-door-wide','08L10':'burst-door-slim','04R43':'burst-door-wide','04R44':'burst-door-slim',
            '04L59':'burst-door-wide-scuffed','04L60':'burst-door-slim-scuffed',
            '08R9':'burst-door-wide-glazed'
        })}
    ],
};
