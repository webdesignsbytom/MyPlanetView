import { test, expect, openMap, openSettings, openTool } from './fixtures.js';

// How far they've gone (docs/API.md "Stats"; 21 Nov 2026, the user's wish): the share of the
// world's countries, the days away and the distance on completed trips, and the place
// furthest from home, which the map's home (Settings, "This map") changes. The seeded map is the
// demo couple's travels (data/demoTravels.js): 11 completed trips, 282 days away, the longest
// "A year off: around the world" (190 days); Charlie, its owner, was born in the UK.

const tile = (stats, label) => stats.locator('div').filter({ has: stats.page().getByText(label, { exact: true }) }).last();

test('the statistics say how much of the world, the days away, the distance and the furthest place', async ({ page }) => {
  await openMap(page);
  const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  await expect(tile(stats, 'World coverage')).toContainText(/\d+(\.\d)?%/);
  await expect(tile(stats, 'World coverage')).toContainText(/of 22[69] countries/);
  await expect(tile(stats, 'Days away')).toContainText('282');
  // In miles, the map's home being in the UK (25 Nov 2026, the user's wish), never kilometres too
  // (15 Dec 2026, the user's wish: Settings chooses the unit)
  await expect(tile(stats, 'Distance travelled')).toContainText(/[1-9][\d,]* miles/);
  await expect(tile(stats, 'Distance travelled')).not.toContainText('km');
  await expect(tile(stats, 'Furthest from home')).toContainText(/miles from the United Kingdom/);
});

// 18 Dec 2026, the user's drawing: the world's share as a postmark, then the figures three to a
// row on every screen, phones too, each part lined up across its row, gold lines between the
// rows, and the distance travelled in the middle at the foot
test('the statistics are a postmark, then rows of three, then the distance in the middle', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  // Every figure there first: the World Heritage Sites come last, once the landmarks are known
  await expect(stats.locator('[data-world-coverage]')).toBeVisible();
  await expect(stats.getByText('Heritage sites', { exact: true })).toBeVisible();
  // Then everything measured together, in one go, so nothing moves between two measurements
  const layout = await stats.evaluate((panel) => {
    const box = (el) => el.getBoundingClientRect();
    const block = panel.querySelector('[data-stat-tiles]');
    const cells = [...block.querySelectorAll(':scope > dl:not([data-stats-distance]) [data-stat-tile]')];
    const distance = box(block.querySelector('[data-stats-distance] [data-stat-tile]'));
    const whole = box(panel);
    return {
      stampFoot: box(block.querySelector('[data-world-coverage] svg')).bottom,
      firstTop: box(cells[0]).top,
      tops: cells.map((cell) => Math.round(box(cell).top)),
      valueTops: cells.slice(3, 6).map((cell) => Math.round(box(cell.querySelector('dd')).top)),
      // The rows and the distance are the list's own; the postmark's words are inside its picture
      lists: block.querySelectorAll(':scope > dl').length,
      rules: block.querySelectorAll(':scope > [data-stats-rule]').length,
      distanceOff: Math.abs(distance.left + distance.width / 2 - (whole.left + whole.width / 2)),
      overflowing: [...panel.querySelectorAll('[data-stat-tile]')].filter((cell) => cell.scrollWidth > cell.clientWidth).length,
    };
  });
  // The postmark over the figures
  expect(layout.stampFoot).toBeLessThanOrEqual(layout.firstTop + 1);
  // Three across, the second row's values level, whichever name runs to two lines
  expect(layout.tops.filter((top) => top === layout.tops[0])).toHaveLength(3);
  expect(new Set(layout.valueTops).size).toBe(1);
  // A gold line between each row, and over the distance
  expect(layout.rules).toBe(layout.lists - 1);
  // The distance last, in the middle
  expect(layout.distanceOff).toBeLessThan(24);
  // Nothing sticks out of its place
  expect(layout.overflowing).toBe(0);
});

