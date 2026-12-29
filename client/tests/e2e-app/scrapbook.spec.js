import fs from 'node:fs/promises';
import { test, expect, HOME_MAP } from './fixtures.js';

// The scrapbook page (15 Dec 2026, the user's wishes: "a page with a list of the wonders you have
// seen. The model as the main image. Some information about it. Then your photos", a page
// outside the map linked from the passport page, a scrapbook page each on one of four cards under
// an album's cover ("fine quality card pages ... random art work, stuck in images"), sorted by
// date, name or country, and the rest in a grey grid at the bottom, fetched only as it's scrolled
// to). Since 24 Dec 2026 (the user's wish: 120 full pages were "huge, slow to load and hard to
// navigate") the pages are little cards, searched, a card opening its page in their place to turn
// through with Previous and Next. Since 24 Dec 2026 too (the user's wishes: "we have page for each
// country", "4 differnet book options where all the pages are the same style"), a country's own
// card and page come first, then its landmarks', every page in the map's book, picked on the
// first visit. Tests run with reduced motion: a page changes at once. The seed's test-user map has
// 25 stamps (src/dev/mock/seed.js) and no book chosen.

const cards = (page) => page.locator('[data-scrapbook-card]');
// A landmark's cards, and the countries'
const sightCards = (page) => page.locator('[data-scrapbook-card]:not([data-scrapbook-country])');
const countryCards = (page) => page.locator('[data-scrapbook-country]');
// A card by its landmark's whole name
const exactly = (words) => new RegExp(`^${words.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}$`);
const card = (page, name) => cards(page).filter({ has: page.locator('.scrap-card-name', { hasText: exactly(name) }) });
const opened = (page) => page.locator('[data-sight-entry]');
// The page open, a landmark's or a country's
const openPage = (page) => page.locator('[data-sight-entry], [data-country-page]');
const at = (page) => page.locator('[data-scrapbook-at]');
// The grey sheets in their own folder (houseCards/ has a scrapbook-480 picture, its module asked for wherever the viewer's advert can show)
const SHEET = /\/scrapbook\/scrapbook-\d+\.(avif|webp)/;
// The page's first cards drawn: on the dev server its code (the models' list, the world's outlines,
// the posters') comes as many files, which took 7.6 s alone and past 10 with four tests at once
const OPENED = { timeout: 30_000 };

// The scrapbook at `url`, its book picked first if it's the first visit (the Rose collage)
async function openScrapbook(page, url) {
  await page.goto(url);
  const choose = page.locator('[data-scrap-choose="collage"]');
  await choose.or(cards(page).first()).first().waitFor(OPENED);
  if (await choose.isVisible()) await choose.click();
  await expect(cards(page).first()).toBeVisible(OPENED);
}

