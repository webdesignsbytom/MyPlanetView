import { test, expect, openMap, openTool, toolbar, HOME_MAP } from './fixtures.js';
import { MAP_SETTINGS_STORAGE_KEY } from '../../src/utils/map/mapSettings.js';
import { FULL_BUSINESS_URL } from '../../src/utils/constants/constants.js';

// "Your year in travel" (docs/API.md "Year in travel"; 21 Nov 2026, the user's wish): a year
// of the map as slides, ending on its share card. The seeded map's 2025: France and Italy
// (Italy new), 4 photos, 4 stamps, "Paris again" and the "Italian summer" trip, and a moment.

const dialog = (page) => page.getByRole('dialog', { name: 'Your year in travel' });
// Which slide shows: its own label (no "1 of 6" to see since 22 Dec 2026, the user's wish)
const slideAt = (recap) => recap.locator('[aria-roledescription="slide"]');
// The years are little tickets, not a dropdown (the same day, the user's wish)
const yearTickets = (recap) => recap.getByRole('group', { name: 'Year' });
const pickYear = (recap, year) => yearTickets(recap).getByRole('button', { name: String(year), exact: true }).click();

// 29 Dec 2026, the user's wish: "these two need to be made full screen on phones like we did with the others"
test('on a phone it fills the screen, held either way', { tag: '@phone' }, async ({ page }) => {
  // On the computer's run too, in a phone-sized window
  if (test.info().project.name !== 'phone') await page.setViewportSize({ width: 412, height: 839 });
  await openMap(page);
  const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  await stats.getByRole('button', { name: 'Year of Travel' }).click();
  const recap = dialog(page);
  const coversScreen = () =>
    expect(async () => {
      const view = page.viewportSize();
      const box = await recap.boundingBox();
      for (const [got, want] of [[box.x, 0], [box.y, 0], [box.width, view.width], [box.height, view.height]]) expect(Math.abs(got - want)).toBeLessThan(1.5);
    }).toPass();
  await coversScreen();
  expect(await recap.evaluate((el) => getComputedStyle(el).borderTopLeftRadius)).toBe('0px');
  await page.setViewportSize({ width: 863, height: 360 });
  await coversScreen();
});

