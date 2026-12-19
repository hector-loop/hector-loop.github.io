// Writes the share pages of the chapters with shareRecords: true (such as Volunteering), one for
// each record with an id in each language, at dist/<chapter>/<id>/<language>/index.html. Link
// previews read the page's Open Graph tags (the record's title, summary and first photo or video
// poster); a script then opens the record on the site. Pages of records that are gone are removed.
// "Exploring with AI" writes its own share pages (scripts/research/publish.py).
//
//   node scripts/share-pages.mjs           write the pages
//   node scripts/share-pages.mjs --check   only report pages that are missing or out of date
import { existsSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import vm from "node:vm";

const SITE = "https://hector-loop.github.io/";
const PREVIEW_LENGTH = 160;
const OG_LOCALES = { en: "en_US", "zh-Hant": "zh_TW" };
const dist = resolve(dirname(fileURLToPath(import.meta.url)), "../dist");
const check = process.argv.includes("--check");

const window = {};
vm.createContext(window);
window.window = window;
for (const file of ["content.js", "chapters-en.js", "zh-Hant.js"]) {
  vm.runInContext(readFileSync(join(dist, file), "utf8"), window, { filename: file });
}

// As Python's html.escape, so these pages read like the AI share pages.
const escape = value => String(value).replace(/[&<>"']/g, character =>
  ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#x27;" })[character]);

function sharePage(slug, record, locale, brand) {
  const path = `${slug}/${record.id}/${locale}/`;
  const home = "../".repeat(3);
  const target = `${home}?lang=${locale}#chapter/${slug}/${record.id}`;
  const summary = Array.from(String(record.summary || "").trim());
  const description = summary.length <= PREVIEW_LENGTH ? summary.join("")
    : summary.slice(0, PREVIEW_LENGTH - 1).join("").trimEnd() + "…";
  const cover = (record.blocks || []).find(block => block && (block.type === "image" || (block.type === "youtube" && block.poster)));
  const tags = { "og:type": "article", "og:site_name": brand, "og:locale": OG_LOCALES[locale] || locale,
    "og:title": record.title, "og:description": description, "og:url": SITE + path };
  if (cover) {
    tags["og:image"] = SITE + (cover.type === "image" ? cover.src : cover.poster);
    tags["og:image:alt"] = cover.alt || cover.title || record.title;
  }
  const meta = Object.entries(tags).map(([name, value]) => `\n  <meta property="${name}" content="${escape(value)}">`).join("");
  return `<!doctype html>
<html lang="${locale}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>${escape(record.title)} — ${escape(brand)}</title>
  <meta name="description" content="${escape(description)}">
  <link rel="canonical" href="${escape(SITE + path)}">
  <link rel="icon" href="${home}media/signature.svg" type="image/svg+xml">${meta}
  <meta name="twitter:card" content="${cover ? "summary_large_image" : "summary"}">
  <script>location.replace(${JSON.stringify(target)});</script>
</head>
<body>
  <p><a href="${escape(target)}">${escape(record.title)}</a></p>
</body>
</html>
`;
}

const problems = [];
const pages = new Map(); // dist-relative path → content
const shared = new Set(); // chapter slugs with shareRecords
for (const { key: locale } of window.fieldnotesLanguages) {
  const chapters = window.fieldnotesChapters[locale] || {};
  const brand = window.fieldnotesEditions[locale]?.brand || "Hector’s Loop";
  for (const [slug, chapter] of Object.entries(chapters)) {
    if (!chapter.shareRecords) continue;
    shared.add(slug);
    const groups = chapter.groups || [{ records: chapter.records || [] }];
    for (const record of groups.flatMap(group => group.records || [])) {
      if (!record.id) continue;
      if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(record.id)) problems.push(`${locale} ${slug}: id "${record.id}" should be lowercase words joined by hyphens`);
      const others = window.fieldnotesLanguages.map(language => language.key).filter(key => key !== locale);
      for (const other of others) {
        const records = (window.fieldnotesChapters[other]?.[slug]?.groups || [{ records: window.fieldnotesChapters[other]?.[slug]?.records || [] }]).flatMap(group => group.records || []);
        if (!records.some(item => item.id === record.id)) problems.push(`${slug}: "${record.id}" is in ${locale} but not in ${other}`);
      }
      const path = `${slug}/${record.id}/${locale}/index.html`;
      if (pages.has(path)) problems.push(`${locale} ${slug}: id "${record.id}" is used twice`);
      pages.set(path, sharePage(slug, record, locale, brand));
    }
  }
}
if (problems.length) {
  console.error(problems.join("\n"));
  process.exit(1);
}

const changes = [];
for (const [path, content] of pages) {
  const file = join(dist, path);
  const old = existsSync(file) ? readFileSync(file, "utf8") : null;
  if (old === content) continue;
  changes.push((old === null ? "add " : "update ") + path);
  if (!check) {
    mkdirSync(dirname(file), { recursive: true });
    writeFileSync(file, content);
  }
}
// A record folder that no longer has a page in any language goes.
for (const slug of shared) {
  const folder = join(dist, slug);
  if (!existsSync(folder)) continue;
  const folders = path => readdirSync(path, { withFileTypes: true }).filter(entry => entry.isDirectory()).map(entry => entry.name);
  for (const id of folders(folder)) {
    for (const locale of folders(join(folder, id))) {
      if (pages.has(`${slug}/${id}/${locale}/index.html`)) continue;
      changes.push(`remove ${slug}/${id}/${locale}/`);
      if (!check) rmSync(join(folder, id, locale), { recursive: true, force: true });
    }
    if (!check && !readdirSync(join(folder, id)).length) rmSync(join(folder, id), { recursive: true });
  }
}

console.log(changes.length ? changes.join("\n") : "Share pages are up to date.");
if (check && changes.length) process.exit(1);
