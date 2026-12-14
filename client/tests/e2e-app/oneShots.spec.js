import { test, expect, MOCK_STORE_KEY, makeJpeg, mapReady, openMap, openTool } from './fixtures.js';

// Life's One Shots (24 Nov 2026, the user's wish and name; docs/API.md "Life's One Shots"):
// wildlife seen, nature's wonders (volcanoes too) and great journeys, ticked on the map. The
// seed has two on the test user's map: a puffin off Ireland (June 2013) and New England's
// autumn colours (October 2014).

const oneShots = (page) => openTool(page, 'Life’s One Shots', 'Life’s One Shots');
const card = (panel, key) => panel.locator(`[data-one-shot="${key}"]`);

async function openCountry(page, name) {
  const list = await openTool(page, 'Country list', 'Countries');
  await list.getByRole('button', { name, exact: true }).click();
  return page.getByRole('dialog', { name });
}

test('an item is ticked with when, where and who, and shows on its country’s ticket', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const panel = await oneShots(page);
  await expect(panel.getByRole('tab', { name: /Wildlife/ })).toHaveAttribute('aria-selected', 'true');
  // Only the year under the photo (9 Dec 2026, the user's wish)
  await expect(card(panel, 'puffin')).toContainText('Seen: 2013, in Ireland');
  // The demo couple's safari (data/demoTravels.js)
  await expect(card(panel, 'lion')).toContainText('Seen: 2023, in Tanzania');
  await expect(card(panel, 'leopard')).toContainText('Not yet');
  // A ticked one's seal: the "Tick it" button's burgundy, its tick gold (9 Dec 2026, the user's reports)
  const seal = card(panel, 'puffin').locator('[data-one-shot-seal]');
  await expect(seal).toHaveCSS('background-color', 'rgb(76, 11, 9)'); // --atlas-red
  await expect(seal).toHaveCSS('color', 'rgb(255, 218, 132)'); // --atlas-gold-bright
  await expect(card(panel, 'leopard').locator('[data-one-shot-seal]')).toHaveCount(0);

  // Nature's wonders: a volcano erupting, in Italy
  await panel.getByRole('tab', { name: /Nature’s wonders/ }).click();
  await expect(panel.getByRole('heading', { name: 'Volcanoes' })).toBeVisible();
  await expect(panel.locator('[data-one-shot-progress="WONDERS"]')).toHaveText('0 of 32');
  await card(panel, 'erupting-volcano').getByRole('button').click();
  const dialog = page.getByRole('dialog', { name: 'A volcano erupting' });
  await expect(dialog).toContainText('Nature’s wonders · Volcanoes');
  // Two to a row where the screen has room (9 Dec 2026, the user's wish): "When" beside
  // "Where", "Choose photos" beside "Upload new photos", "Tick it" beside the Travel Desk
  const side = async (a, b) => {
    const [x, y] = [await a.boundingBox(), await b.boundingBox()];
    return Math.abs(x.y - y.y) < 2 && y.x > x.x + x.width - 1;
  };
  const wide = page.viewportSize().width >= 640;
  const pairs = [
    [dialog.getByRole('combobox', { name: 'When' }), dialog.getByRole('combobox', { name: 'Where' })],
    [dialog.getByRole('button', { name: 'Choose photos' }), dialog.getByRole('button', { name: 'Upload new photos' })],
    [dialog.getByRole('button', { name: 'Tick it' }), dialog.getByRole('button', { name: 'Travel Desk' })],
  ];
  // The photo actions share a row on every screen; the fields and buttons from sm up
  for (const [i, [a, b]] of pairs.entries()) expect(await side(a, b)).toBe(i === 1 || wide);
  await dialog.getByRole('combobox', { name: 'Where' }).selectOption('IT');
  await dialog.getByRole('button', { name: 'Charlie', exact: true }).click();
  await dialog.getByRole('button', { name: 'Tick it' }).click();
  await expect(dialog).toBeHidden();
  await expect(card(panel, 'erupting-volcano')).toContainText('Seen: In Italy');
  await expect(panel.locator('[data-one-shot-progress="WONDERS"]')).toHaveText('1 of 32');
  await panel.getByRole('button', { name: /^Close/ }).first().click();

  // Italy's ticket says so, and opens it in the panel
  const italy = await openCountry(page, 'Italy');
  const seen = italy.getByRole('list', { name: 'Seen or done in Italy' });
  await expect(seen).toContainText('A volcano erupting');
  await seen.getByRole('button', { name: 'A volcano erupting' }).click();
  await expect(page.getByRole('dialog', { name: 'A volcano erupting' })).toContainText('Seen: In Italy');
});

