import { test, expect, closeLandmark, opacityOf, openMap, openSettings, openTool, stopCelebrationAt, tickLandmark } from './fixtures.js';

// The celebration (24 Nov 2026, the user's wish): stars, the landmark's little 3D model and its
// passport stamp when a landmark is stamped for the first time (a tick, or a photo's landmark
// confirmed), and the same for a country marked visited from its ticket or the country list,
// with its outline and entry stamp. Every other test starts with it off (fixtures.js `celebrations`).
test.use({ celebrations: true });

// The celebration named `name` (a country's ticket is a dialog of the same name)
const celebrationOf = (page, name) => page.getByRole('dialog', { name, exact: true }).and(page.locator('[data-celebration]'));

/**
 * The stamp, tilted as the passport tilts it (up to 10°), whole inside the ticket's words, which
 * scroll and cut off what's past their edge: a 7.5rem stamp's top corner rose past it (24 Nov
 * 2026, the user's report: Mongolia's, tilted 8°)
 */
async function expectStampWhole(party) {
  const [stamp, body] = [await party.locator('[data-celebration-stamp] > *').boundingBox(), await party.locator('[data-celebration-body]').boundingBox()];
  expect(stamp.y).toBeGreaterThanOrEqual(body.y);
  expect(stamp.x).toBeGreaterThanOrEqual(body.x);
  expect(stamp.x + stamp.width).toBeLessThanOrEqual(body.x + body.width);
}

// The passport's "Page 3 of 11: Peru"
const passportPageStatus = (page) => page.getByRole('status').filter({ hasText: /^Page \d+ of \d+: / });

async function openCountry(page, name) {
  const list = await openTool(page, 'Country list', 'Countries');
  await list.getByRole('button', { name, exact: true }).click();
  return page.getByRole('dialog', { name });
}

test('ticking a landmark for the first time celebrates it with its model and its stamp', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const ticket = await openCountry(page, 'Peru');
  await ticket.getByRole('button', { name: /^Show all \d+ landmarks$/ }).click();
  // Ticked in its own card (15 Dec 2026)
  const card = await tickLandmark(page, ticket, 'Machu Picchu');
  const machuPicchu = card.getByRole('checkbox', { name: 'Been to Machu Picchu' });

  const party = celebrationOf(page, 'Machu Picchu');
  await expect(party).toBeVisible();
  // Peru wasn't on the map: the tick marked it
  await expect(party).toHaveAccessibleDescription('Stamped in your passport. Peru is on your map now, with its own page.');
  await expect(party.getByText('Been here!')).toBeVisible();
  await expect(party.locator('[data-celebration-model="machu-picchu"]')).toBeVisible();
  // The stamp as the passport has it: "Been here" in its frame
  await expect(party.locator('[data-celebration-stamp] [data-stamp-been-here]')).toBeAttached();
  await expect(party.locator('[data-celebration-progress]')).toHaveText('1 of 13');

  // Carry on: Peru's own celebration straight after (24 Nov 2026, the user's wish), its stamp
  // undated (14 Dec 2026, the user's wish: a place is never dated by itself)
  await party.getByRole('button', { name: 'Carry on' }).click();
  await expect(party).toBeHidden();
  const peru = celebrationOf(page, 'You visited Peru!');
  await expect(peru).toBeVisible();
  await expect(peru).toHaveAccessibleDescription('Its own page is in your passport now, with its entry stamp.');
  // Undated: the pass says so, to fill in on its ticket
  await expect(peru.locator('[data-celebration-fact="first"] dd')).toHaveText('Not dated yet');
  await expect(peru.locator('[data-celebration-stamp]')).not.toContainText(/\d{4}/);
  // Then back on the landmark's card, focus where it was, the tick kept
  await peru.getByRole('button', { name: 'Carry on' }).click();
  await expect(page.locator('[data-celebration]')).toHaveCount(0);
  await expect(machuPicchu).toBeFocused();
  await expect(machuPicchu).toBeChecked();
  await closeLandmark(card);
  await expect(ticket.locator('[data-landmark-progress]')).toHaveAttribute('data-landmark-progress', '1');

  // The next one, with no model yet: its photo from Wikimedia Commons, and on to the passport
  await tickLandmark(page, ticket, 'Chankillo');
  const second = celebrationOf(page, 'Chankillo');
  await expect(second).toHaveAccessibleDescription('Stamped in your passport, on Peru’s page.');
  await expect(second.locator('[data-celebration-model]')).toHaveCount(0);
  await expect(second.locator('[data-celebration-progress]')).toHaveText('2 of 13');
  await expect(second.getByRole('checkbox')).toHaveCount(0);
  await second.getByRole('link', { name: 'Open passport' }).click();
  await expect(page).toHaveURL(/\/maps\/map-home\/passport$/);
  // Opened at the page its stamp is on: Peru's
  await expect(passportPageStatus(page)).toHaveText(/^Page \d+ of \d+: Peru$/);
});