test.describe('The scrapbook page', () => {
  test('opens from the passport page, a little card for every country and landmark seen, in the order first seen', { tag: '@phone' }, async ({ page }) => {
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
    // The first visit: the book to pick, then the cards
    await page.locator('[data-scrap-choose="collage"]').click(OPENED);
    await expect(sightCards(page)).toHaveCount(25, OPENED);
    expect(await countryCards(page).count()).toBeGreaterThan(1);
    await expect(page.getByRole('heading', { level: 2, name: 'Your pages' })).toBeVisible();
    // No page drawn till a card is opened
    await expect(openPage(page)).toHaveCount(0);

    // The passport's order, the first visited first: a country's own card, then its landmarks'
    await expect(cards(page).first()).toHaveAttribute('data-scrapbook-country', /^[A-Z]{2}/);
    const country = await cards(page).first().locator('.scrap-card-name').textContent();
    await expect(cards(page).nth(1).locator('.scrap-card-meta')).toHaveText(new RegExp(`^${country} · `));
    // The United States' card straight before its Statue of Liberty, ticked on the couple's first
    // trip there in 2014
    const ids = await cards(page).evaluateAll((all) => all.map((c) => c.getAttribute('data-scrapbook-card')));
    const liberty = ids.indexOf(await card(page, 'Statue of Liberty').getAttribute('data-scrapbook-card'));
    expect(ids[liberty - 1]).toBe('country:US');
    const first = card(page, 'Statue of Liberty');
    await expect(first.locator('.scrap-card-meta')).toHaveText('United States · 21 Jun 2014');
    await expect(first.locator('.scrap-card-photos')).toHaveText('Been here');
    // Every card on the screen's width, on a phone too
    const width = page.viewportSize().width;
    for (const box of await cards(page).evaluateAll((all) => all.map((c) => c.getBoundingClientRect().right))) expect(box).toBeLessThanOrEqual(width);

    // No grey sheet is fetched until the grid is scrolled to
    expect(sheets).toEqual([]);
  });

  test('a card opens its page in their place, Previous and Next turn through the rest, and back goes to the cards', { tag: '@phone' }, async ({ page }) => {
    await openScrapbook(page, '/maps/map-home/scrapbook');
    const total = await cards(page).count();
    await card(page, 'Statue of Liberty').click();
    await expect(page).toHaveURL(/\/maps\/map-home\/scrapbook$/);
    await expect(opened(page)).toHaveCount(1);
    await expect(cards(page)).toHaveCount(0);
    await expect(page.locator('[data-sight-tile]')).toHaveCount(0);
    await expect(at(page)).toHaveText(new RegExp(`^Page \\d+ of ${total}: Statue of Liberty$`));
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
    // The page takes the whole width, as wide as the page bar, the binder's holes punched in it
    // with no metal rings, the page's ground showing through them, on every screen (25 Dec 2026,
    // the user's wishes)
    const bar = await page.locator('.scrap-viewer-bar').first().boundingBox();
    expect(Math.abs(box.x - bar.x)).toBeLessThanOrEqual(1);
    expect(Math.abs(box.x + box.width - (bar.x + bar.width))).toBeLessThanOrEqual(1);
    await expect(first.locator('.scrap-ring-hole')).toHaveCount(3);
    await expect(first.locator('.scrap-ring-hole').first()).toBeVisible();
    await expect(first.locator('.scrap-rings svg')).toHaveCount(0);
    const [hole, ground] = await first.evaluate((el) => [
      getComputedStyle(el.querySelector('.scrap-ring-hole')).backgroundColor,
      getComputedStyle(el.closest('.atlas-page')).backgroundColor,
    ]);
    expect(hole).toBe(ground);

    // Turning through: every page in the book's paper, laid out one way then the other in turn;
    // the United States' own page before its Statue of Liberty
    const previous = page.getByRole('navigation', { name: 'Scrapbook pages' }).getByRole('button', { name: 'Previous page' });
    const next = page.getByRole('navigation', { name: 'Scrapbook pages' }).getByRole('button', { name: 'Next page' });
    await previous.click();
    await expect(at(page)).toHaveText(new RegExp(`^Page \\d+ of ${total}: United States$`));
    await expect(page.locator('[data-country-page="US"]')).toHaveAttribute('data-design', 'collage');
    // From the first page
    await page.getByRole('button', { name: 'Back to all pages' }).first().click();
    await cards(page).first().click();
    await expect(at(page)).toHaveText(new RegExp(`^Page 1 of ${total}: `));
    await expect(previous).toBeDisabled();
    const flips = [await openPage(page).getAttribute('data-flip')];
    for (let i = 2; i <= 6; i += 1) {
      await next.click();
      await expect(at(page)).toHaveText(new RegExp(`^Page ${i} of ${total}: `));
      await expect(openPage(page)).toHaveCount(1);
      flips.push(await openPage(page).getAttribute('data-flip'));
      if (await opened(page).count()) await expect(opened(page)).toHaveAttribute('data-sight-paper', 'postcard');
      else await expect(page.locator('[data-country-page]')).toHaveAttribute('data-design', 'collage');
    }
    for (let i = 1; i < flips.length; i += 1) expect(flips[i]).not.toBe(flips[i - 1]);
    // The arrow keys too
    await page.keyboard.press('ArrowLeft');
    await expect(at(page)).toHaveText(new RegExp(`^Page 5 of ${total}: `));
    // The foot's buttons, and back to the cards there, the last page's card focused
    const name = (await at(page).textContent()).replace(/^Page 5 of \d+: /, '');
    await page.getByRole('button', { name: 'Back to all pages' }).last().click();
    await expect(cards(page)).toHaveCount(total);
    await expect(openPage(page)).toHaveCount(0);
    await expect(card(page, name)).toBeFocused();
  });

  // 24 Dec 2026, the user's wish: "a search bar at the top to help find the card they want"
  test('the search finds a card by its country or landmark, and Next turns through only those', async ({ page }) => {
    await openScrapbook(page, '/maps/map-home/scrapbook');
    const total = await cards(page).count();
    const search = page.getByLabel('Search your pages');
    await search.fill('france');
    await expect(page.locator('[data-scrapbook-found]')).toHaveText(new RegExp(`^\\d+ of ${total} pages$`));
    const found = await cards(page).count();
    expect(found).toBeGreaterThan(1);
    expect(found).toBeLessThan(total);
    // France's own card first, then its landmarks'
    await expect(countryCards(page)).toHaveCount(1);
    await expect(cards(page).first()).toHaveAttribute('data-scrapbook-card', 'country:FR');
    for (const meta of await sightCards(page).locator('.scrap-card-meta').allTextContents()) expect(meta).toMatch(/^France · /);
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
    await openScrapbook(page, '/maps/map-home/scrapbook');
    // The Statue of Liberty's, in the United States: big
    await card(page, 'Statue of Liberty').click();
    await expect(opened(page).locator('[data-map-scrap="US"]')).toHaveAttribute('data-outline-detail', 'usual');
    await page.getByRole('button', { name: 'Back to all pages' }).first().click();
    // Ireland's, Portugal's, Greece's or the Netherlands'
    await sightCards(page).filter({ hasText: /Ireland|Portugal|Greece|Netherlands/ }).last().click();
    await expect(opened(page).locator('[data-map-scrap="IE"], [data-map-scrap="PT"], [data-map-scrap="GR"], [data-map-scrap="NL"]')).toHaveAttribute('data-outline-detail', 'detailed');
  });

  test('a sight’s page has its model, its facts, the moments there, its stamp and its photos', async ({ page }) => {
    await openScrapbook(page, '/maps/map-home/scrapbook');
    await card(page, 'Eiffel Tower').click();
    const eiffel = opened(page);
    await expect(eiffel.getByRole('heading', { level: 3 })).toHaveText('Eiffel Tower');
    await expect(eiffel.locator('[data-sight-model]')).toHaveAttribute('data-sight-model', 'eiffel-tower');
    await expect(eiffel.locator('[data-sight-seen]')).toContainText('France');
    await expect(eiffel.locator('[data-sight-seen]')).toContainText('First seen');
    await expect(eiffel.locator('[data-sight-seen]')).toContainText('12 Apr 2019');
    await expect(eiffel).toContainText('The Eiffel Tower is a lattice tower');
    // Only the words' credit links to Wikipedia: no "Read more on Wikipedia" (the user's wish)
    await expect(eiffel.getByText('Read more', { exact: false })).toHaveCount(0);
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

  test('a wide page wastes no room: the map scrap with its stamp under it and the photos side by side, a country’s photos big', async ({ page }) => {
    // The user: "loads of wasted space" (25 Dec 2026). Desktop only: on a phone it's one column
    await openScrapbook(page, '/maps/map-home/scrapbook');
    await card(page, 'Eiffel Tower').click();
    const eiffel = opened(page);
    await expect(eiffel.locator('[data-sight-print]').first()).toBeVisible();
    const box = (selector) => eiffel.locator(selector).first().boundingBox();
    const [keep, photos, stamp, about] = await Promise.all(['.scrap-keep-area', '.scrap-prints', '.scrap-stamp', '.scrap-about'].map(box));
    // The map scrap and the photos in one row, side by side, the stamp under the map scrap
    expect(Math.abs(photos.y - keep.y)).toBeLessThan(80);
    expect(photos.x >= keep.x + keep.width - 1 || photos.x + photos.width <= keep.x + 1).toBe(true);
    expect(stamp.y).toBeGreaterThan(keep.y + keep.height / 2);
    expect(stamp.x + stamp.width / 2).toBeGreaterThan(keep.x);
    expect(stamp.x + stamp.width / 2).toBeLessThan(keep.x + keep.width);
    // A print a good size, not a little one in a row of empty room
    const print = await eiffel.locator('.scrap-print').first().boundingBox();
    expect(print.width).toBeGreaterThan(90);
    expect(about.width).toBeGreaterThan(300);

    // A country's page: its photos big, three across at most (a rule for the landmark pages' narrow
    // column once drew them six in a row)
    await page.getByRole('button', { name: 'Back to all pages' }).first().click();
    await countryCards(page).first().click();
    const prints = page.locator('[data-country-page] .scrap-print');
    await expect(prints.first()).toBeVisible();
    const boxes = await prints.evaluateAll((els) => els.map((el) => el.getBoundingClientRect()).map(({ top, width }) => ({ top: Math.round(top / 40), width })));
    for (const { width } of boxes) expect(width).toBeGreaterThan(100);
    // (rows by height on the page, each print being tilted a little)
    const rows = new Map();
    for (const { top } of boxes) rows.set(top, (rows.get(top) || 0) + 1);
    for (const inRow of rows.values()) expect(inRow).toBeLessThanOrEqual(3);
  });

  test('a page has little things drawn and stuck round it and in its empty places, behind everything, over nothing on it', { tag: '@phone' }, async ({ page }) => {
    // The user: "all the pages need more of this fluff. not moving anything just adding more
    // little things that look pretty around the pages" (25 Dec 2026). A phone's page has room
    // along its top and bottom only
    const wide = page.viewportSize().width >= 1000;
    await openScrapbook(page, '/maps/map-home/scrapbook');
    for (const open of [() => card(page, 'Eiffel Tower').click(), () => countryCards(page).first().click()]) {
      await open();
      const sheet = openPage(page);
      await expect(sheet.locator('.scrap-print').first()).toBeVisible();
      if (wide) await expect(sheet.locator('[data-page-fluff] [data-filler]').first()).toBeAttached();
      const look = await sheet.evaluate((el) => {
        const fluff = el.querySelector('[data-page-fluff]');
        const box = el.getBoundingClientRect();
        const shown = [...fluff.querySelectorAll('.scrap-fluff-bit')].filter((bit) => getComputedStyle(bit).display !== 'none');
        const content = [...el.querySelectorAll('h3, .scrap-about, .scrap-print, .scrap-seen, .scrap-stamp, .scrap-map, .scrap-postage, .scrap-model, .cpage-notes, .cpage-dates, .cpage-poster')].map((part) => part.getBoundingClientRect());
        const overlaps = (a, b) => a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1;
        const names = shown.map((bit) => bit.getAttribute('data-doodle'));
        return {
          edges: shown.filter((bit) => bit.hasAttribute('data-spot')).length,
          behind: Boolean(fluff.compareDocumentPosition(el.querySelector('.scrap-grid, .cpage-grid')) & Node.DOCUMENT_POSITION_FOLLOWING),
          twice: names.length - new Set(names).size,
          outside: shown
            .map((bit) => bit.getBoundingClientRect())
            .filter((r) => r.left + r.width / 2 < box.left || r.left + r.width / 2 > box.right || r.top + r.height / 2 < box.top || r.top + r.height / 2 > box.bottom).length,
          over: shown
            .filter((bit) => bit.hasAttribute('data-filler'))
            .filter((bit) => content.some((rect) => overlaps(bit.getBoundingClientRect(), rect)))
            .map((bit) => bit.getAttribute('data-doodle')),
        };
      });
      expect(look.edges).toBe(wide ? 8 : 5);
      expect(look.behind).toBe(true);
      expect(look.twice).toBe(0);
      expect(look.outside).toBe(0);
      expect(look.over).toEqual([]);
      await page.getByRole('button', { name: 'Back to all pages' }).first().click();
    }
  });

  test('the page open downloads as a picture, named after it, drawn on the book’s card', { tag: '@phone' }, async ({ page }) => {
    // Drawing the page (its styles, fonts and pictures copied in) took up to 22 s on a busy machine
    test.setTimeout(120_000);
    await openScrapbook(page, '/maps/map-home/scrapbook');
    await card(page, 'Eiffel Tower').click();
    await expect(opened(page).locator('[data-sight-model]')).toBeVisible();
    const downloading = page.waitForEvent('download', { timeout: 90_000 });
    await page.getByRole('button', { name: 'Download page' }).click();
    const file = await downloading;
    expect(file.suggestedFilename()).toBe('scrapbook-eiffel-tower.png');
    const bytes = await fs.readFile(await file.path());
    expect(bytes.subarray(1, 4).toString()).toBe('PNG');
    // The card's own colour, not black (its grain, an SVG with a noise filter, once drew black)
    const middle = await page.evaluate(async (data) => {
      const picture = new Image();
      picture.src = `data:image/png;base64,${data}`;
      await picture.decode();
      const canvas = document.createElement('canvas');
      canvas.width = picture.naturalWidth;
      canvas.height = picture.naturalHeight;
      const context = canvas.getContext('2d');
      context.drawImage(picture, 0, 0);
      // Down the page's left margin, by its title: card, not tape or photos
      const [r, g, b] = context.getImageData(Math.round(canvas.width * 0.03), Math.round(canvas.height * 0.06), 1, 1).data;
      return { width: canvas.width, light: r + g + b };
    }, bytes.toString('base64'));
    expect(middle.width).toBeGreaterThanOrEqual(1000);
    expect(middle.light).toBeGreaterThan(300);
    await expect(page.getByRole('button', { name: 'Download page' })).toBeEnabled();
  });

  test('sorts the cards by name or by country, a country’s landmarks after its own card', async ({ page }) => {
    await openScrapbook(page, '/maps/map-home/scrapbook');
    const az = (list) => [...list].sort((a, b) => a.localeCompare(b, 'en', { sensitivity: 'base' }));
    await page.getByLabel('Sort by').selectOption('name');
    const countries = await countryCards(page).locator('.scrap-card-name').allTextContents();
    expect(countries).toEqual(az(countries));
    // The first country's landmarks A to Z, straight after its card
    const ids = await cards(page).evaluateAll((all) => all.map((c) => c.getAttribute('data-scrapbook-card')));
    const second = ids.findIndex((id, i) => i > 0 && id.startsWith('country:'));
    const firstNames = await cards(page).locator('.scrap-card-name').allTextContents();
    expect(firstNames.slice(1, second)).toEqual(az(firstNames.slice(1, second)));
    await page.getByLabel('Sort by').selectOption('country');
    await expect(cards(page).first()).toHaveAttribute('data-scrapbook-card', 'country:AT');
    await expect(cards(page).first()).toContainText('Austria');
  });

  test('the landmarks still to see are a grey grid, its sheets fetched only as it’s scrolled to', async ({ page }) => {
    const sheets = [];
    page.on('request', (request) => {
      if (SHEET.test(request.url())) sheets.push(request.url());
    });
    await openScrapbook(page, '/maps/map-home/scrapbook');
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
    await page.locator('[data-scrap-choose="collage"]').click(OPENED);
    await expect(sightCards(page)).toHaveCount(25, OPENED);
    await expect(page.locator('[data-scrapbook-passport-link]')).toHaveAttribute('href', '/maps/map-home/passport');
  });

  // 24 Dec 2026, the user's wish: another map's scrapbook without going back to the map
  test('“Switch scrapbook” on the cover opens another map’s, in place at /scrapbook, at its own address on a map’s', async ({ page }) => {
    await openScrapbook(page, '/scrapbook');
    const picker = page.locator('[data-scrapbook-cover]').getByRole('combobox', { name: 'Switch scrapbook' });
    await expect(picker).toHaveValue('map-home');
    await expect(picker.locator('optgroup[label="Your maps"] option')).toHaveText([HOME_MAP]);
    await picker.selectOption('map-morgans');
    await expect(page.getByText('Every country and landmark seen on The Morgans, a page each with its photos.')).toBeVisible();
    await expect(page).toHaveURL(/\/scrapbook$/);

    await openScrapbook(page, '/maps/map-home/scrapbook');
    await page.locator('[data-scrapbook-cover]').getByRole('combobox', { name: 'Switch scrapbook' }).selectOption('map-morgans');
    await expect(page).toHaveURL(/\/maps\/map-morgans\/scrapbook$/);
    await expect(page.getByText('Every country and landmark seen on The Morgans, a page each with its photos.')).toBeVisible();
  });

  // 25 Dec 2026, the user's wishes: "hate the white backgorund to these. not needed at all. also dont
  // the landmark stamps have a photo in the center like they do on the passport page"
  test('the night book’s sample stamps sit straight on its board, no paper disc, each with its landmark’s photo in its middle', async ({ page }) => {
    await page.goto('/maps/map-home/scrapbook');
    const picker = page.locator('[data-scrap-book-picker]');
    await expect(picker.getByRole('heading', { level: 2, name: 'Pick your scrapbook' })).toBeVisible(OPENED);
    const stamps = picker.locator('[data-scrap-picker-book="night"] .cpage-landmark-stamp');
    await expect(stamps.first()).toBeAttached();
    // Its photos come with their credits
    await expect(stamps.first().locator('image')).toBeAttached(OPENED);
    for (const stamp of await stamps.all()) {
      const look = await stamp.evaluate((el) => {
        const style = getComputedStyle(el);
        return { background: style.backgroundColor, shadow: style.boxShadow, padding: style.paddingTop };
      });
      expect(look).toEqual({ background: 'rgba(0, 0, 0, 0)', shadow: 'none', padding: '0px' });
    }
    const photos = await stamps.evaluateAll((all) => all.map((el) => el.querySelector('image')?.getAttribute('href') || ''));
    expect(photos.filter((href) => /landmarkPhotos\//.test(href)).length).toBeGreaterThan(0);
  });

  // 24 Dec 2026, the user's wish: "on a users first visit to the scrapbook page we need to have a
  // component that lets them pick a style of scrap book they want. showing them some hard coded
  // examples of filled out pages"
  test('the first visit picks one of four books, each shown by a filled page; it’s kept, and “Change the book” changes it', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/maps/map-home/scrapbook');
    const picker = page.locator('[data-scrap-book-picker]');
    await expect(picker.getByRole('heading', { level: 2, name: 'Pick your scrapbook' })).toBeVisible(OPENED);
    await expect(picker.locator('[data-scrap-picker-book]')).toHaveCount(4);
    await expect(cards(page)).toHaveCount(0);
    // Each its own made-up page, with its poster, on the screen's width on a phone too
    for (const id of ['collage', 'journal', 'night', 'keepsake']) {
      const sample = picker.locator(`[data-scrap-picker-book="${id}"] [data-country-page]`);
      await expect(sample).toHaveAttribute('data-design', id);
      await expect(sample.locator('[data-country-page-poster]')).toBeAttached();
    }
    const width = page.viewportSize().width;
    for (const right of await picker.locator('.scrap-picker-sample').evaluateAll((all) => all.map((s) => s.getBoundingClientRect().right))) {
      expect(right).toBeLessThanOrEqual(width + 1);
    }

    // Picked from far down the picker, the book opens from the top of the page
    await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
    await expect.poll(() => page.evaluate(() => window.scrollY)).toBeGreaterThan(0);
    await picker.getByRole('button', { name: 'Choose Ivory keepsake' }).click();
    await expect(sightCards(page)).toHaveCount(25, OPENED);
    await expect.poll(() => page.evaluate(() => window.scrollY)).toBe(0);
    await expect(page.locator('[data-scrapbook-seen]')).toHaveAttribute('data-scrap-design', 'keepsake');
    await expect(page.locator('[data-scrapbook-cover]')).toHaveAttribute('data-design', 'keepsake');
    // Its pages in its paper
    await cards(page).first().click();
    await expect(page.locator('[data-country-page]')).toHaveAttribute('data-design', 'keepsake');
    await page.getByRole('navigation', { name: 'Scrapbook pages' }).first().getByRole('button', { name: 'Next page' }).click();
    await expect(opened(page)).toHaveAttribute('data-sight-paper', 'corners');

    // Kept: no picker next time
    await page.reload();
    await expect(sightCards(page)).toHaveCount(25, OPENED);
    await expect(picker).toHaveCount(0);
    await expect(page.locator('[data-scrapbook-seen]')).toHaveAttribute('data-scrap-design', 'keepsake');

    // Changed: the book chosen marked; keeping it changes nothing
    await page.locator('[data-scrap-change-book]').click();
    await expect(picker.getByRole('heading', { level: 2, name: 'Change your scrapbook' })).toBeVisible();
    await expect(picker.getByRole('button', { name: 'Ivory keepsake: your book' })).toHaveAttribute('aria-pressed', 'true');
    await picker.getByRole('button', { name: 'Keep this book' }).click();
    await expect(page.locator('[data-scrapbook-seen]')).toHaveAttribute('data-scrap-design', 'keepsake');
    await expect.poll(() => page.evaluate(() => window.scrollY)).toBe(0);
    await page.locator('[data-scrap-change-book]').click();
    await picker.getByRole('button', { name: 'Choose Black album' }).click();
    await expect(page.locator('[data-scrapbook-seen]')).toHaveAttribute('data-scrap-design', 'night');
    await expect(page.locator('[data-scrapbook-cover]')).toHaveAttribute('data-design', 'night');
  });
});
