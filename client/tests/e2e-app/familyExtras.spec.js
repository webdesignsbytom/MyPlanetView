import { test, expect, openMap } from './fixtures.js';

// Family extras (21 Nov 2026, the user's wish). One passport for a family's map, everyone in it
// (29 Nov 2026, the user's decision: "you dont get individual passports for everyone in the
// family map, they all share one"), the parents' pages first: the seeded "The Morgans" (the test
// user a viewer), Alex's map, with Nora (born 1962) and Charlie (born 1990) on it too. And
// anniversaries as moments: the test user's engagement at the Eiffel Tower, 12 April 2019, comes
// round on 12 April.

const pageStatus = (page) => page.getByRole('status').filter({ hasText: /^Page \d+ of \d+/ });

test('a family’s map has the one passport, everyone in it, the parents’ pages first', { tag: '@phone' }, async ({ page }) => {
  // A link to one traveller's own passport (21 Nov 2026) opens the family's
  await page.goto('/maps/map-morgans/passport?traveller=trav-morgan-charlie');
  await expect(pageStatus(page)).toHaveText(/^Page 1 of \d+: Cover$/);
  await expect(page.getByRole('heading', { level: 1, name: 'The Morgans' })).toBeVisible();
  await expect(page.getByRole('group', { name: 'Whose passport' })).toHaveCount(0);

  // Alex, whose map it is, first; then the others oldest first. Two a spread on a wide screen
  // (a page each), one a page on a phone
  const wide = page.viewportSize().width >= 768;
  const expected = wide ? ['2. Alex and Nora', '3. Charlie'] : ['2. Alex', '3. Nora', '4. Charlie'];
  const labels = await page.getByRole('combobox', { name: 'Go to a page' }).locator('option').allTextContents();
  expect(labels.slice(1, expected.length + 1)).toEqual(expected);
  await page.getByRole('button', { name: 'Next page' }).click();
  await expect(page.getByRole('region', { name: 'Passport book' }).locator('[data-passport-traveller="trav-morgan-alex"]')).toBeVisible();
});

test('a couple’s passport has no switch either', async ({ page }) => {
  await page.goto('/maps/map-home/passport');
  await expect(pageStatus(page)).toHaveText(/^Page 1 of \d+: Cover$/);
  await expect(page.getByRole('group', { name: 'Whose passport' })).toHaveCount(0);
});

test('a moment’s day come round shows on the map, and opens its country', async ({ page }) => {
  await page.clock.setFixedTime(new Date('2026-04-12T12:00:00'));
  await openMap(page);
  const tag = page.getByRole('region', { name: 'On this day' });
  await expect(tag).toContainText('7 years ago today: Got engaged at the Eiffel Tower');
  await tag.getByRole('button', { name: 'Open France' }).click();
  const france = page.getByRole('dialog', { name: 'France' });
  await expect(france).toBeVisible();
  // The ticket opens over the dimmed map, tags and all (22 Nov 2026): closed first
  await france.getByRole('button', { name: /^Close/ }).first().click();
  await expect(france).toBeHidden();

  // Closed, it stays away for the day
  await tag.getByRole('button', { name: 'Close: on this day' }).click();
  await expect(tag).toHaveCount(0);
});

test('no tag on a day nothing happened', async ({ page }) => {
  await page.clock.setFixedTime(new Date('2026-04-13T12:00:00'));
  await openMap(page);
  await expect(page.locator('[data-recap-tag], [data-anniversary-tag]')).toHaveCount(0);
});
