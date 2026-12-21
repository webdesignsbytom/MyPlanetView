import { test, expect, openMap, openTool, toolbar } from './fixtures.js';
import { MAP_SETTINGS_STORAGE_KEY } from '../../src/utils/map/mapSettings.js';

// "Your year in travel" (docs/API.md "Year in travel"; 21 Nov 2026, the user's wish): a year
// of the map as slides, ending on its share card. The seeded map's 2025: France and Italy
// (Italy new), 4 photos, 4 stamps, "Paris again" and the "Italian summer" trip, and a moment.

const dialog = (page) => page.getByRole('dialog', { name: 'Your year in travel' });
// Which slide shows: its own label (no "1 of 6" to see since 22 Dec 2026, the user's wish)
const slideAt = (recap) => recap.locator('[aria-roledescription="slide"]');

test('the statistics open any year’s recap, slide by slide, to its share card', async ({ page }) => {
  await openMap(page);
  const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  await stats.getByRole('button', { name: 'Year of Travel' }).click();
  const recap = dialog(page);
  await expect(recap).toBeVisible();

  await recap.getByRole('combobox', { name: 'Year' }).selectOption('2025');
  await expect(recap.getByRole('heading', { name: '2025' })).toBeVisible();
  await expect(slideAt(recap)).toHaveAttribute('aria-label', '1 of 6');
  await expect(recap.getByText('1 of 6')).toHaveCount(0);
  // The cover (22 Dec 2026, the user's pick): a photo of the year behind it, the map's name with
  // no quotes, and the five slides to come, each a button
  await expect(recap.locator('img[data-recap-cover-photo]')).toBeVisible();
  await expect(recap.getByText(/^Here’s 2025 on [^“”]+, in five slides\.$/)).toBeVisible();
  const coming = recap.getByRole('region', { name: 'Coming up' }).getByRole('button');
  await expect(coming).toHaveCount(5);
  await expect(coming.first()).toContainText('The places');
  await expect(coming.first()).toContainText('2 countries on 1 continent');

  await recap.getByRole('button', { name: 'Next' }).click();
  await expect(recap.getByRole('heading', { name: '2 countries' })).toBeFocused();
  await expect(recap.getByText('New this year: Italy.')).toBeVisible();

  // The arrow keys move too
  await page.keyboard.press('ArrowRight');
  await expect(recap.getByRole('heading', { name: '4 photos' })).toBeVisible();
  await expect(recap.getByRole('list', { name: 'A photo from each country' }).getByRole('listitem')).toHaveCount(2);

  await recap.getByRole('button', { name: 'Next' }).click();
  await expect(recap.getByRole('heading', { name: '4 landmarks stamped' })).toBeVisible();
  await recap.getByRole('button', { name: 'Next' }).click();
  await expect(recap.getByRole('heading', { name: '2 trips and 1 moment' })).toBeVisible();
  await expect(recap.getByText('Paris again')).toBeVisible();
  await expect(recap.getByText('Italian summer')).toBeVisible();

  await recap.getByRole('button', { name: 'Next' }).click();
  await expect(recap.getByRole('heading', { name: 'Share your 2025' })).toBeVisible();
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
  await expect(slideAt(recap)).toHaveAttribute('aria-label', '5 of 6');
  await recap.getByRole('button', { name: 'Next' }).click();
  await recap.getByRole('button', { name: 'Done' }).click();
  await expect(recap).toBeHidden();
});

test('the cover’s “Coming up” goes straight to a slide', async ({ page }) => {
  await openMap(page);
  const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  await stats.getByRole('button', { name: 'Year of Travel' }).click();
  const recap = dialog(page);
  await recap.getByRole('combobox', { name: 'Year' }).selectOption('2025');
  await recap.getByRole('region', { name: 'Coming up' }).getByRole('button', { name: /^The stamps/ }).click();
  await expect(recap.getByRole('heading', { name: '4 landmarks stamped' })).toBeFocused();
  await expect(slideAt(recap)).toHaveAttribute('aria-label', '4 of 6');
});

// 10 Dec 2026, job 7: the year as stories, a tall picture for each slide
test('the share slide makes the year as stories, one 1080 × 1920 picture a slide, and saves them', async ({ page }) => {
  await openMap(page);
  const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  await stats.getByRole('button', { name: 'Year of Travel' }).click();
  const recap = dialog(page);
  await recap.getByRole('combobox', { name: 'Year' }).selectOption('2025');
  await expect(slideAt(recap)).toHaveAttribute('aria-label', '1 of 6');
  for (let i = 0; i < 5; i += 1) await recap.getByRole('button', { name: 'Next' }).click();
  await expect(recap.getByRole('heading', { name: 'Share your 2025' })).toBeVisible();

  const stories = recap.locator('[data-recap-stories]');
  await expect(stories).toHaveAttribute('data-recap-stories', 'idle');
  await recap.getByRole('button', { name: 'Make my stories' }).click();
  await expect(stories).toHaveAttribute('data-recap-stories', 'ready', { timeout: 30_000 });
  const pictures = recap.getByRole('list', { name: 'Your stories' }).locator('img[data-recap-story]');
  await expect(pictures).toHaveCount(6);
  await expect(pictures.first()).toHaveAttribute('alt', 'Story 1 of 6: the cover');
  expect(await pictures.evaluateAll((imgs) => imgs.map((img) => img.dataset.recapStory))).toEqual(['cover', 'places', 'photos', 'stamps', 'trips', 'share']);
  await expect
    .poll(() => pictures.evaluateAll((imgs) => imgs.map((img) => (img.complete ? `${img.naturalWidth}×${img.naturalHeight}` : '')).join(' ')))
    .toBe(Array(6).fill('1080×1920').join(' '));

  // Saved one after another
  const names = [];
  page.on('download', (download) => names.push(download.suggestedFilename()));
  await recap.getByRole('button', { name: 'Save them' }).click();
  await expect(recap.getByText('Saved 6 pictures to your downloads.')).toBeVisible();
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
  const years = recap.getByRole('combobox', { name: 'Year' });
  await expect(years.locator('option[value="2025"]')).toHaveCount(1);
  await expect(years.locator('option[value="2017"]')).toHaveCount(0);
  // A year up to next year's (2021 then): Paris in spring, 2019
  await years.selectOption('2019');
  await expect(recap.getByRole('heading', { name: '2019' })).toBeVisible();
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
