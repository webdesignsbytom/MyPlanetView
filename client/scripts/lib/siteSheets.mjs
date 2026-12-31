// The site's two Tailwind stylesheets (31 Dec 2026, the audit's SPD-3). One sheet for every page
// meant a public page loaded the classes of the whole app (the map, the account, admin...). A build
// now makes two, each its own file:
//   - the public pages' one, src/styles/public.css: main.css made from just the files those pages
//     can load (publicPageFiles.mjs), about 40% lighter;
//   - the full one, src/styles/main.css, as before.
// main.jsx's import of main.css is dropped in a build, so neither goes into the entry's own CSS (the
// home page's and the site bar's styles). index.html links the public sheet right after that, where
// main.css's rules were before, and names the full one on <html data-full-sheet>. The pre-rendered
// pages keep that; the app shell links the full sheet in the public one's place (prerender.mjs); an
// app page opened from a public page adds the full one right after the public one before it's drawn
// (src/utils/navigation/fullSheet.js). The full sheet has every rule of the public one, so loaded
// after it, every rule ends up in the full sheet's order, as with one sheet. The dev server is
// unchanged: main.css alone. scripts/check-site-sheets.mjs checks a finished build.
import path from 'node:path';
import { LAZY_PAGES, ENTRY, publicPageFiles } from './publicPageFiles.mjs';
import { DEV_ONLY_FOLDERS } from './shippedTailwindSources.mjs';

export const PUBLIC_SHEET = 'src/styles/public.css';
export const FULL_SHEET = 'src/styles/main.css';
const NO_MAIN_CSS = '\0site-sheets:no-main-css';
const NO_AUTO_SOURCES = /@import\s+["']tailwindcss["']\s+source\(none\)/;
const GLOB_CHARACTERS = /[*?[\]{}()!"]/;

const posix = (file) => file.replace(/\\/g, '/');
// Rollup's ids and the walker's paths can differ in the drive letter's case
const sameFile = (file) => (process.platform === 'win32' ? posix(file).toLowerCase() : posix(file));

/** public.css's text with an `@source` line for each file the public pages can load */
export function withPublicSources(css, files, stylesDir) {
  if (!NO_AUTO_SOURCES.test(css)) throw new Error('public.css must import tailwindcss with source(none): scripts/lib/siteSheets.mjs adds its files');
  const lines = files.map((file) => {
    const relative = posix(path.relative(stylesDir, file));
    if (GLOB_CHARACTERS.test(relative)) throw new Error(`${relative}: a file name Tailwind's @source would read as a pattern`);
    return `@source "${relative}";`;
  });
  return `${css.trimEnd()}\n\n/* Added by the build: the files the public pages can load */\n${lines.join('\n')}\n`;
}

const stylesheetLink = (href, sheet) => `<link rel="stylesheet" crossorigin href="${href}" data-site-sheet="${sheet}">`;

/**
 * index.html with the public sheet linked right after the entry's own CSS (`entryCss`, its hrefs) and
 * the full sheet named on <html>
 */
export function withSiteSheets(html, { publicHref, fullHref, entryCss = [] }) {
  if (!/<html\b/.test(html) || !html.includes('</head>')) throw new Error('index.html has no <html> or </head>');
  let at = -1;
  for (const href of entryCss) {
    const link = new RegExp(`<link\\b[^>]*href="${href.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}"[^>]*>`).exec(html);
    if (link) at = Math.max(at, link.index + link[0].length);
  }
  if (at < 0) at = html.indexOf('</head>');
  const linked = `${html.slice(0, at)}${stylesheetLink(publicHref, 'public')}${html.slice(at)}`;
  return linked.replace(/<html\b/, `<html data-full-sheet="${fullHref}"`);
}

/** The app shell's HTML (browser-only pages): the full sheet linked in the public one's place */
export function appShellSheets(html) {
  const full = /<html\b[^>]*\sdata-full-sheet="([^"]+)"/.exec(html)?.[1];
  const publicLink = /<link\b[^>]*data-site-sheet="public"[^>]*>/.exec(html)?.[0];
  if (!full || !publicLink) throw new Error('The built index.html has no public stylesheet link or no data-full-sheet (scripts/lib/siteSheets.mjs)');
  return html.replace(publicLink, stylesheetLink(full, 'full'));
}

