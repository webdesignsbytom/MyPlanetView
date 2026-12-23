import { test, expect, openMap, openTool, openTrips } from './fixtures.js';

// 21 Dec 2026, the user's report, a pin's visit photos in a cream frame, and wish: "The border for
// all photos is white. Check everything and make sure the map page only has white borders on
// photos if they have a border". Each frame's colour as the browser draws it, not its class.
// The seeded map (src/dev/mock/seed.js) has a pin in Paris whose newest visit has a photo, a
// bucket list item done with photos (the kiss at the top of the Eiffel Tower), and trips with
// covers.

// 22 Dec 2026, the user's wish: the print edge is 82% white, 18% the atlas paper (--photo-white)
const WHITE = 'color(srgb 0.997176 0.987294 0.972471)';

/** Every frame in `frames` drawn white on all four sides. */
async function expectWhiteFrames(frames) {
  // A page's code can take a while on the dev server (the account page's, opened from its address)
  await expect(frames.first()).toBeVisible({ timeout: 30_000 });
  const colours = await frames.evaluateAll((elements) =>
    elements.map((el) => {
      const style = getComputedStyle(el);
      return [style.borderTopColor, style.borderRightColor, style.borderBottomColor, style.borderLeftColor];
    }),
  );
  expect(colours.length).toBeGreaterThan(0);
  for (const sides of colours) expect(sides).toEqual([WHITE, WHITE, WHITE, WHITE]);
}

test('a pin’s visit photos on a country’s own map are framed in white', async ({ page }) => {
  await openMap(page);
  const list = await openTool(page, 'Country list', 'Countries');
  await list.getByRole('button', { name: 'France', exact: true }).click();
  await page.getByRole('dialog', { name: 'France' }).getByRole('button', { name: 'Open France on its own map' }).click();
  const map = page.locator('[data-country-map]');
  await expect(map.locator('[data-pin]').first()).toBeVisible({ timeout: 15000 });
  await map.locator('[data-pin]').first().click();
  const pin = page.getByRole('dialog', { name: 'Paris' });
  await expectWhiteFrames(pin.locator('[data-pin-visit-photo]'));
});

test('a done bucket list item’s photo has no frame on its ticket, and a white one on its card', async ({ page }) => {
  await openMap(page);
  const panel = await openTool(page, 'Bucket list', 'Bucket list');
  // On the panel's slim ticket, the photo reaches the stub's edge with no frame (21 Dec 2026)
  const onStub = panel.locator('[data-bucket-done-photo]').first();
  await expect(onStub).toBeVisible();
  expect(await onStub.evaluate((el) => getComputedStyle(el).borderTopWidth)).toBe('0px');
  await panel.getByRole('button', { name: /^Done: Kiss at the top of the Eiffel Tower/ }).click();
  const card = page.getByRole('dialog', { name: 'Kiss at the top of the Eiffel Tower' });
  // The photo shown large (the ones under it are buttons, each its own frame)
  await expectWhiteFrames(card.locator('[data-bucket-photos] > img'));
});

test('the trips list’s covers are framed in white', async ({ page }) => {
  await openMap(page);
  const trips = await openTrips(page);
  await expectWhiteFrames(trips.locator('[data-trip-card-photo]'));
});

// Then off the map page too, the same day (the user: "yes"). The seed's guess game and slideshow.
test('the guess game’s photo and a shared slideshow’s cover are framed in white', async ({ page }) => {
  await page.goto('/guess/GWHR-2WAS-7MAP');
  await expect(page.getByRole('heading', { level: 1, name: 'Guess where we were' })).toBeVisible({ timeout: 30_000 });
  await page.getByRole('button', { name: 'Start the game' }).click();
  await expectWhiteFrames(page.locator('[data-guess-photo]'));

  await page.goto('/show/SPN2-SHW8-TRP5');
  const show = page.getByRole('dialog', { name: 'Our favourite photos' });
  await expect(show).toBeVisible({ timeout: 30_000 });
  await show.getByRole('button', { name: 'Close the slideshow' }).click();
  await expectWhiteFrames(page.locator('[data-show-cover]'));
});

// 23 Dec 2026, the user's wish: "Dont want the border around the account photo"
test('the account page’s profile photo has no frame', async ({ page }) => {
  await page.goto('/account');
  const frame = page.locator('[data-profile-photo-frame]');
  await expect(frame).toBeVisible({ timeout: 30_000 });
  await expect(frame).toHaveCSS('border-top-width', '0px');
  await expect(frame).toHaveCSS('border-left-width', '0px');
  // Nothing round the picture: the picture's own box fills the frame's
  const [outer, inner] = await frame.evaluate((el) => [el.getBoundingClientRect(), el.firstElementChild.getBoundingClientRect()].map((r) => [r.width, r.height]));
  expect(inner).toEqual(outer);
});
