// The rescue craft from the city, parked nose first in its station. Its sprites have
// the red and blue beacons the other way round, so those two trade places here.
import {grid} from './parts.js';

const lower=`
    250 251 .   .   242 243
    244 245 .   .   239 249
    230 231 .   .   234 235
    236 237 .   .   220 221
    222 223 .   .   226 227
    .   228 229 210 211 .
    .   212 213 214 215 .
    .   216 217 218 219 .`;
const upper=`
    174 175 176 177 178 179
    200 201 202 203 204 205
    .   207 208 209 190 191
    .   192 193 194 195 .
    .   196 197 198 199 .
    .   180 181 182 183 .
    .   .   184 185 .   .`;
const top=`. 186 187 188 189 .`;

// The maps also leave these parts lying about singly, each cut from the same model.
const alone=Object.entries({
    '05F181':[2,5,1], '05F182':[3,5,1], '05F183':[4,5,1], '05F184':[2,6,1], '05F185':[3,6,1], '05F186':[1,1,2],
    '05F187':[2,1,2], '05F188':[3,1,2], '05F189':[4,1,2], '05F217':[2,7,0], '05F218':[3,7,0], '05F219':[4,7,0],
}).map(([tag,[x,y,z]])=>({cells:{[tag]:[0,0,0]},tile:[x,y,z],size:[6,8,3],at:[72-24*x,100-24*y,2-20*z]}));

// The city craft's fins are too short for these two tiles, so alone they have
// models of their own. The second tile only ever stands behind the first.
const fins=[
    {cells:{'05F205':[0,0,0],'05F191':[0,1,0]},model:'rescue-fin-long',scale:1},
    {cells:{'05F191':[0,0,0]},model:'rescue-fin',scale:1},
];

// One station has its topmost tiles a row too far forward and another has none,
// so there the tips of the fins are cut off.
export default {
    name:'Rescue Transport',
    model:'rescue-transport',
    exchange:['red.glow','blue.glow'],
    scale:11.8,
    placed:71,
    copies:[
        {cells:grid('05F',lower,upper,`. . . . . .\n${top}`),optional:['05F174']},
        {cells:grid('05F',lower,upper,`. . . . . .\n. . . . . .\n${top}`)},
        {cells:grid('05F',lower,upper)},
    ].map(copy=>({...copy,at:[72,100]})).concat(alone,fins),
    trim:.17,
};
