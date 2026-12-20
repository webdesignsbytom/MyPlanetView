// Lists set a size smaller than the words round them (20 Dec 2026, the user's wish: "Reduce the
// text size of these lists by 1"): the About page's privacy promises and Pricing's "What every plan
// includes"
import { test, expect } from './fixtures.js';

const fontSize = (locator) => locator.evaluate((element) => parseFloat(getComputedStyle(element).fontSize));

test.describe('Lists a size smaller', () => {
  test('About’s privacy promises are a size under the words above them', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/about');
    const section = page.locator('[data-about-privacy]');
    const points = section.locator('[data-about-privacy-points] li span');
    await points.first().scrollIntoViewIfNeeded();
    await expect(points.first()).toBeVisible();
    const intro = section.locator('p.max-w-prose');
    expect(await fontSize(intro)).toBe(18);
    expect(await fontSize(points.first())).toBe(16);
  });

  test('Pricing’s “every plan includes” list is a size under the page’s words', { tag: '@phone' }, async ({ page }) => {
    await page.goto('/pricing');
    const features = page.locator('[data-every-plan-features] li');
    await features.first().scrollIntoViewIfNeeded();
    await expect(features.first()).toBeVisible();
    expect(await fontSize(page.locator('[data-pricing-every-plan]'))).toBe(16);
    expect(await fontSize(features.first())).toBe(14);
  });
});
