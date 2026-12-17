import { test, expect, MOCK_STORE_KEY, makeJpeg, mapReady, openMap, openTool } from './fixtures.js';

// Life's One Shots (24 Nov 2026, the user's wish and name; docs/API.md "Life's One Shots"):
// wildlife seen, nature's wonders (volcanoes too) and great journeys, ticked on the map. The
// seed has two on the test user's map: a puffin off Ireland (June 2013) and New England's
// autumn colours (October 2014).

const oneShots = (page) => openTool(page, 'Life’s One Shots', 'Life’s One Shots');
const card = (panel, key) => panel.locator(`[data-one-shot="${key}"]`);
// 17 Dec 2026, the user's redesign: the lists in a dropdown, or a button each where they fit
// (from 1280px wide, as the desktop tests are), each list's groups as chapters (on a phone the
// index first, a chapter in its place with a way back)
const listPicker = (panel) => panel.getByRole('combobox', { name: 'Which list' });
const listButton = (panel, list) => panel.locator(`[data-one-shots-list-choice="${list}"]`);
const hasListButtons = (panel) => {
  const { width, height } = panel.page().viewportSize();
  return width >= 1280 && height >= 500;
};
async function chooseList(panel, list) {
  if (hasListButtons(panel)) await listButton(panel, list).click();
  else await listPicker(panel).selectOption(list);
}
async function expectList(panel, list) {
  if (hasListButtons(panel)) await expect(listButton(panel, list)).toHaveAttribute('aria-pressed', 'true');
  else await expect(listPicker(panel)).toHaveValue(list);
}
async function openChapter(panel, name) {
  const back = panel.getByRole('button', { name: 'Back to the chapters' });
  if (await back.isVisible()) await back.click();
  await panel.locator('[data-one-shot-chapters]').getByRole('button', { name, exact: true }).click();
  // Its name over its cards (for screen readers alone on a wide screen)
  await expect(panel.getByRole('heading', { level: 3, name, exact: true })).toHaveCount(1);
}
const listChoice = (panel, list) => (hasListButtons(panel) ? listButton(panel, list) : listPicker(panel).locator(`option[value="${list}"]`));

async function openCountry(page, name) {
  const list = await openTool(page, 'Country list', 'Countries');
  await list.getByRole('button', { name, exact: true }).click();
  return page.getByRole('dialog', { name });
}

