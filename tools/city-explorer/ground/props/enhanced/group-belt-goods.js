// Belt goods and small appliances. Most of them also stand on the Appliances
// Factory conveyors, whose belt is 2 units below the floor surface. Their feet
// or plinths reach down that far, out of sight on a floor.
import factoryCopier from './factory-copier.js';
import slotToaster from './slot-toaster.js';
import sheetPrinter from './sheet-printer.js';
import stepRimPot from './step-rim-pot.js';
import cylinderMixer from './cylinder-mixer.js';
import archLounger from './arch-lounger.js';
import gemCanister from './gem-canister.js';
import leverTill from './lever-till.js';
import coffeeMaker from './coffee-maker.js';
import deskFan from './desk-fan.js';
import crookStand from './crook-stand.js';
import dryerChair from './dryer-chair.js';
import floorPolisher from './floor-polisher.js';
import copperPans from './copper-pans.js';
import archPhone from './arch-phone.js';

export default {
    runs:{21:'219:21F164-198 256:21F201-219',30:'134:30F158-160'},
    kinds:[
        factoryCopier,slotToaster,sheetPrinter,stepRimPot,cylinderMixer,archLounger,gemCanister,leverTill,
        coffeeMaker,deskFan,crookStand,dryerChair,floorPolisher,copperPans,archPhone,
    ],
};
