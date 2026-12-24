import { test, expect, HOME_MAP } from './fixtures.js';

// The scrapbook page (15 Dec 2026, the user's wishes: "a page with a list of the wonders you have
// seen. The model as the main image. Some information about it. Then your photos", a page
// outside the map linked from the passport page, a scrapbook page each on one of four cards under
// an album's cover ("fine quality card pages ... random art work, stuck in images"), sorted by
// date, name or country, and the rest in a grey grid at the bottom, fetched only as it's scrolled
// to). Since 24 Dec 2026 (the user's wish: 120 full pages were "huge, slow to load and hard to
// navigate") the pages are little cards, searched, a card opening its page in their place to turn
// through with Previous and Next. Tests run with reduced motion: a page changes at once. The
// seed's test-user map has 25 stamps (src/dev/mock/seed.js).

const cards = (page) => page.locator('[data-scrapbook-card]');
// A card by its landmark's whole name
const exactly = (words) => new RegExp(`^${words.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}$`);
const card = (page, name) => cards(page).filter({ has: page.locator('.scrap-card-name', { hasText: exactly(name) }) });
const opened = (page) => page.locator('[data-sight-entry]');
const at = (page) => page.locator('[data-scrapbook-at]');
const SHEET = /\/scrapbook-\d+\.(avif|webp)/;
// The page's first cards drawn: on the dev server its code (the models' list, the world's outlines,
// the posters') comes as many files, which took 7.6 s alone and past 10 with four tests at once
const OPENED = { timeout: 30_000 };

