import fs from 'node:fs';
import { test, expect, openMap, openStats } from './fixtures.js';

// The map as a printed poster (22 Nov 2026, the user's wish): drawn in the browser at print
// size, a PNG that says its resolution (300 dpi), so a print shop prints it at the paper's size.
// Since 24 Dec 2026 it's the share cards' ticket (the user's wish: "ship them to the live side
// replacing the old ones"), Navy, Cream or Admit one, in the ticket's map or a map style.

// A PNG's width, height and dpi (its pHYs chunk, pixels per metre)
function pngInfo(bytes) {
  const info = { signature: bytes.subarray(1, 4).toString('latin1'), width: bytes.readUInt32BE(16), height: bytes.readUInt32BE(20), dpi: null };
  let at = 33;
  while (at + 8 <= bytes.length) {
    const length = bytes.readUInt32BE(at);
    const type = bytes.subarray(at + 4, at + 8).toString('latin1');
    if (type === 'pHYs') info.dpi = Math.round(bytes.readUInt32BE(at + 8) * 0.0254);
    if (type === 'IDAT') break;
    at += 12 + length;
  }
  return info;
}

test('the statistics make a poster of the map, at print size and 300 dpi', async ({ page }) => {
  await openMap(page);
  await openStats(page);
  await page.getByRole('dialog', { name: 'Travel statistics' }).getByRole('button', { name: 'Map Poster' }).click();
  const dialog = page.getByRole('dialog', { name: 'A poster of your map' });
  await expect(dialog.locator('[data-poster-preview]')).toBeVisible();
  await expect(dialog.getByRole('textbox', { name: 'Title' })).toHaveValue("Charlie & Alex's travels");
  // Its checkbox a little rounded, as the site's fields are (14 Dec 2026, the user's wish)
  const names = dialog.getByRole('checkbox', { name: 'Name the countries on the ticket' });
  await expect(names).toBeChecked();
  expect(await names.evaluate((box) => getComputedStyle(box).borderTopLeftRadius)).toBe('4px');

  await dialog.getByLabel('Size', { exact: true }).selectOption({ label: 'A4 (29.7 × 21 cm)' });
  await dialog.locator('[data-ticket-look-option="cream"]').click();
  await expect(dialog.locator('[data-ticket-look-choice]')).toHaveAttribute('data-ticket-look-choice', 'cream');
  const [download] = await Promise.all([page.waitForEvent('download'), dialog.getByRole('button', { name: 'Download the poster' }).click()]);
  expect(download.suggestedFilename()).toBe('charlie-alex-s-travels-poster-A4.png');
  const info = pngInfo(fs.readFileSync(await download.path()));
  expect(info).toEqual({ signature: 'PNG', width: 3508, height: 2480, dpi: 300 });
  await expect(dialog.locator('[data-poster-status]')).toHaveText('Saved: 3,508 × 2,480 pixels, A4 (29.7 × 21 cm) at 300 dpi.');
});

