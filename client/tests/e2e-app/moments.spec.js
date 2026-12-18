import {
  test,
  expect,
  MOCK_STORE_KEY,
  SAM_MAP,
  SAM_SHARE_CODE,
  expectStats,
  goInApp,
  openMap,
  openSettings,
  openTool,
  pressTool,
  signOut, sharedMapReady} from './fixtures.js';

// Country notes and moments (docs/API.md "Countries visited" and "Moments"). The seeded
// moments (src/dev/mock/seed.js): on the test user's map, a birth (1990), a move to Dublin
// (2012), flamenco in Spain (2018), an engagement in Paris (2019), gelato on the Italian
// trip (2025) and a party hidden from viewers (undated); on Sam's map (the test user
// views it), Angkor Wat at sunrise and a hidden lost passport; on Jo's map, one on the
// Lisbon trip (which the test user edits alone) and Mia's birth, which isn't on it.

/** Open a country's ticket from the country list. */
async function openCountry(page, name) {
  const list = await openTool(page, 'Country list', 'Countries');
  await list.getByRole('searchbox', { name: 'Search countries' }).fill(name.slice(0, 5).toLowerCase());
  await list.getByRole('button', { name, exact: true }).click();
  const panel = page.getByRole('dialog', { name });
  await expect(panel).toBeVisible();
  return panel;
}

const momentsIn = (scope) => scope.getByRole('region', { name: 'Moments' });

/** Add moments straight into the saved demo data (dated from 1 Jan 2000), then reload. */
async function addMoments(page, count) {
  await page.evaluate(
    ({ key, count: n }) => {
      const db = JSON.parse(localStorage.getItem(key));
      for (let i = 0; i < n; i++) {
        db.moments.push({
          id: `moment-extra-${String(i).padStart(2, '0')}`,
          mapId: 'map-home',
          tripId: null,
          createdById: 'mock-user',
          kind: 'SAW_OR_DID',
          title: `Day out ${i + 1}`,
          text: null,
          happenedOn: new Date(Date.UTC(2000, 0, 1 + i)).toISOString().slice(0, 10),
          datePrecision: 'DAY',
          countryCode: 'GB',
          landmarkId: null,
          placeName: null,
          hidden: false,
          travellerIds: [],
          photoIds: [],
          createdAt: new Date().toISOString(),
          updatedAt: new Date().toISOString(),
        });
      }
      localStorage.setItem(key, JSON.stringify(db));
    },
    { key: MOCK_STORE_KEY, count },
  );
  await page.reload();
}

test.describe('Country notes', () => {
  test('an editor writes a country’s note, cleaned as the server keeps it, and a viewer reads one', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const japan = await openCountry(page, 'Japan');
    // The note reads as text until the round pen opens its box (15 Dec 2026, the user's wish)
    await expect(japan.getByRole('region', { name: 'Notes' })).toContainText('Cherry blossom season');
    await expect(japan.getByRole('textbox', { name: 'Notes' })).toHaveCount(0);
    await japan.getByRole('button', { name: 'Notes', exact: true }).click();
    const notes = japan.getByRole('textbox', { name: 'Notes' });
    await expect(notes).toHaveValue('Cherry blossom season');
    await expect(japan.getByRole('button', { name: 'Save note' })).toBeDisabled();

    // Tags and spaces at the ends go, as on the server; saved, the box closes and a green stamp
    // says so (19 Dec 2026, the user's wishes)
    await notes.fill('  Cherry blossom is in <b>early</b> April  ');
    await japan.getByRole('button', { name: 'Save note' }).click();
    await expect(japan.getByRole('status').filter({ hasText: 'Note saved' })).toBeVisible();
    await expect(notes).toHaveCount(0);
    await expect(japan.getByRole('region', { name: 'Notes' })).toHaveText(/Cherry blossom is in early April$/);
    await expect(japan.getByRole('button', { name: 'Notes', exact: true })).toBeFocused();

    // Kept
    await page.reload();
    const again = await openCountry(page, 'Japan');
    await again.getByRole('button', { name: 'Notes', exact: true }).click();
    await expect(again.getByRole('textbox', { name: 'Notes' })).toHaveValue('Cherry blossom is in early April');

    // A note belongs to the country's visit: none to write before it has a status
    const germany = await openCountry(page, 'Germany');
    await expect(germany.getByRole('textbox', { name: 'Notes' })).toHaveCount(0);
    await expect(germany.getByRole('button', { name: 'Notes', exact: true })).toHaveCount(0);
    await germany.getByRole('combobox', { name: 'Been there?' }).selectOption('Want to go');
    await germany.getByRole('button', { name: 'Notes', exact: true }).click();
    await germany.getByRole('textbox', { name: 'Notes' }).fill('Christmas markets in December');
    await germany.getByRole('button', { name: 'Save note' }).click();
    await expect(germany.getByRole('status').filter({ hasText: 'Note saved' })).toBeVisible();
    // Cleared: opened again (the stamp goes), emptied and saved
    await germany.getByRole('button', { name: 'Notes', exact: true }).click();
    await expect(germany.getByRole('status').filter({ hasText: 'Note saved' })).toHaveCount(0);
    await germany.getByRole('textbox', { name: 'Notes' }).fill('');
    await germany.getByRole('button', { name: 'Save note' }).click();
    await expect(germany.getByRole('status').filter({ hasText: 'Note cleared' })).toBeVisible();
    await expect(germany.getByRole('region', { name: 'Notes' })).toHaveCount(0);

    // A viewer (Sam's map) reads the note, with nothing to write in
    await openMap(page, '/maps/map-sam');
    const thailand = await openCountry(page, 'Thailand');
    await expect(thailand.getByRole('region', { name: 'Notes' })).toContainText('Next time: the islands in the south.');
    await expect(thailand.getByRole('textbox', { name: 'Notes' })).toHaveCount(0);
    await expect(thailand.getByRole('button', { name: 'Notes', exact: true })).toHaveCount(0);
  });
});