test('the statistics open any year’s recap, slide by slide, to its share card', async ({ page }) => {
  await openMap(page);
  const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  await stats.getByRole('button', { name: 'Year of Travel' }).click();
  const recap = dialog(page);
  await expect(recap).toBeVisible();

  await pickYear(recap, 2025);
  await expect(recap.getByRole('heading', { name: '2025' })).toBeVisible();
  await expect(slideAt(recap)).toHaveAttribute('aria-label', '1 of 7');
  await expect(recap.getByText('1 of 7')).toHaveCount(0);
  // The cover (22 Dec 2026, the user's pick): a photo of the year behind it, the map's name with
  // no quotes, and the six slides to come, each a button
  await expect(recap.locator('img[data-recap-cover-photo]')).toBeVisible();
  await expect(recap.getByText(/^Here’s 2025 on [^“”]+, in six slides\.$/)).toBeVisible();
  const coming = recap.getByRole('region', { name: 'Coming up' }).getByRole('button');
  await expect(coming).toHaveCount(6);
  await expect(coming.first()).toContainText('The places');
  await expect(coming.first()).toContainText('2 countries on 1 continent');

  await recap.getByRole('button', { name: 'Next' }).click();
  await expect(recap.getByRole('heading', { name: '2 countries' })).toBeFocused();
  await expect(recap.getByText('New this year: Italy.')).toBeVisible();

  // The arrow keys move too
  await page.keyboard.press('ArrowRight');
  await expect(recap.getByRole('heading', { name: '4 photos' })).toBeVisible();
  await expect(recap.getByRole('list', { name: 'A photo from each country' }).getByRole('listitem')).toHaveCount(2);
  // Its "Play the slideshow": on a wide screen at the top right, level with the middle of the title
  // and its line; on a phone in the middle under them (22 Dec 2026, the user's wishes)
  const play = await recap.getByRole('button', { name: 'Play the slideshow' }).boundingBox();
  const photosSlide = await slideAt(recap).boundingBox();
  const photosHead = await recap.locator('[data-recap-slide-head]').boundingBox();
  if (page.viewportSize().width >= 768) {
    expect(play.x).toBeGreaterThanOrEqual(photosHead.x + photosHead.width);
    expect(Math.abs(play.y + play.height / 2 - (photosHead.y + photosHead.height / 2))).toBeLessThan(2);
    expect(photosSlide.x + photosSlide.width - (play.x + play.width)).toBeLessThan(40);
  } else {
    expect(Math.abs(play.x + play.width / 2 - (photosSlide.x + photosSlide.width / 2))).toBeLessThan(2);
    expect(play.y).toBeGreaterThan(photosHead.y + photosHead.height);
  }

  await recap.getByRole('button', { name: 'Next' }).click();
  await expect(recap.getByRole('heading', { name: '4 landmarks stamped' })).toBeVisible();
  // The lists are slim tickets, a stamp or a route on the stub (22 Dec 2026, the user's wish)
  const stamped = recap.getByRole('list', { name: 'Landmarks stamped' }).getByRole('listitem');
  await expect(stamped).toHaveCount(4);
  await expect(stamped.first()).toHaveClass(/stub-ticket-slim/);
  await expect(recap.getByRole('heading', { name: '4 landmarks stamped' })).toHaveCSS('text-align', 'center');
  // An icon for the kind of place on each stub, not a passport stamp
  await expect(stamped.first()).toHaveAttribute('data-recap-stamp-icon', /^[a-z]+$/);
  await expect(stamped.first().locator('svg')).toBeVisible();
  await recap.getByRole('button', { name: 'Next' }).click();
  await expect(recap.getByRole('heading', { name: '2 trips and 1 moment' })).toBeVisible();
  const trips = recap.getByRole('list', { name: 'Trips' }).getByRole('listitem');
  await expect(trips).toHaveCount(2);
  await expect(trips.first()).toHaveClass(/stub-ticket-slim/);
  // Its moment a ticket too, and its title in the middle (22 Dec 2026, the user's wishes)
  const moments = recap.getByRole('list', { name: 'Moments' }).getByRole('listitem');
  await expect(moments).toHaveCount(1);
  await expect(moments.first()).toHaveClass(/stub-ticket-slim/);
  await expect(moments.first()).toHaveAttribute('data-recap-moment', /^[A-Z_]+$/);
  await expect(recap.getByText(/on the map’s timeline/)).toHaveCount(0);
  await expect(recap.getByRole('heading', { name: '2 trips and 1 moment' })).toHaveCSS('text-align', 'center');
  await expect(recap.getByText('Paris again')).toBeVisible();
  await expect(recap.getByText('Italian summer')).toBeVisible();

  // The year in numbers (22 Dec 2026, the user's wish: "a stats page with your yearly travel stats")
  await recap.getByRole('button', { name: 'Next' }).click();
  await expect(recap.getByRole('heading', { name: '2025 in numbers' })).toBeFocused();
  const numbers = recap.getByRole('list', { name: 'Your year in numbers' }).getByRole('listitem');
  await expect(numbers.first()).toHaveText('2 countries');
  await expect(recap.locator('[data-recap-stat="photos"]')).toHaveText('4 photos');
  await expect(recap.locator('[data-recap-stat="stamps"]')).toHaveText('4 landmarks stamped');
  await expect(recap.locator('[data-recap-stat="days"]')).toHaveText(/^\d+ days? travelling$/);
  await expect(numbers.first()).toHaveClass(/stub-ticket-slim/);
  // The flight log's too (the same day: "airports stamps, flights taken, distance travelled"):
  // Dublin to Paris, London to Rome and Pisa to London
  await expect(recap.locator('[data-recap-stat="flights"]')).toHaveText('3 flights taken');
  await expect(recap.locator('[data-recap-stat="airports"]')).toHaveText('6 airport stamps');
  await expect(recap.locator('[data-recap-stat="airlines"]')).toHaveText('3 airlines');
  await expect(recap.locator('[data-recap-stat="distance"]')).toHaveText(/^[\d,]+ (km|miles) travelled/);

  await recap.getByRole('button', { name: 'Next' }).click();
  // Its heading is for screen readers only (22 Dec 2026, the user's wish)
  await expect(recap.getByRole('heading', { name: 'Share your 2025' })).toBeAttached();
  await expect(recap.locator('img[data-share-card]')).toHaveAttribute('alt', 'Your share card: 2025 in travel, 2 countries, 1 new country, 4 photos');
  // The map: the whole world, or France and Italy close up (24 Nov 2026, the user's wish)
  const picture = recap.locator('img[data-share-card]');
  await expect(recap.getByRole('radio', { name: 'Whole world' })).toBeChecked();
  await expect(picture).toHaveAttribute('data-map-view', 'world');
  const before = await picture.getAttribute('src');
  await recap.getByText('Close up', { exact: true }).click();
  await expect(recap.getByRole('radio', { name: 'Close up' })).toBeChecked();
  await expect(picture).toHaveAttribute('data-map-view', 'crop');
  await expect(picture).not.toHaveAttribute('src', before);

  await recap.getByRole('button', { name: 'Back' }).click();
  await expect(slideAt(recap)).toHaveAttribute('aria-label', '6 of 7');
  await recap.getByRole('button', { name: 'Next' }).click();
  await recap.getByRole('button', { name: 'Done' }).click();
  await expect(recap).toBeHidden();
});

