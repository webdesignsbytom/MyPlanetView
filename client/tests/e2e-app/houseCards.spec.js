import { test, expect, MOCK_STORE_KEY, HOME_SHARE_CODE, openMap, openTool, mapReady, sharedMapReady, signOut, goInApp } from './fixtures.js';

// Our own cards in the ad slots wherever no partner offer fills one (utils/plans/houseCards.js;
// 19 Dec 2026 the founding members' price, a variety since 26 Dec 2026, every slot and the people a
// map is shared with since 29 Dec 2026, the user's wishes), against mock mode. The seed has example
// offers live and the test user on Business, so these tests take the offers away and make the test
// user Economy, and give France more photos (the seed's 3, and more), so its gallery has ad slots
// (one after every 12). The fixtures leave no founding places, so the plan card is Business's or
// First Class's. Which card a slot shows is picked from the gallery's name and the day, so the
// tests check each card is one of ours for who's looking, not which.

const HOUSE_CARD = '[data-house-card]';
const TRY_CARDS = ['passport', 'bucketList', 'scrapbook', 'trips', 'import'];
const SHOP_CARDS = ['shopPoster', 'shopFramed', 'shopCanvas', 'shopMug', 'shopPostcard', 'gift'];
// What someone signed out may be shown (houseCardsByKind's `visitor`)
const VISITOR_CARDS = ['business', 'firstClass', 'yearly', 'trial', 'gift', 'ownMap', 'dailyGame', 'compare', 'challenges', ...TRY_CARDS];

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

/** No partner offers, `more` more photos of France, the home map's link on, and the test user on Economy unless `paying`. */
async function economyWithNoOffers(page, { paying = false, more = 10 } = {}) {
  await openMap(page);
  await editStore(
    page,
    (db, { keepPlan, extra }) => {
      db.offers = [];
      if (!keepPlan) db.subscriptions = db.subscriptions.filter((s) => s.userId !== 'mock-user');
      db.maps.find((m) => m.id === 'map-home').linkAccess = 'ANYONE_WITH_LINK';
      const eiffel = db.photos.find((p) => p.id === 'photo-eiffel');
      for (let i = 0; i < extra; i++) {
        db.photos.push({ ...eiffel, id: `photo-france-${i}`, caption: `France ${i + 1}`, countryPosition: 1000 + i, createdAt: eiffel.createdAt });
      }
    },
    { keepPlan: paying, extra: more },
  );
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

/** Press "Show more photos" until the album's photos are all drawn. */
async function showAllPhotos(panel) {
  const more = panel.getByRole('button', { name: 'Show more photos' });
  for (let i = 0; i < 5 && (await more.isVisible()); i++) {
    const drawn = await photoGallery(panel).locator('li').count();
    await more.click();
    await expect.poll(() => photoGallery(panel).locator('li').count()).toBeGreaterThan(drawn);
  }
  await expect(more).toHaveCount(0);
}

test.describe('Our own cards among the photos', () => {
  test('a free member’s gallery has one of our own cards in every ad slot, marked as ours, opening its page', async ({ page }) => {
    // 25 photos: a slot after the 12th and the 24th
    await economyWithNoOffers(page, { more: 22 });
    const panel = await openFrance(page);
    await showAllPhotos(panel);
    const cards = panel.locator(HOUSE_CARD);
    await expect(cards).toHaveCount(2);
    await expect(panel.locator('[data-offer-slot]')).toHaveCount(2);
    const keys = await cards.evaluateAll((all) => all.map((card) => card.dataset.houseCard));
    // Two slots: one of them the shop's (half an owner's turns), the other another kind
    expect(keys.filter((key) => SHOP_CARDS.includes(key))).toHaveLength(1);
    for (const card of await cards.all()) {
      await expect(card).toHaveAttribute('aria-label', /^From My Planet View: /);
      await expect(card.locator('[data-house-stamp]')).not.toHaveText(/^(Ad|Founding)$/);
    }
    await expect(panel.getByRole('link', { name: /^Ad: / })).toHaveCount(0);
    const first = cards.first();
    const href = await first.getAttribute('href');
    await first.click();
    await expect(page).toHaveURL((url) => `${url.pathname}${url.search}` === href);
    await expect(page.locator('main#main-content h1')).toBeVisible();
  });

  test('once every part of the map has been opened in this browser, no card is one to try', async ({ page }) => {
    await economyWithNoOffers(page, { more: 22 });
    for (const path of ['/passport', '/bucket-list', '/scrapbook', '/trips', '/import']) {
      await page.goto(path);
      await expect(page.locator('main#main-content')).toBeVisible();
    }
    const tried = await page.evaluate(() => JSON.parse(localStorage.getItem('mpv:triedParts')));
    expect(new Set(tried)).toEqual(new Set(TRY_CARDS));
    await openMap(page);
    const panel = await openFrance(page);
    await showAllPhotos(panel);
    const cards = panel.locator(HOUSE_CARD);
    await expect(cards).toHaveCount(2);
    for (const key of await cards.evaluateAll((all) => all.map((card) => card.dataset.houseCard))) expect(TRY_CARDS).not.toContain(key);
  });

  test('someone signed out on a free map’s share link gets the plans, deals and features, to sign up', async ({ page }) => {
    await economyWithNoOffers(page);
    await signOut(page);
    await goInApp(page, `/shared/${HOME_SHARE_CODE}`);
    await sharedMapReady(page);
    const panel = await openFrance(page);
    const card = panel.locator(HOUSE_CARD);
    await expect(card).toHaveCount(1);
    const key = await card.getAttribute('data-house-card');
    expect(VISITOR_CARDS).toContain(key);
    await expect(card).toHaveAttribute('aria-label', /^From My Planet View: /);
    // Never the owner's shop prints
    expect(SHOP_CARDS.filter((k) => k !== 'gift')).not.toContain(key);
    // Anything needing an account opens the sign-up page
    if (['ownMap', 'compare', 'challenges', ...TRY_CARDS].includes(key)) {
      await expect(card).toHaveAttribute('href', '/sign-up');
      await expect(card).toHaveAttribute('aria-label', /Make your free map$/);
    }
  });

  test('a paying member sees none of our cards', async ({ page }) => {
    await economyWithNoOffers(page, { paying: true });
    const panel = await openFrance(page);
    // Enough photos drawn for a free member's slot (after the 12th)
    await expect(photoGallery(panel).locator('li').nth(11)).toBeVisible();
    await expect(panel.locator(HOUSE_CARD)).toHaveCount(0);
  });
});