test.describe('Moments', () => {
  test('a moment is added, edited, hidden and deleted in a country, and marked on the map', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    await expect(page.locator('[data-moment-mark="FR"]')).toBeAttached();
    await expect(page.locator('[data-moment-mark="DE"]')).toHaveCount(0);

    const germany = await openCountry(page, 'Germany');
    const moments = momentsIn(germany);
    // No moments until the country is visited or lived in (18 Nov 2026, the user's wish)
    await expect(moments).toHaveCount(0);
    await germany.getByRole('combobox', { name: 'Been there?' }).selectOption('Visited');
    await expect(moments.getByText('No moments in Germany yet.')).toBeVisible();
    await moments.getByRole('button', { name: 'Add a moment' }).click();
    const form = moments.getByRole('region', { name: 'Add a moment' });
    await form.getByRole('combobox', { name: 'What kind' }).selectOption({ label: 'Celebration' });
    await form.getByRole('textbox', { name: 'Title' }).fill('Christmas market in Berlin');
    await form.getByRole('textbox', { name: 'The story' }).fill('Mulled wine and gingerbread.');
    await form.getByRole('combobox', { name: 'When' }).selectOption({ label: 'A month' });
    await form.getByRole('combobox', { name: 'Month' }).selectOption({ label: 'December' });
    await form.getByRole('textbox', { name: 'Year' }).fill('2023');
    await form.getByRole('combobox', { name: 'Landmark' }).selectOption({ label: 'Brandenburg Gate' });
    // A couple's map: both are the map's own people, so nobody to say it was "with" (15 Dec 2026,
    // the user's wish)
    await expect(form.getByRole('group', { name: 'Who it’s about' })).toHaveCount(0);
    // Germany is visited already: nothing to offer
    await expect(form.getByRole('checkbox', { name: /^Mark Germany/ })).toHaveCount(0);
    await form.getByRole('button', { name: 'Create', exact: true }).click();

    const card = moments.getByRole('article', { name: 'Christmas market in Berlin' });
    await expect(card).toContainText('Celebration · December 2023 · Brandenburg Gate');
    await expect(card).toContainText('Mulled wine and gingerbread.');
    await expect(card).not.toContainText('With ');
    await expect(germany.getByRole('combobox', { name: 'Been there?' })).toHaveValue('VISITED');
    await expectStats(page, '21 countries, 5 continents, 16 photos');
    await expect(page.locator('[data-moment-mark="DE"]')).toBeAttached();

    // Edited: a new title, the day, a photo from elsewhere on the map, and hidden
    await card.getByRole('button', { name: 'Edit Christmas market in Berlin' }).click();
    const edit = moments.getByRole('region', { name: 'Edit Christmas market in Berlin' });
    await edit.getByRole('textbox', { name: 'Title' }).fill('Christmas market by the Gate');
    await edit.getByRole('combobox', { name: 'When' }).selectOption({ label: 'A day' });
    await edit.getByLabel('Day', { exact: true }).fill('2023-12-16');
    const photos = edit.getByRole('group', { name: 'Photos' });
    await photos.getByRole('button', { name: 'Choose from your albums' }).click();
    await expect(photos.getByText('No photos here yet.')).toBeVisible();
    await photos.getByRole('checkbox', { name: 'Show photos from anywhere on the map' }).check();
    await photos.getByRole('button', { name: 'Tower Bridge', exact: true }).click();
    await expect(photos.getByRole('button', { name: 'Tower Bridge', exact: true })).toHaveAttribute('aria-pressed', 'true');
    await expect(photos.getByText('1 of 20 chosen')).toBeVisible();
    await edit.getByRole('checkbox', { name: /^Hide from viewers/ }).check();
    await edit.getByRole('button', { name: 'Save moment' }).click();

    const edited = moments.getByRole('article', { name: 'Christmas market by the Gate' });
    await expect(edited).toContainText('Celebration · 16 Dec 2023 · Brandenburg Gate');
    await expect(edited).toContainText('Hidden from viewers');
    await expect(edited.getByRole('button', { name: 'Open photo 1 of Christmas market by the Gate' })).toBeVisible();
    await expect(moments.getByRole('article', { name: 'Christmas market in Berlin' })).toHaveCount(0);

    // Deleted, after asking in a pop-up in the middle of the screen (15 Dec 2026, the user's wish)
    await edited.getByRole('button', { name: 'Delete Christmas market by the Gate' }).click();
    const confirm = page.getByRole('dialog', { name: 'Delete this moment?' });
    await expect(confirm).toContainText('Christmas market by the Gate will be deleted.');
    await confirm.getByRole('button', { name: 'Cancel' }).click();
    await expect(confirm).toHaveCount(0);
    await expect(edited).toBeVisible();
    await edited.getByRole('button', { name: 'Delete Christmas market by the Gate' }).click();
    await confirm.getByRole('button', { name: 'Delete', exact: true }).click();
    await expect(edited).toHaveCount(0);
    await expect(moments.getByText('No moments in Germany yet.')).toBeVisible();
    await expect(page.locator('[data-moment-mark="DE"]')).toHaveCount(0);
    // The country stays visited
    await expectStats(page, '21 countries, 5 continents, 16 photos');
  });

  test('the arrow on the Moments heading folds them away, on every ticket for the visit', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const spain = await openCountry(page, 'Spain');
    const moments = momentsIn(spain);
    const toggle = moments.getByRole('heading', { name: 'Moments' }).getByRole('button', { name: 'Moments' });
    const flamenco = moments.getByRole('article', { name: 'Saw flamenco in Granada' });
    await expect(toggle).toHaveAttribute('aria-expanded', 'true');
    await expect(flamenco).toBeVisible();
    await expect(moments.getByRole('button', { name: 'Add a moment' })).toBeVisible();

    await toggle.click();
    await expect(toggle).toHaveAttribute('aria-expanded', 'false');
    await expect(flamenco).toBeHidden();
    await expect(moments.getByRole('button', { name: 'Add a moment' })).toBeHidden();
    // The photos below are still there
    await expect(spain.getByRole('heading', { name: 'Album' })).toBeVisible();

    // Another country's ticket opens folded too, and opens with the arrow
    const france = await openCountry(page, 'France');
    const franceMoments = momentsIn(france);
    const franceToggle = franceMoments.getByRole('heading', { name: 'Moments' }).getByRole('button', { name: 'Moments' });
    const engaged = franceMoments.getByRole('article', { name: 'Got engaged at the Eiffel Tower' });
    await expect(franceToggle).toHaveAttribute('aria-expanded', 'false');
    await expect(engaged).toBeHidden();
    await franceToggle.click();
    await expect(franceToggle).toHaveAttribute('aria-expanded', 'true');
    await expect(engaged).toBeVisible();
  });

  // 15 Dec 2026, the user's wishes: the form opened under a long list; a moment on the map's own
  // people's map said "With" them
  test('a new moment’s form opens at the top of the list, and the map’s own people are never “with”', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const france = await openCountry(page, 'France');
    const moments = momentsIn(france);
    const first = moments.getByRole('article').first();
    await expect(first).toBeVisible();
    // The seeded moments name Charlie and Alex, the couple's map's own people: never written
    await expect(moments.getByRole('article').filter({ hasText: /With (Charlie|Alex)/ })).toHaveCount(0);
    await moments.getByRole('button', { name: 'Add a moment' }).click();
    const form = moments.getByRole('region', { name: 'Add a moment' });
    await expect(form).toBeInViewport();
    const formBox = await form.boundingBox();
    const firstBox = await first.boundingBox();
    expect(formBox.y + formBox.height).toBeLessThanOrEqual(firstBox.y);
    await expect(form.getByRole('group', { name: 'Who it’s about' })).toHaveCount(0);
  });

  // 15 Dec 2026, the user's wishes: "2 containers designed the same for choose from albums and one
  // for upload images", and the form's buttons "way too big": Cancel red, "Create" the navy one
  test('a moment’s photos open from two boxes drawn the same, and its buttons are small', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const france = await openCountry(page, 'France');
    const moments = momentsIn(france);
    const plus = moments.getByRole('button', { name: 'Add a moment' });
    // Scrolled down to it, as a person would: on a phone the form takes the stub's room and the
    // words above re-wrap, and the ticket scrolls back by as much, so the cross stands where the
    // plus was (at the very top there's nothing to scroll back into)
    await france.locator('[data-ticket-scroll]').evaluate((box) => {
      const button = box.querySelector('[data-add-moment]');
      box.scrollTop += button.getBoundingClientRect().top - box.getBoundingClientRect().top - 150;
    });
    const plusBox = await plus.boundingBox();
    await plus.click();
    const form = moments.getByRole('region', { name: 'Add a moment' });
    // Where the plus was, a red cross closes it again, no scrolling down to Cancel (15 Dec 2026,
    // the user's wish)
    const cross = moments.getByRole('button', { name: 'Cancel the new moment' });
    await expect(cross).toBeVisible();
    const crossBox = await cross.boundingBox();
    expect(Math.abs(crossBox.x - plusBox.x)).toBeLessThan(1);
    expect(Math.abs(crossBox.y - plusBox.y)).toBeLessThan(1);
    await expect(cross).toHaveAttribute('aria-expanded', 'true');
    await cross.click();
    await expect(form).toHaveCount(0);
    // "Hide from viewers" is centred in the form (15 Dec 2026, the user's wish: "center this")
    await moments.getByRole('button', { name: 'Add a moment' }).click();
    const hide = form.getByText('Hide from viewers (only you and the editors see it)');
    const [formMid, hideMid] = [await form.boundingBox(), await hide.locator('..').boundingBox()].map(
      (box) => box.x + box.width / 2
    );
    expect(Math.abs(formMid - hideMid)).toBeLessThan(2);
    await form.getByRole('button', { name: 'Cancel' }).click();
    await expect(form).toHaveCount(0);
    await moments.getByRole('button', { name: 'Add a moment' }).click();
    const photos = form.getByRole('group', { name: 'Photos' });
    const albums = photos.getByRole('button', { name: 'Choose from your albums' });
    const upload = photos.getByRole('button', { name: 'Upload new photos' });
    await expect(albums).toContainText('0 of 20 chosen');
    await expect(upload).toContainText('From your phone or computer');
    const [a, b] = [await albums.boundingBox(), await upload.boundingBox()];
    expect(Math.abs(a.width - b.width)).toBeLessThan(2);
    expect(Math.abs(a.height - b.height)).toBeLessThan(2);
    const look = (el) => el.evaluate((node) => {
      const style = getComputedStyle(node);
      return [style.borderTopColor, style.backgroundColor, style.borderRadius].join();
    });
    expect(await look(albums)).toBe(await look(upload));
    // Side by side from sm up, one above the other on a phone
    if (page.viewportSize().width >= 640) expect(Math.abs(a.y - b.y)).toBeLessThan(2);
    else expect(b.y).toBeGreaterThan(a.y + a.height - 1);

    // A press opens its part, and draws no square focus ring round it
    await albums.click();
    await expect(albums).toHaveAttribute('aria-expanded', 'true');
    expect(await albums.evaluate((node) => getComputedStyle(node).outlineStyle)).toBe('none');
    await upload.click();
    await expect(albums).toHaveAttribute('aria-expanded', 'false');
    await expect(form.locator('[data-photo-source-part="upload"]')).toBeVisible();
    await upload.click();
    await expect(form.locator('[data-photo-source-part="upload"]')).toBeHidden();

    const cancel = form.getByRole('button', { name: 'Cancel' });
    const createButton = form.getByRole('button', { name: 'Create', exact: true });
    const size = (el) => el.evaluate((node) => [parseFloat(getComputedStyle(node).fontSize), node.getBoundingClientRect().height]);
    // The small size, 1rem, a step down from the usual 1.125rem; the atlas look draws both
    // buttons' bold serif a tenth smaller, so one size, 14.4px (15 Dec 2026, the user's wish:
    // "the same text size")
    for (const button of [cancel, createButton]) {
      const [font, height] = await size(button);
      expect(font).toBeCloseTo(14.4, 1);
      expect(height).toBeLessThan(44);
    }
    // Side by side on one row on every screen, the same height, Cancel red, "Create" the navy
    const [c, s] = [await cancel.boundingBox(), await createButton.boundingBox()];
    expect(Math.abs(c.y - s.y)).toBeLessThan(1);
    expect(Math.abs(c.height - s.height)).toBeLessThan(1);
    expect(s.x).toBeGreaterThan(c.x + c.width - 1);
    const background = (el) => el.evaluate((node) => getComputedStyle(node).backgroundColor);
    const [red] = (await background(cancel)).match(/\d+/g).map(Number);
    expect(red).toBeGreaterThan(150);
    expect(await background(createButton)).not.toBe(await background(cancel));
    await cancel.click();
    await expect(form).toHaveCount(0);
  });

  // 15 Dec 2026, the user's wish: "the 'with' buttons should only be for adding extra people who
  // you might of met on holiday"
  test('the people met there are typed by name, and the card says it was with them', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const tanzania = await openCountry(page, 'Tanzania');
    const moments = momentsIn(tanzania);
    // The seeded safari's guide
    await expect(moments.getByRole('article', { name: 'Lions on the second morning' })).toContainText('With Baraka, our guide');

    await moments.getByRole('button', { name: 'Add a moment' }).click();
    const form = moments.getByRole('region', { name: 'Add a moment' });
    await form.getByRole('textbox', { name: 'Title' }).fill('Dinner at the lodge');
    const people = form.getByRole('group', { name: 'People met there' });
    const name = people.getByRole('textbox', { name: 'Name of someone you met' });
    await name.fill('Pierre');
    await name.press('Enter');
    await name.fill('Amélie');
    await people.getByRole('button', { name: 'Add this person' }).click();
    await expect(people.getByRole('list', { name: 'People met there' }).getByRole('listitem')).toHaveText(['Pierre', 'Amélie']);
    await people.getByRole('button', { name: 'Take Pierre off' }).click();
    // Typed but not added: saved with the rest
    await name.fill('Luc');
    await form.getByRole('button', { name: 'Create', exact: true }).click();

    const card = moments.getByRole('article', { name: 'Dinner at the lodge' });
    await expect(card).toContainText('With Amélie and Luc');

    // Changed: one taken off
    await card.getByRole('button', { name: 'Edit Dinner at the lodge' }).click();
    const edit = moments.getByRole('region', { name: 'Edit Dinner at the lodge' });
    await edit.getByRole('button', { name: 'Take Luc off' }).click();
    await edit.getByRole('button', { name: 'Save moment' }).click();
    await expect(moments.getByRole('article', { name: 'Dinner at the lodge' })).toContainText('With Amélie');
    await expect(moments.getByRole('article', { name: 'Dinner at the lodge' })).not.toContainText('Luc');
  });

  test('a birth offers to add the baby as a traveller born there, once the map has room', async ({ page }) => {
    await openMap(page);
    // A couple's map is two people, and has its two: no baby to add (17 Nov 2026, the user's wish)
    let canada = await openCountry(page, 'Canada');
    // Moments show once the country is marked
    await canada.getByRole('combobox', { name: 'Been there?' }).selectOption('Lived there');
    let moments = momentsIn(canada);
    await moments.getByRole('button', { name: 'Add a moment' }).click();
    let form = moments.getByRole('region', { name: 'Add a moment' });
    await form.getByRole('combobox', { name: 'What kind' }).selectOption({ label: 'Born' });
    await expect(form.getByRole('checkbox', { name: /^Add the baby/ })).toHaveCount(0);

    // Nor another traveller in Settings, until it's a family's map
    const { part: thisMap } = await openSettings(page, 'This map');
    await expect(thisMap.getByRole('button', { name: 'Add another traveller' })).toHaveCount(0);
    // Who it's for is behind "Change map type" (27 Nov 2026, the user's wish)
    await thisMap.getByRole('button', { name: 'Change map type' }).click();
    await thisMap.getByText('A family', { exact: true }).click();
    await expect(thisMap.getByRole('button', { name: 'Add another traveller' })).toBeVisible();
    await thisMap.getByRole('button', { name: 'Save map' }).click();
    await expect(thisMap.getByRole('status').filter({ hasText: 'Saved' })).toBeVisible();

    canada = await openCountry(page, 'Canada');
    moments = momentsIn(canada);
    await moments.getByRole('button', { name: 'Add a moment' }).click();
    form = moments.getByRole('region', { name: 'Add a moment' });
    await expect(form.getByRole('checkbox', { name: /^Add the baby/ })).toHaveCount(0);
    await form.getByRole('combobox', { name: 'What kind' }).selectOption({ label: 'Born' });
    await form.getByRole('textbox', { name: 'Title' }).fill('Our baby was born');
    await form.getByRole('combobox', { name: 'When' }).selectOption({ label: 'Only the year' });
    await form.getByRole('textbox', { name: 'Year' }).fill('2026');
    await form.getByRole('checkbox', { name: 'Add the baby to this map as a traveller, born in Canada' }).check();
    // Their name is needed
    await form.getByRole('button', { name: 'Create', exact: true }).click();
    await expect(form.getByRole('alert')).toHaveText('Give the baby’s name, to add them to the map.');
    await form.getByRole('textbox', { name: 'Their name' }).fill('Robin');
    await form.getByRole('button', { name: 'Create', exact: true }).click();

    const card = moments.getByRole('article', { name: 'Our baby was born' });
    await expect(card).toContainText('Born · 2026');
    await expect(card).toContainText('With Robin');
    await expect(canada.getByRole('combobox', { name: 'Been there?' })).toHaveValue('LIVED');
    await expectStats(page, '21 countries, 5 continents, 16 photos');

    // Robin is the map's third traveller, born in Canada
    const { part: settings } = await openSettings(page, 'This map');
    const robin = settings.getByRole('group', { name: 'Traveller 3' });
    await expect(robin.getByRole('textbox', { name: 'First name' })).toHaveValue('Robin');
    await expect(robin.getByRole('combobox', { name: 'Born in' })).toHaveValue('CA');
  });

  test('the timeline tells the map’s story in date order, for everyone or one traveller', async ({ page }) => {
    await openMap(page);
    const timeline = await openTool(page, 'Timeline', 'Timeline');
    // The demo couple's travels (data/demoTravels.js): a trip comes before the moments of its first day
    await expect(timeline.getByRole('heading', { level: 3 })).toHaveText(['1990', '1991', '2012', '2014', '2016', '2018', '2019', '2021', '2022', '2023', '2024', '2025', '2026', '2027', 'Undated']);
    await expect(timeline.getByRole('listitem')).toHaveText([
      /^Charlie was born/,
      /^Alex was born/,
      /^Moved to Dublin/,
      /^Coast to coast: our first trip/,
      /^Our first trip together/,
      /^Amsterdam weekend/,
      /^Granada and Barcelona/,
      /^Saw flamenco in Granada/,
      /^Paris in spring/,
      /^Got engaged at the Eiffel Tower/,
      /^Kiss at the top of the Eiffel Tower/,
      /^Lisbon long weekend/,
      /^Our wedding/,
      /^Honeymoon: Athens and Istanbul/,
      /^Sunset at the Acropolis/,
      /^A year off: around the world/,
      /^Tagine in the Jemaa el-Fnaa/,
      /^Petra by candlelight/,
      /^Lions on the second morning/,
      /^Up Table Mountain the hard way/,
      /^The Taj Mahal at dawn/,
      /^Charlie’s first dive/,
      /^Christmas Day on the beach/,
      /^Milford Sound in the rain/,
      /^Lucha libre in Mexico City/,
      /^Ten years since our first trip/,
      /^Paris again/,
      /^Italian summer/,
      /^Best gelato of the trip/,
      /^Venice for Carnival/,
      /^Masks at the Carnival/,
      /^Ride a gondola in Venice/,
      /^Alex’s conference in Vienna/,
      /^Alex skipped a session for Schönbrunn/,
      /^Norway in November/,
      /^Japan in spring/,
      /^Stag do in Prague.*Group trip from Tom's map/,
      /^One day: Patagonia/,
      /^Planning a surprise party.*Hidden from viewers/,
    ]);
    // The group trip the test user isn't on doesn't open; their own trips do
    await expect(timeline.getByRole('link', { name: /Stag do in Prague/ })).toHaveCount(0);
    await expect(timeline.getByRole('link', { name: /Japan in spring/ })).toBeVisible();

    // Alex's story: their moments and the trips they went on (not Charlie's Lisbon weekend or
    // first dive, nor the group trip)
    await timeline.getByRole('combobox', { name: 'Whose story' }).selectOption({ label: 'Alex' });
    await expect(timeline.getByRole('listitem')).toHaveText([
      /^Alex was born/,
      /^Moved to Dublin/,
      /^Coast to coast: our first trip/,
      /^Our first trip together/,
      /^Amsterdam weekend/,
      /^Granada and Barcelona/,
      /^Saw flamenco in Granada/,
      /^Paris in spring/,
      /^Got engaged at the Eiffel Tower/,
      /^Kiss at the top of the Eiffel Tower/,
      /^Our wedding/,
      /^Honeymoon: Athens and Istanbul/,
      /^Sunset at the Acropolis/,
      /^A year off: around the world/,
      /^Tagine in the Jemaa el-Fnaa/,
      /^Petra by candlelight/,
      /^Lions on the second morning/,
      /^Up Table Mountain the hard way/,
      /^The Taj Mahal at dawn/,
      /^Christmas Day on the beach/,
      /^Milford Sound in the rain/,
      /^Lucha libre in Mexico City/,
      /^Ten years since our first trip/,
      /^Paris again/,
      /^Italian summer/,
      /^Best gelato of the trip/,
      /^Venice for Carnival/,
      /^Masks at the Carnival/,
      /^Ride a gondola in Venice/,
      /^Alex’s conference in Vienna/,
      /^Alex skipped a session for Schönbrunn/,
      /^Norway in November/,
      /^Japan in spring/,
      /^One day: Patagonia/,
    ]);

    // A moment opens its country
    await timeline.getByRole('button', { name: /^Got engaged at the Eiffel Tower/ }).click();
    const france = page.getByRole('dialog', { name: 'France' });
    await expect(momentsIn(france).getByRole('article', { name: 'Got engaged at the Eiffel Tower' })).toBeVisible();

    // A trip opens its page
    const again = await openTool(page, 'Timeline', 'Timeline');
    await again.getByRole('link', { name: /^Italian summer/ }).click();
    await expect(page).toHaveURL(/\/trips\/trip-italy$/);
    await expect(momentsIn(page).getByRole('article', { name: 'Best gelato of the trip' })).toBeVisible();
  });

  // 17 Dec 2026, the user's wish: it opened with the trips alone, then the moments slotted in
  // between them. Every moment is loaded behind the map's loading screen, so it opens whole.
  test('the timeline opens whole, its moments and trips together, never the trips alone', async ({ page }) => {
    await openMap(page);
    await addMoments(page, 35);
    await expect(page.locator('[data-map-loading]')).toHaveCount(0, { timeout: 30_000 });
    // What the timeline first shows, caught as it's drawn: a loading page, or how many rows
    await page.evaluate(() => {
      const seen = { busy: false, firstRows: null };
      window.__timelineSeen = seen;
      const look = () => {
        const panel = [...document.querySelectorAll('[role="dialog"]')].find((d) => /^Timeline/.test(d.getAttribute('aria-label') || d.textContent.trim()));
        if (!panel) return;
        if (panel.querySelector('[data-panel-busy]')) seen.busy = true;
        const rows = panel.querySelectorAll('ol > li').length;
        if (rows && seen.firstRows === null) seen.firstRows = rows;
      };
      new MutationObserver(look).observe(document.body, { childList: true, subtree: true });
    });
    await pressTool(page, 'Timeline');
    const timeline = page.getByRole('dialog', { name: 'Timeline', exact: true });
    // 59 moments (the demo couple's 22, the bucket list's two ticks and these 35) and 15 trips
    await expect(timeline.getByRole('listitem')).toHaveCount(74);
    // The first thing it showed was the whole story: no loading page, no trips waiting alone
    expect(await page.evaluate(() => window.__timelineSeen)).toEqual({ busy: false, firstRows: 74 });
    await expect(timeline.getByRole('listitem').nth(2)).toHaveText(/^Day out 1/);
    await expect(timeline.getByRole('link', { name: /^Italian summer/ })).toBeVisible();
    await expect(timeline.getByRole('button', { name: 'Show more of the story' })).toHaveCount(0);
    await expect(timeline.getByRole('listitem').last()).toHaveText(/^Planning a surprise party/);
  });

  test('a viewer and a share link never see hidden moments', { tag: '@phone' }, async ({ page }) => {
    // Sam's map, which the test user views: the lost passport (Thailand) is hidden
    await openMap(page, '/maps/map-sam');
    await expect(page.locator('[data-moment-mark="KH"]')).toBeAttached();
    await expect(page.locator('[data-moment-mark="TH"]')).toHaveCount(0);
    const timeline = await openTool(page, 'Timeline', 'Timeline');
    await expect(timeline.getByRole('listitem')).toHaveText([/^South-East Asia loop/, /^Sunrise at Angkor Wat/]);

    await timeline.getByRole('button', { name: /^Sunrise at Angkor Wat/ }).click();
    const cambodia = page.getByRole('dialog', { name: 'Cambodia' });
    await expect(momentsIn(cambodia).getByRole('article', { name: 'Sunrise at Angkor Wat' })).toContainText('Angkor Wat');
    await expect(momentsIn(cambodia).getByRole('button', { name: 'Add a moment' })).toHaveCount(0);
    await expect(momentsIn(cambodia).getByRole('button', { name: /^(Edit|Delete) / })).toHaveCount(0);
    const thailand = await openCountry(page, 'Thailand');
    await expect(momentsIn(thailand).getByText('No moments in Thailand yet.')).toBeVisible();

    // Signed out, through the map's share link: the same
    await signOut(page);
    await goInApp(page, `/shared/${SAM_SHARE_CODE}`);
    await sharedMapReady(page);
    await expect(page.getByRole('application', { name: `${SAM_MAP}: world map` })).toBeVisible();
    await expect(page.locator('[data-moment-mark="TH"]')).toHaveCount(0);
    const shared = await openTool(page, 'Timeline', 'Timeline');
    await expect(shared.getByRole('listitem')).toHaveText([/^South-East Asia loop/, /^Sunrise at Angkor Wat/]);
    await expect(shared.getByRole('link')).toHaveCount(0);
    const sharedThailand = await openCountry(page, 'Thailand');
    await expect(momentsIn(sharedThailand).getByText('No moments in Thailand yet.')).toBeVisible();
  });

  test('an editor of a trip alone adds moments to that trip only, with its photos', async ({ page }) => {
    // The test user edits Jo's Lisbon trip, with no role on Jo's map
    await page.goto('/trips/trip-jo-lisbon');
    const moments = momentsIn(page);
    // Only the trip's moment (Mia's birth on Jo's map isn't on it)
    await expect(moments.getByRole('article')).toHaveCount(1);
    await expect(moments.getByRole('article', { name: 'Pastéis de nata at Belém' })).toContainText('Tower of Belém, Portugal');

    await moments.getByRole('button', { name: 'Add a moment' }).click();
    const form = moments.getByRole('region', { name: 'Add a moment' });
    // On this trip: no trip to choose, its first stop's country to start with, no baby to
    // add to a map they can't change, no country to mark
    await expect(form.getByRole('combobox', { name: 'Trip' })).toHaveCount(0);
    await expect(form.getByRole('combobox', { name: 'Country' })).toHaveValue('PT');
    await form.getByRole('combobox', { name: 'What kind' }).selectOption({ label: 'Born' });
    await expect(form.getByRole('checkbox', { name: /^Add the baby/ })).toHaveCount(0);
    await expect(form.getByRole('checkbox', { name: /^Mark / })).toHaveCount(0);
    await form.getByRole('combobox', { name: 'What kind' }).selectOption({ label: 'Something we saw or did' });
    await form.getByRole('textbox', { name: 'Title' }).fill('Tram 28 up the hill');

    // Only the trip's photos, and no others from the map
    const photos = form.getByRole('group', { name: 'Photos' });
    await photos.getByRole('button', { name: 'Choose from your albums' }).click();
    await expect(photos.getByRole('checkbox', { name: /anywhere on the map/ })).toHaveCount(0);
    await expect(photos.getByRole('listitem')).toHaveCount(1);
    await photos.getByRole('button', { name: 'Belém', exact: true }).click();
    await form.getByRole('button', { name: 'Create', exact: true }).click();

    const card = moments.getByRole('article', { name: 'Tram 28 up the hill' });
    await expect(card).toContainText('Something we saw or did · No date · Portugal');
    await expect(card.getByRole('button', { name: 'Open photo 1 of Tram 28 up the hill' })).toBeVisible();
    // Undated, so after the dated one
    await expect(moments.getByRole('article')).toHaveText([/^Pastéis de nata/, /^Tram 28/]);

    // Their own moment, edited and hidden
    await card.getByRole('button', { name: 'Edit Tram 28 up the hill' }).click();
    const edit = moments.getByRole('region', { name: 'Edit Tram 28 up the hill' });
    await edit.getByRole('checkbox', { name: /^Hide from viewers/ }).check();
    await edit.getByRole('button', { name: 'Save moment' }).click();
    await expect(moments.getByRole('article', { name: 'Tram 28 up the hill' })).toContainText('Hidden from viewers');
  });
});
