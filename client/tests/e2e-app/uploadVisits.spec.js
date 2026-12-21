import { test, expect, makeJpeg, openMap, openSettings, openTool, openUploader } from './fixtures.js';

// A photo uploaded on the map dates the country it puts there and celebrates it (22 Dec 2026, the
// user's wish: as the photo scan does; the server's markPhotoPlaceInDB, the mock's markPhotoPlace,
// MapExperience's uploadBatchDone). Every other test starts with celebrations off (fixtures.js).
test.use({ celebrations: true });

const NAIROBI = { latitude: -1.2864, longitude: 36.8172 };
const fileInput = (panel) => panel.getByLabel(/choose photos/i);
const celebrationOf = (page, name) => page.getByRole('dialog', { name, exact: true }).and(page.locator('[data-celebration]'));

test('a photo from a new country celebrates it, and dates its first visit from the photos', async ({ page }) => {
  await openMap(page);
  // Kenya isn't on the demo map: two photos of it, the older taken on 4 May 2019
  const panel = await openUploader(page);
  await fileInput(panel).setInputFiles([
    await makeJpeg(page, { name: 'nairobi-later.jpg', gps: NAIROBI, takenAt: '2019-05-09T10:00:00' }),
    await makeJpeg(page, { name: 'nairobi-first.jpg', gps: NAIROBI, takenAt: '2019-05-04T23:30:00' }),
  ]);
  for (const name of ['nairobi-later.jpg', 'nairobi-first.jpg']) {
    await expect(panel.getByRole('listitem').filter({ hasText: name })).toContainText('Added');
  }

  // Its celebration, once, with its entry stamp dated by the earlier photo
  const party = celebrationOf(page, 'You visited Kenya!');
  await expect(party).toBeVisible();
  await expect(party.locator('[data-celebration-stamp]')).toContainText('4 MAY 2019');
  await party.getByRole('button', { name: 'Carry on' }).click();
  await expect(page.locator('[data-celebration]')).toHaveCount(0);

  // Kenya's ticket: visited, first went the day the first photo was taken
  const list = await openTool(page, 'Country list', 'Countries');
  await list.getByRole('button', { name: 'Kenya', exact: true }).click();
  const ticket = page.getByRole('dialog', { name: 'Kenya' });
  await expect(ticket.getByLabel('First went')).toHaveValue('2019-05-04');
});

// Celebrations queue in order: a batch in France (on the demo map) then one in Kenya shows Kenya's
// first, so France's batch celebrated nothing
test('a photo in a country already visited celebrates nothing', async ({ page }) => {
  await openMap(page);
  const panel = await openUploader(page);
  await fileInput(panel).setInputFiles(await makeJpeg(page, { name: 'paris.jpg', gps: { latitude: 48.8584, longitude: 2.2945 }, takenAt: '2024-06-01T10:00:00' }));
  await expect(panel.getByRole('listitem').filter({ hasText: 'paris.jpg' })).toContainText('Added');
  await fileInput(panel).setInputFiles(await makeJpeg(page, { name: 'nairobi.jpg', gps: NAIROBI, takenAt: '2019-05-04T10:00:00' }));
  await expect(panel.getByRole('listitem').filter({ hasText: 'nairobi.jpg' })).toContainText('Added');
  await expect(celebrationOf(page, 'You visited Kenya!')).toBeVisible();
  await expect(page.locator('[data-celebration]')).toHaveCount(1);
});

// 22 Dec 2026, the user's wish: Settings' Import and download has the ways to add photos too, for
// anyone lost on a big site; closing the upload panel comes back to Settings
test('Settings’ Import and download adds photos, and scans a folder for this map', async ({ page }) => {
  await openMap(page);
  const { settings, part } = await openSettings(page, 'Import and download');
  await expect(part.getByRole('heading', { name: 'Add your photos' })).toBeVisible();
  await part.getByRole('button', { name: 'Add photos', exact: true }).click();
  const panel = page.getByRole('dialog', { name: 'Add photos', exact: true });
  await expect(panel).toBeVisible();
  await expect(settings).toBeHidden();
  await panel.getByRole('button', { name: /^Close/ }).first().click();
  await expect(panel).toBeHidden();
  await expect(settings).toBeVisible();
  await expect(settings.getByRole('heading', { name: 'Add your photos' })).toBeVisible();
  await settings.getByRole('link', { name: 'Scan a folder of photos' }).click();
  await expect(page).toHaveURL(/\/scan\?map=map-home$/);
});

// 22 Dec 2026, the user's report: a photo at the North Pole marked it visited with no celebration
// ("the poles need that too"); its first visit dated by the photo too
test('a photo at the North Pole celebrates it, as a country, and dates it', async ({ page }) => {
  page.on('pageerror', (err) => console.log('pageerror', err.message));
  page.on('console', (msg) => msg.type() === 'error' && console.log('console', msg.text()));
  await openMap(page);
  const panel = await openUploader(page);
  await fileInput(panel).setInputFiles(await makeJpeg(page, { name: 'pole.jpg', gps: { latitude: 89.95, longitude: 15 }, takenAt: '2011-04-15T12:00:00' }));
  await expect(panel.getByRole('listitem').filter({ hasText: 'pole.jpg' })).toContainText('Added');
  const party = celebrationOf(page, 'You visited the North Pole!');
  await expect(party).toBeVisible();
  await expect(party.locator('[data-celebration-stamp]')).toContainText('15 APR 2011');
  await party.getByRole('button', { name: 'Carry on' }).click();
  const list = await openTool(page, 'Country list', 'Countries');
  await list.getByRole('button', { name: 'North Pole', exact: true }).click();
  await expect(page.getByRole('dialog', { name: 'North Pole' }).getByLabel('First went')).toHaveValue('2011-04-15');
});
