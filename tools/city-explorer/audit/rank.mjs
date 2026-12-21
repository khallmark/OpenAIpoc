// Merge reviewers' findings into one list per tile model, ranked by
// severity x placements. Writes build/audit/ranked.json.
//   node audit/rank.mjs [rows to print]
import {existsSync, readdirSync, readFileSync, writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {root} from './browser.mjs';

const out = join(root, 'build/audit'), review = join(out, 'review');
const models = Map.groupBy(JSON.parse(readFileSync(join(out, 'tiles.json'))), c => c.tag);

// Accepts "02F12", "02F12-02F19", "02F12-19" and lists of those.
function tags(text) {
    const found = [];
    for (const [, set, layer, first, , , last] of (text ?? '').matchAll(/(\d\d)([GLRF])(\d+)(?:\s*[-\u2013]\s*(?:(\d\d)([GLRF]))?(\d+))?/g))
        for (let n = Number(first); n <= Number(last ?? first) && n-first < 200; n++) found.push(`${set}${layer}${n}`);
    return found;
}

const merged = new Map(), broken = [], unknown = new Set();
let read = 0;
for (const reviewer of readdirSync(review)) {
    const file = join(review, reviewer, 'findings.jsonl');
    if (!existsSync(file)) continue;
    readFileSync(file, 'utf8').split('\n').forEach((line, i) => {
        if (!line.trim()) return;
        let finding;
        try { finding = JSON.parse(line); } catch { broken.push(`${reviewer}:${i+1}`); return; }
        read++;
        const named = tags(finding.tag), known = named.filter(t => models.has(t));
        for (const t of named) if (!models.has(t)) unknown.add(t);
        // Faults without a tile, such as city buildings, stand alone.
        const keys = known.length ? known : [`${finding.set}/${finding.map ?? '-'}/${finding.note?.slice(0, 60)}`];
        for (const key of keys) {
            const entry = merged.get(key) ?? {tag: known.length ? key : null, set: finding.set, severity: 0, types: [], notes: [], views: [], reviewers: []};
            entry.severity = Math.max(entry.severity, finding.severity);
            for (const [list, value] of [['types', finding.type], ['notes', finding.note], ['views', finding.view], ['reviewers', reviewer]])
                if (value && !entry[list].includes(value)) entry[list].push(value);
            merged.set(key, entry);
        }
    });
}
const ranked = [...merged.values()].map(e => {
    const placed = e.tag ? models.get(e.tag) : [];
    const count = placed.reduce((n, c) => n+c.count, 0) || 1;
    return {...e, count, sets: [...new Set(placed.flatMap(c => c.sets))], score: e.severity*count};
}).sort((a, b) => b.severity-a.severity || b.score-a.score);
writeFileSync(join(out, 'ranked.json'), JSON.stringify(ranked, null, 1));

const tally = Object.groupBy(ranked, e => e.severity);
console.log(`${read} findings → ${ranked.length} faults:`, Object.entries(tally).map(([s, v]) => `severity ${s}: ${v.length}`).join(', '));
if (broken.length) console.log('Unreadable lines:', broken.join(' '));
if (unknown.size) console.log(`${unknown.size} named tiles are not used on any map:`, [...unknown].slice(0, 12).join(' '));
const kinds = new Map();
for (const e of ranked.filter(e => e.severity > 1)) for (const t of e.types) {
    const k = kinds.get(t) ?? {models: 0, placements: 0};
    k.models++;
    k.placements += e.count;
    kinds.set(t, k);
}
console.table(Object.fromEntries([...kinds].sort((a, b) => b[1].placements-a[1].placements)));
for (const e of ranked.slice(0, Number(process.argv[2] ?? 25))) console.log(e.severity, String(e.count).padStart(5), e.tag ?? e.set, e.types.join('+'), '|', e.notes[0]?.slice(0, 110));
