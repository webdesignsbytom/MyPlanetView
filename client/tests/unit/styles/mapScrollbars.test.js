// @vitest-environment node
import fs from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';

// 18 Dec 2026, the user's wish: "I want scrollbars on the map page hidden on phones and tablets.
// People know to use their fingers to scroll. Hide them all on the map page only."
const css = fs.readFileSync(path.resolve(process.cwd(), 'src/styles/index.css'), 'utf8').replace(/\r\n/g, '\n');

function touchRule() {
  const start = css.indexOf('@media (pointer: coarse) {\n    :root[data-map-open]');
  expect(start, 'the touch screens’ rule').toBeGreaterThan(-1);
  let depth = 0;
  for (let i = css.indexOf('{', start); i < css.length; i += 1) {
    if (css[i] === '{') depth += 1;
    if (css[i] === '}') depth -= 1;
    if (depth === 0) return css.slice(start, i + 1);
  }
  throw new Error('unclosed rule');
}

describe('scrollbars on the map page', () => {
  it('are hidden on a touch screen, everywhere on the page while the map is open', () => {
    const rule = touchRule();
    expect(rule).toMatch(/:root\[data-map-open\],\s*:root\[data-map-open\] \* \{\s*scrollbar-width: none;/);
    expect(rule).toMatch(/:root\[data-map-open\]::-webkit-scrollbar,\s*:root\[data-map-open\] ::-webkit-scrollbar \{\s*display: none;/);
  });

  it('only there: every rule hiding them names the map page', () => {
    const plain = css.replace(/\/\*[\s\S]*?\*\//g, '');
    const hiding = [...plain.matchAll(/([^{}]+)\{\s*(?:scrollbar-width: none|display: none);?\s*\}/g)].filter(([, selectors]) => /scrollbar/.test(selectors) || /data-map-open/.test(selectors));
    expect(hiding.length).toBeGreaterThan(0);
    for (const [, selectors] of hiding) {
      for (const selector of selectors.split(',')) expect(selector.trim()).toMatch(/^:root\[data-map-open\]/);
    }
  });

  it('stays in the base layer, after the site’s own scrollbar', () => {
    const base = css.indexOf('@layer base');
    const ownBar = css.indexOf('::-webkit-scrollbar {\n    width: 8px;');
    const touch = css.indexOf(touchRule());
    expect(base).toBeGreaterThan(-1);
    expect(ownBar).toBeGreaterThan(base);
    expect(touch).toBeGreaterThan(ownBar);
    expect(touch).toBeLessThan(css.indexOf('} /* end @layer base */'));
  });
});
