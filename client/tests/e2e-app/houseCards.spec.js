import { test, expect, MOCK_STORE_KEY, HOME_SHARE_CODE, openMap, openTool, mapReady, sharedMapReady, signOut, goInApp } from './fixtures.js';

// Our own cards in the ad slots wherever no partner offer fills one (utils/plans/houseCards.js;
// 19 Dec 2026 the founding members' price, a variety since 26 Dec 2026, every slot and the people a
// map is shared with since 29 Dec 2026, the user's wishes), against mock mode. The seed has example
// offers live and the test user on Business, so these tests take the offers away and make the test
// user Economy, and give France more photos (the seed's 3, and more), so its gallery has ad slots
// (one after every 12). The fixtures leave no founding places, so the plan card is Business's or
// First Class's. Which card a slot shows is picked from the gallery's name and the day, so the
// tests check each card is one of ours for who's looking, not which.
// Since 29 Dec 2026 a country's and a trip's galleries give our advert a box of whole rows of photos
// (docs/adverts/PLACEMENTS.md section 3), filled by the cards drawn to fit any box
// (HOUSE_FILL_CARDS): until the others are redrawn, only those.

const HOUSE_CARD = '[data-house-card]';
// The cards drawn to fit a box an owner gets (no founding places here) and someone signed out gets
const OWNER_FILL_CARDS = ['gift', 'business', 'firstClass'];
const VISITOR_FILL_CARDS = ['business', 'firstClass', 'yearly', 'trial', 'gift'];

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

/**
 * No partner offers, `more` more photos of France (on the Eiffel Tower's trip), the home map's link on,
 * and the test user on Economy unless `paying`. Gives the trip's id.
 */
async function economyWithNoOffers(page, { paying = false, more = 10 } = {}) {
  await openMap(page);
  const tripId = await page.evaluate((key) => JSON.parse(localStorage.getItem(key)).photos.find((p) => p.id === 'photo-eiffel').tripId, MOCK_STORE_KEY);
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
  return tripId;
}

/** The adverts in `slots` (two at least) are a row of photos apart, at least `rowHeight`, never one under another. */
async function expectApart(slots, rowHeight) {
  await expect(slots.nth(1)).toBeAttached();
  const [first, second] = await Promise.all([slots.nth(0), slots.nth(1)].map((slot) => slot.evaluate((el) => el.getBoundingClientRect().toJSON())));
  expect(second.top - first.bottom).toBeGreaterThan(rowHeight - 2);
}

