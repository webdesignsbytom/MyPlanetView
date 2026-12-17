import { test, expect } from './fixtures.js';

// The Wonders page (15 Dec 2026, the user's wishes: "a page with a list of the wonders you have
// seen. The model as the main image. Some information about it. Then your photos", a page
// outside the map linked from the passport page, a scrapbook page each on one of four cards under
// an album's cover ("fine quality card pages ... random art work, stuck in images"), sorted by
// date, name or country, and the rest in a grey grid at the bottom, fetched only as it's scrolled
// to). The seed's test-user map has 25 stamps (src/dev/mock/seed.js).

const entries = (page) => page.locator('[data-wonder-entry]');
const entry = (page, name) => entries(page).filter({ has: page.getByRole('heading', { level: 3, name, exact: true }) });
const SHEET = /\/wonders-\d+\.(avif|webp)/;
// The page's first pages drawn: on the dev server its code (the models' list, the world's outlines,
// the posters') comes as many files, which took 7.6 s alone and past 10 with four tests at once
const OPENED = { timeout: 30_000 };

test.describe('The Wonders page', () => {
  test('opens from the passport page, a scrapbook page for every landmark seen, in the order first seen', { tag: '@phone' }, async ({ page }) => {
    const sheets = [];
    page.on('request', (request) => {
      if (SHEET.test(request.url())) sheets.push(request.url());
    });
    await page.goto('/maps/map-home/passport');
    await page.locator('[data-wonders-link]').click();
    await expect(page).toHaveURL(/\/maps\/map-home\/wonders$/);
    await expect(page.getByRole('heading', { level: 1, name: 'Wonders' })).toBeVisible();
    // An album's cover, the first wonders' models stuck on it
    await expect(page.locator('[data-wonders-cover] h1')).toHaveText('Wonders');
    await expect(page.locator('[data-wonders-cover] [data-cover-model]').first()).toBeVisible();
    await expect(page.locator('[data-wonders-count]')).toHaveText('25 of 1,366 seen');
    await expect(entries(page)).toHaveCount(25, OPENED);

    // The oldest first: the Statue of Liberty, ticked on the couple's first trip in 2014
    await expect(entries(page).first().getByRole('heading', { level: 3 })).toHaveText('Statue of Liberty');
    const first = entries(page).first();
    await expect(first.locator('[data-wonder-seen]')).toContainText('United States');
    await expect(first.locator('[data-wonder-seen]')).toContainText('Been here');
    await expect(first.locator('[data-wonder-seen]')).toContainText('21 Jun 2014');
    await expect(first.locator('[data-wonder-prints="none"]')).toBeVisible();

    // Four cards, never the same twice in a row
    const papers = await entries(page).evaluateAll((pages) => pages.map((p) => p.getAttribute('data-wonder-paper')));
    expect(new Set(papers)).toEqual(new Set(['kraft', 'chalk', 'corners', 'postcard']));
    for (let i = 1; i < papers.length; i += 1) expect(papers[i]).not.toBe(papers[i - 1]);

    // What's stuck on a card stays on it, on a phone too: the postmark's wavy lines, the map scrap
    await first.scrollIntoViewIfNeeded();
    const card = await first.boundingBox();
    for (const piece of [first.locator('[data-postmark]'), first.locator('[data-map-scrap]')]) {
      const box = await piece.boundingBox();
      expect(box.x + box.width).toBeLessThanOrEqual(card.x + card.width + 1);
      expect(box.x).toBeGreaterThanOrEqual(card.x - 1);
    }

    // No grey sheet is fetched until the grid is scrolled to
    expect(sheets).toEqual([]);
  });

  // 17 Dec 2026, the user's report: a small place drawn big from the whole map's outlines is a
  // jagged polygon (Bali in the celebration). A big country keeps its usual outline.
  test('a small place’s map scrap is its detailed outline, once its card nears the screen', async ({ page }) => {
    await page.goto('/maps/map-home/wonders');
    await expect(entries(page)).toHaveCount(25, OPENED);
    // The first card's, the United States: big
    await expect(entries(page).first().locator('[data-map-scrap="US"]')).toHaveAttribute('data-outline-detail', 'usual');
    // Ireland's, Portugal's, Greece's or the Netherlands' further down
    const small = page.locator('[data-map-scrap="IE"], [data-map-scrap="PT"], [data-map-scrap="GR"], [data-map-scrap="NL"]').last();
    await small.scrollIntoViewIfNeeded();
    await expect(small).toHaveAttribute('data-outline-detail', 'detailed');
  });

  test('a wonder’s page has its model, its facts, the moments there, its stamp and its photos', async ({ page }) => {
    await page.goto('/maps/map-home/wonders');
    await expect(entries(page)).toHaveCount(25, OPENED);
    const eiffel = entry(page, 'Eiffel Tower');
    await eiffel.scrollIntoViewIfNeeded();
    await expect(eiffel.locator('[data-wonder-model]')).toHaveAttribute('data-wonder-model', 'eiffel-tower');
    await expect(eiffel.locator('[data-wonder-seen]')).toContainText('France');
    await expect(eiffel.locator('[data-wonder-seen]')).toContainText('First seen');
    await expect(eiffel.locator('[data-wonder-seen]')).toContainText('12 Apr 2019');
    await expect(eiffel).toContainText('The Eiffel Tower is a lattice tower');
    await expect(eiffel.locator('[data-wonder-moments]')).toContainText('Got engaged at the Eiffel Tower, 12 Apr 2019');
    await expect(eiffel.locator('[data-wonder-stamp] svg')).toBeVisible();
    await expect(eiffel.locator('.scrap-ring')).toHaveCount(3);
    // A scrap of France's map with a pin, its stamp and postmark
    await expect(eiffel.locator('[data-map-scrap="FR"] [data-map-scrap-pin]')).toBeAttached();
    await expect(eiffel.locator('[data-postmark] textPath')).toHaveText('FRANCE');

    // Its photo as a print, opened full screen
    const print = eiffel.locator('[data-wonder-print]').first();
    await expect(print).toBeVisible();
    await print.click();
    const viewer = page.getByRole('dialog');
    await expect(viewer).toBeVisible();
    // Escape is listened for from the moment focus is in the dialog (useModalA11y does both in
    // one effect, just after the dialog is drawn): pressed before that, CI saw it missed
    await expect.poll(() => viewer.evaluate((el) => el.contains(document.activeElement))).toBe(true);
    await page.keyboard.press('Escape');
    await expect(viewer).toBeHidden();
  });

  test('sorts the pages by name or by country', async ({ page }) => {
    await page.goto('/maps/map-home/wonders');
    await expect(entries(page)).toHaveCount(25, OPENED);
    const names = () => entries(page).locator('h3').allTextContents();
    await page.getByLabel('Sort by').selectOption('name');
    const byName = await names();
    expect(byName).toEqual([...byName].sort((a, b) => a.localeCompare(b, 'en', { sensitivity: 'base' })));
    await page.getByLabel('Sort by').selectOption('country');
    await expect(entries(page).first()).toContainText('Austria');
  });

  test('the landmarks still to see are a grey grid, its sheets fetched only as it’s scrolled to', async ({ page }) => {
    const sheets = [];
    page.on('request', (request) => {
      if (SHEET.test(request.url())) sheets.push(request.url());
    });
    await page.goto('/maps/map-home/wonders');
    await expect(entries(page)).toHaveCount(25, OPENED);
    await expect(page.locator('[data-wonder-tile]')).toHaveCount(1366 - 25);
    await expect(page.getByRole('heading', { level: 2, name: 'Still to see (1,341)' })).toBeVisible();
    expect(sheets).toEqual([]);

    // The grid's start: the first sheet, and only what's near
    await page.locator('[data-wonder-tile]').first().scrollIntoViewIfNeeded();
    await expect(page.locator('[data-wonder-tile][data-ready]').first()).toBeVisible();
    await expect.poll(() => sheets.length).toBeGreaterThan(0);
    expect(sheets.every((url) => /\/wonders-1\./.test(url))).toBe(true);
    // A landmark with no model yet is an empty slot
    await expect(page.locator('.wonder-tile-empty').first()).toBeAttached();
  });

  test('your own map’s wonders are at /wonders', async ({ page }) => {
    await page.goto('/wonders');
    await expect(page.getByRole('heading', { level: 1, name: 'Wonders' })).toBeVisible();
    await expect(entries(page)).toHaveCount(25, OPENED);
    await expect(page.locator('[data-wonders-passport-link]')).toHaveAttribute('href', '/maps/map-home/passport');
  });
});