test('the cover’s “Coming up” goes straight to a slide', async ({ page }) => {
  await openMap(page);
  const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  await stats.getByRole('button', { name: 'Year of Travel' }).click();
  const recap = dialog(page);
  await pickYear(recap, 2025);
  await expect(recap.locator('img[data-recap-cover-photo]')).toBeVisible();
  const before = await recap.boundingBox();
  await recap.getByRole('region', { name: 'Coming up' }).getByRole('button', { name: /^The stamps/ }).click();
  await expect(recap.getByRole('heading', { name: '4 landmarks stamped' })).toBeFocused();
  await expect(slideAt(recap)).toHaveAttribute('aria-label', '4 of 7');
  // A shorter slide never shrinks the dialog (22 Dec 2026, the user's wish: "it should stay the same size")
  const after = await recap.boundingBox();
  expect(after.height).toBeGreaterThanOrEqual(before.height - 1);
});

// 10 Dec 2026, job 7: the year as stories, a tall picture for each slide
// 22 Dec 2026, the user's wish: no words over the share card, Share and Save side by side, and on
// a wide screen the picture and its shape on the left, the rest on the right
test('the share slide: no words over it, Share and Save side by side, the picture on the left of a wide screen', { tag: '@phone' }, async ({ page }) => {
  // A share sheet, so there are both buttons
  await page.addInitScript(() => {
    Object.defineProperty(Navigator.prototype, 'canShare', { value: () => true, configurable: true });
    Object.defineProperty(Navigator.prototype, 'share', { value: async () => {}, configurable: true });
  });
  await openMap(page);
  const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  await stats.getByRole('button', { name: 'Year of Travel' }).click();
  const recap = dialog(page);
  await pickYear(recap, 2025);
  await expect(slideAt(recap)).toHaveAttribute('aria-label', '1 of 7');
  for (let i = 0; i < 6; i += 1) await recap.getByRole('button', { name: 'Next' }).click();
  await expect(slideAt(recap)).toHaveAttribute('aria-label', '7 of 7');
  await expect(recap.getByRole('heading', { name: 'Share your 2025' })).toHaveClass('sr-only');
  await expect(recap.getByText(/Instagram, WhatsApp/)).toHaveCount(0);
  await expect(recap.locator('img[data-share-card]')).toBeVisible();

  const buttons = recap.locator('[data-share-actions] button');
  // "Save" with its icon, like the stories' Save (the same day, the user's wish)
  await expect(buttons).toHaveText(['Share', 'Save']);
  await expect(buttons.nth(1)).toHaveAccessibleName('Save picture');
  await expect(buttons.nth(1).locator('svg')).toBeVisible();
  const share = await buttons.nth(0).boundingBox();
  const save = await buttons.nth(1).boundingBox();
  expect(Math.abs(share.y - save.y)).toBeLessThan(1);
  expect(Math.abs(share.height - save.height)).toBeLessThan(1);
  expect(save.x).toBeGreaterThanOrEqual(share.x + share.width);

  const picture = await recap.locator('[data-share-frame]').boundingBox();
  const shapes = await recap.locator('[data-card-format-choice]').boundingBox();
  const choice = await recap.locator('[data-recap-map-choice]').boundingBox();
  const words = await recap.getByLabel('Words to go with it').boundingBox();
  if (page.viewportSize().width >= 768) {
    // The map's choice, the words and the buttons to the right of the picture and Post/Story
    for (const part of [choice, words, share]) expect(part.x).toBeGreaterThan(Math.max(picture.x + picture.width, shapes.x + shapes.width));
    expect(choice.y).toBeLessThan(picture.y + picture.height / 2);
    // The picture fills its room ("lets fill the space available"): its whole height or width,
    // and the column has no room left under Post and Story
    const slot = recap.locator('[data-share-slot]');
    const frame = recap.locator('[data-share-frame]');
    await expect
      .poll(async () => {
        const [room, box] = [await slot.boundingBox(), await frame.boundingBox()];
        return Math.min(Math.abs(room.height - box.height), Math.abs(room.width - box.width));
      })
      .toBeLessThan(1.5);
    const side = await recap.locator('[data-share-side]').boundingBox();
    expect(Math.abs(shapes.y + shapes.height - (side.y + side.height))).toBeLessThan(2);
    // Before any stories, the slide still reaches the bottom of the dialog's stage (kept as tall
    // as the tallest slide so far), Post and Story at its foot, nothing empty under them
    const whole = await recap.locator('[data-recap-share-slide]').boundingBox();
    const slide = await slideAt(recap).boundingBox();
    const stage = await recap.locator('[data-recap-stage]').boundingBox();
    expect(Math.abs(slide.y + slide.height - (stage.y + stage.height))).toBeLessThan(2);
    expect(Math.abs(shapes.y + shapes.height - (whole.y + whole.height))).toBeLessThan(2);
  } else {
    // One column: the picture as wide as it ("full width on phones"), Post/Story, then the rest
    const side = await recap.locator('[data-share-side]').boundingBox();
    expect(Math.abs(picture.width - side.width)).toBeLessThan(2);
    expect(choice.y).toBeGreaterThanOrEqual(shapes.y + shapes.height);
    expect(words.y).toBeGreaterThan(choice.y);
    expect(share.y).toBeGreaterThan(words.y);
  }
  // Nothing wider than the dialog
  const frame = await recap.boundingBox();
  expect(save.x + save.width).toBeLessThanOrEqual(frame.x + frame.width);
});

