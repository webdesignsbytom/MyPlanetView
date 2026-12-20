// A page's hero title sized so no word is ever split across lines (src/utils/layout/heroTitle.js;
// 20 Dec 2026, the user's report: "CHALLENGES" broke as "CHALLENGE / S" on a phone).
import { describe, expect, it } from 'vitest';
import { HERO_TITLE_SIZE_CLASS, heroTitleSizes, titleEms } from '@/utils/layout/heroTitle';

describe('titleEms', () => {
  // Measured in Chrome: CHALLENGES in Gelasio bold capitals with 0.025em spacing is 7.746em wide
  it('gives a word’s width in ems from Gelasio bold’s measured letters, with its letter spacing', () => {
    expect(titleEms('Challenges', { capitals: true, tracking: 0.025 })).toBeCloseTo(7.745, 2);
    expect(titleEms('Bucket list')).toBeCloseTo(3.566, 2);
    expect(titleEms('Bucket list', { whole: true })).toBeCloseTo(5.4, 1);
  });

  it('takes the widest word, cut after hyphens, and counts an unknown letter as a wide one', () => {
    expect(titleEms('About us')).toBe(titleEms('About'));
    expect(titleEms('Well-known')).toBe(titleEms('known'));
    expect(titleEms('é')).toBe(titleEms('e'));
    expect(titleEms('Ж')).toBe(0.9);
    expect(titleEms('')).toBe(0);
  });
});

describe('heroTitleSizes', () => {
  it('gives each width its usual size or less, so the widest word fits the line whole', () => {
    const sizes = heroTitleSizes('Challenges', { sizes: { xs: 3.25, sm: 4.5, lg: 4.5, xl: 6 }, capitals: true, tracking: 0.025 });
    expect(Object.keys(sizes)).toEqual(['--hero-title-xs', '--hero-title-sm', '--hero-title-lg', '--hero-title-xl']);
    expect(sizes['--hero-title-xs']).toBe('min(3.25rem, calc((100vw - 6.5rem - 2px) / 8.05))');
    // On a 400px phone: 294px of line over 8.05 is about 36.5px, where 3.25rem (52px) split it
    expect(294 / 8.05).toBeLessThan(52);
    expect(HERO_TITLE_SIZE_CLASS).toContain('xl:text-[length:var(--hero-title-xl)]');
  });

  it('fits the whole title from the width it’s kept on one line, beside the prints from lg', () => {
    const sizes = heroTitleSizes('Bucket list', { sizes: { xs: 3.25, sm: 4.5, lg: 4.5, xl: 6 }, wholeFrom: 'sm', line: 'column' });
    const word = (titleEms('Bucket list') * 1.04).toFixed(2);
    const whole = (titleEms('Bucket list', { whole: true }) * 1.04).toFixed(2);
    expect(sizes['--hero-title-xs']).toContain(`/ ${Number(word)}`);
    expect(sizes['--hero-title-sm']).toContain(`/ ${Number(whole)}`);
    expect(sizes['--hero-title-lg']).toBe(`min(4.5rem, calc(((min(100vw - 1.5rem, 104rem) - 10rem) * 0.425) / ${Number(whole)}))`);
  });

  it('never draws a name someone wrote under its floor', () => {
    const sizes = heroTitleSizes('Supercalifragilisticexpialidocious', { sizes: { xs: 2.25, sm: 3.75, lg: 3.75, xl: 4.5 }, floor: 1.5 });
    expect(sizes['--hero-title-xs']).toMatch(/^max\(1\.5rem, min\(2\.25rem, /);
  });
});