test('an item is ticked with when, where and who, and shows on its country’s ticket', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const panel = await oneShots(page);
  await expectList(panel, 'WILDLIFE');
  // The demo couple's safari (data/demoTravels.js): only the year and the place under the photo,
  // in gold (17 Dec 2026, the user's redesign)
  await openChapter(panel, 'On safari');
  await expect(card(panel, 'lion').locator('[data-one-shot-seen]')).toHaveText('2023, Tanzania');
  await expect(card(panel, 'lion').locator('[data-one-shot-seen]')).toHaveCSS('color', 'rgb(237, 189, 100)'); // --atlas-gold
  // Nothing under one not ticked yet, its name saying so
  await expect(card(panel, 'leopard').locator('[data-one-shot-seen]')).toHaveCount(0);
  await expect(card(panel, 'leopard').getByRole('button', { name: 'Leopard: not yet' })).toBeVisible();
  await openChapter(panel, 'Birds');
  await expect(card(panel, 'puffin').locator('[data-one-shot-seen]')).toHaveText('2013, Ireland');
  // A ticked one's seal: the "Tick it" button's burgundy, its tick gold (9 Dec 2026, the user's reports)
  const seal = card(panel, 'puffin').locator('[data-one-shot-seal]');
  await expect(seal).toHaveCSS('background-color', 'rgb(76, 11, 9)'); // --atlas-red
  await expect(seal).toHaveCSS('color', 'rgb(255, 218, 132)'); // --atlas-gold-bright
  await expect(card(panel, 'bald-eagle').locator('[data-one-shot-seal]')).toHaveCount(0);

  // Nature's wonders: a volcano erupting, in Italy
  await expect(listChoice(panel, 'WONDERS')).toHaveText('Nature’s wonders 0/32');
  await chooseList(panel, 'WONDERS');
  await openChapter(panel, 'Volcanoes');
  await card(panel, 'erupting-volcano').getByRole('button').click();
  const dialog = page.getByRole('dialog', { name: 'A volcano erupting' });
  await expect(dialog).toContainText('Nature’s wonders · Volcanoes');
  // Two to a row where the screen has room (9 Dec 2026, the user's wish): "When" beside
  // "Where", "Choose from your albums" beside "Upload new photos" (two boxes drawn the same,
  // 15 Dec 2026), "Tick it" beside the Travel Desk
  const side = async (a, b) => {
    const [x, y] = [await a.boundingBox(), await b.boundingBox()];
    return Math.abs(x.y - y.y) < 2 && y.x > x.x + x.width - 1;
  };
  const wide = page.viewportSize().width >= 640;
  const pairs = [
    [dialog.getByRole('combobox', { name: 'When' }), dialog.getByRole('combobox', { name: 'Where' })],
    [dialog.getByRole('button', { name: 'Choose from your albums' }), dialog.getByRole('button', { name: 'Upload new photos' })],
    [dialog.getByRole('button', { name: 'Tick it' }), dialog.getByRole('button', { name: 'Travel Desk' })],
  ];
  // Side by side from sm up, one above the other on a phone
  for (const [a, b] of pairs) expect(await side(a, b)).toBe(wide);
  await dialog.getByRole('combobox', { name: 'Where' }).selectOption('IT');
  // A couple's map: both are the map's own, who saw it, so nobody to choose (15 Dec 2026, the
  // user's wish: "we know they saw it, its their map")
  await expect(dialog.getByRole('group', { name: /^Who / })).toHaveCount(0);
  await expect(dialog.getByRole('button', { name: 'Charlie', exact: true })).toHaveCount(0);
  await dialog.getByRole('button', { name: 'Tick it' }).click();
  await expect(dialog).toBeHidden();
  await expect(card(panel, 'erupting-volcano').locator('[data-one-shot-seen]')).toHaveText('Italy');
  await expect(listChoice(panel, 'WONDERS')).toHaveText('Nature’s wonders 1/32');
  await panel.getByRole('button', { name: /^Close/ }).first().click();

  // Italy's ticket says so, and opens it in the panel
  const italy = await openCountry(page, 'Italy');
  const seen = italy.getByRole('list', { name: 'Seen or done in Italy' });
  await expect(seen).toContainText('A volcano erupting');
  await seen.getByRole('button', { name: 'A volcano erupting' }).click();
  await expect(page.getByRole('dialog', { name: 'A volcano erupting' })).toContainText('Seen: In Italy');
});

// 15 Dec 2026, the user's wish: "the one shots list on a country in rows of 2 on screen sizes
// where it will fit". Tanzania has three of the safari's (the rhino was in South Africa)
test('a country’s ticket lists what’s been seen there two to a row where they fit, one on a phone', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const tanzania = await openCountry(page, 'Tanzania');
  const list = tanzania.getByRole('list', { name: 'Seen or done in Tanzania' });
  const items = list.getByRole('listitem');
  await expect(items).toHaveCount(3);
  // Room above and below the list (the same day, the user's wish)
  await expect(list).toHaveCSS('padding-top', '8px');
  await expect(list).toHaveCSS('padding-bottom', '8px');
  const boxes = await Promise.all((await items.all()).map((item) => item.boundingBox()));
  const level = (a, b) => Math.abs(a.y - b.y) < 2;
  const under = (a, b) => Math.abs(a.x - b.x) < 2 && b.y > a.y + a.height - 1;
  if (page.viewportSize().width >= 768) {
    // Two to a row: the first two level and side by side, the third under the first
    expect(level(boxes[0], boxes[1])).toBe(true);
    expect(boxes[1].x).toBeGreaterThan(boxes[0].x + boxes[0].width - 1);
    expect(under(boxes[0], boxes[2])).toBe(true);
  } else {
    // A phone: one under another
    for (let i = 1; i < boxes.length; i += 1) expect(under(boxes[i - 1], boxes[i])).toBe(true);
  }
});

