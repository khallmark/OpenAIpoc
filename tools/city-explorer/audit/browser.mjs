// A small DevTools client: one static server and headless Chromium pages.
// Uses only Node, so the audit adds no dependency to the viewer.
import {spawn} from 'node:child_process';
import {createServer} from 'node:http';
import {existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync} from 'node:fs';
import {homedir, tmpdir} from 'node:os';
import {dirname, extname, join, normalize, resolve, sep} from 'node:path';
import {fileURLToPath} from 'node:url';

export const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
// Set AUDIT_OUT to try something without touching results in use.
export const out = resolve(process.env.AUDIT_OUT ?? join(root, 'build/audit'));
const types = {'.html':'text/html', '.js':'text/javascript', '.mjs':'text/javascript', '.css':'text/css', '.json':'application/json'};

// Lets every task finish and clean up before reporting the first failure.
export async function settle(tasks) {
    const failed = (await Promise.allSettled(tasks)).find(r => r.status === 'rejected');
    if (failed) throw failed.reason;
}

/** How the ground is drawn: enhanced with the library models, plain without. */
export function lookOf(name='enhanced') {
    if (!['enhanced', 'plain'].includes(name)) throw Error(`Unknown look: ${name}. Use enhanced or plain.`);
    return name;
}
/** The look of the captures in a folder. Those from before there was a choice have
 *  no note of it, and are plain. */
export const lookIn = folder => existsSync(join(folder, 'look.json')) ? JSON.parse(readFileSync(join(folder, 'look.json'))) : 'plain';

export function chromium() {
    if (process.env.CHROMIUM) return process.env.CHROMIUM;
    const cache = join(homedir(), 'Library/Caches/ms-playwright');
    const shells = existsSync(cache) ? readdirSync(cache).filter(d => d.startsWith('chromium_headless_shell-')).sort().reverse() : [];
    for (const d of shells) for (const sub of readdirSync(join(cache, d))) {
        const file = join(cache, d, sub, 'chrome-headless-shell');
        if (existsSync(file)) return file;
    }
    throw Error('Set CHROMIUM to a Chromium or chrome-headless-shell executable.');
}

function inside(base, path) {
    const file = normalize(join(base, path));
    if (file !== base && !file.startsWith(base+sep)) throw Error('Path outside the served folder');
    return file;
}

// Serves the source tree to this machine only and stores posted captures.
export async function serve(out) {
    const server = createServer(async (request, response) => {
        try {
            const path = decodeURIComponent(new URL(request.url, 'http://x').pathname);
            if (request.method === 'POST' && path.startsWith('/save/')) {
                const file = inside(out, path.slice(6)), chunks = [];
                for await (const chunk of request) chunks.push(chunk);
                mkdirSync(dirname(file), {recursive: true});
                writeFileSync(file, Buffer.concat(chunks));
                return response.end();
            }
            if (path === '/audit/') {
                response.setHeader('content-type', 'text/html');
                return response.end('<!doctype html><style>body{margin:0}canvas{display:block}</style><canvas></canvas><script src="../study.js"></script><script type="module" src="ground.js"></script>');
            }
            const file = inside(root, path.endsWith('/') ? path+'index.html' : path);
            let body = readFileSync(file);
            if (path === '/_site/') {
                const hook = "if(url.searchParams.has('bench'))", page = body.toString();
                if (!page.includes(hook)) throw Error('The city page has no bench hook.');
                body = page.replace(hook, () => readFileSync(join(root, 'audit/city.js'), 'utf8')+hook);
            }
            response.setHeader('content-type', types[extname(file)] ?? 'application/octet-stream');
            response.end(body);
        } catch (e) {
            response.statusCode = e.code === 'ENOENT' ? 404 : 500;
            response.end(e.message);
        }
    });
    await new Promise(done => server.listen(0, '127.0.0.1', done));
    return {url: `http://127.0.0.1:${server.address().port}`, close: () => server.close()};
}

