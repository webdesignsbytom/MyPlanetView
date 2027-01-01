import { test, expect } from '@playwright/test';
import { HOME_PAGE_URL } from '../../src/utils/constants/routes.js';

// The home page's note after an account is deleted (1 Jan 2027, the browser test run's finding
// 55; components/home/AccountDeletedNote.jsx). The account page's delete moves home with
// `{ accountDeleted: true }` in the address's state; here that state is put on the history entry
// by hand (React Router keeps it as `usr`), as these tests stay signed out. A reload keeps a
// history entry's state, so the pre-rendered page is hydrated with it: the note must come after
// hydration without upsetting it, then leave the address, so the next reload has none.
const note = (page) => page.locator('[data-account-deleted-note]');

test.describe('After an account is deleted, on the home page', () => {
  test('says so once, and never on an ordinary visit', async ({ page }) => {
    const errors = [];
    page.on('console', (message) => {
      if (message.type() === 'error') errors.push(message.text());
    });

    await page.goto(HOME_PAGE_URL);
    await expect(page.locator('h1')).toBeVisible();
    await expect(note(page)).toHaveCount(0);

    await page.evaluate(() => window.history.replaceState({ usr: { accountDeleted: true }, key: 'deleted', idx: 0 }, ''));
    await page.reload();
    await expect(note(page).locator('[role="status"]')).toHaveText('Your account has been deleted and you’re signed out. Thank you for travelling with us.');
    // Above the home page's top, with its tick
    await expect(page.locator('main > [data-account-deleted-note] + [data-home-hero]')).toHaveCount(1);
    await expect(note(page).locator('[data-page-note-icon] svg')).toHaveCount(1);
    expect(errors.filter((text) => /hydrat/i.test(text))).toEqual([]);

    // The state has left the address
    await expect.poll(() => page.evaluate(() => window.history.state?.usr ?? null)).toBeNull();
    await page.reload();
    await expect(page.locator('h1')).toBeVisible();
    await expect(note(page)).toHaveCount(0);
  });
});
