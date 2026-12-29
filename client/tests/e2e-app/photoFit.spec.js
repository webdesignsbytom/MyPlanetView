import { test, expect } from './fixtures.js';

// 21 Dec 2026, the user's report, with screenshots of a shared map: photos opened alone or full
// screen, in galleries, slideshows and trips, "keep seeming to try to resize after loading. They
// dont seem to fit and then get blurry or cropped or load a smaller version over the top". The
// seeded photos' thumbnails were another crop and shape than their full copies, and the viewer
// left the thumbnail behind the photo, where it showed round it; the full-screen viewer drew the
// photo at its own size as it arrived; the slideshow drifted each photo 4% closer.

// A thumbnail of another shape than its photo: a 1-pixel square, for every test photo's thumbnail
const SQUARE_PNG = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8DwHwAFBQIAX8jx0gAAAABJRU5ErkJggg==', 'base64');
const squareThumbnails = (page) => page.route('**/seed-photos/**/thumb.webp', (route) => route.fulfill({ contentType: 'image/png', body: SQUARE_PNG }));

// The screen-sized copies held back until `release()`, to see the viewer while one loads
async function holdDisplayCopies(page) {
  let release;
  const gate = new Promise((resolve) => (release = resolve));
  await page.route('**/seed-photos/**/display.webp', async (route) => {
    await gate;
    await route.continue();
  });
  return release;
}

// What shows under a picture (its thumbnail, or 'none'), and the rectangle its picture is drawn in
const underIt = (picture) => picture.evaluate((img) => getComputedStyle(img).backgroundImage);
const drawn = (picture) =>
  picture.evaluate((img) => {
    const box = img.getBoundingClientRect();
    const scale = Math.min(box.width / img.naturalWidth, box.height / img.naturalHeight);
    return { width: img.naturalWidth * scale, height: img.naturalHeight * scale, boxWidth: box.width, boxHeight: box.height };
  });
const touchesTwoSides = ({ width, height, boxWidth, boxHeight }) => Math.abs(width - boxWidth) < 2 || Math.abs(height - boxHeight) < 2;

async function openTripPhoto(page) {
  await page.goto('/trips/trip-italy');
  await page.getByRole('region', { name: 'Photos' }).getByRole('button', { name: 'Open First morning in Rome' }).click();
  return page.getByRole('dialog', { name: 'First morning in Rome' });
}