// 15 Dec 2026, the user's wish: "after completing all the items from a country to visit. i got
// 3/3 we should have another animation after the first animation saying you completed a country.
// well done. share." Estonia has two landmarks, neither stamped on the demo map
test('ticking a country’s last landmark celebrates the country completed, after the landmark, and shares its gold medal', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const ticket = await openCountry(page, 'Estonia');
  const tallinnCard = await tickLandmark(page, ticket, 'Tallinn Old Town');
  // The first: the landmark, then Estonia visited, and nothing completed yet
  const tallinn = celebrationOf(page, 'Tallinn Old Town');
  await expect(tallinn.locator('[data-celebration-progress]')).toHaveText('1 of 2');
  await tallinn.getByRole('button', { name: 'Carry on' }).click();
  const visited = celebrationOf(page, 'You visited Estonia!');
  await visited.getByRole('button', { name: 'Carry on' }).click();
  await expect(page.locator('[data-celebration]')).toHaveCount(0);
  await closeLandmark(tallinnCard);

  // The last: the landmark, then Estonia completed
  await tickLandmark(page, ticket, 'Struve Geodetic Arc (Tartu Observatory)');
  const struve = celebrationOf(page, 'Struve Geodetic Arc (Tartu Observatory)');
  await expect(struve.locator('[data-celebration-progress]')).toHaveText('2 of 2');
  await struve.getByRole('button', { name: 'Carry on' }).click();
  await expect(struve).toBeHidden();
  const complete = celebrationOf(page, 'You completed Estonia!');
  await expect(complete).toBeVisible();
  await expect(complete).toHaveAttribute('data-celebration', 'complete');
  await expect(complete).toHaveAccessibleDescription('Both its landmarks are stamped in your passport: gold for Estonia.');
  await expect(complete.getByText('Well done!')).toBeVisible();
  await expect(complete.locator('[data-celebration-outline="EE"]')).toBeVisible();
  // Its gold medal in the stamp's place, whole on the ticket; no passport button
  await expect(complete.locator('[data-celebration-medal="gold"]')).toBeVisible();
  const [medal, body] = [await complete.locator('[data-celebration-medal] > *').boundingBox(), await complete.locator('[data-celebration-body]').boundingBox()];
  expect(medal.x + medal.width).toBeLessThanOrEqual(body.x + body.width);
  await expect(complete.locator('[data-celebration-stamp]')).toHaveCount(0);
  await expect(complete.getByRole('link', { name: 'Open passport' })).toHaveCount(0);

  // "Share a picture": the gold medal's card
  await complete.getByRole('button', { name: 'Share a picture' }).click();
  await expect(complete).toBeHidden();
  const share = page.getByRole('dialog', { name: 'Share your medal' });
  await expect(share.locator('[data-share-card]')).toHaveAccessibleName('Your share card: Estonia, 2 landmarks stamped, 2 landmarks in Estonia');
  await expect(share.getByRole('textbox', { name: 'Words to go with it' })).toHaveValue('Every one of Estonia’s 2 landmarks, stamped in my travel passport.');
});

test('a landmark confirmed on a photo is celebrated with that photo in its stamp', async ({ page }) => {
  await openMap(page);
  const spain = await openCountry(page, 'Spain');
  await spain.getByRole('button', { name: 'Open Granada' }).click();
  const viewer = page.getByRole('dialog', { name: 'Granada' });
  // Its landmarks in the dialog its edit button opens (17 Dec 2026)
  await viewer.getByRole('button', { name: 'Edit this photo' }).click();
  const edit = page.getByRole('dialog', { name: 'Edit this photo' });
  await edit.getByRole('button', { name: "That's right: Alhambra" }).click();
  // Nothing saved until Save, which saves it all (19 Dec 2026, the user's wish)
  await expect(celebrationOf(page, 'Alhambra')).toBeHidden();
  await edit.getByRole('button', { name: 'Save' }).click();
  await expect(edit).toBeHidden();

  const party = celebrationOf(page, 'Alhambra');
  await expect(party).toBeVisible();
  await expect(party).toHaveAccessibleDescription('Stamped in your passport, on Spain’s page.');
  await expect(party.locator('[data-celebration-model="alhambra"]')).toBeVisible();
  // The photo in the stamp's frame, dated the day it was taken
  await expect(party.locator('[data-celebration-stamp] image')).toHaveCount(1);
  await expect(party.locator('[data-celebration-stamp]')).toContainText('5 AUG 2018');
  await page.keyboard.press('Escape');
  await expect(party).toBeHidden();
  // The viewer's still there, and the match was saved: confirmed when the edit dialog opens again
  await expect(viewer).toBeVisible();
  await viewer.getByRole('button', { name: 'Edit this photo' }).click();
  await expect(edit.getByRole('button', { name: 'Remove Alhambra' })).toBeVisible();
  await expect(edit.getByRole('button', { name: "That's right: Alhambra" })).toHaveCount(0);
});

