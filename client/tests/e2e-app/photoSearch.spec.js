import { test, expect, MOCK_STORE_KEY, HOME_SHARE_CODE, openMap, openTool, mapReady, goInApp, signOut } from './fixtures.js';

// The photo album's "Search by tag" (docs/API.md "Photo tags and search"; 15 Dec 2026, the user's
// wish: "we need a search by tag button in here as well", and the rest of docs/JOBS.md job 11):
// the map's tags, a search over what the map knows, the filters, "Play these", and its editors'
// "Tag photos", rename and delete. The test user's map gets a few tags through the mock's store:
// the Eiffel Tower's photo "Evening by the Seine" (France), the Dam's "Canals at dusk" (the
// Netherlands) and the hidden photo of Belém.

async function tagSome(page, { shareLink = false } = {}) {
  await openMap(page);
  await page.evaluate(
    ({ key, shareLink }) => {
      const db = JSON.parse(localStorage.getItem(key));
      const tag = (id, tags) => (db.photos.find((p) => p.id === id).tags = tags);
      tag('photo-eiffel', ['sunset', 'Paris']);
      tag('photo-dam', ['Sunset']);
      tag('photo-hidden', ['sunset']);
      if (shareLink) db.maps.find((m) => m.id === 'map-home').linkAccess = 'ANYONE_WITH_LINK';
      localStorage.setItem(key, JSON.stringify(db));
    },
    { key: MOCK_STORE_KEY, shareLink },
  );
  await page.reload();
  await mapReady(page);
}

async function openSearch(page) {
  const album = await openTool(page, 'Photo album', 'Photo album');
  await album.locator('[data-album-view="tags"]').click();
  await expect(album.locator('[data-album-view="tags"]')).toHaveAttribute('aria-pressed', 'true');
  return album;
}

const tiles = (album) => album.getByRole('button', { name: /^Open / });
const tagChip = (album, name) => album.locator('[data-photo-tag]').filter({ hasText: new RegExp(`^${name}\\d`, 'i') });

test.describe('Searching the photo album', () => {
  test('finds photos by tag, place and caption, narrows them, and plays them', async ({ page }) => {
    await tagSome(page);
    const album = await openSearch(page);

    // The map's tags, whatever their capitals, with how many photos (the hidden one's too, for its owner)
    await expect(tagChip(album, 'sunset')).toContainText('3');
    await expect(tagChip(album, 'Paris')).toContainText('1');
    await tagChip(album, 'sunset').click();
    await expect(album.locator('[data-search-filter="tag"]')).toHaveText(/^Tag: sunset$/i);
    await expect(tiles(album)).toHaveCount(3);

    // A place narrows them
    await album.getByLabel('Search the photos').fill('nether');
    await album.locator('[data-search-result="country:NL"]').click();
    await expect(album.locator('[data-search-filter="country"]')).toHaveText('Place: Netherlands');
    await expect(tiles(album)).toHaveCount(1);
    await expect(tiles(album).first()).toHaveAccessibleName(/Canals at dusk/);

    // Played: just those photos, under the search's title
    await album.getByRole('button', { name: 'Play these', exact: true }).click();
    const show = page.getByRole('dialog', { name: /^Slideshow: sunset, Netherlands$/i });
    await expect(show).toBeVisible();
    await expect(show.locator('[data-slide-id]').first()).toHaveAttribute('data-slide-id', 'photo-dam');
    await page.keyboard.press('Escape');
    await expect(show).toHaveCount(0);

    // Back in the album, the search as it was: cleared, then words in a caption on their own
    await expect(album.locator('[data-search-filter]')).toHaveCount(2);
    await album.getByRole('button', { name: 'Clear the search', exact: true }).click();
    await expect(album.locator('[data-photo-tags]')).toBeVisible();
    await album.getByLabel('Search the photos').fill('seine');
    await album.locator('[data-search-result="caption:seine"]').click();
    await expect(tiles(album)).toHaveCount(1);
    await expect(tiles(album).first()).toHaveAccessibleName(/Evening by the Seine/);
    // Nothing found says so
    await album.getByLabel('Search the photos').fill('zebra crossing');
    await expect(album.locator('[data-search-empty]')).toHaveText('Nothing found for “zebra crossing”.');
  });

  test('its editors tag several photos at once, rename a tag and delete it', async ({ page }) => {
    await openMap(page);
    const album = await openSearch(page);

    await album.getByRole('button', { name: 'Tag photos', exact: true }).click();
    const dialog = page.getByRole('dialog', { name: 'Tag photos', exact: true });
    await expect(dialog).toBeVisible();
    await dialog.getByLabel('Tag', { exact: true }).fill('street food');
    await dialog.locator('[data-show-photo="photo-eiffel"]').click();
    await dialog.locator('[data-show-photo="photo-dam"]').click();
    await dialog.getByRole('button', { name: 'Tag 2 photos', exact: true }).click();
    await expect(dialog.locator('[data-tagged]')).toContainText('2 photos tagged “street food”.');
    await dialog.getByRole('button', { name: 'Done', exact: true }).click();
    await expect(dialog).toHaveCount(0);

    await expect(tagChip(album, 'street food')).toContainText('2');
    await tagChip(album, 'street food').click();
    await expect(tiles(album)).toHaveCount(2);

    // Renamed on every photo
    await album.getByRole('button', { name: 'Rename tag', exact: true }).click();
    await album.getByLabel('New name').fill('Food');
    await album.getByRole('button', { name: 'Save', exact: true }).click();
    await expect(album.locator('[data-search-filter="tag"]')).toHaveText('Tag: Food');
    await expect(tiles(album)).toHaveCount(2);

    // Deleted after asking: the photos stay, the tag goes
    await album.getByRole('button', { name: 'Delete tag', exact: true }).click();
    const confirm = page.getByRole('dialog', { name: 'Delete this tag?' });
    await expect(confirm).toContainText('“Food” comes off 2 photos. The photos themselves stay.');
    await confirm.getByRole('button', { name: 'Delete tag', exact: true }).click();
    await expect(album.locator('[data-search-filter]')).toHaveCount(0);
    await expect(album.locator('[data-photo-tags]')).toBeVisible();
    await expect(tagChip(album, 'Food')).toHaveCount(0);
    const stored = await page.evaluate((key) => JSON.parse(localStorage.getItem(key)).photos.find((p) => p.id === 'photo-dam').tags, MOCK_STORE_KEY);
    expect(stored).toEqual([]);
  });

  // Signed out (the owner opening their own link keeps the owner's view, on the server too)
  test('a share link’s visitors search what they see, and change nothing', async ({ page }) => {
    await tagSome(page, { shareLink: true });
    await signOut(page);
    await goInApp(page, `/shared/${HOME_SHARE_CODE}`);
    await mapReady(page);
    const album = await openSearch(page);
    // The hidden photo isn't counted, nor can anything be tagged
    await expect(tagChip(album, 'sunset')).toContainText('2');
    await expect(album.getByRole('button', { name: 'Tag photos', exact: true })).toHaveCount(0);
    await tagChip(album, 'sunset').click();
    await expect(tiles(album)).toHaveCount(2);
    await expect(album.getByRole('button', { name: 'Rename tag', exact: true })).toHaveCount(0);
  });
});
