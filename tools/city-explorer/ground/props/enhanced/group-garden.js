// Shrubs and garden pieces.
import {pavilionColumns, pavilionRoof} from './garden-pavilion.js';
import {openTable, furledTable} from './picnic-table.js';
import clippedHedge from './garden-hedge.js';
import bareSaplings from './garden-trees.js';
import wildGrowth from './garden-shrubs.js';

export default {
    runs:{
        '4':'250:04F97-104',
        '11':'197:11F150-157 214:11F167-175',
        '28':'345:28F135-142',
        '50':'238:50F89-90',
        '51':'153:51F70 154:51F74-79',
        '52':'113:51F70 114:52F71 115:51F74-79',
        '53':'139:51F70 140:52F71 141:53F75 142:51F74-79',
        '54':'159:53F75 160:51F74-79',
        '55':'135:51F74-79',
        '56':'131:51F70 132:52F71 133:53F75 134:51F74-79',
        '57':'139:57F57-62',
        '58':'184:51F70 185:52F71 186:53F75 187:51F74-77 191:57F61-62',
    },
    kinds:[pavilionColumns, pavilionRoof, openTable, furledTable, clippedHedge, bareSaplings, wildGrowth],
};