// 17 Dec 2026, the user's redesign: a list's groups are chapters, each with its icon
test('a list’s chapters: beside the chapter on a wide screen, in its place on a phone, and it opens where it was left', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const phone = test.info().project.name === 'phone';
  let panel = await oneShots(page);
  const index = panel.getByRole('navigation', { name: 'Chapters' });
  const rows = index.getByRole('button');
  await expect(rows).toHaveText(['On safari', 'Asia', 'The Americas', 'Australia and New Zealand', 'The cold north and south', 'In the ocean', 'Birds']);
  // The user's own icons in the look's gold
  await expect(index.locator('[data-group-icon="picture"]')).toHaveCount(7);
  await expect(index.locator('[data-group-icon="stand-in"]')).toHaveCount(0);
  await expect(index.locator('[data-group-icon]').first()).toHaveCSS('background-color', 'rgb(237, 189, 100)'); // --atlas-gold

  if (phone) {
    // The index alone, the list over it
    await expect(card(panel, 'lion')).toHaveCount(0);
    await rows.filter({ hasText: 'The Americas' }).click();
    await expect(index).toHaveCount(0);
    const heading = panel.getByRole('heading', { level: 3, name: 'The Americas' });
    await expect(heading).toBeFocused();
    // Two cards to a row
    const [a, b] = await Promise.all([card(panel, 'jaguar').boundingBox(), card(panel, 'sloth').boundingBox()]);
    expect(Math.abs(a.y - b.y)).toBeLessThan(2);
    expect(b.x).toBeGreaterThan(a.x + a.width - 1);
    // The way back level with the chapter's name, the list over them
    const [back, title, list] = await Promise.all([panel.getByRole('button', { name: 'Back to the chapters' }).boundingBox(), heading.boundingBox(), listPicker(panel).boundingBox()]);
    expect(Math.abs(back.y + back.height / 2 - (title.y + title.height / 2))).toBeLessThan(6);
    expect(back.y).toBeGreaterThan(list.y + list.height - 1);
    await panel.getByRole('button', { name: 'Back to the chapters' }).click();
    await expect(index.getByRole('button', { name: 'The Americas' })).toBeFocused();
  } else {
    // The first chapter beside the index, the one showing burgundy, its name not said again over
    // its cards (the user's wish), only for screen readers
    await expect(rows.first()).toHaveAttribute('aria-current', 'true');
    await expect(card(panel, 'lion')).toBeVisible();
    await expect(panel.getByRole('heading', { level: 3, name: 'On safari' })).toHaveClass(/\bsr-only\b/);
    const [indexBox, lionBox] = await Promise.all([index.boundingBox(), card(panel, 'lion').boundingBox()]);
    expect(lionBox.x).toBeGreaterThan(indexBox.x + indexBox.width);
    // The line between the index and the chapter from the header's rule to the panel's foot
    const line = await panel.locator('[data-one-shots-index]').evaluate((el) => {
      const r = el.getBoundingClientRect();
      const panelBox = el.closest('[data-map-panel]').getBoundingClientRect();
      const rule = el.closest('[data-map-panel]').querySelector('header .atlas-rule').getBoundingClientRect();
      return { top: r.top - rule.bottom, bottom: panelBox.bottom - r.bottom, edge: getComputedStyle(el).borderRightStyle };
    });
    expect(line.edge).toBe('solid');
    expect(Math.abs(line.top)).toBeLessThan(2);
    expect(line.bottom).toBeLessThan(3);
    await rows.filter({ hasText: 'The Americas' }).click();
    await expect(rows.filter({ hasText: 'The Americas' })).toHaveAttribute('aria-current', 'true');
    await expect(rows.first()).not.toHaveAttribute('aria-current');
    await expect(panel.getByRole('heading', { level: 3, name: 'The Americas' })).toHaveCount(1);
    await expect(card(panel, 'jaguar')).toBeVisible();
    await expect(card(panel, 'lion')).toHaveCount(0);
  }

  // Shut and opened again: the same list and chapter
  await panel.getByRole('button', { name: 'Close Life’s One Shots' }).click();
  await expect(panel).toHaveCount(0);
  panel = await oneShots(page);
  if (phone) await panel.getByRole('navigation', { name: 'Chapters' }).getByRole('button', { name: 'The Americas' }).click();
  await expect(panel.getByRole('heading', { level: 3, name: 'The Americas' })).toHaveCount(1);
  await expect(card(panel, 'jaguar')).toBeVisible();
});

