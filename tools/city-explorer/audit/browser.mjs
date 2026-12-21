// A small DevTools client: one static server and headless Chromium pages.
// Uses only Node, so the audit adds no dependency to the viewer.
import {spawn} from 'node:child_process';
import {createServer} from 'node:http';
import {existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync} from 'node:fs';
import {homedir, tmpdir} from 'node:os';
import {dirname, extname, join, normalize, resolve, sep} from 'node:path';
import {fileURLToPath} from 'node:url';

export const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const types = {'.html':'text/html', '.js':'text/javascript', '.mjs':'text/javascript', '.css':'text/css', '.json':'application/json'};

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
    const profile = mkdtempSync(join(tmpdir(), 'viewer-audit-'));
    const child = spawn(chromium(), ['--headless', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--use-angle=metal',
        '--enable-gpu', '--ignore-gpu-blocklist', '--no-first-run', '--mute-audio', 'about:blank'], {stdio: ['ignore', 'ignore', 'pipe']});
    const endpoint = await new Promise((done, fail) => {
        let log = '';
        child.stderr.on('data', data => {
            log += data;
            const match = log.match(/ws:\/\/\S+/);
            if (match) done(match[0]);
        });
        child.on('exit', () => fail(Error(`Chromium stopped.\n${log}`)));
    });
    const list = await (await fetch(endpoint.replace('ws:', 'http:').replace(/\/devtools.*/, '/json/list'))).json();
    const socket = new WebSocket(list.find(t => t.type === 'page').webSocketDebuggerUrl);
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
    child.on('exit', () => { for (const {fail} of waiting.values()) fail(Error('Chromium stopped.')); });
    const send = (method, params={}) => new Promise((done, fail) => {
        waiting.set(++next, {done, fail});
        socket.send(JSON.stringify({id: next, method, params}));
    });
    await send('Page.enable');
    await send('Runtime.enable');
    await send('Emulation.setDeviceMetricsOverride', {width, height, deviceScaleFactor: ratio, mobile: false});
    await send('Emulation.setEmulatedMedia', {features: [{name: 'prefers-reduced-motion', value: 'reduce'}]});
    return {
        errors, send,
        async go(url) {
            const ready = new Promise(done => { loaded = done; });
            await send('Page.navigate', {url});
            await ready;
        },
        async run(expression) {
            const {result, exceptionDetails} = await send('Runtime.evaluate', {expression, awaitPromise: true, returnByValue: true});
            if (exceptionDetails) throw Error(exceptionDetails.exception?.description ?? exceptionDetails.text);
            return result.value;
        },
        async close() {
            socket.close();
            const gone = new Promise(done => child.once('exit', done));
            child.kill();
            await gone;
            rmSync(profile, {recursive: true, force: true, maxRetries: 5});
        },
    };
}
