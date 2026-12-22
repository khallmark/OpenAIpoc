// node capture.mjs jobs.json output-directory
// Renders the exported GLBs in headless Chrome. Output is private: the
// comparison sheets built from it contain original art. Keep it out of Git.
import { spawn } from "node:child_process";
import { createServer } from "node:http";
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, extname, join, normalize } from "node:path";
import { fileURLToPath } from "node:url";

const [, , jobs, output] = process.argv;
if (!output) throw Error("Usage: node capture.mjs jobs.json output-directory");
const site = dirname(dirname(fileURLToPath(import.meta.url)));
const chrome = [process.env.CHROME, "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/usr/bin/google-chrome", "/usr/bin/chromium"].find((p) => p && existsSync(p));
if (!chrome) throw Error("Set CHROME to a Chrome or Chromium binary");
for (const job of JSON.parse(readFileSync(jobs)))
  for (const id of [job.model, ...Object.values(job.wear ?? {}), ...(job.attach ?? []).map((a) => a[1])])
    if (!existsSync(join(site, "models", "glb", `${id}.glb`))) throw Error(`No model ${id}`);
mkdirSync(output, { recursive: true });
const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".glb": "model/gltf-binary", ".png": "image/png" };
const profile = mkdtempSync(join(tmpdir(), "models-"));
let child, images = 0, failed = false;
const finish = (code) => { clearTimeout(timer); child.once("exit", () => { rmSync(profile, { recursive: true, force: true, maxRetries: 5 }); console.log(`${images} images in ${output}`); process.exit(code); }); child.kill(); };
// Software rendering on a machine without a GPU takes seconds per view.
const timer = setTimeout(() => { console.error("Timed out"); finish(1); }, 900000);
const server = createServer((req, res) => {
  const url = new URL(req.url, "http://x"), path = normalize(decodeURIComponent(url.pathname));
  if (req.method === "POST") {
    const parts = [];
    req.on("data", (d) => parts.push(d)).on("end", () => {
      const body = Buffer.concat(parts);
      if (path.startsWith("/image/") && /^[\w.-]+$/.test(path.slice(7))) { writeFileSync(join(output, path.slice(7)), body); images++; }
      if (path === "/log") { failed = true; console.error(body.toString()); }
      res.end();
      if (path === "/done") finish(failed ? 1 : 0);
    });
    return;
  }
  if (path === "/jobs") return res.end(readFileSync(jobs));
  const file = join(site, path);
  if (!file.startsWith(site) || !existsSync(file)) { res.statusCode = 404; return res.end(); }
  res.setHeader("content-type", types[extname(file)] ?? "application/octet-stream");
  res.end(readFileSync(file));
}).listen(0, "127.0.0.1", () => {
  child = spawn(chrome, ["--headless=new", `--user-data-dir=${profile}`, ...(process.platform === "darwin" ? ["--use-angle=metal"] : ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-sandbox"]), "--ignore-gpu-blocklist", "--no-first-run", "--hide-scrollbars",
    `http://127.0.0.1:${server.address().port}/models/capture.html`], { stdio: "ignore" });
});
