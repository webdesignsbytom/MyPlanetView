// @vitest-environment node
import fs from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';

// 15 Dec 2026, the user's wishes: a delete button's ring was wider than an edit's beside it
// ("it should be thinner and match"), and its red a little darker, everywhere on the site
const css = fs.readFileSync(path.resolve(process.cwd(), 'src/styles/index.css'), 'utf8');

function atlasRule(selector) {
  const start = css.indexOf('@utility atlas-paperwork {');
  expect(start).toBeGreaterThan(-1);
  const block = css.slice(start, css.indexOf('\n}', start));
  const at = block.indexOf(`& ${selector}:not(.poster-look *) {`);
  expect(at, selector).toBeGreaterThan(-1);
  return block.slice(at, block.indexOf('}', at) + 1);
}

const contrast = (hex) => {
  const [r, g, b] = [1, 3, 5]
    .map((i) => parseInt(hex.slice(i, i + 2), 16) / 255)
    .map((v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
  return 1.05 / (0.2126 * r + 0.7152 * g + 0.0722 * b + 0.05);
};

describe('the delete button', () => {
  it('wears the quiet button’s thin muted gold ring on the atlas look', () => {
    const ring = 'border: 1px solid var(--atlas-gold-muted);';
    expect(atlasRule('.btn-danger')).toContain(ring);
    expect(atlasRule('.btn-paper')).toContain(ring);
    expect(atlasRule('.btn-danger')).toContain('border-radius: 999px;');
  });

  // 15 Dec 2026, the user's wish: a red Cancel beside a navy Create, "the same text size"
  it('draws its lettering the quiet button’s size on the atlas look', () => {
    const size = 'font-size: calc(var(--btn-size, 1.25rem) * 0.9);';
    expect(atlasRule('.btn-danger')).toContain(size);
    expect(atlasRule('.btn-paper')).toContain(size);
  });

  it('is a darker red than it was, its white lettering well above AA', () => {
    const red = css.match(/:root \{[\s\S]*?--danger-red: (#[0-9a-f]{6});/i)[1].toLowerCase();
    expect(red).not.toBe('#d10f0f');
    expect(contrast(red)).toBeGreaterThan(contrast('#d10f0f'));
    expect(contrast(red)).toBeGreaterThanOrEqual(7);
    // Still a red: far more red than green or blue
    const [r, g, b] = [1, 3, 5].map((i) => parseInt(red.slice(i, i + 2), 16));
    expect(r).toBeGreaterThan(150);
    expect(Math.max(g, b)).toBeLessThan(40);
  });
});