// 27 Nov 2026, the user's wish: a custom size, wide or tall; since 24 Dec 2026 on the ticket
// chosen (remembered), its map in the ticket's own colours or one of the share cards' map styles
test('a poster on the ticket chosen, in any map style, at a custom size', async ({ page }) => {
  await openMap(page);
  await openStats(page);
  await page.getByRole('dialog', { name: 'Travel statistics' }).getByRole('button', { name: 'Map Poster' }).click();
  const dialog = page.getByRole('dialog', { name: 'A poster of your map' });
  await expect(dialog.locator('[data-poster-preview]')).toBeVisible();
  const choice = dialog.locator('[data-ticket-look-choice]');
  await expect(choice).toHaveAttribute('data-ticket-look-choice', 'navy');
  await expect(choice.locator('[data-ticket-look-option]')).toHaveText(['Navy', 'Cream', 'Admit one']);
  const style = dialog.getByLabel('Map style');
  await expect(style.locator('option').first()).toHaveText('The ticket’s own');
  await expect(style).toHaveValue('');

  // Another ticket: the old preview stays under a spinner until the new one is drawn (14 Dec 2026,
  // the user's wish)
  const before = await dialog.locator('[data-poster-preview]').getAttribute('src');
  await choice.locator('[data-ticket-look-option="window"]').click();
  await expect(dialog.locator('[data-poster-redrawing]')).toBeVisible();
  await expect(dialog.locator('[data-poster-preview]')).toHaveAttribute('src', before);
  await expect(dialog.locator('[data-poster-redrawing]')).toHaveCount(0);
  await expect(dialog.locator('[data-poster-preview]')).not.toHaveAttribute('src', before);
  // And a map style
  const ticketOnly = await dialog.locator('[data-poster-preview]').getAttribute('src');
  await style.selectOption({ label: 'Night and gold' });
  await expect(dialog.locator('[data-poster-preview]')).not.toHaveAttribute('src', ticketOnly);

  await dialog.getByLabel('Size', { exact: true }).selectOption({ label: 'Custom size' });
  await expect(dialog.getByLabel('Width (cm)')).toHaveValue('42');
  await expect(dialog.getByLabel('Height (cm)')).toHaveValue('29.7');
  // Out of range: said, and no download
  await dialog.getByLabel('Width (cm)').fill('200');
  await expect(dialog.locator('[data-poster-custom-size]')).toContainText('Each side is 10 to 150 cm.');
  await expect(dialog.getByRole('button', { name: 'Download the poster' })).toBeDisabled();
  // A tall one: the preview turns to its shape
  await dialog.getByLabel('Width (cm)').fill('30');
  await dialog.getByLabel('Height (cm)').fill('40');
  await expect
    .poll(() => dialog.locator('[data-poster-preview]').evaluate((img) => (img.complete ? img.naturalHeight / img.naturalWidth : 0)))
    .toBeCloseTo(4 / 3, 2);

  const [download] = await Promise.all([page.waitForEvent('download'), dialog.getByRole('button', { name: 'Download the poster' }).click()]);
  expect(download.suggestedFilename()).toBe('charlie-alex-s-travels-poster-30x40cm.png');
  const info = pngInfo(fs.readFileSync(await download.path()));
  expect(info).toEqual({ signature: 'PNG', width: 3543, height: 4724, dpi: 300 });
  await expect(dialog.locator('[data-poster-status]')).toHaveText('Saved: 3,543 × 4,724 pixels, 30 × 40 cm at 300 dpi.');

  // The ticket chosen is remembered
  await page.keyboard.press('Escape');
  await expect(dialog).toHaveCount(0);
  await page.getByRole('dialog', { name: 'Travel statistics' }).getByRole('button', { name: 'Map Poster' }).click();
  await expect(page.getByRole('dialog', { name: 'A poster of your map' }).locator('[data-ticket-look-choice]')).toHaveAttribute('data-ticket-look-choice', 'window');
});

// 14 Dec 2026, the user's wish: on a phone the poster's dialog is as big as the statistics panel
// it opens from (it was a little smaller, and scrolls anyway)
test('on a phone the poster’s dialog fills the statistics panel’s box', { tag: '@phone' }, async ({ page }) => {
  test.skip(page.viewportSize().width > 760, 'phone only');
  await openMap(page);
  await openStats(page);
  const stats = page.getByRole('dialog', { name: 'Travel statistics' });
  const panel = await stats.boundingBox();
  await stats.getByRole('button', { name: 'Map Poster' }).click();
  const dialog = page.getByRole('dialog', { name: 'A poster of your map' });
  await expect(dialog.locator('[data-poster-preview]')).toBeVisible();
  const box = await dialog.boundingBox();
  for (const side of ['x', 'y', 'width', 'height']) expect(Math.abs(box[side] - panel[side]), side).toBeLessThan(1.5);
});

// 10 Dec 2026, job 7: the poster as a phone's wallpaper, at a phone's pixels, its words clear
// of the lock screen's clock
test('a phone wallpaper of the map, at a phone screen’s pixels', async ({ page }) => {
  await openMap(page);
  await openStats(page);
  await page.getByRole('dialog', { name: 'Travel statistics' }).getByRole('button', { name: 'Map Poster' }).click();
  const dialog = page.getByRole('dialog', { name: 'A poster of your map' });
  await expect(dialog.locator('[data-poster-preview]')).toBeVisible();
  await expect(dialog.getByRole('heading', { name: 'Have it printed' })).toBeVisible();

  await dialog.getByLabel('Size', { exact: true }).selectOption({ label: 'Phone wallpaper (1,290 × 2,796 pixels)' });
  await expect(dialog.locator('[data-poster-wallpaper-note="phone"]')).toContainText('lock screen');
  await expect(dialog.getByRole('heading', { name: 'Have it printed' })).toHaveCount(0);
  // The preview turns tall, the phone's shape
  await expect
    .poll(() => dialog.locator('[data-poster-preview]').evaluate((img) => (img.complete ? img.naturalHeight / img.naturalWidth : 0)))
    .toBeCloseTo(2796 / 1290, 2);

  const [download] = await Promise.all([page.waitForEvent('download'), dialog.getByRole('button', { name: 'Download the wallpaper' }).click()]);
  expect(download.suggestedFilename()).toBe('charlie-alex-s-travels-wallpaper-phone.png');
  const info = pngInfo(fs.readFileSync(await download.path()));
  expect(info).toEqual({ signature: 'PNG', width: 1290, height: 2796, dpi: null });
  await expect(dialog.locator('[data-poster-status]')).toHaveText('Saved: 1,290 × 2,796 pixels, for a phone’s screen.');
});
