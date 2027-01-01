import { test, expect } from '@playwright/test';

// The dialogs keep Tab inside (1 Jan 2027, the browser test run's finding 47: Tab from the share
// dialog's last control went out through the map page behind, as the trap counted the controls in
// its folded-up rows). The share dialog needs an account; the credits page's photo viewer, signed
// out, has the same trap (hooks/useModalA11y.js), so this checks it in a real browser with the
// real stylesheet: no control it can show is skipped, and Tab goes round from the last to the first.

const holdsFocus = (dialog) => dialog.evaluate((el) => el.contains(document.activeElement));

test.describe('A dialog’s Tab trap', () => {
  test('the credits photo viewer keeps Tab inside, round from its last control to its first and back', async ({ page }) => {
    await page.goto('/credits/festivals');
    await page.locator('[data-credit-card] a[href^="/credits/festivals/"]').first().click();
    await expect(page).toHaveURL(/\/credits\/festivals\/[a-z-]+$/);

    const opener = page.locator('[data-credit] [data-credit-open]').first();
    await opener.click();
    const dialog = page.locator('[data-credit-viewer]');
    await expect(dialog).toBeVisible();
    const close = dialog.getByRole('button', { name: 'Close the photo' });
    await expect(close).toBeFocused();

    // Every stop it shows, the close stamp first: Tab walks them all without leaving
    const stops = await dialog.locator('a[href]:visible, button:visible').count();
    expect(stops).toBeGreaterThan(0);
    for (let i = 1; i < stops; i += 1) {
      await page.keyboard.press('Tab');
      expect(await holdsFocus(dialog)).toBe(true);
      await expect(close).not.toBeFocused();
    }
    // From the last, round to the close stamp
    await page.keyboard.press('Tab');
    await expect(close).toBeFocused();
    // And Shift+Tab from the first, round to the last
    await page.keyboard.press('Shift+Tab');
    expect(await holdsFocus(dialog)).toBe(true);
    if (stops > 1) await expect(close).not.toBeFocused();

    // Escape closes it, the focus back on the photo's button
    await page.keyboard.press('Escape');
    await expect(dialog).toHaveCount(0);
    await expect(opener).toBeFocused();
  });
});