// 24 Nov 2026, the user's wishes: "You visited Egypt!", the words naming it, its outline above
// its models, "Open passport", no box; and no first visit given (14 Dec 2026, the user's wish:
// "Dont auto add date when visted after saying you have been to a country. Or lived in")
test('marking a country visited from its ticket celebrates its page in the passport, undated', async ({ page }) => {
  await openMap(page);
  const ticket = await openCountry(page, 'Egypt');
  const status = ticket.getByRole('combobox', { name: 'Been there?' });
  await status.selectOption('Visited');

  const party = celebrationOf(page, 'You visited Egypt!');
  await expect(party).toBeVisible();
  await expect(party).toHaveAccessibleDescription('Its own page is in your passport now, with its entry stamp.');
  await expect(party.locator('[data-celebration-stamp]')).toContainText('ADMITTED');
  await expect(party.locator('[data-celebration-stamp]')).not.toContainText(/\d{4}/);
  await expect(party.locator('[data-celebration-outline="EG"]')).toBeVisible();
  await expect(party.locator('[data-celebration-poster]')).toHaveCount(0);
  await expect(party.locator('[data-celebration-model]')).toHaveCount(3);
  // The landing (24 Dec 2026), with reduced motion: the country in its colour over its plain
  // outline, the flight path drawn, and what only shows while moving hidden
  const [colour, pale] = await Promise.all([
    party.locator('[data-celebration-outline="EG"]').boundingBox(),
    party.locator('[data-celebration-outline-pale="EG"]').boundingBox(),
  ]);
  expect(pale).toEqual(colour);
  await expect(party.locator('[data-celebration-flight]')).toBeVisible();
  await expect(party.locator('[data-celebration-plane]')).toHaveCSS('opacity', '0');
  await expect(page.locator('[data-celebration-confetti] > *')).toHaveCount(155);
  await expect(page.locator('[data-celebration-confetti] > *').first()).toHaveCSS('opacity', '0');
  await expect(party.locator('[data-celebration-stamp]')).toHaveCSS('opacity', '1');
  await expect(party.getByRole('link', { name: 'Open passport' })).toBeVisible();
  await expect(party.getByRole('checkbox')).toHaveCount(0);
  // A boarding pass (22 Dec 2026, the user's pick from the design lab): "Boarding pass · Arrived"
  // along its top with the close stamp, the heading under it, its facts in dashed boxes, then on
  // a stub behind a tear line the stamp beside the words and buttons
  await expect(party.locator('[data-celebration-label]')).toHaveText('Boarding pass · Arrived');
  await expect(party.locator('[data-celebration-fact="destination"] dd')).toHaveText('Egypt · EG');
  await expect(party.locator('[data-celebration-fact="first"] dd')).toHaveText('Not dated yet');
  const [close, heading, facts, stamp, carryOn] = await Promise.all([
    party.getByRole('button', { name: 'Close', exact: true }).boundingBox(),
    party.getByRole('heading', { name: 'You visited Egypt!' }).boundingBox(),
    party.locator('[data-celebration-facts]').boundingBox(),
    party.locator('[data-celebration-stamp]').boundingBox(),
    party.getByRole('button', { name: 'Carry on' }).boundingBox(),
  ]);
  expect(heading.y).toBeGreaterThanOrEqual(close.y + close.height - 1);
  expect(facts.y).toBeGreaterThanOrEqual(heading.y + heading.height - 1);
  expect(stamp.y).toBeGreaterThanOrEqual(facts.y + facts.height - 1);
  // The buttons beside the stamp
  expect(carryOn.x).toBeGreaterThanOrEqual(stamp.x + stamp.width - 1);
  await page.keyboard.press('Escape');
  await expect(party).toBeHidden();
  // The ticket's "First went" is empty, to fill in
  await expect(ticket.getByLabel('First went')).toHaveValue('');

  // Lived there, from visited: nothing covers the ticket as it closes
  await status.selectOption('Lived there');
  await expect(status).toHaveValue('LIVED');
  await ticket.getByRole('button', { name: /^Close/ }).first().click();
  await expect(page.locator('[data-celebration]')).toHaveCount(0);
});

// 17 Dec 2026, the user's report: Bali's outline was a jagged polygon of 9 points, 41 on the map
// zoomed in. A small place opens with its detailed outline, fetched as its ticket opened; a big
// one keeps the usual outline (the user: "big countries dont need a complex outline").
test('a small place opens with its detailed outline, a big country with its usual one', async ({ page }) => {
  const points = (outline) => outline.locator('path').evaluateAll((paths) => paths.reduce((n, p) => n + p.getAttribute('d').match(/-?\d+(?:\.\d+)?/g).length / 2, 0));
  await openMap(page);
  const ticket = await openCountry(page, 'Bali');
  await ticket.getByRole('combobox', { name: 'Been there?' }).selectOption('Lived there');
  const bali = celebrationOf(page, 'You lived in Bali!').locator('[data-celebration-outline="XB"]');
  await expect(bali).toBeVisible();
  // Detailed from its first frame, never swapped in after
  await expect(bali).toHaveAttribute('data-outline-detail', 'detailed');
  expect(await points(bali)).toBeGreaterThan(30);
  await page.getByRole('button', { name: 'Carry on' }).click();
  await expect(page.locator('[data-celebration]')).toHaveCount(0);

  await page.getByRole('dialog', { name: 'Bali' }).getByRole('button', { name: /^Close/ }).click();
  const egypt = await openCountry(page, 'Egypt');
  await egypt.getByRole('combobox', { name: 'Been there?' }).selectOption('Visited');
  const outline = celebrationOf(page, 'You visited Egypt!').locator('[data-celebration-outline="EG"]');
  await expect(outline).toBeVisible();
  await expect(outline).toHaveAttribute('data-outline-detail', 'usual');
});

