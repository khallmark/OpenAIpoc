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
import parkFigures from './group-park-figures.js';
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
import ufoWebsTorn from './group-ufo-webs-torn.js';
import alienTubes from './group-alien-tubes.js';
import ufoFittings from './group-ufo-fittings.js';
import wallLamps from './group-wall-lamps.js';
import stationShrubs from './group-station-shrubs.js';
import templePipework from './group-temple-pipework.js';
import alienRibs from './group-alien-ribs.js';
import railings from './group-railings.js';
import strutPanels from './group-strut-panels.js';
import powerFans from './group-power-fans.js';
import sewerRailings from './group-sewer-railings.js';
import templeDebris from './group-temple-debris.js';
import trusses from './group-trusses.js';
import conveyors from './group-conveyors.js';
import stoneLanterns from './group-stone-lanterns.js';
import slattedWalls from './group-slatted-walls.js';
import wallFittings from './group-wall-fittings.js';
import stadiumSeats from './group-stadium-seats.js';
import emblemDoors from './group-emblem-doors.js';
import factoryBelts from './group-factory-belts.js';
import turbinePoleStool from './group-turbine-pole-stool.js';
import interrogation from './group-interrogation.js';
import constructionRailings from './group-construction-railings.js';
import openRailings from './group-open-railings.js';
import robotRailings from './group-robot-railings.js';
import armsRailings from './group-arms-railings.js';
import stairRailings from './group-stair-railings.js';
import postFrames from './group-post-frames.js';
import trussInfill04 from './group-truss-infill-04.js';
import baseWallEquipment from './group-base-wall-equipment.js';
import ufoWebs from './group-ufo-webs.js';
import benches from './group-benches.js';
import serviceRobots from './group-service-robots.js';
import doorPanels from './group-door-panels.js';
import portBatter from './group-port-batter.js';
import columns01020305 from './group-columns-01-02-03-05.js';
import ufoHull57 from './group-ufo-hull-57.js';
import castHousings from './group-cast-housings.js';
import archHulls from './group-arch-hulls.js';
import walls2737 from './group-walls-27-37.js';
import senateStairs from './group-senate-stairs.js';
import columns040510 from './group-columns-04-05-10.js';
import tubeRamps from './group-tube-ramps.js';
import earthBanks from './group-building-block-10.js';
import tubeWalls from './group-tube-walls.js';
import templeColumns from './group-temple-columns.js';
import studioStairs from './group-studio-stairs.js';
import buildingBlock25 from './group-building-block-25.js';
import speck from './group-speck.js';
import tubePanels from './group-tube-panels.js';
import buildingBlock15 from './group-building-block-15.js';
import wallRacks from './group-wall-racks.js';
import baseGate from './group-base-gate.js';
import alienMound from './group-alien-mound.js';
import slopes12 from './group-slopes-12.js';
import corphqHills from './group-corphq-hills.js';
import alienWalls from './group-alien-walls.js';
import alienGlowPosts from './group-alien-glow-posts.js';
import hoopsRails from './group-hoops-rails.js';
import ducts from './group-ducts.js';
import buildingBlocks07 from './group-building-blocks-07.js';
import stadiumStairs from './group-stadium-stairs.js';
import buildingBlocks from './group-building-blocks-10-27.js';
import ufoHullHide from './group-ufo-hull-hide.js';
import hallStairs from './group-hall-stairs.js';
import stairs07 from './group-stairs-07.js';
import wallLadders from './group-wall-ladders.js';
import basaltFloors from './group-basalt-floors.js';
import alienCorners from './group-alien-block-40.js';
import scaffoldFences from './group-scaffold-fences.js';
import baseWallFittings from './group-base-wall-fittings.js';
import wallPanels from './group-wall-panels.js';
import wallSconces from './group-wall-sconces.js';
import wallUplighters from './group-wall-uplighters.js';
import pipeFeet from './group-pipe-feet.js';
import trunkPipes from './group-trunk-pipes.js';
import factoryMachines from './group-factory-machines.js';
import stationTrees from './group-station-trees.js';
import basaltBlocks from './group-basalt-blocks.js';
import alienBlocks from './group-alien-blocks.js';
import structuralColumns from './group-structural-columns.js';
import officeColumns from './group-office-columns.js';
import alienBlock from './group-alien-block.js';
import baseFittings from './group-base-fittings.js';
import alienFlesh from './group-alien-flesh.js';
import wallBraces from './group-wall-braces.js';
import hydroCrops from './group-hydro-crops.js';
import baseWallPanels from './group-base-wall-panels.js';
import alienWebs from './group-alien-webs.js';
import ufoHulls from './group-ufo-hulls.js';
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
import postsAndColumns from './group-posts-and-columns.js';
import fittings from './group-fittings.js';
import fleshVaults from './group-flesh-vaults.js';
import fleshRounds from './group-flesh-rounds.js';
import hullTatters from './group-hull-tatters.js';
import stairsAndSlopes from './group-stairs-and-slopes.js';
import alienGrowths from './group-alien-growths.js';
import bracedPanels from './group-braced-panels.js';
import cornerPosts from './group-corner-posts.js';
import carpetRamps from './group-carpet-ramps.js';
import portRamps from './group-port-ramps.js';

