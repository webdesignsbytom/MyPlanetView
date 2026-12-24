import { test, expect, closeLandmark, openLandmark, openMap, openSettings, openTool, tickLandmark } from './fixtures.js';

// Collecting (docs/API.md "Collecting"; 21 Nov 2026, the user's wish): each country's ticket is
// a checklist of its landmarks (stamped in the passport, or ticked "been here", photo or not,
// in the landmark's own card since 15 Dec 2026), and the statistics count the World Heritage
// Sites been to. Then the emails people can stop
// (docs/API.md "Emails"): the account page's switch and an email's unsubscribe link.

async function openCountry(page, name) {
  const list = await openTool(page, 'Country list', 'Countries');
  await list.getByRole('button', { name, exact: true }).click();
  return page.getByRole('dialog', { name });
}

const progressOf = async (ticket) => Number(await ticket.locator('[data-landmark-progress]').getAttribute('data-landmark-progress'));

async function heritageCount(page) {
  const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  const tile = stats.locator('div').filter({ has: page.getByText('Heritage sites', { exact: true }) }).last();
  await expect(tile).toContainText(/of 1,\d{3}/);
  const count = Number((await tile.locator('dd').innerText()).split(' ')[0]);
  await stats.getByRole('button', { name: 'Close Travel statistics' }).click();
  return count;
}

test('a country’s ticket is a checklist: a tick counts, as a stamp does, and so do the statistics', async ({ page }) => {
  await openMap(page);
  const before = await heritageCount(page);

  const ticket = await openCountry(page, 'Peru');
  await expect(ticket.locator('[data-landmark-progress]')).toBeVisible();
  const start = await progressOf(ticket);
  await closeLandmark(await tickLandmark(page, ticket, 'Caral'));
  await expect.poll(() => progressOf(ticket)).toBe(start + 1);
  await ticket.getByRole('button', { name: /^Close/ }).first().click();

  // A World Heritage Site: the statistics count it, and Peru is on the map now
  expect(await heritageCount(page)).toBe(before + 1);

  // Kept, and taken back
  const again = await openCountry(page, 'Peru');
  const caral = await openLandmark(page, again, 'Caral');
  await expect(caral.getByRole('checkbox', { name: 'Been to Caral' })).toBeChecked();
  await caral.getByRole('checkbox', { name: 'Been to Caral' }).uncheck();
  await closeLandmark(caral);
  await expect.poll(() => progressOf(again)).toBe(start);
});

// 23 Nov 2026, the user's decision: "both methods should get a stamp in the passport"
test('a tick stamps the passport too: a stamp with “Been here” in its frame and no photo to open', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const ticket = await openCountry(page, 'Spain');
  await ticket.getByRole('button', { name: /^Show all \d+ landmarks$/ }).click().catch(() => {});
  await closeLandmark(await tickLandmark(page, ticket, 'Alhambra'));
  const card = ticket.getByRole('listitem').filter({ has: page.getByRole('button', { name: /^Alhambra\b/ }) });
  await expect(card.locator('[data-landmark-mark="ticked"]')).toHaveText('Stamped in your passport');

  await page.goto('/maps/map-home/passport');
  // Spain's page, by its name: its number depends on the travellers' pages (one spread on a wide
  // screen, a page each on a phone; 29 Nov 2026)
  const spain = page.getByRole('combobox', { name: 'Go to a page' }).locator('option', { hasText: /^\d+\. Spain$/ });
  await expect(spain).toHaveCount(1);
  await page.getByRole('combobox', { name: 'Go to a page' }).selectOption(await spain.getAttribute('value'));
  const book = page.getByRole('region', { name: 'Passport book' });
  const stamps = book.getByRole('region', { name: 'Landmark stamps (2)' });
  const stamp = stamps.getByRole('img', { name: 'Stamp: Alhambra', exact: true });
  await expect(stamp).toBeVisible();
  await expect(stamp).toHaveAccessibleDescription(/^Alhambra, stamped \d+ \w+ \d{4}, UNESCO World Heritage Site, ticked as been here, no photo yet\.$/);
  await expect(stamp.locator('[data-stamp-been-here]')).toHaveCount(1);
  await expect(stamps.getByRole('button', { name: 'Open the photo of Alhambra' })).toHaveCount(0);
  // No longer one to collect
  await expect(book.getByRole('region', { name: /^Still to stamp/ })).not.toContainText('Alhambra');
});

test('a stamped landmark shows as stamped, and its card has the tick ticked, not to be taken off', async ({ page }) => {
  await openMap(page);
  const ticket = await openCountry(page, 'France');
  await ticket.getByRole('button', { name: /^Show all \d+ landmarks$/ }).click().catch(() => {});
  const stamped = ticket.getByRole('listitem').filter({ has: page.locator('[data-landmark-mark="stamped"]') }).first();
  await expect(stamped.locator('[data-landmark-mark]')).toHaveText('Stamped in your passport');
  expect(await progressOf(ticket)).toBeGreaterThan(0);
  // Its own card: the photo's stamp, ticked
  const id = await stamped.locator('[data-landmark-open]').getAttribute('data-landmark-open');
  await stamped.locator('[data-landmark-open]').click();
  const card = page.getByRole('dialog').filter({ has: page.locator(`[data-landmark-dialog="${id}"]`) });
  const box = card.getByRole('checkbox', { name: /^Been to / });
  await expect(box).toBeChecked();
  await expect(box).toBeDisabled();
  await expect(card.getByText('Stamped in your passport by a photo')).toBeVisible();
});

