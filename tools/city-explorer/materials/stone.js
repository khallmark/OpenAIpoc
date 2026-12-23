// Concrete, stone, masonry, roads and marble. See index.js.
import {trim} from './glass.js';

export default {
    finish: {stone: [.85,.02,0,0], marble: [.12,.14,0,0]},
    detail: {
        stone: `
        paint*=1.+.12*(grain2(p.xy*5.+p.z*3.7)-.5)*near;`
    },
    inks: {stone: '76-87 112-123 136-147 184-195'},
    ground: {
        'stone':'01G135 10G81 15G28 15G62'
    },
    city: {
        // Old blocks, burnt-out and lived in, and the arched halls.
        [`stone ${trim}`]:'1 197-210 356 waste',
        // Roads and pavements, with painted lines.
        'stone 139:paint 73:paint':'14-15 20-21 28-29 street',
        'stone 16-27:steel 139-140:paint':'354-355',
        // Shafts sunk into the pavement.
        'stone 16-27:steel':'13',
        'stone 168-171:foliage':'177'
    }
};
