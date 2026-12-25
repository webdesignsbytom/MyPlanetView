import { test, expect, HOME_SHARE_CODE, MOCK_STORE_KEY, goInApp, makeJpeg, mapReady, opacityOf, openMap, openTool, sharedMapReady, signOut, stopCelebrationAt } from './fixtures.js';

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

// 21 Dec 2026, the user's report: a visitor on a shared map read "Your photos · 2/5" of the
// owner's photos; since 22 Dec 2026 the photo bar under the photo, the photos alone
test('a visitor sees a tick’s photos alone, never “your”, nor a plus', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  await page.evaluate((key) => {
    const db = JSON.parse(localStorage.getItem(key));
    db.maps.find((m) => m.id === 'map-home').linkAccess = 'ANYONE_WITH_LINK';
    db.oneShots.find((tick) => tick.mapId === 'map-home' && tick.itemKey === 'puffin').photoIds = ['photo-eiffel', 'photo-colosseum'];
    localStorage.setItem(key, JSON.stringify(db));
  }, MOCK_STORE_KEY);
  await signOut(page);
  await goInApp(page, `/shared/${HOME_SHARE_CODE}`);
  await sharedMapReady(page);
  const panel = await oneShots(page);
  await openChapter(panel, 'Birds');
  await card(panel, 'puffin').getByRole('button').first().click();
  const dialog = page.getByRole('dialog', { name: 'Atlantic puffin' });
  await expect(dialog.locator('[data-one-shot-photo-bar]').getByRole('list', { name: 'Photos of it' }).getByRole('listitem')).toHaveCount(2);
  await expect(dialog.locator('[data-one-shot-add-photo]')).toHaveCount(0);
  await expect(dialog).not.toContainText('Your photos');
});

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
  // The burgundy buttons' one thin line of muted gold, no thick edge or rings inside it (25 Dec
  // 2026, the user's report)
  await expect(seal).toHaveCSS('border-top-width', '1px');
  await expect(seal).toHaveCSS('border-top-color', 'rgb(185, 148, 79)'); // --atlas-gold-muted
  expect(await seal.evaluate((el) => getComputedStyle(el).boxShadow)).not.toContain('inset');
  await expect(card(panel, 'bald-eagle').locator('[data-one-shot-seal]')).toHaveCount(0);
  // Each photo a print in the landmark cards' white frame, never at an angle (19 Dec 2026, the user's wish)
  for (const key of ['puffin', 'bald-eagle']) {
    const print = card(panel, key).locator('button > span').first().locator(':scope > *').first();
    await expect(print).toHaveCSS('border-top-width', '4px');
    await expect(print).toHaveCSS('border-top-color', 'color(srgb 0.997176 0.987294 0.972471)');
    await expect(print).toHaveCSS('border-top-left-radius', '0px');
    await expect(print).toHaveCSS('transform', 'none');
  }

  // Nature's wonders: a volcano erupting, in Italy
  await expect(listChoice(panel, 'WONDERS')).toHaveText('Nature’s wonders 0/32');
  await chooseList(panel, 'WONDERS');
  await openChapter(panel, 'Volcanoes');
  await card(panel, 'erupting-volcano').getByRole('button').click();
  const dialog = page.getByRole('dialog', { name: 'A volcano erupting' });
  // Laid out as the user drew it (18 Dec 2026): the photo across the top, its name, list and
  // group and "Not yet seen" over it, a gold line along its foot
  const hero = dialog.locator('[data-one-shot-hero]');
  await expect(hero.getByRole('heading', { level: 2, name: 'A volcano erupting' })).toBeVisible();
  await expect(hero).toContainText('Nature’s wonders · Volcanoes');
  await expect(hero.locator('[data-one-shot-not-ticked]')).toHaveText('Not yet seen');
  const [heroBox, ruleBox] = [await hero.boundingBox(), await hero.locator('[data-one-shot-hero-rule]').boundingBox()];
  expect(Math.abs(ruleBox.y + ruleBox.height - (heroBox.y + heroBox.height))).toBeLessThan(1);
  // "When" beside "Where" and "Albums" beside "Upload" on every screen (18 Dec 2026, the user's
  // design); "Tick it" beside the Travel Desk where the screen has room (9 Dec 2026, the user's
  // wish), one above the other on a phone
  const side = async (a, b) => {
    const [x, y] = [await a.boundingBox(), await b.boundingBox()];
    return Math.abs(x.y - y.y) < 2 && y.x > x.x + x.width - 1;
  };
  const wide = page.viewportSize().width >= 640;
  const albums = dialog.getByRole('button', { name: 'Choose from your albums' });
  for (const [a, b, together] of [
    [dialog.getByRole('combobox', { name: 'When' }), dialog.getByRole('combobox', { name: 'Where' }), true],
    [albums, dialog.getByRole('button', { name: 'Upload new photos' }), true],
    [dialog.getByRole('button', { name: 'Tick it' }), dialog.getByRole('button', { name: 'Travel Desk' }), wide],
  ]) {
    expect(await side(a, b)).toBe(together);
  }
  // "Your photos · 0/5", a label as "When" is, centred over the two buttons, which are shaped
  // and sized as the fields are (the user's wishes)
  const legend = dialog.getByRole('group', { name: 'Your photos' }).locator('legend');
  await expect(legend).toHaveText('Your photos · 0/5');
  const label = dialog.getByText('When', { exact: true });
  for (const prop of ['color', 'font-size', 'font-family']) {
    expect(await legend.evaluate((el, p) => getComputedStyle(el).getPropertyValue(p), prop)).toBe(await label.evaluate((el, p) => getComputedStyle(el).getPropertyValue(p), prop));
  }
  await expect(legend).toHaveCSS('text-align', 'center');
  const where = dialog.getByRole('combobox', { name: 'Where' });
  await expect(albums).toHaveText('Albums');
  await expect(albums).toHaveCSS('border-radius', await where.evaluate((el) => getComputedStyle(el).borderRadius));
  expect(Math.abs((await albums.boundingBox()).height - (await where.boundingBox()).height)).toBeLessThan(1.5);
  // Upload: a dialog of its own over the form (18 Dec 2026, the user's wish: "a new container over
  // the top"), the drop box alone, the photos going where "Where" says
  const uploadButton = dialog.getByRole('button', { name: 'Upload new photos' });
  await uploadButton.click();
  const uploads = page.getByRole('dialog', { name: 'Upload photos' });
  await expect(uploads.locator('[data-upload-count]')).toHaveText('0 of 5 chosen');
  await expect(uploads.getByText('Choose photos', { exact: true })).toBeVisible();
  await expect(uploads.getByRole('combobox')).toHaveCount(0);
  await expect(dialog.locator('[data-photo-source-part]')).toHaveCount(0);
  await uploads.getByRole('button', { name: 'Done' }).click();
  await expect(uploads).toBeHidden();
  await expect(uploadButton).toBeFocused();
  // The close stamp stays in the dialog's corner while the rest scrolls under it (18 Dec 2026,
  // the user's wish: "fixed at the top in that position so it stays when we scroll"); room to
  // scroll made below the form, as a tall phone fits it all
  const close = dialog.getByRole('button', { name: 'Close' });
  const body = dialog.locator('[data-modal-body]');
  const stampBefore = await close.boundingBox();
  const heroBefore = await hero.boundingBox();
  await body.evaluate((el) => {
    const room = document.createElement('div');
    room.style.height = '1200px';
    room.dataset.testRoom = '';
    el.append(room);
    el.scrollTo(0, el.scrollHeight);
  });
  await expect.poll(async () => (await hero.boundingBox()).y).toBeLessThan(heroBefore.y - 20);
  const stampAfter = await close.boundingBox();
  expect(Math.abs(stampAfter.y - stampBefore.y) + Math.abs(stampAfter.x - stampBefore.x)).toBeLessThan(1);
  await expect(close).toBeInViewport();
  await body.evaluate((el) => {
    el.querySelector('[data-test-room]').remove();
    el.scrollTo(0, 0);
  });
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
  // Ticked, it's written out with an Edit button, no fields (18 Dec 2026, the user's wish)
  const ticked = page.getByRole('dialog', { name: 'A volcano erupting' });
  await expect(ticked.locator('[data-one-shot-tick]')).toHaveText('Seen: In Italy');
  await expect(ticked.locator('[data-one-shot-stamp]')).toHaveText('ITALYSEEN');
  await expect(ticked.locator('[data-one-shot-detail="where"] dd')).toHaveText(['IT', 'Italy']);
  await expect(ticked.getByRole('combobox')).toHaveCount(0);
  await expect(ticked.getByRole('button', { name: 'Edit' })).toBeVisible();
});

