import { test, expect, openMap, openSettings, openTool, toolbar } from './fixtures.js';

// The map's keyboard shortcuts (13 Dec 2026, the user's idea; utils/map/mapShortcuts.js): single
// keys, no Ctrl, while nothing is being typed and no dialog is open. ? lists them, and so does
// Settings' Help, which can turn them off; the FAQ has the same table. Wide screens: a phone has no
// keyboard.

const album = (page) => page.getByRole('dialog', { name: 'Photo album', exact: true });
const tab = (page) => page.locator('[data-menus-tab]');
const worldMap = (page) => page.getByRole('application', { name: /: world map$/ });

test('G opens the photo album and closes it again; H hides the menus and brings them back', async ({ page }) => {
  await openMap(page);
  await page.keyboard.press('g');
  await expect(album(page)).toBeVisible();
  await page.keyboard.press('g');
  await expect(album(page)).toHaveCount(0);

  await page.keyboard.press('h');
  await expect(tab(page)).toHaveAttribute('aria-label', 'Show the menus');
  await expect(toolbar(page)).not.toBeInViewport();
  await page.keyboard.press('h');
  await expect(tab(page)).toHaveAttribute('aria-label', 'Hide the menus');
  await expect(toolbar(page)).toBeInViewport();

  // S opens the statistics, and another key swaps it for its own panel
  await page.keyboard.press('s');
  await expect(page.getByRole('dialog', { name: 'Travel statistics', exact: true })).toBeVisible();
  await page.keyboard.press('l');
  await expect(page.getByRole('dialog', { name: 'Countries', exact: true })).toBeVisible();
  await expect(page.getByRole('dialog', { name: 'Travel statistics', exact: true })).toHaveCount(0);
});

test('/ opens "Go to a country": a code or a name, then Enter, opens its ticket', async ({ page }) => {
  await openMap(page);
  await page.keyboard.press('/');
  const goTo = page.getByRole('dialog', { name: 'Go to a country' });
  const box = goTo.getByRole('combobox', { name: 'Country or its code' });
  await expect(box).toBeFocused();
  // The key that opened it isn't typed into the box
  await expect(box).toHaveValue('');
  await page.keyboard.type('fr');
  await expect(goTo.locator('[data-go-to-option]').first()).toHaveAttribute('data-go-to-option', 'FR');
  await page.keyboard.press('Enter');
  await expect(page.getByRole('dialog', { name: 'France' })).toBeVisible();
  await expect(goTo).toHaveCount(0);

  // A name, and the arrow keys through the places it could be
  await page.getByRole('dialog', { name: 'France' }).getByRole('button', { name: /^Close/ }).first().click();
  await page.keyboard.press('/');
  await page.keyboard.type('ital');
  await expect(goTo.locator('[data-go-to-option]').first()).toHaveAttribute('data-go-to-option', 'IT');
  await page.keyboard.press('ArrowDown');
  await expect(goTo.locator('[data-go-to-option="IT"]')).toHaveAttribute('aria-selected', 'true');
  await page.keyboard.press('Enter');
  await expect(page.getByRole('dialog', { name: 'Italy' })).toBeVisible();

  // Nothing by that name says so, and keeps the box open
  await page.getByRole('dialog', { name: 'Italy' }).getByRole('button', { name: /^Close/ }).first().click();
  await page.keyboard.press('/');
  await page.keyboard.type('Atlantis');
  await page.keyboard.press('Enter');
  await expect(goTo.getByRole('alert')).toHaveText('No country by that name or code.');
  await page.keyboard.press('Escape');
  await expect(goTo).toHaveCount(0);
});

test('? lists them, and the toolbar’s stamps say their key; keys do nothing while a dialog is open', async ({ page }) => {
  await openMap(page);
  const stamp = toolbar(page).getByRole('button', { name: 'Photo album', exact: true });
  await expect(stamp).toHaveAttribute('aria-keyshortcuts', 'G');
  await expect(stamp).toHaveAttribute('title', 'Photo album (G)');
  await expect(tab(page)).toHaveAttribute('aria-keyshortcuts', 'H');

  await page.keyboard.press('?');
  const list = page.getByRole('dialog', { name: 'Keyboard shortcuts' });
  await expect(list.locator('[data-shortcut="photos"]')).toContainText('G');
  await expect(list.locator('[data-shortcut="photos"]')).toContainText('Photo album');
  await expect(list.locator('[data-shortcut="goTo"]')).toContainText('/');
  // Signed in, with a browser that goes full screen: every key is listed
  await expect(list.locator('[data-shortcut="switcher"]')).toHaveCount(1);
  await expect(list.locator('[data-shortcut="fullscreen"]')).toHaveCount(1);

  // A dialog keeps the keys: G doesn't open the album behind it
  await page.keyboard.press('g');
  await expect(album(page)).toHaveCount(0);
  await page.keyboard.press('Escape');
  await expect(list).toHaveCount(0);
});

