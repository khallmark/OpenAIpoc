// Every hand weapon, load, thrown item and device of the tactical game, for
// the weapons playground. battle.js keeps the twelve weapons of its scripted
// firefight; the rest are added here. `icon` is the Equip Unit sprite, which
// also names the model. Where two models share a sprite, `key` is the game's
// own name of the item and names the model instead. Colours and ranges follow
// the payload and trail tables of the ISO's non-4 TACP.EXE (0x3019D8 and
// 0x20245E). Speed, damage and radius are readable approximations, as in
// battle.js.
import {weapons} from './battle.js';

const {autocannon, launcher, toxigun, grenade, sniper} = weapons;
const named = (item, name, rest) => ({...item, name, ...rest});
const mini = {...launcher, icon:21, speed:380, power:70, radius:34, size:.6, flame:15, burst:3, gap:.34};
const thrown = {kind:'thrown', color:[1,.6,.25], burst:1, gap:1, speed:0, throw:true, group:'Thrown'};
const device = {kind:'device', burst:1, gap:1, speed:0, power:0, group:'Equipment'};
// Gas, light and waves leave the building standing.
const soft = {soft:true, power:0, radius:0};

export const arsenal = {
    lawpistol: weapons.lawpistol,
    m4000: weapons.m4000,
    sniper,
    autocannon,
    autocannonAP: named(autocannon, 'Megapol Auto Cannon (AP)', {radius:0, power:34, speed:1300, tracer:7, width:1.5, color:[1,.86,.5], hit:'pierce'}),
    autocannonIN: named(autocannon, 'Megapol Auto Cannon (Incendiary)', {...soft, tracer:9, color:[1,.5,.14], hit:'fire', spread:15}),
    launcher,
    launcherAG: named(launcher, 'Marsec Heavy Launcher (Alien Gas)', {...soft, ammo:18, color:[1,.45,.9], hit:'aliengas', spread:48}),
    launcherIN: weapons.launcherIN,
    mini: named(mini, 'Marsec MiniLauncher (HE)', {ammo:23}),
    miniAG: named(mini, 'Marsec MiniLauncher (Alien Gas)', {...soft, ammo:22, color:[1,.45,.9], hit:'aliengas', spread:26}),
    miniIN: named(mini, 'Marsec MiniLauncher (Incendiary)', {...soft, ammo:24, hit:'fire', spread:19}),
    plasma: weapons.plasma,
    toxigun: named(toxigun, 'Toxigun (Toxin A)'),
    toxinB: named(toxigun, 'Toxigun (Toxin B)', {color:[.2,1,.4], spark:[.2,1,.4], puff:[.12,.55,.25], power:8}),
    toxinC: named(toxigun, 'Toxigun (Toxin C)', {color:[.12,.95,.85], spark:[.12,.95,.85], puff:[.08,.5,.45], power:10}),
    stun:    {name:'Megapol Stun Grapple',  icon:25, kind:'arc',  color:[.35,.68,1], burst:1, gap:.5, speed:900, reach:100, charge:.2, hit:'shock', ...soft},
    tracker: {name:'Megapol Tracker Gun',   icon:28, kind:'dart', color:[1,.16,.1],  burst:1, gap:.5, speed:900, hit:'beacon', ...soft},
    forceweb:{name:'ForceWeb (Debugger Cannon)', icon:31, key:'AEQUIPMENTTYPE_FORCEWEB', kind:'web', color:[.3,.95,1], burst:1, gap:1, speed:260, reach:100, charge:.25, hit:'web', ...soft},
    disruptor: weapons.disruptor,
    devastator: weapons.devastator,
    destabiliser: {name:'Dimension Destabiliser', icon:36, kind:'warp', color:[1,.35,.85], burst:1, gap:.4, speed:620, power:58, radius:0, charge:.25, hit:'warp'},
    mindbender: {name:'Mind Bender',        icon:38, kind:'psi',  color:[.72,.35,1], burst:1, gap:1, speed:200, hit:'psi', spread:30, charge:.3, ...soft},
    sword:   {name:'Power Sword',           icon:43, kind:'slash',color:[1,.9,.5],   burst:1, gap:.5, speed:0, reach:26, power:75, radius:0, hit:'melt'},
    brainsucker:{name:'Brainsucker Launcher', icon:44, kind:'pod', color:[.2,.95,.25], burst:1, gap:1, speed:210, ammo:56, lob:7, hit:'slime', ...soft},
    entropy: {name:'Entropy Launcher',      icon:45, kind:'enzyme', color:[.2,1,.35], burst:1, gap:1, speed:260, power:18, radius:0, charge:.2, hit:'enzyme'},
    dimension: weapons.dimension,

    grenade: named(grenade, grenade.name, {...thrown, power:grenade.power, radius:grenade.radius, fuse:.7, lamp:[1,.2,.1]}),
    ap:      {...thrown, name:'Megapol AP Grenade',      icon:0,  power:56,  radius:26, fuse:.7, lamp:[1,.3,.15], hit:'shrapnel'},
    stungas: {...thrown, name:'Megapol Stun Grenade',    icon:1,  color:[.3,1,.45], fuse:.4, lamp:[.3,1,.45], hit:'stungas', spread:40, ...soft},
    smoke:   {...thrown, name:'Megapol Smoke Grenade',   icon:2,  color:[.8,.8,.8], fuse:.3, hit:'smoke', spread:44, ...soft},
    aliengas:{...thrown, name:'Alien Gas Grenade',       icon:26, color:[1,.45,.95], fuse:.4, lamp:[1,.4,.9], hit:'aliengas', spread:40, ...soft},
    fire:    {...thrown, name:'Incendiary Grenade',      icon:58, color:[1,.5,.16], fuse:.4, lamp:[1,.45,.1], hit:'fire', spread:32, ...soft},
    psi:     {...thrown, name:'PSI-Grenade',             icon:30, color:[.72,.35,1], fuse:.8, lamp:[.72,.35,1], hit:'psi', spread:56, ...soft},
    mine:    {...thrown, name:'Marsec Proximity Mine',   icon:3,  power:75,  radius:34, fuse:1.7, lamp:[1,.14,.08]},
    boomeroid:{...thrown,name:'Boomeroid',               icon:42, power:70,  radius:32, fuse:1.3, hops:4, lamp:[1,.5,.15]},
    vortex:  {...thrown, name:'Vortex Mine',             icon:48, color:[.62,.4,1], power:150, radius:66, fuse:1.4, core:[.9,.8,1], burn:[.6,.35,1], soot:[.24,.2,.32], lamp:[.62,.4,1], hit:'vortex'},

    shield:    {...device, name:'Personal Disruptor Shield', icon:49, color:[.2,.5,1],    work:'shield', worn:true,    says:'Two hits absorbed'},
    barrier:   {...device, name:'Dimension Force Field',     icon:52, color:[.95,.35,.9], work:'barrier', worn:true,   says:'Two hits stopped'},
    cloak:     {...device, name:'Personal Cloaking Field',   icon:51, color:[.25,1,.35],  work:'cloak', worn:true,     says:'Cloaked'},
    teleporter:{...device, name:'Personal Teleporter',       icon:50, color:[.35,1,.8],   work:'teleport', worn:true,  says:'Moved to target'},
    mindshield:{...device, name:'Mind Shield',               icon:37, color:[.6,.5,1],    work:'mindshield', worn:true,says:'Three psi waves deflected'},
    scanner:   {...device, name:'Motion Scanner',            icon:55, color:[.25,.9,1],   work:'scanner',   says:'Movement at target'},
    multitracker:{...device,name:'Multi-Tracker',            icon:29, color:[.35,1,.45],  work:'tracker',   says:'Tracking'},
    detector:  {...device, name:'Alien Detector',            icon:39, color:[1,.68,.2],   work:'detector',  says:'Alien at target'},
    medikit:   {...device, name:'Medi-kit',                  icon:54, color:[.35,1,.5],   work:'heal',      says:'Treated'}
};

// What the aliens carry in the game. X-COM can use everything once captured.
export const alienItems = ['disruptor','devastator','dimension','brainsucker','entropy','boomeroid','vortex',
    'aliengas','shield','barrier','cloak','teleporter'];