// 18 Dec 2026, the user's report: on a phone the dialog was a little smaller than the panel under
// it, which looked bad
test('on a phone the dialog is the One Shots panel’s own size, exactly over it', { tag: '@phone' }, async ({ page }) => {
  test.skip(page.viewportSize().width >= 640, 'a phone’s');
  await openMap(page);
  const panel = await oneShots(page);
  await openChapter(panel, 'On safari');
  await card(panel, 'leopard').getByRole('button').click();
  const dialog = page.getByRole('dialog', { name: 'Leopard' });
  await expect(dialog.locator('[data-one-shot-hero]')).toBeVisible();
  const [under, over] = [await panel.boundingBox(), await dialog.boundingBox()];
  for (const side of ['x', 'y', 'width', 'height']) expect(Math.abs(over[side] - under[side])).toBeLessThan(1.5);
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
  // Each named by its chapter alone, in order
  const names = ['On safari', 'Asia', 'The Americas', 'Australia and New Zealand', 'The cold north and south', 'In the ocean', 'Nudibranchs', 'Birds'];
  await expect(rows).toHaveCount(names.length);
  for (const [i, name] of names.entries()) await expect(rows.nth(i)).toHaveAccessibleName(name);
  // 22 Dec 2026, the user's pick from the design lab: each a slim ticket, its icon on a stub
  // behind a dashed perforation punched at both ends, how many of it are ticked on its right (the
  // seed's lion, elephant, giraffe and rhino)
  const safari = rows.first();
  await expect(safari.locator('[data-one-shot-chapter-count]')).toContainText('4/18');
  await expect(safari).toHaveAccessibleDescription('4 of 18 ticked');
  const punch = await safari.evaluate((button) => {
    const ticket = button.closest('li');
    const stub = button.querySelector('[data-one-shot-stub]').getBoundingClientRect();
    const [top] = [...ticket.querySelectorAll('.stub-ticket-notch')].map((n) => n.getBoundingClientRect());
    return { overflow: getComputedStyle(ticket).overflow, middle: top.left + top.width / 2, line: stub.right - 1, top: top.top + top.height / 2, edge: ticket.getBoundingClientRect().top };
  });
  // Each notch a half circle: its middle on the dashed line and on the ticket's top, the rest cut off
  expect(punch.overflow).toBe('hidden');
  expect(Math.abs(punch.middle - punch.line)).toBeLessThan(1.5);
  expect(Math.abs(punch.top - punch.edge)).toBeLessThan(2);
  // The user's own icons in the look's gold
  await expect(index.locator('[data-group-icon="picture"]')).toHaveCount(8);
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
    // The first chapter beside the index, the one showing a burgundy ticket with the brighter gold
    // edge, its name not said again over its cards (the user's wish), only for screen readers
    await expect(rows.first()).toHaveAttribute('aria-current', 'true');
    const ticketLook = (row) => row.evaluate((button) => {
      const style = getComputedStyle(button.closest('li'));
      return { edge: style.borderTopColor, paper: style.backgroundImage };
    });
    const [chosenLook, otherLook] = await Promise.all([ticketLook(rows.first()), ticketLook(rows.nth(1))]);
    expect(chosenLook.edge).toBe('rgb(237, 189, 100)'); // --atlas-gold
    expect(chosenLook.paper).not.toBe(otherLook.paper);
    expect(otherLook.edge).not.toBe('rgb(237, 189, 100)');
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
// where they fit a button each, the site's blue secondary buttons with the chosen one burgundy, else
// the site's own dropdown (the same day, the user's wishes: a burgundy pill "looks terrible"). No
// Share in the header since 19 Dec 2026 (the user's wish: it showed the world; each tick shares itself)
test('its lists: a button each where they fit, else the site’s dropdown, each with its count, and the panel never spills', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const phone = test.info().project.name === 'phone';
  const panel = await oneShots(page);
  const header = panel.locator('header');
  await expect(header.getByRole('button', { name: /Share/ })).toHaveCount(0);
  const lists = ['Wildlife 5/105', 'Nature’s wonders 0/32', 'Journeys and feats 0/43'];
  const theDropdown = async () => {
    const picker = listPicker(panel);
    await expect(picker).toHaveCSS('background-color', 'rgb(12, 55, 98)'); // --atlas-field
    await expect(picker).toHaveCSS('border-top-width', '1px');
    return picker;
  };

  if (phone) {
    // Over the chapters, the whole width; nothing in the header
    const picker = await theDropdown();
    await expect(picker.locator('option')).toHaveText(lists);
    await expect(header.getByRole('combobox', { name: 'Which list' })).toHaveCount(0);
  } else {
    // 1280px wide: a button each in the header, the chosen one burgundy, the title on one line
    const buttons = header.getByRole('group', { name: 'Which list' }).getByRole('button');
    await expect(buttons).toHaveText(lists);
    await expect(listPicker(panel)).toHaveCount(0);
    await expect(buttons.first()).toHaveAttribute('aria-pressed', 'true');
    await expect(buttons.first()).toHaveClass(/\bbtn-poster\b/);
    await expect(buttons.nth(1)).toHaveClass(/\bbtn-paper\b/);
    const title = await header.getByRole('heading', { level: 2, name: 'Life’s One Shots' }).boundingBox();
    expect(title.height).toBeLessThan(40);
    await chooseList(panel, 'WONDERS');
    await expect(buttons.nth(1)).toHaveAttribute('aria-pressed', 'true');
    await expect(buttons.nth(1)).toHaveClass(/\bbtn-poster\b/);
    await expect(buttons.first()).toHaveClass(/\bbtn-paper\b/);

    // A narrower window: the dropdown in the header
    await page.setViewportSize({ width: 1100, height: 720 });
    await expect(header.getByRole('group', { name: 'Which list' })).toHaveCount(0);
    const picker = await theDropdown();
    await expect(header.getByRole('combobox', { name: 'Which list' })).toHaveCount(1);
    await expect(picker).toHaveValue('WONDERS');
  }

  // Another list: its first chapter, or on a phone its chapters
  await chooseList(panel, 'JOURNEYS');
  await expect(listPicker(panel)).toHaveValue('JOURNEYS');
  // Each chapter named by itself (its ticket's count is its description)
  const journeys = panel.getByRole('navigation', { name: 'Chapters' }).getByRole('button');
  const journeyNames = ['By rail', 'On foot', 'On the road', 'On the water', 'Lines on the globe', 'Thrills'];
  await expect(journeys).toHaveCount(journeyNames.length);
  for (const [i, name] of journeyNames.entries()) await expect(journeys.nth(i)).toHaveAccessibleName(name);
  if (!phone) await expect(panel.getByRole('heading', { level: 3, name: 'By rail' })).toHaveCount(1);
  const spills = await panel.evaluate((el) => el.getBoundingClientRect().right > window.innerWidth + 1);
  expect(spills).toBe(false);
});

// 17 Dec 2026, the user's wish: the gap between the rows of cards 80% less; 19 Dec 2026, the
// user's wish: the pictures as far apart across as the photo album's (its gap-3, a phone's gap-2.5)
test('keeps its cards close together, the pictures as far apart across as the album’s', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const phone = test.info().project.name === 'phone';
  const panel = await oneShots(page);
  if (phone) await panel.getByRole('navigation', { name: 'Chapters' }).getByRole('button', { name: 'On safari' }).click();
  await expect(card(panel, 'lion')).toBeVisible();
  const { rows, across } = await panel.locator('[data-one-shot-group]').evaluate((grid) => {
    const boxes = [...grid.querySelectorAll('[data-one-shot]')].map((el) => el.getBoundingClientRect());
    const top = boxes[0].top;
    const firstRowBottom = Math.max(...boxes.filter((b) => Math.abs(b.top - top) < 1).map((b) => b.bottom));
    const nextTop = Math.min(...boxes.filter((b) => b.top > top + 1).map((b) => b.top));
    // The first two pictures side by side
    const pictures = [...grid.querySelectorAll('[data-one-shot] button > span:first-child')].slice(0, 2).map((el) => el.getBoundingClientRect());
    return { rows: nextTop - firstRowBottom, across: pictures[1].left - pictures[0].right };
  });
  expect(rows).toBeCloseTo(phone ? 3.2 : 4, 0);
  expect(across).toBeCloseTo(phone ? 10 : 12, 0);
});

