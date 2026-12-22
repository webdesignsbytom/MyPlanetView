import { test, expect, openMap, openSettings, mapReady } from './fixtures.js';
import { MAP_SETTINGS_STORAGE_KEY } from '../../src/utils/map/mapSettings.js';
import { LOOK_BACK_SHOWN_KEY } from '../../src/utils/recap/lookBacks.js';

// The looks back at a year of travel (8 Dec 2026, the user's wish: "New year pop up. Review of
// your last years travel and stats. With a optional slide show. Same thing for users
// birthdays.... and both will need a toggle for on and off"): in January, last year's; on your
// birthday and the six days after, the year since the last one. Once a year each, one a visit,
// each with its switch in Settings. The test user, Charlie, was born on 14 January 1990; the
// seeded map's 2025 is France and Italy, 4 photos. Every other test starts as if this visit's
// had shown (fixtures.js `lookBacks`).
test.use({ lookBacks: true });

const NEW_YEAR = new Date('2026-01-05T12:00:00');
const BIRTHDAY_WEEK = new Date('2026-01-16T12:00:00');

const dialog = (page) => page.getByRole('dialog', { name: 'Your year in travel' });
// It opens once the map's loading screen has lifted and its code is in: on the dev server, with
// the share card's drawing, that can take a while
const OPENS = { timeout: 30_000 };
const settingOf = (page, key) => page.evaluate(([storage, name]) => JSON.parse(localStorage.getItem(storage) || '{}')[name] ?? null, [MAP_SETTINGS_STORAGE_KEY, key]);
// A new visit: the look back already shown this one forgotten
const newVisit = async (page) => {
  await page.evaluate((key) => sessionStorage.removeItem(key), LOOK_BACK_SHOWN_KEY);
  await page.reload();
  await mapReady(page);
};

test('in January the map opens on last year, with its slideshow, once a year', { tag: '@phone' }, async ({ page }) => {
  await page.clock.setFixedTime(NEW_YEAR);
  await openMap(page);
  const recap = dialog(page);
  await expect(recap).toBeVisible(OPENS);
  await expect(recap.getByText('Happy New Year!')).toBeVisible();
  await expect(recap.getByRole('heading', { name: '2025' })).toBeVisible();
  await expect(recap.getByText('Here’s your 2025 in travel on')).toBeVisible();
  await expect.poll(() => settingOf(page, 'newYearReviewShown')).toBe(2026);

  // The year's photos as a slideshow, over the slides, opening on the year's card
  await recap.getByRole('button', { name: 'Play the slideshow' }).click();
  const show = page.getByRole('dialog', { name: 'Slideshow: 2025 in travel' });
  await expect(show).toBeVisible();
  await expect(show.locator('[data-slide-kind="intro"]')).toContainText('2025 in travel');
  await show.getByRole('button', { name: 'Close the slideshow' }).click();
  await expect(show).toBeHidden();
  await expect(recap.getByRole('heading', { name: '2025' })).toBeVisible();

  // The slides as the statistics' recap: on to the share card
  await recap.getByRole('button', { name: 'Next' }).click();
  await expect(recap.getByRole('heading', { name: '2 countries' })).toBeVisible();
  await recap.getByRole('button', { name: 'Close' }).click();
  await expect(recap).toBeHidden();

  // Not again this year, a new visit or not
  await newVisit(page);
  await expect(dialog(page)).toHaveCount(0);
});

test('on a birthday the map opens on the year since the last one', async ({ page }) => {
  // This January's look back already seen, as if on the 5th
  await page.addInitScript((key) => {
    const saved = JSON.parse(localStorage.getItem(key) || '{}') || {};
    localStorage.setItem(key, JSON.stringify({ ...saved, newYearReviewShown: 2026 }));
  }, MAP_SETTINGS_STORAGE_KEY);
  await page.clock.setFixedTime(BIRTHDAY_WEEK);
  await openMap(page);
  const recap = dialog(page);
  await expect(recap.getByRole('heading', { name: 'Happy birthday, Charlie!' })).toBeVisible(OPENS);
  await expect(recap.getByText(/You’re 36! Here’s your year since your last birthday on/)).toBeVisible();
  await expect(recap.getByText('Since your last birthday', { exact: true })).toBeVisible();
  await expect(recap.getByRole('group', { name: 'Year' })).toHaveCount(0);
  await expect(recap.locator('[data-look-back="birthday"]')).toHaveCount(1);
  await expect.poll(() => settingOf(page, 'birthdayReviewShown')).toBe(2026);

  await recap.getByRole('button', { name: 'Play the slideshow' }).click();
  const show = page.getByRole('dialog', { name: 'Slideshow: Your year at 35' });
  await expect(show.locator('[data-slide-kind="intro"]')).toContainText('Your year at 35');
  await show.getByRole('button', { name: 'Close the slideshow' }).click();

  // Its share card is the year at 35
  // The slide's own label: no "1 of 6" to see since 22 Dec 2026 (the user's wish)
  const slides = recap.locator('[aria-roledescription="slide"]');
  await expect(slides).toHaveAttribute('aria-label', /^1 of \d+$/);
  const total = Number((await slides.getAttribute('aria-label')).split(' of ')[1]);
  for (let step = 1; step < total; step += 1) await recap.getByRole('button', { name: 'Next' }).click();
  await expect(recap.getByRole('heading', { name: 'Share your year' })).toBeAttached();
  await expect(recap.locator('img[data-share-card]')).toHaveAttribute('alt', /^Your share card: My year at 35, /);
});

test('each has its switch in Settings', async ({ page }) => {
  await page.clock.setFixedTime(BIRTHDAY_WEEK);
  await openMap(page);
  // January's comes first; the birthday's would be the next visit's
  await expect(dialog(page).getByText('Happy New Year!')).toBeVisible(OPENS);
  await dialog(page).getByRole('button', { name: 'Close' }).click();
  await expect(dialog(page)).toHaveCount(0);

  const { settings, part: preferences } = await openSettings(page, 'Preferences');
  const lookingBack = preferences.getByRole('group', { name: 'Looking back' });
  await expect(lookingBack.getByRole('switch', { name: 'Your last year of travel, at New Year' })).toBeChecked();
  const birthdays = lookingBack.getByRole('switch', { name: 'Your year of travel, on your birthday' });
  await expect(birthdays).toBeChecked();
  await lookingBack.getByText('Your year of travel, on your birthday', { exact: true }).click();
  await expect(birthdays).not.toBeChecked();
  await settings.getByRole('button', { name: 'Close Settings' }).click();
  await expect.poll(() => settingOf(page, 'showBirthdayReview')).toBe(false);

  // A new visit in the birthday's week: nothing opens
  await newVisit(page);
  await expect(dialog(page)).toHaveCount(0);
});