test('a tilted entry stamp sits whole on the ticket, its corner not cut off', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const ticket = await openCountry(page, 'Mongolia');
  await ticket.getByRole('combobox', { name: 'Been there?' }).selectOption('Visited');
  const party = celebrationOf(page, 'You visited Mongolia!');
  await expect(party.locator('[data-celebration-stamp]')).toContainText('MONGOLIA');
  await expectStampWhole(party);
});

/**
 * On a wide screen the picture and its stars stand beside the ticket, level with it, the pair in
 * the middle of the screen, and nothing of the burst passes behind the ticket (4 Dec 2026, the
 * user's wish: the ticket covered the rays' lower half), both 20% bigger once the screen has
 * room for that (70rem wide: the desktop project's 1280px has)
 */
async function expectSideBySide(page, party) {
  const ticket = await party.locator('[data-celebration-ticket]').boundingBox();
  const picture = await party.locator('[data-celebration-picture]').boundingBox();
  const rem = 16;
  const { width } = page.viewportSize();
  const scale = width >= 70 * rem ? 1.2 : 1;
  expect(Math.round(ticket.width)).toBe(Math.round(24 * rem * scale));
  expect(Math.round(picture.width)).toBe(Math.round(30 * rem * scale));
  // Side by side, close together, level
  expect(picture.x + picture.width).toBeLessThanOrEqual(ticket.x);
  expect(ticket.x - (picture.x + picture.width)).toBeLessThanOrEqual(2 * rem);
  const middle = (box) => box.y + box.height / 2;
  expect(Math.abs(middle(picture) - middle(ticket))).toBeLessThanOrEqual(2 * rem);
  // The pair in the middle of the screen
  expect(Math.abs((picture.x + ticket.x + ticket.width) / 2 - width / 2)).toBeLessThanOrEqual(rem);
  // Every star and the sunburst short of the ticket
  const burst = party.locator('[data-celebration-stars] > *');
  expect(await burst.count()).toBeGreaterThan(10);
  for (const box of await Promise.all((await burst.all()).map((part) => part.boundingBox()))) {
    expect(box.x + box.width).toBeLessThanOrEqual(ticket.x);
  }
}

test('on a wide screen the picture and its stars stand beside the ticket, in the middle', async ({ page }) => {
  await openMap(page);
  // A country: its outline and models
  const ticket = await openCountry(page, 'China');
  await ticket.getByRole('combobox', { name: 'Been there?' }).selectOption('Visited');
  const china = celebrationOf(page, 'You visited China!');
  await expect(china.locator('[data-celebration-outline="CN"]')).toBeVisible();
  await expectSideBySide(page, china);
  // A country's picture taller than a landmark's, for its bigger models (24 Dec 2026)
  const countryPicture = await china.locator('[data-celebration-picture]').boundingBox();
  await china.getByRole('button', { name: 'Carry on' }).click();
  await expect(china).toBeHidden();

  // A landmark: its model
  await ticket.getByRole('button', { name: /^Show all \d+ landmarks$/ }).click();
  await tickLandmark(page, ticket, 'Great Wall of China (Badaling)');
  const wall = celebrationOf(page, 'Great Wall of China (Badaling)');
  await expect(wall.locator('[data-celebration-model]')).toBeVisible();
  await expectSideBySide(page, wall);
  const landmarkPicture = await wall.locator('[data-celebration-picture]').boundingBox();
  expect(countryPicture.height).toBeGreaterThan(landmarkPicture.height * 1.3);
});

// 8 Dec 2026, the user's report: on a phone held sideways the picture sat over the ticket and
// the ticket's buttons ran past the screen's foot; side by side now, as on a wide screen
test.describe('on a phone held sideways', () => {
  test.use({ viewport: { width: 860, height: 360 }, isMobile: true, hasTouch: true });

  test('the picture stands beside the ticket, and the ticket’s buttons are inside it, on the screen', async ({ page }) => {
    await openMap(page);
    const ticket = await openCountry(page, 'China');
    await ticket.getByRole('combobox', { name: 'Been there?' }).selectOption('Visited');
    const china = celebrationOf(page, 'You visited China!');
    await expect(china.locator('[data-celebration-outline="CN"]')).toBeVisible();
    const [card, picture] = [await china.locator('[data-celebration-ticket]').boundingBox(), await china.locator('[data-celebration-picture]').boundingBox()];
    expect(picture.x + picture.width).toBeLessThanOrEqual(card.x);
    const middle = (box) => box.y + box.height / 2;
    expect(Math.abs(middle(picture) - middle(card))).toBeLessThanOrEqual(32);
    for (const control of [china.getByRole('link', { name: 'Open passport' }), china.getByRole('button', { name: 'Carry on' })]) {
      const box = await control.boundingBox();
      expect(box.x + box.width).toBeLessThanOrEqual(card.x + card.width);
      expect(box.y + box.height).toBeLessThanOrEqual(card.y + card.height);
      expect(box.y + box.height).toBeLessThanOrEqual(360);
    }
  });
});