// 23 Dec 2026, the user's wishes: the site's address goes with the picture ("Just the sites url not
// theirs"), and "a button like share my map url", which opens the map's own sharing
test('the shared picture takes the site’s address with its words, and “Share my map’s link” opens the map’s sharing', { tag: '@phone' }, async ({ page }) => {
  // A share sheet that keeps what it was handed
  await page.addInitScript(() => {
    Object.defineProperty(Navigator.prototype, 'canShare', { value: () => true, configurable: true });
    Object.defineProperty(Navigator.prototype, 'share', {
      value: async (data) => {
        window.__sharedWords = data.text;
      },
      configurable: true,
    });
  });
  await openMap(page);
  const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  await stats.getByRole('button', { name: 'Year of Travel' }).click();
  const recap = dialog(page);
  await pickYear(recap, 2025);
  await expect(slideAt(recap)).toHaveAttribute('aria-label', '1 of 7');
  for (let i = 0; i < 6; i += 1) await recap.getByRole('button', { name: 'Next' }).click();
  await expect(slideAt(recap)).toHaveAttribute('aria-label', '7 of 7');

  // The words box has the person's words alone; the address is added as it's shared
  const words = recap.getByLabel('Words to go with it');
  await expect(words).toHaveValue('My 2025 in travel: 2 countries.');
  const share = recap.locator('[data-share-actions] button').nth(0);
  await expect(share).toBeEnabled();
  await share.click();
  await expect.poll(() => page.evaluate(() => window.__sharedWords)).toBe(`My 2025 in travel: 2 countries.\n${FULL_BUSINESS_URL}`);
  await expect(words).toHaveValue('My 2025 in travel: 2 countries.');

  // Under Share and Save, above the stories
  const link = recap.getByRole('button', { name: 'Share my map’s link' });
  await expect(link).toBeVisible();
  const save = await recap.locator('[data-share-actions] button').nth(1).boundingBox();
  const make = await recap.getByRole('button', { name: 'Make my stories' }).boundingBox();
  const box = await link.boundingBox();
  expect(box.y).toBeGreaterThanOrEqual(save.y + save.height);
  expect(make.y).toBeGreaterThan(box.y + box.height);
  // It closes the year and opens the map's own sharing, where its link is turned on
  await link.click();
  await expect(recap).toHaveCount(0);
  await expect(page.getByRole('dialog', { name: `Share ${HOME_MAP}` })).toBeVisible();
});

