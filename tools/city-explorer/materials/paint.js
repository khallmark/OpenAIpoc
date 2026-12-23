// Painted panels, plastic, and dull surfaces that are none of the others. See index.js.
import {trim} from './glass.js';

export default {
    finish: {paint: [.26,.1,0,0], plastic: [.24,.09,0,0], matte: [.85,.02,0,0]},
    inks: {paint: '1-5 13-15 16-19 28-40 64 88-99 148-159 172-183 196-223 230-239 245-255', matte: '52-63 100-111 240-244'},
    ground: {
        'paint':'02F99 02F101 02F130-132 02L8 02L32-33 02R7 02R32-33 12F121-122 15F104 15F106 15F247 '+
            '15L10 15L75 15L79 15L81 15R11-12 15R15 15R59 15R62',
        'paint 10:fabric':'15F241',
        'matte':'02L19 02L38-39 02L58 02L65 02R17 02R38-39',
        'matte 4:wood 11:wood':'07L36',
        'matte 7:wood 11:wood':'07L74',
        'matte 7:wood 8:wood 11:wood':'07R37',
        'plastic':'02F115 02F128 14F63 15F108 15F114-115'
    },
    city: {
        // The people tubes' towers, white on top, and the vents of the ring wall.
        [`paint 65-75:gold 76-87:stone 136-147:stone ${trim}`]:'90',
        // The orange block with its green trim and tall windows.
        [`paint 76-87:stone 145-147:stone ${trim}`]:'140-141 143 145 148-149 153-154 158 160 162'
    }
};
