// Counters, bars and desks.
import senateCounter from './senate-counter.js';
import inlaidTable from './inlaid-table.js';
import curvedDesk from './curved-desk.js';
import receptionDesk from './reception-desk.js';
import whiteBar from './white-bar.js';
import drapedCounter from './draped-counter.js';
import splayedBar from './splayed-bar.js';
import limeCounter from './lime-counter.js';
import parkTable from './park-table.js';
import cashDesk from './cash-desk.js';
import slumCounter from './slum-counter.js';
import clubTable from './club-table.js';

export default {
    runs:{
        1:'239:01F83-90 281:01F131-135',
        2:'237:02F36-43',
        4:'179:04F22-29',
        6:'237:06F27-28 285:06F77-79 290:06F82-83 304:06F96 373:06F185-192',
        7:'263:07F58-62 268:07F64-65 273:07F69-73',
        8:'200:08F54-55 202:06F79 203:08F57 204:06F28 205:06F96 206:06F82-83',
        10:'243:10F51-58',
        11:'126:11F39 127:11F42',
        12:'226:12F42-49 309:12F136',
        15:'195:15F45-52 206:15F57',
        28:'353:28F143-145',
        35:'133:35F1-8',
        50:'183:50F11-16 189:50F18',
    },
    kinds:[senateCounter,inlaidTable,curvedDesk,receptionDesk,whiteBar,drapedCounter,
        splayedBar,limeCounter,parkTable,cashDesk,slumCounter,clubTable],
};