export async function launch({width=1300, height=900, ratio=2}={}) {
    const program = chromium(), profile = mkdtempSync(join(tmpdir(), 'viewer-audit-'));
    const child = spawn(program, ['--headless', '--remote-debugging-port=0', `--user-data-dir=${profile}`,
        ...(process.platform === 'darwin' ? ['--use-angle=metal'] : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader']),
        '--enable-gpu', '--ignore-gpu-blocklist', '--no-first-run', '--mute-audio', 'about:blank'], {stdio: ['ignore', 'ignore', 'pipe']});
    // Safe to call at any time, also after Chromium has stopped by itself.
    let socket;
    const close = async () => {
        socket?.close();
        try {
            if (child.pid && child.exitCode === null && child.signalCode === null) {
                const gone = new Promise(done => child.once('exit', done));
                child.kill();
                await gone;
            }
        } finally {
            rmSync(profile, {recursive: true, force: true, maxRetries: 5});
        }
    };
    try {
        const endpoint = await new Promise((done, fail) => {
            child.on('error', fail);
            let log = '';
            child.stderr.on('data', data => {
                log += data;
                const match = log.match(/ws:\/\/\S+/);
                if (match) done(match[0]);
            });
            child.on('exit', () => fail(Error(`Chromium stopped.\n${log}`)));
        });
        const list = await (await fetch(endpoint.replace('ws:', 'http:').replace(/\/devtools.*/, '/json/list'))).json();
        socket = new WebSocket(list.find(t => t.type === 'page').webSocketDebuggerUrl);
        await new Promise((done, fail) => { socket.onopen = done; socket.onerror = fail; });
        const waiting = new Map(), errors = [];
        let next = 0, loaded = () => {};
        socket.onmessage = ({data}) => {
            const {id, result, error, method, params} = JSON.parse(data);
            if (id) {
                const {done, fail} = waiting.get(id);
                waiting.delete(id);
                error ? fail(Error(error.message)) : done(result);
            } else if (method === 'Page.loadEventFired') loaded();
            else if (method === 'Runtime.exceptionThrown') errors.push(params.exceptionDetails.exception?.description ?? params.exceptionDetails.text);
            else if (method === 'Runtime.consoleAPICalled' && params.type === 'error') errors.push(params.args.map(a => a.value ?? a.description).join(' '));
        };
        let stop;
        const stopped = new Promise((_, fail) => { stop = () => fail(Error('Chromium stopped.')); });
        stopped.catch(() => {});
        socket.onclose = stop;
        child.on('exit', stop);
        const send = (method, params={}) => Promise.race([stopped, new Promise((done, fail) => {
            waiting.set(++next, {done, fail});
            socket.send(JSON.stringify({id: next, method, params}));
        })]);
        await send('Page.enable');
        await send('Runtime.enable');
        await send('Emulation.setDeviceMetricsOverride', {width, height, deviceScaleFactor: ratio, mobile: false});
        await send('Emulation.setEmulatedMedia', {features: [{name: 'prefers-reduced-motion', value: 'reduce'}]});
        const run = async expression => {
            const {result, exceptionDetails} = await send('Runtime.evaluate', {expression, awaitPromise: true, returnByValue: true});
            if (exceptionDetails) throw Error(exceptionDetails.exception?.description ?? exceptionDetails.text);
            return result.value;
        };
        const go = async url => {
            const ready = new Promise(done => { loaded = done; });
            const {errorText} = await send('Page.navigate', {url});
            if (errorText) throw Error(`${url}: ${errorText}`);
            await Promise.race([stopped, ready]);
            const {status, text} = await run("({status: performance.getEntriesByType('navigation')[0].responseStatus, text: document.body.innerText.slice(0, 300)})");
            if (status >= 400) throw Error(`${url}: ${text}`);
        };
        return {
            errors, send, go, run, close, pid: child.pid,
            // The city page is ready once its study hook exists.
            async city(url, number) {
                await go(`${url}/_site/?bench&map=${number}&view=1600,1600,40,0.78,0.52,1`);
                for (let i = 0; i < 200; i++) {
                    if (await run('Boolean(window.renderStudy)')) return;
                    await new Promise(done => setTimeout(done, 100));
                }
                throw Error(`City ${number} did not start. ${errors.splice(0).join(' ')}`);
            },
        };
    } catch (e) {
        await close();
        throw e;
    }
}
