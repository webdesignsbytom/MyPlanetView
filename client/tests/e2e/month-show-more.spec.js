import { test, expect } from '@playwright/test';

// A month page's lists 20 at a time (1 Jan 2027, the user's wish: "list 20 things max in each
// section ... then have a show more button to load the next 20"). Every ticket stays in the
// pre-rendered page for its guide's link; those past 20 are only hidden.

const PARTS = [
  ['countries at their best', 'section[data-month-best]'],
  ['countries also good', 'section[data-month-more="good"]'],
];

test.describe('Where to go in December: 20 at a time', () => {
  for (const [name, selector] of PARTS) {
    test(`shows the first 20 ${name}, then 20 more a press`, async ({ page }) => {
      const errors = [];
      page.on('console', (message) => {
        if (message.type() === 'error') errors.push(message.text());
      });
      await page.goto('/where-to-go/december');
      const part = page.locator(selector);
      const tickets = part.locator('li[data-month-country]');
      const visible = part.locator('li[data-month-country]:visible');
      const total = await tickets.count();
      test.skip(total <= 20, 'December lists 20 or fewer here');

      await expect(visible).toHaveCount(20);
      await expect(part.locator('li[data-month-country] h3 a')).toHaveCount(total);

      // A press before the page has woken up does nothing, so press again until it shows more
      const button = part.getByRole('button', { name: /^Show more countries/ });
      await expect(async () => {
        if ((await visible.count()) === 20) await button.click();
        await expect(visible).toHaveCount(Math.min(40, total), { timeout: 1000 });
      }).toPass();
      // The keyboard's focus goes to the first new one
      await expect(tickets.nth(20).locator('h3 a')).toBeFocused();
      if (total <= 40) await expect(button).toHaveCount(0);

      expect(errors.filter((text) => /hydrat/i.test(text))).toEqual([]);
    });
  }
});