// Objects with no vanilla shape, one file per family. `runs` ties them to the
// atlas like `packed` in props.js: the first index, then the tags that follow it.
export const families={
    beds, sofas, chairs, tables, cabinets, kitchenBath,
    smallRoom, counters, arcadeGym, shopStock, filmSets, statues,
    garden, escalators, examTables, bodies, fairground, robots,
    groundVehicles, machines, vats, ordnance, containers, beltGoods, ufoWebsTorn,
    wreckage, cartons, baseEquipment, alienPlants, alienTubes, ufoFittings,
    wallLamps, parkFigures, stationShrubs, templePipework, alienRibs, railings,
    powerFans, sewerRailings, templeDebris, trusses, conveyors, stoneLanterns,
    slattedWalls, wallFittings, stadiumSeats, emblemDoors, factoryBelts,
    turbinePoleStool, interrogation, constructionRailings, openRailings, robotRailings,
    armsRailings, stairRailings, postFrames, trussInfill04, baseWallEquipment, ufoWebs,
    benches, serviceRobots, doorPanels, portBatter, columns01020305, ufoHull57,
    castHousings, archHulls, walls2737, senateStairs, columns040510, tubeRamps,
    earthBanks, tubeWalls, templeColumns, studioStairs, buildingBlock25, speck,
    tubePanels, buildingBlock15, wallRacks, baseGate, alienMound, slopes12, corphqHills,
    alienWalls, alienGlowPosts, hoopsRails, ducts, buildingBlocks07, stadiumStairs,
    buildingBlocks, ufoHullHide, hallStairs, stairs07, wallLadders,
    basaltFloors, alienCorners, scaffoldFences, baseWallFittings, wallPanels,
    wallSconces, wallUplighters, pipeFeet, trunkPipes, factoryMachines, stationTrees,
    basaltBlocks, alienBlocks, structuralColumns, officeColumns, alienBlock,
    baseFittings, alienFlesh, wallBraces, hydroCrops, baseWallPanels, alienWebs,
    ufoHulls, wallWarningLights, wallPlaques, wallLitSigns, wallScoreboard,
    wallReliefs, wallDoors, wallPosters, wallBoards, wallPictures, wallEnergyBars,
    postsAndColumns, fittings, fleshVaults, fleshRounds, hullTatters, stairsAndSlopes, alienGrowths,
    strutPanels, bracedPanels, cornerPosts, carpetRamps, portRamps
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
// Battle hits, broken pieces and the City's gate belong to no kind of prop. Rubble has no family:
// it takes the place of what a fight destroys.
const loose={otherProps:['battle-hits','debris','dimension-gate']};
const drawn=({model, models={}, also=[], copies=[]})=>[model, ...Object.values(models), ...also.map(more=>more.model), ...copies.flatMap(copy=>[copy.model, ...(copy.also ?? []).map(more=>more.model)])];
export const shelves=Object.entries({...families, otherProps:{kinds:others}})
    .map(([family,{kinds}])=>[family,[...new Set(kinds.flatMap(drawn)),...(loose[family] ?? [])].filter(Boolean)])
    .concat([['rubble',rubble]]);