test.describe('Photos fit, and never change size once they show', () => {
  test('a photo opened alone: its thumbnail in its place only until it loads, never round it after', { tag: '@phone' }, async ({ page }) => {
    await squareThumbnails(page);
    const release = await holdDisplayCopies(page);
    const viewer = await openTripPhoto(page);
    const picture = viewer.locator('[data-photo-picture]');
    // While the full copy loads, the thumbnail stands in its place
    await expect(picture).toBeVisible();
    expect(await underIt(picture)).toContain('thumb.webp');
    await expect(picture).not.toHaveAttribute('data-photo-loaded');
    const area = await viewer.locator('[data-photo-stage-box]').boundingBox();

    release();
    await expect(picture).toHaveAttribute('data-photo-loaded', '');
    // Loaded: nothing under it, so the square thumbnail shows nowhere round the photo
    expect(await underIt(picture)).toBe('none');
    // As big as it fits in the area, its own shape, and the area the same size as before
    expect(touchesTwoSides(await drawn(picture))).toBe(true);
    expect(await viewer.locator('[data-photo-stage-box]').boundingBox()).toEqual(area);

    // The next photo the same
    await viewer.getByRole('button', { name: 'Next photo' }).click();
    const next = page.getByRole('dialog').filter({ has: page.locator('[data-photo-viewer]') }).locator('[data-photo-picture]');
    await expect(next).toHaveAttribute('data-photo-loaded', '');
    expect(await underIt(next)).toBe('none');
  });

  // 29 Dec 2026, the user's wish: "full screen size as well so you cant see any of the panels behind them"
  test('on a phone the photo viewer is the whole screen, held either way', { tag: '@phone' }, async ({ page }) => {
    // On the computer's run too, in a phone-sized window
    if (test.info().project.name !== 'phone') await page.setViewportSize({ width: 412, height: 839 });
    const viewer = await openTripPhoto(page);
    await expect(viewer.locator('[data-photo-picture]')).toBeVisible();
    const coversScreen = async () => {
      const view = page.viewportSize();
      const box = await viewer.boundingBox();
      for (const [got, want] of [[box.x, 0], [box.y, 0], [box.width, view.width], [box.height, view.height]]) expect(Math.abs(got - want)).toBeLessThan(1.5);
    };
    await coversScreen();
    await page.setViewportSize({ width: 863, height: 360 });
    await coversScreen();
  });

  test('full screen: the photo fills the screen from the start, its thumbnail only until it loads', { tag: '@phone' }, async ({ page }) => {
    await squareThumbnails(page);
    const viewer = await openTripPhoto(page);
    await expect(viewer.locator('[data-photo-picture]')).toHaveAttribute('data-photo-loaded', '');
    const release = await holdDisplayCopies(page);
    await viewer.getByRole('button', { name: 'Show First morning in Rome full screen' }).click();
    const full = page.getByRole('dialog').filter({ has: page.getByRole('button', { name: 'Close the photo' }) });
    const picture = full.locator('[data-album-picture]');
    // The whole screen (the full-screen dialog's) at once, whatever has loaded: nothing to grow into
    const screen = await full.boundingBox();
    const box = await picture.boundingBox();
    expect(Math.abs(box.width - screen.width)).toBeLessThan(2);
    expect(Math.abs(box.height - screen.height)).toBeLessThan(2);

    release();
    await expect(picture).toHaveAttribute('data-photo-loaded', '');
    expect(await underIt(picture)).toBe('none');
    expect(await picture.boundingBox()).toEqual(box);
    // The photo as big as it fits on the screen, its own shape
    expect(touchesTwoSides(await drawn(picture))).toBe(true);

    // The next photo: the same box, its thumbnail gone once loaded
    await full.getByRole('button', { name: 'Next photo' }).click();
    const next = full.locator('[data-album-picture]');
    await expect(next).toHaveAttribute('data-photo-loaded', '');
    expect(await underIt(next)).toBe('none');
    expect(await next.boundingBox()).toEqual(box);
  });

  test('a slideshow’s photo fills the stage and never changes size while it shows', async ({ page }) => {
    await page.goto('/trips/trip-italy');
    // The fade and any movement, as most people see them (the other tests run with reduced motion)
    await page.emulateMedia({ reducedMotion: 'no-preference' });
    await page.getByRole('button', { name: 'Slideshow of Italian summer' }).click();
    const show = page.getByRole('dialog', { name: 'Slideshow: Italian summer' });
    await show.getByRole('button', { name: 'Pause', exact: true }).click();
    const picture = show.getByRole('img', { name: 'First morning in Rome' });
    await expect(picture).toBeVisible();
    await expect.poll(() => picture.evaluate((img) => img.complete && Number(getComputedStyle(img).opacity))).toBe(1);

    // No zoom: the same box, unscaled, now and two seconds on
    const first = await picture.boundingBox();
    expect(await picture.evaluate((img) => getComputedStyle(img).transform)).toBe('none');
    await page.waitForTimeout(2000);
    expect(await picture.boundingBox()).toEqual(first);
    expect(await picture.evaluate((img) => getComputedStyle(img).transform)).toBe('none');

    // The stage's whole room, the photo as big as it fits in it, its own shape
    const room = await picture.evaluate((img) => {
      const stage = getComputedStyle(img.parentElement);
      const box = img.parentElement.getBoundingClientRect();
      return { width: box.width - parseFloat(stage.paddingLeft) - parseFloat(stage.paddingRight), height: box.height - parseFloat(stage.paddingTop) - parseFloat(stage.paddingBottom) };
    });
    expect(Math.abs(first.width - room.width)).toBeLessThan(2);
    expect(Math.abs(first.height - room.height)).toBeLessThan(2);
    expect(touchesTwoSides(await drawn(picture))).toBe(true);
  });
});
