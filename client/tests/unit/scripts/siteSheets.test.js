// @vitest-environment node
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import {
  FULL_SHEET,
  PUBLIC_SHEET,
  appShellSheets,
  missedByWalk,
  sheetFile,
  siteSheets,
  withPublicSources,
  withSiteSheets,
} from '../../../scripts/lib/siteSheets.mjs';

// A build's two stylesheets, the public pages' own and the full one (31 Dec 2026, the audit's SPD-3)

const CLIENT = path.resolve(fileURLToPath(new URL('../../../', import.meta.url))).replace(/\\/g, '/');
const STYLES = `${CLIENT}/src/styles`;
const read = (file) => fs.readFileSync(path.join(CLIENT, file), 'utf8');
const ownImports = (css) => [...css.matchAll(/@import\s+"(\.\/[^"]+)"/g)].map((match) => match[1]);

describe('public.css', () => {
  it("has main.css's own imports, in the same order, and Tailwind reading nothing by itself", () => {
    const publicCss = read(PUBLIC_SHEET);
    expect(ownImports(publicCss)).toEqual(ownImports(read(FULL_SHEET)));
    expect(ownImports(publicCss).length).toBeGreaterThan(3);
    expect(publicCss).toContain('@import "tailwindcss" source(none);');
    expect(publicCss).toContain('@source "../../index.html";');
  });
});

describe('withPublicSources', () => {
  const css = '@import "tailwindcss" source(none);\n';

  it('adds an @source line for each file, from the styles folder', () => {
    const out = withPublicSources(css, [`${CLIENT}/src/main.jsx`, `${CLIENT}/src/pages/about/AboutPage.jsx`], STYLES);
    expect(out).toContain('@source "../main.jsx";\n@source "../pages/about/AboutPage.jsx";');
    expect(out.startsWith(css.trimEnd())).toBe(true);
  });

  it("refuses a sheet whose Tailwind reads files by itself, and a file name @source would take as a pattern", () => {
    expect(() => withPublicSources('@import "tailwindcss";', [], STYLES)).toThrow(/source\(none\)/);
    expect(() => withPublicSources(css, [`${CLIENT}/src/pages/[id].jsx`], STYLES)).toThrow(/pattern/);
  });
});

const BUILT = [
  '<!doctype html>',
  '<html lang="en-GB">',
  '<head>',
  '<script type="module" crossorigin src="/assets/index-a.js"></script>',
  '<link rel="stylesheet" crossorigin href="/assets/s-entry.css">',
  '</head>',
  '<body><div id="root"></div></body>',
  '</html>',
].join('\n');
const sheets = { publicHref: '/assets/s-public.css', fullHref: '/assets/s-full.css' };

describe('withSiteSheets', () => {
  it("links the public sheet right after the entry's own CSS and names the full one on <html>", () => {
    const out = withSiteSheets(BUILT, { ...sheets, entryCss: ['/assets/s-entry.css'] });
    expect(out).toContain(
      '<link rel="stylesheet" crossorigin href="/assets/s-entry.css"><link rel="stylesheet" crossorigin href="/assets/s-public.css" data-site-sheet="public">',
    );
    expect(out).toContain('<html data-full-sheet="/assets/s-full.css" lang="en-GB">');
  });

  it('links it at the end of the head when the entry has no CSS of its own', () => {
    expect(withSiteSheets(BUILT, sheets)).toContain('data-site-sheet="public"></head>');
  });

  it('refuses a page with no head', () => {
    expect(() => withSiteSheets('<html><body></body></html>', sheets)).toThrow(/head/);
  });
});

describe('appShellSheets', () => {
  it("puts the full sheet in the public one's place", () => {
    const shell = appShellSheets(withSiteSheets(BUILT, { ...sheets, entryCss: ['/assets/s-entry.css'] }));
    expect(shell).toContain('<link rel="stylesheet" crossorigin href="/assets/s-full.css" data-site-sheet="full">');
    expect(shell).not.toContain('data-site-sheet="public"');
    expect(shell.indexOf('s-entry.css')).toBeLessThan(shell.indexOf('s-full.css" data-site-sheet'));
  });

  it("refuses a page the build didn't link", () => {
    expect(() => appShellSheets(BUILT)).toThrow(/public stylesheet/);
  });
});

describe('sheetFile', () => {
  const bundle = {
    'assets/s-x.css': { type: 'asset', fileName: 'assets/s-x.css', originalFileNames: [PUBLIC_SHEET] },
    'assets/s-y.css': { type: 'asset', fileName: 'assets/s-y.css', originalFileNames: [FULL_SHEET] },
    'assets/c-z.js': { type: 'chunk', fileName: 'assets/c-z.js' },
  };

  it('finds the built file a stylesheet became', () => {
    expect(sheetFile(bundle, PUBLIC_SHEET)).toBe('assets/s-x.css');
    expect(sheetFile(bundle, FULL_SHEET)).toBe('assets/s-y.css');
  });

  it('refuses a build that made none', () => {
    expect(() => sheetFile({}, PUBLIC_SHEET)).toThrow(/no stylesheet/);
  });
});

