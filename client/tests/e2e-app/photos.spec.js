import { test, expect, REGION_COUNT, expectMapOpen, expectStats, makeJpeg, openMap, openStats, openSwitcher, openTool, openUploader } from './fixtures.js';

// The upload panel's file input (a hidden input behind the "Choose photos" drop zone)
const fileInput = (panel) => panel.getByLabel(/choose photos/i);
const countryChoice = (panel) => panel.getByRole('combobox', { name: 'Country for photos with no location' });

async function upload(page, file, { country } = {}) {
  const panel = await openUploader(page);
  if (country) await countryChoice(panel).selectOption({ label: country });
  await fileInput(panel).setInputFiles(file);
  const item = panel.getByRole('listitem').filter({ hasText: file.name });
  await expect(item).toContainText('Added');
  return { panel, item };
}

// The viewer's big picture really loaded (the display copy made in the browser)
const expectPictureLoaded = (viewer) =>
  expect.poll(() => viewer.locator('img').first().evaluate((img) => (img.complete ? img.naturalWidth : 0))).toBeGreaterThan(0);

test.describe('Photos', () => {
  test('a photo with no location goes in the chosen country, shows in its panel and opens', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const { panel, item } = await upload(page, await makeJpeg(page, { name: 'harbour.jpg' }), { country: 'Germany' });
    // The drop zone shows a photo icon (a Business map: photos only)
    await expect(panel.locator('label [data-upload-icon="photos"] svg')).toBeVisible();
    await expect(item).toContainText('No location in the file, so it went in Germany.');
    // A photo from a country you hadn't marked makes it visited
    await expectStats(page, '21 countries, 5 continents, 17 photos');
    await panel.getByRole('button', { name: 'Close Add photos' }).click();

    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('searchbox', { name: 'Search countries' }).fill('germany');
    await expect(list.getByRole('button', { name: 'Status for Germany: Visited' })).toBeVisible();
    await list.getByRole('button', { name: 'Germany', exact: true }).click();

    const germany = page.getByRole('dialog', { name: 'Germany' });
    const thumb = germany.getByRole('button', { name: 'Open Photo' });
    await expect(thumb).toBeVisible();
    await thumb.click();
    const viewer = page.getByRole('dialog', { name: 'Photo' });
    await expectPictureLoaded(viewer);
    // Its details in the dialog its edit button opens, over the viewer (17 Dec 2026)
    await viewer.getByRole('button', { name: 'Edit this photo' }).click();
    const details = page.getByRole('dialog', { name: 'Edit this photo' });
    await expect(details.getByRole('combobox', { name: 'Country' })).toHaveValue('DE');
    await details.getByRole('button', { name: 'Cancel' }).click();
    await expect(details).toBeHidden();
    // It saves the photo where it is, never opening it in a new tab (17 Dec 2026, the user's report)
    const tabs = page.context().pages().length;
    const [download] = await Promise.all([page.waitForEvent('download'), viewer.getByRole('link', { name: 'Download original' }).click()]);
    expect(await download.failure()).toBeNull();
    expect(page.context().pages()).toHaveLength(tabs);
    await expect(viewer).toBeVisible();

    await viewer.getByRole('button', { name: 'Close' }).click();
    await expect(viewer).toBeHidden();
  });

  test('a photo’s GPS position places it and suggests the landmark there', async ({ page }) => {
    await openMap(page);
    // The Brandenburg Gate, with no country chosen
    const file = await makeJpeg(page, { name: 'gate.jpg', gps: { latitude: 52.51627, longitude: 13.37772 } });
    const { panel, item } = await upload(page, file);
    await expect(item).toContainText('Placed in Germany from its location.');
    await expectStats(page, '21 countries, 5 continents, 17 photos');
    await panel.getByRole('button', { name: 'Close Add photos' }).click();

    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('searchbox', { name: 'Search countries' }).fill('germany');
    await list.getByRole('button', { name: 'Germany', exact: true }).click();
    const germany = page.getByRole('dialog', { name: 'Germany' });
    const thumb = germany.getByRole('button', { name: 'Open Photo' });
    await thumb.focus();
    await page.keyboard.press('Enter');

    const viewer = page.getByRole('dialog', { name: 'Photo' });
    // The suggestions are in the dialog its edit button opens (17 Dec 2026)
    await viewer.getByRole('button', { name: 'Edit this photo' }).click();
    const details = page.getByRole('dialog', { name: 'Edit this photo' });
    await expect(details.getByText(/^Brandenburg Gate — suggested \(\d+ m away\)$/)).toBeVisible();
    // Museum Island (1.3 km off, within its 3 km) is suggested too: each has its own yes
    await expect(details.getByText(/^Museum Island — suggested \(1\.3 km away\)$/)).toBeVisible();
    await details.getByRole('button', { name: 'That\'s right: Brandenburg Gate' }).click();
    await expect(details.getByText('Brandenburg Gate', { exact: true })).toBeVisible();
    // Kept by Save, which saves it all (19 Dec 2026, the user's wish): opened again, it's the photo's
    await details.getByRole('button', { name: 'Save' }).click();
    await expect(details).toBeHidden();
    await viewer.getByRole('button', { name: 'Edit this photo' }).click();
    await expect(details.getByText('Brandenburg Gate', { exact: true })).toBeVisible();
    await expect(details.getByRole('button', { name: 'That\'s right: Brandenburg Gate' })).toHaveCount(0);
    // Escape closes the details first, then the viewer only: the country's panel stays, with
    // focus back on the photo
    await page.keyboard.press('Escape');
    await expect(details).toBeHidden();
    await expect(viewer).toBeVisible();
    await page.keyboard.press('Escape');
    await expect(viewer).toBeHidden();
    await expect(germany).toBeVisible();
    await expect(thumb).toBeFocused();

    // A confirmed landmark counts (the seeded map has 25 stamps)
    await openStats(page);
    await expect(page.getByRole('dialog', { name: 'Travel statistics' }).getByRole('definition')).toHaveText([
      '9.3%',
      '21 of 226 countries',
      '21',
      '5 of 7',
      `0 of ${REGION_COUNT}`,
      '0 of 5',
      '17',
      '26 of 1,366',
      /^2[23] of 1,273$/,
      '15',
      '282',
      '(completed trips)',
      // The longest trip (23 Nov 2026)
      '190 days',
      'A year off: around the world',
      /.+/,
      /^About [\d,]+ miles from the United Kingdom$/,
      // Distance travelled, last: the trip, and home and back to each country no completed trip
      // reached (24 Nov 2026); in miles alone, as the map's home is in the UK (25 Nov 2026; 15 Dec 2026)
      /^[\d,]+ miles$/,
    ]);
  });

  test('a photo with no country waits under Unplaced photos until it is given one', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const { panel, item } = await upload(page, await makeJpeg(page, { name: 'somewhere.jpg' }));
    await expect(item).toContainText('under Unplaced photos until you choose a country');
    await expectStats(page, '20 countries, 5 continents, 17 photos');
    await panel.getByRole('button', { name: 'Close Add photos' }).click();

    // From the statistics panel (the country list's button went on 15 Dec 2026, the user's wish)
    const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
    await stats.getByRole('button', { name: 'Unplaced photos (1)' }).click();

    const unplaced = page.getByRole('dialog', { name: 'Unplaced photos' });
    await unplaced.getByRole('button', { name: 'Open Photo' }).click();
    const viewer = page.getByRole('dialog', { name: 'Photo' });
    await expectPictureLoaded(viewer);
    // The edit form opens at once in a dialog over the viewer (17 Dec 2026, the user's wish)
    await viewer.getByRole('button', { name: 'Edit this photo' }).click();
    const edit = page.getByRole('dialog', { name: 'Edit this photo' });
    // A country not on the map yet (Greece was the honeymoon)
    await edit.getByRole('combobox', { name: 'Country' }).selectOption({ label: 'Croatia' });
    await edit.getByRole('textbox', { name: 'Caption' }).fill('Somewhere sunny');
    await edit.getByRole('button', { name: 'Save', exact: true }).click();
    await expect(edit).toBeHidden();

    // Now it has a country (and a caption, so a new title), and it leaves the list
    const saved = page.getByRole('dialog', { name: 'Somewhere sunny' });
    await saved.getByRole('button', { name: 'Edit this photo' }).click();
    await expect(page.getByRole('dialog', { name: 'Edit this photo' }).getByRole('combobox', { name: 'Country' })).toHaveValue('HR');
    await page.keyboard.press('Escape');
    await saved.getByRole('button', { name: 'Close' }).click();
    await expect(unplaced.getByText('Every photo has a country now.')).toBeVisible();
    await expectStats(page, '21 countries, 5 continents, 17 photos');
  });

  // 17 Nov 2026, the user's wishes: no wait for a photo already on screen, Previous and
  // Next under it, and a tap for full screen
  test('a gallery photo opens at once, steps with Previous and Next, and shows full screen', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('searchbox', { name: 'Search countries' }).fill('france');
    await list.getByRole('button', { name: 'France', exact: true }).click();
    const gallery = page.getByRole('dialog', { name: 'France' }).getByRole('region', { name: 'Album' });
    const thumbs = gallery.getByRole('button', { name: /^Open / });
    await expect(thumbs).toHaveCount(3);
    const names = await thumbs.evaluateAll((buttons) => buttons.map((b) => b.getAttribute('aria-label').replace(/^Open /, '')));

    // At once, from the gallery's own copy: no "Opening photo…" while its reply comes
    await thumbs.first().click();
    const first = page.getByRole('dialog', { name: names[0] });
    await expect(first.getByRole('button', { name: `Show ${names[0]} full screen` })).toBeVisible();
    await expect(first.getByText('Opening photo…')).toHaveCount(0);
    await expect(first.getByText('1 of 3')).toBeVisible();
    await expect(first.getByRole('button', { name: 'Previous photo' })).toBeDisabled();

    // 15 Dec 2026, the user's wishes: no title row, the close stamp alone in the corner, small
    // round buttons that stay where they are on Next; 17 Dec 2026: on black
    await expect(first.locator('header')).toHaveCount(0);
    await expect(first.getByRole('heading', { name: names[0] })).toHaveClass(/sr-only/);
    expect(await first.locator('[data-photo-stage-box]').evaluate((el) => getComputedStyle(el).backgroundColor)).toBe('rgb(0, 0, 0)');
    // The viewer whichever photo it shows (its name is the photo's)
    const viewer = page.getByRole('dialog').filter({ has: page.locator('[data-photo-viewer]') });
    const kept = ['Close', 'Edit this photo', 'Delete this photo', 'Previous photo', 'Next photo'].map((name) => viewer.getByRole('button', { name, exact: true }));
    await expect(first.getByRole('link', { name: 'Download original' })).toBeVisible();
    const before = await Promise.all(kept.map((button) => button.boundingBox()));
    for (const box of before.slice(1)) expect(box.height).toBeLessThanOrEqual(36.5);
    const dialogBox = await first.boundingBox();
    expect(before[0].y - dialogBox.y).toBeLessThan(30);
    expect(dialogBox.x + dialogBox.width - (before[0].x + before[0].width)).toBeLessThan(30);

    await first.getByRole('button', { name: 'Next photo' }).click();
    const second = page.getByRole('dialog', { name: names[1] });
    await expect(second.getByText('2 of 3')).toBeVisible();
    await expectPictureLoaded(second);
    // The next photo's own reply came ahead: its download there at once, nothing moved
    await expect(second.getByRole('link', { name: 'Download original' })).toBeVisible();
    const after = await Promise.all(kept.map((button) => button.boundingBox()));
    after.forEach((box, i) => {
      expect(Math.abs(box.x - before[i].x)).toBeLessThan(1);
      expect(Math.abs(box.y - before[i].y)).toBeLessThan(1);
    });

    // Full screen steps through the same list; closing it leaves the viewer on that photo
    await second.getByRole('button', { name: `Show ${names[1]} full screen` }).click();
    const full = page.getByRole('dialog').filter({ has: page.getByRole('button', { name: 'Close the photo' }) });
    await expect(full).toHaveAccessibleName(names[1]);
    // On black, the photo as big as the screen allows, the buttons over it with gold arrows
    // (15 Dec 2026, the user's wishes)
    expect(await full.evaluate((node) => getComputedStyle(node).backgroundColor)).toBe('rgb(0, 0, 0)');
    const picture = full.locator('img');
    await expect.poll(() => picture.evaluate((img) => img.complete && img.naturalWidth > 0)).toBe(true);
    const [shown, screen] = [await picture.boundingBox(), page.viewportSize()];
    // It touches two opposite edges of the screen
    expect(Math.max(shown.width / screen.width, shown.height / screen.height)).toBeGreaterThan(0.99);
    const arrow = full.getByRole('button', { name: 'Next photo' }).locator('svg');
    const gold = await page.evaluate(() => {
      const probe = document.createElement('span');
      probe.style.color = 'var(--atlas-gold)';
      document.body.append(probe);
      const colour = getComputedStyle(probe).color;
      probe.remove();
      return colour;
    });
    expect(await arrow.evaluate((svg) => getComputedStyle(svg).color)).toBe(gold);
    await full.getByRole('button', { name: 'Next photo' }).click();
    await expect(full).toHaveAccessibleName(names[2]);
    await page.keyboard.press('Escape');
    await expect(full).toHaveCount(0);
    const third = page.getByRole('dialog', { name: names[2] });
    await expect(third.getByText('3 of 3')).toBeVisible();
    await expect(third.getByRole('button', { name: 'Next photo' })).toBeDisabled();
  });

  // 17 Dec 2026, the user's wishes: "we need to stop having all this empty space … get rid of all the
  // stuff on the right hand side. have all the info open when you press the edit button in a new
  // modal over the top", "i dont want the image container changing size … add a black background to
  // the photo area", "why does it have 24+ images instead of the total number", "the buttons are not
  // evenly aligned vertically"
  test('the viewer: one photo area on black that never changes size, its buttons evenly under it, the details over it', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/trips/trip-italy');
    await page.getByRole('region', { name: 'Photos' }).getByRole('button', { name: 'Open First morning in Rome' }).click();
    const viewer = page.getByRole('dialog', { name: 'First morning in Rome' });
    await expectPictureLoaded(viewer);
    // The viewer whichever photo it shows (its name is the photo's)
    const shown = page.getByRole('dialog').filter({ has: page.locator('[data-photo-viewer]') });
    const area = shown.locator('[data-photo-stage-box]');
    const [box, screen] = [await area.boundingBox(), page.viewportSize()];
    // As big as the screen allows: the dialog's room round it, and its row of buttons, aside
    expect(box.height).toBeGreaterThan(screen.height - 150);
    expect(box.width).toBeGreaterThan(Math.min(1600, screen.width) - 80);
    // The photo as big as it fits in it, its own shape
    const picture = viewer.locator('[data-photo-picture]');
    const fitted = await picture.evaluate((img) => {
      const scale = Math.min(img.clientWidth / img.naturalWidth, img.clientHeight / img.naturalHeight);
      return { width: img.naturalWidth * scale, height: img.naturalHeight * scale, boxW: img.clientWidth, boxH: img.clientHeight };
    });
    expect(Math.abs(fitted.width - fitted.boxW) < 2 || Math.abs(fitted.height - fitted.boxH) < 2).toBe(true);
    // The close stamp inside the area's top right corner
    const stamp = await viewer.locator('[data-modal-close]').boundingBox();
    expect(stamp.x + stamp.width).toBeLessThanOrEqual(box.x + box.width);
    expect(stamp.y).toBeGreaterThanOrEqual(box.y);
    expect(stamp.y - box.y).toBeLessThan(12);

    // Nothing beside the photo: no details, no form
    await expect(viewer.locator('[data-photo-details]')).toHaveCount(0);
    await expect(viewer.getByRole('combobox')).toHaveCount(0);

    // Under it: Previous, the whole trip's count and Next on the left, its own buttons on the right,
    // with as much room under them as over them
    const steps = shown.locator('[data-photo-steps]');
    const actions = shown.locator('[data-photo-actions]');
    await expect(steps).toContainText(/^1 of \d+$/);
    await expect(steps).not.toContainText('+');
    const [stepsBox, actionsBox, dialogBox] = [await steps.boundingBox(), await actions.boundingBox(), await viewer.boundingBox()];
    expect(Math.abs(stepsBox.y + stepsBox.height / 2 - (actionsBox.y + actionsBox.height / 2))).toBeLessThan(1);
    const above = actionsBox.y - (box.y + box.height);
    const below = dialogBox.y + dialogBox.height - (actionsBox.y + actionsBox.height);
    expect(Math.abs(above - below)).toBeLessThan(3);
    expect(Math.abs(stepsBox.x - box.x)).toBeLessThan(2);
    expect(Math.abs(actionsBox.x + actionsBox.width - (box.x + box.width))).toBeLessThan(2);
    await expect(actions.getByRole('button')).toHaveCount(2);
    await expect(actions.getByRole('button', { name: 'Edit this photo' })).toBeVisible();
    await expect(actions.getByRole('link', { name: /^Download/ })).toBeVisible();

    // The next photo, whatever its shape: the area and the buttons exactly where they were
    const before = await Promise.all([area.boundingBox(), actions.boundingBox(), shown.boundingBox()]);
    await shown.getByRole('button', { name: 'Next photo' }).click();
    await expect(steps).toContainText(/^2 of \d+$/);
    await expectPictureLoaded(shown);
    const after = await Promise.all([area.boundingBox(), actions.boundingBox(), shown.boundingBox()]);
    after.forEach((box, i) => {
      for (const side of ['x', 'y', 'width', 'height']) expect(Math.abs(box[side] - before[i][side])).toBeLessThan(1);
    });
    await shown.getByRole('button', { name: 'Previous photo' }).click();
    await expect(viewer).toBeVisible();

    // The edit button: everything about it in a dialog over the viewer, the form open at once, its
    // tags there too: the seed's two, then two typed at once, parted by a comma, and one taken off,
    // all kept by Save (19 Dec 2026, the user's wishes)
    await viewer.getByRole('button', { name: 'Edit this photo' }).click();
    const edit = page.getByRole('dialog', { name: 'Edit this photo' });
    await expect(edit.getByRole('textbox', { name: 'Caption' })).toHaveValue('First morning in Rome');
    // Nothing runs off its side
    expect(await edit.evaluate((node) => [...node.querySelectorAll('input, select, textarea, button')].every((el) => el.getBoundingClientRect().right <= node.getBoundingClientRect().right + 0.5))).toBe(true);
    const tags = edit.getByRole('region', { name: 'Tags' });
    const tagBox = tags.getByRole('textbox', { name: 'Add tags, separated by commas' });
    await expect(tags.locator('[data-photo-tag]')).toHaveText(['sunrise', 'ancient Rome']);
    // Each comma makes a tag as it's typed; what's after the last is still being typed
    await tagBox.pressSequentially('#gladiators, colosseum');
    await expect(tags.locator('[data-photo-tag]')).toHaveText(['sunrise', 'ancient Rome', 'gladiators']);
    await expect(tagBox).toHaveValue('colosseum');
    await tags.getByRole('button', { name: 'Take the tag sunrise off' }).click();
    await expect(tags.locator('[data-photo-tag]')).toHaveText(['ancient Rome', 'gladiators']);
    // Save and Cancel at the foot: Cancel would drop it all, Save keeps it all, the tag still
    // being typed too, and closes it, the viewer still there
    const buttons = edit.locator('[data-photo-edit-buttons]');
    const [buttonsBox, tagsBox] = [await buttons.boundingBox(), await tags.boundingBox()];
    expect(buttonsBox.y).toBeGreaterThan(tagsBox.y + tagsBox.height - 1);
    await buttons.getByRole('button', { name: 'Save' }).click();
    await expect(edit).toBeHidden();
    await expect(viewer).toBeVisible();
    // Kept: open it again after a reload
    await page.reload();
    await page.getByRole('region', { name: 'Photos' }).getByRole('button', { name: 'Open First morning in Rome' }).click();
    await page.getByRole('dialog', { name: 'First morning in Rome' }).getByRole('button', { name: 'Edit this photo' }).click();
    await expect(page.getByRole('dialog', { name: 'Edit this photo' }).getByRole('region', { name: 'Tags' }).locator('[data-photo-tag]')).toHaveText([
      'ancient Rome',
      'gladiators',
      'colosseum',
    ]);
  });

  // 19 Dec 2026, the user's wishes: the caption in the row under the photo where there's room;
  // in the edit dialog "No tags yet." on the Tags heading's row at its right, no box to add a
  // landmark once the photo has one, and "Hide from viewers" centred
  test('the caption under the photo, and the edit dialog’s tags note, one landmark and centred box', async ({ page }) => {
    await openMap(page);
    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('searchbox', { name: 'Search countries' }).fill('netherlands');
    await list.getByRole('button', { name: 'Netherlands', exact: true }).click();
    await page.getByRole('dialog', { name: 'Netherlands' }).getByRole('button', { name: 'Open Canals at dusk' }).click();
    const viewer = page.getByRole('dialog', { name: 'Canals at dusk' });

    // A desktop screen has the room: the caption between the steps and the buttons, level with them
    const caption = viewer.locator('[data-photo-row-caption]');
    await expect(caption).toBeVisible();
    await expect(caption).toHaveText('Canals at dusk');
    const [captionBox, actionsBox] = [await caption.boundingBox(), await viewer.locator('[data-photo-actions]').boundingBox()];
    expect(Math.abs(captionBox.y + captionBox.height / 2 - (actionsBox.y + actionsBox.height / 2))).toBeLessThan(2);
    expect(captionBox.x + captionBox.width).toBeLessThanOrEqual(actionsBox.x);

    await viewer.getByRole('button', { name: 'Edit this photo' }).click();
    const edit = page.getByRole('dialog', { name: 'Edit this photo' });

    // "Hide from viewers" in the middle of the form
    const hide = edit.locator('#photo-hidden').locator('..');
    const [hideBox, formBox] = [await hide.boundingBox(), await edit.locator('form').boundingBox()];
    expect(Math.abs(hideBox.x + hideBox.width / 2 - (formBox.x + formBox.width / 2))).toBeLessThan(2);

    // "No tags yet." on the heading's row, at its right edge
    const tags = edit.getByRole('region', { name: 'Tags' });
    const [heading, note] = [await tags.getByRole('heading', { name: 'Tags' }).boundingBox(), await tags.getByText('No tags yet.').boundingBox()];
    expect(Math.abs(heading.y + heading.height / 2 - (note.y + note.height / 2))).toBeLessThan(4);
    const tagsBox = await tags.boundingBox();
    expect(Math.abs(note.x + note.width - (tagsBox.x + tagsBox.width))).toBeLessThan(2);

    // Its landmark there, so nothing to add; taken off, the box comes back, with no plus: Save adds
    // the one chosen there
    const landmarks = edit.getByRole('region', { name: 'Landmarks' });
    await expect(landmarks.getByRole('listitem')).toHaveCount(1);
    await expect(landmarks.getByRole('combobox', { name: 'Add a landmark' })).toHaveCount(0);
    await landmarks.getByRole('button', { name: /^Remove / }).click();
    await expect(landmarks.getByRole('combobox', { name: 'Add a landmark' })).toBeVisible();
    // (the dropdown's own box is a button inside the select)
    await expect(landmarks.locator('button:not(select button)')).toHaveCount(0);

    // Cancel drops it: nothing was saved until Save (19 Dec 2026, the user's wish)
    await edit.getByRole('button', { name: 'Cancel' }).click();
    await expect(edit).toBeHidden();
    await viewer.getByRole('button', { name: 'Edit this photo' }).click();
    await expect(landmarks.getByRole('listitem')).toHaveCount(1);

    // A caption typed in lower case shows with a capital first letter
    await edit.getByRole('textbox', { name: 'Caption' }).fill('night on the canals');
    await edit.getByRole('button', { name: 'Save' }).click();
    await expect(edit).toBeHidden();
    const renamed = page.getByRole('dialog', { name: 'Night on the canals' });
    await expect(renamed.locator('[data-photo-row-caption]')).toHaveText('Night on the canals');
  });

  test('a photo is deleted from the viewer, after asking in the middle of the screen', async ({ page }) => {
    await openMap(page);
    const list = await openTool(page, 'Country list', 'Countries');
    await list.getByRole('searchbox', { name: 'Search countries' }).fill('netherlands');
    await list.getByRole('button', { name: 'Netherlands', exact: true }).click();
    const panel = page.getByRole('dialog', { name: 'Netherlands' });
    await panel.getByRole('button', { name: 'Open Canals at dusk' }).click();

    const viewer = page.getByRole('dialog', { name: 'Canals at dusk' });
    await viewer.getByRole('button', { name: 'Delete this photo' }).click();
    const asking = page.getByRole('dialog', { name: 'Delete this photo?' });
    await expect(asking.getByRole('button', { name: 'Cancel' })).toBeFocused();
    await asking.getByRole('button', { name: 'Cancel' }).click();
    await expect(asking).toBeHidden();
    await expect(viewer).toBeVisible();
    // Escape answers the question alone, never the viewer under it
    await viewer.getByRole('button', { name: 'Delete this photo' }).click();
    await page.keyboard.press('Escape');
    await expect(asking).toBeHidden();
    await expect(viewer).toBeVisible();
    await viewer.getByRole('button', { name: 'Delete this photo' }).click();
    await asking.getByRole('button', { name: 'Delete', exact: true }).click();
    await expect(viewer).toBeHidden();

    await expect(panel.getByText('No photos from Netherlands yet.')).toBeVisible();
    await expectStats(page, '20 countries, 5 continents, 15 photos');
  });

  // 14 Dec 2026, the user's wish: an empty album as nice as the timeline's empty page
  test('an empty album is a page saying what goes there, with "Add photos" on it', async ({ page }) => {
    await openMap(page);
    const switcher = await openSwitcher(page);
    await switcher.getByRole('button', { name: 'New map' }).click();
    await switcher.getByText('Just me', { exact: true }).click();
    await switcher.getByRole('textbox', { name: 'Map name' }).fill('Road trips');
    await switcher.getByRole('button', { name: 'Create map' }).click();
    await expectMapOpen(page, 'Road trips');

    const album = await openTool(page, 'Photo album', 'Photo album');
    await expect(album.getByRole('heading', { name: 'Your album starts here' })).toBeVisible();
    await expect(album.getByText('A photo taken at a landmark can stamp your passport.')).toBeVisible();
    await expect(album.locator('[data-album-actions]')).toHaveCount(0);
    await expect(album.getByRole('button', { name: 'Play my world' })).toHaveCount(0);
    await album.getByRole('button', { name: 'Add photos', exact: true }).click();
    const panel = page.getByRole('dialog', { name: 'Add photos', exact: true });
    await countryChoice(panel).selectOption({ label: 'Germany' });
    await fileInput(panel).setInputFiles(await makeJpeg(page, { name: 'first.jpg' }));
    await expect(panel.getByRole('listitem').filter({ hasText: 'first.jpg' })).toContainText('Added');
    await panel.getByRole('button', { name: 'Close Add photos' }).click();

    // With a photo, the album is a grid again, its buttons above it
    const again = await openTool(page, 'Photo album', 'Photo album');
    await expect(again.getByRole('listitem')).toHaveCount(1);
    await expect(again.getByRole('heading', { name: 'Your album starts here' })).toHaveCount(0);
    await expect(again.getByRole('button', { name: 'Play my world' })).toBeVisible();
  });

  test('the photo album shows every photo, newest first, each with its country, and adds more', async ({ page }) => {
    await openMap(page);
    const gallery = await openTool(page, 'Photo album', 'Photo album');
    await expect(gallery.getByRole('listitem')).toHaveCount(16);

    // Videos are First Class: the owner (on Business) is offered the upgrade
    await gallery.getByRole('button', { name: 'Add photos', exact: true }).click();
    const panel = page.getByRole('dialog', { name: 'Add photos', exact: true });
    await expect(panel.getByText('Videos are part of First Class.')).toBeVisible();
    await expect(panel.getByRole('button', { name: 'Add videos with First Class' })).toBeVisible();

    // A new photo comes first in the gallery, with its country under it
    await countryChoice(panel).selectOption({ label: 'Germany' });
    await fileInput(panel).setInputFiles(await makeJpeg(page, { name: 'newest.jpg' }));
    await expect(panel.getByRole('listitem').filter({ hasText: 'newest.jpg' })).toContainText('Added');
    await panel.getByRole('button', { name: 'Close Add photos' }).click();

    const again = await openTool(page, 'Photo album', 'Photo album');
    await expect(again.getByRole('listitem')).toHaveCount(17);
    await expect(again.getByRole('listitem').first()).toHaveText('Germany');

    // A photo opens full screen: just the picture and its title (no caption here, so its
    // country), nothing to edit; it steps through the album and closes back to it
    await again.getByRole('listitem').first().getByRole('button', { name: 'Open Photo' }).click();
    const viewer = page.getByRole('dialog', { name: 'Germany' });
    await expect(viewer.getByRole('img', { name: 'Germany' })).toBeVisible();
    await expect(viewer.getByRole('button', { name: /^(Edit|Delete|Download)/ })).toHaveCount(0);
    await expect(viewer.getByRole('combobox')).toHaveCount(0);
    await expect(viewer.getByRole('button', { name: 'Previous photo' })).toBeDisabled();
    const where = page.getByRole('status').filter({ hasText: /^Photo \d+ of \d+/ });
    await expect(where).toHaveText('Photo 1 of 17: Germany');
    await viewer.getByRole('button', { name: 'Next photo' }).click();
    await expect(where).toHaveText(/^Photo 2 of 17: /);
    await page.keyboard.press('ArrowLeft');
    await expect(where).toHaveText('Photo 1 of 17: Germany');
    await page.keyboard.press('Escape');
    await expect(viewer).toBeHidden();
    await expect(again).toBeVisible();
  });
});
