import { test, expect, MOCK_STORE_KEY, SAM_MAP, SAM_SHARE_CODE, goInApp, mapReady, openMap, pressCountry, signOut } from './fixtures.js';

// Where sign-ups come from, and inviting the people who look at a shared map (docs/API.md "Where
// sign-ups come from"; 10 Dec 2026, job 3). The first page of a visit notes how it started
// (sessionStorage), and the sign-up sends it; a shared map or trip shows someone signed out
// "Make your own travel map, free", and after three countries, a minute or a slideshow's end, a
// card with the owner's free month. Mock mode signs the test user in on every page load, so a
// signed-out visit is made by signing out, then moving inside the app (goInApp).

const WORLD_TRIP_LINK = 'WRDT-RP9F-FA4X';
// Leaving the map waits on the dev server's queue of the map's idle preloads
const AFTER_THE_MAP = { timeout: 30_000 };

const visitSource = (page) => page.evaluate(() => sessionStorage.getItem('mpv:signupSource'));
const card = (page) => page.locator('aside[data-signup-invite]');

/** Sam's shared map, signed out. */
async function openSamsMapSignedOut(page) {
  await signOut(page);
  await goInApp(page, `/shared/${SAM_SHARE_CODE}`);
  await expect(page.getByRole('application', { name: `${SAM_MAP}: world map` })).toBeVisible(AFTER_THE_MAP);
  await mapReady(page);
}

/**
 * Escape on an open ticket: the ticket hears it once its heading has the focus, which comes just
 * after it shows (useMapPanel's effect), so a key pressed before then went nowhere on a busy
 * runner (12 Dec 2026)
 */
async function escapeFrom(page, ticket) {
  await expect.poll(() => ticket.evaluate((el) => el.contains(document.activeElement))).toBe(true);
  await page.keyboard.press('Escape');
}

/** Opens a country's ticket from the map, then closes it. */
async function openAndClose(page, code, name) {
  await pressCountry(page, code);
  const ticket = page.getByRole('dialog', { name });
  await expect(ticket).toBeVisible();
  await escapeFrom(page, ticket);
  await expect(ticket).toHaveCount(0);
}

test.describe('Where sign-ups come from', () => {
  test('a visit that starts on a share link is kept on the account it signs up', async ({ page }) => {
    await page.goto(`/shared/${SAM_SHARE_CODE}`);
    await expect(page.getByRole('application', { name: `${SAM_MAP}: world map` })).toBeVisible();
    expect(await visitSource(page)).toBe('shared-map');

    // Later pages never change it
    await signOut(page);
    expect(await visitSource(page)).toBe('shared-map');
    await goInApp(page, '/sign-up');
    await page.getByRole('textbox', { name: 'Username' }).fill('New Traveller');
    await page.getByRole('textbox', { name: 'Email' }).fill('new.traveller@example.test');
    await page.getByLabel('Password', { exact: true }).fill('Passport#2027');
    await page.getByLabel('Confirm Password', { exact: true }).fill('Passport#2027');
    await page.getByRole('checkbox', { name: /13 or over/ }).check();
    await page.getByRole('button', { name: 'Register your account' }).click();
    await expect(page).toHaveURL(/\/welcome$/);
    const store = await page.evaluate((key) => JSON.parse(localStorage.getItem(key)), MOCK_STORE_KEY);
    expect(store.users[0].signupSource).toBe('shared-map');
  });

  test('a shared trip’s link is noted as a trip once it opens', async ({ page }) => {
    await page.goto(`/shared/${WORLD_TRIP_LINK}`);
    await expect(page.getByRole('heading', { level: 1, name: 'A year off: around the world' })).toBeVisible();
    expect(await visitSource(page)).toBe('shared-trip');
  });
});