// 15 Dec 2026, the user's wish: "it looks uneven having one landmark with a checkbox and not the
// other 2 ... we should be able to click on the landmark and open a container that lets us edit
// it and read about it"
test('every landmark on a ticket opens its own card: about it, its model or its photo, and the tick', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const ticket = await openCountry(page, 'Peru');
  await ticket.getByRole('button', { name: /^Show all \d+ landmarks$/ }).click();
  const landmarks = ticket.getByRole('region', { name: /^Landmarks/ });
  // No boxes in the list, the same on every card
  await expect(landmarks.getByRole('checkbox')).toHaveCount(0);
  await expect(landmarks.locator('[data-landmark-open]')).toHaveCount(13);

  // One with a model: the model, about it, and the tick
  const machu = await openLandmark(page, ticket, 'Machu Picchu');
  await expect(machu.locator('[data-landmark-picture]')).toHaveAttribute('data-landmark-picture', 'model');
  await expect(machu.locator('[data-landmark-model="machu-picchu"]')).toBeVisible();
  await expect(machu.getByRole('heading', { level: 3, name: 'Machu Picchu', exact: true })).toBeVisible();
  // A few sentences from its own Wikipedia article, credited (15 Dec 2026, the user's wish: "can
  // we not have a little infomation about the place instead of just saying read on wikipedia")
  const words = machu.locator('[data-landmark-words]');
  await expect(words).toContainText('Machu Picchu is a 15th-century Inca citadel');
  await expect(words).toContainText('Text from Wikipedia’s article Machu Picchu (opens in a new tab), CC BY-SA 4.0 (opens in a new tab)');
  await expect(machu.locator('[data-landmark-fact="Where"]')).toContainText('Peru');
  await expect(machu.getByRole('link', { name: /^Read more on Wikipedia/ })).toBeVisible();
  await expect(machu.getByRole('checkbox', { name: 'Been to Machu Picchu' })).not.toBeChecked();
  // Escape shuts it alone, back on the ticket, focus on the landmark that opened it
  await page.keyboard.press('Escape');
  await expect(machu).toBeHidden();
  await expect(ticket).toBeVisible();
  await expect(ticket.getByRole('button', { name: /^Machu Picchu\b/ })).toBeFocused();

  // One with no model: its photo in a white frame, credited in dark letters (the atlas look's
  // cream on cream hid the credit)
  const chankillo = await openLandmark(page, ticket, 'Chankillo');
  await expect(chankillo.locator('[data-landmark-picture]')).toHaveAttribute('data-landmark-picture', 'photo');
  const print = chankillo.locator('[data-landmark-photo-print]');
  await expect(print.locator('img')).toBeVisible();
  await expect(print).toHaveCSS('background-color', 'color(srgb 0.997176 0.987294 0.972471)');
  await expect(print.locator('figcaption')).toHaveCSS('color', 'rgb(0, 0, 0)');
  await expect(print.locator('figcaption')).toContainText(/^Photo: /);
  // Words of its own too, with no model
  await expect(chankillo.locator('[data-landmark-words]')).toContainText('Text from Wikipedia’s article Chanquillo');
  await closeLandmark(chankillo);
});

test('on the starry night, a ticked box is the atlas’s gold with a navy tick, as in every style', async ({ page }) => {
  // 23 Nov 2026, the user's report: the forms plugin's white tick barely showed on the starry
  // night's pale blue; since 4 Dec 2026 the containers over the map are the atlas's in every
  // style, the tick navy on gold
  await openMap(page);
  const { settings, part: style } = await openSettings(page, 'Map style');
  await style.getByText('Starry night', { exact: true }).click();
  await expect(page.locator('[data-map-style="starry"]').first()).toBeAttached();
  await settings.getByRole('button', { name: 'Close Settings' }).click();

  const ticket = await openCountry(page, 'Peru');
  const caral = (await tickLandmark(page, ticket, 'Caral')).getByRole('checkbox', { name: 'Been to Caral' });
  // Once the box's colour has changed (read at once, it could still be the unticked field)
  await expect.poll(() => caral.evaluate((el) => getComputedStyle(el).backgroundColor)).toBe('rgb(237, 189, 100)');
  expect(await caral.evaluate((el) => getComputedStyle(el).backgroundImage)).toMatch(/fill='%23031d37'/i);
});

test('the account page switches “On this day” off and on', async ({ page }) => {
  await page.goto('/account');
  const card = page.getByRole('region', { name: 'Emails we send' });
  const box = card.getByRole('switch', { name: /On this day/ });
  await expect(box).toBeChecked();
  // A switch, pressed by its words as Settings' are (20 Dec 2026)
  await card.getByText('On this day', { exact: true }).click();
  await expect(box).not.toBeChecked();
  await expect(card.getByText('Saved.')).toBeVisible();
  await page.reload();
  await expect(page.getByRole('region', { name: 'Emails we send' }).getByRole('switch', { name: /On this day/ })).not.toBeChecked();
});

test('an email’s unsubscribe link asks, then stops them', async ({ page }) => {
  await page.goto('/unsubscribe?u=mock-user&t=signed');
  await expect(page.getByRole('heading', { name: 'On this day' })).toBeVisible();
  await page.getByRole('button', { name: 'Stop these emails' }).click();
  await expect(page.getByRole('status').filter({ hasText: 'no more “On this day” emails' })).toBeVisible();
  await page.goto('/account');
  await expect(page.getByRole('region', { name: 'Emails we send' }).getByRole('switch', { name: /On this day/ })).not.toBeChecked();
});
