import {pick} from './surface.js';

export default {
    name:'Steel table',
    surface:pick({238:'steel',239:'steel',242:'matte'},()=>['steel',236]),
};