// 22 Dec 2026: the boarding pass (the user's pick from the design lab) is taller than the ticket
// it replaced. Whole on the screen, its buttons inside it, on a laptop and on a small phone held
// upright (an iPhone's height with Safari's bars showing)
for (const [screenName, use] of [
  ['a laptop', { viewport: { width: 1280, height: 720 } }],
  ['a small phone', { viewport: { width: 375, height: 667 }, isMobile: true, hasTouch: true }],
  ['an iPhone with its browser bars', { viewport: { width: 390, height: 664 }, isMobile: true, hasTouch: true }],
]) {
  test.describe(`on ${screenName}`, () => {
    test.use(use);

    test('the whole boarding pass is on the screen, its buttons inside it', async ({ page }) => {
      await openMap(page);
      const ticket = await openCountry(page, 'Egypt');
      await ticket.getByRole('combobox', { name: 'Been there?' }).selectOption('Visited');
      const party = celebrationOf(page, 'You visited Egypt!');
      await expect(party.locator('[data-celebration-outline="EG"]')).toBeVisible();
      await expect(party.locator('[data-celebration-facts]')).toBeVisible();
      await expectPassWhole(page, party, [party.getByRole('link', { name: 'Open passport' }), party.getByRole('button', { name: 'Carry on' })]);
    });

    // The tallest stub: a place completed, its gold medal on its ribbon in the stamp's place
    test('a completed country’s pass, its gold medal on the stub, is whole on the screen', async ({ page }) => {
      await openMap(page);
      const ticket = await openCountry(page, 'Estonia');
      const tallinnCard = await tickLandmark(page, ticket, 'Tallinn Old Town');
      await celebrationOf(page, 'Tallinn Old Town').getByRole('button', { name: 'Carry on' }).click();
      await celebrationOf(page, 'You visited Estonia!').getByRole('button', { name: 'Carry on' }).click();
      await expect(page.locator('[data-celebration]')).toHaveCount(0);
      await closeLandmark(tallinnCard);
      await tickLandmark(page, ticket, 'Struve Geodetic Arc (Tartu Observatory)');
      await celebrationOf(page, 'Struve Geodetic Arc (Tartu Observatory)').getByRole('button', { name: 'Carry on' }).click();
      const complete = celebrationOf(page, 'You completed Estonia!');
      await expect(complete.locator('[data-celebration-medal="gold"] img')).toBeVisible();
      await expectPassWhole(page, complete, [complete.getByRole('button', { name: 'Carry on' })]);
    });
  });
}

/** The pass whole on the screen, nothing cut off at its foot, `controls` inside it. */
async function expectPassWhole(page, party, controls) {
  const { height } = page.viewportSize();
  const card = await party.locator('[data-celebration-ticket]').boundingBox();
  expect(card.y).toBeGreaterThanOrEqual(0);
  expect(card.y + card.height).toBeLessThanOrEqual(height);
  for (const control of controls) {
    const box = await control.boundingBox();
    expect(box.y + box.height).toBeLessThanOrEqual(card.y + card.height);
  }
  const [content, shown] = await party.locator('[data-celebration-body]').evaluate((el) => [el.scrollHeight, el.parentElement.clientHeight]);
  expect(content).toBeLessThanOrEqual(shown + 1);
}

// 24 Nov 2026, the user's wish: "Open passport" goes to the new country's page, the cover first
// (its opening), then straight there, the pages between skipped
test('“Open passport” opens the book from its cover straight to the new country’s page', async ({ page }) => {
  await openMap(page);
  const ticket = await openCountry(page, 'Kenya');
  await ticket.getByRole('combobox', { name: 'Been there?' }).selectOption('Visited');
  const party = celebrationOf(page, 'You visited Kenya!');
  await party.getByRole('link', { name: 'Open passport' }).click();
  await expect(page).toHaveURL(/\/maps\/map-home\/passport$/);
  const status = passportPageStatus(page);
  await expect(status).toHaveText(/^Page 1 of \d+: Cover$/);
  await expect(status).toHaveText(/^Page \d+ of \d+: Kenya$/);
  await expect(page.getByRole('heading', { level: 2, name: 'Kenya' })).toBeVisible();
  // It stays there: one turn, from the cover
  await page.waitForTimeout(1000);
  await expect(status).toHaveText(/^Page \d+ of \d+: Kenya$/);
});

