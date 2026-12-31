// @vitest-environment node
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { DEV_ONLY_FOLDERS, shippedTailwindSources, withShippedSources } from '../../../scripts/lib/shippedTailwindSources.mjs';

// Tailwind reads only src/ and index.html, and a production build also leaves out the /dev labs and
// mock mode, which never ship (31 Dec 2026, the audit's SPD-3): the live stylesheet is 27 KB smaller

const SRC = fileURLToPath(new URL('../../../src/', import.meta.url));
const MAIN_CSS = fs.readFileSync(path.join(SRC, 'styles', 'main.css'), 'utf8');

describe('main.css', () => {
  it('has Tailwind read src/ and the body classes in index.html only', () => {
    expect(MAIN_CSS).toContain('@import "tailwindcss" source("../");');
    expect(MAIN_CSS).toContain('@source "../../index.html";');
  });
});

describe('withShippedSources', () => {
  it("adds a @source not line for each dev-only folder after main.css's own text", () => {
    const out = withShippedSources(MAIN_CSS);
    expect(out.startsWith(MAIN_CSS.trimEnd())).toBe(true);
    for (const folder of DEV_ONLY_FOLDERS) expect(out).toContain(`@source not "../${folder}";`);
  });

  it('refuses a stylesheet that no longer imports tailwindcss', () => {
    expect(() => withShippedSources('@import "./index.css";')).toThrow(/tailwindcss/);
  });
});

describe('shippedTailwindSources (the Vite plugin)', () => {
  const plugin = shippedTailwindSources();

  it("runs in a build only, before Vite's own CSS step", () => {
    expect(plugin.apply).toBe('build');
    expect(plugin.enforce).toBe('pre');
  });

  it('changes main.css only, however its address is written', () => {
    for (const id of ['C:/site/client/src/styles/main.css', 'C:\\site\\client\\src\\styles\\main.css', '/site/client/src/styles/main.css?used']) {
      expect(plugin.transform(MAIN_CSS, id).code, id).toContain('@source not "../pages/dev";');
    }
    for (const id of ['/site/client/src/styles/index.css', '/site/client/src/styles/main.css.js', '/site/client/src/main.jsx']) {
      expect(plugin.transform('a', id), id).toBeNull();
    }
  });
});

describe('the dev-only folders', () => {
  const inDevOnly = (rel) => DEV_ONLY_FOLDERS.some((folder) => rel === folder || rel.startsWith(`${folder}/`));

  it('are all there', () => {
    for (const folder of DEV_ONLY_FOLDERS) expect(fs.statSync(path.join(SRC, folder)).isDirectory(), folder).toBe(true);
  });

  // A class used only in these folders isn't in the live stylesheet, so code that ships must never
  // draw their parts: it may reach them only by a dynamic import() in dev (lazyPages.js, main.jsx)
  it('are never imported statically by code that ships', () => {
    const offenders = [];
    for (const entry of fs.readdirSync(SRC, { recursive: true })) {
      const rel = entry.replace(/\\/g, '/');
      if (!/\.(jsx?|mjs)$/.test(rel) || inDevOnly(rel)) continue;
      const code = fs.readFileSync(path.join(SRC, rel), 'utf8');
      for (const [, spec] of code.matchAll(/(?:^|[\s;])(?:import|export)\s+(?:[^'"`;]*?\s+from\s+)?['"]([^'"]+)['"]/g)) {
        let target = null;
        if (spec.startsWith('@/')) target = spec.slice(2);
        else if (spec.startsWith('.')) target = path.posix.join(path.posix.dirname(rel), spec);
        if (target && inDevOnly(target)) offenders.push(`${rel} imports ${spec}`);
      }
    }
    expect(offenders).toEqual([]);
  });
});