test('the share slide makes the year as stories, one 1080 × 1920 picture a slide, and saves them', async ({ page }) => {
  await openMap(page);
  const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  await stats.getByRole('button', { name: 'Year of Travel' }).click();
  const recap = dialog(page);
  await pickYear(recap, 2025);
  await expect(slideAt(recap)).toHaveAttribute('aria-label', '1 of 7');
  for (let i = 0; i < 6; i += 1) await recap.getByRole('button', { name: 'Next' }).click();
  // Its heading is for screen readers only (22 Dec 2026, the user's wish)
  await expect(recap.getByRole('heading', { name: 'Share your 2025' })).toBeAttached();

  const stories = recap.locator('[data-recap-stories]');
  await expect(stories).toHaveAttribute('data-recap-stories', 'idle');
  // 24 Dec 2026, the user's wish: on the share cards' ticket, Navy, Cream or Admit one
  const ticket = stories.locator('[data-ticket-look-choice]');
  await expect(ticket).toHaveAttribute('data-ticket-look-choice', 'navy');
  await ticket.locator('[data-ticket-look-option="cream"]').click();
  await expect(ticket).toHaveAttribute('data-ticket-look-choice', 'cream');
  await recap.getByRole('button', { name: 'Make my stories' }).click();
  await expect(stories).toHaveAttribute('data-recap-stories', 'ready', { timeout: 30_000 });
  const pictures = recap.getByRole('list', { name: 'Your stories' }).locator('img[data-recap-story]');
  await expect(pictures).toHaveCount(6);
  // Another ticket draws them again
  const cover = await pictures.first().getAttribute('src');
  await ticket.locator('[data-ticket-look-option="window"]').click();
  await expect(pictures.first()).not.toHaveAttribute('src', cover, { timeout: 30_000 });
  await expect(pictures).toHaveCount(6);
  await expect(pictures.first()).toHaveAttribute('alt', 'Story 1 of 6: the cover');
  expect(await pictures.evaluateAll((imgs) => imgs.map((img) => img.dataset.recapStory))).toEqual(['cover', 'places', 'photos', 'stamps', 'trips', 'share']);
  await expect
    .poll(() => pictures.evaluateAll((imgs) => imgs.map((img) => (img.complete ? `${img.naturalWidth}×${img.naturalHeight}` : '')).join(' ')))
    .toBe(Array(6).fill('1080×1920').join(' '));

  // Saved one after another
  const names = [];
  page.on('download', (download) => names.push(download.suggestedFilename()));
  const save = recap.getByRole('button', { name: 'Save your stories' });
  await expect(save).toHaveText('Save');
  await expect(save.locator('svg')).toBeVisible();
  await save.click();
  // Said to screen readers only, no words under the buttons
  await expect(recap.locator('[data-recap-stories-note]')).toHaveText('Saved 6 pictures to your downloads.');
  await expect(recap.locator('[data-recap-stories-note]')).toHaveClass('sr-only');
  await expect.poll(() => names.length).toBe(6);
  expect(names).toEqual([1, 2, 3, 4, 5, 6].map((n) => `my-planet-view-2025-story-${n}.png`));
});

test('a year with nothing says so, and offers the years that have something', async ({ page }) => {
  // In June 2020 the recap opens on 2020, which the seeded map has nothing in (the demo couple
  // stayed home between Paris in 2019 and Lisbon in 2021)
  await page.clock.setFixedTime(new Date('2020-06-01T12:00:00'));
  await openMap(page);
  const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  await stats.getByRole('button', { name: 'Year of Travel' }).click();
  const recap = dialog(page);
  await expect(recap.getByText(/Nothing on “.+” for 2020 yet\. .* Choose another year above\./)).toBeVisible();
  await expect(recap.getByRole('button', { name: 'Next' })).toHaveCount(0);
  const years = yearTickets(recap);
  await expect(years.getByRole('button', { name: '2025', exact: true })).toHaveCount(1);
  await expect(years.getByRole('button', { name: '2017', exact: true })).toHaveCount(0);
  // A year up to next year's (2021 then): Paris in spring, 2019
  await pickYear(recap, 2019);
  await expect(recap.getByRole('heading', { name: '2019' })).toBeVisible();
  await expect(years.getByRole('button', { name: '2019', exact: true })).toHaveAttribute('aria-pressed', 'true');
});