// 24 Nov 2026, the user's wish: the country list gives a country its passport page too
test('marking a country visited from the country list celebrates it too, and dates it today', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const list = await openTool(page, 'Country list', 'Countries');
  await list.getByRole('button', { name: 'Status for Chile: Not yet' }).click();
  const chile = list.getByRole('combobox', { name: 'Status for Chile' });
  await expect.poll(() => chile.evaluate((el) => el.contains(document.activeElement))).toBe(true);
  await chile.selectOption('Visited');

  const party = celebrationOf(page, 'You visited Chile!');
  await expect(party).toBeVisible();
  await expect(party).toHaveAccessibleDescription('Its own page is in your passport now, with its entry stamp.');
  await expect(party.locator('[data-celebration-fact="first"] dd')).toHaveText('Not dated yet');
  await expect(party.locator('[data-celebration-outline="CL"]')).toBeVisible();
  // Chile's stamp is tilted 9° the other way
  await expectStampWhole(party);
  await party.getByRole('button', { name: 'Carry on' }).click();
  await expect(party).toBeHidden();
  // Back on the list, the new status shown
  await list.getByRole('heading', { name: 'Countries' }).click();
  await expect(list.getByRole('button', { name: 'Status for Chile: Visited' })).toBeVisible();

  // Its ticket's "First went" is empty (14 Dec 2026, the user's wish: never dated by itself)
  await list.getByRole('button', { name: 'Chile', exact: true }).click();
  await expect(page.getByRole('dialog', { name: 'Chile' }).getByLabel('First went')).toHaveValue('');
});

// 22 Dec 2026, the user's wish: "if i open tick several countries ... and then press the add
// button i need the celebration animations to play for each country"
test('“Tick several countries” celebrates each country it adds, one after another, in the order ticked', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const list = await openTool(page, 'Country list', 'Countries');
  await list.getByRole('button', { name: 'Tick several countries' }).click();
  const asked = page.getByRole('dialog', { name: 'Where have you been?' });
  await asked.getByRole('checkbox', { name: 'Germany', exact: true }).check();
  await asked.getByRole('radio', { name: 'Lived there' }).check();
  await asked.getByRole('checkbox', { name: 'Brazil', exact: true }).check();
  await asked.getByRole('button', { name: 'Add 2 countries to my map' }).click();
  await expect(asked).toHaveCount(0);

  const germany = celebrationOf(page, 'You visited Germany!');
  await expect(germany).toBeVisible();
  await expect(germany.locator('[data-celebration-outline="DE"]')).toBeVisible();
  await germany.getByRole('button', { name: 'Carry on' }).click();
  await expect(germany).toBeHidden();

  const brazil = celebrationOf(page, 'You lived in Brazil!');
  await expect(brazil).toBeVisible();
  await expect(brazil.locator('[data-celebration-outline="BR"]')).toBeVisible();
  await brazil.getByRole('button', { name: 'Carry on' }).click();
  await expect(brazil).toBeHidden();
  await expect(page.locator('[data-celebration]')).toHaveCount(0);
});

test('Settings turns the celebrations off and back on; the screen has no box of its own', async ({ page }) => {
  await openMap(page);
  // In Preferences' Help (18 Dec 2026, the user's redesign of Settings)
  const { settings, part: preferences } = await openSettings(page, 'Preferences');
  const celebrations = preferences.getByRole('switch', { name: 'Celebrations for new stamps and countries' });
  await expect(celebrations).toBeChecked();
  await preferences.getByText('Celebrations for new stamps and countries', { exact: true }).click();
  await expect(celebrations).not.toBeChecked();
  await settings.getByRole('button', { name: 'Close Settings' }).click();

  // A tick stamps quietly
  const ticket = await openCountry(page, 'Peru');
  const caral = await tickLandmark(page, ticket, 'Caral');
  await closeLandmark(caral);
  await expect(ticket.locator('[data-landmark-progress]')).toHaveAttribute('data-landmark-progress', '1');
  await expect(page.locator('[data-celebration]')).toHaveCount(0);
  await ticket.getByRole('button', { name: /^Close/ }).first().click();

  // Settings opens again where it was left, for the visit
  const { part: again } = await openSettings(page, 'Preferences');
  await again.getByText('Celebrations for new stamps and countries', { exact: true }).click();
  await expect(again.getByRole('switch', { name: 'Celebrations for new stamps and countries' })).toBeChecked();
});

