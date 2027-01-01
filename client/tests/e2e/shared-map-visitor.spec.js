import { test, expect } from '@playwright/test';

// A visitor on a share link (2 Jan 2027, the browser test run's findings 38 and 40): the map's
// words name its owner where the map's own people read "your" ("Hannah’s next goal"), and there
// are no Settings, on the toolbar or in the tips (the user: "dont show the settings panel on a
// shared map then? visitors dont need it right?"). The e2e run has no API, so the share link's
// replies are stood in here, the rest answering "not found" as a reset link would.

const CODE = 'ABCD-EFGH-JKMN';
const MAP = {
  id: 'map-e2e',
  name: 'Hannah’s world',
  ownerName: 'Hannah Lee',
  groupType: 'SOLO',
  splitUk: false,
  visits: [{ countryCode: 'FR', status: 'VISITED' }],
  travellers: [],
  stats: { countries: 1, continents: 1, photos: 0, specialPlaces: 0 },
};
const GOALS = { goals: [{ id: 'g1', kind: 'COUNTRY_COUNT', target: 10, progress: { have: 1, need: 10 }, createdAt: '2026-01-01T00:00:00.000Z' }] };
const json = (data, status = 200) => ({ status, contentType: 'application/json', body: JSON.stringify(data) });

test.describe('A share link’s visitor', () => {
  test.beforeEach(async ({ page }) => {
    // Routes answer newest first: the catch-all, then the share link's own
    await page.route(/\/api\//, (route) => route.fulfill(json({ status: 'fail', message: 'Not found' }, 404)));
    await page.route(/\/api\/auth\//, (route) => route.fulfill(json(null)));
    await page.route(new RegExp(`/api/shared/${CODE}$`), (route) =>
      route.fulfill(json({ status: 'success', data: { resource: 'map', id: MAP.id, role: 'VIEWER', map: { ...MAP, ads: [] }, trips: [], invite: null } })),
    );
    await page.route(new RegExp(`/api/shared/${CODE}/goals`), (route) => route.fulfill(json({ status: 'success', data: GOALS })));
    await page.route(new RegExp(`/api/shared/${CODE}/badges`), (route) => route.fulfill(json({ status: 'success', data: { badges: [], travellers: [] } })));
  });

  test('has no Settings, and reads the owner’s name where the map’s own people read “your”', async ({ page }) => {
    await page.goto(`/shared/${CODE}`);

    // The first-visit dialogs wait for the cookie pop-up's answer (MapExperience.jsx)
    await page.getByRole('dialog', { name: 'Cookie choices' }).getByRole('button', { name: 'No thanks' }).click();

    // The tips open the first visit, pointing to no Settings
    const tips = page.getByRole('dialog', { name: 'Tips' });
    await expect(tips).toBeVisible({ timeout: 30000 });
    await expect(tips).not.toContainText('Settings');
    await page.keyboard.press('Escape');
    await expect(tips).toBeHidden();

    // The toolbar: the album, no Settings stamp
    await expect(page.locator('[aria-label="Photo album"]').first()).toBeVisible();
    await expect(page.locator('[aria-label="Map settings"]')).toHaveCount(0);

    // The next goal is the owner's
    await expect(page.getByText('Hannah’s next goal').first()).toBeVisible();
    await expect(page.getByText('Next goal', { exact: true })).toHaveCount(0);
  });
});
