// Render the merged city faults in build/audit/city-faults.json beside their
// sprites. Each entry needs n, name, city, at and span.
import {readFileSync} from 'node:fs';
import {join} from 'node:path';
import {launch, out, serve, settle} from './browser.mjs';

const faults = JSON.parse(readFileSync(join(out, 'city-faults.json')));
const server = await serve(out), saved = [];
await settle([...Map.groupBy(faults, f => f.city)].map(async ([number, some]) => {
    const page = await launch({width: 940, height: 666, ratio: 1});
    try {
        await page.city(server.url, number);
        for (let i = 0; i < some.length; i += 4)
            saved.push(await page.run(`auditRows(${JSON.stringify(some.slice(i, i+4))},"evidence/city-${number}-${i/4+1}.jpg")`));
        if (page.errors.length) console.error(page.errors.join('\n'));
    } finally {
        await page.close();
    }
})).finally(() => server.close());
console.log(saved.sort().join('\n'));
