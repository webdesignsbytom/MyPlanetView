import { test, expect, goInApp, signOut } from './fixtures.js';

// The map page's "can't be opened" screen, a look for each reason it shows (9 Dec 2026, the
// user's wish: "try a different style on each"), each on a dev page of its own (dev server only,
// /dev/map-error/<reason>), which draws the map page's own screen. Mock mode is signed in.
const TEST_EMAIL = 'test@myplanetview.local';
const TEST_PASSWORD = '12345678';

// The screen's HTML without the server's words (mock mode's differ from the server's)
const screenWithoutMessage = (page) =>
  page.locator('main').evaluate((main) => main.outerHTML.replace(/(<p data-cant-open-message=""[^>]*>)[^<]*(<\/p>)/, '$1$2'));

async function openDraft(page, address, heading) {
  const errors = [];
  page.on('pageerror', (error) => errors.push(String(error)));
  await page.goto(address);
  await expect(page.getByRole('heading', { level: 1, name: heading })).toBeVisible();
  await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'noindex,nofollow');
  return errors;
}

// The departures board in its card's middle, its padding round its rows the same on every side,
// to a pixel, and the card on the screen (the user's reports: the board stuck out of a card too
// narrow for it, then stretched far wider than its rows)
async function expectBoardEven(page) {
  const room = await page.locator('[data-departures-board]').evaluate((board) => {
    const card = board.closest('[data-cant-open]').getBoundingClientRect();
    const outer = board.getBoundingClientRect();
    const rows = board.querySelector('[data-board-rows]').getBoundingClientRect();
    return {
      card: [outer.left - card.left, card.right - outer.right],
      board: [rows.top - outer.top, outer.right - rows.right, outer.bottom - rows.bottom, rows.left - outer.left],
      onScreen: card.left >= 0 && card.right <= document.documentElement.clientWidth,
    };
  });
  expect(Math.abs(room.card[0] - room.card[1])).toBeLessThanOrEqual(1);
  expect(Math.max(...room.board) - Math.min(...room.board)).toBeLessThanOrEqual(1);
  expect(room.onScreen).toBe(true);
}

test.describe('The map’s “can’t be opened” screen, a look per reason', () => {
  test('a map not found or not shared: the lost luggage tag, as the map page shows it, back to your own map', async ({ page }) => {
    // The real one: Jo's map, which the test user has no role on (switcher.spec.js)
    await page.goto('/maps/map-jo');
    await expect(page.getByRole('heading', { level: 1, name: 'Lost luggage' })).toBeVisible();
    const real = await screenWithoutMessage(page);

    const errors = await openDraft(page, '/dev/map-error/not-found', 'Lost luggage');
    await expect(page.locator('[data-cant-open-message]')).toHaveText("That map doesn't exist, or it hasn't been shared with you.");
    await expect(page.locator('[data-unclaimed-stamp]')).toHaveText('Unclaimed');
    // The tag's eyelet in the middle of its end, to a pixel (the user's report: it was off it)
    const eyelet = await page.locator('[data-tag-end]').evaluate((end) => {
      const strip = end.getBoundingClientRect();
      const hole = end.firstElementChild.getBoundingClientRect();
      return [hole.left + hole.width / 2 - (strip.left + strip.width / 2), hole.top + hole.height / 2 - (strip.top + strip.height / 2)];
    });
    expect(Math.abs(eyelet[0])).toBeLessThanOrEqual(1);
    expect(Math.abs(eyelet[1])).toBeLessThanOrEqual(1);
    expect(await screenWithoutMessage(page)).toBe(real);
    expect(errors).toEqual([]);

    await page.getByRole('link', { name: 'Go to your own map' }).click();
    await expect(page).toHaveURL(/\/map$/);
  });

  test('the session ended: the expired boarding pass, signing in again and coming back', async ({ page }) => {
    const errors = await openDraft(page, '/dev/map-error/session', 'Pass expired');
    await expect(page.getByText('You were signed out while this page was open.')).toBeVisible();
    await expect(page.locator('[data-expired-stamp]')).toHaveText('Expired');
    expect(errors).toEqual([]);

    // Still signed in as far as the server knows (another tab signed in again): the page loads
    // again, opening the map, instead of a sign-in page that would send you straight back
    await page.evaluate(() => {
      window.__beforeSignInAgain = true;
    });
    const reloaded = page.waitForEvent('load');
    await page.getByRole('button', { name: 'Sign in again' }).click();
    await reloaded;
    expect(await page.evaluate(() => window.__beforeSignInAgain === true)).toBe(false);
    await expect(page).toHaveURL(/\/dev\/map-error\/session$/);
    await expect(page.getByRole('heading', { level: 1, name: 'Pass expired' })).toBeVisible();

    // The session really ended (a page load would sign the mock in again: move within the app)
    await signOut(page);
    await goInApp(page, '/dev/map-error/session');
    await page.getByRole('button', { name: 'Sign in again' }).click();
    await expect(page).toHaveURL(/\/login$/);
    const form = page.getByRole('region', { name: 'Login form' });
    await form.getByLabel('Email', { exact: true }).fill(TEST_EMAIL);
    await form.getByLabel('Password', { exact: true }).fill(TEST_PASSWORD);
    await form.getByRole('button', { name: 'Sign in', exact: true }).click();
    await expect(page).toHaveURL(/\/dev\/map-error\/session$/);
  });

  test('no answer from the server: the departures board, and Try again loads the page again', async ({ page }) => {
    const errors = await openDraft(page, '/dev/map-error/offline', 'Flight delayed');
    await expect(page.getByText('We couldn’t reach the server.')).toBeVisible();
    await expect(page.locator('[data-board-row="yours"]')).toContainText('D');
    // The board in the card's middle, its padding the same on every side, the card on the screen;
    // a 320px phone too (narrower tiles there)
    await expectBoardEven(page);
    const size = page.viewportSize();
    await page.setViewportSize({ width: 320, height: 700 });
    await expectBoardEven(page);
    await page.setViewportSize(size);
    await expect(page.locator('[data-holding-plane]')).toHaveCount(0);
    await expect(page.getByRole('link', { name: 'Go to your own map' })).toBeVisible();
    expect(errors).toEqual([]);

    // A mark on this page's window, gone once the page has loaded again
    await page.evaluate(() => {
      window.__beforeTryAgain = true;
    });
    const reloaded = page.waitForEvent('load');
    await page.getByRole('button', { name: 'Try again' }).click();
    await reloaded;
    expect(await page.evaluate(() => window.__beforeTryAgain === true)).toBe(false);
    await expect(page.getByRole('heading', { level: 1, name: 'Flight delayed' })).toBeVisible();
  });
});
