// Renders each concept illustration (src/<key>.svg) to <key>.zh-Hant.png and <key>.en.png,
// 1600 × 840, in headless Chrome with the site's fonts. Run it after drawing or editing an
// illustration and commit the PNGs: the daily draft attaches them as they are.
//
//   node scripts/research/illustrations/render.mjs [key ...]
//
// CHROME names the browser when it is not at the usual macOS location.
import { spawn } from "node:child_process";
import { createServer } from "node:http";
import { mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, extname, join, normalize, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, "../../..");
const keys = process.argv.slice(2).length ? process.argv.slice(2)
  : readdirSync(join(here, "src")).filter(name => name.endsWith(".svg")).map(name => name.slice(0, -4)).sort();
const LOCALES = ["zh-Hant", "en"];
const TYPES = { ".svg": "image/svg+xml", ".css": "text/css", ".ttf": "font/ttf" };

const server = createServer((request, response) => {
  const path = normalize(join(root, decodeURIComponent(new URL(request.url, "http://x").pathname)));
  if (!path.startsWith(root + "/") || !TYPES[extname(path)]) return response.writeHead(404).end();
  try {
    response.writeHead(200, { "Content-Type": TYPES[extname(path)] }).end(readFileSync(path));
  } catch {
    response.writeHead(404).end();
  }
});
await new Promise(done => server.listen(0, "127.0.0.1", done));
const origin = `http://127.0.0.1:${server.address().port}`;

const profile = mkdtempSync(join(tmpdir(), "hl-illustrations-"));
const chrome = spawn(process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  ["--headless=new", "--remote-debugging-port=0", "--user-data-dir=" + profile, "--hide-scrollbars", "about:blank"],
  { stdio: ["ignore", "ignore", "pipe"] });
const endpoint = await new Promise((done, fail) => {
  let log = "";
  chrome.stderr.on("data", chunk => {
    log += chunk;
    const match = log.match(/DevTools listening on (ws:\/\/\S+)/);
    if (match) done(match[1]);
  });
  chrome.on("exit", () => fail(new Error("Chrome exited before it was ready")));
});
const browser = new WebSocket(endpoint);
await new Promise(done => browser.addEventListener("open", done));
let next = 0;
const waiting = new Map();
browser.addEventListener("message", event => {
  const message = JSON.parse(event.data);
  if (waiting.has(message.id)) {
    waiting.get(message.id)(message);
    waiting.delete(message.id);
  }
});
const send = (method, params = {}, sessionId) => new Promise((done, fail) => {
  const id = ++next;
  waiting.set(id, message => message.error ? fail(new Error(method + ": " + message.error.message)) : done(message.result));
  browser.send(JSON.stringify({ id, method, params, sessionId }));
});
const { targetId } = await send("Target.createTarget", { url: "about:blank" });
const { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true });
const page = (method, params) => send(method, params, sessionId);
await page("Emulation.setDeviceMetricsOverride", { width: 1200, height: 630, deviceScaleFactor: 4 / 3, mobile: false });

let failed = false;
try {
  for (const key of keys) {
    await page("Page.navigate", { url: `${origin}/scripts/research/illustrations/src/${key}.svg` });
    await page("Runtime.evaluate", { expression: "new Promise(r => document.readyState === 'complete' ? r() : addEventListener('load', r))", awaitPromise: true });
    for (const locale of LOCALES) {
      const { result } = await page("Runtime.evaluate", {
        expression: `(async () => {
          const svg = document.documentElement;
          if (svg.localName !== "svg") return "not an SVG document";
          const box = svg.viewBox.baseVal;
          if (box.width !== 1200 || box.height !== 630) return "viewBox must be 0 0 1200 630";
          svg.dataset.locale = ${JSON.stringify(locale)};
          await document.fonts.ready;
          const missing = [...document.fonts].filter(face => face.status === "error").map(face => face.family);
          return missing.length ? "fonts failed to load: " + missing.join(", ") : "";
        })()`, awaitPromise: true, returnByValue: true });
      if (result.value) throw new Error(`${key}: ${result.value}`);
      const shot = await page("Page.captureScreenshot", { format: "png" });
      writeFileSync(join(here, `${key}.${locale}.png`), Buffer.from(shot.data, "base64"));
    }
    console.log(`${key}: ${LOCALES.map(locale => `${key}.${locale}.png`).join(", ")}`);
  }
} catch (error) {
  failed = true;
  console.error(error.message);
} finally {
  browser.close();
  const exited = new Promise(done => chrome.once("exit", done));
  chrome.kill();
  await exited;
  server.close();
  rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
}
process.exit(failed ? 1 : 0);
