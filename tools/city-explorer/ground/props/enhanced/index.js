// One file per kind. `surface` says which material each ink stands for, and
// `build` replaces the vanilla shape. A kind without `build` keeps that shape.
// `cells` marks an object that spans several map tiles and has no vanilla shape.
import filingCabinet from './filing-cabinet.js';
import bookcase from './bookcase.js';
import deskDrawerEnd from './desk-drawer-end.js';
import deskLegEnd from './desk-leg-end.js';
import steelTable from './steel-table.js';
import steelShelfTable from './steel-shelf-table.js';
import roundTable from './round-table.js';
import roundStool from './round-stool.js';
import whiteSideChair from './white-side-chair.js';
import giltDiningChair from './gilt-dining-chair.js';
import parkBench from './park-bench.js';
import coatStand from './coat-stand.js';
import toilet from './toilet.js';
import litterBin from './litter-bin.js';
import washbasin from './washbasin.js';
import payphone from './payphone.js';
import photocopier from './photocopier.js';
import kitchen from './kitchen.js';
import pedestalFan from './pedestal-fan.js';
import floodlight from './floodlight.js';
import arcade from './arcade.js';
import shrubs from './shrubs.js';
import pines from './pines.js';
import planters from './planters.js';
import tableFerns from './table-ferns.js';
import celadonUrn from './celadon-urn.js';
import porcelainVase from './porcelain-vase.js';
import marbleBust from './marble-bust.js';
import sculpture from './sculpture.js';
import woodenCrates from './wooden-crates.js';
import cantileverChair from './cantilever-chair.js';
import fourPosterBed from './four-poster-bed.js';

export const kinds=new Map([
    filingCabinet, bookcase, deskDrawerEnd, deskLegEnd, steelTable, steelShelfTable,
    roundTable, roundStool, whiteSideChair, giltDiningChair, parkBench, coatStand,
    toilet, litterBin, washbasin, payphone, photocopier, kitchen,
    pedestalFan, floodlight, arcade, shrubs, pines, planters,
    tableFerns, celadonUrn, porcelainVase, marbleBust, sculpture, woodenCrates,
    cantileverChair, fourPosterBed
].map(kind=>[kind.name,kind]));
