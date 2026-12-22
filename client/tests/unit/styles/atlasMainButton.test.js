// @vitest-environment node
import fs from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';

// 21 Dec 2026, the user's pick from the button colour lab, "the number 2 button": the main
// button (btn-atlas, and btn-poster on an atlas page) burgundy with one thin line of muted gold,
// as the navy pills', and no ring inside its edge ("i hate all the buttons with the inner ring")
const css = fs.readFileSync(path.resolve(process.cwd(), 'src/styles/index.css'), 'utf8');

function mainRule() {
  const at = css.indexOf('@utility btn-atlas {');
  expect(at, 'the main button’s utility').toBeGreaterThan(-1);
  let depth = 0;
  for (let i = css.indexOf('{', at); i < css.length; i += 1) {
    if (css[i] === '{') depth += 1;
    if (css[i] === '}') depth -= 1;
    if (depth === 0) return css.slice(at, i + 1);
  }
  throw new Error('unclosed rule');
}

describe('the atlas look’s main button', () => {
  it('is a burgundy pill with one thin muted gold edge and cream lettering', () => {
    const rule = mainRule();
    expect(rule).toContain('border: 1px solid var(--atlas-gold-muted);');
    expect(rule).toContain('border-radius: 999px;');
    expect(rule).toContain(
      'background-image: linear-gradient(var(--atlas-red-top), var(--atlas-red) 65%, var(--atlas-red-deep));'
    );
    expect(rule).toContain('color: var(--atlas-cream);');
  });

  it('has no ring inside its edge, only its shadow', () => {
    const rule = mainRule();
    expect(rule).not.toContain('inset');
    expect(rule).not.toContain('--atlas-ring');
    expect(rule).toContain('box-shadow: 0 5px 14px var(--atlas-shadow);');
  });

  // 21 Dec 2026, the user's wish: "buttons in a row or group should be uniform anywhere" (the
  // photo album's "Play my world" was 15.2px beside "Slideshows" at 13.7px)
  it('draws its lettering a tenth under --btn-size, as the quiet and delete buttons do, 1.125rem with none', () => {
    const size = 'font-size: calc(var(--btn-size, 1.25rem) * 0.9);';
    expect(mainRule()).toContain(size);
    const start = css.indexOf('@utility atlas-paperwork {');
    const block = css.slice(start, css.indexOf('\n}', start));
    for (const kind of ['.btn-paper', '.btn-danger']) {
      const at = block.indexOf(`& ${kind}:not(.poster-look *) {`);
      expect(block.slice(at, block.indexOf('}', at)), kind).toContain(size);
    }
  });

  it('is what an atlas page draws its btn-poster as', () => {
    expect(css).toMatch(/& \.btn-poster:not\(\.poster-look \*\) \{\s*@apply btn-atlas;/);
  });

  it('uses only the atlas tokens, so Black and white greys it', () => {
    expect(mainRule()).not.toMatch(/#[0-9a-f]{3,8}\b|rgb\(|hsl\(/i);
  });
});

// 22 Dec 2026, the user's report: the month page's current month still wore the old ring. Its
// copies in other stylesheets take the same thin edge and no ring.
function ruleIn(file, selector) {
  const text = fs.readFileSync(path.resolve(process.cwd(), file), 'utf8');
  const at = text.indexOf(`${selector} {`);
  expect(at, `${selector} in ${file}`).toBeGreaterThan(-1);
  return text.slice(at, text.indexOf('\n}', at));
}

describe('the main button’s copies', () => {
  it.each([
    ['src/styles/countryGuide.css', '.guide-ribbon'],
    ['src/styles/home.css', '[data-home-page] .cta'],
  ])('%s %s has the thin muted gold edge and no ring inside it', (file, selector) => {
    const rule = ruleIn(file, selector);
    expect(rule).toContain('border: 1px solid var(--atlas-gold-muted);');
    expect(rule).not.toContain('inset');
    expect(rule).not.toContain('--atlas-ring');
  });
});