test('typing in a box sends no shortcut', async ({ page }) => {
  await openMap(page);
  const countries = await openTool(page, 'Country list', 'Countries');
  const search = countries.getByLabel('Search countries, special places and regions');
  await search.click();
  await page.keyboard.type('gh');
  await expect(search).toHaveValue('gh');
  await expect(album(page)).toHaveCount(0);
  await expect(tab(page)).toHaveAttribute('aria-label', 'Hide the menus');
  await expect(countries).toBeVisible();
});

test('the arrows, + and − move the map with the focus nowhere in particular', async ({ page }) => {
  await openMap(page);
  const map = worldMap(page);
  const before = await map.getAttribute('viewBox');
  await page.keyboard.press('Equal');
  // The map takes the focus and the key, as if it had been focused already
  await expect(map).toBeFocused();
  await expect.poll(() => map.getAttribute('viewBox')).not.toBe(before);
  const zoomed = await map.getAttribute('viewBox');
  await page.keyboard.press('ArrowRight');
  await expect.poll(() => map.getAttribute('viewBox')).not.toBe(zoomed);
  // 0: the whole world again
  await page.keyboard.press('0');
  await expect.poll(() => map.getAttribute('viewBox')).toBe(before);
});

test('Settings lists them and turns them off', async ({ page }) => {
  await openMap(page);
  // In Settings' Preferences, Help (18 Dec 2026, the user's redesign of Settings)
  const { settings } = await openSettings(page, 'Preferences');
  const keys = settings.getByRole('switch', { name: 'Keyboard shortcuts' });
  await expect(keys).toBeChecked();

  // Help's "Keyboard shortcuts" opens the list over Settings
  await settings.getByRole('button', { name: 'Keyboard shortcuts', exact: true }).click();
  const list = page.getByRole('dialog', { name: 'Keyboard shortcuts' });
  await expect(list.locator('[data-shortcuts-table]')).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(list).toHaveCount(0);
  await expect(settings).toBeVisible();

  // Off: no key does anything, the stamps say none, and Help's button goes
  await settings.locator('label[for="setting-keyboardShortcuts"][data-switch]').click();
  await expect(keys).not.toBeChecked();
  await expect(settings.getByRole('button', { name: 'Keyboard shortcuts', exact: true })).toHaveCount(0);
  await settings.getByRole('button', { name: 'Close Settings' }).click();
  const stamp = toolbar(page).getByRole('button', { name: 'Photo album', exact: true });
  await expect(stamp).not.toHaveAttribute('aria-keyshortcuts');
  await expect(stamp).toHaveAttribute('title', 'Photo album');
  await page.keyboard.press('g');
  await page.keyboard.press('/');
  await expect(page.getByRole('dialog', { name: 'Go to a country' })).toHaveCount(0);
  await expect(album(page)).toHaveCount(0);

  // On again
  const { settings: again } = await openSettings(page, 'Preferences');
  await again.locator('label[for="setting-keyboardShortcuts"][data-switch]').click();
  await expect(again.getByRole('switch', { name: 'Keyboard shortcuts' })).toBeChecked();
  await again.getByRole('button', { name: 'Close Settings' }).click();
  await page.keyboard.press('g');
  await expect(album(page)).toBeVisible();
});

test('the FAQ lists them in a table', async ({ page }) => {
  await page.goto('/faq#faq-keyboard-shortcuts');
  const question = page.locator('#faq-keyboard-shortcuts-question');
  await expect(question).toHaveAttribute('aria-expanded', 'true');
  const table = page.locator('#faq-keyboard-shortcuts [data-shortcuts-table]');
  await expect(table).toBeVisible();
  await expect(table.locator('[data-shortcut="photos"]')).toContainText('Photo album');
  await expect(table.locator('[data-shortcut="move"]')).toContainText('Move the map');
});
