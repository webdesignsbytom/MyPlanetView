import { test, expect, openMap, openTool } from './fixtures.js';

// The share card (21 Nov 2026, the user's wish): a picture of the map, made in the browser,
// for Instagram and WhatsApp.

test('the statistics make a picture of the map, which saves as a file', async ({ page }) => {
  await openMap(page);
  const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  await stats.getByRole('button', { name: 'Share a picture of my map' }).click();
  const dialog = page.getByRole('dialog', { name: 'Share a picture of your map' });
  const card = dialog.locator('img[data-share-card]');
  await expect(card).toBeVisible();
  await expect(card).toHaveAttribute('alt', /\d+ countries, \d+ continents, \d+ landmarks$/);
  // The real picture: 1080 × 1350
  await expect.poll(() => card.evaluate((img) => [img.naturalWidth, img.naturalHeight].join('×'))).toBe('1080×1350');

  const download = page.waitForEvent('download');
  await dialog.getByRole('button', { name: 'Save picture' }).click();
  expect((await download).suggestedFilename()).toBe('my-planet-view-map.png');
  await expect(dialog.getByText('Saved to your downloads.')).toBeVisible();
});

// 10 Dec 2026, job 7: a story's shape too, 9:16, kept for the visit
test('the picture comes as a story, which saves at 1080 × 1920 under its own name', async ({ page }) => {
  await openMap(page);
  const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  await stats.getByRole('button', { name: 'Share a picture of my map' }).click();
  const dialog = page.getByRole('dialog', { name: 'Share a picture of your map' });
  const card = dialog.locator('img[data-share-card]');
  await expect(card).toHaveAttribute('data-card-format', 'post');
  await expect(dialog.getByRole('radio', { name: /^Post/ })).toBeChecked();

  await dialog.getByText('Story', { exact: true }).click();
  await expect(dialog.getByRole('radio', { name: /^Story/ })).toBeChecked();
  await expect(card).toHaveAttribute('data-card-format', 'story');
  await expect.poll(() => card.evaluate((img) => [img.naturalWidth, img.naturalHeight].join('×'))).toBe('1080×1920');

  const download = page.waitForEvent('download');
  await dialog.getByRole('button', { name: 'Save picture' }).click();
  expect((await download).suggestedFilename()).toBe('my-planet-view-map-story.png');

  // The next picture opens as a story
  await dialog.getByRole('button', { name: 'Close', exact: true }).click();
  await expect(dialog).toBeHidden();
  await stats.getByRole('button', { name: 'Share a picture of my map' }).click();
  await expect(dialog.getByRole('radio', { name: /^Story/ })).toBeChecked();
  await expect.poll(() => card.evaluate((img) => [img.naturalWidth, img.naturalHeight].join('×'))).toBe('1080×1920');
});

// 19 Dec 2026, the user's design (a phone's share sheet: "something like this but in our site
// theme"): headed as a country's ticket is, the picture, Post and Story side by side as the site's
// buttons (the chosen one burgundy), the words, then the buttons, all on one screen
test('the share dialog fits the screen, nothing to scroll, with Post and Story side by side', { tag: '@phone' }, async ({ page }) => {
  await openMap(page);
  const stats = await openTool(page, 'Travel statistics', 'Travel statistics');
  await stats.getByRole('button', { name: 'Share a picture of my map' }).click();
  const dialog = page.getByRole('dialog', { name: 'Share a picture of your map' });
  await expect(dialog.locator('img[data-share-card]')).toBeVisible();
  await expect(dialog.getByRole('heading', { name: 'Share a picture of your map' })).toBeInViewport({ ratio: 1 });

  const post = dialog.locator('[data-card-format-option="post"]');
  const story = dialog.locator('[data-card-format-option="story"]');
  await expect(post).toHaveClass(/btn-poster/);
  await expect(story).toHaveClass(/btn-paper/);
  const [postBox, storyBox] = [await post.boundingBox(), await story.boundingBox()];
  expect(Math.abs(postBox.y - storyBox.y)).toBeLessThan(1);
  expect(postBox.x).toBeLessThan(storyBox.x);

  // The body has nothing hidden below it, and the last button is whole on the screen
  const body = dialog.locator('[data-modal-body]');
  expect(await body.evaluate((el) => el.scrollHeight - el.clientHeight)).toBeLessThanOrEqual(1);
  await expect(dialog.locator('[data-share-actions] button').last()).toBeInViewport({ ratio: 1 });
  await expect(dialog.getByRole('button', { name: 'Copy words' })).toHaveCount(0);

  // A story keeps the frame's height: the dialog doesn't grow
  const frame = dialog.locator('[data-share-frame]');
  const postHeight = (await frame.boundingBox()).height;
  await story.click();
  await expect(frame).toHaveAttribute('data-share-frame', 'story');
  await expect(dialog.locator('img[data-card-format="story"]')).toBeVisible();
  expect(Math.abs((await frame.boundingBox()).height - postHeight)).toBeLessThan(1);
  await expect(story).toHaveClass(/btn-poster/);
  expect(await body.evaluate((el) => el.scrollHeight - el.clientHeight)).toBeLessThanOrEqual(1);
});