// With the animations running (the suite turns motion down): the stamp waits at 2.4× its size
// before it comes down, which gave the ticket a sideways scrollbar (24 Nov 2026, the user's
// report), then an up-and-down one (25 Nov 2026: "there should be no scrollbars on any of
// this"), and it grew a little as it opened ("the container should just open the right size").
test.describe('with motion', () => {
  test.use({ contextOptions: { reducedMotion: 'no-preference' } });

  test('the ticket opens at its size, with no scrollbar, while its stamp comes down', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const ticket = await openCountry(page, 'Peru');
    await ticket.getByRole('button', { name: /^Show all \d+ landmarks$/ }).click();
    await tickLandmark(page, ticket, 'Machu Picchu');

    const party = celebrationOf(page, 'Machu Picchu');
    const body = party.locator('[data-celebration-body]');
    await expect(body).toBeVisible();
    // Its size and its scrollbars: a scrollbar takes width or height from the box
    const measure = () =>
      body.evaluate((el) => {
        const ticketBox = el.parentElement.getBoundingClientRect();
        const style = getComputedStyle(el);
        return {
          overflow: `${style.overflowX} ${style.overflowY}`,
          bars: [el.offsetWidth - el.clientWidth, el.offsetHeight - el.clientHeight],
          size: [Math.round(ticketBox.width), Math.round(ticketBox.height)],
        };
      });
    // As it opens, while the stamp waits big and see-through, and once it has come down: the same
    const opening = await measure();
    expect(opening.overflow).toBe('visible visible');
    expect(opening.bars).toEqual([0, 0]);
    await expect(party.locator('[data-celebration-progress]')).toBeVisible();
    await expect(party.locator('[data-celebration-stamp]')).toHaveCSS('opacity', '1');
    expect(await measure()).toEqual(opening);
  });

  // 24 Dec 2026, the user's pick from the celebration lab ("the animation from number 1, adding
  // the confetti from number 2. and making the models bigger where possible"), for a landmark too
  // ("use the same sort of thing for the landmark seen animation"). Its animations are stopped
  // at moments after the screen opens, to see each in turn
  const stopAt = stopCelebrationAt;
  const opacity = opacityOf;

  test('a country lands: the plane flies in, its colour spreads over its plain outline, the confetti falls, its landmarks pop up; the stamp comes down a second after the pass slides in', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const ticket = await openCountry(page, 'Egypt');
    await ticket.getByRole('combobox', { name: 'Been there?' }).selectOption('Visited');
    const party = celebrationOf(page, 'You visited Egypt!');
    await expect(party.locator('[data-celebration-outline="EG"]')).toBeVisible();
    const plane = party.locator('[data-celebration-plane]');
    const colour = party.locator('[data-celebration-outline="EG"]').locator('xpath=..');
    const models = party.locator('[data-celebration-models] > *');
    const stamp = party.locator('[data-celebration-stamp]');
    const confetti = page.locator('[data-celebration-confetti] > *');
    await expect(models).toHaveCount(3);
    // How many papers are on the screen (each waits above its top till it falls)
    const onScreen = () => confetti.evaluateAll((pieces) => pieces.filter((piece) => piece.getBoundingClientRect().bottom > 0).length);

    // In flight: the plane, the country plain, no landmarks, no confetti, no stamp
    await stopAt(page, 800);
    expect(await opacity(plane)).toBe(1);
    await expect(colour).toHaveCSS('clip-path', 'circle(0% at 50% 50%)');
    expect(await opacity(models.first())).toBe(0);
    expect(await onScreen()).toBe(0);
    expect(await opacity(stamp)).toBe(0);

    // Landed: the plane gone, the country in its colour, the confetti falling, the first
    // landmark up and the last on its way, the stamp already down (25 Dec 2026, the user's wish:
    // "1 second into the panel opening")
    await stopAt(page, 2480);
    expect(await opacity(plane)).toBe(0);
    await expect(colour).toHaveCSS('clip-path', 'circle(75% at 50% 50%)');
    expect(await opacity(models.first())).toBe(1);
    expect(await models.last().evaluate((el) => getComputedStyle(el).transform)).not.toBe('none');
    expect(await onScreen()).toBeGreaterThan(10);
    expect(await opacity(stamp)).toBe(1);

    // The stamp down, every landmark up
    await stopAt(page, 3200);
    expect(await opacity(stamp)).toBe(1);
    for (const model of await models.all()) expect(await opacity(model)).toBe(1);
  });

  // 25 Dec 2026, the user's pick from the celebration lab, in place of the plane ("on phones. For
  // landmarks. The landmark is hidden"): a pin drops, and the model springs up, whole in its picture
  test('a landmark has a pin drop on its spot, then its model springs up, whole in its picture and clear of the pass; the stamp a second after the pass slides in', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const ticket = await openCountry(page, 'Peru');
    await ticket.getByRole('button', { name: /^Show all \d+ landmarks$/ }).click();
    await tickLandmark(page, ticket, 'Machu Picchu');
    const party = celebrationOf(page, 'Machu Picchu');
    const model = party.locator('[data-celebration-model="machu-picchu"]');
    await expect(model).toBeVisible();
    const pin = party.locator('[data-celebration-pin]');
    const stamp = party.locator('[data-celebration-stamp]');
    const shown = party.locator('[data-celebration-rise]');
    await expect(party.locator('[data-celebration-plane]')).toHaveCount(0);
    await expect(page.locator('[data-celebration-confetti] > *')).toHaveCount(155);

    // The pin falling onto its spot, the landmark not up yet, no stamp
    await stopAt(page, 400);
    expect(await opacity(pin)).toBe(1);
    expect(await opacity(shown)).toBe(0);
    expect(await opacity(stamp)).toBe(0);

    // The pin gone, the landmark springing up, the stamp still to come
    await stopAt(page, 1000);
    expect(await opacity(pin)).toBe(0);
    expect(await opacity(shown)).toBe(1);
    expect(await shown.evaluate((el) => getComputedStyle(el).transform)).not.toBe('none');
    expect(await opacity(stamp)).toBe(0);

    // Up, the stamp down, and the model whole in its picture, which a phone stacks over the pass
    await stopAt(page, 2000);
    // At rest (the browser may give it as the matrix that moves nothing)
    expect(await shown.evaluate((el) => getComputedStyle(el).transform)).toMatch(/^(none|matrix\(1, 0, 0, 1, 0, 0\))$/);
    expect(await opacity(stamp)).toBe(1);
    const [img, picture, pass] = await Promise.all([
      model.boundingBox(),
      party.locator('[data-celebration-picture]').boundingBox(),
      party.locator('[data-celebration-ticket]').boundingBox(),
    ]);
    expect(img.y).toBeGreaterThanOrEqual(picture.y - 1);
    expect(img.y + img.height).toBeLessThanOrEqual(picture.y + picture.height + 1);
    const stacked = pass.x < picture.x + picture.width - 1 && pass.x + pass.width > picture.x + 1;
    if (stacked) expect(img.y + img.height).toBeLessThanOrEqual(pass.y + 1);
  });

  // 24 Dec 2026, the user's wish: "they dont all need the plane landing, but we want the same
  // basic style"
  test('a place completed fills with gold to the top as its models pop up, back to its colour before its medal comes down', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const ticket = await openCountry(page, 'Estonia');
    const tallinnCard = await tickLandmark(page, ticket, 'Tallinn Old Town');
    await celebrationOf(page, 'Tallinn Old Town').getByRole('button', { name: 'Carry on' }).click();
    await celebrationOf(page, 'You visited Estonia!').getByRole('button', { name: 'Carry on' }).click();
    await expect(page.locator('[data-celebration]')).toHaveCount(0);
    await closeLandmark(tallinnCard);
    await tickLandmark(page, ticket, 'Struve Geodetic Arc (Tartu Observatory)');
    await celebrationOf(page, 'Struve Geodetic Arc (Tartu Observatory)').getByRole('button', { name: 'Carry on' }).click();

    const complete = celebrationOf(page, 'You completed Estonia!');
    await expect(complete.locator('[data-celebration-outline="EE"]')).toBeVisible();
    const gold = complete.locator('[data-celebration-outline-gold="EE"]').locator('xpath=..');
    const models = complete.locator('[data-celebration-models] > *');
    const medal = complete.locator('[data-celebration-medal]');
    expect(await models.count()).toBeGreaterThan(0);
    await expect(complete.locator('[data-celebration-plane]')).toHaveCount(0);
    await expect(page.locator('[data-celebration-confetti] > *')).toHaveCount(155);
    // How far down the gold's top edge is, as a share of the country
    const goldTop = () => gold.evaluate((el) => parseFloat(getComputedStyle(el).clipPath.replace(/^inset\(/, '')));

    // Rising: the gold part of the way up, the first model popping up, no medal
    await stopAt(page, 800);
    expect(await goldTop()).toBeGreaterThan(5);
    expect(await goldTop()).toBeLessThan(95);
    expect(await opacity(gold)).toBeGreaterThan(0.8);
    expect(await opacity(medal)).toBe(0);

    // Full: to the top, fading back to its colour, every model up, the medal coming down (a
    // second after the pass slides in)
    await stopAt(page, 1600);
    expect(await goldTop()).toBe(0);
    expect(await opacity(gold)).toBeLessThan(0.9);
    for (const model of await models.all()) expect(await opacity(model)).toBe(1);
    expect(await opacity(medal)).toBeGreaterThan(0);

    // Its colour again, and the medal down
    await stopAt(page, 3000);
    expect(await opacity(gold)).toBe(0);
    expect(await opacity(medal)).toBe(1);
  });
});

