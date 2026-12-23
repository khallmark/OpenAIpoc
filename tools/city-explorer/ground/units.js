// The model library in the battlescape: remastered soldiers and weapons for
// the firefight, and a line-up of the finished people or aliens. The page
// keeps its older figures when the library is missing.
import {RISE, RELEASE, suits, weapons, openFloor} from './battle.js';
import {project, build, LIGHT_WALLS} from './effects.js';
import {arms} from './arms.js';
import {groundLight} from '../scene-light.js';
import {SEEN} from '../fields.js';

const LIBRARY = '../models/';
// Checklist names of the four suits in battle.js, in the same order.
const WORN = ['X-COM Agent (Human)', 'Megapol Body Armor', 'Marsec Body Unit', 'X-COM Body Shield'];
// The default camera looks along this diagonal, so the line-up faces it.
const YAW = Math.PI/4, TO_CAMERA = [Math.cos(YAW)*Math.cos(Math.PI/6), Math.sin(YAW)*Math.cos(Math.PI/6), Math.sin(Math.PI/6)/RISE];

// Device pixels to a unit below which a soldier needs only the next level of
// detail. A level holds until the zoom is a tenth past its limit, so a view at
// the limit does not flicker between two.
const SIMPLER = [9, 4.5];

// The frame's light is that of a sheltered room. Scale it as the scene shader
// lights a floor at the same point: under the sky or a roof, in sun or shadow.
const shelter = `
#define NEARBY_WALLS
uniform vec3 center, room, open, key;
uniform highp sampler2D skyDepth;
uniform highp sampler2DShadow sunDepth;
vec3 shelter(vec3 world, vec3 n, out float outside) {
    vec3 p=world-center;
    vec3 above=.5+.5*vec3(p.xy/(center.xy+4.),-(p.z+.5)/(center.z+1.));
    vec3 lit=.5+.5*vec3((p.xy-p.z*vec2(-.72,.46))/(center.xy+center.z*vec2(.72,.46)+4.),-p.z/(center.z+1.));
    vec3 direct=key*max(0.,dot(n,sun));
    outside=step(above.z,texture(skyDepth,above.xy).r);
    // The scene mixes display colours; this scales linear light.
    return pow((mix(room,open,outside)+direct*texture(sunDepth,lit))/(room+direct),vec3(2.2));
}`;
const finish = `
uniform vec4 angle;
uniform vec3 fog;
uniform float haze, front;
vec3 finish(vec3 rgb, vec3 n, vec3 world) {
    float far=max(0.,front-1.41421356*dot(world.xy-center.xy,angle.xy));
    return mix(rgb,fog,min(.75,1.-exp(-far*haze)));
}`;

