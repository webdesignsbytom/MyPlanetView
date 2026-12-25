import { describe, expect, it } from 'vitest';
import { globSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { UNDER_HERO_WIDTH } from '@/components/common/PrintsHero';
import { PRICING_CONTENT_WIDTH } from '@/pages/pricing/PricingPage';

const SRC = resolve(import.meta.dirname, '../../../../src');
const source = (file) => readFileSync(resolve(SRC, file), 'utf8');

// 25 Dec 2026, the user: "on lg to xl screen sizes we need the home page content to take up all
// the space available", "add just a little more x padding", then "all the other pages need to match
// these width changes to the main content on the home page. not the maps page obviously"
describe('every page’s main content from lg to xl', () => {
  it('takes all the page’s width but 2rem a side, then three quarters from xl', () => {
    expect(UNDER_HERO_WIDTH).toBe('w-full justify-self-center lg:w-[calc(100%-4rem)] xl:w-3/4');
  });

  it('is the same on the account page, the Pricing page (narrower from xl) and the daily landmark’s', () => {
    expect(source('pages/account/AccountPage.jsx')).toContain("const ACCOUNT_WIDTH = 'w-full justify-self-center lg:w-[calc(100%-4rem)] xl:w-3/4';");
    expect(PRICING_CONTENT_WIDTH).toBe('w-full justify-self-center lg:w-[calc(100%-4rem)] xl:w-[88%] 2xl:w-4/5');
    expect(source('pages/daily/DailyLandmarkPage.jsx')).toContain('grid w-full max-w-6xl justify-self-center lg:w-[calc(100%-4rem)]');
  });

  it('is the same for the bucket list’s cards, none three quarters from lg any more', () => {
    const cards = globSync('components/bucketList/**/*.jsx', { cwd: SRC }).filter((file) => source(file).includes('xl:w-3/4'));
    expect(cards.length).toBeGreaterThanOrEqual(17);
    for (const file of cards) expect(source(file), file).toContain('lg:w-[calc(100%-4rem)] xl:w-3/4');
    for (const file of globSync('{components,pages}/**/*.jsx', { cwd: SRC }).filter((name) => !/(^|\/)dev\/|Lab|designLab/.test(name.replace(/\\/g, '/')))) {
      expect(source(file), file).not.toContain('lg:w-3/4');
    }
  });
});