// 26 Nov 2026, the user's wish: "a photo/multiple photos of you with" it, up to 5, the first on its card
// 14 Dec 2026, the user's wish: "a up and down arrow for opening and closing the section. So we
// can spend less time scrolling to get to sections"
test('each group folds away under its arrow, and stays as it was left for the visit', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  let panel = await oneShots(page);
  const safari = panel.locator('[data-one-shot-group="WILDLIFE:safari"]');
  const toggle = safari.getByRole('button', { name: 'On safari' });
  await expect(toggle).toHaveAttribute('aria-expanded', 'true');
  await expect(card(panel, 'lion')).toBeVisible();
  // The arrow at the heading's far right
  const [heading, arrow] = await Promise.all([toggle.boundingBox(), toggle.locator('svg').boundingBox()]);
  expect(heading.x + heading.width - (arrow.x + arrow.width)).toBeLessThan(2);

  // Closed, the next group comes straight up under it
  await toggle.click();
  await expect(toggle).toHaveAttribute('aria-expanded', 'false');
  await expect(card(panel, 'lion')).toBeHidden();
  const next = safari.locator('xpath=following-sibling::section[1]');
  await expect(next.locator('ul')).toBeVisible();
  const [closedBox, nextBox] = await Promise.all([safari.boundingBox(), next.boundingBox()]);
  expect(nextBox.y - (closedBox.y + closedBox.height)).toBeLessThan(40);

  // Shut and opened again, still folded; opened with its arrow
  await panel.getByRole('button', { name: 'Close Life’s One Shots' }).click();
  await expect(panel).toHaveCount(0);
  panel = await oneShots(page);
  await expect(panel.locator('[data-one-shot-group="WILDLIFE:safari"]').getByRole('button', { name: 'On safari' })).toHaveAttribute('aria-expanded', 'false');
  await panel.locator('[data-one-shot-group="WILDLIFE:safari"]').getByRole('button', { name: 'On safari' }).click();
  await expect(card(panel, 'lion')).toBeVisible();
});

test('a tick takes photos of you with it: chosen, one put on the card, one uploaded from its dialog', async ({ page }) => {
  await openMap(page);
  const panel = await oneShots(page);
  await expect(card(panel, 'lion').locator('[data-own-photo]')).toHaveCount(0);
  await card(panel, 'lion').getByRole('button').click();
  const dialog = page.getByRole('dialog', { name: 'Lion' });
  const photos = dialog.getByRole('group', { name: 'Photos of you with it' });
  await photos.getByRole('button', { name: 'Choose photos' }).click();
  const offered = photos.locator('button[aria-pressed]');
  await offered.nth(0).click();
  await offered.nth(1).click();
  await photos.getByRole('button', { name: 'Done choosing photos' }).click();
  await photos.getByRole('button', { name: 'Put photo 2 on the card' }).click();
  const onCard = await photos.locator('[data-cover-photo] img').getAttribute('src');

  // One more, uploaded here, joins it
  await dialog.getByRole('button', { name: 'Upload new photos' }).click();
  await dialog.getByLabel(/choose photos/i).setInputFiles(await makeJpeg(page, { name: 'with-the-lion.jpg' }));
  await expect(dialog.getByRole('listitem').filter({ hasText: 'with-the-lion.jpg' })).toContainText('Added');
  await expect(photos.getByRole('list', { name: 'Chosen photos' }).getByRole('listitem')).toHaveCount(3);
  await dialog.getByRole('button', { name: 'Save' }).click();
  await expect(dialog).toBeHidden();

  // Your photo on its card, and all three in its dialog
  await expect(card(panel, 'lion').locator('[data-own-photo] img')).toHaveAttribute('src', onCard);
  await card(panel, 'lion').getByRole('button').click();
  await expect(dialog.locator('[data-one-shot-own-photos="3"]')).toBeVisible();
  await expect(dialog.getByRole('img', { name: 'Photo 1 of 3: Lion' })).toBeVisible();
  await dialog.getByRole('button', { name: 'Show photo 3' }).click();
  await expect(dialog.getByRole('img', { name: 'Photo 3 of 3: Lion' })).toBeVisible();
});

