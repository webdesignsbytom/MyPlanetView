import { test, expect, HOME_MAP, HOME_SHARE_CODE, goInApp, mapReady, openMap, openTool, openTrips, pressCountry, pressTool, sharedMapReady } from './fixtures.js';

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
  await expect(plan.locator('[data-plan-trip-first-stop]')).toHaveText('First stop: Germany');
  await expect(plan.getByRole('textbox', { name: 'Title' })).toHaveValue('Trip to Germany');
  await plan.getByLabel(/^From/).fill('2027-09-01');
  await plan.getByLabel(/^To\b/).fill('2027-09-08');
  await plan.getByRole('button', { name: 'Create trip', exact: true }).click();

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
  await page.getByRole('dialog', { name: 'Plan a trip', exact: true }).getByRole('button', { name: 'Create trip', exact: true }).click();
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

// 19 Dec 2026, the user's design: the planner "should work a lot like the one shot container", a
// dialog with the place's landmark across its top, "Plan a trip", its first stop on a ribbon, and
// the days each with a calendar and a word while empty
test('“Plan a trip” opens a dialog with the place’s landmark across its top and its first stop on a ribbon', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  // From the country list, as Peru is under the map's notes on a phone's opening view
  const list = await openTool(page, 'Country list', 'Countries');
  await list.getByRole('button', { name: 'Peru', exact: true }).click();
  const peru = page.getByRole('dialog', { name: 'Peru', exact: true });
  await peru.getByRole('button', { name: 'Plan a trip', exact: true }).click();
  const plan = page.getByRole('dialog', { name: 'Plan a trip', exact: true });
  await expect(plan).toHaveAttribute('aria-modal', 'true');
  // A dialog over the map, not a panel: the map isn't dimmed a second time under it
  await expect(page.locator('[data-map-scrim]')).toHaveCount(0);

  // Machu Picchu's photo, with the credit its licence asks for
  const picture = plan.locator('[data-plan-trip-picture]');
  await expect(picture).toHaveAttribute('data-plan-trip-picture', 'machu-picchu');
  await expect(picture.getByRole('img', { name: 'Machu Picchu' })).toHaveAttribute('src', /postcardPhotos\/machu-picchu-1200\.webp/);
  await expect(plan.locator('[data-plan-trip-credit]')).toContainText(/^Photo: .+, CC/);
  // The close stamp over the picture's top right corner; the title, the ribbon and the words under it
  const pictureBox = await picture.boundingBox();
  const closeBox = await plan.getByRole('button', { name: 'Close', exact: true }).boundingBox();
  expect(closeBox.y + closeBox.height).toBeLessThan(pictureBox.y + pictureBox.height / 2);
  expect(closeBox.x).toBeGreaterThan(pictureBox.x + pictureBox.width / 2);
  // The title over the picture's faded foot, as drawn
  const titleBox = await plan.getByRole('heading', { name: 'Plan a trip', exact: true }).boundingBox();
  expect(titleBox.y).toBeGreaterThan(pictureBox.y + pictureBox.height / 2);
  expect(titleBox.y).toBeLessThan(pictureBox.y + pictureBox.height);
  await expect(plan.locator('[data-plan-trip-first-stop]')).toHaveText('First stop: Peru');
  await expect(plan.getByText('Add more stops below, or on your trip page.')).toBeVisible();
  // The place is the first stop in the planner's list
  await expect(plan.getByRole('region', { name: /^Stops/ }).getByRole('listitem')).toHaveText([/Stop 1: Peru/]);
  // A narrow card as drawn (28rem), inside the screen, and the picture inside its gold lines
  const planBox = await plan.boundingBox();
  expect(planBox.width).toBeLessThanOrEqual(448.5);
  expect(planBox.y + planBox.height).toBeLessThanOrEqual(page.viewportSize().height);
  expect(pictureBox.x).toBeGreaterThan(planBox.x + 6);
  expect(pictureBox.y).toBeGreaterThan(planBox.y + 6);

  // The days: a word while empty, the day once there is one, side by side as drawn
  await expect(plan.locator('[data-trip-date-placeholder]')).toHaveText(['Start date', 'End date']);
  await plan.getByLabel(/^From/).fill('2027-09-01');
  await expect(plan.locator('[data-trip-date-placeholder]')).toHaveText(['End date']);
  const [from, to] = [await plan.getByLabel(/^From/).boundingBox(), await plan.getByLabel(/^To\b/).boundingBox()];
  expect(Math.abs(from.y - to.y)).toBeLessThan(1);
  // Cancel the navy and "Create trip" the burgundy, side by side and one size
  const cancel = plan.getByRole('button', { name: 'Cancel', exact: true });
  const create = plan.getByRole('button', { name: 'Create trip', exact: true });
  await expect(cancel).toHaveClass(/btn-paper/);
  await expect(create).toHaveClass(/btn-poster/);
  const [c, k] = [await cancel.boundingBox(), await create.boundingBox()];
  expect(Math.abs(c.y - k.y)).toBeLessThan(1);
  expect(Math.abs(c.height - k.height)).toBeLessThan(1);
  expect(Math.abs(c.width - k.width)).toBeLessThan(1);

  // Escape goes back to Peru's ticket, as the close stamp and Cancel do
  await page.keyboard.press('Escape');
  await expect(plan).toHaveCount(0);
  await expect(peru).toBeVisible();
});

