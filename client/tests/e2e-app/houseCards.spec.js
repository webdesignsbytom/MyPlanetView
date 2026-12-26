import { test, expect, MOCK_STORE_KEY, openMap, openTool, mapReady } from './fixtures.js';

// Our own cards in a gallery's ad slot while no partner offer is live (utils/plans/houseCards.js;
// 19 Dec 2026 the founding members' price, a variety since 26 Dec 2026, the user's wish), against
// mock mode. The seed has example offers live and the test user on Business, so these tests take
// the offers away and make the test user Economy, and give France 13 photos (the seed's 3, and 10
// more), so its gallery has one ad slot. The fixtures leave no founding places, so the plan card is
// Business's. Which card a gallery shows is picked from its name and the day, so the tests check
// any card is one of ours, not which.

const HOUSE_CARD = '[data-house-card]';
const TRY_CARDS = ['passport', 'bucketList', 'scrapbook', 'trips', 'import'];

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

/** No partner offers, 10 more photos of France, and the test user on Economy unless `paying`. */
async function economyWithNoOffers(page, { paying = false } = {}) {
  await openMap(page);
  await editStore(page, (db, keepPlan) => {
    db.offers = [];
    if (!keepPlan) db.subscriptions = db.subscriptions.filter((s) => s.userId !== 'mock-user');
    const eiffel = db.photos.find((p) => p.id === 'photo-eiffel');
    for (let i = 0; i < 10; i++) {
      db.photos.push({ ...eiffel, id: `photo-france-${i}`, caption: `France ${i + 1}`, countryPosition: 1000 + i, createdAt: eiffel.createdAt });
    }
  }, paying);
  await mapReady(page);
}

// A country's ticket heads its photos "Album"
const photoGallery = (panel) => panel.getByRole('region', { name: 'Album' }).getByRole('list').first();

async function openFrance(page) {
  const list = await openTool(page, 'Country list', 'Countries');
  await list.getByRole('searchbox', { name: 'Search countries' }).fill('france');
  await list.getByRole('button', { name: 'France', exact: true }).click();
  const panel = page.getByRole('dialog', { name: 'France', exact: true });
  await expect(panel).toBeVisible();
  return panel;
}

test.describe('Our own cards among the photos', () => {
  test('a free member’s gallery shows one of our own cards, marked as ours, that opens its page', async ({ page }) => {
    await economyWithNoOffers(page);
    const panel = await openFrance(page);
    const card = panel.locator(HOUSE_CARD);
    await expect(card).toHaveCount(1);
    await expect(card).toHaveAttribute('aria-label', /^From My Planet View: /);
    await expect(panel.getByRole('link', { name: /^Ad: / })).toHaveCount(0);
    // Its stamp is ours, never "Ad", and the founding card is gone with its places
    await expect(card.locator('[data-house-stamp]')).not.toHaveText(/^(Ad|Founding)$/);
    const href = await card.getAttribute('href');
    await card.click();
    await expect(page).toHaveURL((url) => `${url.pathname}${url.search}` === href);
    await expect(page.locator('main#main-content h1')).toBeVisible();
  });

  test('once every part of the map has been opened in this browser, the card is never one to try', async ({ page }) => {
    await economyWithNoOffers(page);
    for (const path of ['/passport', '/bucket-list', '/scrapbook', '/trips', '/import']) {
      await page.goto(path);
      await expect(page.locator('main#main-content')).toBeVisible();
    }
    const tried = await page.evaluate(() => JSON.parse(localStorage.getItem('mpv:triedParts')));
    expect(new Set(tried)).toEqual(new Set(TRY_CARDS));
    await openMap(page);
    const panel = await openFrance(page);
    const card = panel.locator(HOUSE_CARD);
    await expect(card).toHaveCount(1);
    expect(TRY_CARDS).not.toContain(await card.getAttribute('data-house-card'));
  });

  test('a paying member sees none of our cards', async ({ page }) => {
    await economyWithNoOffers(page, { paying: true });
    const panel = await openFrance(page);
    // Enough photos drawn for a free member's slot (after the 12th)
    await expect(photoGallery(panel).locator('li').nth(11)).toBeVisible();
    await expect(panel.locator(HOUSE_CARD)).toHaveCount(0);
  });
});
