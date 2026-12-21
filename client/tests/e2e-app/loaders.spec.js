import { test, expect } from './fixtures.js';

// 21 Dec 2026, the user's wish: the old loading spinner only ever inside a button; anywhere else,
// the photo album's loading stamp (a dashed ring turning round a stamp with the icon of what's
// loading) in a box the shape of what's coming (components/map/PanelEmptyState.jsx, `busy`;
// components/common/PageLoading.jsx on a page with nothing else yet).

// From the moment the document is parsed: every spinner drawn outside a button, and the loading
// boxes that showed, by shape
const watchLoaders = () => {
  const seen = { spinners: [], shapes: [] };
  window.__loaders = seen;
  const look = () => {
    for (const spinner of document.querySelectorAll('.animate-spin')) {
      if (!spinner.closest('button')) seen.spinners.push(spinner.parentElement?.outerHTML.slice(0, 200) ?? 'spinner');
    }
    for (const box of document.querySelectorAll('[data-panel-busy]')) {
      const shape = box.getAttribute('data-shape');
      if (!seen.shapes.includes(shape)) seen.shapes.push(shape);
    }
  };
  new MutationObserver(look).observe(document.documentElement, { childList: true, subtree: true });
  look();
};

const seenLoaders = (page) => page.evaluate(() => window.__loaders);

// Each page and the loading box it shows while its content comes: the account page's plan (a
// card), the credits and gifts (a page's card), compare's list of maps (a card)
const PAGES = [
  { path: '/account', heading: 'Your account', shape: 'card' },
  { path: '/credits', heading: 'Credits', shape: 'page' },
  { path: '/gifts', heading: 'Give a year of travel', shape: 'page' },
  { path: '/compare', heading: 'Compare two maps', shape: 'card' },
];

test.describe('Loading on the site', () => {
  for (const { path, heading, shape } of PAGES) {
    test(`${path} shows the loading stamp in its box, never a spinner outside a button`, async ({ page }) => {
      await page.addInitScript(`window.addEventListener('DOMContentLoaded', ${watchLoaders.toString()})`);
      await page.goto(path);
      await expect(page.getByRole('heading', { level: 1, name: heading })).toBeVisible({ timeout: 30_000 });
      // Everything in, its loading boxes gone
      await expect(page.locator('main [data-panel-busy]')).toHaveCount(0, { timeout: 30_000 });
      const seen = await seenLoaders(page);
      expect(seen.spinners).toEqual([]);
      expect(seen.shapes).toContain(shape);
    });
  }
});