test('a tick is changed, and taken off', async ({ page }) => {
  await openMap(page);
  const panel = await oneShots(page);
  await card(panel, 'puffin').getByRole('button').click();
  const dialog = page.getByRole('dialog', { name: 'Atlantic puffin' });
  await expect(dialog.getByRole('textbox', { name: 'A note' })).toHaveValue('On the Skelligs');
  await dialog.getByRole('textbox', { name: 'A note' }).fill('On Skellig Michael, at dawn');
  await dialog.getByRole('button', { name: 'Save' }).click();
  await expect(dialog).toBeHidden();

  await card(panel, 'puffin').getByRole('button').click();
  await expect(dialog).toContainText('On Skellig Michael, at dawn');
  await dialog.getByRole('button', { name: 'Take it off' }).click();
  await expect(dialog).toBeHidden();
  await expect(card(panel, 'puffin')).toContainText('Not yet');
  // The safari's four are still ticked
  await expect(panel.locator('[data-one-shot-progress="WILDLIFE"]')).toHaveText('4 of 80');
});

test('a flight across the equator offers to tick it, with the flight’s day', async ({ page }) => {
  await openMap(page);
  // A flight from London to Nairobi in the flight log
  await page.evaluate((key) => {
    const db = JSON.parse(localStorage.getItem(key));
    db.flights.push({ id: 'flight-nairobi', mapId: 'map-home', tripId: null, from: 'LHR', to: 'NBO', flownOn: '2019-03-02', carrier: 'BA', flightNumber: '65', distanceKm: 6820, source: 'MANUAL', createdAt: new Date().toISOString() });
    localStorage.setItem(key, JSON.stringify(db));
  }, MOCK_STORE_KEY);
  await page.reload();
  await mapReady(page);

  const panel = await oneShots(page);
  const suggested = panel.locator('[data-one-shot-suggestions]');
  await expect(suggested).toContainText('Across the equator');
  await expect(suggested).toContainText('Your flight from LHR to NBO, 2 Mar 2019');
  await suggested.getByRole('button', { name: 'Tick Across the equator' }).click();
  const dialog = page.getByRole('dialog', { name: 'Across the equator' });
  await dialog.getByRole('button', { name: 'Tick it' }).click();
  await expect(dialog).toBeHidden();
  // The seed's world trip still offers the date line
  await expect(suggested).not.toContainText('Across the equator');
  await panel.getByRole('tab', { name: /Journeys and feats/ }).click();
  await expect(card(panel, 'equator')).toContainText('Done: 2019');
});

test.describe('with the celebration on', () => {
  test.use({ celebrations: true });

  test('a first tick is celebrated with its photo and how far along its list is', async ({ page }) => {
    await openMap(page);
    const panel = await oneShots(page);
    // The lion is ticked already (the seed's safari)
    await card(panel, 'leopard').getByRole('button').click();
    await page.getByRole('dialog', { name: 'Leopard' }).getByRole('button', { name: 'Tick it' }).click();
    const party = page.getByRole('dialog', { name: 'Leopard' }).and(page.locator('[data-celebration]'));
    await expect(party).toBeVisible();
    await expect(party.getByText('Seen it!')).toBeVisible();
    await expect(party).toHaveAccessibleDescription('Ticked in Life’s One Shots.');
    await expect(party.locator('[data-celebration-progress]')).toHaveText('6 of 80 animals ticked.');
    // Nothing of the passport's (24 Nov 2026, the user: not yet)
    await expect(party.getByRole('link', { name: 'Open passport' })).toHaveCount(0);
    await party.getByRole('button', { name: 'Carry on' }).click();
    await expect(party).toBeHidden();
  });
});
