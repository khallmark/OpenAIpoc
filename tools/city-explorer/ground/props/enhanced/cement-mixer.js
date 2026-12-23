// A steel mixing drum on a stand, tipped to pour into a trough. It covers three
// tiles by two, and two floors.
import {grid} from './parts.js';

export default {
    name:'Cement mixer',
    placed:12,
    model:'cement-mixer',
    copies:[{cells:grid('27F',`
        151 153 99
        150 152 98`,`
        149 147 145
        148 146 144`)}],
};