// 19 Dec 2026, the user's wish: "we dont have anywhere to add a new location or stop … you can
// have multiple stops in a country or stops in many countries"
test('the planner takes stops in many countries and several in one, the first one’s picture at its top, and the trip keeps them in order', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const trips = await openTrips(page);
  await trips.getByRole('button', { name: 'Plan a new trip' }).click();
  const plan = page.getByRole('dialog', { name: 'Plan a trip', exact: true });
  await expect(plan.locator('[data-plan-trip-picture]')).toHaveAttribute('data-plan-trip-picture', 'world');
  await expect(plan.getByText('Add its stops below, or on your trip page.')).toBeVisible();
  await plan.getByRole('textbox', { name: 'Title' }).fill('Paris, Nice and Rome');

  const stops = plan.getByRole('region', { name: /^Stops/ });
  const addStop = async (country, { place, landmark, arrive } = {}) => {
    await stops.getByRole('button', { name: 'Add a stop', exact: true }).click();
    const form = stops.getByRole('region', { name: 'Add a stop' });
    // As a ticket's moment form: the plus a red cross while it's open, the focus on its country
    await expect(stops.getByRole('button', { name: 'Cancel the new stop' })).toHaveAttribute('aria-expanded', 'true');
    await expect(form.getByLabel(/^Country/)).toBeFocused();
    await form.getByLabel(/^Country/).selectOption(country);
    if (landmark) await form.getByLabel('Landmark').selectOption({ label: landmark });
    if (place) await form.getByLabel('Town or place').fill(place);
    if (arrive) await form.getByLabel('Arrive').fill(arrive);
    await form.getByRole('button', { name: 'Add stop', exact: true }).click();
    await expect(form).toHaveCount(0);
  };
  await addStop('FR', { place: 'Paris', arrive: '2027-05-01' });
  // The first stop names the ribbon and picks the picture
  await expect(plan.locator('[data-plan-trip-first-stop]')).toHaveText('First stop: France');
  await expect(plan.locator('[data-plan-trip-picture]')).toHaveAttribute('data-plan-trip-picture', 'eiffel-tower');
  await expect(plan.locator('[data-plan-trip-credit]')).toContainText(/^Photo: /);
  await addStop('FR', { place: 'Nice' });
  await addStop('IT', { landmark: 'Colosseum' });
  const rows = stops.getByRole('listitem');
  await expect(rows).toHaveText([/Stop 1: France — Paris/, /Stop 2: France — Nice/, /Stop 3: Italy — Colosseum/]);
  // Focus goes back to the way to add another
  await expect(stops.getByRole('button', { name: 'Add a stop', exact: true })).toBeFocused();

  // Rome first: the ribbon and the picture follow
  await rows.nth(2).getByRole('button', { name: 'Move stop 3, Italy up' }).click();
  await rows.nth(1).getByRole('button', { name: 'Move stop 2, Italy up' }).click();
  await expect(rows).toHaveText([/Stop 1: Italy — Colosseum/, /Stop 2: France — Paris/, /Stop 3: France — Nice/]);
  await expect(plan.locator('[data-plan-trip-first-stop]')).toHaveText('First stop: Italy');
  await expect(plan.locator('[data-plan-trip-picture]')).not.toHaveAttribute('data-plan-trip-picture', 'eiffel-tower');

  await plan.getByRole('button', { name: 'Create trip', exact: true }).click();
  await expect(page).toHaveURL(/\/trips\/[^/]+$/);
  await expect(page.getByRole('heading', { level: 1, name: 'Paris, Nice and Rome' })).toBeVisible();
  await expect(page.getByRole('region', { name: 'Stops' }).getByRole('listitem')).toHaveText([/Stop 1: Italy — Colosseum/, /Stop 2: France — Paris/, /Stop 3: France — Nice/]);
});

test('a share link shows no planned trips', async ({ page }) => {
  await openMap(page);
  await expect(outlined(page, 'JP')).toHaveCount(1);
  await pressTool(page, 'Share this map');
  const dialog = page.getByRole('dialog', { name: `Share ${HOME_MAP}` });
  await dialog.getByRole('combobox', { name: 'Who can open it' }).selectOption('Anyone with the link');
  await expect(dialog.getByRole('combobox', { name: 'Who can open it' })).toHaveValue('ANYONE_WITH_LINK');
  await dialog.getByRole('button', { name: 'Close', exact: true }).click();

  await goInApp(page, `/shared/${HOME_SHARE_CODE}`);
  await sharedMapReady(page);
  await expect(page).toHaveURL(new RegExp(`/shared/${HOME_SHARE_CODE}$`));
  await mapReady(page);
  await expect(page.locator('[data-code="JP"]').first()).toBeAttached();
  await expect(page.locator('[data-planned]')).toHaveCount(0);
  await expect(mapKey(page).getByText('Planned trip')).toHaveCount(0);
});
