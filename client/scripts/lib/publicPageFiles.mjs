// The files the public pages can load (31 Dec 2026, the audit's SPD-3): main.jsx's import tree, with
// lazyPages.js followed only into its publicPage(...) pages, never the app's pages, the /dev labs or
// mock mode. A build makes the public pages' stylesheet from these files alone (src/styles/public.css,
// scripts/lib/siteSheets.mjs). Generous on purpose: a file taken in that no public page loads only
// adds a few rules, but one missed would leave a public page unstyled. So it follows every import it
// can see, dynamic ones and import.meta.glob too, and each build checks this list against Rollup's
// own graph of the site (siteSheets.mjs), failing if a public page can load a file it missed.
import fs from 'node:fs';
import path from 'node:path';
import { DEV_ONLY_FOLDERS } from './shippedTailwindSources.mjs';

export const ENTRY = 'src/main.jsx';
export const LAZY_PAGES = 'src/utils/navigation/lazyPages.js';

// Files whose imports are followed, and the data files Tailwind also reads. Not CSS, images or fonts,
// which Tailwind's reading of src/ for main.css skips too, so this list stays inside main.css's.
const CODE = /\.(jsx?|mjs)$/;
const TEXT = /\.(jsx?|mjs|json)$/;
const EXTENSIONS = ['', '.js', '.jsx', '.mjs', '.json', '/index.js', '/index.jsx'];

// import x from 'y'; import 'y'; export { x } from 'y'; export * from 'y'
const STATIC_IMPORT = /(?:^|[\s;}])(?:import|export)\s+(?:[^'"`;]*?\s+from\s+)?['"]([^'"\n]+)['"]/g;
const DYNAMIC_IMPORT = /\bimport\(\s*['"]([^'"\n]+)['"]\s*\)/g;
const GLOB_IMPORT = /\bimport\.meta\.glob\(\s*(\[[^\]]*\]|'[^']*'|"[^"]*")/g;
const QUOTED = /'([^']*)'|"([^"]*)"/g;
const PUBLIC_PAGE_CALL = /\bpublicPage\(/g;

const posix = (file) => file.replace(/\\/g, '/');

/** Every module a file's code names: static imports and re-exports, dynamic imports, glob patterns */
export function importsOf(code) {
  const imports = [...code.matchAll(STATIC_IMPORT)].map((match) => match[1]);
  const dynamic = [...code.matchAll(DYNAMIC_IMPORT)].map((match) => match[1]);
  const globs = [...code.matchAll(GLOB_IMPORT)].flatMap((match) => [...match[1].matchAll(QUOTED)].map((quoted) => quoted[1] ?? quoted[2]));
  return { imports, dynamic, globs };
}

/** The modules lazyPages.js's publicPage(...) calls import; a call with none is a mistake */
export function publicPageImports(code) {
  const found = [];
  for (const call of code.matchAll(PUBLIC_PAGE_CALL)) {
    // Not one a comment names
    if (code.slice(code.lastIndexOf('\n', call.index) + 1, call.index).includes('//')) continue;
    const open = call.index + call[0].length - 1;
    let depth = 0;
    let close = -1;
    for (let at = open; at < code.length && close < 0; at += 1) {
      if (code[at] === '(') depth += 1;
      else if (code[at] === ')' && --depth === 0) close = at;
    }
    const specs = close < 0 ? [] : [...code.slice(open, close).matchAll(DYNAMIC_IMPORT)].map((match) => match[1]);
    if (!specs.length) throw new Error(`lazyPages.js: a publicPage(...) call with no import(...) in it, near "${code.slice(call.index, call.index + 80)}"`);
    found.push(...specs);
  }
  return found;
}

// A glob pattern as a regular expression: **, *, ? and {a,b}, which is all Vite's globs here use
const globPattern = (glob) =>
  new RegExp(
    `^${glob
      .replace(/[.+^$()|[\]\\]/g, '\\$&')
      .replace(/\{([^}]*)\}/g, (_, options) => `(${options.split(',').join('|')})`)
      .replace(/\*\*\//g, '\0')
      .replace(/\*/g, '[^/]*')
      .replace(/\?/g, '[^/]')
      .replace(/\0/g, '(?:.*/)?')}$`,
  );

/** The files a Vite glob pattern matches (`./x/*.js` from the file's folder, `/src/...` from the client's) */
export function globFiles(glob, fromFile, client) {
  if (glob.startsWith('!')) return [];
  const absolute = posix(
    glob.startsWith('/') ? path.join(client, glob) : glob.startsWith('@/') ? path.join(client, 'src', glob.slice(2)) : path.resolve(path.dirname(fromFile), glob),
  );
  const fixed = absolute.split('/');
  const firstWild = fixed.findIndex((part) => /[*?{]/.test(part));
  if (firstWild < 0) return fs.existsSync(absolute) ? [absolute] : [];
  const base = fixed.slice(0, firstWild).join('/');
  if (!fs.existsSync(base)) return [];
  const matcher = globPattern(fixed.slice(firstWild).join('/'));
  return fs
    .readdirSync(base, { recursive: true, withFileTypes: true })
    .filter((entry) => entry.isFile())
    .map((entry) => posix(path.join(entry.parentPath, entry.name)))
    .filter((file) => matcher.test(file.slice(base.length + 1)));
}

/** A module name as a file under src/, or null (a package, a virtual module, or no such file) */
export function resolveImport(spec, fromFile, client) {
  const clean = spec.split('?')[0];
  let base;
  if (clean.startsWith('@/')) base = path.join(client, 'src', clean.slice(2));
  else if (clean.startsWith('./') || clean.startsWith('../')) base = path.resolve(path.dirname(fromFile), clean);
  else if (clean.startsWith('/src/')) base = path.join(client, clean);
  else return null;
  for (const extension of EXTENSIONS) {
    const file = base + extension;
    if (fs.existsSync(file) && fs.statSync(file).isFile()) return posix(file);
  }
  return null;
}

/**
 * The files the public pages can load, from the client folder: `files`, a sorted list of absolute
 * paths, and `publicPages`, the files lazyPages.js's publicPage(...) calls load.
 */
export function publicPageFiles(clientDir) {
  const client = posix(path.resolve(clientDir));
  const src = `${client}/src/`;
  const devOnly = DEV_ONLY_FOLDERS.map((folder) => `${src}${folder}/`);
  const lazyPages = `${client}/${LAZY_PAGES}`;
  const files = new Set();
  const publicPages = new Set();
  const queue = [`${client}/${ENTRY}`];
  while (queue.length) {
    const file = queue.pop();
    if (!file || files.has(file) || !file.startsWith(src) || !TEXT.test(file) || devOnly.some((folder) => file.startsWith(folder))) continue;
    files.add(file);
    if (!CODE.test(file)) continue;
    const code = fs.readFileSync(file, 'utf8');
    const { imports, dynamic, globs } = importsOf(code);
    for (const spec of imports) queue.push(resolveImport(spec, file, client));
    if (file === lazyPages) {
      for (const spec of publicPageImports(code)) {
        const page = resolveImport(spec, file, client);
        if (!page) throw new Error(`lazyPages.js: publicPage's import('${spec}') names no file`);
        publicPages.add(page);
        queue.push(page);
      }
    } else {
      for (const spec of dynamic) queue.push(resolveImport(spec, file, client));
      for (const glob of globs) queue.push(...globFiles(glob, file, client));
    }
  }
  return { files: [...files].sort(), publicPages: [...publicPages].sort() };
}
