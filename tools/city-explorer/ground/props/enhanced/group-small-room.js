// Televisions, folding screens and small room objects.
import foldingScreen from './folding-screen.js';
import senateCushion from './senate-cushion.js';
import whiteTub from './white-tub.js';
import dripStand from './drip-stand.js';
import cabinetTelevision from './cabinet-television.js';
import cocktailTable from './cocktail-table.js';
import lampTable from './lamp-table.js';
import filingDrawer from './filing-drawer.js';
import domedLamp from './domed-lamp.js';
import schoolJar from './school-jar.js';
import teachingRobot from './teaching-robot.js';

export default {
    runs:{
        1:'199:01F40-42 218:01F59-60 330:01F186',
        3:'196:03F225 197:03F227-229 204:03F238',
        4:'172:04F15 174:04F17 280:01F186',
        5:'226:01F186',
        6:'216:06F6 307:06F101 345:06F147-148 351:06F153-155',
        7:'327:01F186',
        8:'351:06F101',
        10:'361:01F186',
        11:'143:11F69 171:01F186',
        12:'192:06F101',
        14:'129:14F61',
        15:'261:15F114 372:15F237 373:15F240-246',
        21:'217:21F162',
        22:'216:01F186',
        23:'241:01F186',
        26:'167:01F186',
        27:'212:01F186',
        30:'69:06F101',
        50:'225:50F67',
    },
    kinds:[foldingScreen,senateCushion,whiteTub,dripStand,cabinetTelevision,cocktailTable,lampTable,filingDrawer,domedLamp,schoolJar,teachingRobot],
};
