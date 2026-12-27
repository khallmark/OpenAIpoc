// The Power Station. Its fan shafts, from models/source/power_fans.py: a storey of the
// shaft with its fan, and the lid. Each stands on five by five tiles. A shaft loses its
// tiles one by one, so every tile is a copy of its own that draws its part of the model,
// while 32F125 holds the uncut hub and blades so they turn without seams.
// The steel frame under the floors is from models/source/steel_frame.py.
import {grid} from './parts.js';

const each=(model,rows)=>Object.entries(grid('32F',rows)).map(([tag,[tile]])=>
    ({model,size:[5,5,1],tile,at:[60-24*tile[0],60-24*tile[1],0],cells:{[tag]:[0,0,0]}}));

export default {
    runs:{32:'170:32F113-137 231:32F186-210 256:32F227 257:32F227 258:32F227'},
    kinds:[
        {name:'Power fan storey',placed:2199,rate:.1,copies:each('power-fan-storey',`
            137 132 127 122 117
            136 131 126 121 116
            135 130 125 120 115
            134 129 124 119 114
            133 128 123 118 113`)},
        {name:'Power fan lid',placed:524,copies:each('power-fan-lid',`
            210 205 200 195 190
            209 204 199 194 189
            208 203 198 193 188
            207 202 197 192 187
            206 201 196 191 186`)},
        {name:'Steel frame',placed:1577,copies:[{model:'steel-frame',at:[12,12,0],cells:{'32F227':[0,0,0]}}]},
    ],
};
