import { test, expect, HOME_MAP, REGION_COUNT, expectStats, openMap, openStats, openTool, openTrip, openTrips, planNext } from './fixtures.js';

const stopsCard = (page) => page.getByRole('region', { name: 'Stops' });
const stopItems = (page) => stopsCard(page).getByRole('listitem');

// Opens the form when it's closed (a trip with no stops starts with it open)
async function addStop(page, country, place) {
  const form = stopsCard(page).getByRole('region', { name: 'Add a stop' });
  const open = stopsCard(page).getByRole('button', { name: 'Add a stop', exact: true });
  if (await open.isVisible()) await open.click();
  await form.getByRole('combobox', { name: 'Country', exact: true }).selectOption({ label: country });
  await form.getByRole('textbox', { name: 'Town or place' }).fill(place);
  await form.getByRole('button', { name: 'Add stop' }).click();
  await expect(stopItems(page).filter({ hasText: place })).toBeVisible();
  // Saved, the form closes and the focus goes back to its button (21 Dec 2026, the user's wish:
  // it stayed open)
  await expect(form).toHaveCount(0);
  await expect(open).toBeFocused();
}

test.describe('Trips', () => {
  test('a trip is planned, its stops added and reordered, and completing it marks its countries visited', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const trips = await openTrips(page);
    await expect(trips.getByRole('link', { name: /Italian summer/ })).toBeVisible();
    await trips.getByRole('button', { name: 'Plan a new trip' }).click();
    // A panel of its own (15 Dec 2026, the user's wish)
    const plan = page.getByRole('dialog', { name: 'Plan a trip', exact: true });
    await planNext(plan);
    await expect(plan.getByRole('combobox', { name: 'Status' })).toHaveValue('PLANNED');
    await plan.getByLabel(/^From/).fill('2027-06-01');
    await plan.getByLabel(/^To\b/).fill('2027-06-12');
    await planNext(plan);
    await plan.getByRole('textbox', { name: 'Title' }).fill('Nordic loop');
    // A couple's map: both are the map's own, obviously going, so not offered (15 Dec 2026, the
    // user's wish)
    await expect(plan.getByRole('group', { name: 'Who’s going' })).toHaveCount(0);
    const fieldCorner = await plan.getByRole('textbox', { name: 'Title' }).evaluate((el) => getComputedStyle(el).borderTopLeftRadius);
    await plan.getByRole('button', { name: 'Create trip', exact: true }).click();

    // The trip's own page
    await expect(page).toHaveURL(/\/trips\/[^/]+$/);
    await expect(page.getByRole('heading', { level: 1, name: 'Nordic loop' })).toBeVisible();
    // Both went, and the page can still change who
    const going = page.getByRole('group', { name: 'Who’s going' });
    await expect(going.getByRole('button', { name: 'Charlie', exact: true })).toHaveAttribute('aria-pressed', 'true');
    await expect(going.getByRole('button', { name: 'Alex', exact: true })).toHaveAttribute('aria-pressed', 'true');
    // Tags as the form's fields, never gold-filled (9 Dec 2026, the user's reports: a square
    // paper tag with a shadow was the old look's, a gold pill an ugly gold button)
    const charlie = going.getByRole('button', { name: 'Charlie', exact: true });
    await expect(charlie).toHaveCSS('background-color', 'rgb(12, 55, 98)'); // --atlas-field
    await expect(charlie).toHaveCSS('color', 'rgb(255, 237, 201)'); // --atlas-cream
    await expect(charlie).toHaveCSS('box-shadow', 'none');
    await expect(charlie).toHaveCSS('border-top-left-radius', fieldCorner);
    await expect(page.getByRole('link', { name: `Back to ${HOME_MAP}` })).toBeVisible();
    await expect(stopsCard(page).getByText('No stops yet.')).toBeVisible();

    await addStop(page, 'Norway', 'Oslo');
    await addStop(page, 'Sweden', 'Stockholm');
    await addStop(page, 'Finland', 'Helsinki');
    await expect(stopItems(page)).toHaveText([/Stop 1: Norway — Oslo/, /Stop 2: Sweden — Stockholm/, /Stop 3: Finland — Helsinki/]);
    await expect(page.getByRole('application', { name: 'Route map: Norway, then Sweden, then Finland' })).toBeVisible();

    // Reordered with the move stamps (the first can't go up, the last can't go down)
    await expect(stopsCard(page).getByRole('button', { name: 'Move stop 1, Norway up' })).toBeDisabled();
    await expect(stopsCard(page).getByRole('button', { name: 'Move stop 3, Finland down' })).toBeDisabled();
    await stopsCard(page).getByRole('button', { name: 'Move stop 3, Finland up' }).click();
    await expect(stopItems(page)).toHaveText([/Norway/, /Finland/, /Sweden/]);
    await stopsCard(page).getByRole('button', { name: 'Move stop 1, Norway down' }).click();
    await expect(stopItems(page)).toHaveText([/Stop 1: Finland/, /Stop 2: Norway/, /Stop 3: Sweden/]);
    await expect(page.getByRole('application', { name: 'Route map: Finland, then Norway, then Sweden' })).toBeVisible();

    // Removed: Sweden
    await stopsCard(page).getByRole('button', { name: 'Remove stop 3, Sweden' }).click();
    await expect(stopItems(page)).toHaveText([/Finland — Helsinki/, /Norway — Oslo/]);

    // Edited: a stop's place
    await stopsCard(page).getByRole('button', { name: 'Edit stop 2, Norway' }).click();
    const editStop = stopsCard(page).getByRole('region', { name: 'Edit stop 2' });
    await editStop.getByRole('textbox', { name: 'Town or place' }).fill('Bergen');
    await editStop.getByRole('button', { name: 'Save stop' }).click();
    await expect(stopItems(page).nth(1)).toHaveText(/Norway — Bergen/);

    // Completed
    await page.getByRole('button', { name: 'Edit trip' }).click();
    const edit = page.getByRole('region', { name: 'Edit trip' });
    await edit.getByRole('combobox', { name: 'Status' }).selectOption('Done');
    await edit.getByRole('button', { name: 'Save trip' }).click();
    await expect(edit).toBeHidden();
    // The status's tag over the title, the trip's days under it (15 Dec 2026, the header's new layout)
    await expect(page.locator('[data-trip-status]')).toHaveText('Done');
    await expect(page.locator('[data-trip-dates]')).toHaveText('1 Jun 2027 – 12 Jun 2027');

    // Back on the map: Finland and Norway are visited, Sweden isn't
    await page.getByRole('link', { name: `Back to ${HOME_MAP}` }).click();
    await expectStats(page, '22 countries, 5 continents, 16 photos');
    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('combobox', { name: 'Show' }).selectOption('Visited');
    await expect(list.getByRole('button', { name: 'Status for Finland: Visited' })).toBeVisible();
    await expect(list.getByRole('button', { name: 'Status for Norway: Visited' })).toBeVisible();
    await expect(list.getByRole('button', { name: 'Status for Sweden: Visited' })).toHaveCount(0);

    const tripsAfter = await openTrips(page);
    await expect(tripsAfter.getByRole('link', { name: /Nordic loop/ })).toContainText('Done · 1 Jun 2027 – 12 Jun 2027 · 2 stops · 0 photos');
  });

  // 9 Dec 2026, the user's wish: no days, the day it leaves, the day it's back, or both
  test('a planned trip may have either day, both or neither, and loses one when it’s cleared', async ({ page }) => {
    await openMap(page);
    const trips = await openTrips(page);
    await trips.getByRole('button', { name: 'Plan a new trip' }).click();
    const plan = page.getByRole('dialog', { name: 'Plan a trip', exact: true });
    await planNext(plan);
    // No words under the days, and the two boxes level and the same height (15 Dec 2026, the
    // user's wish: "these containers for dates are not even and dont need the text below them")
    await expect(plan.getByText(/if you know it/)).toHaveCount(0);
    const [from, to] = [await plan.getByLabel(/^From/).boundingBox(), await plan.getByLabel(/^To\b/).boundingBox()];
    if (test.info().project.name !== 'phone') expect(Math.abs(from.y - to.y)).toBeLessThan(1);
    expect(Math.abs(from.height - to.height)).toBeLessThan(1);
    // The planner's buttons (19 Dec 2026, the user's design): Cancel and "Create trip" side by
    // side, one size (the navy's lettering a little smaller, as every quiet button's)
    const cancel = plan.getByRole('button', { name: 'Back', exact: true });
    const create = plan.getByRole('button', { name: 'Next', exact: true });
    const [c, k] = [await cancel.boundingBox(), await create.boundingBox()];
    expect(Math.abs(c.y - k.y)).toBeLessThan(1);
    expect(Math.abs(c.height - k.height)).toBeLessThan(1);
    expect(Math.abs(c.width - k.width)).toBeLessThan(1);
    await create.click();
    await plan.getByRole('textbox', { name: 'Title' }).fill('Someday in Peru');
    await plan.getByRole('button', { name: 'Create trip', exact: true }).click();
    await expect(page).toHaveURL(/\/trips\/[^/]+$/);
    await expect(page.getByRole('heading', { level: 1, name: 'Someday in Peru' })).toBeVisible();
    await expect(page.locator('[data-trip-status]')).toHaveText('Planning');
    await expect(page.locator('[data-trip-dates]')).toHaveCount(0);

    const editDays = async (days) => {
      await page.getByRole('button', { name: 'Edit trip' }).click();
      const edit = page.getByRole('region', { name: 'Edit trip' });
      for (const [label, value] of Object.entries(days)) await edit.getByLabel(label === 'from' ? /^From/ : /^To\b/).fill(value);
      await edit.getByRole('button', { name: 'Save trip' }).click();
      await expect(edit).toBeHidden();
    };
    // Only the day it's back, then both, then only the day it leaves, then neither (October:
    // Chromium writes September "Sept" in British English, Node "Sep")
    await editDays({ to: '2027-10-20' });
    const days = page.locator('[data-trip-dates]');
    await expect(days).toHaveText('Until 20 Oct 2027');
    await editDays({ from: '2027-10-01' });
    await expect(days).toHaveText('1 Oct 2027 – 20 Oct 2027');
    await editDays({ to: '' });
    await expect(days).toHaveText('From 1 Oct 2027');
    await editDays({ from: '' });
    await expect(days).toHaveCount(0);
    await expect(page.locator('[data-trip-status]')).toHaveText('Planning');

    // The map's trip list says the same
    await editDays({ to: '2027-10-20' });
    await page.getByRole('link', { name: `Back to ${HOME_MAP}` }).click();
    const list = await openTrips(page);
    await expect(list.getByRole('link', { name: /Someday in Peru/ })).toContainText('Planning · Until 20 Oct 2027 · 0 stops · 0 photos');
  });

  test('a trip’s page shows its stops, travellers and photos', async ({ page }) => {
    await openTrip(page, 'trip-italy');
    await expect(page.getByRole('heading', { level: 1, name: 'Italian summer' })).toBeVisible();
    await expect(page.getByText('Rome to Florence by train, with a few days by the sea.')).toBeVisible();
    await expect(stopItems(page)).toHaveText([/Italy — Colosseum, Rome/, /Italy — Florence/, /Italy — Cinque Terre/]);

    // Who went: a toggle per traveller, saved
    const alex = page.getByRole('group', { name: 'Who went' }).getByRole('button', { name: 'Alex', exact: true });
    await expect(alex).toHaveAttribute('aria-pressed', 'true');
    await alex.click();
    await expect(alex).toHaveAttribute('aria-pressed', 'false');
    await page.reload();
    await expect(page.getByRole('group', { name: 'Who went' }).getByRole('button', { name: 'Alex', exact: true })).toHaveAttribute(
      'aria-pressed',
      'false',
    );

    // Its photo opens in the viewer; Escape closes it and focus goes back
    const photos = page.getByRole('region', { name: 'Photos' });
    const thumb = photos.getByRole('button', { name: 'Open First morning in Rome' });
    await thumb.click();
    const viewer = page.getByRole('dialog', { name: 'First morning in Rome' });
    // Its details in the dialog its edit button opens (17 Dec 2026), which Escape closes first
    await viewer.getByRole('button', { name: 'Edit this photo' }).click();
    const edit = page.getByRole('dialog', { name: 'Edit this photo' });
    await expect(edit.getByRole('combobox', { name: 'Country' })).toHaveValue('IT');
    await expect(edit.getByText('Colosseum', { exact: true })).toBeVisible();
    await page.keyboard.press('Escape');
    await expect(edit).toBeHidden();
    await expect(viewer).toBeVisible();
    await page.keyboard.press('Escape');
    await expect(viewer).toBeHidden();
    await expect(thumb).toBeFocused();
  });

  // 22 Dec 2026, the user's wish: "these buttons can all be on the same row when they will fit"
  test('the Photos card’s three buttons share a row where they fit, one under another on a phone', { tag: '@phone' }, async ({ page }) => {
    await openTrip(page, 'trip-italy');
    const photos = page.getByRole('region', { name: 'Photos' });
    const buttons = ['Add photos', 'Print or download', 'Make a slideshow'].map((name) => photos.getByRole('button', { name, exact: true }));
    // The last two come once the photos have (the row is laid out again then)
    for (const button of buttons) await expect(button).toBeVisible();
    const tops = [];
    for (const button of buttons) tops.push((await button.boundingBox()).y);
    if (test.info().project.name === 'phone') {
      expect(tops[1]).toBeGreaterThan(tops[0] + 10);
      expect(tops[2]).toBeGreaterThan(tops[1] + 10);
    } else {
      expect(Math.max(...tops) - Math.min(...tops)).toBeLessThan(2);
    }
  });

  // 15 Dec 2026, the user's wishes: the trip's map was a still picture of the whole world, its
  // stops tiny, and its frame square among rounded cards
  test('the trip’s map opens on its countries, pans and zooms, in a rounded frame', { tag: '@phone' }, async ({ page }) => {
    await openTrip(page, 'trip-italy');
    const map = page.getByRole('application', { name: 'Route map: Italy, then Italy, then Italy' });
    await expect(map).toBeVisible();
    const widthOf = async () => Number((await map.getAttribute('viewBox')).split(' ')[2]);
    // Opens close on Italy, not on the whole world (2,000 map units across)
    await expect.poll(widthOf).toBeLessThan(400);
    const opening = await widthOf();

    // Rounded, as the page's other cards
    const frame = page.locator('[data-trip-map]');
    const radius = (locator) => locator.evaluate((el) => parseFloat(getComputedStyle(el).borderTopLeftRadius));
    expect(await radius(frame)).toBeGreaterThan(8);
    expect(await radius(frame.locator('[data-map-style]'))).toBeGreaterThan(4);

    // The zoom buttons, then back to the whole trip
    const zoom = page.locator('[data-trip-map-zoom]');
    await zoom.getByRole('button', { name: 'Zoom out' }).click();
    await expect.poll(widthOf).toBeGreaterThan(opening * 1.5);
    await zoom.getByRole('button', { name: 'Zoom in' }).click();
    await zoom.getByRole('button', { name: 'Zoom in' }).click();
    await expect.poll(widthOf).toBeLessThan(opening);
    await zoom.getByRole('button', { name: 'Show the whole trip' }).click();
    await expect.poll(widthOf).toBeCloseTo(opening, 0);

    // A drag pans it
    const before = (await map.getAttribute('viewBox')).split(' ').map(Number);
    const box = await map.boundingBox();
    if (page.viewportSize().width >= 640) {
      await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
      await page.mouse.down();
      await page.mouse.move(box.x + box.width / 2 - 120, box.y + box.height / 2, { steps: 6 });
      await page.mouse.up();
      await expect.poll(async () => Number((await map.getAttribute('viewBox')).split(' ')[0])).toBeGreaterThan(before[0]);
    }
    // Over the map's bottom right corner on every screen (19 Dec 2026, the user's wish: it was under
    // the map on a phone), and the map taller than the world's shape: 3:2 on a phone, 16:9 wider
    const zoomBox = await zoom.boundingBox();
    expect(zoomBox.y).toBeGreaterThan(box.y);
    expect(zoomBox.y + zoomBox.height).toBeLessThanOrEqual(box.y + box.height + 1);
    expect(zoomBox.x + zoomBox.width).toBeLessThanOrEqual(box.x + box.width + 1);
    expect(box.width / box.height).toBeCloseTo(page.viewportSize().width < 640 ? 1.5 : 16 / 9, 1);
  });

  // 15 Dec 2026, the user's report: "the red dots look terrible", and "why have we only got steps 2
  // and 4": every stop stood on its country's pin, a second stop in a country hiding the first
  test('every stop has its own pin at its own place, labelled with its place and days', { tag: '@phone' }, async ({ page }) => {
    await openTrip(page, 'trip-italy');
    const map = page.getByRole('application', { name: 'Route map: Italy, then Italy, then Italy' });
    await expect(map).toBeVisible();
    // Opened on Italy (not the whole world, 2,000 map units across), so the pins stand apart
    await expect.poll(async () => Number((await map.getAttribute('viewBox')).split(' ')[2])).toBeLessThan(400);
    // Rome, Florence and Cinque Terre: three pins, numbered, none on another
    const pins = map.locator('[data-trip-stop-mark]');
    await expect(pins).toHaveCount(3);
    expect(await pins.evaluateAll((all) => all.map((el) => el.getAttribute('data-trip-stop-mark')))).toEqual(['1', '2', '3']);
    const boxes = await Promise.all([0, 1, 2].map((i) => pins.nth(i).locator('path').first().boundingBox()));
    // Each pin's outline as the page draws it (getBoundingClientRect: Playwright's boundingBox pads
    // an SVG path's, so two pins a few pixels apart read as touching; 19 Dec 2026, the phone's map
    // taller and so a little closer in)
    const drawn = await pins.evaluateAll((all) =>
      all.map((el) => {
        const { x, y, width, height } = el.querySelector('path').getBoundingClientRect();
        return { x, y, width, height };
      }),
    );
    for (let i = 0; i < 3; i++) {
      for (let j = i + 1; j < 3; j++) {
        const [a, b] = [drawn[i], drawn[j]];
        expect(a.x + a.width <= b.x || b.x + b.width <= a.x || a.y + a.height <= b.y || b.y + b.height <= a.y).toBe(true);
      }
    }
    // Joined by two legs; each label on the map, where there's room for it
    await expect(map.locator('[data-trip-leg]')).toHaveCount(2);
    if (page.viewportSize().width >= 640) {
      await expect(map.locator('[data-trip-stop-label]')).toHaveText(['Rome2–7 Jul', 'Florence7–12 Jul', 'Cinque Terre12–16 Jul']);
    }
    const frame = await page.locator('[data-trip-map] [data-map-style]').boundingBox();
    const outside = () =>
      map.locator('[data-trip-stop-label]').evaluateAll(
        (labels, { left, right }) => labels.filter((el) => { const box = el.getBoundingClientRect(); return box.left < left || box.right > right; }).length,
        { left: frame.x, right: frame.x + frame.width },
      );
    await expect.poll(outside).toBe(0);
    // The same size on screen as the map zooms
    await page.locator('[data-trip-map-zoom]').getByRole('button', { name: 'Zoom in' }).click();
    await expect.poll(async () => Math.abs((await pins.first().locator('path').first().boundingBox()).height - boxes[0].height)).toBeLessThan(1.5);
  });

  // 15 Dec 2026, the user's wish: "Who's going" on a trip from the past; since 20 Dec 2026 (the
  // people ticket) its words are a heading over the names
  test('a past trip says who went, its words over the names', { tag: '@phone' }, async ({ page }) => {
    await openTrip(page, 'trip-italy');
    const people = page.getByRole('group', { name: 'Who went' });
    await expect(people).toBeVisible();
    const heading = page.locator('[data-trip-people-part="who"] [data-ticket-part-heading]');
    await expect(heading).toHaveText('Who went');
    const headingBox = await heading.boundingBox();
    const chip = await people.locator('[data-traveller-chip]').first().boundingBox();
    expect(chip.y).toBeGreaterThan(headingBox.y + headingBox.height - 1);
    await expect(page.getByText('Who’s going')).toHaveCount(0);
  });

  // 21 Dec 2026, the user's wish: "i want a plus icon to add more people to a trip"
  test('a round plus beside “Who went” adds people who came along, and their crosses take them off', { tag: '@phone' }, async ({ page }) => {
    await openTrip(page, 'trip-italy');
    const people = page.getByRole('group', { name: 'Who went' });
    const plus = page.getByRole('button', { name: 'Add someone who came along' });
    // Level with the heading, at the half's right. Both measured in the same frame: on a slow first
    // run the page above can still be settling, and two separate measurements caught the ticket
    // before and after it moved down (CI, 22 Dec 2026: 99 px off on desktop, 336 px on a phone)
    await expect(plus).toBeVisible();
    const { headingBox, plusBox } = await page.evaluate(() => {
      const box = (selector) => {
        const { x, y, height } = document.querySelector(`[data-trip-people-part="who"] ${selector}`).getBoundingClientRect();
        return { x, y, height };
      };
      return { headingBox: box('[data-ticket-part-heading]'), plusBox: box('[data-trip-add-companion]') };
    });
    expect(Math.abs(plusBox.y + plusBox.height / 2 - (headingBox.y + headingBox.height / 2))).toBeLessThan(4);
    expect(plusBox.x).toBeGreaterThan(headingBox.x);

    await plus.click();
    const box = page.getByRole('textbox', { name: 'Someone who came along' });
    await expect(box).toBeFocused();
    await box.fill('Lena');
    await box.press('Enter');
    await expect(people.locator('[data-trip-companion="Lena"]')).toBeVisible();
    // The box stays open, empty, for the next
    await expect(box).toHaveValue('');
    await expect(box).toBeFocused();
    await box.fill('Tom');
    await page.getByRole('button', { name: 'Add this person' }).click();
    await expect(people.locator('[data-trip-companion]')).toHaveText(['Lena', 'Tom']);
    // The plus is a red cross while the box is open; it closes it
    await page.getByRole('button', { name: 'Stop adding people' }).click();
    await expect(box).toHaveCount(0);

    // Kept: they're there after a reload, after the map's travellers
    await page.reload();
    await expect(page.getByRole('group', { name: 'Who went' }).locator('[data-trip-companion]')).toHaveText(['Lena', 'Tom']);
    await page.getByRole('button', { name: 'Take Lena off the trip' }).click();
    await expect(page.getByRole('group', { name: 'Who went' }).locator('[data-trip-companion]')).toHaveText(['Tom']);
  });

  // 21 Dec 2026, the user's wish: "add the country/s and contenent/s to the hero below the title"
  test('the trip’s countries and continents are under its title', { tag: '@phone' }, async ({ page }) => {
    await openTrip(page, 'trip-world');
    const header = page.locator('[data-trip-header]');
    const places = header.locator('[data-trip-places]');
    await expect(places.locator('[data-trip-countries]')).toHaveText('Morocco, Jordan, Tanzania, South Africa, India, Malaysia, New Zealand, Mexico and Cuba');
    await expect(places.locator('[data-trip-continents]')).toHaveText('Africa, Asia, Oceania and North America');
    const title = await header.getByRole('heading', { level: 1 }).boundingBox();
    const placesBox = await places.boundingBox();
    const dates = await header.locator('[data-trip-dates]').boundingBox();
    expect(placesBox.y).toBeGreaterThan(title.y + title.height - 1);
    expect(dates.y).toBeGreaterThan(placesBox.y + placesBox.height - 1);
    // Never wider than the page on a phone
    const width = await page.evaluate(() => document.documentElement.clientWidth);
    expect(placesBox.x + placesBox.width).toBeLessThanOrEqual(width);
  });

  // 19 Dec 2026, the user's wish: "The header needs restyling as well to match the theme. Check out
  // the other pages": its top on the page's own paper, who's on it on a card under it
  test('the trip’s top is on the page’s paper, as the other pages’ tops, who went on a card under it', { tag: '@phone' }, async ({ page }) => {
    await openTrip(page, 'trip-italy');
    const header = page.locator('[data-trip-header]');
    await expect(header.getByRole('heading', { level: 1, name: 'Italian summer' })).toBeVisible();
    expect(await header.evaluate((el) => Boolean(el.closest('[data-atlas-card]')))).toBe(false);
    await expect(header.locator('[data-gold-swash]')).toBeVisible();
    const people = page.locator('[data-trip-people]');
    await expect(people.getByRole('group', { name: 'Who went' })).toBeVisible();
    // Both read at once: the top's photo can load between two separate reads and push the card down
    const { peopleTop, headerBottom } = await page.evaluate(() => ({
      peopleTop: document.querySelector('[data-trip-people]').getBoundingClientRect().top,
      headerBottom: document.querySelector('[data-trip-header]').getBoundingClientRect().bottom,
    }));
    expect(peopleTop).toBeGreaterThan(headerBottom - 1);
  });

  // 21 Dec 2026, the user's wish: "this page should have a image on the right in the hero taken from
  // the trips photo list, a random one each time"
  test('the trip’s top has one of its own photos on a print, beside the title on a wide screen', { tag: '@phone' }, async ({ page }) => {
    await openTrip(page, 'trip-italy');
    const header = page.locator('[data-trip-header]');
    const title = header.getByRole('heading', { level: 1, name: 'Italian summer' });
    await expect(title).toBeVisible();
    const print = header.locator('[data-trip-hero-photo]');
    await expect(print.locator('img')).toBeVisible();
    // One of the trip's photos, its picture loaded, under its postmark
    await expect(print).toHaveAttribute('data-trip-hero-photo', /.+/);
    await expect.poll(() => print.locator('img').evaluate((img) => img.complete && img.naturalWidth > 0)).toBe(true);
    await expect(print.locator('[data-trip-hero-postmark]')).toBeVisible();
    // one of three, by the photo's country (23 Dec 2026)
    await expect(print.locator('[data-trip-hero-postmark]')).toHaveAttribute('data-trip-hero-postmark', /^(voyage|mail|adventure)$/);
    // and the photo's country's stamp, where its country has one (22 Dec 2026, the user's wish),
    // never past the screen's side
    const stamp = print.locator('[data-trip-hero-stamp]');
    if (await stamp.count()) {
      await expect(stamp).toBeVisible();
      const stampBox = await stamp.boundingBox();
      expect(stampBox.x).toBeGreaterThanOrEqual(0);
    }
    // Beside the title on a wide screen, under it on a phone
    const titleBox = await title.boundingBox();
    const printBox = await print.boundingBox();
    if (page.viewportSize().width >= 1024) expect(printBox.x).toBeGreaterThan(titleBox.x + titleBox.width / 2);
    else expect(printBox.y).toBeGreaterThan(titleBox.y);
    // Its postmark never makes the page wider than the screen (21 Dec 2026: on a phone it hung
    // 4px past the edge, and the photo viewer opened 4px wider than its photo)
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
  });

  // 15 Dec 2026, the user's report: "on this page i have no way to see my other trips or planned
  // trips"; since 21 Dec 2026 (the user's wish: "a new page for all trips. That we go to if we
  // click the button on the individual trip page") a page of its own, no longer a dialog
  test('“All trips” opens the map’s trips page: coming up and past, each a ticket opening its trip', { tag: '@phone' }, async ({ page }) => {
    await openTrip(page, 'trip-italy');
    await expect(page.getByRole('heading', { level: 1, name: 'Italian summer' })).toBeVisible();
    await page.getByRole('navigation', { name: 'Trips' }).getByRole('link', { name: 'All trips' }).click();
    await expect(page).toHaveURL(/\/maps\/map-home\/trips$/);
    await expect(page.getByRole('heading', { level: 1, name: 'All trips' })).toBeVisible({ timeout: 30_000 });
    await expect(page.locator('[data-map-trips-header]')).toContainText(HOME_MAP);
    await expect(page.locator('[data-map-trips-summary]')).toHaveText(/^15 trips: \d+ coming up, \d+ past\.$/);
    await expect(page.getByRole('heading', { level: 2, name: /^Coming up/ })).toBeVisible();
    await expect(page.getByRole('heading', { level: 2, name: /^Past trips/ })).toBeVisible();
    await expect(page.locator('[data-trip-group="coming"]')).toContainText('Japan in spring');
    await expect(page.locator('[data-trip-group="past"]')).toContainText('Italian summer');
    await expect(page.locator('[data-map-trip]')).toHaveCount(15);
    // A ticket with its status stamped and its fields
    const japan = page.locator('[data-map-trip="trip-japan"]');
    await expect(japan.locator('[data-trip-ticket-status]')).toHaveText('Planning');
    await expect(japan.locator('[data-trip-field="where"] dd')).toHaveText('Japan');
    // Anywhere on the ticket opens it
    await japan.scrollIntoViewIfNeeded();
    const box = await japan.boundingBox();
    await page.mouse.click(box.x + box.width - 20, box.y + box.height - 20);
    await expect(page).toHaveURL(/\/trips\/trip-japan$/);
    await expect(page.getByRole('heading', { level: 1, name: 'Japan in spring' })).toBeVisible();
  });

  // 21 Dec 2026, the user's wish: "add a see page button on the modal as well to go from the map
  // to the full page"
  test('the map’s trips panel goes to the trips page', async ({ page }) => {
    await openMap(page);
    const panel = await openTrips(page);
    await panel.getByRole('link', { name: 'See the trips page' }).click();
    await expect(page).toHaveURL(/\/maps\/map-home\/trips$/);
    await expect(page.getByRole('heading', { level: 1, name: 'All trips' })).toBeVisible({ timeout: 30_000 });
    await expect(page.locator('[data-map-trip]')).toHaveCount(15);
    // And back to the map
    await page.locator('[data-map-trips-back]').click();
    await expect(page).toHaveURL(/\/maps\/map-home$/);
  });

  // 21 Dec 2026, the user's wish: a link in the footer's "Your map"
  test('the footer’s “Trips” opens your own map’s trips page', async ({ page }) => {
    await openTrip(page, 'trip-italy');
    await page.getByRole('contentinfo').getByRole('link', { name: 'Trips', exact: true }).click();
    await expect(page).toHaveURL(/\/trips$/);
    await expect(page.getByRole('heading', { level: 1, name: 'All trips' })).toBeVisible({ timeout: 30_000 });
    await expect(page.locator('[data-map-trips-header]')).toContainText(HOME_MAP);
    await expect(page.locator('[data-map-trip]')).toHaveCount(15);
    await expect(page.locator('[data-map-trips-back]')).toHaveAttribute('href', '/map');
    // The banner back to the map at its foot (21 Dec 2026, the user's wish)
    const banner = page.locator('section[data-call-to-action]');
    await banner.scrollIntoViewIfNeeded();
    await expect(banner.getByRole('heading', { level: 2, name: 'Back to the map' })).toBeVisible();
    await expect(banner.locator('a').first()).toHaveAttribute('href', '/map');
  });

  // 15 Dec 2026, the user's wish: a stop's arrows stood one above the other and "Edit" and
  // "Remove" took a row of their own, so each stop was tall. Now one slim row, the buttons small
  // round icons side by side (under the words on a phone)
  // …then (19 Dec 2026, the user's wish: "Stops need restyling in the ticket theme") each a slim
  // ticket, its number stamped on a stub behind a punched perforation
  test('a stop is one slim row, its buttons small round icons side by side', { tag: '@phone' }, async ({ page }) => {
    await openTrip(page, 'trip-japan');
    await expect(stopItems(page)).toHaveText([/Japan — Tokyo/, /Japan — .*Fuji/, /Japan — Kyoto/]);
    const stop = stopItems(page).first();
    await expect(stop).toHaveClass(/stub-ticket-slim/);
    const stub = stop.locator('[data-stop-stub]');
    await expect(stub).toBeVisible();
    await expect(stub).toHaveText('1Stop');
    expect((await stub.boundingBox()).x).toBeLessThan((await stop.locator('[data-stop-country]').boundingBox()).x);
    const buttons = stop.locator('[data-stop-actions] button');
    await expect(buttons).toHaveCount(4);
    const boxes = await Promise.all([0, 1, 2, 3].map((i) => buttons.nth(i).boundingBox()));
    for (const box of boxes) {
      expect(Math.abs(box.y - boxes[0].y)).toBeLessThan(1);
      expect(Math.abs(box.width - box.height)).toBeLessThan(1);
      expect(box.height).toBeLessThan(36);
    }
    for (let i = 1; i < 4; i += 1) expect(boxes[i].x).toBeGreaterThan(boxes[i - 1].x + boxes[i - 1].width);
    await expect(stop.getByRole('button', { name: 'Edit stop 1, Japan' })).toHaveText('');
    await expect(stop.getByRole('button', { name: 'Remove stop 1, Japan' })).toHaveText('');
    const height = (await stop.boundingBox()).height;
    expect(height).toBeLessThan(page.viewportSize().width < 640 ? 140 : 100);
  });

  test('from the keyboard, focus follows a moved stop and lands on a neighbour after a removal', async ({ page }) => {
    await openTrip(page, 'trip-japan');
    await expect(stopItems(page)).toHaveText([/Japan — Tokyo/, /Japan — .*Fuji/, /Japan — Kyoto/]);

    await stopsCard(page).getByRole('button', { name: 'Move stop 1, Japan down' }).focus();
    await page.keyboard.press('Enter');
    await expect(stopItems(page)).toHaveText([/Fuji/, /Tokyo/, /Kyoto/]);
    await expect(stopsCard(page).getByRole('button', { name: 'Move stop 2, Japan down' })).toBeFocused();

    // At the bottom its down stamp is disabled, so focus takes its up stamp
    await page.keyboard.press('Enter');
    await expect(stopItems(page)).toHaveText([/Fuji/, /Kyoto/, /Tokyo/]);
    await expect(stopsCard(page).getByRole('button', { name: 'Move stop 3, Japan up' })).toBeFocused();

    // Removing the middle stop puts focus on the next one's Edit button
    await stopsCard(page).getByRole('button', { name: 'Remove stop 2, Japan' }).focus();
    await page.keyboard.press('Enter');
    await expect(stopItems(page)).toHaveText([/Fuji/, /Tokyo/]);
    await expect(stopsCard(page).getByRole('button', { name: 'Edit stop 2, Japan' })).toBeFocused();
  });

  test('someone added to a trip alone edits it but can’t delete it or open its map', async ({ page }) => {
    // The test user is an editor of Jo's Lisbon trip, with no role on Jo's map
    await openTrip(page, 'trip-jo-lisbon');
    await expect(page.getByRole('heading', { level: 1, name: 'Lisbon weekend' })).toBeVisible();
    await expect(page.getByText(/You can edit$/)).toBeVisible();
    await expect(page.getByRole('link', { name: /^Back to/ })).toHaveCount(0);
    await expect(page.getByRole('button', { name: 'Edit trip' })).toBeVisible();
    await expect(page.getByRole('button', { name: 'Delete trip' })).toHaveCount(0);

    await addStop(page, 'Portugal', 'Sintra');
    await expect(stopItems(page)).toHaveText([/Portugal — Tower of Belém, Lisbon/, /Portugal — Sintra/]);
  });

  test('deleting a trip asks first, then goes back to its map', async ({ page }) => {
    await openTrip(page, 'trip-japan');
    await expect(page.getByRole('heading', { level: 1, name: 'Japan in spring' })).toBeVisible();

    // A dialog in the middle of the screen asks (15 Dec 2026, the user's wish: it was a box under the header)
    await page.getByRole('button', { name: 'Delete trip' }).click();
    const confirm = page.getByRole('dialog', { name: 'Delete this trip?' });
    await expect(confirm).toBeVisible();
    const [box, screen] = [await confirm.boundingBox(), page.viewportSize()];
    expect(Math.abs(box.x + box.width / 2 - screen.width / 2)).toBeLessThan(4);
    await confirm.getByRole('button', { name: 'Cancel' }).click();
    await expect(confirm).toBeHidden();

    await page.getByRole('button', { name: 'Delete trip' }).click();
    await confirm.getByRole('button', { name: 'Yes, delete the trip' }).click();
    await expect(page).toHaveURL(/\/maps\/map-home$/);

    const trips = await openTrips(page);
    await expect(trips.getByRole('link', { name: /Italian summer/ })).toBeVisible();
    await expect(trips.getByRole('link', { name: /Japan in spring/ })).toHaveCount(0);
    await openStats(page);
    // The world's share, countries, continents, regions, special places, photos, landmarks, trips
    await expect(page.getByRole('dialog', { name: 'Travel statistics' }).getByRole('definition')).toHaveText([
      '8.8%',
      '20 of 226 countries',
      '20',
      '5 of 7',
      `0 of ${REGION_COUNT}`,
      '0 of 5',
      '16',
      '25 of 1,366',
      '22 of 1,273',
      // Japan in spring gone: the other 13 and the stag do
      '14',
      // The longest trip (23 Nov 2026)
      '282', '(completed trips)', '190 days', 'A year off: around the world', 'New Zealand', 'About 11,700 miles from the United Kingdom',
      // Distance travelled last, in the map's unit alone (15 Dec 2026, the user's wishes)
      '62,900 miles',
    ]);

    // The old address now says so
    await page.goto('/trips/trip-japan');
    await expect(page.getByRole('heading', { level: 1, name: 'Trip not found' })).toBeVisible();
  });
});
