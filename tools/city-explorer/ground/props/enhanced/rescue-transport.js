// The rescue craft from the city, parked nose first in its station.
import {grid} from './parts.js';

export const runs={5:'296:05F174-205 328:05F207-223 345:05F226-231 351:05F234-237 355:05F239 356:05F242-245 360:05F249-251'};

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

// One station has its topmost tiles a row too far forward and another has none,
// so there the tips of the fins are cut off.
export default {
    name:'Rescue Transport',
    model:'rescue-transport',
    scale:11.8,
    placed:16,
    copies:[
        {cells:grid('05F',lower,upper,`. . . . . .\n${top}`),optional:['05F174']},
        {cells:grid('05F',lower,upper,`. . . . . .\n. . . . . .\n${top}`)},
        {cells:grid('05F',lower,upper)},
    ].map(copy=>({...copy,at:[72,100]})),
    // Parts the maps also leave lying about singly. They keep their old shape.
    loose:{
        '05F181':3, '05F182':3, '05F183':5, '05F184':3, '05F185':14, '05F186':1, '05F187':4, '05F188':6,
        '05F189':3, '05F191':10, '05F205':3, '05F217':1, '05F218':1, '05F219':1,
    },
    trim:.14,
};