// 19 Dec 2026, the user's report: on a phone the photos sat a little inside the dropdown above
// them ("even this out"). The pictures keep to the chapter's column on every screen, on a phone
// exactly under the dropdown
test('its pictures line up with the edges of what’s above them', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const phone = test.info().project.name === 'phone';
  const panel = await oneShots(page);
  if (phone) await panel.getByRole('navigation', { name: 'Chapters' }).getByRole('button', { name: 'On safari' }).click();
  await expect(card(panel, 'lion')).toBeVisible();
  const edges = await panel.locator('[data-one-shot-group]').evaluate((grid) => {
    const pictures = [...grid.querySelectorAll('[data-one-shot] button > span:first-child')].map((el) => el.getBoundingClientRect());
    const firstRow = pictures.filter((b) => Math.abs(b.top - pictures[0].top) < 1);
    let scroller = grid.parentElement;
    while (getComputedStyle(scroller).overflowY !== 'auto') scroller = scroller.parentElement;
    const box = scroller.getBoundingClientRect();
    const style = getComputedStyle(scroller);
    return {
      across: firstRow.length,
      left: Math.min(...firstRow.map((b) => b.left)),
      right: Math.max(...firstRow.map((b) => b.right)),
      columnLeft: box.left + parseFloat(style.paddingLeft),
      columnRight: box.right - parseFloat(style.paddingRight),
    };
  });
  const near = (a, b) => expect(Math.abs(a - b)).toBeLessThan(1);
  expect(edges.across).toBeGreaterThan(1);
  near(edges.left, edges.columnLeft);
  near(edges.right, edges.columnRight);
  if (phone) {
    const picker = await listPicker(panel).boundingBox();
    near(edges.left, picker.x);
    near(edges.right, picker.x + picker.width);
  }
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
  // Half the other panels' room: 2.25rem above and below (the map has no banner since 23 Dec 2026); the album's width
  expect(Math.round(box.y)).toBe(36);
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
    expect(Math.round(box.y)).toBe(36);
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
  expect(Math.round(box.y)).toBe(36);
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

test('a tick takes photos of you with it: chosen, one put on the card, more uploaded in a dialog over it', async ({ page }) => {
  await openMap(page);
  const panel = await oneShots(page);
  await expect(card(panel, 'lion').locator('[data-own-photo]')).toHaveCount(0);
  await card(panel, 'lion').getByRole('button').click();
  const dialog = page.getByRole('dialog', { name: 'Lion' });
  // Ticked with no photos: written out, with a box offering to add some, which opens the form
  // (18 Dec 2026, the user's wish: "we still have space for the persons images")
  const none = dialog.locator('[data-one-shot-no-photos]');
  await expect(none).toContainText('None of yours yet: up to 5.');
  await none.getByRole('button', { name: 'Add photos' }).click();
  await expect(dialog.getByRole('combobox', { name: 'When' })).toBeFocused();
  const photos = dialog.getByRole('group', { name: 'Your photos' });
  // "Albums" opens the photo album over it to choose in (18 Dec 2026, the user's wish: "if it can
  // open the album container we already have in the menu bar that would be great")
  await photos.getByRole('button', { name: 'Choose from your albums' }).click();
  const picker = page.getByRole('dialog', { name: 'Choose your photos' });
  await expect(picker.getByRole('combobox', { name: /show the photos/i })).toBeVisible();
  const offered = picker.locator('[data-album-photo]');
  await offered.nth(0).click();
  await offered.nth(1).click();
  await expect(picker.locator('[data-album-pick-count]')).toHaveText('2 of 5 chosen');
  await expect(offered.nth(1)).toHaveAttribute('aria-pressed', 'true');
  // A photo chosen in one view is chosen in the others
  await picker.getByRole('combobox', { name: /show the photos/i }).selectOption('taken');
  await expect(picker.locator('[data-album-photo][aria-pressed="true"]').first()).toBeVisible();
  await picker.getByRole('button', { name: 'Done' }).click();
  await expect(picker).toBeHidden();
  await expect(dialog).toBeVisible();
  await expect(photos.locator('legend')).toHaveText('Your photos · 2/5');
  await photos.getByRole('button', { name: 'Put photo 2 on the card' }).click();
  const onCard = await photos.locator('[data-cover-photo] img').getAttribute('src');
  // Three to a row in the site's white photo frame, no words over the one on the card (19 Dec
  // 2026, the user's report: "The image added is tiny. Has the wrong colour background. And i dont
  // see why we need that text saying on the card")
  const tiles = photos.locator('[data-chosen-photos] > li');
  const strip = await photos.locator('[data-chosen-photos]').boundingBox();
  expect((await tiles.first().boundingBox()).width).toBeGreaterThan(strip.width / 3 - 12);
  const white = await page.evaluate(() => {
    const probe = document.createElement('span');
    probe.style.color = 'var(--photo-white)';
    document.body.append(probe);
    const colour = getComputedStyle(probe).color;
    probe.remove();
    return colour;
  });
  await expect(photos.locator('[data-cover-photo]')).toHaveCSS('border-top-color', white);
  await expect(photos.locator('[data-cover-photo] .sr-only')).toHaveText('On the card');
  expect(await photos.locator('[data-cover-photo]').evaluate((tile) => [...tile.querySelectorAll('span')].every((s) => s.className === 'sr-only'))).toBe(true);

  // More, uploaded in a dialog over it, join it: only as many as fit, each a small preview
  // (18 Dec 2026, the user's wish: "upload 1 or 5 images at once … a very small preview below")
  await dialog.getByRole('button', { name: 'Upload new photos' }).click();
  const uploads = page.getByRole('dialog', { name: 'Upload photos' });
  await expect(uploads.locator('[data-upload-count]')).toHaveText('2 of 5 chosen');
  const files = [];
  for (const n of [1, 2, 3, 4]) files.push(await makeJpeg(page, { name: `with-the-lion-${n}.jpg` }));
  await uploads.getByLabel(/choose photos/i).setInputFiles(files);
  await expect(uploads.locator('[data-upload-room-note]')).toHaveText('Only 3 more fit, so the first 3 were taken.');
  const previews = uploads.getByRole('list', { name: 'Your uploads' }).getByRole('listitem');
  await expect(previews).toHaveCount(3);
  await expect(uploads.locator('[data-upload-preview="done"]')).toHaveCount(3);
  await expect(previews).toHaveText(['with-the-lion-1.jpg: Added', 'with-the-lion-2.jpg: Added', 'with-the-lion-3.jpg: Added']);
  for (const img of await previews.locator('img').all()) expect(await img.evaluate((el) => el.naturalWidth)).toBeGreaterThan(0);
  const tile = await previews.first().boundingBox();
  expect(Math.round(tile.width)).toBe(64);
  await expect(uploads.locator('[data-upload-count]')).toHaveText('5 of 5 chosen');
  await expect(uploads.getByText('That’s the most: 5. Untick one to choose another.')).toBeVisible();
  await expect(uploads.locator('input[type="file"]')).toBeDisabled();
  await uploads.getByRole('button', { name: 'Done' }).click();
  await expect(uploads).toBeHidden();
  await expect(photos.locator('legend')).toHaveText('Your photos · 5/5');
  await expect(photos.getByRole('list', { name: 'Chosen photos' }).getByRole('listitem')).toHaveCount(5);
  await dialog.getByRole('button', { name: 'Save' }).click();
  await expect(dialog).toBeHidden();

  // Your photo on its card, and all three in its dialog, written out under the tick
  await expect(card(panel, 'lion').locator('[data-own-photo] img')).toHaveAttribute('src', onCard);
  await card(panel, 'lion').getByRole('button').click();
  await expect(dialog.locator('[data-one-shot-own-photos="5"]')).toBeVisible();
  // The five in the bar under the photo, and no plus once it's full
  await expect(dialog.locator('[data-one-shot-photo-bar] [data-one-shot-bar-photo]')).toHaveCount(5);
  await expect(dialog.locator('[data-one-shot-add-photo]')).toHaveCount(0);
  await expect(dialog.getByRole('img', { name: 'Photo 1 of 5: Lion' })).toBeVisible();
  await dialog.getByRole('button', { name: 'Show photo 5' }).click();
  await expect(dialog.getByRole('img', { name: 'Photo 5 of 5: Lion' })).toBeVisible();
});

// 19 Dec 2026, the user's wish: "This share button on the one shots container doesnt open a share
// of a one shot. It just shows the world … add it to the one shot item. And actually share the one
// shot image": a tick's dialog shares that one, its photo as a print with the credit its licence asks for
test('a tick shares a picture of itself from its dialog', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const panel = await oneShots(page);
  await openChapter(panel, 'Birds');
  await card(panel, 'puffin').getByRole('button').click();
  const dialog = page.getByRole('dialog', { name: 'Atlantic puffin' });
  await expect(dialog.locator('[data-one-shot-actions]').getByRole('button')).toHaveText(['Edit', 'Share', 'Take it off']);
  await dialog.getByRole('button', { name: 'Share', exact: true }).click();
  const share = page.getByRole('dialog', { name: 'Share your One Shot' });
  await expect(share).toBeVisible();
  await expect(share.locator('[data-share-frame] img')).toBeVisible({ timeout: 20_000 });
  await expect(share.getByRole('textbox')).toHaveValue('Seen it: Atlantic puffin, in Ireland! 5 of 105 animals on my Life’s One Shots.');
  // Closing it goes back to the One Shot
  await share.getByRole('button', { name: /^Close/ }).click();
  await expect(share).toBeHidden();
  await expect(dialog).toBeVisible();
});

