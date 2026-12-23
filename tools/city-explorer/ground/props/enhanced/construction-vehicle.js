// The construction craft from the city, hovering just above the floor.
import {grid} from './parts.js';
import {library} from './library.js';
import data from './library/construction-vehicle.js';

const model=library(data);

// Some copies have a hole in the bed, one has a wider hole, and one shows a
// neighboring sprite under the cab.
export default {
    name:'Construction Vehicle',
    placed:11,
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
        .   .   162 163 .   .`),optional:['27F209','27F210'],swaps:{'27F196':'27F223'},at:[72,94.5,4]}],
    // Parts the maps also leave lying about singly. They keep their old shape.
    loose:{
        '27F157':4, '27F158':1, '27F165':2, '27F166':1, '27F167':1, '27F168':1, '27F170':1, '27F171':2,
        '27F172':1, '27F173':21, '27F174':18, '27F175':20, '27F176':1, '27F177':3, '27F178':14, '27F184':1,
        '27F185':2, '27F187':1, '27F188':1, '27F191':1,
    },
    look:{...model.look,'amber.glow/0':213,'red.glow/0':216},
    surface:model.surface,
    build:k=>model.draw(k,11.6),
};
