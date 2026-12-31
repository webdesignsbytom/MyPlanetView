import { test, expect, MOCK_STORE_KEY, HOME_SHARE_CODE, openMap, openTool, mapReady, sharedMapReady, signOut, goInApp, playMyWorld } from './fixtures.js';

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
// (HOUSE_FILL_CARDS): the plans, the deals and, since 31 Dec 2026, the features.

const HOUSE_CARD = '[data-house-card]';
// The cards drawn to fit a box an owner gets (no founding places here) and someone signed out gets
const OWNER_FILL_CARDS = ['gift', 'business', 'firstClass', 'dailyGame', 'compare', 'challenges', 'passport', 'bucketList', 'scrapbook', 'trips', 'import'];
const VISITOR_FILL_CARDS = ['business', 'firstClass', 'yearly', 'trial', 'gift', 'ownMap', 'dailyGame', 'compare', 'challenges', 'passport', 'bucketList', 'scrapbook', 'trips', 'import'];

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

/** The country gallery's first photo, opened in the viewer. */
async function openFirstPhoto(page, panel, { advert = false } = {}) {
  // With adverts: the gallery's cards dealt first (none while its offers load), so the viewer has its advert too
  if (advert) await expect(photoGallery(panel).locator(HOUSE_CARD).first()).toBeAttached();
  await photoGallery(panel).getByRole('button', { name: /^Open / }).first().click();
  const viewer = page.getByRole('dialog').filter({ has: page.locator('[data-photo-viewer]') });
  await expect(viewer.locator('[data-photo-picture]')).toBeVisible();
  return viewer;
}

/** Next, waiting for what's on show to change (a photo's id, or our advert). */
async function stepOn(scope) {
  const before = await scope.locator('[data-photo-advert], [data-album-advert], [data-photo-picture], [data-album-picture]').first().evaluate((el) => el.outerHTML.slice(0, 300));
  await scope.getByRole('button', { name: 'Next photo' }).last().click();
  await expect
    .poll(() => scope.locator('[data-photo-advert], [data-album-advert], [data-photo-picture], [data-album-picture]').first().evaluate((el) => el.outerHTML.slice(0, 300)))
    .not.toBe(before);
}

/** Our advert in full screen: the screen's width, clear of the close stamp over its top and Back and Next over its foot. */
async function expectClearOfButtons(full, card) {
  const [box, screen, close, back] = await Promise.all([
    boxOf(card),
    boxOf(full),
    boxOf(full.getByRole('button', { name: 'Close the photo' })),
    boxOf(full.getByRole('button', { name: 'Previous photo' })),
  ]);
  expect(box.width).toBeGreaterThan(screen.width - 30);
  expect(box.top).toBeGreaterThanOrEqual(close.bottom);
  expect(box.bottom).toBeLessThanOrEqual(back.top);
}

