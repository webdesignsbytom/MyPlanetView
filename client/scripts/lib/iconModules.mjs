// Each icon its own module, in the build (2 Jan 2027, the user's wish after the build's size check).
// react-icons keeps a set's icons in one file (react-icons/fa: 1,611 of them), and a module goes
// whole into one chunk: so every icon the site uses anywhere, 184 of them, went into the entry
// chunk every page loads (about 113 KB, a fifth of it). This rewrites each
// `import { FaX } from 'react-icons/fa'` in the site's code into an import of that icon alone
// (`virtual:icon/fa/FaX`), a module holding only its own drawing, so the build puts each icon
// with the pages that show it. The icons' code is react-icons' own, copied out of its set's
// file; nothing in the components changes. Build only: the dev server and the tests import the
// sets as they are.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const PREFIX = 'virtual:icon/';
const RESOLVED = '\0icon:';
const SET = /^[a-z0-9]+$/;
const NAME = /^[A-Za-z_$][\w$]*$/;

// `import { A, B as C } from 'react-icons/<set>'` (one or several lines), each name on its own
const ICON_IMPORT = /import\s*\{([^}]*)\}\s*from\s*['"]react-icons\/([a-z0-9]+)['"]\s*;?/g;

/**
 * The code with every named import from a react-icons set turned into one import per icon,
 * on as many lines as before (so the lines after keep their numbers); null when it has none.
 */
export function rewriteIconImports(code) {
  if (!code.includes('react-icons/')) return null;
  let changed = false;
  const out = code.replace(ICON_IMPORT, (whole, list, set) => {
    const specs = list
      .split(',')
      .map((spec) => spec.trim())
      .filter(Boolean)
      .map((spec) => spec.split(/\s+as\s+/));
    if (!specs.length || specs.some(([name, alias]) => !NAME.test(name) || (alias !== undefined && !NAME.test(alias)))) return whole;
    changed = true;
    const imports = specs.map(([name, alias]) => `import { ${name}${alias ? ` as ${alias}` : ''} } from '${PREFIX}${set}/${name}';`).join(' ');
    return imports + '\n'.repeat((whole.match(/\n/g) || []).length);
  });
  return changed ? out : null;
}

// A set's icons, name → the drawing GenIcon is given (the JSON on its `return GenIcon(...)` line)
const ICON_DEFINITION = /^export function (\w+) \(props\) \{\n {2}return GenIcon\((.*)\)\(props\);\n\};?$/gm;
export function iconsOfSet(source) {
  return new Map([...source.matchAll(ICON_DEFINITION)].map((match) => [match[1], match[2]]));
}

/** One icon's module: react-icons' own definition of it, and nothing else of its set. */
export const iconModule = (name, drawing) => `import { GenIcon } from 'react-icons/lib';\nexport function ${name} (props) {\n  return GenIcon(${drawing})(props);\n}\n`;

/** The Vite plugin. `readSet(set)` gives a set's index.mjs (react-icons' own, by default). */
export function iconModules({ readSet } = {}) {
  const require = createRequire(import.meta.url);
  const sets = new Map();
  const read =
    readSet ??
    // The set's own folder (react-icons exports no package.json to look up)
    ((set) => fs.readFileSync(path.join(path.dirname(require.resolve(`react-icons/${set}`)), 'index.mjs'), 'utf8'));
  const iconsIn = (set) => {
    if (!sets.has(set)) sets.set(set, iconsOfSet(read(set)));
    return sets.get(set);
  };

  return {
    name: 'icon-modules',
    apply: 'build',
    enforce: 'pre',
    resolveId(id) {
      return id.startsWith(PREFIX) ? RESOLVED + id.slice(PREFIX.length) : null;
    },
    load(id) {
      if (!id.startsWith(RESOLVED)) return null;
      const [set, name] = id.slice(RESOLVED.length).split('/');
      if (!SET.test(set) || !NAME.test(name)) this.error(`Not an icon: ${id.slice(RESOLVED.length)}`);
      const drawing = iconsIn(set).get(name);
      if (!drawing) this.error(`react-icons/${set} has no icon called ${name}`);
      return iconModule(name, drawing);
    },
    transform(code, id) {
      if (id.startsWith('\0') || /node_modules/.test(id) || !/\.(js|jsx|mjs)$/.test(id.split('?')[0])) return null;
      const out = rewriteIconImports(code);
      return out === null ? null : { code: out, map: null };
    },
  };
}
