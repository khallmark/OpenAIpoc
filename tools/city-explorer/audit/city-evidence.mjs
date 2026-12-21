// Render the merged city faults in build/audit/city-faults.json beside their
// sprites. Each entry needs n, name, city, at and span.
import {readFileSync} from 'node:fs';
import {join} from 'node:path';
import {launch, root, serve} from './browser.mjs';

const out = join(root, 'build/audit'), faults = JSON.parse(readFileSync(join(out, 'city-faults.json')));
const server = await serve(out), saved = [];
await Promise.all([...Map.groupBy(faults, f => f.city)].map(async ([number, some]) => {
    const page = await launch({width: 940, height: 666, ratio: 1});
    await page.go(`${server.url}/_site/?bench&map=${number}&view=1600,1600,40,0.78,0.52,1`);
    for (let i = 0; i < 200 && !await page.run('Boolean(window.renderStudy)'); i++) await new Promise(r => setTimeout(r, 100));
    for (let i = 0; i < some.length; i += 4)
        saved.push(await page.run(`auditRows(${JSON.stringify(some.slice(i, i+4))},"evidence/city-${number}-${i/4+1}.jpg")`));
    if (page.errors.length) console.error(page.errors.join('\n'));
    await page.close();
}));
server.close();
console.log(saved.sort().join('\n'));
