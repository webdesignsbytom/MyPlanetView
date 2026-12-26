import { test, expect } from './fixtures.js';

// 20 Dec 2026, the user's report: "CHALLENGES" broke as "CHALLENGE / S" on a phone; "cant have 1
// letter breaking onto a new line in any heroes on pages". Every page with a hero (PageHero,
// PrintsHero) draws its title small enough for its widest word to fit its line whole
// (utils/layout/heroTitle.js): checked word by word, at phone and tablet widths and beside the
// prints on a laptop.

const HERO_PAGES = [
  '/about',
  '/travel',
  '/travel/europe',
  '/travel/north-america',
  '/travel/south-america',
  '/pricing',
  '/faq',
  '/bucket-list',
  '/challenges',
  '/challenges/challenge-two-years',
  '/travel-showdown',
  '/passport',
];
const WIDTHS = [320, 360, 412, 639, 768, 1024];

// The words of the page's h1 that a line splits, and whether it runs past the screen
function splitWords(page) {
  return page.evaluate(() => {
    const h1 = document.querySelector('main h1');
    const split = [];
    const walker = document.createTreeWalker(h1, NodeFilter.SHOW_TEXT);
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
      for (const match of node.data.matchAll(/\S+/g)) {
        const range = document.createRange();
        range.setStart(node, match.index);
        range.setEnd(node, match.index + match[0].length);
        if (new Set([...range.getClientRects()].map((rect) => Math.round(rect.top))).size > 1) split.push(match[0]);
      }
    }
    return { split, over: h1.getBoundingClientRect().right > document.documentElement.clientWidth + 1 };
  });
}

test.describe('Hero titles', () => {
  test('never split a word, nor run past the screen, at any width', async ({ page }) => {
    test.setTimeout(160_000);
    for (const path of HERO_PAGES) {
      await page.setViewportSize({ width: 1280, height: 900 });
      await page.goto(path);
      const title = page.locator('main h1');
      await expect(title).toBeVisible();
      await expect(title).not.toHaveText(/^Opening/);
      for (const width of WIDTHS) {
        await page.setViewportSize({ width, height: 900 });
        // Until the page has laid out at the new width (straight after a resize it still wore the
        // wide screen's styles: a 96px title in a 320px window), and in its own face
        await page.waitForFunction((w) => document.documentElement.clientWidth <= w && matchMedia(`(max-width: ${w}px)`).matches, width);
        await page.evaluate(() => document.fonts.ready.then(() => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)))));
        const { split, over } = await splitWords(page);
        expect(split, `${path} at ${width}px`).toEqual([]);
        expect(over, `${path} at ${width}px`).toBe(false);
      }
    }
  });
});