// Time away in more detail (23 Nov 2026, the user's wish): the longest trip, the days each
// year and in each country, and each traveller's days
test('the statistics name the longest trip and split the days away by year, country and person', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  await expect(tile(stats, 'Longest trip')).toContainText('190 days');
  await expect(tile(stats, 'Longest trip')).toContainText('A year off: around the world');

  // Ten years with a trip, the newest first: Venice and Vienna in 2026
  const years = stats.getByRole('region', { name: 'Days away each year' });
  await expect(years.getByRole('listitem')).toHaveCount(10);
  await expect(years.getByRole('listitem').first()).toContainText('2026');
  await expect(years.getByRole('listitem').first()).toContainText('9 days');

  // Three weeks in each of the year off's countries, the first of them by code: Cuba
  const places = stats.getByRole('region', { name: 'Days in each country' });
  await expect(places.getByRole('listitem').first()).toContainText('Cuba');
  await expect(places.getByRole('listitem').first()).toContainText('22 days');

  // Charlie went to Lisbon alone, Alex to Vienna
  const people = stats.getByRole('region', { name: 'Each traveller, from completed trips' });
  await expect(people.locator('[data-traveller-stats]').filter({ hasText: 'Charlie' })).toContainText('278 days');
  await expect(people.locator('[data-traveller-stats]').filter({ hasText: 'Alex' })).toContainText('277 days');
});

// 15 Dec 2026, the user's wishes: the two lists fold under an arrow on the right, every country
// at once; the buttons under "Share a picture of my map" two across
test('the days away fold under their headings, every country shown, and the buttons are two across', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  let stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  const places = stats.getByRole('region', { name: 'Days in each country' });
  await expect(places.getByRole('listitem').first()).toBeVisible();
  await expect(stats.getByRole('button', { name: /^Show all/ })).toHaveCount(0);
  const shown = await places.getByRole('listitem').count();
  expect(shown).toBeGreaterThan(6);

  // The arrow sits at the heading's far right
  const toggle = places.getByRole('button', { name: 'Days in each country' });
  const [heading, arrow] = await Promise.all([toggle.boundingBox(), toggle.locator('svg').boundingBox()]);
  expect(heading.x + heading.width - (arrow.x + arrow.width)).toBeLessThan(2);

  await expect(toggle).toHaveAttribute('aria-expanded', 'true');
  await toggle.click();
  await expect(toggle).toHaveAttribute('aria-expanded', 'false');
  // No focus ring after a click, even once a key is pressed (a screenshot's shortcut, say)
  const ring = () => toggle.evaluate((el) => getComputedStyle(el).outlineStyle);
  await page.keyboard.press('a');
  expect(await ring()).toBe('none');
  await expect(places.getByRole('listitem').first()).toBeHidden();
  // The year's list stays open
  await expect(stats.getByRole('region', { name: 'Days away each year' }).getByRole('listitem').first()).toBeVisible();

  // Two across: the share button alone, the rest in pairs
  const actions = stats.locator('[data-stats-actions] > *');
  const tops = await actions.evaluateAll((all) => all.map((a) => Math.round(a.getBoundingClientRect().top)));
  expect(tops.filter((top) => top === tops[0])).toHaveLength(2);
  await expect(stats.locator('[data-stats-actions]').getByText('Share a picture of my map')).toHaveCount(0);

  // Closed and opened again in the same visit, the country list is still folded
  await stats.getByRole('button', { name: 'Close Travel statistics' }).click();
  stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  await expect(stats.getByRole('button', { name: 'Days in each country' })).toHaveAttribute('aria-expanded', 'false');
});