// The years' tickets: one row scrolling sideways on a wide screen, two rows scrolling down on a phone
test('on a wide screen the years are one row of tickets', async ({ page }) => {
  test.skip(page.viewportSize().width <= 760, 'wide screens only');
  await openMap(page);
  const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  await stats.getByRole('button', { name: 'Year of Travel' }).click();
  const recap = dialog(page);
  const tickets = yearTickets(recap).locator('[data-recap-year]');
  await expect(tickets.nth(1)).toBeVisible();
  const tops = await tickets.evaluateAll((all) => [...new Set(all.map((ticket) => ticket.offsetTop))]);
  expect(tops).toHaveLength(1);
  // Only the row scrolls, never the dialog (the user's report: "just the row of tickets should
  // scroll not the whole container"): the row and the slide stay inside the dialog, and nothing in
  // the dialog is wider than it
  const [row, box, slide] = await Promise.all([
    yearTickets(recap).locator('[data-recap-years]').boundingBox(),
    recap.boundingBox(),
    slideAt(recap).boundingBox(),
  ]);
  expect(row.x + row.width).toBeLessThanOrEqual(box.x + box.width);
  expect(slide.x + slide.width).toBeLessThanOrEqual(box.x + box.width);
  expect(await recap.evaluate((el) => [el, ...el.querySelectorAll('*')].filter((node) => !node.closest('[data-recap-years]') && node.scrollWidth > node.clientWidth + 1 && getComputedStyle(node).overflowX !== 'visible').length)).toBe(0);

  // No scrollbar on the row, but arrows (the same day, the user's wish): none when it fits; at its
  // start, the back one hidden; pressing on, the row moves and the back one shows
  const strip = yearTickets(recap).locator('[data-recap-years]');
  expect(await strip.evaluate((el) => getComputedStyle(el).scrollbarWidth)).toBe('none');
  const overflows = await strip.evaluate((el) => el.scrollWidth > el.clientWidth + 1);
  const back = recap.getByRole('button', { name: 'Newer years' });
  const more = recap.getByRole('button', { name: 'Older years' });
  if (!overflows) {
    await expect(recap.locator('[data-recap-years-arrow]')).toHaveCount(0);
    return;
  }
  await expect(back).toBeHidden();
  await more.click();
  await expect.poll(() => strip.evaluate((el) => el.scrollLeft)).toBeGreaterThan(0);
  await expect(back).toBeVisible();
});

test('on a wide screen, years that overflow the row get arrows, each hidden at its end', async ({ page }) => {
  test.skip(page.viewportSize().width <= 760, 'wide screens only');
  // A narrow window, so the seeded map's years overflow the one row
  await page.setViewportSize({ width: 800, height: 760 });
  await openMap(page);
  const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  await stats.getByRole('button', { name: 'Year of Travel' }).click();
  const recap = dialog(page);
  const row = yearTickets(recap).locator('[data-recap-years]');
  await expect(row.locator('[data-recap-year]').nth(2)).toBeVisible();
  test.skip(!(await row.evaluate((el) => el.scrollWidth > el.clientWidth + 1)), 'the seeded years fit');
  const back = recap.getByRole('button', { name: 'Newer years' });
  const more = recap.getByRole('button', { name: 'Older years' });
  await expect(back).toBeHidden();
  await expect(more).toBeVisible();
  // Pressed until the row's end: then the forward arrow hides
  for (let i = 0; i < 10 && (await more.isVisible()); i += 1) {
    await more.click();
    await page.waitForTimeout(400);
  }
  await expect(more).toBeHidden();
  await expect(back).toBeVisible();
  await expect.poll(() => row.evaluate((el) => Math.abs(el.scrollWidth - el.clientWidth - el.scrollLeft) <= 1)).toBe(true);
});

test('on a phone the years are two rows of tickets that scroll down', { tag: '@phone' }, async ({ page }) => {
  test.skip(page.viewportSize().width > 760, 'phone only');
  await openMap(page);
  const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  await stats.getByRole('button', { name: 'Year of Travel' }).click();
  const box = yearTickets(dialog(page)).locator('[data-recap-years]');
  await expect(box.locator('[data-recap-year]').nth(1)).toBeVisible();
  const { rows, shown, height, ticket, full } = await box.evaluate((el) => {
    const all = [...el.querySelectorAll('[data-recap-year]')];
    const tops = [...new Set(all.map((t) => t.offsetTop))];
    return { rows: tops.length, shown: tops.filter((top) => top < el.clientHeight).length, height: el.clientHeight, ticket: all[0].offsetHeight, full: el.scrollHeight };
  });
  // Never more than two rows in view; any more are scrolled to
  expect(shown).toBeLessThanOrEqual(2);
  expect(height).toBeLessThan(ticket * 3);
  if (rows > 2) expect(full).toBeGreaterThan(height);
});

