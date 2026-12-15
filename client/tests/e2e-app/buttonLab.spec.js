import { test, expect } from './fixtures.js';

// The button lab (dev server only, /dev/button-lab; 15 Dec 2026, the user's wish: "make a new
// test page with a bunch of different options"): the country ticket's buttons drawn several
// ways, numbered to be picked.
test.describe('The button lab', () => {
  test('numbers each design of both sets, never indexed, nothing running off a phone', { tag: '@phone' }, async ({ page }) => {
    const errors = [];
    page.on('pageerror', (error) => errors.push(String(error)));
    await page.goto('/dev/button-lab');
    await expect(page.getByRole('heading', { level: 1, name: 'Button lab' })).toBeVisible();
    await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'noindex,nofollow');
    const albums = page.locator('section[aria-labelledby="lab-albums"] [data-lab-design]');
    const actions = page.locator('section[aria-labelledby="lab-actions"] [data-lab-design]');
    await expect(albums).toHaveCount(8);
    await expect(actions).toHaveCount(8);
    await expect(albums.first().getByRole('heading', { level: 3 })).toHaveText('1. Pressed keys (now)');
    await expect(actions.last().getByRole('heading', { level: 3 })).toHaveText('8. One “More” button');

    // At a phone's width every sample stays inside its card
    await page.getByLabel('As wide as a phone').check();
    const spilling = await page.locator('[data-lab-design] .atlas-card').evaluateAll((cards) =>
      cards.filter((card) => card.scrollWidth > card.clientWidth + 1).map((card) => card.closest('[data-lab-design]').getAttribute('data-lab-design')),
    );
    // A sideways-scrolling design scrolls inside itself, never its card
    expect(spilling).toEqual([]);
    expect(errors).toEqual([]);
  });

  test('presses an album, and opens the “More” menu', async ({ page }) => {
    await page.goto('/dev/button-lab');
    const chips = page.locator('[data-lab-design="chips"]');
    const second = chips.getByRole('button', { name: /Vietnam 2015/ });
    await second.click();
    await expect(second).toHaveAttribute('aria-pressed', 'true');
    const more = page.locator('[data-lab-design="more"]');
    await more.getByRole('button', { name: /More/ }).click();
    await expect(more.getByRole('button', { name: /More/ })).toHaveAttribute('aria-expanded', 'true');
    await expect(more).toContainText('Send a postcard');
  });
});