// 23 Nov 2026, the user's wish: an optional date of birth, asked when people are added to a
// map (Settings), never at sign-up (the welcome page)
test('a date of birth set in Settings gives a traveller the share of their life away; sign-up never asks', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  // Settings' "This map" (18 Dec 2026, the user's redesign of Settings)
  const { settings } = await openSettings(page, 'This map');
  const born = settings.locator('#traveller-0-born-on');
  await expect(born).toHaveAttribute('type', 'date');
  // The seed's (data/demoTravels.js), changed
  await expect(born).toHaveValue('1990-01-14');
  await born.fill('2025-01-01');
  await settings.getByRole('button', { name: 'Save map' }).click();
  await expect(settings.getByText(/Saved/).first()).toBeVisible();
  await settings.getByRole('button', { name: 'Close Settings' }).click();

  const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  const people = stats.getByRole('region', { name: 'Each traveller, from completed trips' });
  await expect(people.locator('[data-traveller-stats]').filter({ hasText: 'Charlie' })).toContainText(/278 days · \d+(\.\d)?% of their life/);
  // Alex's is the seed's: a small share of a longer life
  await expect(people.locator('[data-traveller-stats]').filter({ hasText: 'Alex' })).toContainText(/277 days · [0-9](\.\d)?% of their life/);

  // The welcome page, straight after sign-up, asks no date of birth
  await page.goto('/welcome');
  await expect(page.locator('#traveller-0-name')).toBeVisible();
  await expect(page.locator('#traveller-0-born-on')).toHaveCount(0);
});

test('the map’s home, set in Settings, is where the distances start', async ({ page }) => {
  await openMap(page);
  const { settings } = await openSettings(page, 'This map');
  const home = settings.getByRole('region', { name: 'Home country', exact: true });
  await expect(home.getByText(/Not set, home is the United Kingdom/)).toBeVisible();
  await home.getByLabel('Home country').selectOption({ label: 'Australia' });
  await expect(home.getByRole('status')).toContainText('Saved');
  await settings.getByRole('button', { name: 'Close Settings' }).click();

  const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  await expect(tile(stats, 'Furthest from home')).toContainText(/km from Australia/);
});

// 24 Nov 2026, the user's wish: "we need americans in miles always", a choice, and what the
// distance is like ("40000km ... once round the world", "380000 km ... the distance to the moon")
test('the distance travelled says what it’s like', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  // Every completed trip from home and back, around the world among them
  await expect(stats.locator('[data-distance-comparison]')).toHaveText('62,900 miles is about two and a half times round the world.');
});

test('a map whose home is in the United States shows miles; Settings can choose either', async ({ page }) => {
  await openMap(page);
  let { settings } = await openSettings(page, 'This map');
  const home = settings.getByRole('region', { name: 'Home country', exact: true });
  await home.getByLabel('Home country').selectOption({ label: 'United States' });
  await expect(home.getByRole('status')).toContainText('Saved');
  await settings.getByRole('button', { name: 'Close Settings' }).click();

  let stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  await expect(tile(stats, 'Distance travelled')).toContainText(/[1-9][\d,]* miles/);
  await expect(tile(stats, 'Distance travelled')).not.toContainText('km');
  await expect(tile(stats, 'Furthest from home')).toContainText(/miles from the United States/);
  await expect(stats.locator('[data-distance-comparison]')).toContainText(/^[\d,]+ miles is /);
  await stats.getByRole('button', { name: /^Close/ }).first().click();

  // Just kilometres or miles (25 Nov 2026, the user's wish), the home's ticked until one's chosen
  // In "Map overlays"
  ({ settings } = await openSettings(page, 'Map overlays'));
  const distances = settings.getByRole('group', { name: 'Distances' });
  await expect(distances.getByRole('radio')).toHaveCount(2);
  // Side by side on one row, on a phone too (19 Dec 2026, the user's wish)
  const [km, miles] = await Promise.all(['Kilometres', 'Miles'].map((name) => distances.getByText(name, { exact: true }).boundingBox()));
  expect(Math.abs(km.y - miles.y)).toBeLessThan(2);
  expect(miles.x).toBeGreaterThan(km.x + km.width);
  await expect(distances.getByLabel('Miles', { exact: true })).toBeChecked();
  await distances.getByText('Kilometres', { exact: true }).click();
  await expect(distances.getByLabel('Kilometres', { exact: true })).toBeChecked();
  await settings.getByRole('button', { name: 'Close Settings' }).click();
  stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  await expect(tile(stats, 'Distance travelled')).toContainText(/[1-9][\d,]* km/);
  await expect(tile(stats, 'Furthest from home')).toContainText(/km from the United States/);
});
