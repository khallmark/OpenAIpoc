// The construction craft from the city, hovering just above the floor.
import {grid} from './parts.js';

// The maps also leave these parts lying about singly, each cut from the same model.
const alone=Object.entries({
    '27F157':[3,5,1], '27F158':[4,5,1], '27F165':[1,3,1], '27F166':[2,3,1], '27F167':[3,3,1], '27F168':[4,3,1],
    '27F170':[1,4,1], '27F171':[2,4,1], '27F172':[3,4,1], '27F173':[4,4,1], '27F174':[4,0,1], '27F175':[5,0,1],
    '27F176':[0,1,1], '27F177':[1,1,1], '27F178':[4,1,1], '27F184':[3,6,0], '27F185':[4,6,0], '27F187':[2,7,0],
    '27F188':[3,7,0], '27F191':[1,0,1],
}).map(([tag,[x,y,z]])=>({cells:{[tag]:[0,0,0]},tile:[x,y,z],size:[6,8,2],at:[72-24*x,94.5-24*y,4-20*z]}));

// Some copies have a hole in the bed, one has a wider hole, and one shows a
// neighboring sprite under the cab.
export default {
    name:'Construction Vehicle',
    model:'construction-vehicle',
    scale:11.6,
    placed:108,
    copies:[{cells:grid('27F',`
        214 215 216 216 217 218
        208 209 210 210 211 212
        213 209 210 210 211 200
        201 202 203 203 204 205
        206 207 193 193 194 195
        .   196 193 193 197 .
        .   198 223 184 185 .
        .   186 187 188 189 .`,`
        190 191 192 192 174 175
        176 177 .   .   178 179
        180 181 .   .   182 183
        164 165 166 167 168 169
        .   170 171 172 173 154
        .   155 156 157 158 .
        .   .   159 160 161 .
        .   .   162 163 .   .`),optional:['27F209','27F210'],swaps:{'27F196':'27F223'},at:[72,94.5,4]},...alone],
};
