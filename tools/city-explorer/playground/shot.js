// Both viewers keep positions in map coordinates, including the unscaled Z.
export function projection(center, yaw, pitch, scale, rise, panX = 0, panY = 0) {
    const [X,Y,Z] = center, a = Math.cos(yaw), b = Math.sin(yaw);
    const tilt = Math.sin(pitch), up = Math.cos(pitch)*rise;
    return {
        screen([x,y,z]) {
            return [panX + scale*(b*(x-X)-a*(y-Y)),
                panY + scale*(tilt*(a*(x-X)+b*(y-Y))-up*(z-Z))];
        },
        plane(u,v,z) {
            const side = (u-panX)/scale, depth = ((v-panY)/scale+up*(z-Z))/tilt;
            return [X+b*side+a*depth,Y-a*side+b*depth,z];
        }
    };
}

export const mix = (a,b,k) => a.map((x,i) => x+(b[i]-x)*k);

// Evaluate from replay time, never wall time: a backwards seek removes all
// future light, including the moving projectile and the impact afterglow.
//
// A shot lights the scene in four steps: a pale muzzle flash, a round whose
// light stretches back along its trail (a beam lights its whole length), a
// near-white burst that settles into the weapon's colour, and cooling embers.
// `glow` is where the burst shines from, just clear of the surface it hit.
// `rounds` lists a burst. A `quiet` shot is thrown: no flash and no glow until
// it goes off, at `impact`, some time after it has come to rest.
export function lightsAt({rounds, ...shot}, t) {
    return (rounds ?? [{}]).flatMap(round => roundLights({...shot, ...round}, t)).sort((a,b) => b.intensity-a.intensity);
}

function roundLights({fire, impact, from, to, glow = to, color, radius, beam, quiet, tracer=44, soft}, t) {
    const lights = [], pale = mix(color,[1,.97,.9],.7), ember = mix(color,[1,.36,.08],.75);
    function flash(position, start, life, size, power, tint, rest) {
        const age = (t-start)/life;
        if (age >= 0 && age < 1) lights.push({position, color:tint, radius:size, intensity:power*(1-age)**2, ...rest});
    }
    if (!quiet) flash(from, fire, .16, 58, 2.6, pale);
    if (beam) flash(to, fire, .22, 52, 2.4, color, {tail:from.map((x,i) => x-to[i])});
    else if (!quiet && t >= fire && t < impact) {
        const position = mix(from,to,(t-fire)/(impact-fire));
        const back = Math.min(1,tracer/Math.hypot(...position.map((x,i) => x-from[i])));
        lights.push({position, color, radius:56, intensity:1.7, tail:from.map((x,i) => (x-position[i])*back)});
    }
    // Gas, fire and psychic effects supply their own light in ground/looks.js.
    if (soft) return lights;
    flash(glow, impact, .14, 60+radius*1.4, radius ? 5 : 2, pale);
    flash(glow, impact, radius ? .9 : .32, 48+radius*1.3, radius ? 3.4 : 1.4, color);
    // Two slow beats keep the embers alive without wall time or randomness.
    if (radius) flash(glow, impact, 1.9, 26+radius*.8, 1.5*(.85+.15*Math.sin(t*23)*Math.sin(t*9.1)), ember);
    return lights;
}
