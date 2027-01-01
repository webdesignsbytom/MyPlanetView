// @vitest-environment node
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { iconModule, iconModules, iconsOfSet, rewriteIconImports } from '../../../scripts/lib/iconModules.mjs';

// Each icon its own module in the build (2 Jan 2027, the user's wish after the build's size check:
// every icon the site used, 262 of them, was in the entry chunk every page loads)

const client = path.resolve(fileURLToPath(new URL('.', import.meta.url)), '../../..');
const readSet = (set) => fs.readFileSync(path.join(client, 'node_modules/react-icons', set, 'index.mjs'), 'utf8');

describe('rewriteIconImports', () => {
  it('imports each icon on its own, keeping the names it’s given', () => {
    expect(rewriteIconImports("import { FaTag, FaStar as Star } from 'react-icons/fa';\nconst a = 1;")).toBe(
      "import { FaTag } from 'virtual:icon/fa/FaTag'; import { FaStar as Star } from 'virtual:icon/fa/FaStar';\nconst a = 1;",
    );
  });

  it('keeps the lines after an import over several lines where they were', () => {
    const code = "import React from 'react';\nimport {\n  FiX,\n  FiCheck,\n} from 'react-icons/fi';\nexport const line = 6;";
    const out = rewriteIconImports(code);
    expect(out.split('\n')).toHaveLength(code.split('\n').length);
    expect(out.split('\n')[5]).toBe('export const line = 6;');
    expect(out).toContain("import { FiX } from 'virtual:icon/fi/FiX'; import { FiCheck } from 'virtual:icon/fi/FiCheck';");
    expect(out).toContain("import React from 'react';");
  });

  it('rewrites every set, and leaves code with none alone', () => {
    const out = rewriteIconImports("import { IoSunny } from 'react-icons/io5'\nimport { MdMap } from \"react-icons/md\";");
    expect(out).toContain("from 'virtual:icon/io5/IoSunny'");
    expect(out).toContain("from 'virtual:icon/md/MdMap'");
    expect(out).not.toMatch(/from ['"]react-icons\//);
    expect(rewriteIconImports("import { useState } from 'react';")).toBeNull();
    expect(rewriteIconImports('// react-icons/fa FaTag, a comment only')).toBeNull();
  });
});

describe('an icon’s own module', () => {
  it('reads every icon of a set, as react-icons defines it', () => {
    const fa = readSet('fa');
    expect(iconsOfSet(fa).size).toBe((fa.match(/^export function /gm) || []).length);
    expect(iconsOfSet(fa).get('FaTag')).toMatch(/^\{"tag":"svg"/);
  });

  it('holds that icon alone, drawn by react-icons’ own GenIcon', () => {
    const drawing = '{"tag":"svg","attr":{"viewBox":"0 0 1 1"},"child":[]}';
    expect(iconModule('FaDot', drawing)).toBe(
      `import { GenIcon } from 'react-icons/lib';\nexport function FaDot (props) {\n  return GenIcon(${drawing})(props);\n}\n`,
    );
  });

  it('finds react-icons’ own sets by itself', () => {
    const code = iconModules().load.call({ error: (message) => { throw new Error(message); } }, '\0icon:fi/FiX');
    expect(code).toContain('export function FiX (props)');
  });

  it('is served by the plugin, in the build only, and stops the build for an icon that isn’t there', () => {
    const plugin = iconModules({ readSet });
    expect(plugin.apply).toBe('build');
    const id = plugin.resolveId('virtual:icon/fa/FaTag');
    expect(id).toBe('\0icon:fa/FaTag');
    expect(plugin.resolveId('react')).toBeNull();
    const code = plugin.load.call({ error: (message) => { throw new Error(message); } }, id);
    expect(code).toContain('export function FaTag (props)');
    expect(code).toContain("from 'react-icons/lib'");
    expect(code.length).toBeLessThan(3000);
    expect(() => plugin.load.call({ error: (message) => { throw new Error(message); } }, '\0icon:fa/FaNoSuchIcon')).toThrow(/has no icon called FaNoSuchIcon/);
    // The packages' own code and the icons' modules are left as they are
    expect(plugin.transform("import { FaTag } from 'react-icons/fa';", '/x/node_modules/pkg/index.js')).toBeNull();
    expect(plugin.transform("import { FaTag } from 'react-icons/fa';", '\0icon:fa/FaTag')).toBeNull();
    expect(plugin.transform("import { FaTag } from 'react-icons/fa';", '/x/src/App.jsx').code).toContain('virtual:icon/fa/FaTag');
  });
});

describe('the site’s icons', () => {
  it('are each found in their set, so the build has every one', () => {
    const files = [];
    const walk = (dir) => {
      for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
        const full = path.join(dir, entry.name);
        if (entry.isDirectory()) walk(full);
        else if (/\.(jsx?|mjs)$/.test(entry.name)) files.push(full);
      }
    };
    walk(path.join(client, 'src'));
    const sets = new Map();
    const used = new Set();
    for (const file of files) {
      const out = rewriteIconImports(fs.readFileSync(file, 'utf8'));
      if (out === null) continue;
      expect(out, file).not.toMatch(/from ['"]react-icons\/[a-z0-9]+['"]/);
      for (const [, set, name] of out.matchAll(/virtual:icon\/([a-z0-9]+)\/(\w+)/g)) {
        if (!sets.has(set)) sets.set(set, iconsOfSet(readSet(set)));
        expect(sets.get(set).has(name), `${file}: ${set}/${name}`).toBe(true);
        used.add(`${set}/${name}`);
      }
    }
    expect(used.size).toBeGreaterThan(100);
  });
});
