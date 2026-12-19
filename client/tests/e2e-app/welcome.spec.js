import { test, expect, expectMapOpen, HOME_MAP, openMap } from './fixtures.js';
import { MAP_SETTINGS_STORAGE_KEY } from '../../src/utils/map/mapSettings.js';
import { WELCOME_SHOWN_KEY } from '../../src/utils/map/welcome.js';

// The welcome (19 Dec 2026, the user's wish and picture: "a welcome panel that shows up after the
// map loads for the first time for new people … in our double border style and using our passport
// design"): once per account, first of the map's first-load dialogs. The other tests start as if
// it had shown (fixtures.js `welcome`); the tips come after it here.
test.use({ welcome: true, mapTips: true });

const welcome = (page) => page.getByRole('dialog', { name: 'Welcome to My Planet View' });
const tips = (page) => page.getByRole('dialog', { name: 'Tips', exact: true });

test('a new person’s map opens with the welcome, their own passport on it, once, then the tips', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const dialog = welcome(page);
  await expect(dialog).toBeVisible();
  await expect(tips(page)).toHaveCount(0);

  // The atlas card's double gold edge, the user's words and the map's own passport: the test
  // user pays for Business, so a navy cover, with the map's name on it
  await expect(dialog).toHaveAttribute('data-atlas-card', '');
  await expect(dialog).toContainText('Your travels. Your memories. Your world.');
  const passport = dialog.locator('[data-welcome-passport]');
  await expect(passport).toHaveAttribute('data-welcome-passport', 'REGULAR');
  await expect(passport.locator('[data-cover]')).toContainText(HOME_MAP);
  await expect(passport.locator('[data-cover]')).toContainText('Business Class');

  // On the screen whole, nothing running off its sides; on a phone the passport over the words,
  // on a wide screen beside them
  const view = page.viewportSize();
  const card = await dialog.boundingBox();
  expect(card.x).toBeGreaterThanOrEqual(0);
  expect(card.x + card.width).toBeLessThanOrEqual(view.width);
  const body = dialog.locator('[data-modal-body]');
  expect(await body.evaluate((el) => el.scrollWidth <= el.clientWidth)).toBe(true);
  const cover = await passport.boundingBox();
  const heading = await dialog.getByRole('heading', { name: 'Welcome to My Planet View' }).boundingBox();
  if (view.width < 640) expect(cover.y + cover.height).toBeLessThanOrEqual(heading.y + 1);
  else expect(cover.x + cover.width).toBeLessThanOrEqual(heading.x + 1);

  // "Start exploring" closes it, and the tips follow
  await dialog.getByRole('button', { name: 'Start exploring' }).click();
  await expect(dialog).toHaveCount(0);
  await expect(tips(page)).toBeVisible();
  // Its close stamp (Escape pressed as it appeared was lost on CI's phone, 19 Dec 2026)
  await tips(page).getByRole('button', { name: /^Close/ }).first().click();
  await expect(tips(page)).toHaveCount(0);

  // Once for good: a new visit (this tab's note gone) doesn't show it again
  await page.evaluate((key) => sessionStorage.removeItem(key), WELCOME_SHOWN_KEY);
  await openMap(page);
  await expectMapOpen(page, HOME_MAP);
  await expect(welcome(page)).toHaveCount(0);
});

test('an account the map asked “Where have you been?” before the welcome was made isn’t welcomed', async ({ page }) => {
  await page.addInitScript((key) => {
    const saved = JSON.parse(localStorage.getItem(key) || '{}') || {};
    localStorage.setItem(key, JSON.stringify({ ...saved, countriesAsked: true }));
  }, MAP_SETTINGS_STORAGE_KEY);
  await openMap(page);
  await expect(tips(page)).toBeVisible();
  await expect(welcome(page)).toHaveCount(0);
});
