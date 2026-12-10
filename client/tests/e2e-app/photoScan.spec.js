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

// Leaving the map for the scan: on the dev server the next page's code queues behind the
// map's idle preloads (about 1,770 landmark-model picture modules), as vs.spec.js says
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
  await expect(page.getByRole('heading', { level: 1, name: 'Colour in your map from your photos' })).toBeVisible(AFTER_THE_MAP);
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

  // Step 2: the countries, the earliest first, all ticked; Italy is on the map already
  await expect(page.locator('[data-scan-country]')).toHaveCount(2);
  await expect(page.locator('[data-scan-country]').first()).toHaveAttribute('data-scan-country', 'IT');
  await expect(country(page, 'IT')).toContainText('Italy · on your map');
  await expect(country(page, 'IT')).toContainText('1 photo, 1 Jul 2008');
  await expect(country(page, 'DE')).toContainText('2 photos, 2 May 2011 – 3 May 2011');
  await expect(country(page, 'DE').getByRole('checkbox')).toBeChecked();
  await expect(page.getByRole('combobox', { name: 'Colour them in on' })).toHaveValue('map-home');
  await page.getByRole('button', { name: 'Colour in 2 countries' }).click();
  await expect(page.locator('[data-scan-saved]')).toContainText('1 country coloured in, 2 countries given their first visit from your photos.');

  // Step 3: Germany's two photos only
  await expect(upload(page, 'DE')).toHaveAttribute('data-scan-sends', '2');
  await upload(page, 'IT').getByRole('checkbox').uncheck();
  await page.getByRole('button', { name: 'Upload 2 photos' }).click();
  const progress = page.locator('[data-scan-stage]');
  await expect(progress).toHaveAttribute('data-scan-stage', 'done', { timeout: 60_000 });
  await expect(page.locator('[data-scan-sent]')).toHaveAttribute('data-scan-sent', '2');

  // Scanned again in the same visit (mock mode's uploads last as long as the page): nothing twice
  await goInApp(page, '/scan?map=map-home');
  await expect(page.locator('[data-scan-folder]')).toBeAttached(AFTER_THE_MAP);
  await page.locator('[data-scan-folder]').setInputFiles(folder);
  await page.getByRole('button', { name: 'Colour in 2 countries' }).click();
  await expect(page.locator('[data-scan-saved]')).toContainText('They were all on your map already.');
  await expect(upload(page, 'DE')).toHaveAttribute('data-scan-sends', '0');
  await expect(upload(page, 'DE')).toContainText('nothing to upload, 2 on the map already');

  // On the map: Germany visited, first in May 2011, with its two photos; Italy first in 2008
  await page.getByRole('link', { name: 'Open the map' }).click();
  await expect(page.getByRole('application', { name: /: world map$/ })).toBeVisible(AFTER_THE_MAP);
  const countries = await openTool(page, 'Country list', 'Countries');
  await countries.getByRole('searchbox', { name: 'Search countries' }).fill('germany');
  await countries.getByRole('button', { name: 'Germany', exact: true }).click();
  const germany = page.getByRole('dialog', { name: 'Germany' });
  await expect(germany.getByLabel('First went')).toHaveValue('2011-05-02');
  await expect(germany.getByRole('region', { name: 'Photos' }).getByRole('button', { name: /^Open / })).toHaveCount(2, { timeout: 15_000 });
  const store = await page.evaluate((key) => JSON.parse(localStorage.getItem(key)), MOCK_STORE_KEY);
  expect(store.visits.find((v) => v.mapId === 'map-home' && v.countryCode === 'IT').firstVisitedOn).toBe('2008-07-01');
  expect(store.photos.filter((p) => p.mapId === 'map-home' && /^scan:photo:[0-9a-f]{32}$/.test(p.importedFrom ?? ''))).toHaveLength(2);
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
  await page.getByRole('button', { name: 'Colour in 1 country' }).click();
  await expect(page.locator('[data-scan-saved]')).toBeVisible();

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
  const box = page.getByRole('checkbox', { name: 'Then scan a folder of my photos to colour in the countries I’ve been to' });
  await expect(box).not.toBeChecked();
  await box.check();
  await page.getByRole('button', { name: 'Start my map' }).click();
  await expect(page).toHaveURL(/\/scan\?map=map-home$/);
  await expect(page.getByRole('heading', { level: 1, name: 'Colour in your map from your photos' })).toBeVisible();
});
