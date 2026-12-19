import { test, expect, MOCK_STORE_KEY, openMap, openTool, mapReady } from './fixtures.js';

// Counting the travel offer cards seen, and the admin's results page (docs/API.md, "Travel
// offers"; docs/business/ADS-AND-AFFILIATES.md) against mock mode. A card counts once it's been
// half on screen for a second; the counts go to the API every 10 s or when the page is hidden,
// which the test makes happen. The seed has a fortnight of views for two offers, and seven clicks.

/** Change the saved demo data, then load the page again so mock mode reads it. */
async function editStore(page, edit, arg) {
  await page.evaluate(
    ({ key, source, value }) => {
      const db = JSON.parse(localStorage.getItem(key));
      new Function('db', 'value', source)(db, value);
      localStorage.setItem(key, JSON.stringify(db));
    },
    { key: MOCK_STORE_KEY, source: `(${edit.toString()})(db, value);`, value: arg },
  );
  await page.reload();
}

/** Today's views (UTC) of `offerId` at `placement`, as the mock's store has them. */
const viewsToday = (page, offerId, placement) =>
  page.evaluate(
    ({ key, offerId: id, placement: where }) => {
      const day = new Date().toISOString().slice(0, 10);
      return (JSON.parse(localStorage.getItem(key)).offerViews || [])
        .filter((r) => r.offerId === id && r.placement === where && r.day === day)
        .reduce((sum, r) => sum + r.count, 0);
    },
    { key: MOCK_STORE_KEY, offerId, placement },
  );

test.describe('Offer card views', () => {
  test('a gallery card on screen for a second is counted once, by offer, day and placement', async ({ page }) => {
    // The test user made Economy, with 13 more photos of France: a card after the 12th
    await openMap(page);
    await editStore(page, (db) => {
      db.subscriptions = db.subscriptions.filter((s) => s.userId !== 'mock-user');
      const eiffel = db.photos.find((p) => p.id === 'photo-eiffel');
      for (let i = 0; i < 13; i++) db.photos.push({ ...eiffel, id: `photo-france-${i}`, caption: `France ${i + 1}`, countryPosition: 1000 + i });
    });
    await mapReady(page);

    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('searchbox', { name: 'Search countries' }).fill('france');
    await list.getByRole('button', { name: 'France', exact: true }).click();
    const panel = page.getByRole('dialog', { name: 'France', exact: true });
    const card = panel.getByRole('link', { name: /^Ad: / });
    await card.scrollIntoViewIfNeeded();
    await expect(card).toBeInViewport({ ratio: 0.5 });
    const offerId = await card.getAttribute('data-offer-id');
    const before = await viewsToday(page, offerId, 'GALLERY');

    // A second on screen, then the page hidden (another tab): the count goes at once
    await page.waitForTimeout(1500);
    await page.evaluate(() => {
      Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'hidden' });
      document.dispatchEvent(new Event('visibilitychange'));
    });
    await expect.poll(() => viewsToday(page, offerId, 'GALLERY')).toBe(before + 1);

    // Back, and still on screen: the same card isn't counted again
    await page.evaluate(() => {
      delete document.visibilityState;
      document.dispatchEvent(new Event('visibilitychange'));
    });
    await page.waitForTimeout(1500);
    await page.evaluate(() => {
      Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'hidden' });
      document.dispatchEvent(new Event('visibilitychange'));
    });
    await page.waitForTimeout(500);
    expect(await viewsToday(page, offerId, 'GALLERY')).toBe(before + 1);
  });
});

test.describe('The admin’s offer results', () => {
  test('show the views and clicks in all, per day, where they showed and per offer, for the span chosen', async ({ page }) => {
    await page.goto('/admin/offer-results?mockRole=ADMIN');
    await expect(page.getByRole('heading', { level: 1, name: 'Ad Analytics' })).toBeVisible();
    const results = page.locator('[data-offer-results]');
    await expect(results).toBeVisible();
    await expect(page.locator('[data-results-period="30"]')).toHaveAttribute('aria-pressed', 'true');

    // The seed's: views on each of the last fortnight's days, and seven clicks
    await expect(page.locator('[data-results-total="views"] dd')).not.toHaveText('0');
    await expect(page.locator('[data-results-total="clicks"] dd')).toHaveText('7');
    await expect(page.locator('[data-results-total="rate"] dd')).toHaveText(/%$/);
    await expect(page.getByRole('img', { name: /^Views per day, .+ in all, most on / })).toBeVisible();
    await expect(page.getByRole('img', { name: /^Clicks per day, .+: 7 in all/ })).toBeVisible();

    const placements = page.getByRole('table', { name: /^Views and clicks by where the ads showed/ });
    await expect(placements.getByRole('row')).toHaveCount(6);
    await expect(placements.getByRole('row', { name: /^Travel Desk/ }).getByRole('cell').nth(1)).toHaveText('1');

    const offers = page.getByRole('table', { name: /^Each ad’s views and clicks/ });
    await expect(offers.locator('[data-results-offer]')).toHaveCount(2);
    await expect(offers.locator('[data-results-offer]').first()).toHaveAttribute('data-results-offer', 'example-stays-es');

    // A week instead: the same offers, fewer views
    const month = Number((await page.locator('[data-results-total="views"] dd').textContent()).replace(/,/g, ''));
    await page.locator('[data-results-period="7"]').click();
    await expect(page.locator('[data-results-period="7"]')).toHaveAttribute('aria-pressed', 'true');
    await expect(page.locator('[data-results-chart="views"] svg rect.fill-colour7')).toHaveCount(7);
    const week = Number((await page.locator('[data-results-total="views"] dd').textContent()).replace(/,/g, ''));
    expect(week).toBeGreaterThan(0);
    expect(week).toBeLessThan(month);

    // The spreadsheet of every offer
    const download = page.waitForEvent('download');
    await page.getByRole('button', { name: 'Download every ad (CSV)' }).click();
    expect((await download).suggestedFilename()).toMatch(/^offer-results-\d{4}-\d{2}-\d{2}-to-\d{4}-\d{2}-\d{2}\.csv$/);

    // And back to the offers themselves, which link here
    await page.getByRole('link', { name: 'Travel Offers', exact: true }).last().click();
    await expect(page.getByRole('heading', { level: 1, name: 'Travel Offers' })).toBeVisible();
    await expect(page.locator('[data-offer-results-link]').getByRole('link', { name: 'Ad Analytics' })).toBeVisible();
  });
});