// 22 Dec 2026, the user's wish: on a phone "these ones dont need to have all this empty space":
// each slide its own height, not the cover's
test('on a phone each slide is its own height, with nothing empty under it', { tag: '@phone' }, async ({ page }) => {
  test.skip(page.viewportSize().width > 760, 'phone only');
  await openMap(page);
  const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  await stats.getByRole('button', { name: 'Year of Travel' }).click();
  const recap = dialog(page);
  await pickYear(recap, 2025);
  await expect(recap.locator('img[data-recap-cover-photo]')).toBeVisible();
  const cover = await slideAt(recap).boundingBox();
  // The cover, taller than a phone, scrolls all the way: the body's room under Back and Next as
  // on the short slides (22 Dec 2026, the user's wish: "i cant scroll down all the way")
  const scrolled = await recap.locator('[data-modal-body]').evaluate((body) => {
    body.scrollTop = body.scrollHeight;
    const back = [...body.querySelectorAll('button')].find((button) => button.textContent.trim() === 'Back');
    return { room: body.getBoundingClientRect().bottom - back.getBoundingClientRect().bottom, padding: parseFloat(getComputedStyle(body).paddingBottom) };
  });
  expect(scrolled.room).toBeGreaterThanOrEqual(scrolled.padding - 1);
  // The slide's own height: its padding and edge round its words, nothing more
  const roomUnder = async () => {
    const slide = await slideAt(recap).boundingBox();
    const words = await slideAt(recap).locator(':scope > *').last().boundingBox();
    return slide.y + slide.height - (words.y + words.height);
  };
  for (const [steps, name] of [
    [3, '4 landmarks stamped'],
    [1, '2 trips and 1 moment'],
  ]) {
    for (let i = 0; i < steps; i += 1) await recap.getByRole('button', { name: 'Next' }).click();
    await expect(recap.getByRole('heading', { name })).toBeFocused();
    const slide = await slideAt(recap).boundingBox();
    expect(slide.height).toBeLessThan(cover.height);
    expect(await roomUnder()).toBeLessThan(24);
  }
  // Back and Next at the dialog's bottom however short the slide (22 Dec 2026, the user's wish:
  // "can we still fix the next and back buttons to the bottom")
  const body = await recap.locator('[data-modal-body]').boundingBox();
  const back = await recap.getByRole('button', { name: 'Back' }).boundingBox();
  expect(body.y + body.height - (back.y + back.height)).toBeLessThan(32);
  expect(back.y - (await slideAt(recap).boundingBox()).y).toBeGreaterThan((await slideAt(recap).boundingBox()).height + 40);
  // The share slide too: nothing under "Make my stories"
  // The year in numbers its own height too, then the share slide: nothing under "Make my stories"
  await recap.getByRole('button', { name: 'Next' }).click();
  await expect(recap.getByRole('heading', { name: '2025 in numbers' })).toBeFocused();
  expect(await roomUnder()).toBeLessThan(24);
  await recap.getByRole('button', { name: 'Next' }).click();
  await expect(recap.getByRole('button', { name: 'Make my stories' })).toBeVisible();
  const slide = await slideAt(recap).boundingBox();
  const make = await recap.getByRole('button', { name: 'Make my stories' }).boundingBox();
  expect(slide.y + slide.height - (make.y + make.height)).toBeLessThan(60);
  // "Make my stories" runs the container's whole width, as Share and Save above it (23 Dec 2026)
  const actions = await recap.locator('[data-share-actions]').boundingBox();
  expect(Math.abs(make.x - actions.x)).toBeLessThanOrEqual(1);
  expect(Math.abs(make.width - actions.width)).toBeLessThanOrEqual(1);
});

// Audit 2 (22 Dec 2026), D1: WCAG 2.2's 24 px target size; it's a button on the map
test('the tag’s “See your year” is 24 px tall at least', async ({ page }) => {
  await page.clock.setFixedTime(new Date('2025-12-10T12:00:00'));
  await openMap(page);
  const see = page.locator('[data-recap-tag]').getByRole('button', { name: 'See your year' });
  await expect(see).toBeVisible();
  expect((await see.boundingBox()).height).toBeGreaterThanOrEqual(24);
});

