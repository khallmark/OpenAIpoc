// ISO non-4 TACP.EXE payloads at 3152280: speed, delay, launch and contact.
// Auto uses delay / 4 at 36 Hz. Explosion sounds come from the damage type,
// independently of the projectile's contact sample (notably cannon HE and IN).
const cannon=[22,34,'megcanon','bullet3'], heavy=[14,80,'marsec1'], mini=[14,65,'marsec2'], toxin=[22,8,'toxigun'];
export const payloads={
    lawpistol:[22,18,'bullet1','bullet2'], m4000:[22,12,'bullet1','bullet2'], sniper:[36,42,'sniper','zaphit'],
    autocannon:cannon,autocannonAP:cannon,autocannonIN:cannon,plasma:[30,30,'megapol','meghit'],
    launcher:heavy,launcherAG:heavy,launcherIN:heavy,mini,miniAG:mini,miniIN:mini,
    toxigun:toxin,toxinB:toxin,toxinC:toxin,stun:[22,44,'megastun'],tracker:[22,36,'trakgun','trakhit'],
    disruptor:[26,32,'disruptr'],devastator:[26,40,'dcannon1'],sword:[32,35,'powers'],
    brainsucker:[8,64,'powers'],entropy:[8,100,'entropy'],dimension:[16,96,'dimnmisl'],
    // Equipment demonstrations without a standard ammunition clip.
    forceweb:[26,0,'dstablsr'],destabiliser:[34,14,'dstablsr'],mindbender:[0,0,'psionic1']
};
// UFO2P.EXE 1618400, indexed by the same weapon row as battle.js. City uses
// twice the listed delay at 36 Hz. The split fragments share one launch sound.
export const cityGuns=[
    [12,'bolter'],[12,'lancer'],[12,'mplasma1'],[12,'mplasma2'],[6,'multplas'],
    [15,'disrupt1'],[17,'disrupt2'],[20,'disrupt3'],[6,'mcannon'],[36,'janitor'],
    [70,'justice'],[42,'hellfire'],[90,'retrib'],[90,'dinvrsn1'],[90,'stasis'],[120,'ruptmult'],
    [4,'meglaser'],[4,'marsdef'],[6,'repeater'],[18,'airguard'],[24,'gr_missl'],[8,'marsplas'],
    [34,'mars_glm'],[7,'tnkcanon'],[90,'mbspread']
];

export function soundEvents(shot,id) {
    if (shot.device) return [];
    const events=[];
    const add=(time,file)=>events.push({time,file});
    for (const [i,{fire,impact,w,quiet,hops}] of shot.rounds.entries()) {
        if (w) {
            if (fire<0) continue; // point defence's light-only copy of the missile
            if (!quiet) add(fire,'strategc/weapons/'+cityGuns[w.row][1]);
            if (w.row===15) add(impact,'extra/mbspread');
            // As in extract_vehicle_equipment, the guided/unguided impact is inferred.
            if (!w.pointDefence && w.row!==16 && w.row!==17 && w.row!==15)
                add(impact,'strategc/explosns/'+(w.guided?'explosn2':'explosn1'));
            continue;
        }
        const [,,launch,contact]=payloads[id] ?? [];
        if (launch || shot.quiet) add(fire,'tactical/weapons/'+(launch ?? 'throw1'));
        if (contact) add(impact,'tactical/weapons/'+contact);
        for (const time of hops ?? []) add(time,'tactical/weapons/boomroid');
        let burst;
        if (['smoke','stungas','aliengas','launcherAG','miniAG'].includes(id)) burst='gasexpls';
        if (['fire','autocannonIN','launcherIN','miniIN'].includes(id)) burst='firexpls';
        if (id==='psi') burst='psigrnad';
        if (['ap','grenade','mine','boomeroid','vortex','autocannon','launcher','mini','dimension'].includes(id))
            burst=i%2?'explosn2':'explosn1';
        if (burst) add(impact,'tactical/explosns/'+burst);
    }
    return events.sort((a,b)=>a.time-b.time);
}
