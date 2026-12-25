import { test, expect, HOME_MAP, HOME_SHARE_CODE, goInApp, mapReady, openMap, openTool, openTrips, planNext, pressCountry, pressTool, sharedMapReady } from './fixtures.js';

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
  await expect(japan.getByRole('link', { name: 'Japan in spring', exact: true })).toHaveAttribute('href', /\/trips\//);
  await japan.getByRole('button', { name: /^Close/ }).click();

  // Germany: "Plan a trip" opens the planning panel titled for it, and the trip starts there
  await pressCountry(page, 'DE');
  const germany = page.getByRole('dialog', { name: 'Germany', exact: true });
  await expect(germany.getByRole('region', { name: /Planned trip/ })).toHaveCount(0);
  await germany.getByRole('button', { name: 'Plan a trip' }).click();
  const plan = page.getByRole('dialog', { name: 'Plan a trip', exact: true });
  await expect(plan.locator('[data-plan-trip-name]')).toHaveText('Trip to Germany');
  await expect(plan.locator('[data-trip-stop]')).toHaveText([/Stop 1: Germany/]);
  await planNext(plan);
  await plan.getByLabel(/^From/).fill('2027-09-01');
  await plan.getByLabel(/^To\b/).fill('2027-09-08');
  await expect(plan.locator('[data-plan-trip-facts]')).toHaveText('1 – 8 Sept 2027 · 8 days');
  await planNext(plan);
  await expect(plan.getByRole('textbox', { name: 'Title' })).toHaveValue('Trip to Germany');
  await plan.getByRole('button', { name: 'Create trip', exact: true }).click();

  await expect(page).toHaveURL(/\/trips\/[^/]+$/);
  await expect(page.getByRole('heading', { level: 1, name: 'Trip to Germany' })).toBeVisible();
  await expect(page.getByRole('region', { name: 'Stops' }).getByRole('listitem').filter({ hasText: 'Germany' })).toHaveCount(1);

  // Back on the map, Germany is outlined too
  await page.getByRole('link', { name: `Back to ${HOME_MAP}` }).click();
  await mapReady(page);
  await expect(outlined(page, 'DE')).toHaveCount(1);
});