// 22 Dec 2026, the user's pick from the design lab ("Stamped ticket"): the gold seen stamp over the
// photo, the photo bar joined under it (its photos with no frame: "remove the white borders from
// the images uploaded"), and the tick written out as a ticket, perforated across before its stub
test('a tick is written out as a stamped ticket', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  await page.evaluate((key) => {
    const db = JSON.parse(localStorage.getItem(key));
    db.oneShots.find((tick) => tick.mapId === 'map-home' && tick.itemKey === 'puffin').photoIds = ['photo-eiffel', 'photo-colosseum'];
    localStorage.setItem(key, JSON.stringify(db));
  }, MOCK_STORE_KEY);
  await page.reload();
  await mapReady(page);
  const panel = await oneShots(page);
  await openChapter(panel, 'Birds');
  await card(panel, 'puffin').getByRole('button').first().click();
  const dialog = page.getByRole('dialog', { name: 'Atlantic puffin' });
  const [hero, stamp, bar] = [dialog.locator('[data-one-shot-hero]'), dialog.locator('[data-one-shot-stamp]'), dialog.locator('[data-one-shot-photo-bar]')];
  await expect(stamp).toHaveText('IRELANDJUN 2013SEEN');
  await expect(dialog.locator('[data-one-shot-tick]')).toHaveText('Seen: June 2013, in Ireland');
  await expect(dialog.locator('[data-one-shot-detail="when"] dd')).toHaveText(['June', '2013']);
  await expect(dialog.locator('[data-one-shot-detail="where"] dd')).toHaveText(['IE', 'Ireland']);
  await expect(dialog.locator('[data-one-shot-stub-line]')).toContainText('Life’s One Shots');
  await expect(dialog.locator('[data-one-shot-number]')).toHaveText('IE·2013');

  // The bar joined under the photo, its photos with no frame, a plus after them
  const photos = bar.locator('[data-one-shot-bar-photo]');
  await expect(photos).toHaveCount(2);
  await expect(photos.first()).toHaveCSS('border-top-width', '0px');
  await expect(bar.locator('[data-one-shot-add-photo]')).toBeVisible();
  const [heroBox, stampBox, barBox, lastBox] = await Promise.all([hero.boundingBox(), stamp.boundingBox(), bar.boundingBox(), bar.locator('li').last().boundingBox()]);
  const foot = heroBox.y + heroBox.height;
  expect(Math.abs(barBox.y - foot)).toBeLessThan(1);
  const { width, height } = page.viewportSize();
  if (width >= 768 && height >= 500) {
    // Wider than a phone, the stamp hangs off the photo's foot over the bar's empty end
    expect(stampBox.y + stampBox.height).toBeGreaterThan(foot + 20);
    expect(lastBox.x + lastBox.width).toBeLessThan(stampBox.x);
  } else {
    // On a phone, on the photo's corner
    expect(stampBox.y + stampBox.height).toBeLessThanOrEqual(foot + 1);
  }

  // The perforation across the whole dialog
  const [dialogBox, perfBox] = await Promise.all([dialog.boundingBox(), dialog.locator('[data-one-shot-perforation]').boundingBox()]);
  expect(Math.abs(perfBox.x - dialogBox.x)).toBeLessThan(2);
  expect(perfBox.width).toBeGreaterThan(dialogBox.width - 20);
  // ...its punches never giving the dialog a sideways scroll (22 Dec 2026, the user's report)
  const body = dialog.locator('[data-modal-body]');
  const sideways = await body.evaluate((el) => el.scrollWidth - el.clientWidth);
  expect(sideways).toBe(0);
});

