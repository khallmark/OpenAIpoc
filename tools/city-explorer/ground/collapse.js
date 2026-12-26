// What falls when a part of a building breaks, by the original's rules. This is
// game/state/rules/battle/battlesupport.cpp and BattleMapPart::updateOriginalFalling again.
// docs/original-game/findings/battle-collapse.md has the evidence for each rule.
import {strengthsOf} from './strengths.js';

// The original's clock, and how far a part has fallen after so many of its ticks:
// 124 * ticks^2 / 2048 of the 40 steps in a storey.
const TICKS=36, STEPS=4, PULL=124/2048/40/STEPS**2;
/** The same fall in map units a second, squared. A storey is 20. */
export const FALL=2*20*PULL*(TICKS*STEPS)**2;
const CHECKS=64, FALLING=112, UNBREAKABLE=255;
const [GROUND,LEFT,RIGHT,PROP]=[0,1,2,3];
// Maps made up for tests have no tileset.
const plain=[{strength:58,floor:true},{strength:46,holds:true},{strength:46,holds:true},{strength:30}]
    .map(part=>({size:4,code:0,...part}));

/** Lists what each part of a map is, by its slot. */
export function strengths(map, parts) {
    const known=map.set ? strengthsOf(map.set.slice(0,2)) : new Map();
    return parts.map(({sprite,kind})=>known.get(sprite*8+kind) ?? plain[kind]);
}

/** Whether what stands in a cell would stay up. `at` finds a part's strengths by cell and kind. */
export function supported([w,h,d], at, [x,y,z], kind) {
    const inside=(a,b,c)=>a>=0 && b>=0 && c>=0 && a<w && b<h && c<d;
    const part=(a,b,c,k)=>inside(a,b,c) ? at(a,b,c,k) : undefined;
    const floor=(a,b,c)=>{ const p=part(a,b,c,GROUND); return p?.floor ? p : undefined; };
    // A wall carries what rests on it unless it hangs from something itself.
    const carries=(a,b,c,k)=>{ const p=part(a,b,c,k); return !!p && (p.holds || !p.lift && !p.apart && !p.code); };
    const props=(a,b,c)=>!!part(a,b,c,PROP)?.holds;
    const any=(...found)=>found.some(Boolean);

    // The four sides are north, east, south and west.
    function byCode(code, a, b, c) {
        switch (code) {
        case 1: return b===0 || any(carries(a,b,c,RIGHT),part(a,b-1,c,PROP));
        case 2: return a===w-1 || any(carries(a+1,b,c,LEFT),part(a+1,b,c,PROP));
        // The original looks for the southern wall on the northern tile.
        case 3: return b===h-1 || any(carries(a,b-1,c,RIGHT),part(a,b+1,c,PROP));
        case 4: return a===0 || any(carries(a,b,c,LEFT),part(a-1,b,c,PROP));
        case 5: return c===d-1 || any(floor(a,b,c+1),part(a,b,c+1,PROP));
        case 11: return b===0 || !!floor(a,b-1,c);
        case 12: return a===w-1 || !!floor(a+1,b,c);
        case 13: return b===h-1 || !!floor(a,b+1,c);
        case 14: return a===0 || !!floor(a-1,b,c);
        case 20: return [1,2,3,4].filter(side=>byCode(side,a,b,c)).length>=3;
        case 21: return c===0 || !!part(a,b-1,c-1,PROP);
        case 22: return c===0 || !!part(a+1,b,c-1,PROP);
        case 23: return c===0 || !!part(a,b+1,c-1,PROP);
        case 24: return c===0 || !!part(a-1,b,c-1,PROP);
        case 36: return carries(a,b-1,c,LEFT) || carries(a-1,b,c,RIGHT);
        case 41: return carries(a,b-1,c,LEFT);
        case 42: return carries(a+1,b,c,RIGHT);
        case 43: return carries(a,b+1,c,LEFT);
        case 44: return carries(a-1,b,c,RIGHT);
        case 51: case 52: case 53: case 54: return byCode(code-40,a,b,c) || byCode(code-30,a,b,c);
        default: return false;
        }
    }
    // What holds a floor without help from other floors.
    const rests=(a,b,c)=>a===0 || b===0 || c===0 || a===w-1 || b===h-1 || !!part(a,b,c,GROUND)?.floating
        || carries(a,b,c-1,LEFT) || carries(a,b,c-1,RIGHT) || carries(a+1,b,c-1,LEFT) || carries(a,b+1,c-1,RIGHT) || props(a,b,c-1);
    // Whether an unbroken line of floors leads to one that rests on something.
    function leads(a, b, dx, dy) {
        while (floor(a,b,z)) {
            if (rests(a,b,z)) return true;
            a+=dx;
            b+=dy;
            // The original counts the first row and column without looking for a floor there.
            if (a===0 || b===0) return true;
        }
        return false;
    }
    const own=part(x,y,z,kind);
    if (!own || own.floating) return true;
    if (kind===PROP) return !!floor(x,y,z) || props(x,y,z-1) || byCode(own.code,x,y,z);
    if (kind===GROUND) {
        if (rests(x,y,z)) return true;
        if (own.floor) {
            // A floor that hangs from this one doesn't hold it.
            const beside=[[1,0,14],[-1,0,12],[0,1,11],[0,-1,13]].filter(([dx,dy,hangs])=>{
                const next=floor(x+dx,y+dy,z);
                return next && next.code!==hangs;
            }).length;
            if (beside>2) return true;
            if (beside<2) return false;
            if ([[0,-1],[0,1],[-1,0],[1,0]].filter(([dx,dy])=>leads(x,y,dx,dy)).length>=2) return true;
        }
        return byCode(own.code,x,y,z);
    }
    const [bx,by]=kind===LEFT ? [1,0] : [0,1];
    const stands=(a,b)=>!!floor(a,b,z) || carries(a,b,z-1,kind) || !!floor(a-bx,b-by,z) || props(a,b,z-1)
        || byCode(part(a,b,z,kind).code,a,b,z);
    if (stands(x,y)) return true;
    // A wall also stands between two walls of its line that rest on something.
    const place=kind===LEFT ? y : x;
    if (place===0 || place===(kind===LEFT ? h : w)-1) return true;
    // Both directions share one allowance of steps.
    let allowance=12;
    for (const way of [-1,1]) {
        let found=false;
        for (let a=x,b=y; !found && allowance>0; allowance--) {
            a+=way*by;
            b+=way*bx;
            if (!carries(a,b,z,kind)) { allowance--; break; }
            found=stands(a,b);
        }
        if (!found) return false;
    }
    return true;
}

