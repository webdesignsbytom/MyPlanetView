// @vitest-environment node
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';

// The poster-look island (index.css): the poster's look kept on an atlas page, the passport's
// book (3 Dec 2026) and, since 4 Dec 2026 (the user's wish: the map page's containers in the
// atlas look, the map itself as it was), the map's drawing, the map key's badges and the stamps.
// It takes the poster's tokens back from copies kept at :root, so it works in Black and white
// (whose greys are on :root) and never touches a map style's --map-* tokens.
const css = readFileSync(resolve(import.meta.dirname, '../../../src/styles/index.css'), 'utf8');

/** The declarations of the block that starts with `opening`, up to its first nested rule or end. */
function block(opening) {
  const start = css.indexOf(opening);
  expect(start, opening).toBeGreaterThanOrEqual(0);
  const body = css.slice(start + opening.length);
  const end = Math.min(...['\n}', '\n  & '].map((stop) => body.indexOf(stop)).filter((at) => at >= 0));
  return body.slice(0, end).replace(/\/\*[\s\S]*?\*\//g, '');
}

const declared = (text) => new Map([...text.matchAll(/(--[a-z0-9-]+)\s*:\s*([^;]+);/g)].map(([, name, value]) => [name, value.trim()]));

// What atlas-paperwork repoints that the theme doesn't resolve again itself: the raw tokens
// (its --color-* twins, corners, faces, the select's colours and the banner's are put back, or
// left, separately). Since 17 Dec 2026 its colours are two sets, the navy (light mode, and the
// bar, the footer and data-keep-navy in dark) and the cream (dark mode's), each the same tokens
const rawOf = (opening) =>
  [...declared(block(opening)).keys()].filter((name) => !/^--(color-|radius-|font-|select-|banner|shadow-|set-|cream-)/.test(name));
const navyRaw = rawOf('@utility atlas-tokens-navy {');
const creamRaw = rawOf('@utility atlas-tokens-cream {');
const atlasRaw = navyRaw;

describe('the poster-look island', () => {
  it('has the same raw tokens in the paperwork’s two sets, the navy one atlas-paperwork’s own', () => {
    expect([...creamRaw].sort()).toEqual([...navyRaw].sort());
    expect(block('@utility atlas-paperwork {')).toContain('@apply atlas-tokens-navy;');
  });

  it('keeps a copy at :root of every raw token atlas-paperwork repoints, and points them back', () => {
    expect(atlasRaw.length).toBeGreaterThan(20);
    const island = declared(block('@utility poster-look {'));
    for (const name of atlasRaw) {
      const copy = `--kept-${name.slice(2)}`;
      expect(css, `${copy} kept at :root`).toContain(`${copy}: var(${name});`);
      expect(island.get(name), `${name} on the island`).toBe(`var(${copy})`);
    }
  });

  it('puts back square corners and the poster’s faces', () => {
    const island = declared(block('@utility poster-look {'));
    expect(island.get('--radius-lg')).toBe('0');
    expect(island.get('--font-main')).toBe('var(--face-main)');
    expect(island.get('--font-travel')).toBe('var(--face-travel)');
  });

  it('never declares a map style’s tokens, so the starry night or the old map reaches the drawing', () => {
    const island = declared(block('@utility poster-look {'));
    expect([...island.keys()].filter((name) => name.startsWith('--map-'))).toEqual([]);
    // The token block is :root's alone, not declared again on the island
    expect(css).not.toMatch(/:root,\s*\.poster-look/);
  });

  it('has no map style’s own paperwork: the containers are the atlas’s in every style', () => {
    expect(css).not.toMatch(/\[data-map-theme/);
  });
});
