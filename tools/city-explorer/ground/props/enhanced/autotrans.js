// The cargo hauler from the city, parked in the weapons store. The maps repeat a
// few of its sprites, so the plan matters: each tile gets its own part of the model.
import {grid} from './parts.js';

export default {
    name:'Autotrans',
    placed:2,
    // The City's hull without what passes through its closed box, see autotrans_store.py.
    model:'autotrans-store',
    scale:11.45,
    // The box is empty. A bed inside it shows when the floor above is
    // cut away, as it does in the sprites. From models/source/autotrans_bed.py, which
    // draws it in the units of the map.
    also:[{model:'autotrans-bed',scale:1}],
    copies:[{cells:grid('22F',`
        229 228 228 227
        226 219 219 225
        224 219 219 223
        222 219 219 221
        220 219 219 218
        217 216 215 214
        213 212 211 210
        209 208 207 206`,`
        .   .   .   .
        205 204 203 202
        201 198 198 200
        199 198 198 197
        196 195 194 193
        192 191 190 189
        .   188 187 .`)}],
};