test.describe('The scrapbook page', () => {
  test('opens from the passport page, a little card for every landmark seen, in the order first seen', { tag: '@phone' }, async ({ page }) => {
    const sheets = [];
    page.on('request', (request) => {
      if (SHEET.test(request.url())) sheets.push(request.url());
    });
    await page.goto('/maps/map-home/passport');
    await page.locator('[data-scrapbook-link]').click();
    await expect(page).toHaveURL(/\/maps\/map-home\/scrapbook$/);
    await expect(page.getByRole('heading', { level: 1, name: 'Scrapbook' })).toBeVisible();
    // An album's cover, the first sights' models stuck on it
    await expect(page.locator('[data-scrapbook-cover] h1')).toHaveText('Scrapbook');
    await expect(page.locator('[data-scrapbook-cover] [data-cover-model]').first()).toBeVisible();
    await expect(page.locator('[data-scrapbook-count]')).toHaveText('25 of 1,366 seen');
    await expect(cards(page)).toHaveCount(25, OPENED);
    await expect(page.getByRole('heading', { level: 2, name: 'Your pages' })).toBeVisible();
    // No page drawn till a card is opened
    await expect(opened(page)).toHaveCount(0);

    // The oldest first: the Statue of Liberty, ticked on the couple's first trip in 2014
    const first = cards(page).first();
    await expect(first.locator('.scrap-card-name')).toHaveText('Statue of Liberty');
    await expect(first.locator('.scrap-card-meta')).toHaveText('United States · 21 Jun 2014');
    await expect(first.locator('.scrap-card-photos')).toHaveText('Been here');
    // Every card on the screen's width, on a phone too
    const width = page.viewportSize().width;
    for (const box of await cards(page).evaluateAll((all) => all.map((c) => c.getBoundingClientRect().right))) expect(box).toBeLessThanOrEqual(width);

    // No grey sheet is fetched until the grid is scrolled to
    expect(sheets).toEqual([]);
  });

  test('a card opens its page in their place, Previous and Next turn through the rest, and back goes to the cards', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/maps/map-home/scrapbook');
    await expect(cards(page)).toHaveCount(25, OPENED);
    await cards(page).first().click();
    await expect(page).toHaveURL(/\/maps\/map-home\/scrapbook$/);
    await expect(opened(page)).toHaveCount(1);
    await expect(cards(page)).toHaveCount(0);
    await expect(page.locator('[data-sight-tile]')).toHaveCount(0);
    await expect(at(page)).toHaveText('Page 1 of 25: Statue of Liberty');
    const first = opened(page);
    await expect(first.getByRole('heading', { level: 3 })).toHaveText('Statue of Liberty');
    await expect(first.locator('[data-sight-seen]')).toContainText('United States');
    await expect(first.locator('[data-sight-seen]')).toContainText('Been here');
    await expect(first.locator('[data-sight-seen]')).toContainText('21 Jun 2014');
    await expect(first.locator('[data-sight-prints="none"]')).toBeVisible();

    // What's stuck on a page stays on it, on a phone too: the postmark's wavy lines, the map scrap
    const box = await first.boundingBox();
    for (const piece of [first.locator('[data-postmark]'), first.locator('[data-map-scrap]')]) {
      const pieceBox = await piece.boundingBox();
      expect(pieceBox.x + pieceBox.width).toBeLessThanOrEqual(box.x + box.width + 1);
      expect(pieceBox.x).toBeGreaterThanOrEqual(box.x - 1);
    }

    // Turning through: four cards, never the same twice in a row
    const previous = page.getByRole('navigation', { name: 'Scrapbook pages' }).getByRole('button', { name: 'Previous page' });
    const next = page.getByRole('navigation', { name: 'Scrapbook pages' }).getByRole('button', { name: 'Next page' });
    await expect(previous).toBeDisabled();
    const papers = [await opened(page).getAttribute('data-sight-paper')];
    for (let i = 2; i <= 6; i += 1) {
      await next.click();
      await expect(at(page)).toHaveText(new RegExp(`^Page ${i} of 25: `));
      await expect(opened(page)).toHaveCount(1);
      papers.push(await opened(page).getAttribute('data-sight-paper'));
    }
    for (const paper of papers) expect(['kraft', 'chalk', 'corners', 'postcard']).toContain(paper);
    for (let i = 1; i < papers.length; i += 1) expect(papers[i]).not.toBe(papers[i - 1]);
    // The arrow keys too
    await page.keyboard.press('ArrowLeft');
    await expect(at(page)).toHaveText(/^Page 5 of 25: /);
    // The foot's buttons, and back to the cards there, the last page's card focused
    const name = (await at(page).textContent()).replace(/^Page 5 of 25: /, '');
    await page.getByRole('button', { name: 'Back to all pages' }).last().click();
    await expect(cards(page)).toHaveCount(25);
    await expect(opened(page)).toHaveCount(0);
    await expect(card(page, name)).toBeFocused();
  });

  // 24 Dec 2026, the user's wish: "a search bar at the top to help find the card they want"
  test('the search finds a card by its landmark or its country, and Next turns through only those', async ({ page }) => {
    await page.goto('/maps/map-home/scrapbook');
    await expect(cards(page)).toHaveCount(25, OPENED);
    const search = page.getByLabel('Search your pages');
    await search.fill('france');
    await expect(page.locator('[data-scrapbook-found]')).toHaveText(/^\d+ of 25 pages$/);
    const found = await cards(page).count();
    expect(found).toBeGreaterThan(0);
    expect(found).toBeLessThan(25);
    for (const meta of await cards(page).locator('.scrap-card-meta').allTextContents()) expect(meta).toMatch(/^France · /);
    await cards(page).first().click();
    await expect(at(page)).toHaveText(new RegExp(`^Page 1 of ${found}: `));
    await page.getByRole('button', { name: 'Back to all pages' }).first().click();
    await expect(search).toHaveValue('france');

    await search.fill('eiffel');
    await expect(cards(page)).toHaveCount(1);
    await search.fill('atlantis');
    await expect(cards(page)).toHaveCount(0);
    await expect(page.locator('[data-scrapbook-found]')).toHaveText('No pages match “atlantis”.');
  });

  // 17 Dec 2026, the user's report: a small place drawn big from the whole map's outlines is a
  // jagged polygon (Bali in the celebration). A big country keeps its usual outline.
  test('a small place’s map scrap is its detailed outline, a big country’s its usual one', async ({ page }) => {
    await page.goto('/maps/map-home/scrapbook');
    await expect(cards(page)).toHaveCount(25, OPENED);
    // The first card's, the United States: big
    await cards(page).first().click();
    await expect(opened(page).locator('[data-map-scrap="US"]')).toHaveAttribute('data-outline-detail', 'usual');
    await page.getByRole('button', { name: 'Back to all pages' }).first().click();
    // Ireland's, Portugal's, Greece's or the Netherlands'
    await cards(page).filter({ hasText: /Ireland|Portugal|Greece|Netherlands/ }).last().click();
    await expect(opened(page).locator('[data-map-scrap="IE"], [data-map-scrap="PT"], [data-map-scrap="GR"], [data-map-scrap="NL"]')).toHaveAttribute('data-outline-detail', 'detailed');
  });

  test('a sight’s page has its model, its facts, the moments there, its stamp and its photos', async ({ page }) => {
    await page.goto('/maps/map-home/scrapbook');
    await expect(cards(page)).toHaveCount(25, OPENED);
    await card(page, 'Eiffel Tower').click();
    const eiffel = opened(page);
    await expect(eiffel.getByRole('heading', { level: 3 })).toHaveText('Eiffel Tower');
    await expect(eiffel.locator('[data-sight-model]')).toHaveAttribute('data-sight-model', 'eiffel-tower');
    await expect(eiffel.locator('[data-sight-seen]')).toContainText('France');
    await expect(eiffel.locator('[data-sight-seen]')).toContainText('First seen');
    await expect(eiffel.locator('[data-sight-seen]')).toContainText('12 Apr 2019');
    await expect(eiffel).toContainText('The Eiffel Tower is a lattice tower');
    await expect(eiffel.locator('[data-sight-moments]')).toContainText('Got engaged at the Eiffel Tower, 12 Apr 2019');
    await expect(eiffel.locator('[data-sight-stamp] svg')).toBeVisible();
    await expect(eiffel.locator('.scrap-ring')).toHaveCount(3);
    // A scrap of France's map with a pin, its stamp and postmark
    await expect(eiffel.locator('[data-map-scrap="FR"] [data-map-scrap-pin]')).toBeAttached();
    await expect(eiffel.locator('[data-postmark] textPath')).toHaveText('FRANCE');

    // Its photo as a print, opened full screen; the arrow keys are the viewer's, not the scrapbook's
    const print = eiffel.locator('[data-sight-print]').first();
    await expect(print).toBeVisible();
    const pageAt = await at(page).textContent();
    await print.click();
    const viewer = page.getByRole('dialog');
    await expect(viewer).toBeVisible();
    // Escape is listened for from the moment focus is in the dialog (useModalA11y does both in
    // one effect, just after the dialog is drawn): pressed before that, CI saw it missed
    await expect.poll(() => viewer.evaluate((el) => el.contains(document.activeElement))).toBe(true);
    await page.keyboard.press('ArrowRight');
    await page.keyboard.press('Escape');
    await expect(viewer).toBeHidden();
    await expect(at(page)).toHaveText(pageAt);
  });

  test('sorts the cards by name or by country', async ({ page }) => {
    await page.goto('/maps/map-home/scrapbook');
    await expect(cards(page)).toHaveCount(25, OPENED);
    const names = () => cards(page).locator('.scrap-card-name').allTextContents();
    await page.getByLabel('Sort by').selectOption('name');
    const byName = await names();
    expect(byName).toEqual([...byName].sort((a, b) => a.localeCompare(b, 'en', { sensitivity: 'base' })));
    await page.getByLabel('Sort by').selectOption('country');
    await expect(cards(page).first()).toContainText('Austria');
  });

  test('the landmarks still to see are a grey grid, its sheets fetched only as it’s scrolled to', async ({ page }) => {
    const sheets = [];
    page.on('request', (request) => {
      if (SHEET.test(request.url())) sheets.push(request.url());
    });
    await page.goto('/maps/map-home/scrapbook');
    await expect(cards(page)).toHaveCount(25, OPENED);
    await expect(page.locator('[data-sight-tile]')).toHaveCount(1366 - 25);
    await expect(page.getByRole('heading', { level: 2, name: 'Still to see (1,341)' })).toBeVisible();
    expect(sheets).toEqual([]);

    // The grid's start: the first sheet, and only what's near
    await page.locator('[data-sight-tile]').first().scrollIntoViewIfNeeded();
    await expect(page.locator('[data-sight-tile][data-ready]').first()).toBeVisible();
    await expect.poll(() => sheets.length).toBeGreaterThan(0);
    expect(sheets.every((url) => /\/scrapbook-1\./.test(url))).toBe(true);
    // A landmark with no model yet is an empty slot
    await expect(page.locator('.scrap-tile-empty').first()).toBeAttached();
  });

  test('your own map’s sights are at /scrapbook, the site bar’s “Scrapbook”', async ({ page }) => {
    await page.goto('/');
    await page.getByRole('navigation', { name: 'Main' }).getByRole('link', { name: 'Scrapbook', exact: true }).click();
    await expect(page).toHaveURL(/\/scrapbook$/);
    await expect(page.getByRole('heading', { level: 1, name: 'Scrapbook' })).toBeVisible();
    await expect(cards(page)).toHaveCount(25, OPENED);
    await expect(page.locator('[data-scrapbook-passport-link]')).toHaveAttribute('href', '/maps/map-home/passport');
  });

  // 24 Dec 2026, the user's wish: another map's scrapbook without going back to the map
  test('“Switch scrapbook” on the cover opens another map’s, in place at /scrapbook, at its own address on a map’s', async ({ page }) => {
    await page.goto('/scrapbook');
    await expect(cards(page)).toHaveCount(25, OPENED);
    const picker = page.locator('[data-scrapbook-cover]').getByRole('combobox', { name: 'Switch scrapbook' });
    await expect(picker).toHaveValue('map-home');
    await expect(picker.locator('optgroup[label="Your maps"] option')).toHaveText([HOME_MAP]);
    await picker.selectOption('map-morgans');
    await expect(page.getByText('Every landmark seen on The Morgans, a page each with its photos.')).toBeVisible();
    await expect(page).toHaveURL(/\/scrapbook$/);

    await page.goto('/maps/map-home/scrapbook');
    await expect(cards(page)).toHaveCount(25, OPENED);
    await page.locator('[data-scrapbook-cover]').getByRole('combobox', { name: 'Switch scrapbook' }).selectOption('map-morgans');
    await expect(page).toHaveURL(/\/maps\/map-morgans\/scrapbook$/);
    await expect(page.getByText('Every landmark seen on The Morgans, a page each with its photos.')).toBeVisible();
  });
});