// 17 Dec 2026, the user's redesign: "Wildlife 28/80" in the header (on a phone over the chapters),
// Share beside it: where they fit a button each, the site's blue secondary buttons with the chosen
// one burgundy, else the site's own dropdown (the same day, the user's wishes: a burgundy pill
// "looks terrible")
test('its lists: a button each beside Share where they fit, else the site’s dropdown, each with its count, and the panel never spills', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const phone = test.info().project.name === 'phone';
  const panel = await oneShots(page);
  const header = panel.locator('header');
  const share = header.getByRole('button', { name: 'Share a picture' });
  await expect(share).toBeVisible();
  const lists = ['Wildlife 5/80', 'Nature’s wonders 0/32', 'Journeys and feats 0/43'];
  const levelThenRight = async (a, b) => {
    const [x, y] = await Promise.all([a.boundingBox(), b.boundingBox()]);
    expect(Math.abs(x.y + x.height / 2 - (y.y + y.height / 2))).toBeLessThan(3);
    expect(y.x).toBeGreaterThan(x.x + x.width - 1);
  };
  const theDropdown = async () => {
    const picker = listPicker(panel);
    await expect(picker).toHaveCSS('background-color', 'rgb(12, 55, 98)'); // --atlas-field
    await expect(picker).toHaveCSS('border-top-width', '1px');
    return picker;
  };

  if (phone) {
    // Over the chapters, the whole width; Share alone in the header, an icon
    const picker = await theDropdown();
    await expect(picker.locator('option')).toHaveText(lists);
    await expect(header.getByRole('combobox', { name: 'Which list' })).toHaveCount(0);
    await expect(share.getByText('Share')).toBeHidden();
  } else {
    // 1280px wide: a button each in the header, the chosen one burgundy, the title on one line
    const buttons = header.getByRole('group', { name: 'Which list' }).getByRole('button');
    await expect(buttons).toHaveText(lists);
    await expect(listPicker(panel)).toHaveCount(0);
    await expect(buttons.first()).toHaveAttribute('aria-pressed', 'true');
    await expect(buttons.first()).toHaveClass(/\bbtn-poster\b/);
    await expect(buttons.nth(1)).toHaveClass(/\bbtn-paper\b/);
    await expect(share).toHaveText('Share');
    await levelThenRight(buttons.last(), share);
    const title = await header.getByRole('heading', { level: 2, name: 'Life’s One Shots' }).boundingBox();
    expect(title.height).toBeLessThan(40);
    await chooseList(panel, 'WONDERS');
    await expect(buttons.nth(1)).toHaveAttribute('aria-pressed', 'true');
    await expect(buttons.nth(1)).toHaveClass(/\bbtn-poster\b/);
    await expect(buttons.first()).toHaveClass(/\bbtn-paper\b/);

    // A narrower window: the dropdown in the header beside Share
    await page.setViewportSize({ width: 1100, height: 720 });
    await expect(header.getByRole('group', { name: 'Which list' })).toHaveCount(0);
    const picker = await theDropdown();
    await expect(header.getByRole('combobox', { name: 'Which list' })).toHaveCount(1);
    await expect(picker).toHaveValue('WONDERS');
    await levelThenRight(picker, share);
  }

  // Another list: its first chapter, or on a phone its chapters
  await chooseList(panel, 'JOURNEYS');
  await expect(listPicker(panel)).toHaveValue('JOURNEYS');
  await expect(panel.getByRole('navigation', { name: 'Chapters' }).getByRole('button')).toHaveText(['By rail', 'On foot', 'On the road', 'On the water', 'Lines on the globe', 'Thrills']);
  if (!phone) await expect(panel.getByRole('heading', { level: 3, name: 'By rail' })).toHaveCount(1);
  const spills = await panel.evaluate((el) => el.getBoundingClientRect().right > window.innerWidth + 1);
  expect(spills).toBe(false);
});

// 17 Dec 2026, the user's wish: the gap between the rows of cards 80% less
test('keeps its rows of cards close together', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const phone = test.info().project.name === 'phone';
  const panel = await oneShots(page);
  if (phone) await panel.getByRole('navigation', { name: 'Chapters' }).getByRole('button', { name: 'On safari' }).click();
  await expect(card(panel, 'lion')).toBeVisible();
  const gap = await panel.locator('[data-one-shot-group]').evaluate((grid) => {
    const boxes = [...grid.querySelectorAll('[data-one-shot]')].map((el) => el.getBoundingClientRect());
    const top = boxes[0].top;
    const firstRowBottom = Math.max(...boxes.filter((b) => Math.abs(b.top - top) < 1).map((b) => b.bottom));
    const nextTop = Math.min(...boxes.filter((b) => b.top > top + 1).map((b) => b.top));
    return nextTop - firstRowBottom;
  });
  expect(gap).toBeCloseTo(phone ? 3.2 : 4, 0);
});

