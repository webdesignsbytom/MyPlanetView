import { test, expect } from '@playwright/test';

// The credits pages (1 Jan 2027, the user's wish: "so we dont just load 1000 photos by loading the
// page"): /credits has a card for each section and no photo's credit; a section by country has a
// card for each country; a country's page has all its photos' credits. Festivals, as their
// countries come with the photos (the landmarks' come from the API).

const cards = (page) => page.locator('[data-credit-card]');
const tiles = (page) => page.locator('[data-credit]');

test.describe('Credits pages', () => {
  test('go from the sections to a country’s photos and back, without drawing every photo at first', async ({ page }) => {
    await page.goto('/credits');
    await expect(cards(page)).toHaveCount(5);
    await expect(tiles(page)).toHaveCount(0);

    await page.locator('[data-credit-card="festivals"]').getByRole('link', { name: 'Festivals' }).click();
    await expect(page).toHaveURL(/\/credits\/festivals$/);
    await expect(page.locator('h1')).toHaveText('Festivals');
    await expect(cards(page).first()).toBeVisible();
    await expect(tiles(page)).toHaveCount(0);

    const first = cards(page).first();
    const country = await first.locator('a[href^="/credits/festivals/"]').textContent();
    await first.locator('a[href^="/credits/festivals/"]').click();
    await expect(page).toHaveURL(/\/credits\/festivals\/[a-z-]+$/);
    await expect(page.locator('h1')).toHaveText(country);
    await expect(tiles(page).first()).toBeVisible();

    await page.getByRole('link', { name: 'All the festivals' }).click();
    await expect(page).toHaveURL(/\/credits\/festivals$/);
    await page.getByRole('link', { name: 'All the credits' }).click();
    await expect(page).toHaveURL(/\/credits$/);
    await expect(cards(page)).toHaveCount(5);
  });

  test('searches every photo from the credits page', async ({ page }) => {
    await page.goto('/credits');
    await expect(cards(page)).toHaveCount(5);
    await page.getByLabel('Search by place, photo or photographer').fill('eiffel');
    await expect(page.locator('[data-credit="landmark:eiffel-tower"]')).toBeVisible();
    await expect(cards(page)).toHaveCount(0);
  });

  test('sends an address with no such section or country back up', async ({ page }) => {
    await page.goto('/credits/nowhere');
    await expect(page).toHaveURL(/\/credits$/);
    await page.goto('/credits/festivals/narnia');
    await expect(page).toHaveURL(/\/credits\/festivals$/);
  });
});
