import fs from 'node:fs';
import path from 'node:path';
import { test, expect, MOCK_STORE_KEY, goInApp, makeJpeg, mapReady, openMap, openTool, openUploader } from './fixtures.js';

// How photos are organised (15 Dec 2026, the user's wishes; docs/API.md "Photo folders", "A trip
// ticked at upload", "Seen on a trip", "The photo scan"): the photo album by date, country or
// trip, a country's trip albums, photos ticked for the trip they were taken on, what a trip saw,
// and the folder scan's trips. The test user's map has France's photos from two trips (Paris in
// spring, 2019; Paris again, 2025) and three photos on no trip (the UK and Ireland).

const ROME = { latitude: 41.9028, longitude: 12.4964 };
const BERLIN = { latitude: 52.52, longitude: 13.405 };
// Leaving the map for another page: room for the map's idle preloads on a slow machine
const AFTER_THE_MAP = { timeout: 30_000 };

const storeOf = (page) => page.evaluate((key) => JSON.parse(localStorage.getItem(key)), MOCK_STORE_KEY);

test.describe('How photos are organised', () => {
  // 22 Dec 2026, the user's wish: the side list "similar" to Life's One Shots' chapters, with
  // "more room for a photo, the photo needs to be big enough to notice clearly"
  test('the album’s list down its side is slim tickets, each photo filling a big stub', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const phone = (page.viewportSize()?.width ?? 0) < 768;
    const album = await openTool(page, 'Photo album', 'Photo album');
    await album.getByRole('combobox', { name: 'Show the photos' }).selectOption({ label: 'By date taken' });
    const years = album.getByRole('navigation', { name: 'Years and months' });
    const year = years.locator('[data-album-date="2025"]');
    await expect(year).toBeVisible();
    const look = await year.evaluate((button) => {
      const ticket = button.closest('li');
      const stub = button.querySelector('[data-album-row-stub]');
      const box = stub.getBoundingClientRect();
      const photo = stub.querySelector('img').getBoundingClientRect();
      const notches = [...ticket.querySelectorAll('.stub-ticket-notch')].map((n) => n.getBoundingClientRect());
      return {
        classes: [...ticket.classList],
        overflow: getComputedStyle(ticket).overflow,
        kind: stub.getAttribute('data-album-row-stub'),
        width: photo.width,
        height: photo.height,
        stubWidth: box.width,
        middle: notches[0].left + notches[0].width / 2,
        line: box.right - 1,
        top: notches[0].top + notches[0].height / 2,
        edge: ticket.getBoundingClientRect().top,
        line2: Boolean(ticket.querySelector('[data-ticket-line].stub-ticket-line')),
      };
    });
    expect(look.classes).toEqual(expect.arrayContaining(['stub-ticket', 'stub-ticket-slim']));
    expect(look.kind).toBe('photo');
    // The photo fills the stub to the perforation, 7.5rem wide and at least 5rem tall, with no frame
    expect(look.stubWidth).toBe(120);
    expect(Math.abs(look.width - (look.stubWidth - 2))).toBeLessThan(1);
    expect(look.height).toBeGreaterThanOrEqual(78);
    // A notch at the perforation's top, half of it cut off; the ticket's dashed line drawn over the photo
    expect(look.overflow).toBe('hidden');
    expect(Math.abs(look.middle - look.line)).toBeLessThan(1.5);
    expect(Math.abs(look.top - look.edge)).toBeLessThan(2);
    expect(look.line2).toBe(true);
    // "Every photo" has no photo: its icon as a stamp
    await expect(years.locator('[data-album-date="all"] [data-album-row-stub]')).toHaveAttribute('data-album-row-stub', 'icon');
    // A year's months are smaller tickets set in under it, each with its own photo
    await year.click();
    const month = years.locator('[data-album-date="2025-07"]');
    await expect(month.locator('[data-album-row-stub]')).toHaveAttribute('data-album-row-stub', 'photo');
    const [yearBox, monthBox] = await Promise.all([year.boundingBox(), month.boundingBox()]);
    expect(monthBox.x).toBeGreaterThan(yearBox.x + 20);
    if (!phone) {
      // The one showing burgundy with the brighter gold edge
      await expect(years.locator('[data-album-ticket="chosen"] [data-album-date]')).toHaveAttribute('data-album-date', '2025');
      await expect(years.locator('[data-album-ticket="chosen"]')).toHaveCSS('border-top-color', 'rgb(237, 189, 100)');
    }
  });

  // The album's views (17 Dec 2026, the user's redesign): a dropdown, and the years, countries
  // and trips down the side on a wide screen; on a phone the list alone until one is pressed
  test('the photo album shows its photos by date taken, by country and by trip', async ({ page }) => {
    await openMap(page);
    const album = await openTool(page, 'Photo album', 'Photo album');
    const views = album.getByRole('combobox', { name: 'Show the photos' });
    await expect(views).toHaveValue('added');

    // By date taken: every photo under its month, the years down the side opening to their months
    await views.selectOption({ label: 'By date taken' });
    await expect(album.locator('[data-photo-heading]').first()).toHaveAttribute('data-photo-heading', 'February 2026');
    await expect(album.locator('[data-photo-heading="July 2025"] [data-album-photo]')).toHaveCount(3);
    const years = album.getByRole('navigation', { name: 'Years and months' });
    await years.locator('[data-album-date="2025"]').click();
    await expect(years.locator('[data-album-date="2025"]')).toHaveAttribute('aria-expanded', 'true');
    await expect(album.locator('[data-album-title]')).toHaveText('2025');
    await years.locator('[data-album-date="2025-07"]').click();
    await expect(album.locator('[data-album-title]')).toHaveText('July 2025');
    await expect(album.locator('[data-album-photo]')).toHaveCount(3);
    await album.getByRole('button', { name: 'Every photo', exact: true }).first().click();
    await expect(album.locator('[data-album-title]')).toHaveCount(0);

    // By country: the countries down the side and their albums as cards; France's opens with an album per trip
    await views.selectOption({ label: 'By country' });
    const france = album.locator('[data-album-cards] [data-photo-folder="FR"]');
    await expect(france).toContainText('France');
    await expect(france).toContainText('3 photos');
    await expect(album.locator('[data-album-row="FR"]')).toContainText('France (3)');
    await france.click();
    await expect(album.locator('[data-album-row="FR"]')).toHaveAttribute('aria-current', 'true');
    const folder = album.locator('[data-album-folder="FR"]');
    await expect(folder.getByRole('heading', { name: 'France' })).toBeVisible();
    await expect(folder.locator('[data-album-photo]')).toHaveCount(3);
    const trips = folder.getByRole('group', { name: 'France’s trips' });
    await expect(trips.getByRole('button')).toHaveText(['Every photo (3)', 'Paris in spring (2)', 'Paris again (1)']);
    await trips.getByRole('button', { name: 'Paris again (1)' }).click();
    await expect(folder.locator('[data-album-photo]')).toHaveCount(1);
    await folder.getByRole('button', { name: 'All countries' }).click();
    await expect(france).toBeVisible();

    // By trip: the newest trip open beside the trips, then the photos on no trip last
    await views.selectOption({ label: 'By trip' });
    const tripRows = album.locator('[data-album-row]');
    await expect(tripRows.first()).toContainText('Venice for Carnival');
    await expect(tripRows.first()).toHaveAttribute('aria-current', 'true');
    await expect(album.locator('[data-album-title]')).toHaveText('Venice for Carnival');
    await expect(album.locator('[data-album-folder]')).toContainText('Italy');
    await expect(tripRows.last()).toContainText('Not on a trip');
    await tripRows.last().click();
    await expect(album.locator('[data-album-folder="none"] [data-album-photo]')).toHaveCount(3);
    // "All trips": every trip as a card
    await album.getByRole('button', { name: 'All trips' }).click();
    await expect(album.locator('[data-album-cards] [data-photo-folder]').first()).toContainText('Venice for Carnival');

    // The choice is kept for the visit
    await album.getByRole('button', { name: 'Close Photo album' }).click();
    const again = await openTool(page, 'Photo album', 'Photo album');
    await expect(again.getByRole('combobox', { name: 'Show the photos' })).toHaveValue('trip');
  });

  test('on a phone, the album’s lists come first, an album taking their place under a way back', { tag: '@phone' }, async ({ page }) => {
    // The site's phone layout (PHONE_QUERY): the desktop project runs the @phone tests too
    test.skip(page.viewportSize().width >= 768 && page.viewportSize().height >= 500, 'phone only');
    await openMap(page);
    const album = await openTool(page, 'Photo album', 'Photo album');
    const views = album.getByRole('combobox', { name: 'Show the photos' });

    await views.selectOption({ label: 'By date taken' });
    const years = album.getByRole('navigation', { name: 'Years and months' });
    await expect(album.locator('[data-album-photo]')).toHaveCount(0);
    await years.locator('[data-album-date="2025"]').click();
    await years.locator('[data-album-date="2025-07"]').click();
    await expect(album.locator('[data-album-title]')).toHaveText('July 2025');
    await expect(album.locator('[data-album-photo]')).toHaveCount(3);
    await album.getByRole('button', { name: 'Back to the years' }).click();
    await expect(years).toBeVisible();

    await views.selectOption({ label: 'By trip' });
    const cards = album.locator('[data-album-cards] [data-photo-folder]');
    await expect(cards.first()).toContainText('Venice for Carnival');
    // Two across
    const [a, b] = await Promise.all([cards.nth(0).boundingBox(), cards.nth(1).boundingBox()]);
    expect(Math.abs(a.y - b.y)).toBeLessThan(1);
    await cards.first().click();
    await expect(album.locator('[data-album-title]')).toHaveText('Venice for Carnival');
    await expect(album.locator('[data-album-cards]')).toHaveCount(0);
    await album.getByRole('button', { name: 'All trips' }).click();
    await expect(cards.first()).toBeVisible();
  });

  // 17 Dec 2026, the user's wish: "make sure all the other container option for the gallery have a
  // similar thing when their are no images"
  test('by trip, with no photo on a trip, the album’s empty page says how and opens the photos on no trip', async ({ page }) => {
    await openMap(page);
    await page.evaluate((key) => {
      const db = JSON.parse(localStorage.getItem(key));
      for (const photo of db.photos) photo.tripId = null;
      localStorage.setItem(key, JSON.stringify(db));
    }, MOCK_STORE_KEY);
    await page.reload();
    await mapReady(page);
    const album = await openTool(page, 'Photo album', 'Photo album');
    await album.getByRole('combobox', { name: 'Show the photos' }).selectOption({ label: 'By trip' });

    // No lone "Not on a trip" folder in a corner: the page, down to the foot of the album's room,
    // which stops 1rem above the panel's edge (17 Dec 2026, the user's wish: room at the bottom)
    const empty = album.locator('[data-album-empty="trips"]');
    await expect(empty.getByRole('heading', { name: 'No trip albums yet' })).toBeVisible();
    await expect(empty.locator('ol li')).toHaveCount(2);
    await expect(album.locator('[data-photo-folder]')).toHaveCount(0);
    const [box, body] = await Promise.all([empty.boundingBox(), album.locator('[data-album-body]').boundingBox()]);
    expect(Math.abs(box.y + box.height - (body.y + body.height - 16))).toBeLessThan(2);

    // Its button opens every photo, all on no trip
    await empty.getByRole('button', { name: /^See the photos on no trip \(\d+\)$/ }).click();
    const folder = album.locator('[data-album-folder="none"]');
    await expect(folder.getByRole('heading', { name: 'Not on a trip' })).toBeVisible();
    await expect(folder.locator('[data-album-photo]').first()).toBeVisible();
    await folder.getByRole('button', { name: 'All trips' }).click();
    await expect(empty).toBeVisible();
  });

  test('a country with photos from two trips has an album for each on its ticket', async ({ page }) => {
    await openMap(page);
    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('searchbox', { name: 'Search countries' }).fill('france');
    await list.getByRole('button', { name: 'France', exact: true }).click();
    const ticket = page.getByRole('dialog', { name: 'France' });
    const albums = ticket.getByRole('group', { name: 'France: photos by trip' });
    await expect(albums.getByRole('button', { name: 'Every photo (3)' })).toHaveAttribute('aria-pressed', 'true');
    await albums.getByRole('button', { name: 'Paris in spring (2)' }).click();
    await expect(ticket.getByRole('region', { name: 'Album' }).getByRole('button', { name: /^Open / })).toHaveCount(2);
    await albums.getByRole('button', { name: 'Every photo (3)' }).click();
    await expect(ticket.getByRole('region', { name: 'Album' }).getByRole('button', { name: /^Open / })).toHaveCount(3);
  });

  test('photos taken during a trip come ticked for it, and go on it', async ({ page }) => {
    await openMap(page);
    const panel = await openUploader(page);
    await panel.getByRole('combobox', { name: 'Country for photos with no location' }).selectOption({ label: 'Italy' });
    const during = await makeJpeg(page, { name: 'gelato.jpg', takenAt: '2025-07-05T15:00:00' });
    const after = await makeJpeg(page, { name: 'home-again.jpg', takenAt: '2025-08-20T10:00:00' });
    await panel.getByLabel(/choose photos/i).setInputFiles([during, after]);

    const review = panel.locator('[data-upload-trips="ready"]');
    const italy = review.getByRole('checkbox', { name: /Add 1 photo to Italian summer/ });
    await expect(italy).toBeChecked();
    await expect(review).toContainText('The other photo goes in on no trip.');
    await review.getByRole('button', { name: 'Upload 2 photos' }).click();
    await expect(panel.getByRole('listitem').filter({ hasText: 'gelato.jpg' })).toContainText('Added');
    await expect(panel.getByRole('listitem').filter({ hasText: 'home-again.jpg' })).toContainText('Added');

    const store = await storeOf(page);
    const added = store.photos.filter((p) => p.mapId === 'map-home' && p.takenAt?.startsWith('2025-0') && p.countryCode === 'IT' && !p.latitude);
    expect(added.map((p) => p.tripId ?? null).sort()).toEqual([null, 'trip-italy']);
  });

  test('a trip’s page lists what was seen on it: landmarks and Life’s One Shots', async ({ page }) => {
    await openMap(page);
    await goInApp(page, '/trips/trip-world');
    const seen = page.locator('[data-trip-seen]');
    await expect(seen).toBeVisible(AFTER_THE_MAP);
    // Ticked at the trip's stops
    await expect(seen.locator('[data-seen-landmark="petra"]')).toContainText('Petra');
    await expect(seen.locator('[data-seen-landmark="taj-mahal"]')).toBeVisible();
    // Seen in Tanzania during the trip
    for (const key of ['lion', 'african-elephant', 'giraffe']) await expect(seen.locator(`[data-seen-one-shot="${key}"]`)).toBeVisible();

    // A photo stamped on the trip
    await goInApp(page, '/trips/trip-italy');
    await expect(page.locator('[data-trip-seen] [data-seen-landmark="colosseum"]')).toBeVisible(AFTER_THE_MAP);
  });

  test('the folder scan puts photos on the trip they were taken on, and makes a trip of the rest', async ({ page }, testInfo) => {
    await openMap(page);
    await goInApp(page, '/scan?map=map-home');
    await expect(page.locator('[data-scan-folder]')).toBeAttached(AFTER_THE_MAP);

    const folder = testInfo.outputPath('trip-photos');
    fs.rmSync(folder, { recursive: true, force: true });
    fs.mkdirSync(folder, { recursive: true });
    const photos = [
      { name: 'rome.jpg', gps: ROME, takenAt: '2025-07-04T11:00:00' },
      // Eight photos in Berlin over three days in 2011: a trip of their own
      ...Array.from({ length: 8 }, (_, i) => ({ name: `berlin-${i}.jpg`, gps: BERLIN, takenAt: `2011-05-0${2 + (i % 3)}T1${i}:00:00` })),
    ];
    for (const { name, gps, takenAt } of photos) fs.writeFileSync(path.join(folder, name), (await makeJpeg(page, { name, gps, takenAt })).buffer);
    await page.locator('[data-scan-folder]').setInputFiles(folder);
    await expect(page.locator('[data-scan-found]')).toHaveAttribute('data-scan-found', '9');
    // Only Germany is new: Italy is on the map already (22 Dec 2026); adding it opens the upload step
    await page.getByRole('button', { name: 'Add 1 country to my map' }).click();
    await expect(page.locator('[data-scan-saved]')).toBeAttached();
    await expect(page.locator('[data-scan-step="upload"]')).toHaveAttribute('data-step-open', 'true');

    const trips = page.locator('[data-scan-trips]');
    await expect(trips.getByRole('checkbox', { name: /Put 1 photo on Italian summer/ })).toBeChecked();
    const newTrip = trips.getByRole('checkbox', { name: /Make a trip: Germany 2011/ });
    await expect(newTrip).not.toBeChecked();
    await newTrip.check();
    await page.getByRole('button', { name: 'Upload 9 photos' }).click();
    await expect(page.locator('[data-scan-stage]')).toHaveAttribute('data-scan-stage', 'done', { timeout: 60_000 });

    const store = await storeOf(page);
    const germany = store.trips.find((t) => t.mapId === 'map-home' && t.title === 'Germany 2011');
    expect(germany).toMatchObject({ status: 'COMPLETED', startDate: '2011-05-02', endDate: '2011-05-04' });
    const scannedPhotos = store.photos.filter((p) => p.mapId === 'map-home' && /^scan:photo:/.test(p.importedFrom ?? ''));
    expect(scannedPhotos.filter((p) => p.tripId === germany.id)).toHaveLength(8);
    expect(scannedPhotos.filter((p) => p.tripId === 'trip-italy')).toHaveLength(1);
  });
});