test('stands as tall and wide as the photo album, a tick’s seal never cut off', async ({ page }) => {
  await openMap(page);
  const viewport = page.viewportSize();
  const album = await openTool(page, 'Photo album', 'Photo album');
  const albumBox = await album.boundingBox();
  await album.getByRole('button', { name: 'Close Photo album' }).click();
  await expect(album).toHaveCount(0);

  const panel = await oneShots(page);
  const box = await panel.boundingBox();
  // Half the other panels' room: 3rem above while the banner shows, 2.25rem below; the album's width
  expect(Math.round(box.y)).toBe(48);
  expect(Math.round(viewport.height - box.y - box.height)).toBe(36);
  expect(Math.round(box.x)).toBe(Math.round(albumBox.x));
  expect(Math.round(box.width)).toBe(Math.round(albumBox.width));

  // The first card's seal whole inside the chapter's scrolling box
  const seal = await card(panel, 'lion').locator('[data-one-shot-seal]').boundingBox();
  const scroller = await card(panel, 'lion').evaluate((el) => {
    let box = el.parentElement;
    while (box && getComputedStyle(box).overflowY !== 'auto') box = box.parentElement;
    const r = box.getBoundingClientRect();
    return { top: r.top, right: r.right };
  });
  expect(seal.y).toBeGreaterThanOrEqual(scroller.top);
  expect(seal.x + seal.width).toBeLessThanOrEqual(scroller.right);
});

// 17 Dec 2026, the user's wish: "have its size fixed at the full size, have a custom loading spinner
// with the container icon if there is any loading time anywhere on it. and not shrink"
test('keeps its whole height on every list and chapter', async ({ page }) => {
  await openMap(page);
  const viewport = page.viewportSize();
  const panel = await oneShots(page);
  await expect(card(panel, 'lion')).toBeVisible();
  const sameSize = async () => {
    const box = await panel.boundingBox();
    expect(Math.round(box.y)).toBe(48);
    expect(Math.round(viewport.height - box.y - box.height)).toBe(36);
  };
  await sameSize();
  for (const list of ['WONDERS', 'JOURNEYS', 'WILDLIFE']) {
    await chooseList(panel, list);
    await sameSize();
  }
  // A chapter of a few, and the longest
  await openChapter(panel, 'Birds');
  await sameSize();
  await openChapter(panel, 'On safari');
  await sameSize();
});

test('shows the album’s loading page round its binoculars, at its whole height, until its photos’ credits arrive', async ({ page }) => {
  let release;
  const held = new Promise((done) => (release = done));
  await page.route('**/src/utils/oneShots/oneShotPhotos.js*', async (route) => {
    await held;
    await route.continue();
  });
  await openMap(page);
  const viewport = page.viewportSize();
  const panel = await oneShots(page);
  const busy = panel.locator('[data-panel-busy]');
  await expect(busy).toBeVisible();
  await expect(busy).toContainText('Opening Life’s One Shots…');
  await expect(busy.locator('[data-busy-ring]')).toBeVisible();
  await expect(panel.locator('[data-one-shot-chapters]')).toHaveCount(0);
  const box = await panel.boundingBox();
  expect(Math.round(box.y)).toBe(48);
  expect(Math.round(viewport.height - box.y - box.height)).toBe(36);
  // The loading page fills the panel under its words
  const page_ = await busy.boundingBox();
  expect(page_.height).toBeGreaterThan(box.height * 0.6);

  release();
  await expect(panel.locator('[data-one-shot-chapters]')).toBeVisible();
  await expect(busy).toHaveCount(0);
  const after = await panel.boundingBox();
  expect(Math.round(after.height)).toBe(Math.round(box.height));
});

test('a tick takes photos of you with it: chosen, one put on the card, one uploaded from its dialog', async ({ page }) => {
  await openMap(page);
  const panel = await oneShots(page);
  await expect(card(panel, 'lion').locator('[data-own-photo]')).toHaveCount(0);
  await card(panel, 'lion').getByRole('button').click();
  const dialog = page.getByRole('dialog', { name: 'Lion' });
  const photos = dialog.getByRole('group', { name: 'Your photos' });
  await photos.getByRole('button', { name: 'Choose from your albums' }).click();
  const offered = photos.locator('button[aria-pressed]');
  await offered.nth(0).click();
  await offered.nth(1).click();
  await photos.getByRole('button', { name: 'Choose from your albums' }).click();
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
  await openChapter(panel, 'Birds');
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
  await expect(card(panel, 'puffin').locator('[data-one-shot-seen]')).toHaveCount(0);
  await expect(card(panel, 'puffin').locator('[data-one-shot-seal]')).toHaveCount(0);
  // The safari's four are still ticked
  await expect(listChoice(panel, 'WILDLIFE')).toHaveText('Wildlife 4/80');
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
  await chooseList(panel, 'JOURNEYS');
  await openChapter(panel, 'Lines on the globe');
  await expect(card(panel, 'equator').locator('[data-one-shot-seen]')).toHaveText('2019');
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
