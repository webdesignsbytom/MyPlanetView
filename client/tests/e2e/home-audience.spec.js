import { test, expect } from '@playwright/test';
import { HOME_PAGE_URL } from '../../src/utils/constants/routes.js';

// Who it's for on the home page (1 Jan 2027, the user's wish: "a little section on the home page
// saying we do accounts for solo, couples and families", then "we just need the cards and a short
// title"): straight after "What it is", a title and a card for each kind of map, in a row on a wide
// screen and one under the other on a phone, navy in light mode and cream in dark
// (components/home/HomeAudience.jsx)
const section = (page) => page.locator('[data-home-audience]');
const cards = (page) => section(page).locator('[data-home-audience-card]');
const tops = (page) => cards(page).evaluateAll((els) => els.map((el) => Math.round(el.getBoundingClientRect().top)));

// A site colour as the browser draws it, to compare with a card's
const colour = (page, token) =>
  page.evaluate((name) => {
    const probe = document.createElement('span');
    probe.style.backgroundColor = `var(${name})`;
    document.body.append(probe);
    const value = getComputedStyle(probe).backgroundColor;
    probe.remove();
    return value;
  }, token);
const cardColour = (page) => cards(page).first().evaluate((el) => getComputedStyle(el).backgroundColor);

test.describe('Who it’s for, on the home page', () => {
  test('comes straight after what it is, with a card for each kind of map', async ({ page }) => {
    await page.goto(HOME_PAGE_URL);
    await expect(section(page).locator('h2')).toHaveText('However you travel');
    await expect(cards(page).locator('h3')).toHaveText(['Just you', 'The two of you', 'Your family']);
    await expect(page.locator('[data-home-introduction] + [data-home-audience]')).toHaveCount(1);
    await expect(cards(page).nth(2)).toContainText('Up to 20 people on one map');
  });

  test('puts the cards in a row on a wide screen and one under the other on a phone', async ({ page }) => {
    await page.setViewportSize({ width: 1366, height: 900 });
    await page.goto(HOME_PAGE_URL);
    await expect(cards(page)).toHaveCount(3);
    const [first, second, third] = await tops(page);
    expect([second, third]).toEqual([first, first]);

    await page.setViewportSize({ width: 390, height: 844 });
    await expect.poll(async () => (await tops(page))[1] > (await tops(page))[0]).toBe(true);
    const [one, two, three] = await tops(page);
    expect(two).toBeGreaterThan(one);
    expect(three).toBeGreaterThan(two);
    // Nothing in it wider than the phone
    expect(await section(page).evaluate((el) => el.scrollWidth <= el.clientWidth)).toBe(true);
  });

  test('draws the cards navy in light mode and cream in dark mode', async ({ page }) => {
    await page.emulateMedia({ colorScheme: 'light' });
    await page.goto(HOME_PAGE_URL);
    await expect(cards(page)).toHaveCount(3);
    expect(await cardColour(page)).toBe(await colour(page, '--atlas-panel'));

    await page.emulateMedia({ colorScheme: 'dark' });
    await expect.poll(() => cardColour(page)).toBe(await colour(page, '--atlas-paper'));
  });
});
