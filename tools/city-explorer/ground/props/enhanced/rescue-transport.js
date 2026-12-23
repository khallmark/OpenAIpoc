// The rescue craft from the city, parked nose first in its station.
import {grid} from './parts.js';
import {library} from './library.js';
import data from './library/rescue-transport.js';

const model=library(data), SCALE=11.8, ROOF=5*SCALE/1.633;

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

// The sprites put the blue lamp on the other side, so the model is mirrored. Its
// highest ridge ends just past the topmost tiles, so that end is kept below them.
function craft(k,flat) {
    const height=(y,z)=>flat && z>ROOF ? ROOF+(z-ROOF)*.2 : y>-52 ? Math.min(z,37) : z;
    k.within(([x,y,z])=>[-x,y,height(y,z)],()=>model.draw(k,SCALE));
    // The maps have no tiles under the middle of the craft, back to its tail. The
    // hollow model would show there, so the gap is lined as a dark bay.
    const [x,X,y,Y,z,Z]=[-24.02,24.02,-81.5,20.02,0,18.02];
    for (const side of [x,X]) k.face([[side,y,z],[side,Y,z],[side,Y,Z],[side,y,Z]],[side*2,0,9],'bay');
    k.face([[x,Y,z],[X,Y,z],[X,Y,Z],[x,Y,Z]],[0,Y+9,9],'bay');
    k.face([[x,y,Z],[X,y,Z],[X,Y,Z],[x,Y,Z]],[0,-20,Z+9],'bay');
}

// One station has its topmost tiles a row too far forward and another has none.
// Those two get lower fins, which would otherwise be cut off flat.
export default {
    name:'Rescue Transport',
    placed:16,
    copies:[
        {cells:grid('05F',lower,upper,`. . . . . .\n${top}`),optional:['05F174']},
        {cells:grid('05F',lower,upper,`. . . . . .\n. . . . . .\n${top}`),shape:true},
        {cells:grid('05F',lower,upper),shape:true},
    ].map(copy=>({...copy,at:[72,100]})),
    // Parts the maps also leave lying about singly. They keep their old shape.
    loose:{
        '05F181':3, '05F182':3, '05F183':5, '05F184':3, '05F185':14, '05F186':1, '05F187':4, '05F188':6,
        '05F189':3, '05F191':10, '05F205':3, '05F217':1, '05F218':1, '05F219':1,
    },
    look:{...model.look,'amber.glow/0':213,'red.glow/0':216,'blue.glow/0':201,bay:243},
    surface:key=>key==='bay' ? 'matte' : model.surface(key),
    trim:.14,
    build:craft,
};