// `redraw` is called when a unit that was left out has loaded.
export async function openUnits(gl, redraw) {
    const [{T, load, bounds, steady}, {createPen}, rows] = await Promise.all([import('../models/stage.js'), import('../models/live.js'),
        fetch(`${LIBRARY}checklist.json`).then(r => r.ok ? r.json() : Promise.reject(Error(`Model checklist: ${r.status}`)))]);
    const finished = rows.filter(r => r.model && !['missing','blockout','no model needed'].includes(r.state));
    const pen = createPen(gl, {project, finish, shelter});
    pen.use({});
    const program = gl.getParameter(gl.CURRENT_PROGRAM);
    for (const [name, slot] of [['sunDepth',1],['skyDepth',6],['nearbyWalls',LIGHT_WALLS]]) gl.uniform1i(gl.getUniformLocation(program, name), slot);

    // The fight keeps its models at full texture size. The line-up's go when it does.
    const shelf = new Map(), guests = new Map();
    function open(id, needed) {
        if (shelf.has(id)) return shelf.get(id);
        const from = needed ? guests : shelf;
        if (!from.has(id)) from.set(id, load(id, `${LIBRARY}glb/`).then(model => Object.assign(model, pen.upload(model.root, needed && width(model.root, needed))))
            .catch(e => { from.delete(id); throw e; }));
        return from.get(id);
    }
    // The narrowest texture with this many texels to a unit of the model's skin.
    function width(root, needed) {
        const corners = [0,1,2].map(() => new T.Vector3()), spots = [0,1,2].map(() => new T.Vector2());
        let skin = 0, sheet = 0;
        root.traverse(({isMesh, geometry, material}) => {
            if (!isMesh || !material.map) return;
            const {index, attributes: {position, uv}} = geometry;
            for (let i = 0; i < index.count; i += 3) {
                const [a, b, c] = corners.map((v, k) => v.fromBufferAttribute(position, index.getX(i+k)));
                const [d, e, f] = spots.map((v, k) => v.fromBufferAttribute(uv, index.getX(i+k)));
                skin += b.sub(a).cross(c.sub(a)).length();
                sheet += Math.abs(e.sub(d).cross(f.sub(d)));
            }
        });
        return 2**Math.max(9, Math.ceil(Math.log2(needed*Math.sqrt(skin/sheet))));
    }
    function release() {
        for (const model of guests.values()) model.then(pen.release, () => {});
        guests.clear();
    }
    const worn = WORN.map(name => finished.find(r => r.name===name)?.model), spare = worn.find(Boolean);
    if (!spare) throw Error('No suit is finished.');
    const people = await Promise.all(worn.map(id => open(id ?? spare)));
    // Models of weapons, rounds and devices, by the number of their icon.
    const stock = new Map();
    async function fetchItems(items) {
        const done = await Promise.allSettled(items.flatMap(({icon, ammo}) => [icon, ammo ?? icon]).map(async icon => {
            try {
                const model = await open(finished.find(r => r.art===`item${icon}`).model);
                model.root.updateMatrixWorld(true);
                stock.set(icon, model);
            } catch (cause) { throw Error(`The model of item ${icon} could not be loaded.`, {cause}); }
        }));
        const failed = done.find(d => d.reason);
        if (failed) throw failed.reason;
    }
    // The fight does not start with a weapon missing. Opening again retries.
    await fetchItems(Object.values(weapons));
    // The game says which weapons take both hands. The rest use the clips that
    // leave the left arm free.
    const both = new Set(rows.filter(r => r.hands===2).map(r => r.art));
    const twoHanded = item => both.has(`item${item.icon}`);
    const clip = (item, name) => twoHanded(item) ? name : `${name}_one_handed`;

    // Blend clips given as [name, seconds, weight]. Nothing carries over from
    // the last call, so scrubbing and replays give the same pose.
    function pose(model, mix) {
        model.mixer.stopAllAction();
        for (const [name, time, weight] of mix) {
            const clip = model.clips.find(c => c.name===name) ?? model.clips[0];
            if (!clip || !weight) continue;
            const action = model.mixer.clipAction(clip).play();
            action.time = time % clip.duration;
            action.setEffectiveWeight(weight);
        }
        model.mixer.update(0);
        model.root.updateMatrixWorld(true);
    }
    // Ground is left-handed, so the subject's left (+X) is mirrored back here.
    function stand([x, y, z], yaw) {
        const c = Math.cos(yaw), s = Math.sin(yaw);
        return new T.Matrix4().set(s,0,c,x, -c,0,s,y, 0,1/RISE,0,z, 0,0,0,1);
    }
    const across = new T.Vector3(1,0,0), parent = new T.Quaternion();
    // Lean the body above the hips toward a higher or lower target.
    function lean(model, pitch) {
        const spine = model.root.getObjectByName('spine');
        spine.parent.getWorldQuaternion(parent);
        const axis = across.clone().applyQuaternion(parent.invert());
        spine.quaternion.premultiply(new T.Quaternion().setFromAxisAngle(axis, -pitch));
        model.root.updateMatrixWorld(true);
    }

    // The weapons are drawn apart from the soldiers, so give each soldier a
    // point where the left hand should reach.
    function arm(person) {
        person.support = Object.assign(new T.Object3D(), {name: 'support'});
        person.root.getObjectByName('grip_r').add(person.support);
        return person;
    }
    new Set(people).forEach(arm);
    // The aliens' own soldier stands in for units with `alien: true`. It shares
    // the human skeleton, clips and hands. Fetched when the first one appears;
    // a soldier takes its place only if it cannot be had.
    const invader = finished.find(r => r.name==='Anthropod')?.model;
    let alien = null, called = !invader;
    function enemy() {
        if (!called) {
            called = true;
            open(invader).then(arm).catch(e => { console.warn('The Anthropod could not be loaded.', e); return people[0]; })
                .then(model => { alien = model; redraw(); });
        }
        return invader ? alien : people[0];
    }
    // Where each weapon ends in the firing pose. The older weapons are boxes.
    const muzzles = {}, grip = people[0].root.getObjectByName('grip_r').matrixWorld;
    function measure(key, item) {
        const swung = item.throw || item.kind==='slash';
        pose(people[0], [swung ? ['throw', RELEASE, 1] : [clip(item, 'fire'), .04, 1]]);
        const tip = swung ? new T.Vector3() : stock.get(item.icon)?.root.getObjectByName('muzzle')?.getWorldPosition(new T.Vector3())
            ?? (arms[key] ? new T.Vector3(0, arms[key][0][2], Math.max(...arms[key].map(([x,,, half]) => x+half))) : new T.Vector3(0, 0, 2));
        const {x, y, z} = tip.applyMatrix4(grip);
        muzzles[key] = [z, -x, y/RISE];
    }
    for (const key in weapons) measure(key, weapons[key]);
    // Fetch an item the firefight does not use. Returns its muzzle, or nothing
    // until it has loaded; `redraw` tells when to ask again.
    const ordered = new Set();
    function equip(key, item) {
        if (!muzzles[key] && !ordered.has(key)) {
            ordered.add(key);
            fetchItems([item]).catch(e => console.warn(`${item.name} could not be loaded.`, e)).then(() => { measure(key, item); redraw(); });
        }
        return muzzles[key];
    }
    // Thin out a figure and what it holds, as a teleporter does; 1 is solid again.
    function veil(model, see) {
        if (see===1 && !model.veiled) return;
        model.veiled = see<1;
        model.root.traverse(({isMesh, material: m}) => {
            if (!isMesh) return;
            const {opacity, transparent} = m.userData.solid ??= {opacity: m.opacity, transparent: m.transparent};
            Object.assign(m, {opacity: opacity*see, transparent: transparent || see<1});
        });
    }

    let lod = 0;
    function light({rig, hazy, front, angle, scale, pan, center, sceneLight = groundLight(rig, RISE, [])}) {
        const [cos, sin, tilt, rise] = angle, size = scale[0]*gl.drawingBufferWidth/Math.SQRT2;
        while (lod < SIMPLER.length && size < SIMPLER[lod]) lod++;
        while (lod && size > SIMPLER[lod-1]*1.1) lod--;
        pen.use({angle, scale, pan, center, room: rig.room, open: rig.sky, key: rig.key, fog: rig.fog, haze: hazy ? rig.haze[0] : 0, front,
            sceneLight, ortho: true, eye: [cos*rise, sin*rise, tilt]});
    }

    function fight({units: soldiers, items}, view, boxes) {
        light(view);
        for (const {icon, at, dir, roll} of items) {
            const model = stock.get(icon);
            if (!model) continue;
            // Missiles stand on their tails in the library. Lay them along the way.
            const place = stand(at, Math.atan2(dir[1], dir[0]));
            place.multiply(new T.Matrix4().makeRotationX(roll || Math.PI/2-Math.atan2(dir[2]*RISE, Math.hypot(dir[0], dir[1]))));
            pen.draw(model, place);
        }
        for (const u of soldiers) {
            const see = u.fade ?? 1;
            if (!u.visible || see<.01) continue;
            const person = u.alien ? enemy() : people[suits.indexOf(u.suit)], gun = !u.empty && stock.get(u.item.icon);
            if (!person) continue; // still loading
            const toward = to => Math.atan2(to[1]-u.at[1], to[0]-u.at[0]);
            const from = toward(u.turn.from ?? u.aim), swing = toward(u.aim)-from;
            const yaw = from + Math.atan2(Math.sin(swing), Math.cos(swing))*u.turn.done;
            const firing = u.since < person.clips.find(c => c.name===clip(u.item, 'fire')).duration;
            const idle = u.empty ? 'idle' : `idle_${twoHanded(u.item) ? 'two' : 'one'}_handed`;
            // What is thrown or worn is not aimed.
            const ready = u.item.throw || u.item.worn ? 0 : u.ready;
            if (u.swing!==null) pose(person, [['throw', u.swing, 1]]);
            else pose(person, [[idle, u.time, 1-ready], firing && !u.item.work ? [clip(u.item, 'fire'), u.since, ready] : [clip(u.item, 'aim'), u.time, ready]]);
            const run = Math.hypot(u.aim[0]-u.at[0], u.aim[1]-u.at[1]);
            lean(person, (u.swing!==null || u.item.work ? 0 : ready)*Math.max(-.6, Math.min(.6, Math.atan2((u.aim[2]-u.at[2])*RISE, run))));
            const hold = twoHanded(u.item) && gun?.root?.getObjectByName('support');
            person.twoHanded = Boolean(hold);
            if (hold) { hold.getWorldPosition(person.support.position); steady(person); }
            const feet = [u.at[0], u.at[1], u.at[2]-9], place = stand(feet, yaw);
            if (view.lampLit) pen.use({sceneLight: view.lampLit(u.at)});
            veil(person, see);
            pen.draw(person, place, lod, u.cloak);
            // Its shadow thins with it.
            view.spots.push([...feet, 9, 1-(1-SEEN)*(u.cloak?.veil ?? 0)]);
            const hand = place.multiply(person.root.getObjectByName('grip_r').matrixWorld);
            // A weapon's origin is its grip.
            if (gun) { veil(gun, see); pen.draw(gun, hand, 0, u.cloak); }
            else if (!u.empty && arms[u.weapon]) {
                const [left, up, barrel, at] = [0,1,2,3].map(i => new T.Vector3().setFromMatrixColumn(hand, i).multiply(new T.Vector3(1,1,RISE)).toArray());
                build(boxes, arms[u.weapon], at, barrel, left.map(v => -v), up);
            }
        }
    }

    let cast = [], turn = 0;
    // Stand the line-up near a point: the largest first and the rest beside
    // it, across the screen. Returns what to frame and who found no room.
    async function gather(kind, map, level, near) {
        const mine = ++turn;
        // Aliens on the shared skeleton are of the kind "agent", so the group
        // decides. The Overspawn is as large as a building and stays in the city.
        const ids = new Set(finished.filter(r => ['agent','alien'].includes(r.kind) && (r.group==='aliens')===(kind==='alien') && r.build!=='city creature').flatMap(r => r.looks ?? [r.model])), models = [];
        // The closest view shows ten pixels to a unit. Together, that much
        // detail is too much memory for a large group or a phone.
        const needed = Math.min(10, 160/ids.size) / (window.touchGPU ? 2 : 1);
        // One at a time, so only one is ever unpacked at full size.
        for (const id of ids) {
            const model = await open(id, needed).catch(e => console.warn(`${id} is missing from the line-up.`, e));
            if (mine !== turn) return null; // replaced or dismissed meanwhile
            if (model) models.push(model);
        }
        if (!models.length) throw Error('No unit could be loaded.');
        const floor = openFloor(map, level), taken = new Set(), missing = [];
        const c = Math.cos(YAW), s = Math.sin(YAW), turned = (x, z) => [x*s+z*c, z*s-x*c];
        const troupe = models.map(model => {
            pose(model, [['idle', 0, 1]]);
            const box = bounds(model.root), size = box.getSize(new T.Vector3()), {x, z} = box.getCenter(new T.Vector3());
            return {model, size, offset: turned(x, z)};
        }).sort((a, b) => b.size.x*b.size.z - a.size.x*a.size.z);
        cast = [];
        for (const {model, size, offset} of troupe) {
            // Sample the footprint closely enough to touch every cell under it.
            // Corners alone miss a wall that a small unit straddles.
            const nx = Math.ceil(size.x/10)+1, nz = Math.ceil(size.z/10)+1, under = [];
            for (let i = 0; i <= nx; i++) for (let j = 0; j <= nz; j++) under.push(turned((i/nx-.5)*size.x*.9, (j/nz-.5)*size.z*.9));
            let best = null;
            for (let gy = 1; gy < floor.height*2; gy++) for (let gx = 1; gx < floor.width*2; gx++) {
                const x = gx*12, y = gy*12, dx = x-near[0], dy = y-near[1];
                let score = Math.hypot(dx*s-dy*c, 3*(dx*c+dy*s));
                if (best && score >= best.score || !floor.clear([[gx>>1, gy>>1]])) continue;
                const cells = [...new Set(under.map(([a, b]) => `${Math.floor((x+a)/24)},${Math.floor((y+b)/24)}`))];
                if (cells.some(cell => taken.has(cell)) || !floor.clear(cells.map(cell => cell.split(',').map(Number)))) continue;
                // Its outline on screen: left, right, bottom and top.
                const side = x*s-y*c, depth = (x*c+y*s)/2;
                const frame = [side-size.x/2, side+size.x/2, -depth-size.z/4, -depth+size.z/4+size.y*.866];
                if (cast.some(({frame: [l, r, b, t]}) => frame[0]<r && frame[1]>l && frame[2]<t && frame[3]>b)) score += 200;
                if (!floor.seen([x+c*size.z*.45, y+s*size.z*.45, floor.z+1], TO_CAMERA)) score += 400;
                if (!best || score < best.score) best = {score, x, y, cells, frame};
            }
            if (!best) { missing.push(rows.find(r => (r.looks ?? [r.model]).includes(model.id)).name); continue; }
            if (!cast.length) near = [best.x, best.y];
            best.cells.forEach(cell => taken.add(cell));
            const {x, y, frame} = best;
            cast.push({model, frame, at: [x-offset[0], y-offset[1], floor.z], spot: [x, y, floor.z, Math.min(size.x, size.z)*.75]});
        }
        const [l, r, b, t] = [0,1,2,3].map(i => Math[i%2 ? 'max' : 'min'](...cast.map(u => u.frame[i])));
        return {missing, width: r-l, height: t-b, middle: [-(b+t)*c+(l+r)/2*s, -(b+t)*s-(l+r)/2*c, floor.z]};
    }
    // Draw the line-up. Without a time, everyone holds the first frame.
    function parade(view, time) {
        if (!cast.length) return false;
        light(view);
        cast.forEach(({model, at, spot}, i) => {
            pose(model, [['idle', (time ?? 0)/1000 + (time==null ? 0 : i*1.3), 1]]);
            if (view.lampLit) pen.use({sceneLight: view.lampLit([at[0], at[1], at[2]+9])});
            veil(model, 1); // The firefight may have left it thin.
            pen.draw(model, stand(at, YAW), lod);
            view.spots.push(spot);
        });
        return true;
    }
    return {muzzles, equip, has: icon => Boolean(stock.get(icon)), fight, gather, parade, dismiss: () => { cast = []; turn++; release(); }};
}