test('a tick is changed, and taken off', async ({ page }) => {
  await openMap(page);
  const panel = await oneShots(page);
  await openChapter(panel, 'Birds');
  await card(panel, 'puffin').getByRole('button').click();
  const dialog = page.getByRole('dialog', { name: 'Atlantic puffin' });
  // Written out, no fields, until Edit (18 Dec 2026, the user's wish); Cancel goes back
  await expect(dialog.locator('[data-one-shot-detail="note"]')).toHaveText('“On the Skelligs”');
  await expect(dialog.getByRole('textbox')).toHaveCount(0);
  await dialog.getByRole('button', { name: 'Edit' }).click();
  await expect(dialog.getByRole('combobox', { name: 'When' })).toBeFocused();
  await dialog.getByRole('button', { name: 'Cancel' }).click();
  await expect(dialog.getByRole('button', { name: 'Edit' })).toBeFocused();
  await dialog.getByRole('button', { name: 'Edit' }).click();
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
  await expect(listChoice(panel, 'WILDLIFE')).toHaveText('Wildlife 4/105');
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

  test('a first tick is celebrated with its photo and how far along its list is', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const panel = await oneShots(page);
    // The lion is ticked already (the seed's safari)
    await openChapter(panel, 'On safari');
    await card(panel, 'leopard').getByRole('button').click();
    await page.getByRole('dialog', { name: 'Leopard' }).getByRole('button', { name: 'Tick it' }).click();
    const party = page.getByRole('dialog', { name: 'Leopard' }).and(page.locator('[data-celebration]'));
    await expect(party).toBeVisible();
    await expect(party.getByText('Seen it!')).toBeVisible();
    // Its photo a print in a white frame, whole above the ticket on every screen (19 Dec 2026, the
    // user's report: "should have a white border and not be hidden by the blue container")
    const print = party.locator('[data-celebration-print]');
    const white = await page.evaluate(() => {
      const probe = document.createElement('span');
      probe.style.color = 'var(--photo-white)';
      document.body.append(probe);
      const colour = getComputedStyle(probe).color;
      probe.remove();
      return colour;
    });
    await expect(print).toHaveCSS('background-color', white);
    const [printBox, ticket] = [await print.boundingBox(), await party.locator('[data-celebration-ticket]').boundingBox()];
    if (page.viewportSize().width < 1024 && page.viewportSize().height >= 500) expect(printBox.y + printBox.height).toBeLessThanOrEqual(ticket.y + 1);
    else expect(printBox.x + printBox.width <= ticket.x + 1 || printBox.y + printBox.height <= ticket.y + 1).toBe(true);
    await expect(party).toHaveAccessibleDescription('Ticked in Life’s One Shots.');
    await expect(party.locator('[data-celebration-progress]')).toHaveText('6 of 105 animals ticked');
    // Nothing of the passport's (24 Nov 2026, the user: not yet)
    await expect(party.getByRole('link', { name: 'Open passport' })).toHaveCount(0);
    await party.getByRole('button', { name: 'Carry on' }).click();
    await expect(party).toBeHidden();
  });

  // 24 Dec 2026, the user's wish: "they dont all need the plane landing, but we want the same
  // basic style" as the landing. Since 25 Dec 2026 (the user's pick from the lab, its 9, Glint, in
  // place of a camera's flash and rings: "the circles that expand are terrible"): its print
  // dropping in and its photo developing, then a shine across it and sparkles at its corners, the
  // confetti and the stars, and its stamp last
  test.describe('with motion', () => {
    test.use({ contextOptions: { reducedMotion: 'no-preference' } });

    test('a first tick opens with its print dropping in and its photo developing, then a shine across it and sparkles, its stamp last', { tag: '@phone' }, async ({ page }) => {
      await openMap(page);
      const panel = await oneShots(page);
      await openChapter(panel, 'On safari');
      await card(panel, 'leopard').getByRole('button').click();
      await page.getByRole('dialog', { name: 'Leopard' }).getByRole('button', { name: 'Tick it' }).click();
      const party = page.getByRole('dialog', { name: 'Leopard' }).and(page.locator('[data-celebration]'));
      const print = party.locator('[data-celebration-print]');
      await expect(print).toBeVisible();
      const photo = print.locator('.celebration-develop');
      const glint = print.locator('[data-celebration-glint]');
      const sparkles = print.locator('[data-celebration-sparkle]');
      const stamp = party.locator('[data-celebration-one-shot-stamp]');
      // No plane, no flash, no rings
      await expect(party.locator('[data-celebration-plane]')).toHaveCount(0);
      await expect(party.locator('[data-celebration-flash]')).toHaveCount(0);
      await expect(party.locator('[data-celebration-rings]')).toHaveCount(0);
      await expect(sparkles).toHaveCount(3);
      await expect(page.locator('[data-celebration-confetti] > *')).toHaveCount(155);
      const filter = () => photo.evaluate((el) => getComputedStyle(el).filter);
      const sparkleMost = async () => Math.max(...(await Promise.all([0, 1, 2].map((i) => opacityOf(sparkles.nth(i))))));

      // The print on its way, no shine yet
      await stopCelebrationAt(page, 250);
      expect(await opacityOf(print)).toBeLessThan(1);
      expect(await opacityOf(glint)).toBe(0);

      // Landed, its photo still developing, the shine running across it, no stamp yet (it comes
      // a second after the pass slides in, at 1.3 s)
      await stopCelebrationAt(page, 1100);
      expect(await opacityOf(print)).toBe(1);
      expect(await opacityOf(glint)).toBeGreaterThan(0.5);
      expect(parseFloat(/brightness\(([\d.]+)\)/.exec(await filter())[1])).toBeGreaterThan(1.05);
      // In its colours all the way, never black and white (25 Dec 2026, the user's wish)
      expect(await filter()).not.toContain('saturate');
      expect(await filter()).not.toContain('grayscale');
      expect(await opacityOf(stamp)).toBe(0);

      // The sparkles at its corners
      await stopCelebrationAt(page, 1450);
      expect(await sparkleMost()).toBeGreaterThan(0.5);

      // Developed, the shine and the sparkles gone, and the stamp down
      await stopCelebrationAt(page, 2700);
      // No filter left (the browser may give it as each part at its plain value)
      expect(await filter()).toMatch(/^(none|brightness\(1\) contrast\(1\))$/);
      expect(await opacityOf(glint)).toBe(0);
      expect(await sparkleMost()).toBe(0);
      expect(await opacityOf(stamp)).toBe(1);
    });
  });
});