/** `inner` fills `outer`, to a pixel or two. */
async function expectFills(inner, outer) {
  const [a, b] = await Promise.all([boxOf(inner), boxOf(outer)]);
  for (const side of ['left', 'top', 'width', 'height']) expect(Math.abs(a[side] - b[side])).toBeLessThan(2.5);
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

  // 30 Dec 2026, the user's wish: "one as wide and tall as a list item" (a phone has no list)
  test('as a list, the album’s advert is one list item after the 12th photo: the full width, a row tall, drawn slim', async ({ page }) => {
    await economyWithNoOffers(page, { more: 60 });
    const album = await openTool(page, 'Photo album', 'Photo album');
    await album.getByRole('button', { name: 'A list', exact: true }).click();
    const slot = album.locator('li[data-house-slot="list"]').first();
    await expect(slot.locator(HOUSE_CARD)).toHaveAttribute('data-fill-layout', 'slim', { timeout: 15_000 });
    expect(OWNER_FILL_CARDS).toContain(await slot.locator(HOUSE_CARD).getAttribute('data-house-card'));
    await slot.scrollIntoViewIfNeeded();
    const list = slot.locator('xpath=..');
    const [box, all, row] = await Promise.all([boxOf(slot), boxOf(list), boxOf(list.locator('li:not([data-offer-slot])').first())]);
    expect(Math.abs(box.left - all.left)).toBeLessThan(2);
    expect(Math.abs(box.width - all.width)).toBeLessThan(2);
    expect(Math.abs(box.height - row.height)).toBeLessThan(2);
    const photosBefore = await album.evaluate((root) => [...root.querySelectorAll('[data-album-photo], li[data-house-slot]')].findIndex((el) => el.matches('li[data-house-slot]')));
    expect(photosBefore).toBe(12);
    // Its hook and button inside the row
    for (const part of ['[data-fill-hook]', '[data-fill-cta]']) {
      const inside = await boxOf(slot.locator(part));
      expect(inside.top).toBeGreaterThanOrEqual(box.top);
      expect(inside.top + inside.height).toBeLessThanOrEqual(box.top + box.height + 1);
    }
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
      // Its button whole inside the card, its plane arrow too (squeezed at this width, it lost it)
      const cta = slot.locator('[data-fill-cta]');
      const [button, arrow] = await Promise.all([boxOf(cta), boxOf(cta.locator(':scope > :last-child'))]);
      expect(button.left).toBeGreaterThanOrEqual(box.left);
      expect(button.right).toBeLessThanOrEqual(box.right + 1);
      expect(arrow.width).toBeGreaterThan(6);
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

  test('a paying member sees none of our cards, in the gallery or its viewer', async ({ page }) => {
    await economyWithNoOffers(page, { paying: true });
    const panel = await openFrance(page);
    // Enough photos drawn for a free member's slot (after the 12th)
    await expect(photoGallery(panel).locator('li').nth(11)).toBeVisible();
    await expect(panel.locator(HOUSE_CARD)).toHaveCount(0);
    const viewer = await openFirstPhoto(page, panel);
    for (let i = 0; i < 12; i++) await stepOn(viewer);
    await expect(viewer.locator('[data-photo-advert]')).toHaveCount(0);
    await expect(viewer.locator('[data-photo-picture]')).toBeVisible();
  });
});

// docs/adverts/PLACEMENTS.md (29 Dec 2026): the same advert in the photo viewer, full screen, the
// slideshow, the year in travel and "Print or download"
test.describe('Our own adverts in the viewers and the shows', () => {
  test('the photo viewer shows our advert filling the photo area after the 12th photo, Next going on to the 13th @phone', async ({ page }) => {
    await economyWithNoOffers(page, { more: 22 });
    const panel = await openFrance(page);
    const viewer = await openFirstPhoto(page, panel, { advert: true });
    for (let i = 0; i < 11; i++) await stepOn(viewer);
    await expect(viewer.locator('[data-photo-advert]')).toHaveCount(0);
    await stepOn(viewer);
    const card = viewer.locator('[data-photo-advert] ' + HOUSE_CARD);
    await expect(card).toHaveAttribute('data-fill-layout', /^(column|row|strip)$/);
    expect(OWNER_FILL_CARDS).toContain(await card.getAttribute('data-house-card'));
    await expect(page.getByRole('dialog', { name: 'From My Planet View' })).toBeVisible();
    await expectFills(card, viewer.locator('[data-photo-stage-box]'));
    // A computer's big box has room for all of it: nothing left out (its turned stamp once pushed the points out)
    if (page.viewportSize().width >= 1024) await expect(card).toHaveAttribute('data-fill-level', '0');
    // Its words and button inside the box
    const [words, box] = await Promise.all([boxOf(card.locator('[data-fill-cta]').first()), boxOf(card)]);
    expect(words.bottom).toBeLessThanOrEqual(box.bottom + 1);
    // Previous comes back to the 12th, Next goes on to the 13th
    await stepOn(viewer);
    await expect(viewer.locator('[data-photo-advert]')).toHaveCount(0);
    await expect(viewer.locator('[data-photo-picture]')).toBeVisible();
    await viewer.getByRole('button', { name: 'Previous photo' }).click();
    await expect(viewer.locator('[data-photo-advert]')).toHaveCount(1);
  });

  test('full screen shows it filling the screen at the same spot @phone', async ({ page }) => {
    await economyWithNoOffers(page, { more: 22 });
    const panel = await openFrance(page);
    const viewer = await openFirstPhoto(page, panel, { advert: true });
    await viewer.locator('[data-photo-picture]').click();
    const full = page.locator('[data-photo-stage]');
    await expect(full.locator('[data-album-picture]')).toBeVisible();
    for (let i = 0; i < 12; i++) await stepOn(full);
    const card = full.locator('[data-album-advert] ' + HOUSE_CARD);
    await expect(card).toHaveAttribute('data-fill-layout', /^(column|row|strip)$/);
    await expectClearOfButtons(full, card);
    // Its title for screen readers only: the advert says whose it is
    await expect(full.getByRole('heading', { name: 'From My Planet View' })).toHaveClass(/\bsr-only\b/);
    await stepOn(full);
    await expect(full.locator('[data-album-advert]')).toHaveCount(0);
  });

  test('the photo album’s full screen has it too, after every 12 photos @phone', async ({ page }) => {
    await economyWithNoOffers(page, { more: 22 });
    const album = await openTool(page, 'Photo album', 'Photo album');
    await album.getByRole('button', { name: /^Open / }).first().click();
    const full = page.locator('[data-photo-stage]');
    await expect(full.locator('[data-album-picture]')).toBeVisible();
    for (let i = 0; i < 12; i++) await stepOn(full);
    const card = full.locator('[data-album-advert] ' + HOUSE_CARD);
    await expect(card).toHaveAttribute('data-fill-layout', /^(column|row|strip)$/);
    await expectClearOfButtons(full, card);
  });

  test('the slideshow has two advert slides, filling the slide: halfway, and just before the end card, never on it @phone', async ({ page }) => {
    await economyWithNoOffers(page, { more: 10 });
    const show = await playMyWorld(page);
    const stage = show.locator('[data-slide-id]');
    await expect(stage).not.toHaveAttribute('data-slide-id', '');
    await show.getByRole('button', { name: 'Pause' }).click();
    const seen = [];
    for (let step = 0; step < 200 && (await stage.getAttribute('data-slide-kind')) !== 'end'; step++) {
      const id = await stage.getAttribute('data-slide-id');
      seen.push(id);
      if (id.startsWith('advert-')) {
        const card = stage.locator(HOUSE_CARD);
        await expect(card).toHaveAttribute('data-fill-layout', /^(column|row|strip)$/);
        const [a, b] = await Promise.all([boxOf(card), boxOf(stage)]);
        // The slide's whole area, less its padding on a computer
        expect(a.width).toBeGreaterThan(b.width - 50);
        expect(a.height).toBeGreaterThan(b.height - 50);
      }
      await page.keyboard.press('ArrowRight');
      await expect(stage).not.toHaveAttribute('data-slide-id', id);
    }
    expect(seen.filter((id) => id.startsWith('advert-'))).toEqual(['advert-middle', 'advert-end']);
    expect(seen.at(-1)).toBe('advert-end');
    // The middle one after half the photos
    const photosBefore = seen.slice(0, seen.indexOf('advert-middle')).filter((id) => !/^(advert-|card-|moment-|intro)/.test(id)).length;
    const photos = seen.filter((id) => !/^(advert-|card-|moment-|intro)/.test(id)).length;
    expect(photosBefore).toBe(Math.floor(photos / 2));
    // The end card has none
    await expect(stage).toHaveAttribute('data-slide-kind', 'end');
    await expect(show.locator(HOUSE_CARD)).toHaveCount(0);
  });

  test('the year in travel has it as a slide of its own just before the share card @phone', async ({ page }) => {
    await economyWithNoOffers(page);
    const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
    await stats.getByRole('button', { name: 'Year of Travel' }).click();
    const recap = page.getByRole('dialog', { name: 'Your year in travel' });
    const slide = recap.locator('[aria-roledescription="slide"]');
    await expect(slide).toBeVisible();
    for (let i = 0; i < 12 && (await slide.getAttribute('data-recap-slide-kind')) !== 'advert'; i++) await recap.getByRole('button', { name: 'Next', exact: true }).click();
    await expect(slide).toHaveAttribute('data-recap-slide-kind', 'advert');
    const card = slide.locator(HOUSE_CARD);
    await expect(card).toHaveAttribute('data-fill-layout', /^(column|row|strip)$/);
    await expectFills(card, slide);
    await recap.getByRole('button', { name: 'Next', exact: true }).click();
    await expect(slide).toHaveAttribute('data-recap-slide-kind', 'share');
    await expect(recap.getByRole('button', { name: 'Done' })).toBeVisible();
  });

  for (const paying of [false, true]) {
    test(`"Print or download" has our gift advert in a printer’s place for ${paying ? 'a paying member too' : 'a free member'}`, async ({ page }) => {
      await economyWithNoOffers(page, { paying });
      const panel = await openFrance(page);
      await panel.getByRole('button', { name: 'Print or download' }).click();
      const dialog = page.getByRole('dialog', { name: 'Print or download: France' });
      const card = dialog.locator('[data-print-house-card] ' + HOUSE_CARD);
      await expect(card).toHaveAttribute('data-house-card', 'gift');
      await expect(card).toHaveAttribute('href', '/gifts');
      await expect(card).toHaveAttribute('data-fill-layout', /^(column|row|strip)$/);
      await expect(dialog.getByText(/Every photo printer’s website takes these files/)).toBeVisible();
    });
  }
});
