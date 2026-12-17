import { test, expect, openMap } from './fixtures.js';

// The postcard that follows the pointer over a country (HoverPreview): the country's poster,
// visited or not, never the map's own photos (17 Nov 2026, the user's wish). France is
// visited on the seeded map and has photos (src/dev/mock/seed.js).

/**
 * A point on the screen where the map shows the country itself (not a badge or a pin over
 * it). Each of its shapes is tried on its own: France's are also its far islands, so the
 * whole group's box spans half the world.
 */
async function pointOn(page, code) {
  return page.evaluate((code) => {
    const pieces = [...document.querySelectorAll(`[data-code="${code}"]`)].flatMap((el) => [...el.querySelectorAll('path'), el]);
    for (const el of pieces) {
      const box = el.getBoundingClientRect();
      for (let fy = 0.1; fy < 1; fy += 0.1) {
        for (let fx = 0.1; fx < 1; fx += 0.1) {
          const x = box.left + box.width * fx;
          const y = box.top + box.height * fy;
          if (document.elementFromPoint(x, y)?.closest('[data-code]')?.getAttribute('data-code') === code) return { x, y };
        }
      }
    }
    return null;
  }, code);
}

test('hovering a visited country with photos shows its poster, not a photo', async ({ page }) => {
  await openMap(page);
  const at = await pointOn(page, 'FR');
  expect(at).not.toBeNull();
  // The card's code loads in the background (lazy), and the card follows the pointer from
  // its first move after it arrives: keep nudging until it shows (a slow machine, CI, can
  // finish both moves before the code is there)
  const card = page.locator('[data-hover-card="FR"]');
  let nudge = 0;
  await expect(async () => {
    nudge += 1;
    await page.mouse.move(at.x - 3 + (nudge % 2) * 2, at.y);
    await page.mouse.move(at.x, at.y);
    await expect(card).toBeVisible({ timeout: 1000 });
  }).toPass({ timeout: 15000 });
  await expect(card).toContainText('France');
  await expect(card.locator('img')).toHaveAttribute('src', /visitCountryPosters\//);
  await expect(card.locator('img[src*="seed-photos"]')).toHaveCount(0);
});

// 17 Dec 2026, the user's wish: the loading stamp is the photo album's, never the hover card's.
// The poster is held back, so the card is seen while it loads: the blur alone.
test('the card’s poster loads with no loading stamp over it', async ({ page }) => {
  let release;
  const held = new Promise((resolve) => {
    release = resolve;
  });
  await page.route('**/visitCountryPosters/**', async (route) => {
    await held;
    await route.continue();
  });
  await openMap(page);
  const at = await pointOn(page, 'FR');
  expect(at).not.toBeNull();
  const card = page.locator('[data-hover-card="FR"]');
  let nudge = 0;
  await expect(async () => {
    nudge += 1;
    await page.mouse.move(at.x - 3 + (nudge % 2) * 2, at.y);
    await page.mouse.move(at.x, at.y);
    await expect(card).toBeVisible({ timeout: 1000 });
  }).toPass({ timeout: 15000 });
  const poster = card.locator('img');
  await expect(poster).toHaveAttribute('src', /visitCountryPosters\//);
  await expect(poster).toHaveClass(/blur-sm/);
  await expect(card.locator('[data-picture-loading]')).toHaveCount(0);
  release();
  await expect(poster).not.toHaveClass(/blur-sm/);
  await expect(card.locator('[data-picture-loading]')).toHaveCount(0);
});