describe('missedByWalk', () => {
  const root = '/site/client';
  const src = (file) => `${root}/src/${file}`;
  // main.jsx -> App.jsx -> a page's part, a dev-only lab and a package; lazyPages.js -> a public page
  // and an app page
  const graph = {
    [src('main.jsx')]: { importedIds: [src('App.jsx'), '\0vite/preload-helper.js', src('styles/home.css')], dynamicallyImportedIds: [src('pages/dev/DesignLabPage.jsx')] },
    [src('App.jsx')]: { importedIds: [src('utils/navigation/lazyPages.js'), src('components/Part.jsx'), `${root}/node_modules/react/index.js`], dynamicallyImportedIds: [] },
    [src('utils/navigation/lazyPages.js')]: { importedIds: [], dynamicallyImportedIds: [src('pages/about/AboutPage.jsx'), src('pages/map/MapPage.jsx')] },
    [src('pages/about/AboutPage.jsx')]: { importedIds: [src('components/AboutPart.jsx')], dynamicallyImportedIds: [] },
    [src('components/AboutPart.jsx')]: { importedIds: [], dynamicallyImportedIds: [] },
    [src('components/Part.jsx')]: { importedIds: [], dynamicallyImportedIds: [] },
    [src('pages/map/MapPage.jsx')]: { importedIds: [src('components/MapPart.jsx')], dynamicallyImportedIds: [] },
    [src('pages/dev/DesignLabPage.jsx')]: { importedIds: [], dynamicallyImportedIds: [] },
    [src('styles/home.css')]: { importedIds: [], dynamicallyImportedIds: [] },
  };
  const build = { moduleIds: Object.keys(graph), getModuleInfo: (id) => graph[id] ?? null };
  const walk = (files) => ({ files: files.map(src), publicPages: [src('pages/about/AboutPage.jsx')] });

  it("finds a file a public page can load that the walk missed, but never an app page's, a lab's or a package's", () => {
    const all = ['main.jsx', 'App.jsx', 'utils/navigation/lazyPages.js', 'pages/about/AboutPage.jsx', 'components/AboutPart.jsx', 'components/Part.jsx'];
    expect(missedByWalk(build, root, walk(all))).toEqual([]);
    expect(missedByWalk(build, root, walk(all.filter((file) => file !== 'components/AboutPart.jsx')))).toEqual([src('components/AboutPart.jsx')]);
  });

  it("refuses a graph without main.jsx, where it would find nothing", () => {
    expect(() => missedByWalk({ moduleIds: [], getModuleInfo: () => null }, root, walk([]))).toThrow(/main\.jsx/);
  });
});

describe('siteSheets (the Vite plugin)', () => {
  const plugin = siteSheets();
  plugin.configResolved({ root: CLIENT, base: '/' });

  it("runs in a build only, before Vite's own CSS step", () => {
    expect(plugin.apply).toBe('build');
    expect(plugin.enforce).toBe('pre');
  });

  it("drops main.jsx's own import of main.css, and no other module's", () => {
    const stub = plugin.resolveId('./styles/main.css', `${CLIENT}/src/main.jsx`);
    expect(stub).toMatch(/^\0/);
    expect(plugin.load(stub)).toBe('export {};');
    expect(plugin.resolveId('./styles/main.css', `${CLIENT}/src/App.jsx`)).toBeNull();
    expect(plugin.resolveId('./styles/home.css', `${CLIENT}/src/main.jsx`)).toBeNull();
    expect(plugin.resolveId(`${CLIENT}/${FULL_SHEET}`, undefined)).toBeNull();
    expect(plugin.load(`${CLIENT}/src/main.jsx`)).toBeNull();
  });

  it('makes both sheets their own files, and gives public.css the public pages’ files', () => {
    const emitted = [];
    plugin.buildStart.call({ emitFile: (file) => emitted.push(file) });
    expect(emitted).toEqual([
      { type: 'chunk', id: `${CLIENT}/${PUBLIC_SHEET}`, name: 'site-public' },
      { type: 'chunk', id: `${CLIENT}/${FULL_SHEET}`, name: 'site-full' },
    ]);
    const { code } = plugin.transform(read(PUBLIC_SHEET), `${CLIENT}/${PUBLIC_SHEET}`);
    expect(code).toContain('@source "../main.jsx";');
    expect(code).toContain('@source "../pages/about/AboutPage.jsx";');
    expect(code).not.toContain('@source "../pages/map/MapPage.jsx";');
    expect(plugin.transform('a', `${CLIENT}/${FULL_SHEET}`)).toBeNull();
  });

  it('links the public sheet in the built index.html', () => {
    const bundle = {
      a: { type: 'asset', fileName: 'assets/s-p.css', originalFileNames: [PUBLIC_SHEET] },
      b: { type: 'asset', fileName: 'assets/s-f.css', originalFileNames: [FULL_SHEET] },
    };
    const chunk = { viteMetadata: { importedCss: new Set(['assets/s-entry.css']) } };
    const html = plugin.transformIndexHtml.handler(BUILT, { bundle, chunk });
    expect(plugin.transformIndexHtml.order).toBe('post');
    expect(html).toContain('href="/assets/s-entry.css"><link rel="stylesheet" crossorigin href="/assets/s-p.css" data-site-sheet="public">');
    expect(html).toContain('data-full-sheet="/assets/s-f.css"');
    expect(plugin.transformIndexHtml.handler(BUILT, {})).toBe(BUILT);
  });
});
