import { test, expect, goInApp } from './fixtures.js';

// The app's error screen (components/utils/AppErrorScreen.jsx), drawn by the error boundary when
// a page can't be drawn: here, because its code didn't download (15 Dec 2026, the user's wish: the
// fun look of the map's "can't be opened" screens). The About page's code is held back, then let
// through again.
const ABOUT_CODE = '**/src/pages/about/**';

async function holdBackAbout(page) {
  const held = { back: true };
  await page.route(ABOUT_CODE, (route) => (held.back ? route.abort() : route.continue()));
  return held;
}

async function openHome(page) {
  await page.goto('/');
  await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
}

test.describe('The app’s error screen', () => {
  test('a page whose code didn’t download says "Turbulence" with the seat belt sign, and Reload brings the page', { tag: '@phone' }, async ({ page }) => {
    const held = await holdBackAbout(page);
    await openHome(page);
    await goInApp(page, '/about');

    const heading = page.getByRole('heading', { level: 1, name: 'Turbulence' });
    await expect(heading).toBeVisible();
    await expect(heading).toBeFocused();
    await expect(page.getByRole('main')).toHaveAccessibleDescription('Something went wrong, and this page couldn’t be drawn.');
    await expect(page.locator('[data-cabin-sign="turbulence"]')).toBeVisible();
    await expect(page.locator('[data-flight-path="bumpy"]')).toBeVisible();
    // The card on the screen, nothing past its sides
    const fits = await page.locator('[data-app-error]').evaluate((card) => {
      const box = card.getBoundingClientRect();
      return box.left >= 0 && box.right <= document.documentElement.clientWidth && card.scrollWidth <= card.clientWidth;
    });
    expect(fits).toBe(true);
    // In the middle of the screen on phones too (20 Dec 2026, the user's report: it sat at the top)
    const room = await page.locator('[data-app-error]').evaluate((card) => {
      const box = card.getBoundingClientRect();
      const main = card.closest('main').getBoundingClientRect();
      return { above: box.top - main.top, below: main.bottom - box.bottom };
    });
    expect(Math.abs(room.above - room.below)).toBeLessThanOrEqual(2);
    await expect(page.getByRole('link', { name: 'Back to the home page' })).toHaveAttribute('href', '/');

    held.back = false;
    await page.getByRole('button', { name: 'Reload the page' }).click();
    await expect(page.getByRole('heading', { level: 1, name: 'About us' })).toBeVisible();
  });

  test('offline it says "Airplane mode", and opens the page by itself once back online', async ({ page, context }) => {
    const held = await holdBackAbout(page);
    await openHome(page);
    await context.setOffline(true);
    await goInApp(page, '/about');

    await expect(page.getByRole('heading', { level: 1, name: 'Airplane mode' })).toBeVisible();
    await expect(page.getByRole('main')).toHaveAccessibleDescription('You’re offline, and this page needs a connection.');
    await expect(page.locator('[data-cabin-sign="offline"]')).toBeVisible();
    await expect(page.locator('[data-flight-path="calm"]')).toBeVisible();

    held.back = false;
    await context.setOffline(false);
    await expect(page.getByRole('heading', { level: 1, name: 'About us' })).toBeVisible();
  });

  // 31 Dec 2026, the audit's OPS-2: a tab left open on an older build reloads once when a page's
  // code is gone after a new build is uploaded. A built site's Vite says so with
  // `vite:preloadError`; the dev server never does, so the test sends it.
  test('a tab on an older build reloads itself once when a page’s code is gone', async ({ page }) => {
    await openHome(page);
    await page.evaluate(() => {
      window.__beforeReload = true;
    });
    await Promise.all([
      page.waitForEvent('load'),
      page.evaluate(() => {
        setTimeout(() => window.dispatchEvent(new Event('vite:preloadError')), 0);
      }),
    ]);
    await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
    // A fresh page, and the mark that stops a second reload within a minute (the unit tests check it)
    expect(await page.evaluate(() => window.__beforeReload)).toBeUndefined();
    expect(Number(await page.evaluate(() => sessionStorage.getItem('mpv:staleBuildReloadAt')))).toBeGreaterThan(0);
  });
});
