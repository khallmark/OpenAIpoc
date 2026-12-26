// Render every severity 3 tile fault beside its sprites for a second opinion.
//   node audit/evidence.mjs            -> build/audit/evidence/NN.jpg + faults.json
import {existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {launch, lookIn, out, serve, settle} from './browser.mjs';
import {tags} from './tags.mjs';

// In the look of the capture that the findings are about.
const address = `/audit/?look=${lookIn(out)}`;
const review = join(out, 'review');
const models = Map.groupBy(JSON.parse(readFileSync(join(out, 'tiles.json'))), c => c.tag);
const covered = new Set(), faults = [];
for (const reviewer of readdirSync(review).sort()) {
    const file = join(review, reviewer, 'findings.jsonl');
    if (!existsSync(file)) continue;
    for (const line of readFileSync(file, 'utf8').split('\n').filter(Boolean)) {
        const {tag, set, severity, type, note} = JSON.parse(line);
        const fresh = tags(tag).filter(t => models.has(t) && !covered.has(t));
        if (severity < 3 || !fresh.length) continue;
        fresh.forEach(t => covered.add(t));
        // Show the most used member of the family, in the set it was seen in.
        const count = t => models.get(t).reduce((n, c) => n+c.count, 0);
        const lead = fresh.toSorted((a, b) => count(b)-count(a))[0], sets = models.get(lead).flatMap(c => c.sets);
        faults.push({n: faults.length+1, tag: lead, tags: fresh, id: sets.includes(set) ? set : sets[0], type, note, reviewer,
            count: fresh.reduce((n, t) => n+count(t), 0)});
    }
}
mkdirSync(join(out, 'evidence'), {recursive: true});
const server = await serve(out), pages = [], queue = [];
for (let i = 0; i < faults.length; i += 4) queue.push(faults.slice(i, i+4));
await settle(Array.from({length: 5}, async () => {
    const page = await launch();
    try {
        await page.go(server.url+address);
        for (let rows; (rows = queue.shift());) {
            const sheet = `evidence/${String(Math.ceil(rows[0].n/4)).padStart(2, '0')}.jpg`;
            for (const f of rows) f.sheet = sheet;
            pages.push(await page.run(`audit.evidence(${JSON.stringify(rows.map(f => ({label: `#${f.n}`, id: f.id, tag: f.tag})))},${JSON.stringify(sheet)})`));
        }
        if (page.errors.length) console.error(page.errors.join('\n'));
    } finally {
        await page.close();
    }
})).finally(() => server.close());
writeFileSync(join(out, 'evidence/faults.json'), JSON.stringify(faults, null, 1));
console.log(`${faults.length} severe faults on ${pages.length} sheets, ${faults.reduce((n, f) => n+f.count, 0)} placements`);