test.describe('Make your own map', () => {
  test('the tag is on a shared map for someone signed out, and not on your own map', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    await expect(page.locator('[data-make-your-own]')).toHaveCount(0);

    await openSamsMapSignedOut(page);
    const tag = page.getByRole('link', { name: 'Make your own travel map, free' });
    await expect(tag).toBeVisible();
    await expect(tag).toHaveAttribute('href', /^\/sign-up\?code=SAM[2-9A-Z]{4}&utm_source=shared&utm_medium=map$/);

    // At the top in the middle, under the map's banner where it shows (21 Dec 2026, the user's
    // report: on a phone it sat under the goal flag)
    const box = await page.locator('[data-make-your-own-tag]').boundingBox();
    const width = page.viewportSize().width;
    expect(Math.abs(box.x + box.width / 2 - width / 2)).toBeLessThanOrEqual(2);
    const banner = page.getByRole('region', { name: 'Map banner' });
    if (await banner.isVisible()) {
      const bannerBox = await banner.boundingBox();
      expect(box.y).toBeGreaterThanOrEqual(bannerBox.y + bannerBox.height);
      expect(box.y).toBeLessThan(bannerBox.y + bannerBox.height + 20);
    } else {
      expect(box.y).toBeLessThan(20);
    }

    // Its close stamp puts it away for the visit
    await page.getByRole('button', { name: 'Close: Make your own travel map, free' }).click();
    await expect(page.locator('[data-make-your-own]')).toHaveCount(0);
    await openAndClose(page, 'DZ', 'Algeria');
    await expect(page.locator('[data-make-your-own]')).toHaveCount(0);
  });

  test('a shared trip has the tag too, with its map owner’s code', async ({ page }) => {
    await signOut(page);
    await goInApp(page, `/shared/${WORLD_TRIP_LINK}`);
    await expect(page.getByRole('heading', { level: 1, name: 'A year off: around the world' })).toBeVisible(AFTER_THE_MAP);
    await expect(page.getByRole('link', { name: 'Make your own travel map, free' })).toHaveAttribute(
      'href',
      /^\/sign-up\?code=CHARLIE[2-9A-Z]{4}&utm_source=shared&utm_medium=trip$/,
    );
  });

  test('the card comes after three countries, never over a ticket, and “Not now” keeps it away', { tag: '@phone' }, async ({ page }) => {
    await openSamsMapSignedOut(page);
    await openAndClose(page, 'DZ', 'Algeria');
    await openAndClose(page, 'LY', 'Libya');
    await expect(card(page)).toHaveCount(0);

    // The third: due, but not over the open ticket
    await pressCountry(page, 'TD');
    const chad = page.getByRole('dialog', { name: 'Chad' });
    await expect(chad).toBeVisible();
    await expect(card(page)).toHaveCount(0);
    await escapeFrom(page, chad);

    await expect(card(page)).toBeVisible();
    await expect(card(page).getByRole('heading', { level: 2 })).toHaveText('Like Sam’s map?');
    await expect(card(page)).toContainText('Make your own: it’s free and takes a minute.');
    await expect(card(page)).toContainText('Sam gives you your first month of Business or First Class free.');
    // Closed with a cross at its top right, never a "Not now" button at its foot (21 Dec 2026,
    // the user's wish)
    const close = await card(page).getByRole('button', { name: 'Not now' }).boundingBox();
    const box = await card(page).boundingBox();
    expect(close.x + close.width).toBeGreaterThan(box.x + box.width - 30);
    expect(close.y).toBeLessThan(box.y + 30);
    await expect(card(page).getByRole('button')).toHaveCount(1);
    // Escape gave the map its focus back. After a press its keyboard hint stays away (15 Dec
    // 2026: no ring or hint after a click, utils/layout/pointerFocusRing.js); moving with the
    // keyboard brings it up at the foot, and the card stands above it, never over it
    const hint = page.locator('p[id]', { hasText: 'Drag, or use the arrow keys' }).first();
    await expect(hint).toHaveCSS('opacity', '0');
    await page.keyboard.press('Tab');
    await page.keyboard.press('Shift+Tab');
    await expect(page.getByRole('application', { name: `${SAM_MAP}: world map` })).toBeFocused();
    await expect(hint).toHaveCSS('opacity', '1');
    const hintBox = await hint.boundingBox();
    const cardBox = await card(page).boundingBox();
    expect(cardBox.y + cardBox.height).toBeLessThanOrEqual(hintBox.y);

    await card(page).getByRole('button', { name: 'Not now' }).click();
    await expect(card(page)).toHaveCount(0);
    // Not again this visit
    await openAndClose(page, 'NE', 'Niger');
    await expect(card(page)).toHaveCount(0);
  });

  test('“Make my map” carries the owner’s code to sign-up', async ({ page }) => {
    await openSamsMapSignedOut(page);
    await openAndClose(page, 'DZ', 'Algeria');
    await openAndClose(page, 'LY', 'Libya');
    await openAndClose(page, 'TD', 'Chad');
    await card(page).getByRole('link', { name: 'Make my map' }).click();

    await expect(page).toHaveURL(/\/sign-up\?code=SAM[2-9A-Z]{4}&utm_source=shared&utm_medium=map$/, AFTER_THE_MAP);
    const code = new URL(page.url()).searchParams.get('code');
    await expect(page.getByRole('textbox', { name: 'Promo code (optional)' })).toHaveValue(code);
    await expect(page.locator('#promoCode-status')).toHaveText(/^Sam invited you: your first month of Business or First Class is free\./);
  });
});
