// Check that every planned view was captured, then split the sheets into
// reading lists small enough for one reviewer to look at properly.
//   node audit/assign.mjs [sheets per list]
import {existsSync, mkdirSync, readFileSync, writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {root} from './browser.mjs';

const out = join(root, 'build/audit'), size = Number(process.argv[2] ?? 32);
const json = name => JSON.parse(readFileSync(join(out, name)));
const sheets = json('sheets.json'), absent = sheets.filter(s => !existsSync(join(out, s)));
const views = Map.groupBy(json('maps.json'), c => `${c.id}/${c.key}/${c.label}/${c.level}`);
const partial = [...views].filter(([, v]) => new Set(v.map(c => c.turn)).size !== 9).map(([k]) => k);
const catalog = JSON.parse(readFileSync(join(root, 'build/ground-explorer/catalog.json')));
const seen = new Set(sheets.filter(s => s.startsWith('maps/')).map(s => s.split('/')[1]));
const unseen = catalog.sets.filter(s => !seen.has(s.id)).map(s => s.id);
const maps = new Set([...views.keys()].map(k => k.split('/').slice(0, 2).join('/')));
console.log(`${sheets.length} sheets, ${maps.size} maps, ${views.size} floors or blocks seen from 9 directions`);
if (absent.length || partial.length || unseen.length) {
    console.error('Incomplete capture:', {absent, partial, unseen});
    process.exit(1);
}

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
