import fs from 'node:fs';
import path from 'node:path';
import { test, expect, MOCK_STORE_KEY, goInApp, makeJpeg, openMap, openTool } from './fixtures.js';

// The photo scan from a folder (job 17, 10 Dec 2026; docs/API.md "The photo scan"). A folder of
// photos with their GPS position and date (made here, as a camera writes them) is chosen on
// /scan and read in the browser: the countries found, each with its first day, are coloured in
// on the test user's map, then one country's photos are uploaded. Scanned again, nothing is
// sent twice. On Economy, the plan's 30 photos a country meets the upgrade dialog.

const BERLIN = { latitude: 52.52, longitude: 13.405 };
const ROME = { latitude: 41.9028, longitude: 12.4964 };
const PARIS = { latitude: 48.8566, longitude: 2.3522 };

/** Write `photos` (`[{ name, gps, takenAt }]`, a name may hold a subfolder) and any `others` into a new folder. */
async function photoFolder(page, testInfo, photos, others = []) {
  const folder = testInfo.outputPath('photos');
  fs.rmSync(folder, { recursive: true, force: true });
  for (const { name, gps, takenAt } of photos) {
    const target = path.join(folder, ...name.split('/'));
    fs.mkdirSync(path.dirname(target), { recursive: true });
    fs.writeFileSync(target, (await makeJpeg(page, { name: path.basename(target), gps, takenAt })).buffer);
  }
  for (const { name, data } of others) fs.writeFileSync(path.join(folder, name), data);
  return folder;
}

/** Change the saved demo data, then load the page again so mock mode reads it. */
async function editStore(page, edit) {
  await page.evaluate(
    ({ key, source }) => {
      const db = JSON.parse(localStorage.getItem(key));
      new Function('db', source)(db);
      localStorage.setItem(key, JSON.stringify(db));
    },
    { key: MOCK_STORE_KEY, source: `(${edit.toString()})(db);` },
  );
  await page.reload();
}

// Leaving the map for the scan: room for the map's idle preloads on a slow machine, as
// vs.spec.js says
const AFTER_THE_MAP = { timeout: 30_000 };

const scanned = (page) => page.locator('[data-scan-found]');
const country = (page, code) => page.locator(`[data-scan-country="${code}"]`);
const upload = (page, code) => page.locator(`[data-scan-upload="${code}"]`);

test('a folder’s photos colour in their countries with first visits, and a country’s photos are uploaded once', async ({ page }, testInfo) => {
  // From the map: the country list links to the scan for this map
  await openMap(page);
  const list = await openTool(page, 'Country list', 'Countries');
  await list.getByRole('link', { name: 'Scan your photos' }).click();
  await expect(page).toHaveURL(/\/scan\?map=map-home$/);
  await expect(page.getByRole('heading', { level: 1, name: 'Map your travels from your photos' })).toBeVisible(AFTER_THE_MAP);
  await expect(page.getByText('Your photos stay on your device unless you choose to upload them.')).toBeVisible();

  const folder = await photoFolder(
    page,
    testInfo,
    [
      { name: 'berlin-1.jpg', gps: BERLIN, takenAt: '2011-05-02T14:00:00' },
      { name: 'berlin-2.jpg', gps: BERLIN, takenAt: '2011-05-03T09:30:00' },
      { name: '2008 Rome/rome.jpg', gps: ROME, takenAt: '2008-07-01T18:00:00' },
      { name: 'no-place.jpg', takenAt: '2012-01-01T10:00:00' },
    ],
    [{ name: 'notes.txt', data: Buffer.from('hello') }],
  );
  await page.locator('[data-scan-folder]').setInputFiles(folder);

  // Step 1: what was read (the subfolder too); nothing uploaded
  await expect(scanned(page)).toHaveAttribute('data-scan-found', '3');
  const summary = page.locator('[data-scan-summary]');
  await expect(summary).toContainText('Read 4 photos.');
  await expect(summary).toContainText('1 photo with no location.');
  await expect(summary).toContainText('1 other file, not photos, left alone.');

  // Step 2: only the countries new to the map are ticked; Italy is on it already, named under them
  await expect(page.locator('[data-scan-country]')).toHaveCount(1);
  await expect(page.locator('[data-scan-country]').first()).toHaveAttribute('data-scan-country', 'DE');
  await expect(page.locator('[data-scan-already]')).toContainText('On your map already: Italy.');
  await expect(country(page, 'DE')).toContainText('2 photos, 2 May 2011 – 3 May 2011');
  await expect(country(page, 'DE').locator('input[type=checkbox]')).toBeChecked();
  // The photos with no location open their own step first: the countries' step is one tap away
  const countriesStep = page.locator('[data-scan-step-header="countries"]');
  if ((await countriesStep.getAttribute('aria-expanded')) !== 'true') await countriesStep.click();
  await page.getByRole('button', { name: 'Add 1 country to my map' }).click();
  await expect(page.locator('[data-scan-saved]')).toContainText('1 country added to your map, 2 countries given their first visit from your photos.');

  // Step 3: every country added or on the map goes, with no ticks: Germany's two photos and Italy's one
  await expect(upload(page, 'DE')).toHaveAttribute('data-scan-sends', '2');
  await page.getByRole('button', { name: 'Upload 3 photos' }).click();
  const progress = page.locator('[data-scan-stage]');
  await expect(progress).toHaveAttribute('data-scan-stage', 'done', { timeout: 60_000 });
  await expect(page.locator('[data-scan-sent]')).toHaveAttribute('data-scan-sent', '3');

  // Scanned again in the same visit (mock mode's uploads last as long as the page): nothing twice
  await goInApp(page, '/scan?map=map-home');
  await expect(page.locator('[data-scan-folder]')).toBeAttached(AFTER_THE_MAP);
  await page.locator('[data-scan-folder]').setInputFiles(folder);
  // Nothing new this time: straight on to the upload step
  const uploadStep = page.locator('[data-scan-step-header="upload"]');
  if ((await uploadStep.getAttribute('aria-expanded')) !== 'true') await uploadStep.click();
  await expect(page.locator('[data-scan-all-uploaded]')).toContainText('These photos are all on your map already.');

  // On the map: Germany visited, first in May 2011, with its two photos; Italy first in 2008
  // Nothing left to upload, so no result card with its link: back to the map inside the page, as the
  // mock's uploads last as long as the page does
  await goInApp(page, '/map');
  await expect(page.getByRole('application', { name: /: world map$/ })).toBeVisible(AFTER_THE_MAP);
  const countries = await openTool(page, 'Country list', 'Countries');
  await countries.getByRole('searchbox', { name: 'Search countries' }).fill('germany');
  await countries.getByRole('button', { name: 'Germany', exact: true }).click();
  const germany = page.getByRole('dialog', { name: 'Germany' });
  await expect(germany.getByLabel('First went')).toHaveValue('2011-05-02');
  await expect(germany.getByRole('region', { name: 'Album' }).getByRole('button', { name: /^Open / })).toHaveCount(2, { timeout: 15_000 });
  const store = await page.evaluate((key) => JSON.parse(localStorage.getItem(key)), MOCK_STORE_KEY);
  expect(store.visits.find((v) => v.mapId === 'map-home' && v.countryCode === 'IT').firstVisitedOn).toBe('2008-07-01');
  expect(store.photos.filter((p) => p.mapId === 'map-home' && /^scan:photo:[0-9a-f]{32}$/.test(p.importedFrom ?? ''))).toHaveLength(3);
});

