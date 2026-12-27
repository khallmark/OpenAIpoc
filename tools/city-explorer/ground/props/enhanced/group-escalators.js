// Escalators. The family's name is a misnomer: it holds control desks, part of
// the big generator and a stepped platform.
import keyboardConsole from './keyboard-console.js';
import tieredPlinth from './tiered-plinth.js';
import generatorQuarter from './generator-quarter.js';

export default {
    breaks:'frame',
    runs:{2:'274:02F76-77',3:'94:03F29-30',4:'167:03F29-30 274:04F149-150',7:'254:03F29-30 323:07F127-128',10:'355:10F177-178',
        12:'204:03F29-30 284:12F108-110',15:'239:15F90-91',22:'225:22F112-113',23:'239:23F125-126',26:'161:22F112 162:26F85',
        27:'208:27F85-86',30:'156:30F214-215',35:'261:35F172-174'},
    kinds:[keyboardConsole,tieredPlinth,generatorQuarter],
};