test('in December a tag on the map offers the year, and closes for the visit', async ({ page }) => {
  await page.clock.setFixedTime(new Date('2025-12-10T12:00:00'));
  await openMap(page);
  const tag = page.locator('[data-recap-tag]');
  await expect(tag).toContainText('Your 2025 in travel is ready.');
  // Its passport stamp (Italy, new that year) and the year's new stamps and photos (22 Dec 2026, the user's pick)
  await expect(tag.locator('[data-recap-tag-stamp="IT"]')).toBeVisible();
  await expect(tag).toContainText('5 new stamps, 4 photos');
  await tag.getByRole('button', { name: 'See your year' }).click();
  await expect(dialog(page).getByRole('heading', { name: '2025' })).toBeVisible();
  await dialog(page).getByRole('button', { name: 'Close' }).click();

  await tag.getByRole('button', { name: 'Close: your 2025 in travel' }).click();
  await expect(tag).toHaveCount(0);
  await page.reload();
  await expect(page.getByRole('application', { name: /: world map$/ })).toBeVisible();
  await expect(page.locator('[data-recap-tag]')).toHaveCount(0);
});

// 14 Dec 2026, the user's report: on a phone with no goal flag, an empty row as tall as the Menu
// stamp held the tag down "for no reason". The notes' column now stops short of the Menu stamp
test.describe('on a phone the tag sits at the top left, level with the Menu stamp', () => {
  const boxes = async (page) => {
    const [tag, menu] = await Promise.all([
      page.locator('[data-recap-tag]').boundingBox(),
      toolbar(page).getByRole('button', { name: 'Menu', exact: true }).boundingBox(),
    ]);
    // Never under the Menu stamp
    expect(tag.x + tag.width).toBeLessThan(menu.x);
    return { tag, menu };
  };

  test('with no goal flag, the tag takes the top row', { tag: '@phone' }, async ({ page }) => {
    test.skip(page.viewportSize().width > 760, 'phone only');
    await page.addInitScript((key) => {
      const saved = JSON.parse(localStorage.getItem(key) || '{}') || {};
      localStorage.setItem(key, JSON.stringify({ ...saved, showGoalTag: false }));
    }, MAP_SETTINGS_STORAGE_KEY);
    await page.clock.setFixedTime(new Date('2025-12-10T12:00:00'));
    await openMap(page);
    await expect(page.locator('[data-recap-tag]')).toContainText('Your 2025 in travel is ready.');
    await expect(page.getByRole('button', { name: 'Next goal' })).toHaveCount(0);
    const { tag, menu } = await boxes(page);
    // The column's top, 0.75rem down, as the Menu stamp's (its tilted ring stands a little proud)
    expect(Math.abs(tag.y - 12)).toBeLessThan(2);
    expect(tag.y).toBeLessThan(menu.y + menu.height / 2);
    expect(Math.abs(tag.x - 12)).toBeLessThan(2);
  });

  // 19 Dec 2026, the user's wish: the note is "supposed to be in the top left over the top of the
  // flag icon": it takes the flag's place, and the flag is back once the notes are closed
  test('with a goal flag, the tag takes the flag’s place and the flag comes back once it’s closed', { tag: '@phone' }, async ({ page }) => {
    test.skip(page.viewportSize().width > 760, 'phone only');
    await page.clock.setFixedTime(new Date('2025-12-10T12:00:00'));
    await openMap(page);
    const recap = page.locator('[data-recap-tag]');
    await expect(recap).toContainText('Your 2025 in travel is ready.');
    const flag = page.getByRole('button', { name: 'Next goal', exact: true });
    // The flag is there, stepped aside while the note shows
    await expect(page.getByRole('button', { name: 'Next goal', exact: true, includeHidden: true })).toBeAttached();
    await expect(flag).toBeHidden();
    const { tag } = await boxes(page);
    expect(Math.abs(tag.y - 12)).toBeLessThan(2);
    expect(Math.abs(tag.x - 12)).toBeLessThan(2);

    await recap.getByRole('button', { name: 'Close: your 2025 in travel' }).click();
    await expect(recap).toHaveCount(0);
    await expect(flag).toBeVisible();
    const back = await flag.boundingBox();
    expect(Math.abs(back.y - 12)).toBeLessThan(3);
    expect(Math.abs(back.x - 12)).toBeLessThan(3);
  });
});
