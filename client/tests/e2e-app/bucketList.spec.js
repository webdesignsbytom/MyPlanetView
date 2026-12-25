import { test, expect, HOME_SHARE_CODE, MOCK_STORE_KEY, goInApp, makeJpeg, mapReady, opacityOf, openMap, openTool, signOut, sharedMapReady, stopCelebrationAt } from './fixtures.js';

// The bucket list (docs/API.md "Bucket list"; 10 Dec 2026, the user's wish): written and changed
// on a page of its own, ticked off on the map (a moment of its own kind, with its photos and an
// exact spot), shared as a picture once done, and its own badges. The seed (src/dev/mock/seed.js)
// gives the test user's map eight things, two done: a kiss at the top of the Eiffel Tower (Paris
// in spring, 14 Apr 2019) and a gondola in Venice (15 Feb 2026, pinned but not shared): a badge
// for each of those years. The site bar and the footer lead to the list's page.

const rows = (page) => page.locator('[data-bucket-row]');
const row = (page, title) => rows(page).filter({ hasText: title });
const progressOf = (scope) => scope.locator('[data-bucket-progress]');
// The page's numbers card, under its hero (16 Dec 2026, the user's design)
const statOf = (page, id) => page.locator(`[data-bucket-stat="${id}"]`);
const celebrationOf = (page, name) => page.getByRole('dialog', { name, exact: true }).and(page.locator('[data-celebration]'));