// 25 Dec 2026, the user's wish: "a plan icon or button should appear on the country panel" of a
// place a planned trip goes to: a round suitcase in the ticket's row, opening the trip
test('a place a trip is planned to has a round suitcase on its ticket that opens the trip', { tag: '@phone' }, async ({ page }) => {
  // From the country list, as Japan is off a phone's screen
  const openPlace = async (name) => {
    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('button', { name, exact: true }).click();
    return page.getByRole('dialog', { name, exact: true });
  };
  await openMap(page);
  const japan = await openPlace('Japan');
  const row = japan.locator('[data-ticket-buttons]');
  const suitcase = row.getByRole('link', { name: 'Planned trip: Japan in spring' });
  await expect(suitcase).toBeVisible();
  // The row fits the ticket, "Plan a trip" still on one line beside it
  const fits = await row.evaluate((el) => {
    const box = el.getBoundingClientRect();
    const plan = [...el.querySelectorAll('button')].find((b) => b.textContent === 'Plan a trip');
    const words = document.createRange();
    words.selectNodeContents(plan);
    return {
      inside: [...el.querySelectorAll('button, a')].every((b) => b.getBoundingClientRect().right <= box.right + 0.5),
      lines: words.getClientRects().length,
    };
  });
  expect(fits).toEqual({ inside: true, lines: 1 });

  await suitcase.click();
  await expect(page).toHaveURL(/\/trips\/[^/]+$/);
  await expect(page.getByRole('heading', { level: 1, name: 'Japan in spring' })).toBeVisible();

  // A place with no trip planned there has none
  await page.getByRole('link', { name: `Back to ${HOME_MAP}` }).click();
  await mapReady(page);
  const germany = await openPlace('Germany');
  await expect(germany.locator('[data-ticket-buttons]')).toBeVisible();
  await expect(germany.locator('[data-planned-trip-button]')).toHaveCount(0);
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
  const planFrance = page.getByRole('dialog', { name: 'Plan a trip', exact: true });
  await planNext(planFrance, 2);
  await planFrance.getByRole('button', { name: 'Create trip', exact: true }).click();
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
// dialog with the place's landmark across its top and "Plan a trip"; 23 Dec 2026, "Route, cover and
// steps": the trip's name and days over the picture, then three steps
test('“Plan a trip” opens a dialog with the place’s landmark across its top, its trip filling in over it, and three steps', { tag: '@phone' }, async ({ page }) => {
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
  // The title over the picture's foot
  const titleBox = await plan.getByRole('heading', { name: 'Plan a trip', exact: true }).boundingBox();
  expect(titleBox.y).toBeGreaterThan(pictureBox.y + pictureBox.height / 2);
  expect(titleBox.y).toBeLessThan(pictureBox.y + pictureBox.height);
  await expect(plan.locator('[data-plan-trip-name]')).toHaveText('Trip to Peru');
  await expect(plan.locator('[data-plan-trip-steps] li')).toHaveText(['1Where', '2When', '3Name it']);
  // The place is the first stop on the route
  await expect(plan.locator('[data-trip-stop]')).toHaveText([/Stop 1: Peru/]);
  // A narrow card as drawn (28rem, 36rem on a laptop), inside the screen, and the picture across its top
  const planBox = await plan.boundingBox();
  expect(planBox.width).toBeLessThanOrEqual(576.5);
  expect(planBox.y + planBox.height).toBeLessThanOrEqual(page.viewportSize().height);
  // The picture fills the card's top edge to edge, no padding round it, over the inner gold line
  expect(pictureBox.x - planBox.x).toBeLessThan(3);
  expect(pictureBox.y - planBox.y).toBeLessThan(3);
  expect(pictureBox.x + pictureBox.width).toBeGreaterThan(planBox.x + planBox.width - 3);

  // Opening a stop's form doesn't change it either: the card is one height whatever's inside
  await plan.getByText('Add a stop', { exact: true }).click();
  await expect(plan.getByRole('region', { name: 'Add a stop' })).toBeVisible();
  // The form's top comes to a tenth of the way down the card's scrolling part (tests run with reduced motion, so at once)
  await expect
    .poll(async () => {
      const [form, body] = await Promise.all([plan.getByRole('region', { name: 'Add a stop' }).boundingBox(), plan.locator('[data-modal-body]').boundingBox()]);
      return Math.abs(form.y - body.y - body.height * 0.1) < 24 || (form.y - body.y) < body.height * 0.1;
    })
    .toBe(true);
  expect(Math.abs((await plan.boundingBox()).height - planBox.height)).toBeLessThan(1.5);
  await plan.getByText('Cancel the new stop', { exact: true }).click();
  await planNext(plan);
  // The card keeps the first step's height as the steps change (23 Dec 2026, the user's wish)
  expect(Math.abs((await plan.boundingBox()).height - planBox.height)).toBeLessThan(1.5);
  await planNext(plan);
  expect(Math.abs((await plan.boundingBox()).height - planBox.height)).toBeLessThan(1.5);
  await plan.getByRole('button', { name: 'Back', exact: true }).click();
  // The days: a word while empty, the day once there is one, side by side as drawn
  await expect(plan.locator('[data-trip-date-placeholder]')).toHaveText(['Start date', 'End date']);
  await plan.getByLabel(/^From/).fill('2027-09-01');
  await expect(plan.locator('[data-trip-date-placeholder]')).toHaveText(['End date']);
  const [from, to] = [await plan.getByLabel(/^From/).boundingBox(), await plan.getByLabel(/^To\b/).boundingBox()];
  // Side by side on a laptop, one under the other on a phone (23 Dec 2026, the user's wish)
  if (test.info().project.name === 'phone') expect(to.y).toBeGreaterThan(from.y + from.height);
  else expect(Math.abs(from.y - to.y)).toBeLessThan(1);
  // Back the navy and Next the burgundy, side by side and one size
  const cancel = plan.getByRole('button', { name: 'Back', exact: true });
  const create = plan.getByRole('button', { name: 'Next', exact: true });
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
  await expect(plan.locator('[data-plan-trip-name]')).toHaveText('Your trip');

  const stops = plan.locator('[data-plan-trip-stops]');
  const addStop = async (country, { place, landmark, arrive } = {}) => {
    await stops.getByText('Add a stop', { exact: true }).click();
    const form = stops.getByRole('region', { name: 'Add a stop' });
    // As a ticket's moment form: the plus a red cross while it's open, the focus on its country
    await expect(stops.getByText('Cancel the new stop', { exact: true })).toHaveAttribute('aria-expanded', 'true');
    await expect(form.getByLabel(/^Country/)).toBeFocused();
    await form.getByLabel(/^Country/).selectOption(country);
    if (landmark) await form.getByLabel('Landmark').selectOption({ label: landmark });
    if (place) await form.getByLabel('Town or place').fill(place);
    if (arrive) await form.getByLabel('Arrive').fill(arrive);
    await form.getByRole('button', { name: 'Add stop', exact: true }).click();
    await expect(form).toHaveCount(0);
  };
  await addStop('FR', { place: 'Paris', arrive: '2027-05-01' });
  // The first stop picks the picture
  await expect(plan.locator('[data-plan-trip-picture]')).toHaveAttribute('data-plan-trip-picture', 'eiffel-tower');
  await expect(plan.locator('[data-plan-trip-credit]')).toContainText(/^Photo: /);
  await addStop('FR', { place: 'Nice' });
  await addStop('IT', { landmark: 'Colosseum' });
  const rows = stops.locator('[data-trip-stop]');
  await expect(rows).toHaveText([/Stop 1: Paris/, /Stop 2: Nice/, /Stop 3: Colosseum/]);
  await expect(plan.locator('[data-plan-trip-facts]')).toHaveText('');
  // Focus goes back to the way to add another
  await expect(stops.getByText('Add a stop', { exact: true })).toBeFocused();

  // Rome first: the picture follows
  await rows.nth(2).getByRole('button', { name: 'Move stop 3, Italy up' }).click();
  await rows.nth(1).getByRole('button', { name: 'Move stop 2, Italy up' }).click();
  await expect(rows).toHaveText([/Stop 1: Colosseum/, /Stop 2: Paris/, /Stop 3: Nice/]);
  await expect(plan.locator('[data-plan-trip-picture]')).not.toHaveAttribute('data-plan-trip-picture', 'eiffel-tower');

  await planNext(plan, 2);
  await plan.getByRole('textbox', { name: 'Title' }).fill('Paris, Nice and Rome');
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
