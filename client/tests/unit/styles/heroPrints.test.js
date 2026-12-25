// @vitest-environment node
import fs from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';

// 19 Dec 2026, the user's wish: "The white border on the hero images on phones needs to be
// thinner. On all pages"
const css = fs.readFileSync(path.resolve(process.cwd(), 'src/styles/prints.css'), 'utf8');
const index = fs.readFileSync(path.resolve(process.cwd(), 'src/styles/index.css'), 'utf8');

const faq = fs.readFileSync(path.resolve(process.cwd(), 'src/styles/faq.css'), 'utf8');

function block(start, source = css) {
  let depth = 0;
  for (let i = source.indexOf('{', start); i < source.length; i += 1) {
    if (source[i] === '{') depth += 1;
    if (source[i] === '}') depth -= 1;
    if (depth === 0) return source.slice(start, i + 1);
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

  // 25 Dec 2026, the user: "on lg to xl screen on all pages excluding the map page. i need a tiny
  // bit less padding on the white border around images"
  it('is a little thinner from lg to xl, not on the map page’s old prints', () => {
    const start = css.indexOf('@media (min-width: 64rem) and (max-width: 79.99rem)');
    expect(start).toBeGreaterThan(-1);
    const lg = block(start);
    expect(lg).toContain('.deckle-print:not(.deckle-print-aged)');
    expect(px(lg, 'padding')).toBe(11);
    expect(px(lg, 'padding')).toBeLessThan(px(plain, 'padding'));
    // the scallops' notches still clear of the photo
    expect(px(plain, '--bump-depth')).toBeLessThan(px(lg, 'padding'));
    // The phone's thinner edge comes after it, so it still wins where both match (a short screen)
    expect(css.indexOf('@media (max-width: 767.98px)')).toBeGreaterThan(start);
  });

  // 25 Dec 2026, the user: "on lg and bigger screen sizes make the images a little bigger so we
  // have less of the white border displayed" (the FAQ's hero)
  it('is thinner still on the FAQ’s prints from lg up, but not on a short screen', () => {
    const start = faq.indexOf('@media (min-width: 64rem) and (min-height: 500px)');
    expect(start).toBeGreaterThan(-1);
    const rule = block(start, faq);
    // its own prints only, and more specific than prints.css's lg to xl rule
    expect(rule).toContain('[data-faq-print] > .deckle-print.deckle-print-hero');
    const lg = block(css.indexOf('@media (min-width: 64rem) and (max-width: 79.99rem)'));
    expect(px(rule, 'padding')).toBeLessThan(px(lg, 'padding'));
    // the scallops' notches still clear of the picture
    expect(px(plain, '--bump-depth')).toBeLessThan(px(rule, 'padding'));
    // a short screen keeps the phone's edge, which is thinner again
    expect(px(phone, 'padding')).toBeLessThan(px(rule, 'padding'));
  });

  it('on a phone as the phone: variant has it, held either way', () => {
    const variant = index.match(/@custom-variant phone \{\s*@media ([^{]+)\{/)[1].trim();
    expect(phone.startsWith(`@media ${variant}`)).toBe(true);
  });
});
