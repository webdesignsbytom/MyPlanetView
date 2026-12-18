import { test, expect, openMap, pressCountry } from './fixtures.js';

// A country's travel poster while it loads: blurred, with no loading stamp over it (17 Dec
// 2026, the user's wish: the loading stamp is the photo album's, and of the posters only the
// slideshow's title cards have it; tests/unit/components/slideshow/Slides.test.jsx). The
// posters are held back, so the ticket's poster and the full-screen one are seen loading.

test('a country ticket’s poster, and the poster full screen, load with no loading stamp', async ({ page }) => {
  let release;
  const held = new Promise((resolve) => {
    release = resolve;
  });
  await page.route('**/visitCountryPosters/**', async (route) => {
    await held;
    await route.continue();
  });
  await openMap(page);
  await pressCountry(page, 'FR');
  const ticket = page.getByRole('dialog', { name: 'France' });
  await expect(ticket).toBeVisible();
  const poster = ticket.locator('img[src*="visitCountryPosters"]').first();
  await expect(poster).toHaveClass(/blur-sm/);
  await expect(page.locator('[data-picture-loading]')).toHaveCount(0);

  await ticket.getByRole('button', { name: 'Show the travel poster for France full screen' }).click();
  const whole = page.getByAltText('Travel poster for France');
  await expect(whole).toHaveClass(/blur-sm/);
  await expect(page.locator('[data-picture-loading]')).toHaveCount(0);

  release();
  await expect(whole).not.toHaveClass(/blur-sm/);
  await expect(page.locator('[data-picture-loading]')).toHaveCount(0);
});
