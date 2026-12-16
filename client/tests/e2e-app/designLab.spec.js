import { test, expect } from './fixtures.js';

// The design lab (dev server only, /dev/design-lab; 15 Dec 2026, the user's wish: "make a new
// test page with a bunch of different options"; the button lab until 16 Dec 2026): the country
// ticket's buttons drawn several ways, numbered to be picked, every loading look, and the bucket
// list's numbers card.
test.describe('The design lab', () => {
  test('numbers each design of both sets, never indexed, nothing running off a phone', { tag: '@phone' }, async ({ page }) => {
    const errors = [];
    page.on('pageerror', (error) => errors.push(String(error)));
    await page.goto('/dev/design-lab');
    await expect(page.getByRole('heading', { level: 1, name: 'Design lab' })).toBeVisible();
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
    await page.goto('/dev/design-lab');
    const chips = page.locator('[data-lab-design="chips"]');
    const second = chips.getByRole('button', { name: /Vietnam 2015/ });
    await second.click();
    await expect(second).toHaveAttribute('aria-pressed', 'true');
    const more = page.locator('[data-lab-design="more"]');
    await more.getByRole('button', { name: /More/ }).click();
    await expect(more.getByRole('button', { name: /More/ })).toHaveAttribute('aria-expanded', 'true');
    await expect(more).toContainText('Send a postcard');
  });

  // 16 Dec 2026, the user's wish: every loading look at the foot of the page, each running on a
  // loop, with where it's used
  test('the loading section draws every loading look, each running on a loop', async ({ page }) => {
    const errors = [];
    page.on('pageerror', (error) => errors.push(String(error)));
    await page.goto('/dev/design-lab');
    const loaders = page.locator('section[aria-labelledby="lab-loaders"] [data-lab-loader]');
    await expect(loaders).toHaveCount(9);
    await expect(loaders.first().getByRole('heading', { level: 3 })).toHaveText('1. The map’s loading screen');
    for (let i = 0; i < 9; i++) expect(await loaders.nth(i).locator('[data-lab-used-on] li').count()).toBeGreaterThan(0);

    // The map's screen keeps pressing stamps, then starts a new load
    const map = page.locator('[data-lab-loader="map"]');
    await map.scrollIntoViewIfNeeded();
    const stamps = map.locator('[data-loading-stamps] > *');
    const pressed = await stamps.count();
    await expect.poll(() => stamps.count()).toBeGreaterThan(pressed);

    // The bars fill
    const video = page.locator('[data-lab-loader="video"] [role="progressbar"]');
    const first = Number(await video.getAttribute('aria-valuenow'));
    await expect.poll(async () => Number(await video.getAttribute('aria-valuenow'))).not.toBe(first);

    await expect(map.locator('[data-lab-map-loading]')).toHaveAttribute('data-lab-map-loading', '1', { timeout: 20_000 });
    expect(errors).toEqual([]);
  });

  // 16 Dec 2026, the user's wish: "change the name from button lab to design lab"
  test('its old address opens it under its new name', async ({ page }) => {
    await page.goto('/dev/button-lab');
    await expect(page).toHaveURL(/\/dev\/design-lab$/);
    await expect(page.getByRole('heading', { level: 1, name: 'Design lab' })).toBeVisible();
    await expect(page).toHaveTitle(/Design Lab/);
  });

  // 16 Dec 2026, the user's wish: "add all those design options to a new section"
  test('the bucket list’s numbers card, sixteen ways on the page’s cream, nothing running off its cream', { tag: '@phone' }, async ({ page }) => {
    const errors = [];
    page.on('pageerror', (error) => errors.push(String(error)));
    await page.goto('/dev/design-lab');
    const section = page.locator('section[aria-labelledby="lab-cards"]');
    await expect(section.getByRole('heading', { level: 2 })).toHaveText('The bucket list’s numbers card');
    const cards = section.locator('[data-lab-card]');
    await expect(cards).toHaveCount(16);
    await expect(cards.first().getByRole('heading', { level: 3 })).toHaveText('1. Stamps and a flight path');
    await expect(cards.nth(3).getByRole('heading', { level: 3 })).toHaveText('4. Tickets on the page (now)');
    await expect(cards.last().getByRole('heading', { level: 3 })).toHaveText('16. Passport cover');

    // On the bucket list page's cream, Option 4's tickets punched as on the page
    const cream = await page.evaluate(() => {
      const probe = document.createElement('span');
      probe.style.color = 'var(--atlas-paper)';
      document.body.append(probe);
      const colour = getComputedStyle(probe).color;
      probe.remove();
      return colour;
    });
    for (let i = 0; i < 16; i++) {
      const ground = cards.nth(i).locator('[data-lab-card-ground]');
      expect(await ground.evaluate((el) => getComputedStyle(el).backgroundColor)).toBe(cream);
      await expect(ground.getByRole('list', { name: 'The list in numbers' })).toContainText('8');
    }
    const ticket = cards.nth(3).locator('.bucket-ticket').first();
    expect(await ticket.evaluate((el) => getComputedStyle(el).maskImage)).toContain('radial-gradient');

    // Every card inside its cream, on a phone too
    const spilling = await section.locator('[data-lab-card-ground]').evaluateAll((grounds) =>
      grounds.filter((ground) => ground.scrollWidth > ground.clientWidth + 1).map((ground) => ground.closest('[data-lab-card]').getAttribute('data-lab-card')),
    );
    expect(spilling).toEqual([]);

    // Its buttons work as on the page: the map opens with the bucket list's panel
    await cards.nth(1).getByRole('link', { name: 'View on map' }).click();
    await expect(page).toHaveURL(/\/map$/);
    await expect(page.locator('[data-bucket-panel]')).toBeVisible({ timeout: 30_000 });
    expect(errors).toEqual([]);
  });
});
