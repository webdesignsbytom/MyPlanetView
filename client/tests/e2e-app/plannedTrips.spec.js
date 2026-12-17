import { test, expect, HOME_MAP, HOME_SHARE_CODE, goInApp, mapReady, openMap, openTool, pressCountry, pressTool, sharedMapReady } from './fixtures.js';

// Planned trips on the map (22 Nov 2026, the user's wish): a place a planned trip goes to gets
// its own outline (never a visited one, whose look stays as it is), the map key says so, its
// ticket lists the trip, and "Plan a trip" on a ticket starts one with the place as its first
// stop. Never on a share link.

const outlined = (page, code) => page.locator(`[data-code="${code}"][data-planned]`);
const mapKey = (page) => page.getByRole('list', { name: 'Map key' });

test('a planned trip’s places are outlined, listed on their tickets, and a trip is planned from one', async ({ page }) => {
  await openMap(page);
  // The seed's "Japan in spring" (planned, stops in Japan, which is "want to go")
  await expect(outlined(page, 'JP')).toHaveCount(1);
  await expect(mapKey(page).getByText('Planned trip')).toBeVisible();
  // A visited country keeps its look; one with no trip has no outline
  await expect(outlined(page, 'FR')).toHaveCount(0);
  await expect(outlined(page, 'DE')).toHaveCount(0);

  await pressCountry(page, 'JP');
  const japan = page.getByRole('dialog', { name: 'Japan', exact: true });
  await expect(japan.getByRole('heading', { name: 'Planned trip' })).toBeVisible();
  await expect(japan.getByRole('link', { name: 'Japan in spring' })).toHaveAttribute('href', /\/trips\//);
  await japan.getByRole('button', { name: /^Close/ }).click();

  // Germany: "Plan a trip" opens the planning panel titled for it, and the trip starts there
  await pressCountry(page, 'DE');
  const germany = page.getByRole('dialog', { name: 'Germany', exact: true });
  await expect(germany.getByRole('region', { name: /Planned trip/ })).toHaveCount(0);
  await germany.getByRole('button', { name: 'Plan a trip' }).click();
  const plan = page.getByRole('dialog', { name: 'Plan a trip', exact: true });
  await expect(plan.getByText('A trip to Germany: it starts with Germany as its first stop')).toBeVisible();
  await expect(plan.getByRole('textbox', { name: 'Title' })).toHaveValue('Trip to Germany');
  await plan.getByLabel(/^From/).fill('2027-09-01');
  await plan.getByLabel(/^To\b/).fill('2027-09-08');
  await plan.getByRole('button', { name: 'Create', exact: true }).click();

  await expect(page).toHaveURL(/\/trips\/[^/]+$/);
  await expect(page.getByRole('heading', { level: 1, name: 'Trip to Germany' })).toBeVisible();
  await expect(page.getByRole('region', { name: 'Stops' }).getByRole('listitem').filter({ hasText: 'Germany' })).toHaveCount(1);

  // Back on the map, Germany is outlined too
  await page.getByRole('link', { name: `Back to ${HOME_MAP}` }).click();
  await mapReady(page);
  await expect(outlined(page, 'DE')).toHaveCount(1);
});

// 15 Dec 2026, the user's report: "the gap between these 3 things isnt even" (the trip planned
// there, the moments and the album): twice the ticket's gap above the first, the ticket's gap
// between them, and the words as far apart, the folded headings being 2rem buttons
test('the trip planned to a place, its moments and its album are evenly spaced on its ticket', { tag: '@phone' }, async ({ page }) => {
  const openFrance = async () => {
    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('button', { name: 'France', exact: true }).click();
    return page.getByRole('dialog', { name: 'France', exact: true });
  };
  await openMap(page);
  let france = await openFrance();
  await france.getByRole('button', { name: 'Plan a trip' }).click();
  await page.getByRole('dialog', { name: 'Plan a trip', exact: true }).getByRole('button', { name: 'Create', exact: true }).click();
  await expect(page).toHaveURL(/\/trips\/[^/]+$/);
  await page.getByRole('link', { name: `Back to ${HOME_MAP}` }).click();
  await mapReady(page);

  france = await openFrance();
  const planned = france.locator('[data-planned-trips]');
  await expect(planned.getByRole('link', { name: 'Trip to France' })).toBeVisible();
  // The room above the first of them, none above the rest
  await expect(planned).toHaveCSS('padding-top', '16px');
  await expect(france.locator('[data-ticket-list="moments"]')).toHaveCSS('padding-top', '0px');
  await expect(france.locator('[data-ticket-list="album"]')).toHaveCSS('padding-top', '0px');
  // Folded, as in the user's picture
  await france.locator('[data-moments-toggle]').click();
  await france.locator('[data-album-toggle]').click();
  await expect(france.locator('[data-album-toggle]')).toHaveAttribute('aria-expanded', 'false');
  // The words' own boxes, a line each
  const words = (locator) =>
    locator.evaluate((el) => {
      const range = document.createRange();
      range.selectNodeContents(el);
      const box = range.getBoundingClientRect();
      return { top: box.top, bottom: box.bottom };
    });
  const trip = await words(planned.getByRole('listitem').last());
  const moments = await words(france.locator('[data-moments-toggle]'));
  const album = await words(france.locator('[data-album-toggle]'));
  expect(Math.abs(moments.top - trip.bottom - (album.top - moments.bottom))).toBeLessThanOrEqual(2);
});

test('a share link shows no planned trips', async ({ page }) => {
  await openMap(page);
  await expect(outlined(page, 'JP')).toHaveCount(1);
  await pressTool(page, 'Share this map');
  const dialog = page.getByRole('dialog', { name: `Share ${HOME_MAP}` });
  await dialog.getByRole('combobox', { name: 'General access' }).selectOption('Anyone with the link');
  await expect(dialog.getByRole('combobox', { name: 'General access' })).toHaveValue('ANYONE_WITH_LINK');
  await dialog.getByRole('button', { name: 'Close', exact: true }).click();

  await goInApp(page, `/shared/${HOME_SHARE_CODE}`);
  await sharedMapReady(page);
  await expect(page).toHaveURL(new RegExp(`/shared/${HOME_SHARE_CODE}$`));
  await mapReady(page);
  await expect(page.locator('[data-code="JP"]').first()).toBeAttached();
  await expect(page.locator('[data-planned]')).toHaveCount(0);
  await expect(mapKey(page).getByText('Planned trip')).toHaveCount(0);
});
