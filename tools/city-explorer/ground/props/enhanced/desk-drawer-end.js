import {all, pick} from './surface.js';

export default {
    name:'Desk, drawer end',
    surface:pick({240:'chrome',243:'matte',236:'chrome',235:'chrome',113:'plastic',215:'plastic',232:'plastic',
        ...all('17 19 220 230 231','paper'),...all('10 101 105 114 153 155 162 163 164 165 166 217','leather')},'wood'),
};