// 27 Nov 2026, the user's report: "I clicked visited Iowa and said I had been there, when I had
// not set USA to visited. The country visited animation did not play." A state marked on a
// country's own map brings its country, and the country is celebrated as one marked by hand
test('a state marked on a country’s own map celebrates the country it brought, undated', async ({ page }) => {
  await openMap(page);
  const ticket = await openCountry(page, 'Canada');
  await ticket.getByRole('button', { name: 'Open Canada on its own map' }).click();
  const map = page.locator('[data-country-map]');
  await expect(map.locator('[data-state]').first()).toBeVisible({ timeout: 15000 });
  const box = await page.locator('[data-state="CA-SK"] path').first().boundingBox();
  await page.mouse.click(box.x + box.width / 2, box.y + box.height / 2);
  await page.getByRole('dialog', { name: 'Saskatchewan' }).getByRole('button', { name: 'Visited' }).click();

  const party = celebrationOf(page, 'You visited Canada!');
  await expect(party).toBeVisible();
  await expect(party.locator('[data-celebration-stamp]')).not.toContainText(/\d{4}/);
  await party.getByRole('button', { name: 'Close', exact: true }).click();
  await expect(page.locator('[data-celebration]')).toHaveCount(0);
  await expect(page.locator('[data-state="CA-SK"]')).toHaveAttribute('data-status', 'VISITED');

  // Another province: Canada is visited now, so nothing more to celebrate
  const second = await page.locator('[data-state="CA-MB"] path').first().boundingBox();
  await page.mouse.click(second.x + second.width / 2, second.y + second.height / 2);
  await page.getByRole('dialog', { name: 'Manitoba' }).getByRole('button', { name: 'Visited' }).click();
  await expect(page.locator('[data-state="CA-MB"]')).toHaveAttribute('data-status', 'VISITED');
  await expect(page.locator('[data-celebration]')).toHaveCount(0);
});