test('on Economy, a full country meets the upgrade dialog', async ({ page }, testInfo) => {
  await openMap(page);
  // No subscription (Economy, 30 photos a country), and France at 29
  await editStore(page, (db) => {
    db.subscriptions = db.subscriptions.filter((s) => s.userId !== 'mock-user');
    const model = db.photos.find((p) => p.id === 'photo-eiffel');
    const have = db.photos.filter((p) => p.mapId === 'map-home' && p.countryCode === 'FR').length;
    for (let i = 0; i < 29 - have; i++) db.photos.push({ ...model, id: `photo-fill-${i}`, tripId: null, caption: `Paris ${i}`, countryPosition: 1000 + i });
  });
  await goInApp(page, '/scan?map=map-home');
  await expect(page.locator('[data-scan-folder]')).toBeAttached(AFTER_THE_MAP);
  const folder = await photoFolder(page, testInfo, [
    { name: 'paris-1.jpg', gps: PARIS, takenAt: '2009-04-10T10:00:00' },
    { name: 'paris-2.jpg', gps: PARIS, takenAt: '2009-04-11T10:00:00' },
  ]);
  await page.locator('[data-scan-folder]').setInputFiles(folder);
  // France is on the map already, with a first visit later than the photos: they date it
  await page.getByRole('button', { name: 'Make 10 Apr 2009 its first visit' }).click();
  // Its words, not that they show: the page goes on to the upload by itself once the map has
  // reloaded, closing this step (26 Dec 2026: toBeVisible missed that moment in CI)
  await expect(page.locator('[data-scan-saved]')).toContainText('1 country given its first visit from your photos');

  // Room for one: the older goes, the other stays on the device
  await expect(upload(page, 'FR')).toHaveAttribute('data-scan-sends', '1');
  await expect(upload(page, 'FR')).toContainText('1 photo to upload, 1 over the plan’s 30 a country');
  await expect(page.locator('[data-scan-over-cap]')).toContainText('This map keeps 30 photos of each country on its plan.');
  await page.getByRole('button', { name: 'Make room for more' }).click();
  const dialog = page.getByRole('dialog', { name: 'France is full' });
  await expect(dialog.getByText('29 of 30 photos of France on this map.')).toBeVisible();
  await expect(dialog.locator('[data-upgrade-plan]')).toHaveCount(2);
  await dialog.getByRole('button', { name: 'Not now' }).click();
  await expect(dialog).toBeHidden();

  // Uploading the one there's room for, then the dialog for the one left out
  await page.getByRole('button', { name: 'Upload 1 photo' }).click();
  await expect(page.locator('[data-scan-stage]')).toHaveAttribute('data-scan-stage', 'done', { timeout: 60_000 });
  await expect(page.locator('[data-scan-sent]')).toHaveAttribute('data-scan-sent', '1');
  await expect(page.locator('[data-scan-full]')).toHaveAttribute('data-scan-full', '1');
  await expect(page.getByRole('dialog', { name: 'France is full' })).toBeVisible();
});

test('the welcome page offers the scan after setting the map up', async ({ page }) => {
  await page.goto('/welcome');
  const box = page.getByRole('checkbox', { name: 'Then scan a folder of my photos to find the countries I’ve been to' });
  await expect(box).not.toBeChecked();
  await box.check();
  await page.getByRole('button', { name: 'Start my map' }).click();
  await expect(page).toHaveURL(/\/scan\?map=map-home$/);
  await expect(page.getByRole('heading', { level: 1, name: 'Map your travels from your photos' })).toBeVisible();
});
