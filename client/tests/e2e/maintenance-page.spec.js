import { test, expect } from '@playwright/test';

// The maintenance page in the look of the error screens (1 Jan 2027): "Grounded", the lit
// "Maintenance in progress" sign, and "Try again"

const MAINTENANCE = '/down-for-maintenance';

test.describe('Maintenance page', () => {
  test('says "Grounded" with the lit sign, no bar or footer, and "Try again" opens the home page', async ({ page }) => {
    await page.goto(MAINTENANCE);
    await expect(page.locator('h1')).toHaveText('Grounded');
    await expect(page.locator('[data-cabin-sign="maintenance"]')).toBeVisible();
    await expect(page.locator('[data-site-bar]')).toHaveCount(0);
    await expect(page.locator('footer')).toHaveCount(0);

    await page.getByRole('button', { name: 'Try again' }).click();
    await expect(page).toHaveURL((url) => url.pathname === '/');
  });

  test('fits a 320px phone: no sideways scroll, the pictogram over the words', async ({ page }) => {
    await page.setViewportSize({ width: 320, height: 700 });
    await page.goto(MAINTENANCE);
    await page.locator('[data-cabin-sign]').waitFor();
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    expect(overflow).toBe(0);
    const [box, words] = await page.locator('[data-sign-row] > span').all();
    const boxBottom = await box.evaluate((el) => el.getBoundingClientRect().bottom);
    const wordsTop = await words.evaluate((el) => el.getBoundingClientRect().top);
    expect(wordsTop).toBeGreaterThanOrEqual(boxBottom);
  });

  test('the sign stays lit in dark mode, on the cream card', async ({ page }) => {
    await page.emulateMedia({ colorScheme: 'dark' });
    await page.goto(MAINTENANCE);
    const sign = page.locator('[data-cabin-sign]');
    await sign.waitFor();
    const { background, words } = await sign.evaluate((el) => ({
      background: getComputedStyle(el).backgroundColor,
      words: getComputedStyle(el.querySelector('[data-sign-row] > span:last-child')).color,
    }));
    expect(words).not.toBe(background);
  });
});
