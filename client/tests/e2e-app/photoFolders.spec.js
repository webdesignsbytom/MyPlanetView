import fs from 'node:fs';
import path from 'node:path';
import { test, expect, MOCK_STORE_KEY, goInApp, makeJpeg, openMap, openTool, openUploader } from './fixtures.js';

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
  test('the photo album shows its photos by date taken, by country and by trip', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const album = await openTool(page, 'Photo album', 'Photo album');
    const views = album.getByRole('group', { name: 'Show the photos' });
    await expect(views.getByRole('button', { name: 'Newest added' })).toHaveAttribute('aria-pressed', 'true');

    // By date taken: newest first, under month headings
    await views.getByRole('button', { name: 'By date taken' }).click();
    await expect(album.locator('[data-photo-heading]').first()).toHaveAttribute('data-photo-heading', 'February 2026');
    await expect(album.locator('[data-photo-heading="July 2025"]').getByRole('button', { name: /^Open / })).toHaveCount(3);

    // By country: a folder each; France's opens with an album per trip
    await views.getByRole('button', { name: 'By country' }).click();
    const france = album.locator('[data-photo-folder="FR"]');
    await expect(france).toContainText('France');
    await expect(france).toContainText('3 photos');
    await france.click();
    const folder = album.locator('[data-album-folder="FR"]');
    await expect(folder.getByRole('heading', { name: 'France' })).toBeVisible();
    await expect(folder.getByRole('button', { name: /^Open / })).toHaveCount(3);
    const trips = folder.getByRole('group', { name: 'France’s trips' });
    await expect(trips.getByRole('button')).toHaveText(['Every photo (3)', 'Paris in spring (2)', 'Paris again (1)']);
    await trips.getByRole('button', { name: 'Paris again (1)' }).click();
    await expect(folder.getByRole('button', { name: /^Open / })).toHaveCount(1);
    await folder.getByRole('button', { name: 'All countries' }).click();
    await expect(france).toBeVisible();

    // By trip: newest first, then the photos on no trip
    await views.getByRole('button', { name: 'By trip' }).click();
    const tripFolders = album.locator('[data-photo-folder]');
    await expect(tripFolders.first()).toContainText('Venice for Carnival');
    await expect(tripFolders.last()).toContainText('Not on a trip');
    await expect(tripFolders.last()).toContainText('3 photos');
    await tripFolders.last().click();
    await expect(album.locator('[data-album-folder="none"]').getByRole('button', { name: /^Open / })).toHaveCount(3);

    // The choice is kept for the visit
    await album.getByRole('button', { name: 'Close Photo album' }).click();
    const again = await openTool(page, 'Photo album', 'Photo album');
    await expect(again.getByRole('group', { name: 'Show the photos' }).getByRole('button', { name: 'By trip' })).toHaveAttribute('aria-pressed', 'true');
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
    await page.getByRole('button', { name: 'Colour in 2 countries' }).click();
    await expect(page.locator('[data-scan-saved]')).toBeVisible();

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
