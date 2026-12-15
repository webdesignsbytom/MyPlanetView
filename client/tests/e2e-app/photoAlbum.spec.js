import { test, expect, MOCK_STORE_KEY, openMap, openTool, mapReady } from './fixtures.js';

// The photo album's layout and paging (15 Dec 2026, the user's wishes: "the album page shouldnt
// have a button to load more, once you scroll to the bottom the next set should load
// automatically", "the album container can be taller. half the gaps at the top and bottom",
// "center these buttons"). The album holds 60 photos a page; the test adds 130 more to the
// test user's map, copies of the Eiffel Tower's, each added a minute apart.

const EXTRA = 130;

async function manyPhotos(page) {
  await openMap(page);
  const total = await page.evaluate(
    ({ key, extra }) => {
      const db = JSON.parse(localStorage.getItem(key));
      const eiffel = db.photos.find((p) => p.id === 'photo-eiffel');
      const start = Date.parse('2020-01-01T00:00:00Z');
      for (let i = 0; i < extra; i++) {
        db.photos.push({
          ...eiffel,
          id: `photo-album-${i}`,
          caption: `Album ${i + 1}`,
          countryPosition: 2000 + i,
          createdAt: new Date(start + i * 60_000).toISOString(),
        });
      }
      localStorage.setItem(key, JSON.stringify(db));
      return db.photos.filter((p) => p.mapId === eiffel.mapId).length;
    },
    { key: MOCK_STORE_KEY, extra: EXTRA },
  );
  await page.reload();
  await mapReady(page);
  return total;
}

test.describe('The photo album', () => {
  test('loads the next photos by itself as it’s scrolled to the end, with no button', async ({ page }) => {
    const total = await manyPhotos(page);
    const album = await openTool(page, 'Photo album', 'Photo album');
    const tiles = album.getByRole('listitem');
    const marker = album.locator('[data-load-more-marker]');

    // The first page, and no button to press for more
    await expect(tiles).toHaveCount(60);
    await expect(album.getByRole('button', { name: 'Show more photos' })).toHaveCount(0);

    // Scrolled to the end, the next page comes; then the last
    await marker.scrollIntoViewIfNeeded();
    await expect(tiles).toHaveCount(120);
    await marker.scrollIntoViewIfNeeded();
    await expect(tiles).toHaveCount(Math.min(total, 180));
    if (total > 180) {
      await marker.scrollIntoViewIfNeeded();
      await expect(tiles).toHaveCount(total);
    }
    // All in: nothing left to watch, and still no button
    await expect(marker).toHaveCount(0);
    await expect(album.getByRole('button', { name: 'Show more photos' })).toHaveCount(0);
  });

  test('stands taller than the other panels, half their room above and below, its buttons in the middle', async ({ page }) => {
    await manyPhotos(page);
    const viewport = page.viewportSize();

    // Another panel full of content: 6rem above (the banner shows) and 4.5rem below
    const settings = await openTool(page, 'Map settings', 'Settings');
    const settingsBox = await settings.boundingBox();
    expect(Math.round(settingsBox.y)).toBe(96);
    expect(Math.round(viewport.height - settingsBox.y - settingsBox.height)).toBe(72);

    // The album: half of each, 3rem and 2.25rem
    const album = await openTool(page, 'Photo album', 'Photo album');
    await expect(album.getByRole('listitem')).toHaveCount(60);
    const box = await album.boundingBox();
    expect(Math.round(box.y)).toBe(48);
    expect(Math.round(viewport.height - box.y - box.height)).toBe(36);

    // Its buttons sit in the middle of the panel's width, as much room either side
    const row = await album.locator('[data-album-actions]').boundingBox();
    expect(row.width).toBeGreaterThan(box.width * 0.9);
    const actions = album.locator('[data-album-actions] > *');
    await expect(actions).toHaveCount(4);
    const first = await actions.first().boundingBox();
    const last = await actions.last().boundingBox();
    const left = first.x - row.x;
    const right = row.x + row.width - (last.x + last.width);
    expect(left).toBeGreaterThan(100);
    expect(Math.abs(left - right)).toBeLessThan(2);

    // Under the choices, a dashed rule with a gap either side, then the photos
    const choices = await album.getByRole('group', { name: 'Show the photos' }).boundingBox();
    const rule = album.locator('[data-album-rule]');
    await expect(rule).toHaveCSS('border-top-style', 'dashed');
    const ruleBox = await rule.boundingBox();
    const firstPhoto = await album.getByRole('listitem').first().boundingBox();
    expect(ruleBox.width).toBeGreaterThan(box.width * 0.9);
    expect(Math.round(ruleBox.y - (choices.y + choices.height))).toBe(16);
    expect(Math.round(firstPhoto.y - (ruleBox.y + ruleBox.height))).toBe(16);
  });

  // 16 Dec 2026, the user's wish: the album's photos need no frame round them
  test('shows its photos with no frame, newest added and by date taken', async ({ page }) => {
    await openMap(page);
    const album = await openTool(page, 'Photo album', 'Photo album');
    const noFrame = async () => {
      const photo = album.getByRole('button', { name: /^Open / }).first();
      await expect(photo).toBeVisible();
      expect(await photo.evaluate((el) => getComputedStyle(el).borderTopWidth)).toBe('0px');
      const [tile, picture] = await Promise.all([photo.boundingBox(), photo.locator('img').boundingBox()]);
      expect(Math.abs(tile.width - picture.width)).toBeLessThan(1);
    };
    await noFrame();
    await album.getByRole('button', { name: 'By date taken', exact: true }).click();
    await noFrame();
  });
});
