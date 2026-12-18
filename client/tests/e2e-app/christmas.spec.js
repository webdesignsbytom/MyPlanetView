import { test, expect, openMap, openSettings, openTool, mapReady, settingsPart } from './fixtures.js';
import { MAP_SETTINGS_STORAGE_KEY } from '../../src/utils/map/mapSettings.js';

// The Christmas map (3 Dec 2026, the user's wish): every country snow on a dark winter sea, the
// places been to wrapped in red Christmas paper with gold stripes (lived in, green), or switched
// round, the places not been to. Offered in December and January, chosen by the owner or a
// co-owner, and gone in February, the map's own style and look back. From 1 December a pop-up
// offers it once a season. Every other test starts as if this December's had shown
// (fixtures.js `christmasInvite`).
test.use({ christmasInvite: true });

const DECEMBER = new Date('2026-12-03T12:00:00');
const FEBRUARY = new Date('2027-02-01T12:00:00');

const frame = (page) => page.locator('[data-map-page]');
const invite = (page) => page.getByRole('dialog', { name: 'Try the Christmas theme', exact: true });
const fillOf = (page, code) => page.locator(`svg [data-code="${code}"][data-status]`).first().evaluate((el) => getComputedStyle(el).fill);
// The year the map last offered it, as this browser keeps the viewer's settings
const askedYear = (page) => page.evaluate((key) => JSON.parse(localStorage.getItem(key) || '{}').christmasAsked ?? null, MAP_SETTINGS_STORAGE_KEY);

test('offers the Christmas map in December, and "Try it" wraps the places been to', { tag: '@phone' }, async ({ page }) => {
  await page.clock.setFixedTime(DECEMBER);
  await openMap(page);
  const dialog = invite(page);
  await expect(dialog).toBeVisible();
  // The snowy map's picture, and what changes for how long
  await expect(dialog.getByRole('img', { name: /wrapped in red Christmas paper/ })).toBeVisible();
  await expect(dialog).toContainText('Until the end of January');
  await expect.poll(() => askedYear(page)).toBe(2026);

  await dialog.getByRole('button', { name: 'Try it', exact: true }).click();
  await expect(dialog).toBeHidden();
  await expect(frame(page)).toHaveAttribute('data-map-style', 'christmas');
  await expect(frame(page)).toHaveAttribute('data-christmas', 'visited');
  // France, visited, in red paper; Ireland, lived in, in green; Germany, never been to, in snow
  await expect.poll(() => fillOf(page, 'FR')).toContain('mpv-xmas-red');
  await expect.poll(() => fillOf(page, 'IE')).toContain('mpv-xmas-green');
  expect(await fillOf(page, 'DE')).not.toContain('mpv-xmas');
  // The paper stays on while the map moves (3 Dec 2026, the user's report of glitches: it went
  // flat as the map moved and popped back as it stopped)
  const worldMap = page.getByRole('application', { name: /: world map$/ });
  await worldMap.evaluate((svg) => svg.setAttribute('data-moving', ''));
  expect(await fillOf(page, 'FR')).toContain('mpv-xmas-red');
  await worldMap.evaluate((svg) => svg.removeAttribute('data-moving'));
  // The snow banked along the coasts: one picture over the land, no filter
  await expect(worldMap.locator('image[data-snow-banks]')).toBeAttached();
  await expect(worldMap.locator('filter#mpv-snow')).toHaveCount(0);
  // The flakes ride on the animated sea, and stay still with reduced motion (as the tests run)
  await expect(page.locator('[data-snowfall]')).toBeAttached();
  await expect(page.locator('[data-snowfall]')).toBeHidden();

  // Saved for everyone: still Christmas after a reload, and not asked again this season
  await page.reload();
  await mapReady(page);
  await expect(frame(page)).toHaveAttribute('data-map-style', 'christmas');
  await expect(invite(page)).toHaveCount(0);
});

test('switches it round in Settings, and another style ends it', async ({ page }) => {
  await page.clock.setFixedTime(DECEMBER);
  await openMap(page);
  await invite(page).getByRole('button', { name: 'Try it', exact: true }).click();

  // In Visited places, in the visited look's place (18 Dec 2026, the user's redesign of Settings)
  const { settings, part: visited } = await openSettings(page, 'Visited places');
  const section = visited.locator('[data-christmas-settings]');
  await expect(section).toContainText('Until 31 January');
  // Its own colours and finish wait for February: their sections aren't shown meanwhile
  await expect(settings.locator('[data-visited-look-editor]')).toHaveCount(0);
  await section.getByLabel(/^Switch it round/).check();
  await expect(frame(page)).toHaveAttribute('data-christmas', 'unvisited');
  await expect.poll(() => fillOf(page, 'DE')).toContain('mpv-xmas-red');
  expect(await fillOf(page, 'FR')).not.toContain('mpv-xmas');

  // Another style ends it at once
  await (await settingsPart(settings, 'Map style')).getByText('World map', { exact: true }).click();
  await expect(frame(page)).toHaveAttribute('data-map-style', 'animated');
  await expect(frame(page)).not.toHaveAttribute('data-christmas', /.*/);
  await expect(section).toHaveCount(0);
});

test('"No thanks" closes it for the season', async ({ page }) => {
  await page.clock.setFixedTime(DECEMBER);
  await openMap(page);
  await invite(page).getByRole('button', { name: 'No thanks', exact: true }).click();
  await expect(invite(page)).toHaveCount(0);
  await expect(frame(page)).toHaveAttribute('data-map-style', 'animated');
  await expect.poll(() => askedYear(page)).toBe(2026);
  await page.reload();
  await mapReady(page);
  // It would have shown by the time Settings opens, as the map's own dialogs have settled
  await openTool(page, 'Map settings', 'Settings');
  await expect(invite(page)).toHaveCount(0);
});

test('in February the map is in its own style again, and Christmas isn’t offered', async ({ page }) => {
  await page.clock.setFixedTime(DECEMBER);
  await openMap(page);
  await invite(page).getByRole('button', { name: 'Try it', exact: true }).click();
  await expect(frame(page)).toHaveAttribute('data-map-style', 'christmas');

  await page.clock.setFixedTime(FEBRUARY);
  await page.reload();
  await mapReady(page);
  await expect(frame(page)).toHaveAttribute('data-map-style', 'animated');
  await expect(frame(page)).not.toHaveAttribute('data-christmas', /.*/);
  const settings = await openTool(page, 'Map settings', 'Settings');
  await expect(settings.locator('label[data-map-style="christmas"]')).toHaveCount(0);
  await expect(invite(page)).toHaveCount(0);
});
