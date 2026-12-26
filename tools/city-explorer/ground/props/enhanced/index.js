// One file per kind. `surface` says which material each ink stands for, and
// `build` replaces the vanilla shape. A kind without `build` keeps that shape.
// `copies` marks an object with no vanilla shape. Each copy gives the tag and
// offset of every map tile it covers, and how far it is turned. `placed` is how
// many the maps hold, which validate.mjs counts.
import {rubble} from '../../remains.js';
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
import beds from './group-beds.js';
import sofas from './group-sofas.js';
import chairs from './group-chairs.js';
import tables from './group-tables.js';
import cabinets from './group-cabinets.js';
import kitchenBath from './group-kitchen-bath.js';
import smallRoom from './group-small-room.js';
import counters from './group-counters.js';
import arcadeGym from './group-arcade-gym.js';
import shopStock from './group-shop-stock.js';
import filmSets from './group-film-sets.js';
import statues from './group-statues.js';
import garden from './group-garden.js';
import escalators from './group-escalators.js';
import examTables from './group-exam-tables.js';
import bodies from './group-bodies.js';
import fairground from './group-fairground.js';
import robots from './group-robots.js';
import groundVehicles from './group-ground-vehicles.js';
import machines from './group-machines.js';
import vats from './group-vats.js';
import ordnance from './group-ordnance.js';
import containers from './group-containers.js';
import beltGoods from './group-belt-goods.js';
import wreckage from './group-wreckage.js';
import cartons from './group-cartons.js';
import baseEquipment from './group-base-equipment.js';
import alienPlants from './group-alien-plants.js';
import alienTubes from './group-alien-tubes.js';
import ufoFittings from './group-ufo-fittings.js';
import wallLamps from './group-wall-lamps.js';
import wallEnergyBars from './group-wall-energy-bars.js';
import wallWarningLights from './group-wall-warning-lights.js';
import wallPlaques from './group-wall-plaques.js';
import wallLitSigns from './group-wall-lit-signs.js';
import wallScoreboard from './group-wall-scoreboard.js';
import wallReliefs from './group-wall-reliefs.js';
import wallDoors from './group-wall-doors.js';
import wallPosters from './group-wall-posters.js';
import wallBoards from './group-wall-boards.js';
import wallPictures from './group-wall-pictures.js';

// Objects with no vanilla shape, one file per family. `runs` ties them to the
// atlas like `packed` in props.js: the first index, then the tags that follow it.
export const families={
    beds, sofas, chairs, tables, cabinets, kitchenBath,
    smallRoom, counters, arcadeGym, shopStock, filmSets, statues,
    garden, escalators, examTables, bodies, fairground, robots,
    groundVehicles, machines, vats, ordnance, containers, beltGoods,
    wreckage, cartons, baseEquipment, alienPlants, alienTubes, ufoFittings,
    wallLamps, wallWarningLights, wallPlaques, wallLitSigns, wallScoreboard,
    wallReliefs, wallDoors, wallPosters, wallBoards, wallPictures, wallEnergyBars
};
export const groups=Object.values(families);

const others=[
    filingCabinet, bookcase, deskDrawerEnd, deskLegEnd, steelTable, steelShelfTable,
    roundTable, roundStool, whiteSideChair, giltDiningChair, parkBench, coatStand,
    toilet, litterBin, washbasin, payphone, photocopier, kitchen,
    pedestalFan, floodlight, arcade, shrubs, pines, planters,
    tableFerns, celadonUrn, porcelainVase, marbleBust, sculpture, woodenCrates,
    cantileverChair
];
export const kinds=new Map([...others, ...groups.flatMap(group=>group.kinds)].map(kind=>[kind.name,kind]));

// The library models that each family draws, for the list on the Models page.
// Broken pieces and the City's gate belong to no kind of prop. Rubble has no family:
// it takes the place of what a fight destroys.
const loose={otherProps:['debris','dimension-gate']};
const drawn=({model, models={}, copies=[]})=>[model, ...Object.values(models), ...copies.map(copy=>copy.model)];
export const shelves=Object.entries({...families, otherProps:{kinds:others}})
    .map(([family,{kinds}])=>[family,[...new Set(kinds.flatMap(drawn)),...(loose[family] ?? [])].filter(Boolean)])
    .concat([['rubble',rubble]]);
