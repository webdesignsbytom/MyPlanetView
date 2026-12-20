// @vitest-environment node
import fs from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';

// 19 Dec 2026, the user's wish: "All these plain text sections on any page need ... more padding
// ... Not on large screens. But on all below. So the text start and ends at the same line
// position as the text in the blue areas": ground-inset, a card's edge and padding below lg
const css = fs.readFileSync(path.resolve(process.cwd(), 'src/styles/index.css'), 'utf8');

function utility(name) {
  const start = css.indexOf(`@utility ${name} {`);
  expect(start, name).toBeGreaterThan(-1);
  let depth = 0;
  for (let at = css.indexOf('{', start); at < css.length; at++) {
    if (css[at] === '{') depth++;
    if (css[at] === '}' && --depth === 0) return css.slice(start, at + 1);
  }
  return '';
}

describe('ground-inset', () => {
  const rule = utility('ground-inset');

  it('is a card’s edge and padding on a phone (px-6), from sm (px-10), and nothing from lg', () => {
    expect(rule).toMatch(/^\s*padding-inline: calc\(1\.5rem \+ 1px\);/m);
    expect(rule).toMatch(/@media \(width >= 40rem\) \{\s*padding-inline: calc\(2\.5rem \+ 1px\);/);
    expect(rule).toMatch(/@media \(width >= 64rem\) \{\s*padding-inline: 0;/);
  });
});
