import fs from 'node:fs';
import { test, expect, openMap, openStats } from './fixtures.js';
import { readVideoInfo } from '../../src/utils/photos/videoFile.js';

// Videos for TikTok, Reels and Shorts (10 Dec 2026, job 8): drawn on a canvas in the browser and
// encoded as H.264 in an MP4 (WebCodecs, Mediabunny), 1080 × 1920. The tests ask for three-second
// videos (localStorage mpv:videoSeconds, read only in development), then read the file's boxes.

const SECONDS_KEY = 'mpv:videoSeconds';

// What the saved file is: its boxes (videoFile.js reads them as an upload's), its first box's
// type, and whether its track is a picture in H.264
async function videoOf(download) {
  const bytes = fs.readFileSync(await download.path());
  const info = await readVideoInfo(new File([bytes], download.suggestedFilename(), { type: 'video/mp4' }));
  return { info, first: bytes.subarray(4, 8).toString('latin1'), h264: bytes.includes('avc1'), picture: bytes.includes('vide') };
}

async function openVideoMaker(page) {
  await openMap(page);
  await openStats(page);
  await page.getByRole('dialog', { name: 'Travel statistics' }).getByRole('button', { name: 'Make a video' }).click();
  const dialog = page.getByRole('dialog', { name: 'Make a video' });
  // Its code is fetched as it opens: on a cold dev server that can take a while
  await expect(dialog).toBeVisible({ timeout: 30_000 });
  return dialog;
}

async function makeAndSave(dialog, page, kind) {
  await dialog.getByRole('button', { name: 'Make the video' }).click();
  const made = dialog.locator(`[data-video-made="${kind}"]`);
  await expect(made).toBeVisible({ timeout: 60_000 });
  await expect(made).toHaveAttribute('data-video-type', 'video/mp4');
  await expect(made.locator('[data-video-preview]')).toBeVisible();
  const [download] = await Promise.all([page.waitForEvent('download'), dialog.getByRole('button', { name: 'Save the video' }).click()]);
  return download;
}

test.beforeEach(async ({ page }) => {
  await page.addInitScript((key) => window.localStorage.setItem(key, '3'), SECONDS_KEY);
});

test('the statistics make a three-second map reveal: an H.264 MP4, 1080 × 1920', async ({ page }) => {
  const dialog = await openVideoMaker(page);
  const kinds = dialog.locator('[data-video-kinds]');
  await expect(kinds.getByLabel(/Map reveal/)).toBeChecked();
  await expect(kinds.getByLabel(/Photo slideshow/)).toBeEnabled();
  await expect(kinds.getByLabel(/Passport/)).toBeEnabled();
  // 24 Dec 2026, the user's wish: on the share cards' ticket, Navy, Cream or Admit one
  const ticket = dialog.locator('[data-ticket-look-choice]');
  await expect(ticket).toHaveAttribute('data-ticket-look-choice', 'navy');
  await ticket.locator('[data-ticket-look-option="window"]').click();
  await expect(ticket).toHaveAttribute('data-ticket-look-choice', 'window');

  const download = await makeAndSave(dialog, page, 'reveal');
  expect(download.suggestedFilename()).toBe('my-planet-view-map-reveal.mp4');
  const file = await videoOf(download);
  expect(file).toMatchObject({ first: 'ftyp', h264: true, picture: true });
  expect(file.info).toMatchObject({ width: 1080, height: 1920 });
  expect(file.info.seconds).toBeGreaterThan(2.9);
  expect(file.info.seconds).toBeLessThan(3.1);
  await expect(dialog.locator('[data-video-note]')).toHaveText('Saved as my-planet-view-map-reveal.mp4.');
});

test('the photo slideshow and the passport are videos too', async ({ page }) => {
  const dialog = await openVideoMaker(page);
  await dialog.locator('[data-video-kinds]').getByLabel(/Photo slideshow/).check();
  let file = await videoOf(await makeAndSave(dialog, page, 'slideshow'));
  expect(file).toMatchObject({ first: 'ftyp', h264: true, info: { width: 1080, height: 1920 } });

  await dialog.locator('[data-video-kinds]').getByLabel(/Passport/).check();
  await dialog.getByRole('button', { name: 'Make the video' }).click();
  const made = dialog.locator('[data-video-made="passport"]');
  await expect(made).toBeVisible({ timeout: 60_000 });
  const [download] = await Promise.all([page.waitForEvent('download'), dialog.getByRole('button', { name: 'Save the video' }).click()]);
  expect(download.suggestedFilename()).toBe('my-planet-view-passport.mp4');
  file = await videoOf(download);
  expect(file).toMatchObject({ first: 'ftyp', h264: true, info: { width: 1080, height: 1920 } });
});
