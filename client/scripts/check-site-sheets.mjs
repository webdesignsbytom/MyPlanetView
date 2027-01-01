// Checks a finished build's two stylesheets (scripts/lib/siteSheets.mjs; 31 Dec 2026, the audit's
// SPD-3), after the pre-render and Beasties (package.json's postbuild):
//   - every rule of the public pages' sheet is in the full one, so the full one, added after it on an
//     app page, leaves every rule in its own order;
//   - each pre-rendered page links the public sheet and not the full one, and its markup uses no
//     class that only the full one has;
//   - the app shell (browser-only pages) links the full sheet and not the public one.
// Reads only dist/.
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { fullSheetOf, siteSheetLinks, siteSheetProblems } from './lib/siteSheetChecks.mjs';

const dist = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../dist');
const APP_SHELL = 'app-shell.html';

async function htmlFiles(dir = dist, prefix = '') {
  const found = [];
  for (const entry of await fs.readdir(dir, { withFileTypes: true })) {
    const file = prefix ? `${prefix}/${entry.name}` : entry.name;
    if (entry.isDirectory() && entry.name !== 'assets') found.push(...(await htmlFiles(path.join(dir, entry.name), file)));
    else if (entry.isFile() && entry.name.endsWith('.html')) found.push(file);
  }
  return found;
}

const read = (file) => fs.readFile(path.join(dist, file), 'utf8');

async function run() {
  const index = await read('index.html');
  const publicHref = siteSheetLinks(index).public[0];
  const fullHref = fullSheetOf(index);
  if (!publicHref || !fullHref) throw new Error('index.html has no public sheet link or no data-full-sheet');
  const pages = [];
  for (const file of await htmlFiles()) {
    if (file === APP_SHELL) continue;
    const html = await read(file);
    if (/<html\b[^>]*\sdata-prerendered=/.test(html)) pages.push({ file, html });
  }
  const appShell = (await htmlFiles()).includes(APP_SHELL) ? await read(APP_SHELL) : null;
  const problems = siteSheetProblems({
    pages,
    appShell,
    publicCss: await read(publicHref),
    fullCss: await read(fullHref),
    publicHref,
    fullHref,
  });
  if (problems.length) {
    console.error(`❌ The stylesheets (scripts/lib/siteSheets.mjs):\n  - ${problems.join('\n  - ')}`);
    process.exit(1);
  }
  console.log(`✅ Stylesheets: ${pages.length} pre-rendered page(s) on the public sheet${appShell === null ? '' : ', the app shell on the full one'}`);
}

run().catch((err) => {
  console.error('❌ The stylesheet check failed:', err);
  process.exit(1);
});
