import { test, expect, HOME_MAP, MOCK_STORE_KEY, SAM_MAP, expectMapOpen, mapReady, openMap, openSwitcher, openTool } from './fixtures.js';

// The bin for deleted maps (docs/API.md "Deleting a map"; 14 Dec 2026, the user's wish: "can we do
// a thing where we could restore a deleted map within x amount of days?", "30 days is fine"), in
// mock mode: a deleted map waits in Your maps' "Recently deleted" for its owner to restore, or a
// co-owner to keep, and the email's link (/map?open=maps) opens Your maps.

async function openThisMapSettings(page) {
  const settings = await openTool(page, 'Map settings', 'Settings');
  await settings.getByRole('tab', { name: 'This map' }).click();
  return settings.getByRole('tabpanel', { name: 'This map' });
}

/** Change the saved demo data, then load the page again so mock mode reads it. */
async function editStore(page, edit) {
  await page.evaluate(
    ({ key, source }) => {
      const db = JSON.parse(localStorage.getItem(key));
      new Function('db', source)(db);
      localStorage.setItem(key, JSON.stringify(db));
    },
    { key: MOCK_STORE_KEY, source: `(${edit.toString()})(db);` },
  );
}

test.describe('The bin for deleted maps', () => {
  test('a deleted map waits in Your maps, and comes back whole', async ({ page }) => {
    await openMap(page);
    const switcher = await openSwitcher(page);
    await switcher.getByRole('button', { name: 'New map' }).click();
    await switcher.getByText('Just me', { exact: true }).click();
    await switcher.getByRole('textbox', { name: 'Map name' }).fill('Road trips');
    await switcher.getByRole('button', { name: 'Create map' }).click();
    await expect(page).toHaveURL(/\/maps\/[^/]+$/);
    await expectMapOpen(page, 'Road trips');
    const roadTrips = new URL(page.url()).pathname;

    const settings = await openThisMapSettings(page);
    await expect(settings.getByText(/“Road trips” goes in the bin for 30 days/)).toBeVisible();
    await settings.getByRole('button', { name: 'Delete map' }).click();
    // DELETE MAP typed first (14 Dec 2026, the user's wish)
    await settings.getByRole('textbox', { name: 'Type DELETE MAP to confirm' }).fill('DELETE MAP');
    await settings.getByRole('button', { name: 'Confirm and delete' }).click();
    await expect(page).toHaveURL(/\/map$/);
    // The main map in its place before Your maps opens: opened while the deleted map was still
    // drawn, the swap closed it (CI, 14 Dec 2026)
    await expectMapOpen(page, HOME_MAP);
    await mapReady(page);

    const after = await openSwitcher(page);
    await expect(after.getByRole('link', { name: /^Road trips/ })).toHaveCount(0);
    const bin = after.getByRole('region', { name: 'Recently deleted' });
    await expect(bin.getByText('Deleted maps are kept 30 days, then deleted for good.')).toBeVisible();
    const row = bin.getByRole('listitem').filter({ hasText: 'Road trips' });
    await expect(row).toContainText('30 days left');
    await row.getByRole('button', { name: 'Restore' }).click();

    await expect(page).toHaveURL(new RegExp(`${roadTrips}$`));
    await expectMapOpen(page, 'Road trips');
    const back = await openSwitcher(page);
    await expect(back.getByRole('link', { name: /^Road trips/ })).toHaveAttribute('aria-current', 'page');
    await expect(back.getByRole('region', { name: 'Recently deleted' })).toHaveCount(0);
  });

  test('a co-owner keeps a map its owner deleted, from the email’s link', async ({ page }) => {
    await openMap(page);
    // Sam's map, deleted three days ago, with the test user as its co-owner
    await editStore(page, (db) => {
      const sams = db.maps.find((m) => m.id === 'map-sam');
      db.maps = db.maps.filter((m) => m.id !== 'map-sam');
      db.binnedMaps = [{ ...sams, isDefault: false, deletedAt: new Date(Date.now() - 3 * 86400000).toISOString() }];
      db.mapMembers.find((m) => m.mapId === 'map-sam' && m.userId === 'mock-user').role = 'CO_OWNER';
    });

    await page.goto('/map?open=maps');
    await mapReady(page);
    const switcher = page.getByRole('dialog', { name: 'Your maps', exact: true });
    await expect(switcher).toBeVisible();
    // The address loses its ask, so a reload doesn't open it again
    await expect(page).toHaveURL(/\/map$/);
    await expect(switcher.getByRole('link', { name: new RegExp(`^${SAM_MAP}`) })).toHaveCount(0);
    const row = switcher.getByRole('region', { name: 'Recently deleted' }).getByRole('listitem').filter({ hasText: SAM_MAP });
    await expect(row).toContainText('Deleted by Sam Rivers · 27 days left');
    await expect(row.getByRole('button', { name: 'Restore' })).toHaveCount(0);
    await row.getByRole('button', { name: 'Keep the map' }).click();

    await expect(page).toHaveURL(/\/maps\/map-sam$/);
    await expectMapOpen(page, SAM_MAP);
    // It's the test user's own now: in Settings, the owner's Delete map
    const settings = await openThisMapSettings(page);
    await expect(settings.getByRole('button', { name: 'Delete map' })).toBeVisible();
  });
});