/** The built CSS file a stylesheet entry became, from the bundle */
export function sheetFile(bundle, source) {
  const asset = Object.values(bundle).find(
    (file) => file.type === 'asset' && file.fileName.endsWith('.css') && [...(file.originalFileNames ?? []), file.originalFileName].includes(source),
  );
  if (!asset) throw new Error(`The build made no stylesheet from ${source} (scripts/lib/siteSheets.mjs)`);
  return asset.fileName;
}

/**
 * The site's own files a public page can load, by Rollup's graph (`moduleIds`, `getModuleInfo`),
 * that the walk missed: from main.jsx, every import, but from lazyPages.js only into the public pages
 */
export function missedByWalk({ moduleIds, getModuleInfo }, root, { files, publicPages }) {
  const fileOf = (id) => sameFile(id.split('?')[0]);
  const src = sameFile(`${posix(root)}/src/`);
  const devOnly = DEV_ONLY_FOLDERS.map((folder) => sameFile(`${posix(root)}/src/${folder}/`));
  const walked = new Set(files.map(sameFile));
  const pages = new Set(publicPages.map(sameFile));
  const lazyPages = sameFile(`${posix(root)}/${LAZY_PAGES}`);
  const isSiteFile = (id) => !id.startsWith('\0') && fileOf(id).startsWith(src) && !devOnly.some((folder) => fileOf(id).startsWith(folder));
  const entry = [...moduleIds].find((id) => fileOf(id) === sameFile(`${posix(root)}/${ENTRY}`));
  if (!entry) throw new Error(`${ENTRY} isn't in the build's graph (scripts/lib/siteSheets.mjs)`);
  const missed = [];
  const seen = new Set();
  const queue = [entry];
  while (queue.length) {
    const id = queue.pop();
    if (seen.has(id)) continue;
    seen.add(id);
    const info = getModuleInfo(id);
    if (!info) continue;
    if (/\.(jsx?|mjs|json)$/.test(fileOf(id)) && !walked.has(fileOf(id))) missed.push(posix(id));
    const dynamic = fileOf(id) === lazyPages ? info.dynamicallyImportedIds.filter((next) => pages.has(fileOf(next))) : info.dynamicallyImportedIds;
    for (const next of [...info.importedIds, ...dynamic]) if (isSiteFile(next)) queue.push(next);
  }
  return missed.sort();
}

/** The Vite plugin (vite.config.js): builds both sheets and links the public one */
export const siteSheets = () => {
  let root;
  let base = '/';
  let walk = null;
  return {
    name: 'site-sheets',
    apply: 'build',
    // Before Vite's own CSS step, which runs Tailwind on public.css's @source lines
    enforce: 'pre',
    configResolved(config) {
      root = posix(config.root);
      base = config.base;
    },
    buildStart() {
      walk = publicPageFiles(root);
      this.emitFile({ type: 'chunk', id: `${root}/${PUBLIC_SHEET}`, name: 'site-public' });
      this.emitFile({ type: 'chunk', id: `${root}/${FULL_SHEET}`, name: 'site-full' });
    },
    resolveId(source, importer) {
      // main.jsx's own import of main.css: in a build it's its own file
      if (importer && sameFile(importer.split('?')[0]) === sameFile(`${root}/${ENTRY}`) && /(^|\/)styles\/main\.css$/.test(source)) return NO_MAIN_CSS;
      return null;
    },
    load(id) {
      return id === NO_MAIN_CSS ? 'export {};' : null;
    },
    transform(code, id) {
      if (sameFile(id.split('?')[0]) !== sameFile(`${root}/${PUBLIC_SHEET}`)) return null;
      return { code: withPublicSources(code, walk.files, `${root}/src/styles`), map: null };
    },
    generateBundle() {
      const missed = missedByWalk({ moduleIds: this.getModuleIds(), getModuleInfo: (id) => this.getModuleInfo(id) }, root, walk);
      if (missed.length) {
        this.error(
          `The public pages can load ${missed.length} file(s) that scripts/lib/publicPageFiles.mjs missed, so the public stylesheet would lack their classes:\n  ${missed.join('\n  ')}`,
        );
      }
    },
    transformIndexHtml: {
      order: 'post',
      handler(html, ctx) {
        if (!ctx.bundle) return html;
        const entryCss = [...(ctx.chunk?.viteMetadata?.importedCss ?? [])].map((file) => `${base}${file}`);
        return withSiteSheets(html, {
          publicHref: `${base}${sheetFile(ctx.bundle, PUBLIC_SHEET)}`,
          fullHref: `${base}${sheetFile(ctx.bundle, FULL_SHEET)}`,
          entryCss,
        });
      },
    },
  };
};
