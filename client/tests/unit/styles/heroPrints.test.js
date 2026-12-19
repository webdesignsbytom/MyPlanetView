// @vitest-environment node
import fs from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';

// 19 Dec 2026, the user's wish: "The white border on the hero images on phones needs to be
// thinner. On all pages"
const css = fs.readFileSync(path.resolve(process.cwd(), 'src/styles/prints.css'), 'utf8');
const index = fs.readFileSync(path.resolve(process.cwd(), 'src/styles/index.css'), 'utf8');

function block(start) {
  let depth = 0;
  for (let i = css.indexOf('{', start); i < css.length; i += 1) {
    if (css[i] === '{') depth += 1;
    if (css[i] === '}') depth -= 1;
    if (depth === 0) return css.slice(start, i + 1);
  }
  throw new Error('unclosed rule');
}

const px = (rule, property) => Number(rule.match(new RegExp(`(?:^|[\\s;{])${property}:\\s*(\\d+)px`))?.[1]);

describe('the hero prints’ white edge', () => {
  const plain = block(css.indexOf('.deckle-print {'));
  const phone = block(css.lastIndexOf('@media', css.indexOf('.deckle-print.deckle-print-hero')));

  it('is thinner on a phone, its scallops smaller with it', () => {
    expect(phone).toContain('.deckle-print.deckle-print-hero');
    expect(px(phone, 'padding')).toBeLessThan(px(plain, 'padding'));
    expect(px(phone, 'padding')).toBeLessThanOrEqual(px(plain, 'padding') / 2);
    expect(px(phone, '--bump')).toBeLessThan(px(plain, '--bump'));
    // the scallops' notches never cut through to the photo
    expect(px(phone, '--bump-depth')).toBeLessThan(px(phone, 'padding'));
  });

  it('on a phone as the phone: variant has it, held either way', () => {
    const variant = index.match(/@custom-variant phone \{\s*@media ([^{]+)\{/)[1].trim();
    expect(phone.startsWith(`@media ${variant}`)).toBe(true);
  });
});
