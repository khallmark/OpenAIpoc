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
export function lightsAt({fire, impact, from, to, color, radius}, t) {
    const lights = [];
    function flash(position, start, life, size, power) {
        const age = (t-start)/life;
        if (age >= 0 && age < 1) lights.push({position, from, color, radius:size, intensity:power*(1-age)**2});
    }
    flash(from, fire, .16, 48, 3);
    if (t >= fire && t < impact) {
        lights.push({position:mix(from,to,(t-fire)/(impact-fire)), from, color, radius:36, intensity:1.5});
    }
    flash(to, impact, radius ? 1.2 : .32, 42+radius, radius ? 6 : 2);
    return lights.sort((a,b) => b.intensity-a.intensity);
}
