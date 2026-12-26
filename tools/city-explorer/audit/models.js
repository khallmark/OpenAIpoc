// Which library model stands for which sprites. The plan (Node) and the audit
// page (browser) both read it, so a sheet can only show what the maps show.
import {bindings, fittedModel, fixtures, objects, wholes} from '../ground/props.js';

/** Every placement of a library model on a map of scene(): the model, its size
 *  in tiles, and per tile the offset in it, its tag, sprite and layer, and its
 *  slot on the map. A wall lamp comes with the wall that carries it. */
export function placements(id, {size: [w, h], instances}, tags=new Map(bindings(id.slice(0, 2), 'enhanced'))) {
    const whole = wholes({size: [w, h], instances}, tags), found = new Map(), list = [];
    for (let slot = 0; slot < instances.length/4; slot++) {
        const [x, y, z, code] = instances.subarray(4*slot, 4*slot+4), kind = code & 3, sprite = code >> 3, tag = tags.get(sprite);
        if (!tag) continue;
        const piece = whole.get(slot), fixture = kind === 1 || kind === 2 ? fixtures.get(tag) : undefined;
        const model = piece ? piece.object.model : fixture ? fixture.model : kind === 3 && !fixtures.has(tag) ? fittedModel(tag) : undefined;
        if (!model) continue;
        const origin = piece ? piece.object.tiles[piece.tile].origin : [0, 0, 0], at = [x, y, z].map((v, k) => v-origin[k]);
        const key = piece ? `${objects.indexOf(piece.object)}/${at}` : `slot ${slot}`;
        if (!found.has(key)) {
            found.set(key, {model, span: piece?.object.span ?? [1, 1, 1], at, tiles: []});
            list.push(found.get(key));
        }
        found.get(key).tiles.push({origin, tag, sprite, kind, slot});
    }
    // The sprites overlap in this order.
    for (const {tiles} of list) tiles.sort((a, b) => a.origin[2]-b.origin[2] || a.origin[1]-b.origin[1] || a.origin[0]-b.origin[0]);
    return list;
}

/** One entry per model and the sprites it stands for, in the order of the
 *  tilesets: a set and map to see it on, and how often all maps hold it. `cells` are
 *  [x, y, z, record], for show() in ground.js. */
export function collect(seen, pack, maps) {
    const fresh = [], id = pack.set.id, tags = new Map(bindings(id.slice(0, 2), 'enhanced'));
    const records = new Map(Object.entries(pack.parts).map(([record, [sprite]]) => [`${sprite}/${record >> 8}`, Number(record)]).reverse());
    for (const [key, map] of maps) for (const {model, span, at, tiles} of placements(id, map, tags)) {
        const name = `${model} ${span.join('x')} ${tiles.map(t => t.origin.join()+t.tag).join(' ')}`, known = seen.get(name);
        if (known) { known.count++; if (!known.sets.includes(id)) known.sets.push(id); continue; }
        const entry = {model, tags: [...new Set(tiles.map(t => t.tag))], span, count: 1, sets: [id], place: {map: key, at: at.slice(0, 2), floor: at[2]+1},
            cells: tiles.map(t => [...t.origin, records.get(`${t.sprite}/${t.kind}`)])};
        seen.set(name, entry);
        fresh.push(entry);
    }
    return fresh;
}
