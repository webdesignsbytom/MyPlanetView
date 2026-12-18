import { test, expect, MOCK_STORE_KEY, openMap, openTool, showTools, toolbar } from './fixtures.js';

// Where to go next (22 Nov 2026, the user's wish): the map's "want to go" countries by the
// best time for each, from the country guides. The seeded map wants Japan, Peru and Iceland;
// in August Iceland and Peru are at their best, and Japan's next best month is October.

test('lists the want-to-go countries good now, then the rest at their next best month', async ({ page }) => {
  await page.clock.setFixedTime(new Date('2026-08-10T12:00:00'));
  await openMap(page);
  const panel = await openTool(page, 'Where to go next', 'Where to go next');

  const now = panel.getByRole('region', { name: 'Good in August' });
  await expect(now.locator('[data-where-next]')).toHaveCount(2);
  await expect(now.locator('[data-where-next]').nth(0)).toContainText('Iceland');
  await expect(now.locator('[data-where-next]').nth(0)).toContainText('Best time');
  await expect(now.locator('[data-where-next]').nth(1)).toContainText('Peru');

  const october = panel.getByRole('region', { name: 'October' });
  await expect(october.locator('[data-where-next]')).toHaveText([/Japan.*Best time.*Best: Mar–May, Oct–Nov/]);
  await expect(october.getByRole('link', { name: 'Read the guide' })).toHaveAttribute('href', '/countries/japan');

  // A country opens its ticket
  await october.getByRole('button', { name: 'Japan' }).click();
  await expect(page.getByRole('dialog', { name: 'Japan' })).toBeVisible();
});

// 15 Dec 2026, the user's report and wish: "December" ran out of its box at the foot of the
// panel, and next month goes beside it
test('links this month’s and next month’s ideas at its foot, each name inside its box', { tag: '@phone' }, async ({ page }) => {
  await page.clock.setFixedTime(new Date('2026-12-15T12:00:00'));
  await openMap(page);
  const panel = await openTool(page, 'Where to go next', 'Where to go next');
  const months = panel.getByRole('navigation', { name: 'Where to go, month by month' });
  await expect(months.getByText('More ideas for this month and next:')).toBeVisible();
  const links = months.getByRole('link');
  await expect(links).toHaveText(['December', 'January']);
  await expect(links.nth(0)).toHaveAttribute('href', '/where-to-go/december');
  await expect(links.nth(1)).toHaveAttribute('href', '/where-to-go/january');
  for (const link of await links.all()) {
    const { scroll, client } = await link.evaluate((el) => ({ scroll: el.scrollWidth, client: el.clientWidth }));
    expect(scroll).toBeLessThanOrEqual(client);
  }
  // Side by side
  const [a, b] = [await links.nth(0).boundingBox(), await links.nth(1).boundingBox()];
  expect(Math.abs(a.y - b.y)).toBeLessThan(1);
});

// 24 Nov 2026, the user's wish: the passport from here and from the country list
test('opens the passport from Where to go next and from the country list', async ({ page }) => {
  await openMap(page);
  const next = await openTool(page, 'Where to go next', 'Where to go next');
  // Just "Passport" here (19 Dec 2026, the user's wish); the country list's says "Open passport"
  await next.getByRole('link', { name: 'Passport', exact: true }).click();
  await expect(page).toHaveURL(/\/maps\/map-home\/passport$/);
  await expect(page.getByRole('region', { name: 'Passport book' })).toBeVisible();

  await openMap(page);
  const list = await openTool(page, 'Country list', 'Countries');
  // One of the list's buttons, two to a row since the photo scan and the capitals joined them:
  // in the same column as "Tick several countries", the same size
  const passport = list.getByRole('link', { name: 'Open passport' });
  const tick = list.getByRole('button', { name: 'Tick several countries' });
  const [a, b] = [await passport.boundingBox(), await tick.boundingBox()];
  expect(Math.abs(a.x - b.x)).toBeLessThan(1);
  expect(Math.abs(a.width - b.width)).toBeLessThan(1);
  expect(Math.abs(a.height - b.height)).toBeLessThan(1);
  await passport.click();
  await expect(page).toHaveURL(/\/maps\/map-home\/passport$/);
});

// 9 Dec 2026, the user's wish: the trips open from here, and the toolbar has no Trips stamp
test('"Plan a trip" beside "Passport" opens the trips, and the tools have no Trips', async ({ page }) => {
  await openMap(page);
  await showTools(page);
  await expect(toolbar(page).getByRole('button', { name: 'Where to go next', exact: true })).toBeVisible();
  await expect(toolbar(page).getByRole('button', { name: 'Trips', exact: true })).toHaveCount(0);
  const next = await openTool(page, 'Where to go next', 'Where to go next');
  const plan = next.getByRole('button', { name: 'Plan a trip' });
  // Level with the passport link, the same height
  const [a, b] = [await next.getByRole('link', { name: 'Passport', exact: true }).boundingBox(), await plan.boundingBox()];
  expect(Math.abs(a.y - b.y)).toBeLessThan(1);
  expect(Math.abs(a.height - b.height)).toBeLessThan(1);
  await plan.click();
  const trips = page.getByRole('dialog', { name: 'Trips', exact: true });
  await expect(trips).toBeVisible();
  await expect(trips.getByRole('button', { name: 'Plan a new trip' })).toBeVisible();
  await expect(page.getByRole('dialog', { name: 'Where to go next', exact: true })).toHaveCount(0);
});

// 27 Nov 2026, the user's wish: with nothing marked "want to go", a page in the middle of the
// panel (as the trips' empty one), not a line of text at the top
test('with nothing wanted, fills the panel with what to do, and opens the country list', async ({ page }) => {
  // The store is saved once mock mode has started on a page
  await openMap(page);
  await page.evaluate((key) => {
    const db = JSON.parse(localStorage.getItem(key));
    db.visits = db.visits.filter((v) => !(v.mapId === 'map-home' && v.status === 'WANT_TO_GO'));
    localStorage.setItem(key, JSON.stringify(db));
  }, MOCK_STORE_KEY);
  await openMap(page);
  const panel = await openTool(page, 'Where to go next', 'Where to go next');
  const empty = panel.getByRole('heading', { name: 'Where will you go?' });
  await expect(empty).toBeVisible();
  await expect(panel.getByText('Nothing is marked “Want to go” yet.', { exact: false })).toBeVisible();
  await expect(panel.getByRole('listitem')).toHaveText([
    'Mark a country “Want to go”, on the map or in the country list.',
    'See the best month for each, from our country guides.',
    'Plan the trip, and count down the days.',
  ]);
  // Centred in the panel, under the passport link
  const sheet = panel.locator('section:has(h3)');
  const [box, link, body] = await Promise.all([
    sheet.boundingBox(),
    panel.getByRole('link', { name: 'Passport', exact: true }).boundingBox(),
    panel.boundingBox(),
  ]);
  expect(box.y).toBeGreaterThan(link.y + link.height - 1);
  expect(box.y + box.height).toBeGreaterThan(body.y + body.height - 60);
  await panel.getByRole('button', { name: 'Open the country list' }).click();
  await expect(page.getByRole('dialog', { name: 'Countries', exact: true })).toBeVisible();
  await expect(page.getByRole('dialog', { name: 'Where to go next', exact: true })).toHaveCount(0);
});
