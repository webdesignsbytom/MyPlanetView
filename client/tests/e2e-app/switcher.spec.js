import { test, expect, HOME_MAP, SAM_MAP, expectMapOpen, expectStats, openMap, openSettings, openSwitcher, openTool } from './fixtures.js';

// Settings' "This map" (18 Dec 2026, the user's redesign of Settings: a part of its own)
async function openThisMapSettings(page) {
  const { part } = await openSettings(page, 'This map');
  return part;
}

test.describe('The map switcher', () => {
  test('lists your maps, maps and trips shared with you, and opens another', async ({ page }) => {
    await openMap(page);
    const switcher = await openSwitcher(page);
    const home = switcher.getByRole('link', { name: new RegExp(`^${HOME_MAP}`) });
    await expect(home).toHaveAttribute('aria-current', 'page');
    // The open map says so in words, and only it (14 Dec 2026, the user's report)
    await expect(home.locator('[data-open-now]')).toHaveText('Open now');
    await expect(switcher.locator('[data-open-now]')).toHaveCount(1);
    await expect(switcher.getByRole('heading', { name: 'Shared with you', exact: true })).toBeVisible();
    await expect(switcher.getByRole('link', { name: /Viewer, Sam Rivers’s map/ })).toBeVisible();
    await expect(switcher.getByRole('heading', { name: 'Group trips' })).toBeVisible();
    await expect(switcher.getByRole('link', { name: /Lisbon weekend/ })).toBeVisible();

    // A map shared with you as a viewer: no editing, no sharing it on
    await switcher.getByRole('link', { name: new RegExp(`^${SAM_MAP}`) }).click();
    await expect(page).toHaveURL(/\/maps\/map-sam$/);
    await expectMapOpen(page, SAM_MAP);
    const gallery = await openTool(page, 'Photo album', 'Photo album');
    await expect(gallery.getByRole('button', { name: 'Add photos' })).toHaveCount(0);
    const list = await openTool(page, 'Country list', 'Countries');
    await expect(list.getByRole('button', { name: /^Status for / })).toHaveCount(0);
  });

  test('a map you have no role on can’t be opened, and offers your own', async ({ page }) => {
    // Jo's map: the invite to it hasn't been accepted
    await page.goto('/maps/map-jo');
    // The lost luggage tag (a look for each reason; mapErrorDraft.spec.js)
    await expect(page.getByRole('heading', { level: 1, name: 'Lost luggage' })).toBeVisible();
    await page.getByRole('link', { name: 'Go to your own map' }).click();
    await expect(page).toHaveURL(/\/map$/);
    await expectMapOpen(page, HOME_MAP);
  });

  test('a new map is created, renamed and deleted; the default map can’t be deleted', async ({ page }) => {
    await openMap(page);
    const homeSettings = await openThisMapSettings(page);
    await expect(homeSettings.getByRole('textbox', { name: 'Map name' })).toHaveValue(HOME_MAP);
    await expect(homeSettings.getByRole('button', { name: 'Delete map' })).toHaveCount(0);

    // New
    const switcher = await openSwitcher(page);
    await switcher.getByRole('button', { name: 'New map' }).click();
    await switcher.getByText('Just me', { exact: true }).click();
    await expect(switcher.getByRole('radio', { name: /^Just me/ })).toBeChecked();
    // A name is required
    await switcher.getByRole('button', { name: 'Create map' }).click();
    await expect(switcher.getByRole('alert')).toHaveText('Give the map a name.');
    await switcher.getByRole('textbox', { name: 'Map name' }).fill('Road trips');
    await switcher.getByRole('button', { name: 'Create map' }).click();

    await expect(page).toHaveURL(/\/maps\/[^/]+$/);
    await expectMapOpen(page, 'Road trips');
    await expectStats(page, '0 countries, 0 continents, 0 photos');

    // Renamed, in its settings
    const settings = await openThisMapSettings(page);
    await settings.getByRole('textbox', { name: 'Map name' }).fill('Road trips 2027');
    await settings.getByRole('button', { name: 'Save map' }).click();
    await expectMapOpen(page, 'Road trips 2027');
    // The banner shows the new name
    await expect(page.getByRole('region', { name: 'Map banner' })).toContainText('Road trips 2027');

    const renamed = await openSwitcher(page);
    await expect(renamed.getByRole('link', { name: /^Road trips 2027/ })).toHaveAttribute('aria-current', 'page');

    // Deleted: asked first, then back to the default map
    const again = await openThisMapSettings(page);
    await again.getByRole('button', { name: 'Delete map' }).click();
    await again.getByRole('button', { name: 'Keep it' }).click();
    await again.getByRole('button', { name: 'Delete map' }).click();
    // DELETE MAP typed first (14 Dec 2026, the user's wish)
    await again.getByRole('textbox', { name: 'Type DELETE MAP to confirm' }).fill('DELETE MAP');
    await again.getByRole('button', { name: 'Confirm and delete' }).click();

    await expect(page).toHaveURL(/\/map$/);
    await expectMapOpen(page, HOME_MAP);
    const after = await openSwitcher(page);
    await expect(after.getByRole('link', { name: new RegExp(`^${HOME_MAP}`) })).toBeVisible();
    await expect(after.getByRole('link', { name: /^Road trips/ })).toHaveCount(0);
  });

  // The user's design (19 Dec 2026): each map a ticket with its corners bitten out and a gold edge,
  // a gold world map, a line, the name in bold over what's on it; the open map burgundy with a
  // gold tick; then "+ New map"
  // 19 Dec 2026, the user's wish: on a phone "can just be the height it needs to be and centered"
  test('on a phone it is only as tall as its maps, in the middle of the screen', { tag: '@phone' }, async ({ page, isMobile }) => {
    test.skip(!isMobile, 'A phone’s layout');
    await openMap(page);
    const switcher = await openSwitcher(page);
    await expect(switcher.locator('[data-new-map]')).toBeVisible();
    const screen = page.viewportSize();
    // Its foot just under its last part (the test user's maps, "+ New map", the maps and trips
    // shared with them and the recently deleted), never a screen's height of empty navy under it
    const gap = await switcher.evaluate((panel) => {
      const body = panel.querySelector('[data-panel-body]');
      const last = [...body.children].filter((el) => el.getBoundingClientRect().height).at(-1);
      return panel.getBoundingClientRect().bottom - last.getBoundingClientRect().bottom;
    });
    expect(gap).toBeLessThan(60);
    // As much room above it as below
    const panel = await switcher.boundingBox();
    expect(Math.abs(panel.y - (screen.height - panel.y - panel.height))).toBeLessThanOrEqual(4);
  });

  test('each map is a ticket: a gold world map and its name, the open one burgundy with a tick', { tag: '@phone' }, async ({ page }) => {
    await openMap(page);
    const switcher = await openSwitcher(page);
    // The title as written, in cream
    await expect(switcher.getByRole('heading', { name: 'Your maps', exact: true })).toHaveAttribute('data-plain-title', '');

    const open = switcher.getByRole('link', { name: new RegExp(`^${HOME_MAP}`) });
    const other = switcher.getByRole('link', { name: new RegExp(`^${SAM_MAP}`) });
    for (const ticket of [open, other]) {
      await expect(ticket.locator('[data-world-map-icon]')).toBeVisible();
      await expect(ticket.locator('[data-ticket-divider]')).toBeVisible();
    }
    await expect(open.locator('[data-open-now]')).toBeVisible();
    await expect(other.locator('[data-open-now]')).toHaveCount(0);

    // The edge and the paper each have a bite at every corner, and the open map's paper is its own
    const look = (ticket) =>
      ticket.evaluate((el) => {
        const edge = getComputedStyle(el, '::before');
        const paper = getComputedStyle(el, '::after');
        return { bites: (edge.maskImage || edge.webkitMaskImage).match(/radial-gradient/g)?.length, paper: paper.backgroundImage };
      });
    const openLook = await look(open);
    const otherLook = await look(other);
    expect(openLook.bites).toBe(4);
    expect(otherLook.bites).toBe(4);
    expect(openLook.paper).toContain('linear-gradient');
    expect(openLook.paper).not.toBe(otherLook.paper);
    // The world map is the land's picture, drawn as a mask in gold
    expect(await open.locator('[data-world-map-icon]').evaluate((el) => getComputedStyle(el).maskImage)).toContain('url(');

    // Every ticket within the panel, a long name wrapping rather than widening it
    const panel = await switcher.boundingBox();
    for (const ticket of [open, other]) {
      const box = await ticket.boundingBox();
      expect(box.x).toBeGreaterThanOrEqual(panel.x);
      expect(box.x + box.width).toBeLessThanOrEqual(panel.x + panel.width);
    }

    const newMap = switcher.getByRole('button', { name: 'New map', exact: true });
    await expect(newMap).toHaveAttribute('data-new-map', '');
    await expect(newMap.locator('svg')).toHaveCount(1);
  });
});
