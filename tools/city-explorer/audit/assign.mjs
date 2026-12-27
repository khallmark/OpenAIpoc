// Check that every planned view was captured, then split the sheets into
// reading lists small enough for one reviewer to look at properly.
//   node audit/assign.mjs [sheets per list]
//   node audit/assign.mjs check
import {existsSync, mkdirSync, readFileSync, writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {lookIn, out} from './browser.mjs';
import {plan} from './plan.mjs';

const only = process.argv[2] === 'check', size = only ? 32 : Number(process.argv[2] ?? 32);
const json = name => JSON.parse(readFileSync(join(out, name)));
const jobs = plan(lookIn(out)), sheets = jobs.flatMap(j => j.sheets), stored = new Set(json('sheets.json'));
const views = jobs.flatMap(j => j.views ?? []), turns = Map.groupBy(json('maps.json'), c => `${c.id}/${c.key}/${c.label}/${c.level}`);
const scored = new Set(json('tiles.json').map(c => `${c.id}/${c.record}`));
const missing = {
    sheets: sheets.filter(s => !stored.has(s) || !existsSync(join(out, s))),
    views: views.filter(v => new Set(turns.get(v)?.map(c => c.turn)).size !== 9),
    tiles: jobs.flatMap(j => (j.tiles ?? []).map(t => `${j.set}/${t.record}`)).filter(t => !scored.has(t)),
};
const maps = new Set(views.map(v => v.split('/').slice(0, 2).join('/')));
console.log(`Planned: ${sheets.length} sheets, ${maps.size} maps, ${views.length} floors or blocks from 9 directions, ${scored.size} tile models`);
if (Object.values(missing).some(list => list.length)) {
    for (const [kind, list] of Object.entries(missing)) if (list.length) console.error(`Missing ${kind}: ${list.length}, such as ${list.slice(0, 5).join(', ')}`);
    process.exit(1);
}
if (only) process.exit(0);

// Reviewers read every tile, relit and city sheet and the corner-view map
// sheets. A side-view sheet joins the list when a program saw a fault in it.
const odd = new Set(json('maps.json').filter(c => typeof c.turn === 'number' && c.turn%90 === 0 && (c.specks > .3 || c.flicker > 1.5))
    .map(c => `maps/${c.id}/${c.key}${c.label === 'whole' ? '' : '-'+c.label}-b`));
const wanted = sheets.filter(s => !s.includes('-mesh') && (!s.startsWith('maps/') || /-a\d*\.jpg$/.test(s) || odd.has(s.replace(/\d*\.jpg$/, ''))));
// Tiles, relit rooms and cities show most faults, so they are read first.
const wave = s => s.startsWith('maps/') ? 'maps' : s.startsWith('cities/') ? 'city' : 'tiles', lists = [];
for (const kind of ['tiles', 'city', 'maps']) {
    const some = wanted.filter(s => wave(s) === kind);
    const by = s => s.split('/')[1];
    some.sort((a, b) => by(a) < by(b) ? -1 : by(a) > by(b) ? 1 : a < b ? -1 : 1);
    const share = Math.ceil(some.length/Math.ceil(some.length/size));
    for (let i = 0; i < some.length; i += share) lists.push({kind, sheets: some.slice(i, i+share)});
}
const counts = {};
lists.forEach(({kind, sheets}) => {
    counts[kind] = (counts[kind] ?? 0)+1;
    const name = `${kind}-${String(counts[kind]).padStart(2, '0')}`;
    mkdirSync(join(out, 'review', name), {recursive: true});
    writeFileSync(join(out, 'review', name, 'todo.txt'), sheets.join('\n')+'\n');
    console.log(name, sheets.length, [...new Set(sheets.map(s => s.split('/').slice(0, 2).join('/')))].join(' '));
});
console.log(`${wanted.length} sheets to read; ${sheets.filter(s => /-b\d*\.jpg$/.test(s)).length-wanted.filter(s => /-b\d*\.jpg$/.test(s)).length} side-view sheets checked by program only`);