/** Follows a building down as time passes. `w` is world(map). `lost(slot, fall)` hears of each
 *  part once it is known where it ends. `fall` holds when it came `loose`, when it hit something,
 *  the storey it `lands` on, how far it `drops` in map units and its `size`. It is missing for a
 *  part that something else crushed at time `t`. */
export function ruin(map, w, roll, lost) {
    const facts=strengths(map,w.parts), size=[w.W,w.H,w.D];
    const at=(x,y,z,kind)=>facts[w.alive(x,y,z,kind)];
    const checks=[], falling=[];
    let tick=0;

    function check([x,y,z]) {
        const key=(z*w.H+y)*w.W+x;
        if (!checks.includes(key)) checks.push(key);
    }
    function crush(slot, damage, t) {
        const part=w.parts[slot], {strength,after,apart}=facts[slot];
        // The original puts bare ground in place of a broken ground floor.
        if (damage<strength || strength===UNBREAKABLE || part.z===0 && part.kind===GROUND) return;
        if (!apart) check([part.x,part.y,part.z]);
        // A cracked floor still carries what stands on it. What is left of the hit goes on to it.
        if (after?.floor && part.kind===GROUND && damage-strength<after.strength) { facts[slot]=after; return; }
        w.removed.add(slot);
        lost(slot,{t});
    }
    // Look round the newest cells first. What comes loose is looked round on the next tick, so a
    // collapse spreads one ring of tiles at a time.
    function release() {
        const loosened=[];
        for (let n=0; n<CHECKS && checks.length; n++) {
            const key=checks.at(-1), cx=key%w.W, cy=Math.floor(key/w.W)%w.H, cz=Math.floor(key/(w.W*w.H));
            for (let i=0; i<27; i++) {
                const [x,y,z]=[cx+i%3-1,cy+Math.floor(i/3)%3-1,cz+Math.floor(i/9)-1];
                if (z<1 || !w.cell(x,y,z)) continue;
                const loose=[GROUND,LEFT,RIGHT,PROP].filter(kind=>!supported(size,at,[x,y,z],kind)).map(kind=>w.alive(x,y,z,kind));
                for (const slot of loose) {
                    // The rest wait until something has landed.
                    if (falling.length>=FALLING) { loosened.forEach(check); return; }
                    w.removed.add(slot);
                    falling.push({slot,part:w.parts[slot],loose:tick,steps:0});
                    if (!facts[slot].apart) loosened.push([x,y,z]);
                }
            }
            checks.pop();
        }
        loosened.forEach(check);
    }
    function move(fall) {
        const {part:{x,y,z}}=fall;
        for (let i=1; i<=STEPS; i++) {
            fall.steps++;
            const height=z-PULL*fall.steps*(fall.steps+1), level=Math.floor(height);
            // Only a floor stops it. It passes through walls and props.
            const under=height<0 ? undefined : w.alive(x,y,level,GROUND);
            if (height>=0 && ((height-level)*40>3 || under===undefined)) continue;
            const hit=(tick-1+i/STEPS)/TICKS, lands=Math.max(0,level), {size}=facts[fall.slot];
            lost(fall.slot,{loose:fall.loose/TICKS,hit,lands,drops:(z-Math.max(0,height))*20,size});
            const speed=Math.max(1,Math.floor(Math.ceil(fall.steps/STEPS)*124/512));
            const damage=Math.floor(speed*size*4*(80+Math.floor(roll()*41))/100);
            for (const slot of [under,w.alive(x,y,lands,PROP)]) if (slot!==undefined) crush(slot,damage,hit);
            return true;
        }
    }
    return {
        /** Something else broke the part in this slot at time t. */
        broke(slot, t) {
            const {x,y,z}=w.parts[slot];
            if (!checks.length && !falling.length) tick=Math.max(tick,Math.floor(t*TICKS));
            if (!facts[slot].apart) check([x,y,z]);
        },
        /** Carry on until time t, or until everything lies still. */
        until(t) {
            while ((checks.length || falling.length) && (tick+1)/TICKS<=t) {
                tick++;
                release();
                for (const fall of [...falling]) if (move(fall)) falling.splice(falling.indexOf(fall),1);
            }
        }
    };
}
