import { test, expect, openMap } from './fixtures.js';

// Pictures never take a text selection's highlight (26 Dec 2026, the user's wish), on every page
// but the map's, which keeps its own (index.css, :root:not([data-map-open])).

const userSelectOf = (locator) => locator.evaluate((el) => getComputedStyle(el).userSelect);

test('the home page’s pictures and drawings can’t be selected; its words can', async ({ page }) => {
  await page.goto('/');
  const main = page.locator('main');
  const picture = main.locator('img').first();
  await expect(picture).toBeAttached();
  expect(await userSelectOf(picture)).toBe('none');
  expect(await userSelectOf(main.locator('svg').first())).toBe('none');
  expect(await userSelectOf(main.locator('h1'))).not.toBe('none');
});

test('the map page, its dialogs in <body> too, keeps pictures as they were', async ({ page }) => {
  await openMap(page);
  // A picture straight in <body>, where the map's dialogs are put
  const userSelect = await page.evaluate(() => {
    const img = document.createElement('img');
    document.body.append(img);
    const value = getComputedStyle(img).userSelect;
    img.remove();
    return value;
  });
  expect(userSelect).toBe('auto');
});
