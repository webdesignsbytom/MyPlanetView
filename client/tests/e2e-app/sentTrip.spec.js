import { test, expect, HOME_MAP, openMap, openSwitcher, openTrip } from './fixtures.js';

// Sending a trip to someone who was there (docs/API.md "Sending a trip"; 25 Dec 2026) against mock
// mode, where a saved copy is made at once. The seed (src/dev/mock/seed.js) has one sent to the
// test user: Alex's "Spain at Easter", from the Morgans' family map, its id
// 5e17c0de-0000-4000-8000-00000000a11e.

test.describe('Sending a trip', () => {
  test("the map's owner sends a copy of a trip, sees it waiting, and takes it back", async ({ page }) => {
    await openTrip(page, 'trip-italy');
    await page.locator('[data-trip-people-part="who"]').getByRole('button', { name: 'Send a copy' }).click();
    const dialog = page.getByRole('dialog', { name: 'Send a copy' });
    await expect(dialog).toBeVisible();
    await expect(dialog.locator('[data-send-trip-copy] > p').first()).toContainText('Hidden photos and videos stay here');

    await dialog.getByLabel('Their name (for the email)').fill('Kit');
    await dialog.getByLabel(/Their email/).fill('kit@example.com');
    await dialog.getByRole('button', { name: 'Send', exact: true }).click();
    await expect(dialog.getByText(/Sent to kit@example.com/)).toBeVisible();
    const row = dialog.locator('[data-send-trip-offer="WAITING"]');
    await expect(row).toContainText('Kit (kit@example.com)');
    await expect(row).toContainText('Waiting');

    await row.getByRole('button', { name: 'Take back the copy sent to kit@example.com' }).click();
    await expect(dialog.locator('[data-send-trip-offer]')).toHaveCount(0);
  });

  test('a trip sent to you waits in Your maps, and saves to your map', async ({ page }) => {
    await openMap(page);
    const switcher = await openSwitcher(page);
    const sent = switcher.locator('[data-sent-to-you]');
    await expect(sent.getByRole('heading', { name: 'Sent to you' })).toBeVisible();
    await sent.getByRole('link', { name: /Spain at Easter/ }).click();

    await expect(page).toHaveURL(/\/sent-trip\/5e17c0de-0000-4000-8000-00000000a11e$/);
    await expect(page.getByRole('heading', { level: 1, name: 'A trip for your map' })).toBeVisible();
    await expect(page.locator('[data-sent-trip-what]')).toContainText('Alex Morgan sent you a copy of “Spain at Easter”, for Charlie.');
    await page.getByLabel('Save it to').selectOption({ label: HOME_MAP });
    await page.getByRole('button', { name: 'Save to my map' }).click();

    const done = page.locator('[data-sent-trip-done]');
    await expect(done).toContainText(`Saved to “${HOME_MAP}”`);
    await done.getByRole('link', { name: 'Open my map' }).click();
    // Saved: no longer waiting
    const after = await openSwitcher(page);
    await expect(after.locator('[data-new-map]')).toBeVisible();
    await expect(after.locator('[data-sent-to-you]')).toHaveCount(0);
  });

  test('"No thanks" saves nothing', async ({ page }) => {
    await page.goto('/sent-trip/5e17c0de-0000-4000-8000-00000000a11e');
    await page.getByRole('button', { name: 'No thanks' }).click();
    await expect(page.getByText('No problem: nothing was saved.')).toBeVisible();
    await expect(page.locator('[data-sent-trip-done]')).toHaveCount(0);
  });
});
