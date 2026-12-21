// Check that every planned view was captured, then split the sheets into
// reading lists small enough for one reviewer to look at properly.
//   node audit/assign.mjs [sheets per list]
import {existsSync, mkdirSync, readFileSync, writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {root} from './browser.mjs';

const out = join(root, 'build/audit'), size = Number(process.argv[2] ?? 50);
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
const order = ['tiles', 'lit', 'maps'], lists = [];
for (const [set, some] of Map.groupBy(wanted, s => s.startsWith('cities') ? `city-${s.split('/')[1]}` : s.split('/')[1])) {
    some.sort((a, b) => order.indexOf(a.split('/')[0])-order.indexOf(b.split('/')[0]) || (a < b ? -1 : 1));
    for (let i = 0; i < some.length; i += size) {
        const part = some.slice(i, i+size), last = lists.at(-1);
        // Small tilesets share a list; cities stay apart from ground.
        if (last && last.sheets.length+part.length <= size && last.city === set.startsWith('city')) last.sheets.push(...part);
        else lists.push({city: set.startsWith('city'), sheets: part});
    }
}
lists.forEach(({sheets}, i) => {
    const name = `list-${String(i+1).padStart(2, '0')}`;
    mkdirSync(join(out, 'review', name), {recursive: true});
    writeFileSync(join(out, 'review', name, 'todo.txt'), sheets.join('\n')+'\n');
    console.log(name, sheets.length, [...new Set(sheets.map(s => s.split('/').slice(0, 2).join('/')))].join(' '));
});
console.log(`${wanted.length} sheets to read; ${sheets.filter(s => /-b\d*\.jpg$/.test(s)).length-wanted.filter(s => /-b\d*\.jpg$/.test(s)).length} side-view sheets checked by program only`);