/** A box's size and place on the page. */
const boxOf = (locator) => locator.evaluate((el) => el.getBoundingClientRect().toJSON());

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
  test('a free member’s country gallery has one of our adverts in every slot, filling its box: the full row, two rows of photos tall', async ({ page }) => {
    // 25 photos: a slot after the 12th and the 24th
    await economyWithNoOffers(page, { more: 22 });
    const panel = await openFrance(page);
    await showAllPhotos(panel);
    const slots = photoGallery(panel).locator('li[data-house-slot="country"]');
    await expect(slots).toHaveCount(2);
    await expect(panel.locator('[data-offer-slot]')).toHaveCount(2);
    const cards = panel.locator(HOUSE_CARD);
    await expect(cards).toHaveCount(2);
    for (const card of await cards.all()) {
      expect(OWNER_FILL_CARDS).toContain(await card.getAttribute('data-house-card'));
      await expect(card).toHaveAttribute('aria-label', /^From My Planet View: /);
      await expect(card).toHaveAttribute('data-fill-layout', /^(column|row|strip)$/);
    }
    await expect(panel.getByRole('link', { name: /^Ad: / })).toHaveCount(0);

    // The box: the gallery's width, two of its photos tall (no gap between them)
    const slot = slots.first();
    await slot.scrollIntoViewIfNeeded();
    const [box, list, photo] = await Promise.all([boxOf(slot), boxOf(photoGallery(panel)), boxOf(photoGallery(panel).locator('li:not([data-offer-slot])').first())]);
    expect(Math.abs(box.width - list.width)).toBeLessThan(2);
    expect(Math.abs(box.height - 2 * photo.height)).toBeLessThan(3);
    // The advert fills it
    const card = await boxOf(slot.locator(HOUSE_CARD));
    expect(Math.abs(card.width - box.width)).toBeLessThan(2);
    expect(Math.abs(card.height - box.height)).toBeLessThan(2);

    const first = cards.first();
    const href = await first.getAttribute('href');
    await first.click();
    await expect(page).toHaveURL((url) => `${url.pathname}${url.search}` === href);
    await expect(page.locator('main#main-content h1')).toBeVisible();
  });

  test('a free member’s trip page gives our advert half the row, four rows tall, photos beside it; on a phone the full row @phone', async ({ page }) => {
    const tripId = await economyWithNoOffers(page, { more: 40 });
    await page.goto(`/trips/${tripId}`);
    const gallery = page.getByRole('region', { name: /^(Album|Photos)$/ }).getByRole('list').first();
    const slot = gallery.locator('li[data-house-slot="trip"]').first();
    await expect(slot.locator(HOUSE_CARD)).toHaveAttribute('data-fill-layout', /^(column|row|strip)$/, { timeout: 15_000 });
    expect(OWNER_FILL_CARDS).toContain(await slot.locator(HOUSE_CARD).getAttribute('data-house-card'));
    await slot.scrollIntoViewIfNeeded();
    const [box, list] = await Promise.all([boxOf(slot), boxOf(gallery)]);
    const photos = gallery.locator('li:not([data-offer-slot])');
    const photo = await boxOf(photos.first());
    if (page.viewportSize().width < 768) {
      // A phone: the full row
      expect(Math.abs(box.width - list.width)).toBeLessThan(2);
      return;
    }
    // Half the row (three of six photos), four photos tall
    expect(box.width / list.width).toBeGreaterThan(0.45);
    expect(box.width / list.width).toBeLessThan(0.55);
    expect(box.height / photo.height).toBeGreaterThan(3.9);
    expect(box.height / photo.height).toBeLessThan(4.2);
    // The photo after it sits beside it, in its first row
    const beside = await boxOf(slot.locator('xpath=following-sibling::li[1]'));
    expect(Math.abs(beside.top - box.top)).toBeLessThan(2);
    expect(beside.left).toBeGreaterThanOrEqual(box.right - 1);
    // The next comes twelve photos after the ones beside it, never straight under it (the user, 29 Dec 2026)
    const more = page.getByRole('button', { name: 'Show more photos' });
    for (let i = 0; i < 5 && (await more.isVisible()); i++) {
      const drawn = await gallery.locator('li').count();
      await more.click();
      await expect.poll(() => gallery.locator('li').count()).toBeGreaterThan(drawn);
    }
    await expectApart(gallery.locator('li[data-house-slot="trip"]'), photo.height);
  });

  test('a free member’s photo album has our advert starting a row: half of it on a computer, the photos beside it; on a phone the full row @phone', async ({ page }) => {
    await economyWithNoOffers(page, { more: 60 });
    const album = await openTool(page, 'Photo album', 'Photo album');
    const slot = album.locator('li[data-house-slot="album"]').first();
    await expect(slot.locator(HOUSE_CARD)).toHaveAttribute('data-fill-layout', /^(column|row|strip)$/, { timeout: 15_000 });
    expect(OWNER_FILL_CARDS).toContain(await slot.locator(HOUSE_CARD).getAttribute('data-house-card'));
    await slot.scrollIntoViewIfNeeded();
    const [box, list] = await Promise.all([boxOf(slot), boxOf(slot.locator('xpath=..'))]);
    // From the row's start
    expect(Math.abs(box.left - list.left)).toBeLessThan(2);
    if (page.viewportSize().width < 768) {
      expect(Math.abs(box.width - list.width)).toBeLessThan(2);
      return;
    }
    // Half its photos across, rounded down (two of five, three of six; the album fits as many as it can)
    const across = await slot.locator('xpath=..').evaluate((ul) => getComputedStyle(ul).gridTemplateColumns.split(' ').length);
    const tile = await boxOf(slot.locator('xpath=..').locator('li:not([data-offer-slot])').first());
    expect(Math.abs(box.width - Math.floor(across / 2) * tile.width)).toBeLessThan(3);
    const beside = await boxOf(slot.locator('xpath=following-sibling::li[1]'));
    expect(Math.abs(beside.top - box.top)).toBeLessThan(2);
    await expectApart(slot.locator('xpath=..').locator('li[data-house-slot="album"]'), tile.height);
    // While choosing photos, none
    await album.getByRole('button', { name: 'Choose photos' }).click();
    await expect(album.locator('li[data-offer-slot]')).toHaveCount(0);
  });

  test('a free member’s album, by country, has our advert at the end of the second row of cards @phone', async ({ page }) => {
    await openMap(page);
    await editStore(page, (db) => {
      db.offers = [];
      db.subscriptions = db.subscriptions.filter((s) => s.userId !== 'mock-user');
      const eiffel = db.photos.find((p) => p.id === 'photo-eiffel');
      ['ES', 'PT', 'DE', 'NL', 'BE', 'AT', 'CH', 'GR', 'HR', 'CZ', 'PL', 'HU'].forEach((code, i) => db.photos.push({ ...eiffel, id: `photo-card-${i}`, countryCode: code, tripId: null, landmarks: [], countryPosition: 3000 + i }));
    });
    await mapReady(page);
    const album = await openTool(page, 'Photo album', 'Photo album');
    await album.getByRole('combobox', { name: 'Show the photos' }).selectOption({ label: 'By country' });
    const cards = album.locator('[data-album-cards]');
    const slot = cards.locator('li[data-house-slot="cards"]').first();
    await expect(slot.locator(HOUSE_CARD)).toHaveAttribute('data-fill-layout', /^(column|row|strip)$/, { timeout: 15_000 });
    const across = await cards.evaluate((ul) => getComputedStyle(ul).gridTemplateColumns.split(' ').length);
    const before = await slot.evaluate((li) => [...li.parentElement.children].indexOf(li));
    await slot.scrollIntoViewIfNeeded();
    const [box, card] = await Promise.all([boxOf(slot), boxOf(cards.locator('li:not([data-offer-slot])').first())]);
    if (page.viewportSize().width < 768) {
      // One card wide, two tall, after the third card
      expect(before).toBe(3);
      expect(Math.abs(box.width - card.width)).toBeLessThan(2);
      expect(box.height).toBeGreaterThan(2 * card.height);
      return;
    }
    // Two cards wide, one tall, ending the second row
    expect(before).toBe(2 * across - 2);
    expect(box.width).toBeGreaterThan(2 * card.width);
    expect(Math.abs(box.height - card.height)).toBeLessThan(2);
  });

  test('someone signed out on a free map’s share link gets the plans and deals, to sign up', async ({ page }) => {
    await economyWithNoOffers(page);
    await signOut(page);
    await goInApp(page, `/shared/${HOME_SHARE_CODE}`);
    await sharedMapReady(page);
    const panel = await openFrance(page);
    const card = panel.locator(HOUSE_CARD);
    await expect(card).toHaveCount(1);
    const key = await card.getAttribute('data-house-card');
    expect(VISITOR_FILL_CARDS).toContain(key);
    await expect(card).toHaveAttribute('aria-label', /^From My Planet View: /);
    // A plan opens the sign-up page with it chosen, the free trial the sign-up page
    if (key === 'business') await expect(card).toHaveAttribute('href', '/sign-up?plan=business');
    if (key === 'firstClass') await expect(card).toHaveAttribute('href', '/sign-up?plan=first-class');
    if (key === 'trial') await expect(card).toHaveAttribute('href', '/sign-up');
  });

  test('a paying member sees none of our cards', async ({ page }) => {
    await economyWithNoOffers(page, { paying: true });
    const panel = await openFrance(page);
    // Enough photos drawn for a free member's slot (after the 12th)
    await expect(photoGallery(panel).locator('li').nth(11)).toBeVisible();
    await expect(panel.locator(HOUSE_CARD)).toHaveCount(0);
  });
});