test.describe('The bucket list', () => {
  test('is written and changed on its own page, then the map opens with it to tick things off', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/bucket-list');
    await expect(page.getByRole('heading', { level: 1, name: 'Bucket list' })).toBeVisible();
    await expect(rows(page)).toHaveCount(8);
    await expect(statOf(page, 'items')).toHaveText('8 Experiences on your list');
    await expect(statOf(page, 'done')).toHaveText('2 Completed adventures');
    await expect(statOf(page, 'left')).toHaveText('6 Still to explore');
    await expect(row(page, 'Kiss at the top of the Eiffel Tower')).toHaveAttribute('data-bucket-done', 'true');
    await expect(row(page, 'Kiss at the top of the Eiffel Tower').locator('[data-bucket-place]')).toHaveText('Eiffel Tower, France');
    await expect(row(page, 'Kiss at the top of the Eiffel Tower').locator('[data-bucket-day]')).toHaveText('Done on 14 Apr 2019');

    // "All", "To do" and "Completed" (16 Dec 2026, the user's design)
    const filter = (id) => page.locator(`[data-bucket-filter="${id}"]`);
    await expect(filter('done')).toHaveText('Completed (2)');
    await filter('done').click();
    await expect(rows(page)).toHaveCount(2);
    await expect(page.getByRole('button', { name: /^Move / })).toHaveCount(0);
    await filter('todo').click();
    await expect(rows(page)).toHaveCount(6);
    await filter('all').click();
    await expect(rows(page)).toHaveCount(8);
    await expect(row(page, 'Swim with dolphins')).toContainText('Anywhere warm will do.');

    // A new thing, somewhere
    const add = page.getByRole('form', { name: 'Add to the bucket list' });
    await add.getByRole('textbox', { name: 'What is it?' }).fill('See the pyramids');
    await add.getByRole('combobox', { name: 'Where' }).selectOption({ label: 'Egypt' });
    await add.getByRole('button', { name: 'Add it' }).click();
    await expect(rows(page)).toHaveCount(9);
    await expect(rows(page).last()).toContainText('See the pyramids');
    await expect(rows(page).last()).toContainText('Egypt');
    await expect(statOf(page, 'items')).toHaveText('9 Experiences on your list');
    await expect(statOf(page, 'left')).toHaveText('7 Still to explore');
    await expect(add.getByRole('textbox', { name: 'What is it?' })).toHaveValue('');

    // Changed, then moved up one
    await page.getByRole('button', { name: 'Edit See the pyramids' }).click();
    const change = page.getByRole('form', { name: 'Change See the pyramids' });
    await change.getByRole('textbox', { name: 'What is it?' }).fill('See the pyramids at Giza');
    await change.getByRole('button', { name: 'Save' }).click();
    await expect(rows(page).last()).toContainText('See the pyramids at Giza');
    await page.getByRole('button', { name: 'Move See the pyramids at Giza up' }).click();
    await expect(rows(page).nth(7)).toContainText('See the pyramids at Giza');
    await expect(rows(page).last()).toContainText('Fly in a hot-air balloon');

    // Deleted, after asking
    await page.getByRole('button', { name: 'Delete Fly in a hot-air balloon' }).click();
    await page.getByRole('dialog', { name: 'Delete this from the list?' }).getByRole('button', { name: 'Delete', exact: true }).click();
    await expect(rows(page)).toHaveCount(8);
    await expect(row(page, 'Fly in a hot-air balloon')).toHaveCount(0);

    // Kept, in that order
    await page.reload();
    await expect(rows(page)).toHaveCount(8);
    await expect(rows(page).last()).toContainText('See the pyramids at Giza');

    // "View on map": it opens with the bucket list's panel, once the map has loaded and the
    // panel's code has come, which took over 10 s on a busy laptop (14 Dec 2026), so the map's own wait
    await page.locator('[data-bucket-map-link]').click();
    await mapReady(page);
    const panel = page.getByRole('dialog', { name: 'Bucket list', exact: true });
    await expect(panel).toBeVisible({ timeout: 20_000 });
    await expect(panel.locator('[data-bucket-item]')).toHaveCount(8);
    await expect(panel.getByRole('button', { name: 'Tick off See the pyramids at Giza' })).toBeVisible();
  });

  // 16 Dec 2026, the user's design: the page's top, "One day, someday" with two photos on
  // deckle-edged prints (no credit line: they need none; three since 20 Dec 2026) and the numbers
  // card with its buttons
  test('opens with its hero and numbers card, whose buttons go down the page and to the photo album', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/bucket-list');
    const hero = page.locator('[data-bucket-hero]');
    await expect(hero.getByRole('heading', { level: 1, name: 'Bucket list' })).toBeVisible();
    await expect(hero).toContainText('One day, someday');
    await expect(hero.locator('[data-bucket-print] img')).toHaveCount(3);
    // Machu Picchu at the back, in the dolphins' place (20 Dec 2026, the user's wish)
    await expect(hero.locator('[data-bucket-print]').first()).toHaveAttribute('data-bucket-print', 'machu-picchu');
    // The third in front of the other two (20 Dec 2026, the user's wish), drawn last
    await expect(hero.locator('[data-bucket-print]').last()).toHaveAttribute('data-bucket-print', 'tandem-skydive');
    await expect(hero.locator('[data-bucket-postmark]')).toBeVisible();
    // A green one on the prints' left, beside the skydive's print and clear of the words, with
    // nothing past the page's sides (20 Dec 2026, the user's wish): Peru's country stamp, for
    // Machu Picchu, since 22 Dec 2026
    const green = hero.locator('[data-bucket-stamp="PE"]');
    await expect(green).toBeVisible();
    const greenBox = await green.boundingBox();
    const skydive = await hero.locator('[data-bucket-print]').last().boundingBox();
    expect(greenBox.x).toBeLessThan(skydive.x);
    expect(greenBox.y + greenBox.height).toBeGreaterThan(skydive.y);
    expect(greenBox.x).toBeGreaterThanOrEqual(0);
    const words = await hero.locator('h1 ~ p').boundingBox();
    const clear = greenBox.x >= words.x + words.width || greenBox.y >= words.y + words.height;
    expect(clear, 'the green stamp clear of the words').toBe(true);
    // A blue "Once in a lifetime" under the tiger's foot (23 Dec 2026), inside the page
    const lifetime = hero.locator('[data-bucket-postmark-lifetime]');
    await expect(lifetime).toBeVisible();
    const lifetimeBox = await lifetime.boundingBox();
    expect(lifetimeBox.x + lifetimeBox.width).toBeLessThanOrEqual(page.viewportSize().width);
    expect(await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth)).toBe(0);
    await expect(hero).not.toContainText('Photo');
    await expect(statOf(page, 'done')).toHaveText('2 Completed adventures');

    // "Add an experience" a gold pill like the navy ones under it, with a navy edge (20 Dec 2026,
    // the user's wish: "round this yellow button like the others and give it a blue border")
    const add = page.getByRole('button', { name: 'Add an experience' });
    const pill = await add.evaluate((el) => {
      const style = getComputedStyle(el);
      return { radius: parseFloat(style.borderTopLeftRadius), height: el.getBoundingClientRect().height, edge: style.borderTopWidth };
    });
    expect(pill.radius).toBeGreaterThanOrEqual(pill.height / 2 - 0.5);
    expect(pill.edge).toBe('2px');

    // Down to the form's first field, then to the list
    await add.click();
    await expect(page.getByRole('form', { name: 'Add to the bucket list' }).getByRole('textbox', { name: 'What is it?' })).toBeFocused();
    await page.getByRole('button', { name: 'Manage list' }).click();
    await expect(page.getByRole('heading', { level: 2, name: 'Your bucket list' })).toBeFocused();

    // "My photos": the map opens with its photo album
    await page.getByRole('link', { name: 'My photos' }).click();
    await mapReady(page);
    await expect(page.getByRole('dialog', { name: 'Photo album', exact: true })).toBeVisible({ timeout: 20_000 });
  });

  // 19 Dec 2026, the user's reports: "The bucket list page items loose their style on phones",
  // then "Theres not space for the photo. And it looks squashed". On a phone each row's picture is
  // a big print across the top of the ticket, torn off along a dashed perforation across the row,
  // punched where it meets the row's sides, and its words have the row's width under it; from sm
  // one line, the tick's stub having its own perforation, top to bottom
  test('on a phone each row is a ticket with its picture across the top, torn off along a punched perforation', { tag: '@phone' }, async ({ page, isMobile }) => {
    await page.goto('/bucket-list');
    const kiss = row(page, 'Kiss at the top of the Eiffel Tower');
    await expect(kiss).toBeVisible();
    const tearLine = kiss.locator('[data-bucket-tear-line]');
    const stubLine = kiss.locator('[data-bucket-perforation]');
    const picture = kiss.locator('[data-bucket-picture]');
    if (!isMobile) {
      await expect(tearLine).toBeHidden();
      await expect(stubLine).toBeVisible();
      expect((await picture.boundingBox()).width).toBeLessThan(110);
      return;
    }
    await expect(tearLine).toBeVisible();
    await expect(stubLine).toBeHidden();
    const box = await kiss.boundingBox();
    const print = await picture.boundingBox();
    const line = await tearLine.boundingBox();
    const title = await kiss.getByText('Kiss at the top of the Eiffel Tower').boundingBox();
    const actions = await kiss.locator('[data-bucket-actions]').boundingBox();
    const stamp = await kiss.locator('[data-bucket-stamp]').boundingBox();
    // The print most of the ticket's width, above the perforation; the words and buttons under it
    expect(print.width).toBeGreaterThan(box.width * 0.75);
    expect(print.y + print.height).toBeLessThan(line.y);
    expect(line.y + line.height).toBeLessThan(title.y);
    expect(title.y + title.height).toBeLessThan(Math.min(actions.y, stamp.y));
    // The title has the row's width but the tick's
    expect(title.x - box.x).toBeLessThan(80);
    // The perforation across the whole row
    expect(Math.abs(line.x - box.x)).toBeLessThanOrEqual(2);
    expect(Math.abs(line.x + line.width - (box.x + box.width))).toBeLessThanOrEqual(2);
    // The stamp and buttons fit inside the row
    expect(stamp.x).toBeGreaterThanOrEqual(box.x);
    expect(actions.x + actions.width).toBeLessThanOrEqual(box.x + box.width);
    // Punched where it meets the row's sides: each notch's middle on an edge, level with the line
    const notches = kiss.locator('[data-bucket-tear] .atlas-leather');
    await expect(notches).toHaveCount(2);
    const lineMiddle = line.y + line.height / 2;
    const middles = [];
    for (const notch of await notches.all()) {
      const round = await notch.boundingBox();
      middles.push(round.x + round.width / 2);
      expect(Math.abs(round.y + round.height / 2 - lineMiddle)).toBeLessThanOrEqual(1.5);
    }
    expect(Math.abs(middles[0] - box.x)).toBeLessThanOrEqual(2);
    expect(Math.abs(middles[1] - (box.x + box.width))).toBeLessThanOrEqual(2);
    // The photo's display copy, sharp at that size
    await expect.poll(() => picture.locator('img').evaluate((img) => img.currentSrc)).toContain('display');
    // Every row has one, things still to do too
    await expect(page.locator('[data-bucket-row] [data-bucket-tear-line]:visible')).toHaveCount(await rows(page).count());
  });

  // 20 Dec 2026, the user's wish: "Center this bucket list page title and buttons on phones"
  test('the list’s heading and filters are in the middle on a phone, the heading left and filters right on a wide screen', { tag: '@phone' }, async ({ page, isMobile }) => {
    await page.goto('/bucket-list');
    const section = page.locator('[data-bucket-section]');
    const heading = section.getByRole('heading', { name: 'Your bucket list' });
    await expect(heading).toBeVisible();
    const filters = section.locator('[data-bucket-filters]');
    await expect(filters.locator('[data-bucket-filter]')).toHaveCount(3);
    const box = await section.boundingBox();
    const middle = box.x + box.width / 2;
    const wordsOf = (locator) =>
      locator.evaluate((el) => {
        const range = document.createRange();
        range.selectNodeContents(el);
        return range.getBoundingClientRect().toJSON();
      });
    const words = await wordsOf(heading);
    const first = await filters.locator('[data-bucket-filter]').first().boundingBox();
    const last = await filters.locator('[data-bucket-filter]').last().boundingBox();
    if (isMobile) {
      expect(Math.abs(words.x + words.width / 2 - middle)).toBeLessThanOrEqual(3);
      expect(Math.abs((first.x + last.x + last.width) / 2 - middle)).toBeLessThanOrEqual(3);
      // The filters under the heading
      expect(first.y).toBeGreaterThan(words.y + words.height);
      return;
    }
    // Wide: the heading at the left, the filters at the right, on one row
    expect(words.x - box.x).toBeLessThan(60);
    expect(Math.abs(last.x + last.width - (box.x + box.width))).toBeLessThanOrEqual(2);
    expect(first.y).toBeLessThan(words.y + words.height);
  });

  // 19 Dec 2026, the user's wish: "a bit boring when you have nothing in your bucket list. how
  // about a empty ticket"
  test('an empty list is a blank ticket, the rows’ own look, whose button goes to the form', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/bucket-list');
    await expect(statOf(page, 'done')).toHaveText('2 Completed adventures');
    await page.evaluate((key) => {
      const db = JSON.parse(localStorage.getItem(key));
      db.bucketItems = [];
      localStorage.setItem(key, JSON.stringify(db));
    }, MOCK_STORE_KEY);
    await page.reload();
    const ticket = page.locator('[data-bucket-empty="all"]');
    await expect(ticket).toBeVisible();
    await expect(ticket).toContainText('Your first adventure goes here');
    await expect(ticket.locator('[data-bucket-empty-stamp]')).toHaveText('Someday');
    await expect(page.locator('[data-bucket-filter]')).toHaveCount(0);
    // Drawn as a row is: a navy card on the cream page in light mode
    const look = await ticket.evaluate((el) => {
      const style = getComputedStyle(el);
      return { image: style.backgroundImage, outline: style.outlineStyle };
    });
    expect(look.image).toContain('linear-gradient');
    expect(look.outline).toBe('dashed');
    // Its lines and stamp fit inside it, on a phone too, and the stamp never over its words (20 Dec
    // 2026, the user's report: "doesnt fit properly")
    const box = await ticket.boundingBox();
    for (const part of ['[data-bucket-empty-lines]', '[data-bucket-empty-stamp]', 'button']) {
      const inner = await ticket.locator(part).boundingBox();
      expect(inner.x).toBeGreaterThanOrEqual(box.x);
      expect(inner.x + inner.width).toBeLessThanOrEqual(box.x + box.width + 0.5);
    }
    const words = await ticket.locator('[data-bucket-empty-words]').boundingBox();
    const stamp = await ticket.locator('[data-bucket-empty-stamp]').boundingBox();
    const overlaps = stamp.x < words.x + words.width && words.x < stamp.x + stamp.width && stamp.y < words.y + words.height && words.y < stamp.y + stamp.height;
    expect(overlaps).toBe(false);
    await ticket.getByRole('button', { name: 'Create your first adventure' }).click();
    await expect(page.getByRole('form', { name: 'Add to the bucket list' }).getByRole('textbox', { name: 'What is it?' })).toBeFocused();
  });

  // 15 Dec 2026, the user's wish: "the bucket list needs a tick and bin icons on them to complete or
  // delete. deleting should have a are you sure modal pop up over the top"
  test('on the map each thing has a round tick and a bin, and the bin asks first in a pop-up over the panel', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const panel = await openTool(page, 'Bucket list', 'Bucket list');
    await expect(panel.locator('[data-bucket-item]')).toHaveCount(8);
    // 22 Dec 2026, the user's wish: the edit button sits in the middle on every screen
    const [editBox, editRowBox] = await Promise.all([
      panel.locator('[data-bucket-edit-link]').boundingBox(),
      panel.locator('[data-bucket-edit-row]').boundingBox(),
    ]);
    expect(Math.abs(editBox.x + editBox.width / 2 - (editRowBox.x + editRowBox.width / 2))).toBeLessThanOrEqual(1);
    const balloon = panel.locator('[data-bucket-item]').filter({ hasText: 'Fly in a hot-air balloon' });
    const tick = balloon.getByRole('button', { name: 'Tick off Fly in a hot-air balloon' });
    const bin = balloon.getByRole('button', { name: 'Delete Fly in a hot-air balloon' });
    // Round, the same size, side by side at the row's right: the tick, then the bin
    const [tickBox, binBox, rowBox] = await Promise.all([tick.boundingBox(), bin.boundingBox(), balloon.boundingBox()]);
    expect(Math.round(tickBox.width)).toBe(Math.round(tickBox.height));
    expect(Math.round(binBox.width)).toBe(Math.round(tickBox.width));
    expect(Math.abs(binBox.y - tickBox.y)).toBeLessThanOrEqual(1);
    expect(binBox.x).toBeGreaterThan(tickBox.x + tickBox.width);
    expect(binBox.x + binBox.width).toBeLessThanOrEqual(rowBox.x + rowBox.width);
    // A thing done has its bin too, and no tick
    const kiss = panel.locator('[data-bucket-item]').filter({ hasText: 'Kiss at the top of the Eiffel Tower' });
    await expect(kiss.getByRole('button', { name: 'Delete Kiss at the top of the Eiffel Tower' })).toBeVisible();
    await expect(kiss.getByRole('button', { name: /^Tick off/ })).toHaveCount(0);
    // 17 Dec 2026, the user's report: under the pointer only the part left of the bin lit up,
    // leaving a dark gap under it. The whole row lights up, the bin's column too, and a press
    // anywhere on it but the bin opens its card
    const kissOpen = kiss.getByRole('button', { name: /^Done: / });
    await kiss.scrollIntoViewIfNeeded();
    const [openBox, kissBox] = await Promise.all([kissOpen.boundingBox(), kiss.boundingBox()]);
    expect(openBox.x + openBox.width).toBeGreaterThanOrEqual(kissBox.x + kissBox.width - 2);
    if (test.info().project.name !== 'phone') {
      // A phone has no pointer to hover with
      const kissBin = await kiss.getByRole('button', { name: 'Delete Kiss at the top of the Eiffel Tower' }).boundingBox();
      // A slim ticket since 21 Dec 2026, lit by its gradient a shade lighter (styles/stubTicket.css)
      const resting = await kiss.evaluate((el) => getComputedStyle(el).backgroundImage);
      // The pointer just under the bin, still in the row
      await page.mouse.move(kissBin.x + kissBin.width / 2, Math.min(kissBin.y + kissBin.height + 3, kissBox.y + kissBox.height - 2));
      await expect.poll(() => kiss.evaluate((el) => getComputedStyle(el).backgroundImage)).not.toBe(resting);
      await page.mouse.move(0, 0);
    }

    // The bin asks first, over the panel; Escape shuts the question alone
    await bin.click();
    const ask = page.getByRole('dialog', { name: 'Delete this from the list?' });
    await expect(ask).toBeVisible();
    await expect(ask).toContainText('Fly in a hot-air balloon will be deleted from your bucket list.');
    await expect(ask.getByRole('button', { name: 'Cancel' })).toBeFocused();
    await page.keyboard.press('Escape');
    await expect(ask).toBeHidden();
    await expect(panel).toBeVisible();
    await expect(balloon).toHaveCount(1);

    // Then deleted
    await bin.click();
    await ask.getByRole('button', { name: 'Delete', exact: true }).click();
    await expect(ask).toBeHidden();
    await expect(panel.locator('[data-bucket-item]')).toHaveCount(7);
    await expect(balloon).toHaveCount(0);
    await expect(progressOf(panel)).toContainText('2 of 7 done');
    await expect(panel.getByRole('heading', { name: 'Still to do' })).toBeFocused();
    // Gone from the list's page too
    await page.goto('/bucket-list');
    await expect(rows(page)).toHaveCount(7);
    await expect(row(page, 'Fly in a hot-air balloon')).toHaveCount(0);
  });

  test.describe('ticked off on the map', () => {
    test.use({ celebrations: true });

    test('a tick is celebrated, marks its country, and moves the list on', async ({ page }) => {
      await openMap(page);
      const panel = await openTool(page, 'Bucket list', 'Bucket list');
      await expect(progressOf(panel)).toContainText('2 of 8 done');
      await panel.getByRole('button', { name: 'Tick off Swim with dolphins' }).click();

      // The title names the thing; it had no place, so one is chosen, and Egypt (not on the
      // map) is offered as visited, ticked to start with
      const tick = page.getByRole('dialog', { name: 'Tick it off: Swim with dolphins' });
      await expect(tick.locator('[data-tick-item]')).toHaveText('Swim with dolphins');
      await expect(tick.locator('[data-tick-map="empty"]')).toBeVisible();
      await tick.getByRole('combobox', { name: 'Country' }).selectOption({ label: 'Egypt' });
      // The small map shows it, named in capitals
      await expect(tick.locator('[data-tick-map="EG"] [data-tick-map-label]')).toHaveText('EGYPT');
      await tick.getByRole('combobox', { name: 'When' }).selectOption({ label: 'A day' });
      await tick.getByLabel('Day', { exact: true }).fill('2024-03-03');
      await expect(tick.getByRole('checkbox', { name: 'Mark Egypt as visited' })).toBeChecked();
      await tick.getByRole('button', { name: 'Tick it off', exact: true }).click();

      const party = celebrationOf(page, 'Swim with dolphins');
      await expect(party).toBeVisible();
      await expect(party).toHaveAttribute('data-celebration', 'bucket');
      await expect(party.getByText('Ticked off!')).toBeVisible();
      await expect(party.locator('[data-celebration-progress]')).toHaveText('3 of 8 done');
      // Only what's its own (21 Dec 2026, the user's wish): Egypt's outline, none of Egypt's models
      await expect(party.locator('[data-bucket-picture]')).toHaveAttribute('data-bucket-picture', 'outline');
      await expect(party.locator('[data-celebration-outline="EG"]')).toBeVisible();
      await expect(party.locator('[data-celebration-model]')).toHaveCount(0);
      await party.getByRole('button', { name: 'Carry on' }).click();

      // Then Egypt's own, as marked from the country list, but dated by the tick's day, not today
      const egypt = celebrationOf(page, 'You visited Egypt!');
      await expect(egypt).toBeVisible();
      await expect(egypt.locator('[data-celebration-stamp]')).toContainText('3 MAR 2024');
      await egypt.getByRole('button', { name: 'Carry on' }).click();
      await expect(page.locator('[data-celebration]')).toHaveCount(0);

      await expect(progressOf(panel)).toContainText('3 of 8 done');
      await expect(panel.locator('[data-bucket-item="bucket-dolphins"]')).toHaveAttribute('data-bucket-done', 'true');
      await expect(panel.locator('[data-bucket-item="bucket-dolphins"]')).toContainText('3 Mar 2024 · Egypt');
      // The first thing done in 2024: that year's badge
      await expect(page.getByRole('status').filter({ hasText: 'Done in 2024' })).toBeVisible();
    });

    // 21 Dec 2026, the user's report: ticking off "Climb Kilimanjaro" showed Tanzania's three tallest
    // models, Ngorongoro and the Serengeti with it. Now the outline of where it was done, its own
    // landmark's model in front, and a photo beside them when one was added
    test('a tick shows its own landmark’s model in front of the country’s outline, and its photo beside them', async ({ page }) => {
      await openMap(page);
      const panel = await openTool(page, 'Bucket list', 'Bucket list');
      await panel.getByRole('button', { name: 'Tick off Climb Kilimanjaro' }).click();
      const tick = page.getByRole('dialog', { name: 'Tick it off: Climb Kilimanjaro' });
      // The item's place and landmark to start with
      await expect(tick.getByRole('combobox', { name: 'Landmark' })).toHaveValue(/.+/);
      await tick.getByRole('button', { name: 'Upload new photos' }).click();
      const uploads = page.getByRole('dialog', { name: 'Upload photos' });
      await uploads.getByLabel(/choose photos/i).setInputFiles(await makeJpeg(page, { name: 'summit.jpg' }));
      await expect(uploads.locator('[data-upload-preview="done"]')).toHaveCount(1);
      await uploads.getByRole('button', { name: 'Done' }).click();
      await tick.getByRole('button', { name: 'Tick it off', exact: true }).click();

      const party = celebrationOf(page, 'Climb Kilimanjaro');
      await expect(party).toBeVisible();
      const picture = party.locator('[data-bucket-picture]');
      await expect(picture).toHaveAttribute('data-bucket-picture', 'outline model photo');
      await expect(party.locator('[data-celebration-outline="TZ"]')).toBeVisible();
      // Its own model alone: never Ngorongoro or the Serengeti
      await expect(party.locator('[data-celebration-model]')).toHaveCount(1);
      await expect(party.locator('[data-celebration-model]')).toHaveAttribute('data-celebration-model', 'kilimanjaro');
      await expect(party.locator('[data-celebration-print] img')).toBeVisible();
      // All three inside the picture's box, the photo to the right of the outline's middle
      const box = await party.locator('[data-celebration-picture]').boundingBox();
      for (const part of ['[data-celebration-outline="TZ"]', '[data-celebration-model]', '[data-celebration-print]']) {
        const shown = await party.locator(part).boundingBox();
        expect(shown.width).toBeGreaterThan(0);
        expect(shown.x).toBeGreaterThanOrEqual(box.x - 24);
        expect(shown.x + shown.width).toBeLessThanOrEqual(box.x + box.width + 24);
      }
      const outline = await party.locator('[data-celebration-outline="TZ"]').boundingBox();
      const print = await party.locator('[data-celebration-print]').boundingBox();
      expect(print.x + print.width / 2).toBeGreaterThan(outline.x + outline.width / 2);
      await party.getByRole('button', { name: 'Carry on' }).click();
      await expect(page.locator('[data-celebration]')).toHaveCount(0);
    });

    // 14 Dec 2026, the user's report: "cant seem to add a photo to the bucket list check off section"
    test('a photo uploaded while ticking joins the tick, before a country is chosen too', async ({ page }) => {
      await openMap(page);
      const panel = await openTool(page, 'Bucket list', 'Bucket list');
      await panel.getByRole('button', { name: 'Tick off Swim with dolphins' }).click();
      const tick = page.getByRole('dialog', { name: 'Tick it off' });
      // The upload opens in a dialog of its own over the form (19 Dec 2026, the user's wish, as
      // Life's One Shots' tick), each photo a small preview
      await tick.getByRole('button', { name: 'Upload new photos' }).click();
      const uploads = page.getByRole('dialog', { name: 'Upload photos' });
      await expect(uploads.locator('[data-upload-count]')).toHaveText('0 of 20 chosen');
      await uploads.getByLabel(/choose photos/i).setInputFiles(await makeJpeg(page, { name: 'dolphins.jpg' }));
      await expect(uploads.locator('[data-upload-preview="done"]')).toHaveCount(1);
      await expect(uploads.getByRole('list', { name: 'Your uploads' }).getByRole('listitem')).toHaveText(['dolphins.jpg: Added']);
      await expect(uploads.locator('[data-upload-count]')).toHaveText('1 of 20 chosen');
      await uploads.getByRole('button', { name: 'Done' }).click();
      await expect(uploads).toBeHidden();
      await expect(tick.locator('[data-tick-photo-count]')).toHaveText('1 / 20');
      await expect(tick.locator('[data-tick-photo]')).toHaveCount(1);
      await tick.getByRole('combobox', { name: 'Country' }).selectOption({ label: 'Egypt' });
      await tick.getByRole('button', { name: 'Tick it off', exact: true }).click();
      const party = celebrationOf(page, 'Swim with dolphins');
      await expect(party).toBeVisible();
      await party.getByRole('button', { name: 'Carry on' }).click();
      await celebrationOf(page, 'You visited Egypt!').getByRole('button', { name: 'Carry on' }).click();
      // Its card shows the photo
      // The thing done's own button (its bin beside it: 15 Dec 2026)
      await panel.locator('[data-bucket-item="bucket-dolphins"]').getByRole('button', { name: /^Done: / }).click();
      const done = page.getByRole('dialog', { name: 'Swim with dolphins' });
      await expect(done.locator('[data-bucket-photos] img')).toHaveCount(1);
    });

    // 14 Dec 2026, the user's wish: a press outside (on the way to the scrollbar) lost the form
    test('the tick form stays open when the dimmed page round it is pressed', async ({ page }) => {
      await openMap(page);
      const panel = await openTool(page, 'Bucket list', 'Bucket list');
      await panel.getByRole('button', { name: 'Tick off Swim with dolphins' }).click();
      const tick = page.getByRole('dialog', { name: 'Tick it off' });
      await tick.getByRole('textbox', { name: 'Town or place' }).fill('Hurghada');
      await page.mouse.click(5, 300);
      await expect(tick).toBeVisible();
      await expect(tick.getByRole('textbox', { name: 'Town or place' })).toHaveValue('Hurghada');
      await tick.getByRole('button', { name: 'Close' }).click();
      await expect(tick).toBeHidden();
    });

    // 18 Dec 2026, the user's design: the tick's own form, two columns on a wide screen, the
    // country on a small map under the pin's three ways, the big map to choose the spot
    test('the tick form: two columns on a wide screen, one on a phone, and a pin chosen on the big map shows on the small one', { tag: '@phone' }, async ({ page }) => {
      await openMap(page);
      const panel = await openTool(page, 'Bucket list', 'Bucket list');
      await panel.getByRole('button', { name: 'Tick off See the Northern Lights' }).click();
      const tick = page.getByRole('dialog', { name: 'Tick it off: See the Northern Lights' });
      await expect(tick.locator('[data-tick-item]')).toHaveText('See the Northern Lights');

      const story = await tick.locator('[data-tick-column="story"]').boundingBox();
      const place = await tick.locator('[data-tick-column="place"]').boundingBox();
      if (page.viewportSize().width >= 1024) {
        // Side by side, level at the top
        expect(place.x).toBeGreaterThan(story.x + story.width);
        expect(Math.abs(place.y - story.y)).toBeLessThan(2);
      } else {
        // The place under the story, as wide as it
        expect(place.y).toBeGreaterThan(story.y + story.height);
        expect(Math.abs(place.width - story.width)).toBeLessThan(2);
      }

      // The item's place, Iceland, on the small map, with no pin yet
      const small = tick.locator('[data-tick-map="IS"]');
      if (page.viewportSize().width >= 1024) {
        // The left grows (people met there), and the map grows with it, its foot level with the
        // left's (19 Dec 2026, the user's wish)
        const before = await small.boundingBox();
        const who = tick.getByRole('textbox', { name: 'People met there' });
        for (const name of ['Ingrid', 'Sigurdur', 'Bjork', 'Gudrun', 'Einar', 'Kristin', 'Olafur']) {
          await who.fill(name);
          await who.press('Enter');
        }
        await expect(tick.locator('[data-person-met]')).toHaveCount(7);
        const grown = await small.boundingBox();
        const left = await tick.locator('[data-tick-column="story"]').boundingBox();
        expect(grown.height).toBeGreaterThan(before.height);
        expect(Math.abs(grown.y + grown.height - (left.y + left.height))).toBeLessThan(2);
      }
      await expect(small.locator('[data-tick-map-label]')).toHaveText('ICELAND');
      await expect(small.locator('[data-tick-map-pin]')).toHaveCount(0);
      const pin = tick.getByRole('group', { name: 'Pin it on the map' });
      await expect(pin.getByRole('button', { name: 'Photo location' })).toBeDisabled();
      await pin.getByRole('button', { name: 'Choose on map' }).click();

      const picker = page.getByRole('dialog', { name: 'Pin it in Iceland' });
      const box = await picker.locator('[data-map-style]').boundingBox();
      await page.mouse.click(box.x + box.width / 2, box.y + box.height / 2);
      await expect(picker.locator('[data-moment-spot="draft"]')).toBeAttached();
      await picker.getByRole('button', { name: 'Use this spot' }).click();
      await expect(picker).toBeHidden();

      await expect(small.locator('[data-tick-map-pin]')).toHaveCount(1);
      await expect(pin).toContainText('Pinned at');
      await pin.getByRole('button', { name: 'Take the pin off' }).click();
      await expect(small.locator('[data-tick-map-pin]')).toHaveCount(0);
      await tick.getByRole('button', { name: 'Cancel' }).click();
      await expect(tick).toBeHidden();
    });

    test('a place only wished for is offered as visited, and the tick shares as a picture', async ({ page }) => {
      await openMap(page);
      const panel = await openTool(page, 'Bucket list', 'Bucket list');
      await panel.getByRole('button', { name: 'Tick off See the Northern Lights' }).click();
      const tick = page.getByRole('dialog', { name: 'Tick it off' });
      // Iceland is on the map as "want to go": doing the thing means going
      await expect(tick.getByRole('checkbox', { name: 'Mark Iceland as visited' })).toBeChecked();
      await tick.getByRole('checkbox', { name: 'Mark Iceland as visited' }).uncheck();
      await tick.getByRole('button', { name: 'Tick it off', exact: true }).click();

      const party = celebrationOf(page, 'See the Northern Lights');
      await expect(party).toBeVisible();
      await party.getByRole('button', { name: 'Share a picture' }).click();
      await expect(party).toBeHidden();
      // Not marked: no country's celebration after it
      await expect(page.locator('[data-celebration]')).toHaveCount(0);

      const share = page.getByRole('dialog', { name: 'Share what you ticked off' });
      await expect(share.locator('img[data-share-card]')).toBeVisible();
      await expect(share.getByRole('textbox', { name: 'Words to go with it' })).toHaveValue(
        'Ticked off my bucket list: See the Northern Lights! That’s 3 of 8 things on my list.',
      );
    });

    // 24 Dec 2026, the user's wish: "they dont all need the plane landing, but we want the same
    // basic style" as the landing: its picture popping up part by part, a gold tick drawn over
    // it, then the confetti and the stars, and its "Done" stamp last
    test.describe('with motion', () => {
      test.use({ contextOptions: { reducedMotion: 'no-preference' } });

      test('a tick opens with its picture popping up part by part and a gold tick drawn over it, its stamp last', { tag: '@phone' }, async ({ page }) => {
        await openMap(page);
        const panel = await openTool(page, 'Bucket list', 'Bucket list');
        await panel.getByRole('button', { name: 'Tick off Climb Kilimanjaro' }).click();
        const tick = page.getByRole('dialog', { name: 'Tick it off: Climb Kilimanjaro' });
        await expect(tick.getByRole('combobox', { name: 'Landmark' })).toHaveValue(/.+/);
        await tick.getByRole('button', { name: 'Tick it off', exact: true }).click();

        const party = celebrationOf(page, 'Climb Kilimanjaro');
        await expect(party.locator('[data-bucket-picture]')).toHaveAttribute('data-bucket-picture', 'outline model');
        const outline = party.locator('[data-celebration-outline="TZ"]').locator('xpath=..');
        const model = party.locator('[data-celebration-model]');
        const drawn = party.locator('[data-celebration-tick] path').last();
        const stamp = party.locator('[data-celebration-bucket-stamp]');
        await expect(party.locator('[data-celebration-plane]')).toHaveCount(0);
        await expect(page.locator('[data-celebration-confetti] > *')).toHaveCount(155);
        const undrawn = () => drawn.evaluate((el) => parseFloat(getComputedStyle(el).strokeDashoffset));

        // Nothing yet
        await stopCelebrationAt(page, 100);
        expect(await opacityOf(outline)).toBe(0);
        expect(await opacityOf(model)).toBe(0);
        expect(await undrawn()).toBe(1);

        // Its picture up, the tick drawn over it, the stamp coming down (a second after the pass
        // slides in: 25 Dec 2026)
        await stopCelebrationAt(page, 1500);
        expect(await opacityOf(outline)).toBe(1);
        expect(await opacityOf(model)).toBe(1);
        expect(await undrawn()).toBe(0);
        expect(await opacityOf(party.locator('[data-celebration-tick]'))).toBe(1);
        expect(await opacityOf(stamp)).toBeGreaterThan(0);

        // The tick gone, the stamp down
        await stopCelebrationAt(page, 2900);
        expect(await opacityOf(party.locator('[data-celebration-tick]'))).toBe(0);
        expect(await opacityOf(stamp)).toBe(1);
      });
    });
  });

  test('a thing done opens its card: shared as a picture, or taken off again', async ({ page }) => {
    await openMap(page);
    // The gondola's pin is gold with a tick
    await expect(page.locator('[data-bucket-spot]')).toHaveCount(1);
    const panel = await openTool(page, 'Bucket list', 'Bucket list');
    await panel.getByRole('button', { name: /^Done: Kiss at the top of the Eiffel Tower/ }).click();

    const card = page.getByRole('dialog', { name: 'Kiss at the top of the Eiffel Tower' });
    await expect(card).toContainText('Done: 14 Apr 2019 · Eiffel Tower, France');
    // Charlie and Alex are the couple's map's own people: never "with" them (15 Dec 2026)
    await expect(card).not.toContainText(/Charlie|Alex|With /);
    await card.getByRole('button', { name: 'Share a picture' }).click();
    const share = page.getByRole('dialog', { name: 'Share what you ticked off' });
    await expect(share.locator('img[data-share-card]')).toBeVisible();
    await expect(share.getByRole('textbox', { name: 'Words to go with it' })).toHaveValue(
      'Ticked off my bucket list: Kiss at the top of the Eiffel Tower! That’s 2 of 8 things on my list.',
    );
    await share.getByRole('button', { name: 'Close', exact: true }).click();
    await expect(share).toBeHidden();
    // Back on the thing's card, as it was
    await expect(card).toBeVisible();
    await card.getByRole('button', { name: 'Close', exact: true }).click();
    await expect(card).toBeHidden();

    // Taken off, after asking: back to the things still to do
    await panel.getByRole('button', { name: /^Done: Ride a gondola in Venice/ }).click();
    const gondola = page.getByRole('dialog', { name: 'Ride a gondola in Venice' });
    await gondola.getByRole('button', { name: 'Take it off' }).click();
    await gondola.getByRole('group', { name: 'Take it off the list of things done?' }).getByRole('button', { name: 'Take it off' }).click();
    await expect(gondola).toBeHidden();
    await expect(progressOf(panel)).toContainText('1 of 8 done');
    await expect(panel.getByRole('button', { name: 'Tick off Ride a gondola in Venice' })).toBeVisible();
    // Its pin went with it
    await expect(page.locator('[data-bucket-spot]')).toHaveCount(0);
  });

  // 14 Dec 2026, the user's wish: loaded in the background once signed in, remembered for the
  // visit, no spinner every time the page opens, but a quiet check for changes
  // 20 Dec 2026, the user's wish: "i should be able to click the circle on the left to mark it as
  // done. and a modal will open like on the map page to add any images or info"
  test('a thing is ticked off from its ring on the list’s own page, in the map’s own dialog', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/bucket-list');
    const lights = row(page, 'See the Northern Lights');
    await expect(lights).toHaveAttribute('data-bucket-done', 'false');
    // A done thing's tick is no button
    await expect(page.locator('[data-bucket-row][data-bucket-done="true"] [data-bucket-tick-button]')).toHaveCount(0);
    await lights.getByRole('button', { name: 'Tick off See the Northern Lights' }).click();

    // The map's own dialog: the story, when, photos from the albums or uploaded, where, and
    // Iceland (only wished for) offered as visited, ticked to start with
    const tick = page.getByRole('dialog', { name: 'Tick it off: See the Northern Lights' });
    await expect(tick.locator('[data-tick-item]')).toHaveText('See the Northern Lights');
    await expect(tick.getByRole('button', { name: 'Choose from your albums' })).toBeVisible();
    await expect(tick.getByRole('button', { name: 'Upload new photos' })).toBeVisible();
    await expect(tick.locator('[data-tick-map="IS"]')).toBeVisible();
    await expect(tick.getByRole('checkbox', { name: 'Mark Iceland as visited' })).toBeChecked();
    await tick.getByRole('combobox', { name: 'When' }).selectOption({ label: 'A day' });
    await tick.getByLabel('Day', { exact: true }).fill('2025-02-10');
    await tick.getByRole('button', { name: 'Tick it off', exact: true }).click();

    await expect(tick).toBeHidden();
    await expect(lights).toHaveAttribute('data-bucket-done', 'true');
    await expect(lights.locator('[data-bucket-day]')).toHaveText('Done on 10 Feb 2025');
    await expect(statOf(page, 'done')).toHaveText('3 Completed adventures');
    await expect(page.getByRole('heading', { name: 'Your bucket list' })).toBeFocused();
    // Iceland marked visited on the map, dated by the tick's day
    await expect
      .poll(() =>
        page.evaluate((key) => {
          const db = JSON.parse(localStorage.getItem(key));
          return db.visits.some((v) => v.countryCode === 'IS' && v.status === 'VISITED' && v.firstVisitedOn === '2025-02-10');
        }, MOCK_STORE_KEY),
      )
      .toBe(true);
  });

  test('your list loads in the background once signed in, and its page opens with it, no spinner', async ({ page }) => {
    await page.goto('/about');
    await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
    // Your own map noted, and its list kept for the visit (the page's own panel cache)
    const kept = () =>
      page.evaluate(async () => {
        const mapId = JSON.parse(localStorage.getItem('mpv:defaultMap') || 'null')?.mapId;
        const list = mapId ? (await import('/src/utils/data/panelCache.js')).recall(`bucket-list:${mapId}`, Infinity) : null;
        return list ? list.items.length : null;
      });
    await expect.poll(kept).toBe(8);
    await page.evaluate(() => {
      window.__sawSpinner = false;
      new MutationObserver(() => {
        if (document.body.textContent.includes('Opening the bucket list…')) window.__sawSpinner = true;
      }).observe(document.body, { childList: true, subtree: true, characterData: true });
    });
    await page.locator('#site-nav').getByRole('link', { name: 'Bucket List' }).click();
    await expect(rows(page)).toHaveCount(8);
    expect(await page.evaluate(() => window.__sawSpinner)).toBe(false);

    // Something added is there the next time it opens, still with no spinner
    const add = page.getByRole('form', { name: 'Add to the bucket list' });
    await add.getByRole('textbox', { name: 'What is it?' }).fill('Ride the Trans-Siberian');
    await add.getByRole('button', { name: 'Add it' }).click();
    await expect(rows(page)).toHaveCount(9);
    await page.locator('#site-nav').getByRole('link', { name: 'About' }).click();
    await expect(page.getByRole('heading', { level: 1, name: 'Bucket list' })).toHaveCount(0);
    await page.evaluate(() => {
      window.__sawSpinner = false;
    });
    await page.locator('#site-nav').getByRole('link', { name: 'Bucket List' }).click();
    await expect(rows(page)).toHaveCount(9);
    expect(await page.evaluate(() => window.__sawSpinner)).toBe(false);
  });

  test('the site bar and the footer lead to the list’s page; the bar still fits a developer’s links', async ({ page }) => {
    // At the narrowest the links sit in a row, signed in as a developer (the most links)
    await page.setViewportSize({ width: 1200, height: 800 });
    await page.goto('/account?mockRole=DEVELOPER');
    await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
    const nav = page.locator('#site-nav');
    await expect(nav.getByRole('link', { name: 'Bucket List' })).toBeVisible();
    const fit = await page.evaluate(() => {
      const bar = document.querySelector('[data-site-bar]').getBoundingClientRect();
      const name = document.querySelector('[data-site-bar] .wordmark').getBoundingClientRect();
      const items = [...document.querySelectorAll('#site-nav > ul > li')].map((li) => li.getBoundingClientRect());
      return { rows: new Set(items.map((r) => Math.round(r.top))).size, right: Math.max(...items.map((r) => r.right)), left: Math.min(...items.map((r) => r.left)), barRight: bar.right, nameRight: name.right };
    });
    expect(fit.rows).toBe(1);
    expect(fit.right).toBeLessThanOrEqual(fit.barRight);
    expect(fit.left).toBeGreaterThan(fit.nameRight);

    await expect(page.getByRole('contentinfo').getByRole('link', { name: 'Bucket list' })).toHaveAttribute('href', '/bucket-list');
    await nav.getByRole('link', { name: 'Bucket List' }).click();
    await expect(page.getByRole('heading', { level: 1, name: 'Bucket list' })).toBeVisible();
    await expect(nav.getByRole('link', { name: 'Bucket List' })).toHaveAttribute('aria-current', 'page');
  });

  // 17 Dec 2026, the user's wish: "the navy version is how we will design pages in dark mode, and
  // the normal page is how we will design light mode pages", by the device's setting; the navy
  // copy (/bucket-list-navy) went. Light: the cream paper, navy rows, tickets and boarding pass;
  // dark: the navy leather, the same in cream with navy words; the site bar navy in both
  test('light mode is the cream paper with navy cards, dark mode the navy leather with cream ones', async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    const looks = () =>
      page.evaluate(() => {
        // Each token's colour read from an element of its own
        const colourOf = (token) => {
          const probe = document.createElement('span');
          probe.style.color = `var(${token})`;
          document.body.append(probe);
          const colour = getComputedStyle(probe).color;
          probe.remove();
          return colour;
        };
        const look = (element) => {
          const style = getComputedStyle(element);
          return { back: style.backgroundColor, image: style.backgroundImage, words: style.color };
        };
        return {
          paper: colourOf('--atlas-paper'),
          lightGround: colourOf('--atlas-ground'),
          navy: colourOf('--atlas-deep'),
          night: colourOf('--atlas-night'),
          cream: colourOf('--atlas-cream'),
          ground: look(document.querySelector('[data-site-page]')),
          bar: look(document.querySelector('[data-site-bar]')),
          title: getComputedStyle(document.querySelector('h1')).color,
          row: look(document.querySelector('[data-bucket-row]')),
          pass: look(document.querySelector('[data-boarding-pass]')),
          ticket: look(document.querySelector('[data-bucket-stat="done"]').closest('.bucket-ticket')),
          swash: Boolean(document.querySelector('h1 + [data-gold-swash]')),
        };
      });

    await page.emulateMedia({ colorScheme: 'light' });
    await page.goto('/bucket-list');
    await expect(rows(page)).toHaveCount(8);
    await expect(page.locator('#site-nav').getByRole('link', { name: 'Navy list' })).toHaveCount(0);
    const light = await looks();
    expect(light.ground.back).toBe(light.lightGround);
    expect(light.ground.image).toBe('none');
    expect(light.title).toBe(light.navy);
    expect(light.swash).toBe(true);
    expect(light.row.words).toBe(light.cream);
    expect(light.row.image).toContain('gradient');
    expect(light.pass.words).toBe(light.cream);
    expect(light.ticket.words).toBe(light.cream);

    await page.emulateMedia({ colorScheme: 'dark' });
    // The browser restyles a moment after the switch
    await expect(page.locator('[data-site-page]')).toHaveCSS('background-color', 'rgb(4, 41, 91)'); // --atlas-night
    const dark = await looks();
    expect(dark.ground.back).toBe(dark.night);
    expect(dark.ground.image).toMatch(/dark-leather/);
    expect(dark.title).not.toBe(dark.navy);
    expect(dark.row.back).toBe(dark.paper);
    expect(dark.row.words).toBe(dark.navy);
    expect(dark.pass.back).toBe(dark.paper);
    expect(dark.pass.words).toBe(dark.navy);
    expect(dark.ticket.back).toBe(dark.paper);
    expect(dark.ticket.image).toContain(dark.paper);
    expect(dark.ticket.words).toBe(dark.navy);
    // The site bar a navy band in both
    expect(dark.bar.back).toBe(light.bar.back);
    expect(dark.bar.words).toBe(light.bar.words);
  });

  test('its photos say so, and its badges count the things done', async ({ page }) => {
    // Two maps opened, two badge cards, a photo in each: past 60 s on a busy machine (19 Dec 2026)
    test.slow();
    await openMap(page);
    const badges = await openTool(page, 'Badges & Goals', 'Badges & Goals');
    await expect(badges.locator('[data-badge-group="bucket"]')).toBeVisible();
    await badges.locator('[data-badge-open="bucket-1"]').click();
    const story = page.getByRole('dialog', { name: 'First thing done' });
    await expect(story).toContainText(/Earned \d+ \w+ \d{4}/);
    await expect(story.locator('[data-badge-earned-with]')).toContainText('Kiss at the top of the Eiffel Tower');
    await story.getByRole('button', { name: 'Carry on' }).click();

    // A badge for each year with something ticked off: the kiss in 2019, the gondola in 2026
    await expect(badges.locator('[data-badge-open^="bucket-year-"]')).toHaveCount(2);
    await badges.locator('[data-badge-open="bucket-year-2026"]').click();
    const year = page.getByRole('dialog', { name: 'Done in 2026' });
    await expect(year).toContainText('Something on the bucket list ticked off in 2026.');
    await expect(year.locator('[data-badge-earned-with]')).toContainText('Ride a gondola in Venice');
    await year.getByRole('button', { name: 'Carry on' }).click();
    await badges.getByRole('button', { name: 'Close Badges & Goals' }).click();

    // The photo it was ticked off with
    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('searchbox', { name: 'Search countries' }).fill('france');
    await list.getByRole('button', { name: 'France', exact: true }).click();
    const france = page.getByRole('dialog', { name: 'France' });
    await france.getByRole('region', { name: 'Album' }).getByRole('button', { name: /^Open .*Evening by the Seine/ }).click();
    // In the dialog the viewer's edit button opens (17 Dec 2026)
    await page.getByRole('button', { name: 'Edit this photo' }).click();
    await expect(page.locator('[data-photo-bucket]')).toHaveText('Bucket list: Kiss at the top of the Eiffel Tower');

    // And to anyone with the map's link (turned on here), signed out
    await page.evaluate((key) => {
      const db = JSON.parse(localStorage.getItem(key));
      db.maps.find((m) => m.id === 'map-home').linkAccess = 'ANYONE_WITH_LINK';
      localStorage.setItem(key, JSON.stringify(db));
    }, MOCK_STORE_KEY);
    await signOut(page);
    await goInApp(page, `/shared/${HOME_SHARE_CODE}`);
    await sharedMapReady(page);
    const sharedList = await openTool(page, 'Country list', 'Countries');
    await sharedList.getByRole('searchbox', { name: 'Search countries' }).fill('france');
    await sharedList.getByRole('button', { name: 'France', exact: true }).click();
    const sharedFrance = page.getByRole('dialog', { name: 'France' });
    await sharedFrance.getByRole('region', { name: 'Album' }).getByRole('button', { name: /^Open .*Evening by the Seine/ }).click();
    // Through the link, in the dialog its info button opens
    await page.getByRole('button', { name: 'About this photo' }).click();
    await expect(page.locator('[data-photo-bucket]')).toHaveText('Bucket list: Kiss at the top of the Eiffel Tower');
  });
});
